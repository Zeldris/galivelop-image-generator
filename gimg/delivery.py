"""Delivery of the chosen attempt into the project and the manifest (D13, D21, D25).

Projects with a brand sheet deliver by folders (`delivery_folders`), also with `approve`, `sync`, `status` and `readme`;
the notes below on the order of work are those of a project without one.

Public API: `add_counts(project, records)` (the delivery of each listed order), `choose(project, key, profile, attempt_id)` and `undo(project, key, profile)`. They wrap
`orders.choose` / `orders.undo` (the CLI never calls those directly) and return their ``{"old", "new"}``. `redeliver` delivers
the chosen attempt again after its image changed (a recomposition) without touching the order.

Everything of a choose/undo runs under one lock per project (``<data>/projects/<name>/delivery.lock``, never inside
the delivered project). The target must not be inside ``.git``, the config, the manifest, nor the ``file`` of another
(key, profile) entry of the manifest (``delivery.target_taken``).

Order of work (nothing is changed until everything that can be checked is):
1. Prepare, without touching anything: target path (``inside(root, delivery.dir)``, then ``inside(<that>, template)``
   so ``../`` and links leaving the delivery folder are rejected), source image of the attempt (must be a file)
   and the manifest (must parse). References are not checked here: they only matter for generation (the worker).
2. Change the order (`orders.choose` / `orders.undo`).
3. Deliver: copy the image (temp file in the target folder + `os.replace`, umask honoured) and update the manifest
   under its lock (an existing file at the target is overwritten: the delivery folder belongs to the generator); or,
   when the new chosen is ``None``, delete the file (only if the manifest entry's ``file`` is the current target; if
   not, the file is left alone) and the manifest entry.
If step 3 fails the order change is reverted (a choose is undone with `orders.undo`; an undo is redone with
`orders.choose` of the old attempt) and the error is raised; the revert is best effort. If the delivered file had
already changed (the manifest write failed after the copy or the delete) the revert also restores it: the previous
chosen image is copied back (or the file removed when there was none); the manifest on disk is untouched because its
write is atomic. If the restore fails too, the original error is the one raised. A failed prepare leaves
the order untouched. Choosing the already chosen attempt delivers it again (repairs a lost file) and reverts nothing.
"""
from __future__ import annotations

import contextlib
import copy
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import delivery_folders as folders, fsutil, orders, paths, projects
from .errors import GimgError

MANIFEST_VERSION = 1


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _target(root: Path, config: dict, key: str, profile: str) -> Path:
    base = paths.inside(root, config["delivery"]["dir"])
    name = config["delivery"]["template"].replace("{key}", key).replace("{profile}", profile)
    target = paths.inside(base, name)  # relative to the delivery folder, not the project
    projects._forbidden(root, "delivery.template", target.relative_to(root.resolve()).as_posix())
    reserved = {paths.inside(root, config["manifest"]), paths.inside(root, projects.CONFIG_FILE)}
    if target in reserved or target == base:
        raise GimgError("delivery.reserved", path=name)
    return target


def _manifest_path(root: Path, config: dict) -> Path:
    return paths.inside(root, config["manifest"])


def _read_manifest(path: Path, *, check_files: bool = True) -> dict:
    try:
        data = fsutil.read_json(path, default={"version": MANIFEST_VERSION, "images": {}})
    except (OSError, ValueError):
        raise GimgError("delivery.manifest_corrupt", path=str(path))
    ok = (isinstance(data, dict) and data.get("version") == MANIFEST_VERSION
          and isinstance(data.get("images"), dict)
          and all(isinstance(v, dict) and all(isinstance(e, dict) for e in v.values())
                  for v in data["images"].values()))
    files = data.get("files", {}) if ok else {}
    if ok and check_files and not (isinstance(files, dict) and all(isinstance(r, dict) for r in files.values())):
        ok = False
    if not ok:
        raise GimgError("delivery.manifest_corrupt", path=str(path))
    return data


def _find(order: dict, attempt_id):
    for item in order["attempts"]:
        if type(attempt_id) is int and item["id"] == attempt_id:
            return item
    return None


def _prepare(project: dict, order: dict, attempt):
    """Validate everything delivering `attempt` (None: removing) needs; returns the plan."""
    root, config = Path(project["root"]), project["config"]
    key, profile = order["key"], order["profile"]
    plan = {"root": root, "config": config, "key": key, "profile": profile, "attempt": attempt,
            "target": _target(root, config, key, profile), "manifest": _manifest_path(root, config)}
    images = _read_manifest(plan["manifest"])["images"]
    rel = _relative(plan)
    for other_key, by_profile in images.items():
        for other_profile, entry in by_profile.items():
            if (other_key, other_profile) != (key, profile) and entry.get("file") == rel:
                raise GimgError("delivery.target_taken", path=rel, otherKey=other_key, otherProfile=other_profile)
    if attempt is not None:
        source = orders.attempt_image(project["name"], key, profile, attempt)
        if not source.is_file():
            raise GimgError("delivery.source_missing", attempt=attempt["id"], path=attempt["image"])
        plan["source"] = source
    return plan


def _copy(source: Path, target: Path) -> None:
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix="." + target.name + ".", suffix=".tmp")
    except OSError as exc:
        raise GimgError("delivery.write_failed", path=str(target), reason=str(exc))
    try:
        try:
            fsutil.honour_umask(fd)
            out = os.fdopen(fd, "wb")
        except BaseException:
            with contextlib.suppress(OSError):
                os.close(fd)
            raise
        with out, open(source, "rb") as src:
            shutil.copyfileobj(src, out)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, target)
    except BaseException as exc:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        if isinstance(exc, OSError):
            raise GimgError("delivery.write_failed", path=str(target), reason=str(exc))
        raise


def _relative(plan: dict) -> str:
    return plan["target"].relative_to(plan["root"].resolve()).as_posix()


def _restore_source(project: dict, order: dict):
    """Image to put back if delivering fails: the current chosen's, None if there is none, False if unknown."""
    current = _find(order, order["chosen"]) if order["chosen"] is not None else None
    if current is None:
        return None
    try:
        return orders.attempt_image(project["name"], order["key"], order["profile"], current)
    except Exception:
        return False


def _backup_delivered(target: Path):
    """``(backup file or None, restore)`` for `_apply`: a copy of the delivered file next to the file (None when there is none to
    keep: nothing delivered, restore None; False if the copy cannot be made: no rollback, as when the source is unknown)."""
    if not target.is_file():
        return None, None
    try:
        fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix="." + target.name + ".", suffix=".bak")
        os.close(fd)
    except OSError:
        return None, False
    try:
        shutil.copyfile(target, tmp)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        return None, False
    return tmp, Path(tmp)


def _rollback(plan: dict, restore) -> None:
    """Best effort: put the delivered file back as it was before `_apply`."""
    if restore is False:
        return
    with contextlib.suppress(Exception):
        if restore is None:
            with contextlib.suppress(FileNotFoundError):
                os.unlink(plan["target"])
        else:
            _copy(restore, plan["target"])


def _apply(plan: dict, restore=False) -> None:
    attempt, key, profile = plan["attempt"], plan["key"], plan["profile"]
    manifest = plan["manifest"]  # callers hold the project delivery lock
    touched = False
    try:
        data = _read_manifest(manifest)
        images = data["images"]
        if attempt is None:
            entry = images.get(key, {}).get(profile)
            if entry is not None and entry.get("file") == _relative(plan):
                try:
                    os.unlink(plan["target"])
                    touched = True
                except FileNotFoundError:
                    pass
            images.get(key, {}).pop(profile, None)
            if key in images and not images[key]:
                del images[key]
        else:
            _copy(plan["source"], plan["target"])
            touched = True
            images.setdefault(key, {})[profile] = {
                "file": _relative(plan), "prompt": attempt["prompt"], "seed": attempt["seed"],
                "params": attempt["params"], "references": attempt.get("references", []),
                "engine": attempt.get("engine"), "engineVersion": attempt.get("engineVersion"),
                "attemptId": attempt["id"], "chosenAt": _now()}
            if isinstance(attempt.get("compose"), dict):  # composed (F2.8): the manifest says with what
                images[key][profile]["compose"] = attempt["compose"]
            if attempt.get("negative"):  # only attempts with a negative carry the key
                images[key][profile]["negative"] = attempt["negative"]
            if attempt.get("initImage") is not None:  # img2img: the manifest says what it started from
                images[key][profile].update(initImage=attempt["initImage"], strength=attempt.get("strength"))
        fsutil.write_json(manifest, data)
    except BaseException as exc:
        if touched:
            _rollback(plan, restore)
        if isinstance(exc, OSError):
            raise GimgError("delivery.write_failed", path=str(plan["target"]), reason=str(exc))
        raise


def delivered_file(project: str, key: str, profile: str) -> str:
    """Where `choose` delivers the image of (key, profile), relative to the project folder (what the manifest calls ``file``)."""
    proj = projects.get(project)
    root = Path(proj["root"])
    if folders.enabled(proj):  # the folder depends on the order's piece
        try:  # what the manifest recorded wins: the folder of the piece may have changed since
            data = _read_manifest(_manifest_path(root, proj["config"]))
            recorded = data["images"].get(key, {}).get(profile, {}).get("file")
            if isinstance(recorded, str) and recorded and paths.inside(root, recorded).is_file():
                return paths.inside(root, recorded).relative_to(root.resolve()).as_posix()
        except (GimgError, OSError, ValueError):
            pass
        proj["config"]["delivery"]["dir"] = folders.base_dir(proj, orders.get(project, key, profile))
    return _target(root, proj["config"], key, profile).relative_to(root.resolve()).as_posix()


def _lock(project: str):
    """Delivery lock of a project: lives in the generator's data dir, never inside the delivered project."""
    return fsutil.lock(paths.project_data_dir(project) / "delivery")


def _foldered(proj: dict, order: dict, *, force: bool, root: bool, change=None):
    """Deliver by folders `order` (as it will be after `change`): plan, run `change` (the order change) and write. Nothing
    changes if the plan fails; if writing fails the files are put back (and the caller reverts the order). Callers hold
    the project lock. Returns ``(result of change, replaced)``."""
    manifest = _manifest_path(Path(proj["root"]), proj["config"])
    data = _read_manifest(manifest)
    planned = folders.plan(proj, order, data, force=force, root=root)
    result = change() if change is not None else None
    try:
        if root:
            _record(data, order)
        if planned["changes"] or planned["files"] != data.get("files", {}) or root:
            folders.apply(planned, manifest, data)
    except BaseException:
        if change is not None:
            with contextlib.suppress(Exception):
                _revert(proj["name"], order, result)
        raise
    return result, planned["replaced"]


def _revert(project: str, order: dict, result) -> None:
    key, profile = order["key"], order["profile"]
    if not isinstance(result, dict) or "old" not in result:  # approve
        orders.set_approved(project, key, profile, result["id"], None)
    elif result.get("undone"):
        orders.choose(project, key, profile, result["old"])
    elif result["old"] != result["new"]:
        orders.undo(project, key, profile)


def _record(data: dict, order: dict) -> None:
    """Set (or drop) the manifest entry of the chosen attempt of `order`; ``_file`` is where it goes."""
    key, profile, images = order["key"], order["profile"], data["images"]
    attempt = _find(order, order["chosen"]) if order["chosen"] is not None else None
    if attempt is None:
        images.get(key, {}).pop(profile, None)
        if key in images and not images[key]:
            del images[key]
        return
    images.setdefault(key, {})[profile] = _entry(attempt, order["_file"])


def _entry(attempt: dict, rel: str) -> dict:
    entry = {
        "file": rel, "prompt": attempt["prompt"], "seed": attempt["seed"],
        "params": attempt["params"], "references": attempt.get("references", []),
        "engine": attempt.get("engine"), "engineVersion": attempt.get("engineVersion"),
        "attemptId": attempt["id"], "chosenAt": _now()}
    if isinstance(attempt.get("compose"), dict):  # composed (F2.8): the manifest says with what
        entry["compose"] = attempt["compose"]
    if attempt.get("negative"):  # only attempts with a negative carry the key
        entry["negative"] = attempt["negative"]
    if attempt.get("initImage") is not None:  # img2img: the manifest says what it started from
        entry.update(initImage=attempt["initImage"], strength=attempt.get("strength"))
    return entry


def _hypothetical(proj: dict, order: dict, chosen) -> dict:
    """`order` as it will be with `chosen` at the root: the one it replaces counts as approved."""
    after = copy.deepcopy(order)
    if after["chosen"] is not None and after["chosen"] != chosen:
        old = _find(after, after["chosen"])
        if old is not None:
            old["approved"] = old.get("approved") or _now()
    after["chosen"] = chosen
    root = Path(proj["root"])
    config = {**proj["config"], "delivery": {**proj["config"]["delivery"], "dir": folders.base_dir(proj, after)}}
    after["_file"] = _target(root, config, after["key"], after["profile"]).relative_to(root.resolve()).as_posix()
    return after


def _mark_replaced(project: str, order: dict, new) -> None:
    old = order["chosen"]
    if old is not None and old != new and _find(order, old) is not None:
        orders.set_approved(project, order["key"], order["profile"], old, _now())


def approve(project: str, key: str, profile: str, attempt_id, force: bool = False) -> dict:
    """Approve an attempt without choosing it: a copy in ``aprobadas/``, the root untouched. Returns the attempt."""
    proj = projects.get(project)
    if not folders.enabled(proj):
        raise GimgError("brand.no_sheet", project=project)
    with _lock(project):
        order = orders.get(project, key, profile)
        after = copy.deepcopy(order)
        item = _find(after, attempt_id)
        if item is None:
            raise GimgError("order.attempt_unknown", attempt=attempt_id, order=key, profile=profile)
        orders.check_choosable(item)
        if item.get("approved"):  # again: repair the copy; nothing to record, nothing to revert
            _foldered(proj, after, force=force, root=False)
            return item
        item["approved"] = _now()
        return _foldered(proj, after, force=force, root=False,
                         change=lambda: orders.set_approved(project, key, profile, attempt_id, item["approved"]))[0]


def sync(project: str, key: str, profile: str, force: bool = False) -> dict:
    """Bring ``aprobadas/``, ``pendiente/``, ``descartes/`` and LEEME.md up to date with the order (not the root file).
    Returns `status`; None (nothing done) for a project without a sheet."""
    proj = projects.get(project)
    if not folders.enabled(proj):
        return None
    with _lock(project):
        order = orders.get(project, key, profile)
        _foldered(proj, order, force=force, root=False)
    return status(project, key, profile)


def try_sync(project: str, key: str, profile: str):
    """`sync` after a mark or a discard: the order change stands; a delivery problem is returned (a `GimgError`)."""
    try:
        sync(project, key, profile)
    except GimgError as exc:
        return exc
    return None


def add_counts(project: str, records: list) -> None:
    """The delivery column of the orders list of a project with a sheet (`folders.add_counts`), from one manifest read. A
    broken manifest must not hide the list: the orders go without it."""
    proj = projects.get(project)
    if not folders.enabled(proj):
        return
    try:
        data = _read_manifest(_manifest_path(Path(proj["root"]), proj["config"]))
    except GimgError:
        return
    folders.add_counts(proj, records, data)


def status(project: str, key: str, profile: str):
    """The ``delivery`` of an order, or None for a project without a sheet."""
    proj = projects.get(project)
    if not folders.enabled(proj):
        return None
    data = _read_manifest(_manifest_path(Path(proj["root"]), proj["config"]))
    return folders.view(proj, orders.get(project, key, profile), data)


def readme(project: str, key: str, profile: str) -> dict:
    proj = projects.get(project)
    if not folders.enabled(proj):
        raise GimgError("brand.no_sheet", project=project)
    return folders.readme(proj, orders.get(project, key, profile))


def choose(project: str, key: str, profile: str, attempt_id, force: bool = False) -> dict:
    """Choose an attempt and deliver it; returns ``{"old", "new"}`` as `orders.choose` does (and ``replaced``, with a
    sheet). `force` overrides ``delivery.foreign_file``."""
    proj = projects.get(project)
    if folders.enabled(proj):
        with _lock(project):
            order = orders.get(project, key, profile)
            attempt = _find(order, attempt_id)
            if attempt is None:
                orders.choose(project, key, profile, attempt_id)  # raises order.attempt_unknown
            orders.check_choosable(attempt)
            result, replaced = _foldered(proj, _hypothetical(proj, order, attempt_id), force=force, root=True,
                                         change=lambda: orders.choose(project, key, profile, attempt_id))
            _mark_replaced(project, order, attempt_id)
            return {**result, "replaced": replaced}
    with _lock(project):  # read, decide, change the order, deliver and revert: one unit
        order = orders.get(project, key, profile)
        attempt = _find(order, attempt_id)
        # an unknown or not choosable attempt (discarded, draft) is reported by orders.choose itself
        ok = attempt is not None
        if ok:
            try:
                orders.check_choosable(attempt)
            except GimgError:
                ok = False
        plan = _prepare(proj, order, attempt) if ok else None
        restore = _restore_source(proj, order) if plan is not None else False
        result = orders.choose(project, key, profile, attempt_id)
        try:
            if plan is None:  # the attempt stopped being discarded after we looked (a mark outside the lock)
                raise GimgError("order.choose_discarded", attempt=attempt_id)
            _apply(plan, restore)
        except BaseException:
            if result["old"] != result["new"]:
                with contextlib.suppress(Exception):
                    orders.undo(project, key, profile)
            raise
        return result


def adopt(project: str, key: str, profile: str) -> None:
    """Call before the image of an attempt is overwritten (`compose.recompose`): see `delivery_folders.adopt`."""
    proj = projects.get(project)
    if not folders.enabled(proj):
        return
    with _lock(project):
        manifest = _manifest_path(Path(proj["root"]), proj["config"])
        data = _read_manifest(manifest)
        files = folders.adopt(proj, orders.get(project, key, profile), data)
        if files is not None:
            data["files"] = files
            try:
                fsutil.write_json(manifest, data)
            except OSError as exc:
                raise GimgError("delivery.write_failed", path=str(manifest), reason=str(exc))


def redeliver(project: str, key: str, profile: str, attempt_id) -> bool:
    """Deliver `attempt_id` again (its image changed: `compose.recompose`) if it still is the chosen one, else do nothing.

    The check and the delivery run under the project lock, so a ``gimg choose`` of another attempt in between is never
    undone. Returns whether it was delivered. The order is not changed (no `orders.choose`, no history); a failure raises
    and leaves the delivered file as it was. With a sheet, an attempt that is not the chosen one only syncs the folders
    (its ``aprobadas/`` copy follows the new image)."""
    proj = projects.get(project)
    with _lock(project):
        order = orders.get(project, key, profile)
        attempt = _find(order, attempt_id)
        if attempt is None or order["chosen"] != attempt_id:
            if attempt is not None and folders.enabled(proj):
                _foldered(proj, order, force=False, root=False)
            return False
        if folders.enabled(proj):
            _foldered(proj, _hypothetical(proj, order, attempt_id), force=False, root=True)
            return True
        plan = _prepare(proj, order, attempt)
        # the chosen attempt's image is already the new one (`orders.set_composed`, and the file itself was overwritten):
        # the only copy of what is delivered now is the delivered file, so that is what a rollback must put back
        backup, restore = _backup_delivered(plan["target"])
        try:
            _apply(plan, restore)
        finally:
            if backup is not None:
                with contextlib.suppress(OSError):
                    os.unlink(backup)
        return True


def undo(project: str, key: str, profile: str, force: bool = False) -> dict:
    """Undo the last choose and deliver (or remove) the restored one; returns ``{"old", "new"}``."""
    proj = projects.get(project)
    with _lock(project):
        order = orders.get(project, key, profile)
        if not order["chosenHistory"]:
            return orders.undo(project, key, profile)  # raises order.history_empty
        target_id = order["chosenHistory"][-1]
        if folders.enabled(proj):
            if target_id is not None and _find(order, target_id) is None:
                raise GimgError("order.undo_discarded", attempt=target_id)
            if target_id is not None:
                item = _find(order, target_id)
                if item["state"] == "discarded" or "composeError" in item:
                    orders.undo(project, key, profile)  # raises the reason
            result, replaced = _foldered(
                proj, _hypothetical(proj, order, target_id), force=force, root=True,
                change=lambda: {**orders.undo(project, key, profile), "undone": True})
            _mark_replaced(project, order, target_id)
            result.pop("undone")
            return {**result, "replaced": replaced}
        attempt = _find(order, target_id) if target_id is not None else None
        plan = _prepare(proj, order, attempt) if target_id is None or attempt is not None else None
        restore = _restore_source(proj, order) if plan is not None else False
        result = orders.undo(project, key, profile)
        try:
            if plan is None:  # see choose
                raise GimgError("order.undo_discarded", attempt=target_id)
            _apply(plan, restore)
        except BaseException:
            if result["old"] is not None:
                with contextlib.suppress(Exception):
                    orders.choose(project, key, profile, result["old"])
            raise
        return result

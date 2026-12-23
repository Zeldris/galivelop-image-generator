"""The move of the default folders from ``gimg`` to ``gvig`` (0.15.0, Q-92).

For config and data each: when the new default folder is missing and the old one (``gimg`` at the same base) is a
folder, the old one is renamed to the new one and a link with the old name is left pointing to it (absolute target),
so a ``gimg`` of 0.14 or a path written by hand still reaches the files. It never deletes and never overwrites:

- new missing, old a real folder: ``migrated`` (rename, then link); a link with the old name pointing elsewhere (e.g.
  to an SD card) is moved as it is, the files stay where they are;
- old already a link to the new one: ``already``; new present and old missing, or neither: ``already`` (nothing to
  move); an explicit ``GVIG_*``/``GIMG_*`` folder: ``already`` (never migrated);
- both present and the old one not a link to the new one: ``conflict``, nothing changes;
- work in progress (a service or worker alive or maybe alive, a ``running`` entry, or a state that cannot be read):
  ``busy``, nothing changes; config and data share this check, evaluated against the folders in use (the old ones);
- the rename or the link fails (another file system, permissions): ``failed`` with the error;
- new missing and the old name a link to nothing (an unmounted SD card): ``unavailable`` in `plan`, ``failed`` in
  `run`; nothing moves and nothing is created, and `paths` keeps using the old name so gvig fails on it as 0.14 did;
- a command recreates the old folder between the rename and the link (it resolved the path before the move):
  ``failed`` naming both paths; both are kept, nothing is merged or deleted, and the marker stays in the new folder,
  so `plan` (a ``conflict`` with ``raced``) and ``gvig doctor`` name the case.

Crash recovery: a marker file (``MARKER``) is written into the old folder before the rename, so it travels with it,
and is removed once the link exists. New folder present, old name missing and the marker inside: the rename was ours
and the link is missing, so the link is created (``migrated``). Without the marker an absent old name is left alone.

Everything runs under ``<base>/.gvig-migrate.lock`` (next to the folders, not inside), and the state is read again
inside the lock; repeating it does nothing. Only the start of ``gvig serve`` and ``gvig ui`` call `run`; `plan` is the
pure read that ``gvig doctor`` shows."""
from __future__ import annotations

import os
from pathlib import Path

from . import fsutil, paths

MARKER = ".migrated-from-gimg"
LOCK = ".gvig-migrate"  # `fsutil.lock` adds `.lock`


def _folders():
    """``[(name, new, old)]`` for the folders with a default (not explicit) location."""
    out = []
    for name, kind in (("data", paths.DATA), ("config", paths.CONFIG)):
        pair = paths.default_dirs(*kind)
        if pair is not None:
            out.append((name, pair[0], pair[1]))
    return out


class RaceError(OSError):
    """The old name was created again (by a command that resolved it before the move) between the rename and the
    link: both folders are kept, nothing is merged or deleted, and the marker stays in the new one."""


def unavailable_reason(old) -> str:
    return "%s is a link to %s, which is not there (an unmounted SD card?); nothing was moved or created" % (
        old, os.readlink(str(old)) if os.path.islink(old) else "?")


def race_reason(new, old) -> str:
    return ("%s was created during the move to %s; both are kept and nothing is merged or deleted (%s stays in %s)"
            % (old, new, MARKER, new))


def raced(new) -> bool:
    """The new folder still has the marker: the move was ours and did not finish (a crash or a race)."""
    return os.path.lexists(Path(new) / MARKER)


def _state(new: Path, old: Path) -> str:
    """``move`` | ``relink`` | ``already`` | ``conflict`` | ``unavailable`` (the old name is a link to nothing, e.g.
    an unmounted SD card: nothing moves and nothing is created): what `run` would do, from the files only."""
    new_there, old_there = os.path.lexists(new), os.path.lexists(old)
    if not new_there:
        if os.path.isdir(old):
            return "move"
        return "unavailable" if os.path.islink(old) else "already"
    if not old_there:
        return "relink" if os.path.isdir(new) and not os.path.islink(new) and os.path.lexists(new / MARKER) \
            else "already"
    if os.path.islink(old):
        try:
            if os.path.realpath(old) == os.path.realpath(new):
                return "already"
        except OSError:
            pass
    return "conflict"


def busy_reason():
    """Why the folders cannot move now, or None. Read against the folders in use (`paths` returns the old ones before
    the move); not knowing counts as busy (``unknown``)."""
    from . import appinstall, queue, service
    try:
        in_use = appinstall.versions_in_use()
        if in_use is None:
            return "worker" if queue.worker_alive() is not False else "service"  # a service that hides its version
        if in_use:
            return "service"
        if service.lock_held():  # a service that is starting: the lock is taken before it answers
            return "service"
        # the file itself, not `queue.list_entries`: that one recovers (writes) the queue, and `plan` changes nothing
        entries = fsutil.read_json(queue.queue_path(), {"entries": []})["entries"]
        if any(e.get("state") == "running" for e in entries):
            return "running"
    except Exception:  # noqa: BLE001 - an unreadable lock, state or queue: unknown, so busy
        return "unknown"
    return None


def plan() -> list:
    """``[{"folder", "old", "new", "state", "busy", "raced"}]``, changing nothing (for ``gvig doctor``); ``busy`` is
    the reason a pending move would be refused now, or None; ``raced``: a conflict left by a command that recreated
    the old folder during the move (the marker is still in the new one)."""
    out, reason = [], False
    for name, new, old in _folders():
        state = _state(new, old)
        item = {"folder": name, "old": str(old), "new": str(new), "state": state, "busy": None,
                "raced": state == "conflict" and raced(new)}
        if state == "move":
            if reason is False:
                reason = busy_reason()
            item["busy"] = reason
        out.append(item)
    return out


def _move(new: Path, old: Path) -> None:
    marker = old / MARKER
    if not os.path.islink(old):
        marker.write_text("gimg -> gvig\n", encoding="utf-8")
    try:
        os.rename(str(old), str(new))
    except OSError:
        if not os.path.islink(old):
            try:
                marker.unlink()
            except OSError:
                pass
        raise
    _relink(new, old)


def _relink(new: Path, old: Path) -> None:
    try:
        os.symlink(str(new.absolute()), str(old))
    except FileExistsError:
        if os.path.isdir(old) and not os.path.islink(old):  # a command recreated it: keep both, marker included
            raise RaceError(race_reason(new, old)) from None
        raise
    try:
        os.unlink(str(new / MARKER))
    except FileNotFoundError:
        pass


def run(home=None) -> list:
    """Migrate what can be migrated now; returns ``[{"folder", "old", "new", "status", "reason"}]`` with ``status``
    ``migrated | already | conflict | busy | failed``. After data moves, the launcher, alias, ``.desktop`` and manifest
    are rewritten (`appinstall.refresh_user_files`); its error goes to ``refresh`` of the data item, never raised."""
    out = []
    for name, new, old in _folders():
        item = {"folder": name, "old": str(old), "new": str(new), "status": "already", "reason": None}
        out.append(item)
        state = _state(new, old)
        if state == "unavailable":  # reported as `failed`: the old folder is still the one used (and fails loudly)
            item.update(status="failed", reason=unavailable_reason(old))
            continue
        if state in ("already", "conflict"):  # nothing to do: no lock, no file created
            item["status"] = state
            continue
        try:
            with fsutil.lock(new.parent / LOCK):
                state = _state(new, old)
                if state == "unavailable":
                    item.update(status="failed", reason=unavailable_reason(old))
                    continue
                if state in ("already", "conflict"):
                    item["status"] = state
                    continue
                if state == "move":
                    reason = busy_reason()
                    if reason:
                        item.update(status="busy", reason=reason)
                        continue
                    _move(new, old)
                else:
                    _relink(new, old)
                item["status"] = "migrated"
        except OSError as exc:
            item.update(status="failed", reason=str(exc))
            continue
        if name == "data":
            from . import appinstall
            try:
                appinstall.refresh_user_files(home)
                item["refresh"] = None
            except Exception as exc:  # noqa: BLE001 - the move is done; the launcher can be rewritten later
                item["refresh"] = str(exc)
    return out

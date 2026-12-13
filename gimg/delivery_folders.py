"""Delivery by folders of a project that has a brand sheet (docs/plan/fm.md, «Entrega»).

Layout of a delivery base (``pieceTypes.<piece>.delivery`` of a brand order, else ``delivery.dir``): the chosen file at the
root (``delivery.template``) and the shared folders ``aprobadas/``, ``pendiente/``, ``descartes/`` with files named
``<name>-q<attempt>.png``, plus ``LEEME.md``. ``svg/`` stays unused: gimg has no SVG of an attempt.

`plan` computes everything from an order record (real or hypothetical) without writing; `apply` writes it, all or nothing.
The manifest records in ``files`` every file gimg put in a delivery folder, with its sha256: a file that is not recorded,
or no longer has that hash, is foreign (``delivery.foreign_file``) and is never overwritten nor deleted without `force`,
which keeps a copy of it first.

Callers hold the delivery lock of the project. Public API: `enabled`, `base_dir`, `plan`, `adopt`, `apply`, `view`,
`add_counts`, `readme`.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import posixpath

from . import brandsheet, fsutil, grade, orders, paths, projects
from .errors import GimgError

APPROVED, PENDING, DISCARDS, SVG = "aprobadas", "pendiente", "descartes", "svg"
ROOT = "root"
README = "LEEME.md"


def enabled(project: dict) -> bool:
    return brandsheet.declared(project) is not None


def base_dir(project: dict, order: dict) -> str:
    """Delivery folder of `order`, relative to the project root; guarded like ``delivery.dir``."""
    root, folder, field = projects.Path(project["root"]), project["config"]["delivery"]["dir"], "delivery.dir"
    if order.get("mode") == "brand" and order.get("piece"):
        piece = brandsheet.resolve(project["name"]).get("pieceTypes", {}).get(order["piece"], {})
        if piece.get("delivery"):
            folder, field = piece["delivery"], "pieceTypes.%s.delivery" % order["piece"]
    projects._forbidden(root, field, folder)
    return paths.inside(root, folder).relative_to(root.resolve()).as_posix()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class _Plan:
    def __init__(self, project: dict, order: dict, data: dict, force: bool):
        self.project, self.order, self.data, self.force = project, order, data, force
        self.root = projects.Path(project["root"])
        self.key, self.profile = order["key"], order["profile"]
        self.files = copy.deepcopy(data.get("files", {}))
        self.changes = {}  # rel -> bytes to write, None to delete
        self.template = project["config"]["delivery"]["template"].replace("{key}", self.key).replace(
            "{profile}", self.profile)
        self.base = base_dir(project, order)

    # --- paths and contents -----------------------------------------------------------------------------------------
    def path(self, rel: str):
        """D25 and the reserved paths, for every file read, written or deleted."""
        target = paths.inside(self.root, rel)
        projects._forbidden(self.root, "delivery.template", target.relative_to(self.root.resolve()).as_posix())
        reserved = {paths.inside(self.root, self.project["config"]["manifest"]),
                    paths.inside(self.root, projects.CONFIG_FILE)}
        if target in reserved or target == self.root.resolve():
            raise GimgError("delivery.reserved", path=rel)
        return target

    def read(self, rel: str):
        """The content `rel` will have after the changes planned so far, or None."""
        if rel in self.changes:
            return self.changes[rel]
        target = self.path(rel)
        if not target.exists():
            return None
        try:
            return target.read_bytes()
        except OSError as exc:
            raise GimgError("delivery.write_failed", path=str(target), reason=str(exc))

    def join(self, base: str, *parts) -> str:
        return posixpath.normpath(posixpath.join(base, *parts))

    def name(self, base: str, folder: str, suffix: str) -> str:
        stem = self.template[:-4] if self.template.lower().endswith(".png") else self.template
        return self.join(base, folder, "%s-%s.png" % (stem, suffix))

    def is_mine(self, record: dict) -> bool:
        return (record.get("key"), record.get("profile")) == (self.key, self.profile)

    def ours(self, rel: str, content: bytes) -> bool:
        """`content` of `rel` is what gimg put there for this order (nobody changed it since)."""
        record = self.files.get(rel)
        if record is not None:
            return self.is_mine(record) and record.get("sha256") == _sha(content)
        entry = self.data["images"].get(self.key, {}).get(self.profile)
        if entry is None or entry.get("file") != rel:
            return False
        item = self.attempt(entry.get("attemptId"))  # delivered before the hashes were recorded
        source = self.source(item) if item is not None else None
        return source == content

    def attempt(self, attempt_id):
        return next((a for a in self.order["attempts"] if a["id"] == attempt_id), None)

    def source(self, item: dict):
        """Image of an attempt in the data folder, or None."""
        path = orders.attempt_image(self.project["name"], self.key, self.profile, item)
        return path.read_bytes() if path.is_file() else None

    def record(self, rel: str, content: bytes, item, where: str, base: str, came_from=None) -> None:
        score = (item or {}).get("score")
        record = {"sha256": _sha(content), "base": base, "where": where, "key": self.key, "profile": self.profile,
                  "attempt": None if item is None else item["id"]}
        if item is not None:
            record.update(piece=self.order.get("piece"), seed=item.get("seed"), prompt=item.get("prompt"),
                          score=score.get("value") if isinstance(score, dict) else None,
                          sheetVersion=item.get("sheetVersion"))
        if came_from:
            record["from"] = came_from
        self.files[rel] = record

    def foreign(self, rel: str):
        return GimgError("delivery.foreign_file", path=rel)

    def free_name(self, rel: str, content: bytes) -> str:
        """`rel`, or `rel` with ``-2``, ``-3``... : the first that is free or already holds `content`."""
        stem, ext = posixpath.splitext(rel)
        found, n = rel, 1
        while self.read(found) not in (None, content):
            n += 1
            found = "%s-%d%s" % (stem, n, ext)
        return found

    def keep(self, content: bytes, item, base: str, suffix: str) -> str:
        """Save `content` in ``aprobadas/``; returns where."""
        rel = self.name(base, APPROVED, suffix)
        current = self.read(rel)
        if current is not None and current != content and not self.ours(rel, current) and not self.force:
            raise self.foreign(rel)
        rel = self.free_name(rel, content)
        self.changes[rel] = content
        self.record(rel, content, item, APPROVED, base)
        return rel

    def put(self, rel: str, content: bytes, item, where: str, base: str, came_from=None) -> None:
        current = self.read(rel)
        other = self.files.get(rel)
        if other is not None and not self.is_mine(other) and current is not None:
            raise GimgError("delivery.target_taken", path=rel, otherKey=other.get("key"),
                            otherProfile=other.get("profile"))
        if current is not None and current != content and not self.ours(rel, current):
            if not self.force:
                raise self.foreign(rel)
            self.changes[rel] = None  # so `keep` may take the name over when `rel` is itself in aprobadas/
            self.files.pop(rel, None)
            self.keep(current, None, base, "ajeno")
        self.changes[rel] = content
        self.record(rel, content, item, where, base, came_from)

    def remove(self, rel: str) -> None:
        self.changes[rel] = None
        self.files.pop(rel, None)

    def of(self, attempt_id, *where) -> list:
        return [(rel, r) for rel, r in sorted(self.files.items())
                if self.is_mine(r) and r.get("attempt") == attempt_id and r.get("where") in where]

    # --- the order ---------------------------------------------------------------------------------------------------
    def deliver_root(self):
        """Put the chosen attempt at the root, keeping what was there. Returns ``replaced`` or None."""
        chosen = None if self.order["chosen"] is None else self.attempt(self.order["chosen"])
        images = self.data["images"]
        entry = images.get(self.key, {}).get(self.profile)
        old_rel = entry.get("file") if entry else None
        target = self.join(self.base, self.template)
        for other_key, by_profile in images.items():
            for other_profile, other in by_profile.items():
                if (other_key, other_profile) != (self.key, self.profile) and other.get("file") == target:
                    raise GimgError("delivery.target_taken", path=target, otherKey=other_key,
                                    otherProfile=other_profile)
        content = None
        if chosen is not None:
            content = self.source(chosen)
            if content is None:
                raise GimgError("delivery.source_missing", attempt=chosen["id"], path=chosen["image"])
        replaced = None
        current = None if old_rel is None else self.read(old_rel)
        if current is not None and (chosen is None or old_rel != target or current != content
                                    or entry.get("attemptId") != chosen["id"]):
            old = self.attempt(entry.get("attemptId"))
            if self.ours(old_rel, current):
                old_base = self.files.get(old_rel, {}).get("base", self.base)
                self.remove(old_rel)
                moved = self.keep(current, old, self.base if old is not None else old_base,
                                  "q%s" % entry.get("attemptId"))
            else:
                if not self.force:
                    raise self.foreign(old_rel)
                self.remove(old_rel)
                moved = self.keep(current, None, self.base, "ajeno")
            if old is not None and (chosen is None or old["id"] != chosen["id"]):
                replaced = {"attempt": old["id"], "movedTo": moved}
        if chosen is not None:
            self.put(target, content, chosen, ROOT, self.base)
        return replaced

    def threshold(self) -> float:
        value = (self.project["config"].get("brand") or {}).get("discardBelow", grade.PASS_SCORE)
        return value

    def unjudged(self, item: dict, sheet_traits: list) -> bool:
        judged = item.get("human") or {}
        left = list(item["score"].get("unmeasured") or []) + sheet_traits
        return any((t.get("id") if isinstance(t, dict) else t) not in judged for t in left)

    def restore(self, item: dict, suffix: str) -> None:
        """Take the copies of a restored attempt out of ``descartes/``, each under a free name: none is removed there unless
        it is written somewhere else (or is the content of the root)."""
        found = [(rel, r, self.read(rel)) for rel, r in self.of(item["id"], DISCARDS)]
        source = self.source(item) if found else None
        for rel, record, current in sorted(found, key=lambda f: f[2] != source):  # the current image takes the plain name
            if current is None or not self.ours(rel, current):
                continue
            folder = record.get("from", APPROVED)
            if item["id"] == self.order["chosen"]:
                if current == self.read(self.join(self.base, self.template)):
                    self.remove(rel)
                    continue
                folder = APPROVED  # an older composition of the chosen one
            goal = self.free_name(self.name(record["base"], folder, suffix), current)
            self.remove(rel)
            self.put(goal, current, item, folder, record["base"])

    def refresh(self, item: dict, suffix: str) -> None:
        """Rewrite the ``aprobadas/`` copy of an attempt composed again, keeping the previous one under another name."""
        if "composeError" in item:  # its image is the raw one for now
            return
        for rel, record in self.of(item["id"], APPROVED):
            if rel != self.name(record["base"], APPROVED, suffix):
                continue
            current, content = self.read(rel), self.source(item)
            if current is None or content is None or current == content or not self.ours(rel, current):
                continue
            self.changes[rel] = content
            self.record(rel, content, item, APPROVED, record["base"])
            self.keep(current, item, record["base"], suffix)

    def folders(self) -> None:
        sheet = brandsheet.resolve(self.project["name"])
        only_person = [t["id"] for t in (sheet.get("acceptance") or {}).get("unmeasured", [])]
        chosen = self.order["chosen"]
        for item in self.order["attempts"]:
            number, suffix = item["id"], "q%s" % item["id"]
            approved = bool(item.get("approved")) and number != chosen and item["state"] != "discarded"
            if item["state"] == "discarded":  # only what had been in the delivery folder goes to descartes/
                for rel, record in self.of(number, APPROVED, PENDING):
                    current = self.read(rel)
                    if current is None or not self.ours(rel, current):
                        continue
                    goal = self.free_name(self.name(record["base"], DISCARDS, suffix), current)
                    self.remove(rel)
                    self.put(goal, current, item, DISCARDS, record["base"], came_from=record["where"])
                continue
            self.restore(item, suffix)
            if approved:
                held = [rel for rel, _ in self.of(number, APPROVED) if self.read(rel) is not None]
                if not held:
                    pending = [(rel, self.read(rel)) for rel, _ in self.of(number, PENDING)]
                    content = next((c for rel, c in pending if c is not None and self.ours(rel, c)), None) or self.source(item)
                    if content is not None:
                        self.put(self.name(self.base, APPROVED, suffix), content, item, APPROVED, self.base)
            if number != chosen:
                self.refresh(item, suffix)
            if number == chosen:  # in the root now: drop the copies that say the same
                root = self.read(self.join(self.base, self.template))
                for rel, record in self.of(number, APPROVED, PENDING):
                    current = self.read(rel)
                    if current is not None and self.ours(rel, current) and (current == root or record["where"] == PENDING):
                        self.remove(rel)
            score = item.get("score")
            qualifies = (number != chosen and not item.get("approved") and item.get("draft") is not True
                         and not orders.informative(item) and isinstance(score, dict)
                         and type(score.get("value")) in (int, float)
                         and score["value"] >= self.threshold() and self.unjudged(item, only_person))
            for rel, record in self.of(number, PENDING):  # a copy of an attempt that no longer qualifies goes away
                current = self.read(rel)
                if not qualifies and current is not None and self.ours(rel, current):
                    self.remove(rel)
            if qualifies:
                content = self.source(item)
                if content is not None:
                    self.put(self.name(self.base, PENDING, suffix), content, item, PENDING, self.base)

    def readmes(self) -> None:
        """Rebuild the LEEME.md of every folder this plan touches, from the records of all its orders."""
        for rel in [r for r in self.files if r not in self.changes]:
            if self.is_mine(self.files[rel]) and not self.path(rel).is_file():  # deleted by hand
                del self.files[rel]
        before = self.data.get("files", {})
        bases = {r.get("base") for r in list(self.files.values()) + list(before.values()) if self.is_mine(r)}
        for base in sorted(b for b in bases if b is not None):
            rel = self.join(base, README)
            text = _text({k: v for k, v in self.files.items() if v.get("base") == base and v.get("where") != "readme"},
                         base).encode("utf-8")
            current = self.read(rel)
            record = self.files.get(rel)
            if current is not None and current != text and (record is None or record.get("sha256") != _sha(current)):
                if not self.force:
                    raise self.foreign(rel)
                self.changes[self.free_name(rel + ".bak", current)] = current
            self.changes[rel] = text
            self.files[rel] = {"sha256": _sha(text), "base": base, "where": "readme"}


_FOLDERS = ((ROOT, "Raíz (la elegida, el archivo que usa el proyecto)"), (APPROVED, "`aprobadas/` (aprobadas sin usar o sustituidas)"),
            (PENDING, "`pendiente/` (pasan el umbral, sin juzgar)"), (DISCARDS, "`descartes/` (descartadas)"))


def _cell(value) -> str:
    return "-" if value is None or value == "" else str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _text(files: dict, base: str) -> str:
    out = ["# Imágenes entregadas", "", "Generado por gimg: se reescribe entero con cada entrega."]
    for where, title in _FOLDERS:
        found = [(rel, r) for rel, r in sorted(files.items()) if r.get("where") == where]
        if not found:
            continue
        out += ["", "## " + title, "", "| Archivo | Pieza | Intento | Semilla | Nota | Hoja | Prompt montado |",
                "|---|---|---|---|---|---|---|"]
        for rel, r in found:
            name = rel if base == "." else rel[len(base) + 1:]
            attempt = None if r.get("attempt") is None else "q%s" % r["attempt"]
            out.append("| %s |" % " | ".join(_cell(v) for v in (
                name, r.get("piece") or r.get("key"), attempt, r.get("seed"), r.get("score"), r.get("sheetVersion"),
                r.get("prompt"))))
    return "\n".join(out) + "\n"


def plan(project: dict, order: dict, data: dict, *, force: bool = False, root: bool = True) -> dict:
    """What delivering `order` (a record, maybe with a change not saved yet) would write; nothing is written. `data` is the
    manifest. With `root` False the chosen file is left as it is (approve, discard, sync of the folders)."""
    work = _Plan(project, order, data, force)
    replaced = None
    if root:
        replaced = work.deliver_root()
    work.folders()
    if work.files or data.get("files"):
        work.readmes()
    return {"changes": work.changes, "files": work.files, "replaced": replaced, "paths": work.path}


def adopt(project: dict, order: dict, data: dict):
    """``files`` with the hash of a chosen file delivered before hashes were recorded, while it still is the attempt image
    (so composing it again does not make it foreign); None if there is nothing to record."""
    entry = data["images"].get(order["key"], {}).get(order["profile"])
    rel = entry.get("file") if entry else None
    if rel is None or rel in data.get("files", {}):
        return None
    work = _Plan(project, order, data, False)
    current = work.read(rel)
    if current is None or not work.ours(rel, current):
        return None
    work.record(rel, current, work.attempt(entry.get("attemptId")), ROOT, work.base)
    return work.files


def apply(planned: dict, manifest, data: dict) -> None:
    """Write the changes of `plan` and then the manifest `data`; if anything fails every file is put back."""
    before, done = {}, []
    try:
        for rel, content in planned["changes"].items():
            target = planned["paths"](rel)
            before[rel] = target.read_bytes() if target.is_file() else None
        data["files"] = planned["files"]
        for rel, content in planned["changes"].items():
            if content == before[rel]:
                continue
            target = planned["paths"](rel)
            done.append(rel)
            if content is None:
                target.unlink()
            else:
                fsutil.write_bytes_atomic(target, content)
        fsutil.write_json(manifest, data)
    except BaseException as exc:
        for rel in reversed(done):
            with contextlib.suppress(Exception):
                target = planned["paths"](rel)
                if before[rel] is None:
                    target.unlink()
                else:
                    fsutil.write_bytes_atomic(target, before[rel])
        if isinstance(exc, OSError):
            raise GimgError("delivery.write_failed", path=str(exc.filename or manifest), reason=str(exc))
        raise


def _unrecorded(root, order: dict, data: dict) -> str | None:
    """The chosen file delivered by 0.9.x or before the project had a sheet: only ``images`` knows it."""
    rel = data["images"].get(order["key"], {}).get(order["profile"], {}).get("file")
    return rel if rel and rel not in data.get("files", {}) and paths.inside(root, rel).is_file() else None


def add_counts(project: dict, records: list, data: dict) -> None:
    """Adds ``delivery: {delivered, approved, pending}`` to each listed order, from one manifest `data` and without reading
    the sheet. An order whose recorded paths cannot be looked at goes without it, and all of them if ``files`` is not a map
    of records."""
    root = projects.Path(project["root"])
    files = data.get("files", {})
    if not isinstance(files, dict) or not all(isinstance(r, dict) for r in files.values()):
        return
    mine = {}
    for rel, r in files.items():
        if isinstance(r.get("key"), str) and isinstance(r.get("profile"), str):
            mine.setdefault((r["key"], r["profile"]), []).append((rel, r.get("where")))
    for order in records:
        try:
            there = [where for rel, where in mine.get((order["key"], order["profile"]), [])
                     if paths.inside(root, rel).is_file()]
            order["delivery"] = {"delivered": ROOT in there or _unrecorded(root, order, data) is not None,
                                 "approved": there.count(APPROVED), "pending": there.count(PENDING)}
        except (GimgError, OSError, TypeError, ValueError):  # a hostile path, or one that cannot be looked at
            pass


def view(project: dict, order: dict, data: dict) -> dict:
    """What is delivered of `order`: paths relative to the project root."""
    base = base_dir(project, order)
    root = projects.Path(project["root"])
    mine = {rel: r for rel, r in data.get("files", {}).items()
            if (r.get("key"), r.get("profile")) == (order["key"], order["profile"])
            and paths.inside(root, rel).is_file()}

    def where(name):
        return sorted(rel for rel, r in mine.items() if r.get("where") == name)

    def folder(name):
        return posixpath.normpath(posixpath.join(base, name))

    chosen = next(iter(where(ROOT)), None) or _unrecorded(root, order, data)
    return {"root": chosen, "approved": where(APPROVED), "pending": where(PENDING),
            "discards": len(where(DISCARDS)), "svg": [],
            "paths": {"root": base, "approved": folder(APPROVED), "pending": folder(PENDING),
                      "discards": folder(DISCARDS), "svg": folder(SVG)}}


def readme(project: dict, order: dict) -> dict:
    """``{"path", "text"}`` of the LEEME.md of `order`'s folder; ``text`` is "" if nothing was delivered yet."""
    rel = posixpath.normpath(posixpath.join(base_dir(project, order), README))
    path = paths.inside(projects.Path(project["root"]), rel)
    return {"path": rel, "text": path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""}

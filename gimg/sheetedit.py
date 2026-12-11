"""Editing the brand sheet (0.10.0, step 6a): dotted-path edits of a project's own `marca.json`, validated before
anything is written, with a file version, a history of copies to undo, and the generated block of the `hoja.md`
of the project and of the projects that inherit from it.

Every write goes through `_write_all`: all or nothing, the files are put back if one of them fails."""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import brandsheet, fsutil, i18n, paths, projects, schema
from .errors import GimgError

LOCKED = ("name", "schemaVersion", "extends", "$schema")
KEEP = 10
_STAMP = "%Y%m%dT%H%M%S%fZ"


# --- the project's files ----------------------------------------------------------------------------------------

def _sheet_path(proj: dict) -> tuple:
    rel = brandsheet.declared(proj)
    if rel is None:
        raise GimgError("brandsheet.none", project=proj["name"])
    return rel, paths.inside(proj["root"], rel)


def _markdown_rel(proj: dict):
    """`hoja.md` of a project (`brand.sheetMarkdown`), or None."""
    return proj["config"].get("brand", {}).get("sheetMarkdown")


def _read(path: Path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _own_bytes(project: str) -> tuple:
    """`(path, bytes)` of the project's own `marca.json`, read once."""
    _, path = _sheet_path(projects.get(project))
    data = _read(path)
    if data is None:
        raise GimgError("brandsheet.missing", path=str(path))
    return path, data


def file_version(project: str) -> str:
    """sha256 (hex) of the bytes of the project's own `marca.json`; not the resolved version."""
    return hashlib.sha256(_own_bytes(project)[1]).hexdigest()


def own_sheet(project: str) -> tuple:
    """`(fileVersion, sheet)` of the own `marca.json` from one read: the content always matches its version."""
    path, data = _own_bytes(project)
    return hashlib.sha256(data).hexdigest(), brandsheet.load_bytes(data, path)


def own_raw(project: str) -> tuple:
    """`(fileVersion, sheet)` of the own `marca.json`, parsed but not validated: what an edit starts from, so a sheet
    with schema errors can be mended (the result of the edit is what gets validated)."""
    path, data = _own_bytes(project)
    try:
        sheet = json.loads(data.decode("utf-8"))
    except ValueError as exc:  # UnicodeDecodeError and JSONDecodeError are both ValueError
        raise GimgError("brandsheet.unreadable", path=str(path), reason=str(exc))
    if not isinstance(sheet, dict):
        raise GimgError("brandsheet.unreadable", path=str(path), reason="not a JSON object")
    return hashlib.sha256(data).hexdigest(), sheet


def children(project: str) -> list:
    """Registered projects whose `extends` chain reaches `project`: `[{"name", "direct"}]` sorted by name. A project
    whose sheet (or one between it and `project`) cannot be read is skipped. The sheet of `project` itself is not
    read: mending one with errors must still list, and rewrite the `hoja.md` of, who inherits it."""
    found = []
    for name in projects.list_projects():
        if name == project:
            continue
        seen, current = set(), name
        try:
            while current is not None and current not in seen:
                seen.add(current)
                _, path = _sheet_path(projects.get(current))
                parent = brandsheet.load(path).get("extends")
                if parent == project:
                    found.append({"name": name, "direct": current == name})
                    break
                current = parent
        except GimgError:
            continue
    return found


def _history_dir(project: str) -> Path:
    return paths.project_data_dir(project) / "brand-history"


def _last_written(project: str) -> Path:
    """sha256 (hex, plain text) of the bytes gimg last wrote to the own `marca.json` (not `*.json`: not a copy)."""
    return _history_dir(project) / "last-written"


def _history(project: str) -> list:
    folder = _history_dir(project)
    return sorted(folder.glob("*.json")) if folder.is_dir() else []


def _stamp_iso(path: Path) -> str:
    return datetime.strptime(path.stem, _STAMP).strftime("%Y-%m-%dT%H:%M:%SZ")


def undo_info(project: str) -> dict:
    copies = _history(project)
    return {"available": len(copies), "last": _stamp_iso(copies[-1]) if copies else None}


# --- paths ------------------------------------------------------------------------------------------------------

def _hops(path) -> list:
    """`[("key", name) | ("group", id)]` of a dotted path; groups of `vetoes.groups` are addressed by their id."""
    if not isinstance(path, str) or not path:
        raise GimgError("brandsheet.bad_path", path=str(path))
    parts = path.split(".")
    if any(not p for p in parts):
        raise GimgError("brandsheet.bad_path", path=path)
    if parts[0] in LOCKED:
        raise GimgError("brandsheet.field_locked", field=parts[0])
    if parts[:2] == ["vetoes", "groups"] and len(parts) > 2:
        return [("key", "vetoes"), ("key", "groups"), ("group", parts[2])] + [("key", p) for p in parts[3:]]
    return [("key", p) for p in parts]


def _child(node, hop, path):
    """(found, value) of one hop; a node of the wrong kind is a bad path."""
    kind, name = hop
    if kind == "group":
        if not isinstance(node, list):
            raise GimgError("brandsheet.bad_path", path=path)
        for item in node:
            if isinstance(item, dict) and item.get("id") == name:
                return True, item
        return False, None
    if not isinstance(node, dict):
        raise GimgError("brandsheet.bad_path", path=path)
    return (name in node), node.get(name)


def _peek(sheet, hops, path):
    node = sheet
    for hop in hops:
        found, node = _child(node, hop, path)
        if not found:
            return None
    return node


def _set(sheet, hops, value, path):
    node = sheet
    for i, hop in enumerate(hops):
        last = i == len(hops) - 1
        found, item = _child(node, hop, path)
        if hop[0] == "group":
            if last:
                if isinstance(value, dict):
                    if "id" not in value:
                        value = {"id": hop[1], **value}
                    elif value["id"] != hop[1]:
                        raise GimgError("brandsheet.bad_path", path=path)
                if found:
                    node[node.index(item)] = value
                else:
                    node.append(value)
                return
            if not found:
                item = {"id": hop[1]}
                node.append(item)
        else:
            if last:
                node[hop[1]] = value
                return
            if not found:
                item = [] if hops[i + 1][0] == "group" else {}
                node[hop[1]] = item
        node = item


def _unset(sheet, hops, path):
    chain, node = [], sheet
    for i, hop in enumerate(hops):
        found, item = _child(node, hop, path)
        if not found:
            raise GimgError("brandsheet.not_own", path=path)
        chain.append((node, hop))
        if i < len(hops) - 1:
            node = item
    parent, (kind, name) = chain[-1]
    if kind == "group":
        parent.remove(item)
        return
    del parent[name]
    for parent, (kind, name) in reversed(chain[:-1]):  # prune the dicts left empty (never the root)
        if kind == "key" and parent.get(name) == {}:
            del parent[name]
        else:
            break


# --- units inherited into a child -------------------------------------------------------------------------------

def _deref(sch, root):
    while isinstance(sch, dict) and "$ref" in sch:
        sch = schema._resolve(root, sch["$ref"])
    return sch


def _fill(node, sch, root, parent, path, rows, skip=frozenset(), own=None):
    """Fill, from the resolved sheet of the parent, the required fields an object created in the own sheet lacks.
    Never a path in `skip` (unset by this very edit); a node that is not an object is left to the schema."""
    sch = _deref(sch, root)
    if not isinstance(sch, dict):
        return
    if isinstance(node, list):
        items = sch.get("items")
        if path == "vetoes.groups" and items is not None and isinstance(parent, list):
            for item in node:
                if not isinstance(item, dict):
                    continue
                twin = next((g for g in parent if isinstance(g, dict) and g.get("id") == item.get("id")), None)
                _fill(item, items, root, twin, "%s.%s" % (path, item.get("id")), rows, skip, own)
        return
    if not isinstance(node, dict):
        return
    if not isinstance(parent, dict):
        parent = {}
    for field in sch.get("required", []):
        full = "%s.%s" % (path, field) if path else field
        if field not in node and field in parent and full not in skip:
            node[field] = copy.deepcopy(parent[field])
            try:
                before = _peek(own, _hops(full), full) if own is not None else None
            except GimgError:
                before = None
            rows.append({"path": full, "before": before, "after": node[field]})
    props = sch.get("properties", {})
    extra = sch.get("additionalProperties")
    for key in list(node):
        sub = props.get(key, extra if isinstance(extra, dict) else None)
        if sub is not None:
            _fill(node[key], sub, root, parent.get(key), "%s.%s" % (path, key) if path else key, rows, skip, own)


# --- the edit ---------------------------------------------------------------------------------------------------

def _duplicate_groups(sheet) -> list:
    groups = (sheet.get("vetoes") or {}).get("groups") if isinstance(sheet.get("vetoes"), dict) else None
    if not isinstance(groups, list):
        return []
    seen, errors = set(), []
    for item in groups:
        gid = item.get("id") if isinstance(item, dict) else None
        if not isinstance(gid, str):
            continue
        if gid in seen:
            errors.append(schema.ValidationError("/vetoes/groups", "duplicate_id", {"id": gid}))
        seen.add(gid)
    return errors


def _check_base(project: str, base) -> str:
    current = file_version(project)
    if base is not None and base != current:
        raise GimgError("brandsheet.changed", project=project, current=current)
    return current


def _plan_markdown(project: str, overrides: dict):
    """`(writes, files, kids, no_markdown)`: the new `hoja.md` of the project and of its children that declare one."""
    writes, files, kids, none = [], [], [], []
    kid_rows = children(project)
    for name in [project] + [k["name"] for k in kid_rows]:
        proj = projects.get(name)
        rel = _markdown_rel(proj)
        if name != project:
            kids.append({"name": name, "direct": next(k["direct"] for k in kid_rows if k["name"] == name),
                         "markdown": rel})
        if rel is None:
            none.append(name)
            continue
        path = paths.inside(proj["root"], rel)
        old = (_read(path) or b"").decode("utf-8")
        # the block keeps its language, read from its own heading (the doctor accepts both): en, else es
        block = brandsheet.extract_block(old, path) or ""
        head_en, head_es = ("### " + i18n.t("brandsheet.md.title", code) for code in ("en", "es"))
        lang = "en" if head_en in block and head_es not in block else "es"
        text = brandsheet.replace_block(old, brandsheet.markdown(name, lang, overrides=overrides), path)
        writes.append((path, text.encode("utf-8")))
        files.append({"project": name, "path": rel, "kind": "markdown"})
    return writes, files, kids, none


def _write_all(writes: list) -> None:
    """Write `[(path, bytes)]` in order; if one fails, put every file back (delete the ones that did not exist)."""
    done = []
    try:
        for path, data in writes:
            done.append((path, _read(path)))
            fsutil.write_bytes_atomic(path, data)
    except BaseException:
        for path, old in reversed(done):
            try:
                if old is None:
                    path.unlink(missing_ok=True)
                else:
                    fsutil.write_bytes_atomic(path, old)
            except Exception:
                pass
        raise


def _lock():
    """One lock for every sheet edit and undo: an edit writes the `hoja.md` of other projects (its children), so a
    per-project lock would let a parent and a child edit leave a child's block stale. Lives in gimg's data."""
    return fsutil.lock(paths.data_dir() / "brandsheet")


def _sheet_bytes(sheet: dict) -> bytes:
    return (json.dumps(sheet, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def edit(project: str, base, set=None, unset=None, dry_run: bool = False, lang=None) -> dict:
    """Apply `unset` then `set` (dotted paths) to the project's own sheet; see the module and docs/api.md."""
    set, unset = dict(set or {}), list(unset or [])
    if not set and not unset:
        raise GimgError("brandsheet.nothing_to_edit", project=project)
    proj = projects.get(project)
    rel, sheet_path = _sheet_path(proj)
    with _lock():
        current = _check_base(project, base)
        own = own_raw(project)[1]  # not validated here: a sheet with errors is edited too, `new` is what must pass
        new, changes = copy.deepcopy(own), []
        for path in unset:
            hops = _hops(path)
            before = _peek(own, hops, path)
            _unset(new, hops, path)
            changes.append({"path": path, "before": before, "after": None})
        for path, value in set.items():
            hops = _hops(path)
            _set(new, hops, copy.deepcopy(value), path)
            changes.append({"path": path, "before": _peek(own, hops, path), "after": value})
        if isinstance(new.get("extends"), str) and new["extends"]:
            root = schema.load_schema("brand-sheet")
            _fill(new, root, root, brandsheet.resolve(new["extends"]), "", changes, frozenset(unset), own)
        errors = schema.validate(new, schema.load_schema("brand-sheet"))
        errors += _duplicate_groups(new)
        if errors:
            raise GimgError("brandsheet.invalid", errors=errors, path=str(sheet_path))
        overrides = {project: new}
        resolved = brandsheet.resolve(project, overrides=overrides)
        mds, md_files, kids, none = _plan_markdown(project, overrides)
        data = _sheet_bytes(new)
        out = {"project": project, "fileVersion": current if dry_run else hashlib.sha256(data).hexdigest(),
               "version": resolved["version"], "changes": changes,
               "files": [{"project": project, "path": rel, "kind": "sheet"}] + md_files,
               "children": kids, "noMarkdown": none, "dryRun": bool(dry_run)}
        if dry_run:
            return out
        stamp = datetime.now(timezone.utc)
        copy_path = _history_dir(project) / (stamp.strftime(_STAMP) + ".json")
        while copy_path.exists():  # two saves in the same microsecond
            stamp += timedelta(microseconds=1)
            copy_path = _history_dir(project) / (stamp.strftime(_STAMP) + ".json")
        old = _read(sheet_path)
        _write_all([(copy_path, old), (sheet_path, data), (_last_written(project), out["fileVersion"].encode())]
                   + mds)
        for stale in _history(project)[:-KEEP]:
            stale.unlink(missing_ok=True)
        return out


def undo(project: str, base=None) -> dict:
    """Restore the newest history copy as `marca.json` and regenerate the `hoja.md` files. Refuses
    (`brandsheet.changed`) when the file is not what gimg last wrote: a hand edit would be lost for good."""
    proj = projects.get(project)
    rel, sheet_path = _sheet_path(proj)
    with _lock():
        current = _check_base(project, base)
        record = _read(_last_written(project))
        if record is not None and record.decode("ascii", "replace").strip() != current:
            raise GimgError("brandsheet.changed", project=project, current=current)
        copies = _history(project)
        if not copies:
            raise GimgError("brandsheet.history_empty", project=project)
        newest = copies[-1]
        data = newest.read_bytes()
        # the copy is checked like a save before anything is written: one that does not pass (the sheet with errors
        # that was mended) is refused, never restored silently
        old = brandsheet.load_bytes(data, newest)
        duplicates = _duplicate_groups(old)
        if duplicates:
            raise GimgError("brandsheet.invalid", errors=duplicates, path=str(newest))
        resolved = brandsheet.resolve(project, overrides={project: old})
        mds, md_files, _, _ = _plan_markdown(project, {project: old})
        version = hashlib.sha256(data).hexdigest()
        _write_all([(sheet_path, data), (_last_written(project), version.encode())] + mds)
        newest.unlink(missing_ok=True)
        return {"project": project, "fileVersion": version, "version": resolved["version"],
                "restored": _stamp_iso(newest), "remaining": len(copies) - 1,
                "files": [{"project": project, "path": rel, "kind": "sheet"}] + md_files}

"""Resources of a project (0.10.0, step 6b; docs/interfaz/marca.md §2.11): the images that matter to its brand (what is
delivered, approved, saved from the workshop, used as a reference, chosen but not delivered), one entry per file, and
the change of the reference list of the sheet, written through `sheetedit.edit` (the same save as §2.12)."""
from __future__ import annotations

from pathlib import Path

from . import brand, brandshop, brandsheet, delivery, delivery_folders as folders, orders, paths, projects, sheetedit
from .errors import GimgError

RASTER = (".png", ".jpg", ".jpeg", ".webp")
FIELD = "acceptance.references"
ACTIONS = ("add", "remove", "inherit")
_SKIP = (GimgError, OSError, TypeError, ValueError, AttributeError, KeyError)


def _entry(root, rel, source, project_root=None) -> dict | None:
    """One resource at `rel` under `root`; None for a path that fails the guard (D25). `inside` is relative to the
    project `project_root` (default `root`)."""
    try:
        real = paths.inside(root, rel)
        inside = paths.inside(project_root or root, rel) == real
    except GimgError:
        return None
    exists = real.is_file()
    return {"path": rel, "source": source, "inside": inside, "exists": exists,
            "referable": inside and exists and real.suffix.lower() in RASTER, "reference": None, "_key": str(real)}


def _score(order: dict, attempt) -> float | None:
    for item in order.get("attempts", []):
        if isinstance(item, dict) and item.get("id") == attempt:
            value = (item.get("score") or {}).get("value")
            return value if type(value) in (int, float) else None
    return None


def _manifest(proj: dict) -> dict:
    try:
        data = delivery._read_manifest(delivery._manifest_path(Path(proj["root"]), proj["config"]))
    except _SKIP:
        return {"images": {}, "files": {}}
    return data


def _delivered(proj: dict, order: dict, data: dict, root) -> list:
    """`[(rel, source)]` of the delivered and approved files of one order."""
    if folders.enabled(proj):
        files = data.get("files", {})
        if isinstance(files, dict):
            mine = {rel: r for rel, r in files.items()
                    if isinstance(r, dict) and (r.get("key"), r.get("profile")) == (order["key"], order["profile"])}
            found = [(rel, "delivered") for rel, r in mine.items() if r.get("where") == folders.ROOT]
            found += [(rel, "approved") for rel, r in mine.items() if r.get("where") == folders.APPROVED]
            if not any(s == "delivered" for _, s in found):
                rel = folders._unrecorded(root, order, data)
                if rel:
                    found.insert(0, (rel, "delivered"))
            return sorted(found, key=lambda f: f[1] != "delivered")
    rel = data["images"].get(order["key"], {}).get(order["profile"], {}).get("file")
    return [(rel, "delivered")] if isinstance(rel, str) else []


def _workshop(proj: dict, project: str, root) -> list:
    found = []
    try:
        base = brandshop.save_dir(proj, "x", "project")
        folders_ = [base] + [d for d in sorted(base.iterdir()) if d.is_dir()]
    except (GimgError, OSError):
        folders_ = []
    for folder in folders_:
        try:
            names = sorted(p.name for p in folder.iterdir() if p.is_file())
        except OSError:
            continue
        for name in names:
            if any(name.endswith("-" + key) for key in brand.SYSTEM_FILES):
                found.append(_entry(root, folder.relative_to(Path(root).resolve()).joinpath(name).as_posix(), "workshop"))
    for shop in brandshop.listing(project):
        for key in shop["files"]:
            found.append({"path": None, "source": "workshop", "inside": False, "exists": True, "referable": False,
                          "reference": None, "workshop": {"slug": shop["slug"], "file": "%s-%s" % (shop["slug"], key)},
                          "_key": "workshop:%s:%s" % (shop["slug"], key)})
    return found


def _references(project: str, root) -> tuple:
    """`(sheet, owner, list)`: whether the project has a sheet, who owns the reference list and the list."""
    proj = projects.get(project)
    if brandsheet.declared(proj) is None:
        return False, None, []
    try:
        resolved = brandsheet.resolve(project)
    except GimgError:
        return False, None, []
    refs = (resolved.get("acceptance") or {}).get("references") or []
    owner = (resolved.get("origin", {}).get(FIELD) or {}).get("project") if refs or FIELD in resolved.get("origin", {}) else None
    return True, owner, [r for r in refs if isinstance(r, str)]


def listing(project: str) -> dict:
    proj = projects.get(project)
    root = proj["root"]
    sheet, owner, refs = _references(project, root)
    version = None
    if sheet:
        try:
            version = sheetedit.file_version(project)
        except GimgError:
            sheet = False
    found = []
    data = _manifest(proj)
    try:
        records = orders.list_orders(project, skip_corrupt=True)
    except _SKIP:
        records = []
    for order in records:
        try:
            files = _delivered(proj, order, data, root)
        except _SKIP:
            files = []
        has_root = False
        for rel, source in files:
            item = _entry(root, rel, source)
            if item and item["exists"]:
                has_root = has_root or source == "delivered"
                item["order"] = {"profile": order["profile"], "key": order["key"], "attempt": order.get("chosen")}
                score = _score(order, order.get("chosen"))
                if score is not None and source == "delivered":
                    item["score"] = score
                found.append(item)
    found += [e for e in _workshop(proj, project, root) if e]
    own_root = Path(root)
    owner_root = Path(projects.get(owner)["root"]) if owner else own_root
    for rel in refs:
        item = _entry(owner_root, rel, "reference", owner_root)
        if item:
            item["reference"] = "own" if owner == project else "inherited"
            if owner != project:
                item["referenceProject"] = owner
            else:
                item["referenceProject"] = project
            found.append(item)
    delivered_orders = {(e["order"]["key"], e["order"]["profile"]) for e in found if e.get("order")
                        and e["source"] == "delivered"}
    for order in records:
        if order.get("chosen") is not None and (order["key"], order["profile"]) not in delivered_orders:
            found.append({"path": None, "source": "chosen", "inside": False, "exists": True, "referable": False,
                          "reference": None, "_key": "chosen:%s:%s" % (order["profile"], order["key"]),
                          "order": {"profile": order["profile"], "key": order["key"], "attempt": order["chosen"]},
                          **({"score": s} if (s := _score(order, order["chosen"])) is not None else {})})
    merged = {}
    for item in found:
        first = merged.get(item["_key"])
        if first is None:
            merged[item["_key"]] = item
        elif item["source"] == "reference" and not first["reference"]:
            first["reference"] = item["reference"]
            first["referenceProject"] = item["referenceProject"]
    out = []
    for item in merged.values():
        item.pop("_key")
        if not item.get("reference"):
            item.pop("referenceProject", None)
        out.append(item)
    return {"sheet": sheet, "fileVersion": version,
            "references": {"own": bool(sheet and owner == project), "project": owner}, "resources": out}


def _own_references(project: str):
    """The own reference list of the project, or None (inherited)."""
    _, own = sheetedit.own_sheet(project)
    value = (own.get("acceptance") or {}).get("references")
    return list(value) if isinstance(value, list) else None


def change_reference(project: str, action: str, path=None, base=None, dry_run: bool = False, lang=None) -> dict:
    if action not in ACTIONS:
        raise GimgError("api.bad_param", name="action")
    proj = projects.get(project)
    if action == "inherit":
        if not brandsheet.resolve(project)["chain"][1:]:
            raise GimgError("resources.no_parent", project=project)
        return sheetedit.edit(project, base, unset=[FIELD], dry_run=dry_run, lang=lang)
    rel = paths.check_relative(path)
    own = _own_references(project)
    if own is None:
        sheet = brandsheet.resolve(project)
        current = list((sheet.get("acceptance") or {}).get("references") or [])
    else:
        current = own
    if action == "add":
        target = paths.inside(proj["root"], rel)
        if not target.is_file():
            raise GimgError("resources.not_found", path=rel)
        if target.suffix.lower() not in RASTER:
            raise GimgError("resources.not_image", path=rel)
        if own is not None and rel in own:
            raise GimgError("resources.already_reference", path=rel)
        # an inherited list is replaced by the own one (Q-47): the new file alone
        value = [rel] if own is None and proj and _inherited(project) else current + [rel]
    else:
        if rel not in current:
            raise GimgError("resources.not_reference", path=rel)
        value = [r for r in current if r != rel] if own is not None else []
    return sheetedit.edit(project, base, set={FIELD: value}, dry_run=dry_run, lang=lang)


def _inherited(project: str) -> bool:
    origin = brandsheet.resolve(project).get("origin", {}).get(FIELD)
    return bool(origin and origin["project"] != project)

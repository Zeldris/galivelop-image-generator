"""The linked workshop (docs/interfaz/marca.md §2.7): the strip of steps of a brand order, from the evidence on disk.

``generate``, ``choose``, the piece type's ``workshop`` list (in the sheet's order) and ``deliver``. Nothing is stored: each
step is ``done`` when what it leaves behind exists, ``current`` when it is the first that is not, and ``blocked`` (with a
``reason`` ``{"key", "params"}``) when something earlier is missing. Delivering only waits for ``choose``."""
from . import brand, brandsheet, brandshop, orders
from .errors import GimgError

def _draft_name(order: dict, drafts: list, attempt_id) -> str:
    """The slug the workshop steps work on: that of a draft already linked to the order (the one of `attempt_id` first, then
    the most complete and recent), else the last segment of the key; if an unrelated draft has it, ``<seg>-<profile>``,
    ``<seg>-<profile>-2``..., so a matte never wipes another brand. "" if the key gives no slug."""
    mine = [d for d in drafts if d["link"] is not None
            and (d["link"]["profile"], d["link"]["key"]) == (order["profile"], order["key"])]
    if mine:
        return max(mine, key=lambda d: (d["link"]["attempt"] == attempt_id, len(d["files"]), d["modified"]))["slug"]
    seg = brand.slugify(order["key"].rsplit("/", 1)[-1])
    taken = {d["slug"] for d in drafts}
    name = seg[:60].rstrip("-")  # 60: the limit of `brandshop.slug_of`
    tail = "-" + brand.slugify(order["profile"])[:30].rstrip("-")
    number = 1
    while name and name in taken:
        suffix = tail if number == 1 else "%s-%d" % (tail, number)
        name = seg[:60 - len(suffix)].rstrip("-") + suffix
        number += 1
    return name


def _has_image(project: str, order: dict, attempt: dict) -> bool:
    try:
        return orders.attempt_image(project, order["key"], order["profile"], attempt).is_file()
    except GimgError:
        return False


def steps(project: str, order: dict, delivery: dict | None):
    """The ``steps`` of `order` (`delivery`: its `gimg.delivery.status`), or None when it is not a brand order of a piece
    type of the project's resolved sheet (a broken sheet is None too: it must not hide the order)."""
    if order.get("mode") != "brand" or not order.get("piece"):
        return None
    try:
        spec = brandsheet.resolve(project).get("pieceTypes", {}).get(order["piece"])
        if spec is None:
            return None
        drafts = brandshop.listing(project)
    except GimgError:
        return None
    chosen = order["chosen"]
    attempt = next((a for a in order["attempts"] if a["id"] == chosen), None)
    linked = [d["files"] for d in drafts if d["link"] is not None and chosen is not None
              and (d["link"]["profile"], d["link"]["key"], d["link"]["attempt"]) == (order["profile"], order["key"], chosen)]
    workshop = spec.get("workshop", [])
    done = {"generate": any(_has_image(project, order, a) for a in order["attempts"]),
            "choose": chosen is not None,
            "deliver": chosen is not None and delivery is not None and delivery["root"] is not None}
    for step in workshop:
        if step == "crop":
            done[step] = attempt is not None and bool(attempt.get("derivedFrom"))
        else:
            done[step] = any(all(f in files for f in brandshop.STEP_FILES[step]) for files in linked)
    name = _draft_name(order, drafts, chosen)

    out, pending = [], None
    for step in ("generate", "choose", *workshop, "deliver"):
        item = {"id": step}
        reason = None
        if done[step]:
            item["state"] = "done"
        else:
            if step == "deliver":
                reason = None if done["choose"] else {"key": "steps.after_choose", "params": {}}
            else:
                reason = None if pending is None else {"key": "steps.after_%s" % pending, "params": {}}
            item["state"] = "current" if reason is None else "blocked"
            pending = pending or step
        if reason is not None:
            item["reason"] = reason
        if step != "generate" and chosen is not None:
            item["attempt"] = chosen
        if step in workshop and name:
            item["name"] = name
        out.append(item)
    return out

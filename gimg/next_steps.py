"""The linked workshop (docs/interfaz/marca.md §2.7): the strip of steps of a brand order, from the evidence on disk.

``generate``, ``choose``, the piece type's ``workshop`` list (in the sheet's order) and ``deliver``. Nothing is stored: each
step is ``done`` when what it leaves behind exists, ``current`` when it is the first that is not, and ``blocked`` (with a
``reason`` ``{"key", "params"}``) when something earlier is missing. Delivering only waits for ``choose``."""
import shutil

from . import brand, brandsheet, brandshop, doctor, orders
from .errors import GimgError

# workshop step -> tools of `doctor.TOOLS` it cannot run without; crop, matte and trace are stdlib, so none today
STEP_TOOLS = {}
_LINKED_FILE = {"matte": "emblema-alpha.png", "trace": "emblema.svg"}


def _has_image(project: str, order: dict, attempt: dict) -> bool:
    try:
        return orders.attempt_image(project, order["key"], order["profile"], attempt).is_file()
    except GimgError:
        return False


def _missing_tool(step: str):
    for tool in STEP_TOOLS.get(step, ()):
        if shutil.which(tool) is None:
            _flag, apt, pacman = doctor.TOOLS[tool]
            return {"key": "steps.tool_missing", "params": {"tool": tool, "apt": apt, "pacman": pacman}}
    return None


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
            done[step] = any(_LINKED_FILE[step] in files for files in linked)
    name = brand.slugify(order["key"].rsplit("/", 1)[-1])[:60].rstrip("-")  # 60: the limit of `brandshop.slug_of`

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
                reason = _missing_tool(step)
                if reason is None and pending is not None:
                    reason = {"key": "steps.after_%s" % pending, "params": {}}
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

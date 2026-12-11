"""Failures and troubleshooting of brand orders (0.8.0, step 3; `docs/plan/fm.md`, `docs/interfaz/marca.md` 2.5).

Only brand orders (``mode: brand``) count failures; free ones never do, and neither does a technical failure of the engine
or a cancellation. ``order.json`` carries, written by the generator (a client cannot set them):

- ``failures``: ``{count, limit, reasons}``. A failed batch adds one (`fail_batch` = "Ninguno vale"; `orders.mark` when the
  person discards every attempt of a batch; `fail_on_score` counts, with a calibrated grade, a batch with an attempt
  graded under 5 and none reaching it, once per batch).
  An attempt scoring `orders.RESET_SCORE` or more (`reset_on_score`), a new subject (`orders.apply_changes`) or a
  troubleshooting row (`add_row`) put it back to zero. An old order without the key has no failures.
- ``troubleshooting``: ``{rows, extendPending, extendUsed, extensions}``. The rows are data (``{piece, key, problem, attempts, redesign,
  terms, at, by}`` plus ``profile``); `list_rows` gathers those of a project and writes the Markdown (`markdown_path`).

An order is **blocked** when ``count >= limit`` (3 unless ``brand.failureLimit`` says otherwise) and it is still brand:
`check_open` and `admit` refuse a new batch (``order.troubleshooting``) and its queued entries are *held*
(`held_entry`; the worker never starts them, see `queue._first_queued`). A row, a subject change, a good score or switching
the order to free end the block. `extend` allows one batch more while blocked; its entries carry ``extended`` and are not held, and the
extension is noted (``extensions``). Only one extension per failure cycle (``extendUsed``; a cycle ends when the counter
goes to zero).

`view` is the order as the API and the CLI show it: ``failures`` with its defaults and ``troubleshooting`` as
``{state: open|blocked|extended, row?}`` (the stored rows stay in the file).
"""
from __future__ import annotations

import copy
import re

from . import i18n, orders, paths, projects
from .errors import GimgError, PathError

_ROW_FIELDS = ("key", "profile", "problem", "attempts", "redesign", "terms", "by")
_MAX_TERMS = 30


def _failures(project: str, order: dict) -> dict:
    """The order's counter with its defaults. ``limit`` is the project's as it is configured now; the stored one (what it
    was at the last failure) only stands in when the project cannot be read."""
    stored = order.get("failures") if isinstance(order.get("failures"), dict) else {}
    try:
        limit = orders.failure_limit(project)
    except GimgError:
        limit = stored.get("limit", orders.FAILURE_LIMIT)
    return {"count": stored.get("count", 0), "limit": limit,
            "reasons": list(stored.get("reasons", []))}


def is_blocked(project: str, order: dict) -> bool:
    """A brand order whose counter reached its limit."""
    record = _failures(project, order)
    return order.get("mode") == "brand" and record["count"] >= record["limit"]


def _stored(order: dict) -> dict:
    stored = order.get("troubleshooting")
    return stored if isinstance(stored, dict) else {}


def state_of(project: str, order: dict) -> str:
    """``open``, ``blocked`` or ``extended`` (blocked, with one more batch allowed and not yet used)."""
    if not is_blocked(project, order):
        return "open"
    return "extended" if _stored(order).get("extendPending") else "blocked"


def view(project: str, order: dict) -> dict:
    """The order with ``failures`` filled in and ``troubleshooting`` as ``{state, row?}`` (a copy)."""
    out = dict(order)
    out["failures"] = _failures(project, order)
    out["troubleshooting"] = _state_view(project, order)
    return out


def _state_view(project: str, order: dict) -> dict:
    rows = _stored(order).get("rows") or []
    got = {"state": state_of(project, order)}
    if _stored(order).get("extendUsed"):
        got["extensionUsed"] = True
    if rows:
        got["row"] = copy.deepcopy(rows[-1])
    return got


def _blocked_error(project: str, order: dict) -> GimgError:
    record = _failures(project, order)
    return GimgError("order.troubleshooting", order=order["key"], profile=order["profile"], count=record["count"],
                     limit=record["limit"])


def check_open(project: str, key: str, profile: str) -> None:
    """``order.troubleshooting`` if the order is blocked and has no extension to use; an order that does not exist is open."""
    order = orders.peek(project, key, profile)
    if order is not None and is_blocked(project, order) and not _stored(order).get("extendPending"):
        raise _blocked_error(project, order)


def admit(project: str, key: str, profile: str) -> bool:
    """A new batch is going to be queued: ``False`` if the order is open; ``True`` if it is blocked and uses its pending
    extension (consumed here); ``order.troubleshooting`` if blocked without one."""
    order = orders.peek(project, key, profile)
    if order is None:
        return False
    if not is_blocked(project, order):
        if _stored(order).get("extendPending"):
            _drop_unused_extension(project, key, profile)
        return False

    def change(current):
        if not is_blocked(project, current):
            return False
        stored = current.setdefault("troubleshooting", {})
        if not stored.get("extendPending"):
            raise _blocked_error(project, current)
        stored["extendPending"] = False
        return True

    return orders._modify(project, key, profile, change)


def _drop_unused_extension(project: str, key: str, profile: str) -> None:
    """An extension allowed before the configured limit was raised: the order is open without it, so it must not wait for
    the new limit, and the person may allow one again there."""
    def change(order):
        if not is_blocked(project, order) and _stored(order).get("extendPending"):
            _stored(order).update(extendPending=False, extendUsed=False)

    orders._modify(project, key, profile, change)


def restore_extension(project: str, key: str, profile: str) -> None:
    """`admit` consumed the extension but what came after failed (best effort): it is pending again."""
    def change(order):
        if is_blocked(project, order):
            _stored(order)["extendPending"] = True

    try:
        orders._modify(project, key, profile, change)
    except (GimgError, OSError):
        pass


def note_extension(project: str, key: str, profile: str, batch_id: int) -> None:
    """The batch `batch_id` is the one an extension allowed: noted in the extension."""
    def change(order):
        extensions = _stored(order).get("extensions")
        if extensions:
            extensions[-1]["batch"] = batch_id

    orders._modify(project, key, profile, change)


def held_entry(entry: dict):
    """``"troubleshooting"`` if the queued `entry` belongs to a blocked brand order (and is not the extension's, nor of the
    batch whose grade failure reached the limit), else ``None``."""
    if entry.get("state") != "queued" or entry.get("mode") != "brand" or entry.get("extended") is True:
        return None
    order = orders.peek(entry["project"], entry["key"], entry["profile"])
    if order is None or not is_blocked(entry["project"], order):
        return None
    return None if _blocked_by_its_batch(entry["project"], order, entry) else "troubleshooting"


def _blocked_by_its_batch(project: str, order: dict, entry: dict) -> bool:
    """The limit was reached only with the grade failure of the entry's own batch, which a good attempt of it still takes
    back: that batch runs to its end."""
    batch = (entry.get("batch") or {}).get("id")
    record = _failures(project, order)
    return (batch is not None and record["count"] == record["limit"]
            and any(r.get("batch") == batch and r.get("trait") == "score" for r in record["reasons"]))


def fail_batch(project: str, key: str, profile: str, batch_id, reason) -> dict:
    """"Ninguno vale": the batch failed. Discards its attempts, marks the batch ``failed`` with the `reason` (``{trait, text?}``,
    ``order.reason_invalid``) and counts one failure. A batch of drafts is only discarded: drafts are never a failure
    (Q-29). Returns ``{failures, troubleshooting}``. Errors: ``order.not_brand``,
    ``order.batch_unknown``, ``order.batch_failed`` (already counted), ``order.discard_chosen``."""
    reason = orders.check_reason(project, reason, required=True)

    def change(order):
        if order.get("mode") != "brand":
            raise GimgError("order.not_brand", order=key, profile=profile)
        found = [b for b in order.get("batches", ()) if type(batch_id) is int and b["id"] == batch_id]
        if not found:
            raise GimgError("order.batch_unknown", id=str(batch_id), order=key, profile=profile)
        if found[0].get("failed"):
            raise GimgError("order.batch_failed", id=batch_id)
        mine = [a for a in order["attempts"] if a.get("batch") == batch_id]
        if any(a["id"] == order["chosen"] for a in mine):
            raise GimgError("order.discard_chosen", attempt=order["chosen"])
        for item in mine:
            orders.set_state(project, key, profile, item, "discarded")
        drafts = found[0].get("draft") is True or (mine and all(a.get("draft") is True for a in mine))
        if not drafts:
            found[0].update(failed=True, reason=dict(reason))
            orders.count_batch_failure(order, project, batch_id, reason=reason)  # once, also if it counted for its grade
        return {"failures": _failures(project, order), "troubleshooting": _state_view(project, order)}

    def touched(order):
        return [a["id"] for a in order["attempts"] if type(batch_id) is int and a.get("batch") == batch_id]

    return orders.modify_moving(project, key, profile, touched, change)


def _grade_value(score):
    """The number of a `score` (``{"value": n}``), or ``None``."""
    value = (score or {}).get("value") if isinstance(score, dict) else None
    return value if type(value) in (int, float) else None


def _is_good(score) -> bool:
    value = _grade_value(score)
    return value is not None and value >= orders.RESET_SCORE


def reset_on_score(project: str, key: str, profile: str, score, attempt_id: int | None = None) -> bool:
    """A finished attempt with `score` (``{"value": n}``) of `orders.RESET_SCORE` or more puts the counter to zero, and the
    batch of `attempt_id` is no longer failed by grade (``scoreFailed``). Returns whether it changed something (best effort
    for the worker: the caller ignores errors)."""
    if not _is_good(score):
        return False
    order = orders.peek(project, key, profile)
    if order is None:
        return False
    batch = next((a.get("batch") for a in order["attempts"] if a["id"] == attempt_id), None)
    marked = any(b["id"] == batch and b.get("scoreFailed") for b in order.get("batches", ()))
    if not marked and not order.get("failures", {}).get("count"):
        return False

    def change(current):
        for record in current.get("batches", ()):
            if record["id"] == batch:
                record.pop("scoreFailed", None)
        orders.reset_failures(current)

    orders._modify(project, key, profile, change)
    return True


def fail_on_score(project: str, key: str, profile: str, attempt_id: int, score) -> bool:
    """A finished attempt of a brand order with a grade under `orders.RESET_SCORE` is a failure if the grade of the project
    is calibrated (``brand.gradeCalibrated``; otherwise it is only informative) and no attempt of its batch reaches that
    grade, at most one per batch (``scoreFailed`` in its ``batches`` record; a batch already failed by hand does not count
    twice). A good attempt that comes later takes it back (`reset_on_score`). The reason is ``{trait: "score", text:
    "<grade>"}``. Returns whether it counted (best effort for the worker: the caller ignores errors)."""
    value = _grade_value(score)
    if value is None or value >= orders.RESET_SCORE or not orders._discard_config(project)[0]:
        return False

    def change(order):
        if order.get("mode") != "brand":
            return False
        batch = orders._attempt(order, attempt_id).get("batch")
        record = next((b for b in order.get("batches", ()) if type(batch) is int and b["id"] == batch), None)
        if record is None or record.get("failed") or record.get("scoreFailed"):
            return False
        if any(_is_good(a.get("score")) for a in order["attempts"] if a.get("batch") == batch):
            return False
        record["scoreFailed"] = True
        orders.add_failure(order, project, batch=batch, attempt=attempt_id, reason={"trait": "score", "text": "%.1f" % value})
        return True

    return orders._modify(project, key, profile, change)


def extend(project: str, key: str, profile: str) -> dict:
    """"Una tanda más" for a blocked order, noted in ``troubleshooting.extensions``. Returns ``{failures, troubleshooting}``.
    Only one per failure cycle (``extendUsed``, cleared when the counter goes to zero: row, good score, new subject).
    Errors: ``order.not_blocked`` (the order is not blocked), ``order.extend_pending`` (one is already waiting to be used),
    ``order.extend_used`` (the cycle already used its extension)."""
    def change(order):
        if not is_blocked(project, order):
            raise GimgError("order.not_blocked", order=key, profile=profile)
        stored = order.setdefault("troubleshooting", {})
        if stored.get("extendPending"):
            raise GimgError("order.extend_pending", order=key, profile=profile)
        if stored.get("extendUsed"):
            raise GimgError("order.extend_used", order=key, profile=profile)
        stored["extendPending"] = True
        stored["extendUsed"] = True
        stored.setdefault("extensions", []).append({"at": orders._now()})
        return {"failures": _failures(project, order), "troubleshooting": _state_view(project, order)}

    return orders._modify(project, key, profile, change)


def _row_text(body: dict, name: str, required: bool, maximum: int):
    """The text `name` of `body`, stripped; blank is the same as absent (``None``, or ``api.bad_param`` if `required`)."""
    value = body.get(name)
    if value is None and not required:
        return None
    if not isinstance(value, str) or (required and not value.strip()) or len(value) > maximum:
        raise GimgError("api.bad_param", name=name)
    return value.strip() or None


def _row(project: str, body, order: dict) -> dict:
    """The row to store from a request `body`, checked against the `order` it belongs to."""
    if not isinstance(body, dict):
        raise GimgError("api.bad_param", name="body")
    for name in body:
        if name not in _ROW_FIELDS:
            raise GimgError("api.bad_param", name=name)
    problem = _row_text(body, "problem", True, 4000)
    redesign = _row_text(body, "redesign", False, 4000) or ""
    by = _row_text(body, "by", False, 80) or "person"
    attempts = body.get("attempts", [])
    if not isinstance(attempts, list) or any(type(a) is not int for a in attempts):
        raise GimgError("api.bad_param", name="attempts")
    known = {a["id"] for a in order["attempts"]}
    for number in attempts:
        if number not in known:
            raise GimgError("order.attempt_unknown", attempt=number, order=order["key"], profile=order["profile"])
    terms = body.get("terms", [])
    if (not isinstance(terms, list) or len(terms) > _MAX_TERMS
            or any(not isinstance(t, str) or not t.strip() or len(t) > 80 for t in terms)):
        raise GimgError("api.bad_param", name="terms")
    return {"piece": order.get("piece"), "key": order["key"], "profile": order["profile"], "problem": problem,
            "attempts": list(attempts), "redesign": redesign, "terms": [t.strip() for t in terms], "at": orders._now(),
            "by": by}


def add_row(project: str, body) -> dict:
    """``POST /api/projects/{p}/troubleshooting``: store a troubleshooting row in its order (``body``: ``key``, ``profile``,
    ``problem``, and optionally ``attempts``, ``redesign``, ``terms``, ``by``); the order's counter goes to zero and what it
    held is released. Returns the row. The Markdown is generated again (`write_markdown`)."""
    projects.get(project)
    if not isinstance(body, dict):
        raise GimgError("api.bad_param", name="body")
    key, profile = body.get("key"), body.get("profile")
    if not isinstance(key, str):
        raise GimgError("api.bad_param", name="key")
    if not isinstance(profile, str):
        raise GimgError("api.bad_param", name="profile")

    def change(order):
        if order.get("mode") != "brand":
            raise GimgError("order.not_brand", order=key, profile=profile)
        row = _row(project, body, order)
        stored = order.setdefault("troubleshooting", {})
        stored.setdefault("rows", []).append(row)
        stored["extendPending"] = False
        orders.reset_failures(order)
        return copy.deepcopy(row)

    row = orders._modify(project, key, profile, change)
    write_markdown(project)
    return row


def list_rows(project: str) -> list:
    """The rows of every order of the project, oldest first."""
    rows = []
    for order in orders.list_orders(project, skip_corrupt=True):
        rows += copy.deepcopy(_stored(order).get("rows") or [])
    return sorted(rows, key=lambda r: (r.get("at", ""), r.get("key", ""), r.get("profile", "")))


def _word(term: str, text: str) -> bool:
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE) is not None


def known_terms(project: str, subject: str) -> list:
    """``[{term, row}]``: the terms of the project's rows that appear (whole word, any case) in `subject`."""
    found, seen = [], set()
    for row in list_rows(project):
        for term in row.get("terms", ()):
            if term.lower() not in seen and _word(term, subject):
                seen.add(term.lower())
                found.append({"term": term, "row": row})
    return found


def markdown_path(project: str):
    """Where the generated Markdown goes: ``brand.troubleshootingMarkdown`` of the project config (inside its root), else
    ``troubleshooting.md`` in the project's data folder."""
    proj = projects.get(project)
    rel = (proj["config"].get("brand") or {}).get("troubleshootingMarkdown")
    if rel:
        return paths.inside(proj["root"], rel)
    return paths.project_data_dir(project) / "troubleshooting.md"


def markdown(project: str, lang: str | None = None) -> str:
    t = lambda key, **kw: i18n.t("troubleshooting.md." + key, lang, **kw)  # noqa: E731
    lines = ["# " + t("title", project=project), "", t("generated"), ""]
    rows = list_rows(project)
    if not rows:
        lines.append(t("none"))
    for row in rows:
        lines += ["## %s (%s) · %s" % (row["key"], row["profile"], row["at"]), "",
                  "- **%s:** %s" % (t("problem"), row["problem"]),
                  "- **%s:** %s" % (t("attempts"), ", ".join(str(a) for a in row["attempts"]) or "-"),
                  "- **%s:** %s" % (t("redesign"), row["redesign"] or "-"),
                  "- **%s:** %s" % (t("terms"), ", ".join("`%s`" % x for x in row["terms"]) or "-"),
                  "- **%s:** %s" % (t("by"), row["by"]), ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def write_markdown(project: str, lang: str | None = None):
    """Write `markdown` to `markdown_path`; a file that cannot be written is not a failure of the row (best effort)."""
    from . import fsutil
    path = markdown_path(project)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fsutil.write_bytes_atomic(path, markdown(project, lang).encode("utf-8"))
    except (OSError, GimgError, PathError):  # best effort: another order's corrupt file or a bad path is not the row's failure
        return None
    return path

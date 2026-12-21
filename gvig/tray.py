"""The agent tray store (0.11.0, step 1; `docs/plan/fm.md` point 11, `docs/interfaz/marca.md` 2.9).

Tasks that need judgement (a subject, a verdict, a redesign, a choice, a first sheet) wait here, per project, for an
answerer (Claude, Ollama or the person). The contract of a task is `gvig/schemas/agent-task.schema.json`.

Data file: ``<data>/projects/<project>/tray.json`` (next to ``troubleshooting.md``), ``{"schemaVersion": 1, "tasks": [...]}``,
written whole with `fsutil.write_json` under `fsutil.lock`. A missing file is an empty tray.

States: ``pending`` -> `answer` -> ``answered`` -> `mark_applied` -> ``applied``; `reject` takes an ``answered`` task back to
``pending`` (the reason is kept in ``rejection``, the old answer is dropped); `expire` ends a ``pending`` or ``answered``
task whose order changed. ``applied`` and ``expired`` are final; an ``answered`` one is not answered again until rejected.

Errors: ``tray.unknown_task``, ``tray.bad_type``, ``tray.bad_file`` (a hand-edited ``tray.json`` with an entry lacking ``id`` or ``state``), ``tray.bad_task`` (the task does not fit the schema),
``tray.invalid_answer`` (``reason``: what the type's answer definition refuses), ``tray.not_pending`` (answering a task
that is not pending), ``tray.not_answered`` (reject or apply a task that is not answered), ``tray.closed`` (expire a final one),
``tray.order_required`` (a type with an order asked without one), ``tray.expired`` (answering a task whose order changed),
``tray.sheet_exists`` (asking for a first sheet when the project already has a usable one).

Creating and expiring (step 3): `ask` builds a task from the order (question and `context` are filled in, `context.stamp`
is the order's state when it was asked); `refresh` expires the ``pending`` tasks whose order changed (its stamp
differs, or it is gone) and the ``sheet`` ones once the sheet exists. An ``answered`` task is never expired by it: `list_tasks`
marks it ``changed: true`` (computed, not stored) and the person decides. A task without ``context.stamp`` (added with `add`)
is never expired by an order change.
"""
from __future__ import annotations

import copy

from . import brandsheet, failures, fsutil, grade, i18n, orders, paths, projects, schema
from .errors import GvigError

TYPES = {"subject": "answerSubject", "judgment": "answerJudgment", "redesign": "answerRedesign",
         "choice": "answerChoice", "sheet": "answerSheet"}
ANSWERERS = ("claude", "ollama", "person")
_VERSION = 1


def tray_path(project: str):
    """The tray file of `project` (the project must exist)."""
    projects.get(project)
    return paths.project_data_dir(project) / "tray.json"


def _usable_order(order) -> bool:
    """No ``order`` at all, or a ``{key, profile}`` of strings."""
    return order is ... or (isinstance(order, dict) and isinstance(order.get("key"), str)
                            and isinstance(order.get("profile"), str))


def _read(path) -> list:
    data = fsutil.read_json(path, {"schemaVersion": _VERSION, "tasks": []})
    tasks = data["tasks"] if isinstance(data, dict) and isinstance(data.get("tasks"), list) else []
    for task in tasks:  # a hand-edited file: an entry without a usable id or state is a clear error, not a KeyError
        if not (isinstance(task, dict) and type(task.get("id")) is int and isinstance(task.get("state"), str)
                and task.get("type") in TYPES and _usable_order(task.get("order", ...))):
            raise GvigError("tray.bad_file", path=str(path))
    return tasks


def _write(path, tasks: list) -> None:
    fsutil.write_json(path, {"schemaVersion": _VERSION, "tasks": tasks})


def _modify(project: str, change):
    """Read-modify-write under the lock; `change(tasks)` returns the result and may raise (nothing is written then)."""
    path = tray_path(project)
    with fsutil.lock(path):
        tasks = _read(path)
        result = change(tasks)
        _write(path, tasks)
        return copy.deepcopy(result)


class _Unchanged(Exception):
    """Raised by a `_modify` change that leaves the tasks as they were: nothing is written."""

    def __init__(self, task):
        super().__init__()
        self.task = task


def _find(tasks: list, task_id) -> dict:
    for task in tasks:
        if type(task_id) is int and task["id"] == task_id:
            return task
    raise GvigError("tray.unknown_task", id=str(task_id))


def check_answer(kind: str, answer) -> None:
    """``tray.invalid_answer`` unless `answer` fits the definition `kind` names in the task schema."""
    if kind not in TYPES:
        raise GvigError("tray.bad_type", type=str(kind))
    sch = schema.load_schema("agent-task")
    found = schema.validate(answer, {"$ref": "#/$defs/" + TYPES[kind], "$defs": sch["$defs"]})
    if found:
        raise GvigError("tray.invalid_answer", reason="; ".join(schema.format_error(e) for e in found))


def add(project: str, type: str, question: str, order: dict | None = None, context: dict | None = None) -> dict:
    """Queue a task. A pending task of the same `type` and `order` already there is returned instead (no duplicates)."""
    if type not in TYPES:
        raise GvigError("tray.bad_type", type=str(type))

    def change(tasks):
        for task in tasks:
            if task["state"] == "pending" and task["type"] == type and task.get("order") == order:
                raise _Unchanged(task)
        task = {"schemaVersion": _VERSION, "id": max((t["id"] for t in tasks), default=0) + 1, "type": type,
                "state": "pending", "question": question, "createdAt": orders._now()}
        if order is not None:
            task["order"] = copy.deepcopy(order)
        if context is not None:
            task["context"] = copy.deepcopy(context)
        found = schema.validate(task, schema.load_schema("agent-task"))
        if found:
            raise GvigError("tray.bad_task", reason="; ".join(schema.format_error(e) for e in found))
        tasks.append(task)
        return task

    try:
        return _modify(project, change)
    except _Unchanged as same:  # the pending duplicate: returned as it is, `tray.json` is not rewritten
        return copy.deepcopy(same.task)


def list_tasks(project: str, state: str | None = None) -> list:
    """The tasks of the project by id, only those in `state` if given. An ``answered`` task whose order changed since it
    was asked carries ``changed: true`` (computed here, never stored): it is warned about, not expired."""
    tasks = copy.deepcopy([t for t in _read(tray_path(project)) if state is None or t["state"] == state])
    for task in tasks:
        if task["state"] == "answered" and _stale(project, task):
            task["changed"] = True
    return tasks


def get(project: str, task_id) -> dict:
    return copy.deepcopy(_find(_read(tray_path(project)), task_id))


def answer(project: str, task_id, answer, by: str) -> dict:
    """Answer a pending task: `answer` is checked against its type, the task becomes ``answered``."""
    if by not in ANSWERERS:
        raise GvigError("tray.bad_answerer", by=str(by))

    refresh(project)  # an answer about an order that changed is refused

    def change(tasks):
        task = _find(tasks, task_id)
        if task["state"] == "expired":
            raise GvigError("tray.expired", id=task["id"])
        if task["state"] != "pending":
            raise GvigError("tray.not_pending", id=task["id"], state=task["state"])
        check_answer(task["type"], answer)
        task.update(state="answered", answer=copy.deepcopy(answer), answeredBy=by, answeredAt=orders._now())
        task.pop("rejection", None)
        return task

    return _modify(project, change)


def _answered(task: dict) -> dict:
    if task["state"] != "answered":
        raise GvigError("tray.not_answered", id=task["id"], state=task["state"])
    return task


def reject(project: str, task_id, reason: str) -> dict:
    """The person refuses an answered task: back to ``pending`` with ``rejection``; the answer is dropped."""
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        raise GvigError("api.bad_param", name="reason")

    def change(tasks):
        task = _answered(_find(tasks, task_id))
        for name in ("answer", "answeredBy", "answeredAt"):
            task.pop(name, None)
        task.update(state="pending", rejection=reason.strip())
        return task

    return _modify(project, change)


def mark_applied(project: str, task_id) -> dict:
    def change(tasks):
        task = _answered(_find(tasks, task_id))
        task["state"] = "applied"
        return task

    return _modify(project, change)


def expire(project: str, task_id) -> dict:
    """The order changed since the task was asked: a pending or answered task ends as ``expired``."""
    def change(tasks):
        task = _find(tasks, task_id)
        if task["state"] not in ("pending", "answered"):
            raise GvigError("tray.closed", id=task["id"], state=task["state"])
        task["state"] = "expired"
        return task

    return _modify(project, change)


_WITH_ORDER = ("subject", "judgment", "redesign", "choice")


def order_stamp(project: str, order: dict, kind: str | None = None) -> dict:
    """What changes when the order does: attempts (count and ids of the non-discarded ones), the chosen one, subject and
    prompt, failures counted and the troubleshooting state; the attempts' notes only for `kind` ``judgment``/``choice``
    (what those answerers read) or no kind. A task whose stamp lacks a key ignores it (see `_stale`)."""
    shown = failures.view(project, order)
    live = [a for a in order["attempts"] if a.get("state") != "discarded"]
    stamp = {"attempts": len(order["attempts"]), "failures": shown["failures"]["count"],
             "troubleshooting": shown["troubleshooting"]["state"], "ids": [a["id"] for a in live],
             "chosen": order.get("chosen"), "subject": order.get("subject"), "prompt": order.get("prompt")}
    if kind is None or kind in ("judgment", "choice"):
        stamp["notes"] = [a.get("note", "") for a in live]
    return stamp


def _sheet_summary(project: str, order: dict) -> dict:
    """The piece of the order and the vetoed groups of its sheet (empty without a usable sheet)."""
    try:
        sheet = brandsheet.resolve(project)
    except GvigError:
        return {}
    piece = order.get("piece")
    groups = (sheet.get("vetoes") or {}).get("groups") or []
    summary = {"vetoes": sorted(g["id"] for g in (groups.values() if isinstance(groups, dict) else groups))}
    if piece is not None:
        summary["piece"] = piece
        spec = (sheet.get("pieceTypes") or {}).get(piece)
        if spec:
            summary["pieceType"] = {k: spec[k] for k in ("label", "profile", "register") if k in spec}
    return summary


def _attempts_view(order: dict, keep) -> list:
    return [{"id": a["id"], "note": a.get("note", ""), "score": a.get("score")}
            for a in order["attempts"] if a.get("state") != "discarded" and keep(a)]


def _context(project: str, kind: str, order: dict) -> dict:
    """What the answerer needs to see for a task of `kind` about `order` (only what the order and the sheet hold)."""
    if kind == "subject":
        got = {k: order[k] for k in ("brief", "subject", "prompt", "cleanZone") if order.get(k) is not None}
        got["sheet"] = _sheet_summary(project, order)
    elif kind == "judgment":
        got = {"attempts": [dict(a, unmeasured=a["score"]["unmeasured"]) for a in _attempts_view(
            order, lambda a: isinstance(a.get("score"), dict) and a["score"].get("unmeasured"))]}
        for a in got["attempts"]:
            a.pop("score")
    elif kind == "redesign":
        got = {"failures": failures.view(project, order)["failures"]}
    else:
        got = {"attempts": _attempts_view(order, lambda a: isinstance(a.get("score"), dict)
                                          and isinstance(a["score"].get("value"), (int, float)) and a["score"]["value"] >= grade.PASS_SCORE)}  # one place for "good"
    got["stamp"] = order_stamp(project, order, kind)
    return got


def ask(project: str, type: str, question: str | None = None, order: dict | None = None, context: dict | None = None,
        lang: str | None = None) -> dict:
    """Queue a task the way the interface and `gvig agent ask` do: a type with an order needs it to exist, the question
    defaults to a sentence of the type and `context` is what `_context` reads from the order (the caller's extra keys stay)."""
    if type not in TYPES:
        raise GvigError("tray.bad_type", type=str(type))
    if question is not None and (not isinstance(question, str) or not question.strip()):
        raise GvigError("api.bad_param", name="question")
    question = question.strip() if question else i18n.t("tray.question." + type, lang)
    refresh(project)  # a stale pending task of the same type and order is expired first: `add` makes a fresh one
    if type == "sheet":
        if order is not None:
            raise GvigError("api.bad_param", name="order")
        try:
            brandsheet.resolve(project)
        except GvigError:
            pass
        else:
            raise GvigError("tray.sheet_exists", project=project)
        return add(project, type, question, None, context)
    if not isinstance(order, dict) or not isinstance(order.get("key"), str) or not isinstance(order.get("profile"), str):
        raise GvigError("tray.order_required", type=type)
    order = {"key": order["key"], "profile": order["profile"]}
    record = orders.get(project, order["key"], order["profile"])  # order.unknown if it does not exist
    return add(project, type, question, order, dict(context or {}, **_context(project, type, record)))


def _stale(project: str, task: dict) -> bool:
    if task["type"] == "sheet":
        try:
            brandsheet.resolve(project)
        except GvigError:
            return False  # unreadable, invalid or a broken `extends`: the sheet is not usable, the task stays
        return True
    stamp = (task.get("context") or {}).get("stamp")
    if stamp is None or "order" not in task:
        return False
    try:
        record = orders.get(project, task["order"]["key"], task["order"]["profile"])
    except GvigError as exc:
        return exc.code == "order.unknown"
    now = order_stamp(project, record)
    return any(now[k] != v for k, v in stamp.items() if k in now)  # a key the old stamp lacks is ignored


def refresh(project: str) -> list:
    """Expire the pending tasks whose order changed or is gone (a ``sheet`` one once the sheet exists); an ``answered``
    one is never expired here (see `list_tasks`, ``changed``). Returns the tasks it expired. Call it before listing or answering."""
    gone = []
    for task in _read(tray_path(project)):
        if task["state"] == "pending" and _stale(project, task):
            try:
                gone.append(expire(project, task["id"]))
            except GvigError as exc:
                if exc.code != "tray.closed":  # closed by someone else meanwhile
                    raise
    return gone


def count_pending(project: str) -> int:
    return sum(1 for t in _read(tray_path(project)) if t["state"] == "pending")


def _read_path(project: str):
    return tray_path(project).with_name("tray-read.json")


def mark_read(project: str, by: str) -> dict:
    """Note that `by` read the pending tasks of the project now (``gvig agent todo``); the tray itself is not touched."""
    if by not in ANSWERERS:
        raise GvigError("tray.bad_answerer", by=str(by))
    path = _read_path(project)
    mark = {"by": by, "at": orders._now()}
    with fsutil.lock(path):
        fsutil.write_json(path, mark)
    return dict(mark)


def last_read(project: str) -> dict | None:
    """``{by, at}`` of the last `mark_read`, or None if the tray was never read."""
    data = fsutil.read_json(_read_path(project), None)
    if isinstance(data, dict) and data.get("by") in ANSWERERS and isinstance(data.get("at"), str):
        return {"by": data["by"], "at": data["at"]}
    return None


def count_all() -> dict:
    """``{"total": n, "projects": {name: n}}``: pending tasks of every project (only projects with some are listed)."""
    per = {}
    for name in projects.list_projects():
        try:
            refresh(name)
            n = count_pending(name)
        except GvigError as exc:
            if exc.code != "tray.bad_file":  # a damaged tray of one project does not hide the others
                raise
            continue
        if n:
            per[name] = n
    return {"total": sum(per.values()), "projects": per}


def locate(task_id) -> str:
    """The project that has task `task_id`: ``tray.unknown_task`` if none, ``tray.ambiguous_task`` if several."""
    found = []
    for name in projects.list_projects():
        try:
            tasks = _read(tray_path(name))
        except GvigError as exc:
            if exc.code != "tray.bad_file":  # a damaged tray of one project does not hide the others
                raise
            continue
        if any(t["id"] == task_id for t in tasks):
            found.append(name)
    if not found:
        raise GvigError("tray.unknown_task", id=str(task_id))
    if len(found) > 1:
        raise GvigError("tray.ambiguous_task", id=str(task_id), projects=", ".join(sorted(found)))
    return found[0]

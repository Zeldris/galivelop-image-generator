"""The agent tray store (0.11.0, step 1; `docs/plan/fm.md` point 11, `docs/interfaz/marca.md` 2.9).

Tasks that need judgement (a subject, a verdict, a redesign, a choice, a first sheet) wait here, per project, for an
answerer (Claude, Ollama or the person). The contract of a task is `gimg/schemas/agent-task.schema.json`.

Data file: ``<data>/projects/<project>/tray.json`` (next to ``troubleshooting.md``), ``{"schemaVersion": 1, "tasks": [...]}``,
written whole with `fsutil.write_json` under `fsutil.lock`. A missing file is an empty tray.

States: ``pending`` -> `answer` -> ``answered`` -> `mark_applied` -> ``applied``; `reject` takes an ``answered`` task back to
``pending`` (the reason is kept in ``rejection``, the old answer is dropped); `expire` ends a ``pending`` or ``answered``
task whose order changed. ``applied`` and ``expired`` are final; an ``answered`` one is not answered again until rejected.

Errors: ``tray.unknown_task``, ``tray.bad_type``, ``tray.bad_task`` (the task does not fit the schema),
``tray.invalid_answer`` (``reason``: what the type's answer definition refuses), ``tray.not_pending`` (answering a task
that is not pending), ``tray.not_answered`` (reject or apply a task that is not answered), ``tray.closed`` (expire a final one).
"""
from __future__ import annotations

import copy

from . import fsutil, orders, paths, projects, schema
from .errors import GimgError

TYPES = {"subject": "answerSubject", "judgment": "answerJudgment", "redesign": "answerRedesign",
         "choice": "answerChoice", "sheet": "answerSheet"}
ANSWERERS = ("claude", "ollama", "person")
_VERSION = 1


def tray_path(project: str):
    """The tray file of `project` (the project must exist)."""
    projects.get(project)
    return paths.project_data_dir(project) / "tray.json"


def _read(path) -> list:
    data = fsutil.read_json(path, {"schemaVersion": _VERSION, "tasks": []})
    return data["tasks"] if isinstance(data, dict) and isinstance(data.get("tasks"), list) else []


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


def _find(tasks: list, task_id) -> dict:
    for task in tasks:
        if type(task_id) is int and task["id"] == task_id:
            return task
    raise GimgError("tray.unknown_task", id=str(task_id))


def check_answer(kind: str, answer) -> None:
    """``tray.invalid_answer`` unless `answer` fits the definition `kind` names in the task schema."""
    if kind not in TYPES:
        raise GimgError("tray.bad_type", type=str(kind))
    sch = schema.load_schema("agent-task")
    found = schema.validate(answer, {"$ref": "#/$defs/" + TYPES[kind], "$defs": sch["$defs"]})
    if found:
        raise GimgError("tray.invalid_answer", reason="; ".join(schema.format_error(e) for e in found))


def add(project: str, type: str, question: str, order: dict | None = None, context: dict | None = None) -> dict:
    """Queue a task. A pending task of the same `type` and `order` already there is returned instead (no duplicates)."""
    if type not in TYPES:
        raise GimgError("tray.bad_type", type=str(type))

    def change(tasks):
        for task in tasks:
            if task["state"] == "pending" and task["type"] == type and task.get("order") == order:
                return task
        task = {"schemaVersion": _VERSION, "id": max((t["id"] for t in tasks), default=0) + 1, "type": type,
                "state": "pending", "question": question, "createdAt": orders._now()}
        if order is not None:
            task["order"] = copy.deepcopy(order)
        if context is not None:
            task["context"] = copy.deepcopy(context)
        found = schema.validate(task, schema.load_schema("agent-task"))
        if found:
            raise GimgError("tray.bad_task", reason="; ".join(schema.format_error(e) for e in found))
        tasks.append(task)
        return task

    return _modify(project, change)


def list_tasks(project: str, state: str | None = None) -> list:
    """The tasks of the project by id, only those in `state` if given."""
    tasks = _read(tray_path(project))
    return copy.deepcopy([t for t in tasks if state is None or t["state"] == state])


def get(project: str, task_id) -> dict:
    return copy.deepcopy(_find(_read(tray_path(project)), task_id))


def answer(project: str, task_id, answer, by: str) -> dict:
    """Answer a pending task: `answer` is checked against its type, the task becomes ``answered``."""
    if by not in ANSWERERS:
        raise GimgError("tray.bad_answerer", by=str(by))

    def change(tasks):
        task = _find(tasks, task_id)
        if task["state"] != "pending":
            raise GimgError("tray.not_pending", id=task["id"], state=task["state"])
        check_answer(task["type"], answer)
        task.update(state="answered", answer=copy.deepcopy(answer), answeredBy=by, answeredAt=orders._now())
        task.pop("rejection", None)
        return task

    return _modify(project, change)


def _answered(task: dict) -> dict:
    if task["state"] != "answered":
        raise GimgError("tray.not_answered", id=task["id"], state=task["state"])
    return task


def reject(project: str, task_id, reason: str) -> dict:
    """The person refuses an answered task: back to ``pending`` with ``rejection``; the answer is dropped."""
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        raise GimgError("api.bad_param", name="reason")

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
            raise GimgError("tray.closed", id=task["id"], state=task["state"])
        task["state"] = "expired"
        return task

    return _modify(project, change)


def count_pending(project: str) -> int:
    return sum(1 for t in _read(tray_path(project)) if t["state"] == "pending")


def _read_path(project: str):
    return tray_path(project).with_name("tray-read.json")


def mark_read(project: str, by: str) -> dict:
    """Note that `by` read the pending tasks of the project now (``gimg agent todo``); the tray itself is not touched."""
    if by not in ANSWERERS:
        raise GimgError("tray.bad_answerer", by=str(by))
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
        n = count_pending(name)
        if n:
            per[name] = n
    return {"total": sum(per.values()), "projects": per}


def locate(task_id) -> str:
    """The project that has task `task_id`: ``tray.unknown_task`` if none, ``tray.ambiguous_task`` if several."""
    found = [name for name in projects.list_projects() if any(t["id"] == task_id for t in _read(tray_path(name)))]
    if not found:
        raise GimgError("tray.unknown_task", id=str(task_id))
    if len(found) > 1:
        raise GimgError("tray.ambiguous_task", id=str(task_id), projects=", ".join(sorted(found)))
    return found[0]

"""The queue worker: one process at a time (``<data>/worker.lock``, non-blocking flock).

Right after taking its lock the worker recovers the queue (`queue.recover_orphans`): holding the lock proves no
other worker is alive, so every ``running`` entry is dead and goes back to ``queued`` (``cancelled`` if a cancel was
requested), and the ``.pending-<entry>.png`` files of those entries are deleted (only theirs: cheaper than walking
every order, and a crash can only leave a pending file for an entry that was running).

Per entry: claim -> if an attempt with ``queueEntry == entry id`` already exists (crash after `add_attempt`), skip
the engine and finish ``done`` -> machine profile and limits again (the profile may have changed since enqueue) ->
resolve references (`paths.inside`, must be files; D25) -> engine -> metadata chunk in the PNG -> `orders.add_attempt` -> log line -> grade (brand entries) -> finish.

While the engine runs the entry shows its ``progress`` (the job's ``on_progress``, `queue.set_progress`) and ``preview`` (the
path the engine writes its preview to, `queue.set_preview`; the file appears when the engine makes it and is deleted with
the run). Both are best effort: a queue error there never fails the generation.

Metadata (F2.4): before the image is moved into place the worker writes a ``gvig`` text chunk into the pending PNG
(`png.add_text_chunk`; JSON with seed, steps, cfg, sampler, model, width, height, prompt, references as file names, engine and
engine version, and ``project``/``key``/``profile``). It lives here, not in the engines, so every engine gets it and it is
written once, atomically, on the file that is about to become the attempt's image. If it cannot be written (a PNG the engine
damaged) the attempt goes on without it and a line goes to stderr. The attempt also records ``command``, ``modelFiles`` and
``log`` (``attempts/q<entry>.log``, only if the log was kept) when the engine reports them.

Image: named after the queue entry id, unique across the generator. The engine writes
``attempts/.pending-<entry>.png``; the worker `os.replace`s it onto ``attempts/q<entry>.png`` and only then calls
`orders.add_attempt(..., entry_id=entry)`, idempotent per entry (the attempt records ``image`` and ``queueEntry``). A crash
at any point leaves either no attempt or one with its image, and a retry never duplicates it. The engine's ``.pending-<entry>.log`` is renamed to ``attempts/q<entry>.log`` right after the image. The pending file (with its
``.log`` and ``.preview.png``) is removed on every failure or cancel; if `add_attempt` fails the moved image is removed too.

Composition (F2.8, D28): after the chunk, `compose.plan_for` says whether there is anything to do (a ``compose`` in the
profile, or a ``targetWidth``/``targetHeight`` other than the raw size; a PNG whose size cannot be read counts as
something to do, so `render` says ``png.invalid``). With none, everything above is as before. With
one, the pending file goes to ``attempts/q<entry>.raw.png`` first (the generation is safe) and the attempt is registered
*before* composing, with ``raw`` and ``composeError`` ``compose.pending``: a SIGTERM or Ctrl-C half way through `render`
leaves the raw image and that attempt, and the next worker that takes the entry (`orders.attempt_for_entry`) composes
from the raw image instead of generating again. Then `compose.render` writes ``attempts/q<entry>.png`` (its temporary
folder is ``.compose-q<entry>-*``) and `orders.set_composed` records ``compose``. If `render` raises a `GvigError`, or any
other exception (``compose.unexpected``), the attempt keeps the raw image as its ``image`` and the real ``composeError``
``{code, params}``: the entry is ``done``, a ``worker.compose_failed`` line goes to stderr and `gvig compose` can fix it
later (it cannot be chosen meanwhile). A generation is never lost to a composition failure. Drafts are composed too.

Once the attempt exists nothing can fail the entry: the success log line and `queue.finish` are best effort (an
entry whose `finish` failed stays ``running`` and recovery deals with it), and no failure line is written. No
`finish` error ever stops `run()`.

Automatic discard (0.9.0): last, after the grade, the stop at 9 and the failure counter, a brand attempt graded under the
project's threshold is discarded if the project has it on (`orders.auto_discard`); best effort like the rest. A free attempt
of a project with a brand sheet is graded too, but only to inform (`orders.informative`): no stop, failure or discard.

Pause (`queue.is_paused`, ``<data>/queue.paused``): checked before every claim, so the image in progress is finished
and the worker exits (the service launches none while the mark is there; `queue resume` removes it and the next beat of
the service relaunches). A worker started while paused exits at once with 0 handled.

Low memory at start: an ``engine.low_memory`` raised by `generate` (the free-memory check before the engine starts,
so nothing ran) does not fail the entry. The entry stays ``running`` at the head with ``memoryWait`` (``freeMb``,
``neededMb``, ``sinceS``, ``limitS``) and the worker retries every ``lowMemoryRetryS`` (machine profile, default
`LOW_MEMORY_RETRY_S`) for up to ``lowMemoryWaitS`` (default `LOW_MEMORY_WAIT_S`). The wait sleeps in steps of at most
`WAIT_TICK_S` and stops on a cancel (the entry is ``cancelled``), on a pause (the entry goes back to ``queued``) or on a
signal like any other run. When the limit runs out the entry goes back to ``queued`` untouched, the queue is paused
(`queue.pause`, as `gvig queue pause`) and ``worker.low_memory_paused`` goes to stderr: the other entries are not
burnt one after the other. ``engine.watch_memory`` (memory running out half way) still fails the entry.

Ollama with models in memory: ``engine.ollama_loaded`` (another application let the GPU go but left its text model loaded, with
``engine.ollama`` ``abort``, or ``unload`` and the models did not go) waits in the same way, with the same two settings and the
same clock: an entry that alternates between lack of memory and Ollama does not start again. Meanwhile the entry has
``ollamaWait`` (``models``, a list of names; ``sinceS``, renewed every `WAIT_REFRESH_S`; ``limitS``), removed when the engine
says it starts (the job's ``on_start``). When the limit runs out the entry goes back to ``queued`` with that error, the queue is
paused and ``worker.ollama_paused`` goes to stderr. Nothing is unloaded here: that is the engine's, only with ``unload``.

The GPU of the machine (0.13.0): an engine with `resources` (the real one: ``gpu``; the fake one has none and never waits)
runs each attempt holding them (`grun`, `slots.hold`; the engine's own hold is nested in this one). While another program
has the GPU the entry stays ``running`` with ``gpuWait`` (``app``, ``pid`` and ``entry`` of the holder, ``None`` if its record
does not say it properly, and ``sinceS``) in place of any other wait, renewed every `GPU_WAIT_REFRESH_S`; the wait has
no limit, stops on a cancel, a pause or a signal as the one for memory (both are looked for once more when the GPU is taken,
before generating), and counts
neither for ``timeoutS`` nor for ``lowMemoryWaitS``. Between two retries for memory or Ollama the GPU is free. If it cannot be taken
because of an error (``engine.gpu_lock``: a broken ``resources.json``, a state folder without permission) nothing is
generated without it: the entry goes back to ``queued`` with that error, the queue is paused and
``worker.gpu_lock_paused`` goes to stderr.

Errors: the entry ``error`` is ``{"code", "params"}`` plus ``"errors"`` (schema errors as path/code/params)
when there are any (`queue.make_error`; render with `queue.error_text`):
a `GvigError` keeps its code, params and schema errors, `EngineTimeout` is ``engine.timeout``, an `EngineError` with a `code` keeps it, any other is
``engine.failed`` with ``{"message"}``, anything else ``worker.unexpected`` with ``{"message": "Type: msg"}``.
Log: one line for every attempt that fails (limits, references, engine, timeout) or succeeds; for failures
``app.error`` is the English rendering of that error (e.g. "the attempt asks for 99 steps ..."); a cancel writes no line.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import signal
import sys
import threading
import time
from pathlib import Path

from . import engine as engine_mod
from . import compose as compose_mod
from . import delivery, failures, fsutil, i18n, limits, log, orders, paths, png, projects, queue
from ._vendor.grun import doctor as grun_doctor
from ._vendor.grun import slots
from ._vendor.grun.errors import GrunError
from .errors import GvigError


LOCK_RETRY_S = 0.3  # how long `_single_worker` keeps trying the lock before it says another worker is alive
PROBE_GIVE_UP_S = 5.0  # a shared probe that outlasts this is a stuck process, not a probe: fail instead of spinning forever
COMPOSE_PENDING = {"code": "compose.pending", "params": {}}  # the attempt is registered, its composition not finished


LOW_MEMORY_RETRY_S = 60
LOW_MEMORY_WAIT_S = 1800
WAIT_TICK_S = 1.0
WAIT_REFRESH_S = 5.0  # how often ``ollamaWait`` is written again
GPU_WAIT_CHECK_S = 0.5  # while waiting for the GPU: how often a cancel or a pause is looked for
GPU_WAIT_REFRESH_S = 5.0  # ... and how often ``gpuWait`` is written again
HOLDER_TEXT_MAX = 80  # characters kept of each text of the holder's record
MAX_INT = 2 ** 53 - 1  # the largest whole number every JSON reader keeps exact
_sleep = time.sleep  # tests replace these two
_monotonic = time.monotonic

GAVE_UP = {"engine.low_memory": "worker.low_memory_paused", "engine.ollama_loaded": "worker.ollama_paused",
           "engine.gpu_lock": "worker.gpu_lock_paused"}  # what goes to stderr when the queue is paused


class _Requeued(Exception):
    """The entry goes back to ``queued``: paused while waiting for memory, Ollama or the GPU or, with `gave_up`, the wait
    for memory or Ollama ran out or the GPU cannot be taken (`error` says which)."""

    def __init__(self, gave_up: bool, error=None):
        super().__init__()
        self.gave_up = gave_up
        self.error = error


def _seconds(machine: dict, key: str, default) -> float:
    value = machine.get(key)
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0 else default


def _holder_int(value, lowest: int):
    return value if type(value) is int and lowest <= value <= MAX_INT else None


def _holder_text(value):
    """A short text safe to print, or ``None``: the record is whatever the other program wrote."""
    return grun_doctor._plain(value[:HOLDER_TEXT_MAX]).strip()[:HOLDER_TEXT_MAX] or None if isinstance(value, str) else None


OWN_APPS = ("gvig", "gimg")  # the grun name we hold as, and the one of a 0.14 worker that may still hold (alias until 1.0.0)
LEFTOVER_APP = "gvig (leftover?)"  # a holder of ours whose pid is not found here (a hint, not proof: another pid space or a reused pid): an orphan `sd-cli` keeps the GPU on purpose


def _pid_is_gone(pid) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except OSError:  # PermissionError: it exists
        return False
    return False


def _show_gpu_wait(entry_id, waited: float) -> None:
    """``gpuWait`` with who holds the GPU now; best effort."""
    with contextlib.suppress(Exception):
        holder = slots.probe("gpu", 0)[1] or {}
        entry = holder.get("entry")
        app, pid = _holder_text(holder.get("app")), _holder_int(holder.get("pid"), 1)
        if app in OWN_APPS and pid is not None and _pid_is_gone(pid):
            app = LEFTOVER_APP
        queue.set_gpu_wait(entry_id, {
            "app": app, "pid": pid,
            "entry": _holder_text(entry) if isinstance(entry, str) else _holder_int(entry, 0), "sinceS": int(waited)})


@contextlib.contextmanager
def _holding(eng, entry_id, should_cancel):
    """The engine's `resources` of the machine for the ``with`` block; gives the seconds it waited for them."""
    resources = getattr(eng, "resources", ())
    if not resources:
        yield 0.0
        return
    start = _monotonic()
    shown = checked = None  # when ``gpuWait`` was last written and a cancel or a pause last looked for
    broken = None  # the error of looking for them: raised inside `hold` it would pass for one of the lock

    def on_wait(_resource):
        nonlocal shown
        shown = _monotonic()
        _show_gpu_wait(entry_id, shown - start)

    def stop():
        nonlocal checked, broken
        now = _monotonic()
        if now - shown >= GPU_WAIT_REFRESH_S:
            on_wait(None)
        if checked is not None and now - checked < GPU_WAIT_CHECK_S:
            return False
        checked = now
        try:
            return should_cancel() or queue.is_paused()
        except OSError as exc:
            broken = exc
            return True

    try:
        with slots.hold(resources, stop, on_wait, app="gvig", entry=entry_id):
            waited = _monotonic() - start
            if shown is not None:  # asked since the last look, just before the GPU was let go
                if should_cancel():
                    raise engine_mod.Cancelled()
                if queue.is_paused():
                    raise _Requeued(False)
                with contextlib.suppress(Exception):
                    queue.set_gpu_wait(entry_id, None)
            yield waited
    except slots.WaitCancelled:
        if broken is not None:
            raise broken
        if should_cancel():
            raise engine_mod.Cancelled()
        raise _Requeued(False)
    except GrunError as exc:
        raise engine_mod.GpuLockError(exc)


def _show_engine_wait(entry_id, exc: GvigError, waited: float, limit) -> None:
    """``memoryWait`` or ``ollamaWait``, by what `exc` says is missing; best effort."""
    with contextlib.suppress(Exception):
        if exc.code == "engine.low_memory":
            queue.set_memory_wait(entry_id, {
                "freeMb": exc.params.get("free_mb"), "neededMb": exc.params.get("needed_mb"),
                "sinceS": int(waited), "limitS": limit})
        else:
            queue.set_ollama_wait(entry_id, {"models": list(exc.models), "sinceS": int(waited), "limitS": limit})


def _generate_waiting_memory(eng, job, entry_id, machine: dict):
    """`eng.generate` with the machine's resources it needs, retried while it raises ``engine.low_memory`` or
    ``engine.ollama_loaded`` (see the module docstring)."""
    retry = max(_seconds(machine, "lowMemoryRetryS", LOW_MEMORY_RETRY_S), 0.001)
    limit = _seconds(machine, "lowMemoryWaitS", LOW_MEMORY_WAIT_S)
    start = None
    should_cancel = lambda: queue.is_cancel_requested(entry_id)  # noqa: E731

    def on_start():
        if start is not None:  # what it waited for is over: the time it draws is not time of waiting
            queue.set_memory_wait(entry_id, None)
            queue.set_ollama_wait(entry_id, None)
    job.on_start = on_start
    while True:
        try:
            with _holding(eng, entry_id, should_cancel) as gpu_waited:
                if start is not None:
                    start += gpu_waited  # waiting for the GPU does not use up the wait for memory
                result = eng.generate(job, should_cancel)
        except GvigError as exc:
            if exc.code == "engine.gpu_lock":
                raise _Requeued(True, queue.make_error(exc.code, **exc.params))
            if exc.code not in ("engine.low_memory", "engine.ollama_loaded"):
                raise
            now = _monotonic()
            start = now if start is None else start
            waited = now - start
            if waited >= limit:
                if should_cancel():  # cancelled during the attempt that ran out of time: cancelled, the queue not paused
                    raise engine_mod.Cancelled()
                raise _Requeued(True, queue.make_error(exc.code, **exc.params))
            _show_engine_wait(entry_id, exc, waited, limit)
            shown = now
            deadline = now + min(retry, limit - waited)
            while True:
                if should_cancel():
                    raise engine_mod.Cancelled()
                if queue.is_paused():
                    raise _Requeued(False)
                now = _monotonic()
                left = deadline - now
                if left <= 0:
                    break
                if exc.code == "engine.ollama_loaded" and now - shown >= WAIT_REFRESH_S:
                    _show_engine_wait(entry_id, exc, now - start, limit)
                    shown = now
                _sleep(min(WAIT_TICK_S, left))
            continue
        if start is not None:
            with contextlib.suppress(Exception):
                queue.set_memory_wait(entry_id, None)
                queue.set_ollama_wait(entry_id, None)  # an engine that does not call `on_start`
        return result


def lock_path():
    return queue.worker_lock_path()


@contextlib.contextmanager
def _single_worker():
    path = lock_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        # a momentary holder (`queue._no_worker` probing the lock) must not make a fresh worker give up
        start = time.monotonic()
        deadline = start + LOCK_RETRY_S
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                # only an exclusive holder is a worker: shared probes may outlast the window under load
                now = time.monotonic()
                if now >= start + PROBE_GIVE_UP_S or (now >= deadline and not _only_probes(fd)):
                    raise GvigError("worker.already_running", path=str(path))
                time.sleep(0.02)
        yield
    finally:
        os.close(fd)


def _only_probes(fd: int) -> bool:
    """Is the worker lock held only in shared mode (``queue`` probes), so no worker is alive?"""
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    fcntl.flock(fd, fcntl.LOCK_UN)
    return True


def _inside_file(project: dict, rel: str, code: str) -> str:
    """Absolute path of `rel` inside the project; `code` (with ``path=rel``) if it is not a file."""
    target = paths.inside(project["root"], rel)
    if not target.is_file():
        raise GvigError(code, path=rel)
    return str(target)


def _references(project: dict, entry: dict) -> list:
    return [_inside_file(project, ref, "worker.reference_missing") for ref in entry["references"]]


def _init_image(project: dict, entry: dict):
    rel = entry.get("initImage")
    return None if rel is None else _inside_file(project, rel, "worker.init_image_missing")


def _unlink(path) -> None:
    with contextlib.suppress(OSError):
        os.unlink(path)


def _error_for(exc: BaseException) -> dict:
    if isinstance(exc, GvigError):
        return queue.make_error(exc.code, exc.errors, **exc.params)
    if isinstance(exc, engine_mod.EngineTimeout):
        return queue.make_error("engine.timeout")
    if isinstance(exc, engine_mod.EngineError) and exc.code:
        return queue.make_error(exc.code, **exc.params)
    if isinstance(exc, engine_mod.EngineError):
        return queue.make_error("engine.failed", message=exc.message)
    return queue.make_error("worker.unexpected", message="%s: %s" % (type(exc).__name__, exc))


def _log_failure(entry: dict, machine: dict, provider: str, error: dict) -> None:
    try:
        text = queue.error_text(error, "en") or error["code"]
        record = log.record_for(entry["key"], entry["profile"], entry, machine, provider, error=text)
        log.append(entry["project"], record)
    except Exception:  # the log must never hide the real failure
        pass


def _finish(entry_id, state, lang=None, **kw) -> None:
    """`queue.finish` that never raises: the entry stays ``running`` and recovery deals with it."""
    try:
        queue.finish(entry_id, state, **kw)
    except Exception as exc:
        print(i18n.t("worker.finish_failed", lang, id=entry_id, reason=exc), file=sys.stderr)


def _progress_to_queue(entry_id):
    def report(progress):
        with contextlib.suppress(Exception):
            queue.set_progress(entry_id, progress)
    return report


def _expose_preview(entry_id, eng, tmp) -> None:
    preview = eng.preview_path(tmp) if hasattr(eng, "preview_path") else None
    if preview is not None:
        with contextlib.suppress(Exception):
            queue.set_preview(entry_id, str(preview))


def metadata_for(entry: dict, result) -> dict:
    """What the ``gvig`` chunk of the PNG says: the attempt's parameters (the engine's effective steps, cfg and sampler
    over the entry's), the reference file names and the engine."""
    params = dict(entry["params"])
    params.update({k: v for k, v in (getattr(result, "params", None) or {}).items() if v is not None})
    meta = {"project": entry["project"], "key": entry["key"], "profile": entry["profile"],
            "seed": entry["seed"], "prompt": entry["prompt"],
            "references": [str(ref).rsplit("/", 1)[-1] for ref in entry["references"]],
            "engineVersion": getattr(result, "engine_version", None)}
    if entry.get("draft") is True:
        meta["draft"] = True
    if entry.get("negative"):
        meta["negative"] = entry["negative"]
    if entry.get("initImage") is not None:
        meta["initImage"] = str(entry["initImage"]).rsplit("/", 1)[-1]
        if entry.get("strength") is not None:
            meta["strength"] = entry["strength"]
    for name in ("model", "width", "height", "steps", "cfg", "sampler"):
        if params.get(name) is not None:
            meta[name] = params[name]
    return meta


def _compose_plan(project: dict, profile: str, image):
    """`compose.plan_for` of the profile now configured and the size of the PNG at `image`; ``None`` (nothing to
    compose) when the profile is gone. If the size cannot be read (the engine left something that is not a PNG) the
    plan is that of a size that matches nothing: a profile with something to compose composes anyway and `render`
    says ``png.invalid`` (the attempt keeps the image and the error); one with nothing keeps the image as it is."""
    profile_cfg = project["config"]["profiles"].get(profile)
    if profile_cfg is None:
        return None
    try:
        size = png.size(image)
    except (GvigError, OSError):
        size = (0, 0)
    return compose_mod.plan_for(profile_cfg, *size)


def _template_kw(template) -> dict:
    """``{"template": id}`` for `compose.render`, or nothing for the default template."""
    return {} if template is None else {"template": template}


def _unexpected_compose_error(exc: BaseException) -> dict:
    return queue.make_error("compose.unexpected", reason=("%s: %s" % (type(exc).__name__, exc))[:300])


def _compose_locked(entry: dict, project: dict, attempt_id: int, raw: Path, final: Path, state: dict):
    """The composition itself, with the lock of the attempt held; returns the error dict, or None on success (or when
    another process composed the attempt while this one waited for the lock: nothing left to do)."""
    entry_id = entry["id"]
    project_name, key, profile = entry["project"], entry["key"], entry["profile"]
    try:
        current = next((a for a in orders.get(project_name, key, profile)["attempts"] if a["id"] == attempt_id), None)
        error = (current or {}).get("composeError")
        if not (isinstance(error, dict) and error.get("code") == COMPOSE_PENDING["code"]):
            return None  # `gvig compose` got there first (and then it says how it went)
        # where the files are now: a discard (or restore) before the lock was ours moved them, and one that a crash cut
        # short left them in the other folder than the record says (`orders.raw_image` looks there too)
        raw = orders.raw_image(project_name, key, profile, current)
        final = raw.with_name(Path(orders.compose_names(current)[1]).name)
        info = compose_mod.render(
            project["root"], compose_mod.merged_profile(project, profile), raw, final, entry.get("text") or {}, profile,
            prefix=".compose-q%d-" % entry_id, **_template_kw(entry.get("template")))
        orders.set_composed(project_name, key, profile, attempt_id, info)
        state["compose"] = info
        return None
    except GvigError as exc:  # keep the generation: the raw image stands in until `gvig compose` fixes it
        error = queue.make_error(exc.code, **exc.params)
    except Exception as exc:
        error = _unexpected_compose_error(exc)
    _record_compose_error(project_name, key, profile, attempt_id, error)
    return error


def _record_compose_error(project_name, key, profile, attempt_id, error) -> None:
    with contextlib.suppress(Exception):
        orders.set_compose_error(project_name, key, profile, attempt_id,
                                 {"code": error["code"], "params": error["params"]})


def _compose_attempt(entry: dict, project: dict, attempt_id: int, raw: Path, final: Path, state: dict, lang=None):
    """Compose the raw image of an attempt that is already registered: `orders.set_composed` on success, else the
    real ``composeError`` on the attempt (best effort; if even that fails the attempt stays ``compose.pending``).
    Never raises an `Exception`: a generation is never lost to a composition failure.

    It holds the attempt's compose lock (`orders.compose_lock_path`, the one `compose.recompose` tries) for the whole
    composition, error mark included: if a ``gvig compose`` of the same attempt is running, the worker waits for it and
    then composes only if the attempt is still ``compose.pending``."""
    entry_id = entry["id"]
    error = None
    try:
        with fsutil.lock(orders.compose_lock_path(entry["project"], entry["key"], entry["profile"], attempt_id)):
            error = _compose_locked(entry, project, attempt_id, raw, final, state)
    except Exception as exc:  # the lock file itself
        error = _unexpected_compose_error(exc)
        _record_compose_error(entry["project"], entry["key"], entry["profile"], attempt_id, error)
    if error is None:
        return
    state["compose_error"] = error
    with contextlib.suppress(Exception):  # a closed stderr must not fail an entry whose attempt exists
        print(i18n.t("worker.compose_failed", lang, id=entry_id, reason=queue.error_text(error, lang)),
              file=sys.stderr)


def _generate(entry: dict, eng, machine: dict, state: dict, lang=None):
    """Everything up to and including `add_attempt`; returns the attempt id. `state["tmp"]`/`["final"]` are
    the files to clean up if it raises."""
    entry_id = entry["id"]
    project_name, key, profile = entry["project"], entry["key"], entry["profile"]
    machine.update(limits.load_machine())
    orders.get(project_name, key, profile)
    existing = orders.attempt_for_entry(project_name, key, profile, entry_id)
    if existing is not None:  # a crash after add_attempt: the attempt and its image are already there
        error = existing.get("composeError")
        if isinstance(error, dict) and error.get("code") == COMPOSE_PENDING["code"] and isinstance(existing.get("raw"), str):
            # killed while composing: the raw image is there, compose it instead of generating again
            try:  # the project may not load any more: that is a failed composition, not a failed entry
                project = projects.get(project_name)
                raw = orders.raw_image(project_name, key, profile, existing)
            except Exception as exc:
                error = queue.make_error(exc.code, **exc.params) if isinstance(exc, GvigError) \
                    else _unexpected_compose_error(exc)
                _record_compose_error(project_name, key, profile, existing["id"], error)
                state["compose_error"] = error
                with contextlib.suppress(Exception):
                    print(i18n.t("worker.compose_failed", lang, id=entry_id, reason=queue.error_text(error, lang)),
                          file=sys.stderr)
                return existing["id"]
            _compose_attempt(entry, project, existing["id"], raw, raw.parent / ("q%d.png" % entry_id), state, lang)
        return existing["id"]
    limits.check(entry, machine)
    project = projects.get(project_name)
    references = _references(project, entry)
    init_image = _init_image(project, entry)
    tmp = orders.pending_image_path(project_name, key, profile, entry_id)
    state["tmp"] = tmp
    params = entry["params"]
    job = engine_mod.EngineJob(
        prompt=entry["prompt"], width=params.get("width"), height=params.get("height"),
        seed=entry["seed"], output=str(tmp), steps=params.get("steps"), cfg=params.get("cfg"),
        sampler=params.get("sampler"), model=params.get("model"), references=references,
        init_image=init_image, strength=entry.get("strength"), tileable=params.get("tileable"),
        machine=machine, timeout_s=machine.get("timeoutS"), on_progress=_progress_to_queue(entry_id),
        negative=entry.get("negative") or None)
    _expose_preview(entry_id, eng, tmp)
    state["result"] = _generate_waiting_memory(eng, job, entry_id, machine)
    if queue.is_cancel_requested(entry_id):
        raise engine_mod.Cancelled()
    try:
        png.add_text_chunk(tmp, "gimg", json.dumps(metadata_for(entry, state["result"]), ensure_ascii=False,
                                                   sort_keys=True))
    except (GvigError, OSError) as exc:
        reason = exc.params.get("reason", exc.code) if isinstance(exc, GvigError) else str(exc)
        print(i18n.t("worker.metadata_failed", lang, id=entry_id, reason=reason), file=sys.stderr)
    final = tmp.parent / ("q%d.png" % entry_id)
    try:  # the profile as it is now: the engine may have run for minutes
        project = projects.get(project_name)
    except GvigError:
        pass
    plan = _compose_plan(project, profile, tmp)
    raw = tmp.parent / Path(orders.raw_image_name(entry_id)).name if plan is not None else None
    try:
        os.replace(tmp, final if raw is None else raw)  # the raw image is safe before anything else is done
    except OSError as exc:
        raise GvigError("worker.image_move", reason=str(exc))
    engine_log = getattr(state["result"], "log_path", None)
    kept_log = None
    if engine_log:  # best effort: the log is a nicety, the attempt does not depend on it
        try:
            os.replace(engine_log, tmp.parent / ("q%d.log" % entry_id))
            kept_log = "attempts/q%d.log" % entry_id
        except OSError:
            pass
    state["tmp"] = None
    state["final"] = [final if raw is None else raw]  # if add_attempt fails nothing refers to the image
    result = state["result"]
    extra = {}
    if raw is not None:  # registered before composing: a kill in `render` keeps the raw image and this attempt
        extra["raw"] = orders.raw_image_name(entry_id)
        extra["composeError"] = dict(COMPOSE_PENDING)
        if entry.get("template") is not None:
            extra["composeError"]["templateId"] = entry["template"]
    attempt_id = orders.add_attempt(project_name, key, profile, {
        "seed": entry["seed"], "prompt": entry["prompt"], "params": params,
        "references": entry["references"], "engine": eng.provider,
        "engineVersion": result.engine_version, "command": getattr(result, "command", None),
        "modelFiles": getattr(result, "model_files", None), "log": kept_log,
        "draft": entry.get("draft") is True, "negative": entry.get("negative"),
        "initImage": entry.get("initImage"), "strength": entry.get("strength"),
        "mode": entry.get("mode"), "sheetVersion": entry.get("sheetVersion"),
        "batch": (entry.get("batch") or {}).get("id"), **extra}, entry_id=entry_id)
    state["final"] = None
    if raw is not None:
        _compose_attempt(entry, project, attempt_id, raw, final, state, lang)
    return attempt_id


def _process(entry: dict, eng, lang=None) -> None:
    entry_id = entry["id"]
    machine = {}
    state = {"tmp": None, "final": None, "result": None, "compose": None, "compose_error": None}
    try:
        attempt_id = _generate(entry, eng, machine, state, lang)
    except engine_mod.Cancelled:
        _finish(entry_id, "cancelled", lang)
        return
    except _Requeued as exc:
        code = exc.error["code"] if exc.gave_up else None
        with contextlib.suppress(Exception):
            queue.requeue(entry_id, exc.error if code != "engine.low_memory" else None)
        if exc.gave_up:
            with contextlib.suppress(Exception):
                queue.pause()
            with contextlib.suppress(Exception):
                reason = engine_mod.gpu_lock_reason(exc.error["params"], lang) if code == "engine.gpu_lock" \
                    else queue.error_text(exc.error, lang)
                print(i18n.t(GAVE_UP[code], lang, id=entry_id, reason=reason), file=sys.stderr)
        return
    except Exception as exc:  # a bug must not leave the entry running or kill the loop
        error = _error_for(exc)
        _log_failure(entry, machine, eng.provider, error)
        _finish(entry_id, "failed", lang, error=error)
        return
    finally:
        for leftover in [state["tmp"]] + list(state["final"] or []):
            if leftover is not None:
                _unlink(leftover)
        if state["tmp"] is not None:  # the engine's log and preview of a failed or cancelled run
            for suffix in (".log", ".preview.png"):
                _unlink(state["tmp"].with_suffix(suffix))
    # the attempt exists: from here nothing may fail the entry
    if state["result"] is not None:
        try:
            log.append(entry["project"], log.record_for(
                entry["key"], entry["profile"], entry, machine, eng.provider, result=state["result"],
                compose=(state["compose"] or {}).get("template"),
                compose_error=(state["compose_error"] or {}).get("code")))
        except Exception as exc:
            print(i18n.t("worker.log_failed", lang, id=entry_id, reason=exc), file=sys.stderr)
    # graded before ``done``: whoever sees the entry finished reads the attempt with its grade, counter and discard; a kill
    # in between leaves the entry ``running``, and the next worker finds the attempt and grades it
    if entry.get("draft") is not True:  # a draft is never graded: no score, stop, failure or discard (Q-29)
        _grade_attempt(entry, attempt_id, lang)
        _stop_on_score(entry, attempt_id)
        _count_score(entry)
        _discard_on_score(entry, attempt_id, lang)
        _sync_delivery(entry, lang)  # brand only, and a brand attempt is always graded (`orders.graded`)
    _finish(entry_id, "done", lang, attempt_id=attempt_id)


def _grade_attempt(entry: dict, attempt_id, lang=None) -> None:
    """Grade the attempt of a brand entry, or of any entry of a project with a brand sheet (informative: `orders.informative`),
    with `orders.grade_attempt`, best effort: a failure is printed and never fails the entry."""
    try:
        project_name, key, profile = entry["project"], entry["key"], entry["profile"]
        if not orders.graded(project_name, entry.get("mode")):
            return
        attempt = orders.attempt_for_entry(project_name, key, profile, entry["id"])
        if attempt is not None:
            orders.grade_attempt(project_name, key, profile, attempt, lang)
    except Exception as exc:
        with contextlib.suppress(Exception):
            print(i18n.t("worker.grade_failed", lang, id=entry["id"], reason=exc), file=sys.stderr)


def _stop_on_score(entry: dict, attempt_id) -> None:
    """A brand attempt of a batch whose ``score.value`` reaches `queue.STOP_SCORE` stops the batch's queued entries (best
    effort)."""
    batch = (entry.get("batch") or {}).get("id")
    if batch is None or entry.get("mode") != "brand":
        return
    with contextlib.suppress(Exception):
        attempt = orders.attempt_for_entry(entry["project"], entry["key"], entry["profile"], entry["id"])
        value = ((attempt or {}).get("score") or {}).get("value")
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= queue.STOP_SCORE:
            queue.stop_batch(batch, attempt["id"])


def _count_score(entry: dict) -> None:
    """The grade of a finished brand attempt moves the order's failure counter (best effort): under `orders.RESET_SCORE` it may
    fail its batch (`failures.fail_on_score`), at or over it puts the counter to zero."""
    if entry.get("mode") != "brand":
        return
    with contextlib.suppress(Exception):
        attempt = orders.attempt_for_entry(entry["project"], entry["key"], entry["profile"], entry["id"])
        score = (attempt or {}).get("score")
        failures.fail_on_score(entry["project"], entry["key"], entry["profile"], attempt["id"], score)
        failures.reset_on_score(entry["project"], entry["key"], entry["profile"], score, attempt["id"])


def _discard_on_score(entry: dict, attempt_id, lang=None) -> None:
    """The automatic discard of a finished brand attempt (`orders.auto_discard`, off unless the project has it on), best
    effort: a failure is printed and never fails the entry."""
    if entry.get("mode") != "brand":
        return
    try:
        orders.auto_discard(entry["project"], entry["key"], entry["profile"], attempt_id)
    except Exception as exc:
        with contextlib.suppress(Exception):
            print(i18n.t("worker.auto_discard_failed", lang, id=entry["id"], reason=exc), file=sys.stderr)


def _sync_delivery(entry: dict, lang=None) -> None:
    """Brings the delivery folders (``pendiente/``, ``descartes/``) up to date with the grade and the automatic discard of a
    finished brand attempt, best effort like the discard: a failure is printed and never fails the entry."""
    if entry.get("mode") != "brand":
        return
    try:
        problem = delivery.try_sync(entry["project"], entry["key"], entry["profile"])
    except Exception as exc:
        problem = exc
    if problem is not None:
        with contextlib.suppress(Exception):
            print(i18n.t("worker.delivery_sync_failed", lang, id=entry["id"], reason=problem), file=sys.stderr)


def _terminate(signum, frame):
    raise SystemExit(128 + signum)


@contextlib.contextmanager
def _exit_on_signals():
    """SIGTERM and SIGHUP end the worker through `SystemExit`, like Ctrl-C does through `KeyboardInterrupt`: the
    ``finally`` blocks run, so the engine kills the process group of `sd-cli` (``start_new_session``) instead of
    leaving it alive with its memory. The entry in progress stays ``running`` (as after Ctrl-C) and
    `queue.recover_orphans` requeues it on the next run. Only in the main thread; the old handlers come back on exit."""
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    previous = {}
    try:
        for name in ("SIGTERM", "SIGHUP"):
            if hasattr(signal, name):
                num = getattr(signal, name)
                previous[num] = signal.signal(num, _terminate)
        yield
    finally:
        for num, handler in previous.items():
            signal.signal(num, handler)


def run(once: bool = False, engine=None, lang=None) -> int:
    """Process queued entries (one with `once`, else until none is left); returns how many were handled.

    `lang` is the language of the messages the worker prints (the CLI passes its ``--lang``).
    Raises ``GvigError("worker.already_running")`` if another process holds the worker lock."""
    with _single_worker(), _exit_on_signals():
        queue.recover_orphans()
        eng = engine or engine_mod.get_engine()
        handled = 0
        while True:
            if queue.is_paused():  # the image in progress was finished above; the next one waits for `queue resume`
                return handled
            entry = queue.claim()
            if entry is None:
                return handled
            _process(entry, eng, lang)
            handled += 1
            if once:
                return handled

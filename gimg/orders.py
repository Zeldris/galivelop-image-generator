"""Orders and attempts (D18-D20): storage, states, notes, choose and undo.

Layout: ``<data>/projects/<project>/orders/<key>/@<profile>/order.json`` and
``.../attempts/<id>.png``. The ``@`` keeps key ``a/banner`` apart from key ``a`` + profile ``banner``.

This module neither enqueues (queue, F1.4) nor delivers (F1.5): `choose` and `undo` return the old and
new chosen ids so delivery can hook in. Every read-modify-write holds `fsutil.lock` of ``order.json``.

Public API: `submit`, `set_text`, `attempt_specs`, `add_attempt`, `add_derived`, `set_composed`, `attempt_for_entry`, `attempt_image`, `peek`, `check_reason`, `add_failure`, `reset_failures`,
`count_batch_failure` (a batch already counted by grade, ``scoreFailed``, is not counted again), `set_state`, `modify_moving`,
`raw_image`, `prepare`, `plan_attempt`, `apply_changes`, `compose_names`, `compose_paths`, `compose_lock_path`, `pending_image_path`, `mark`, `discard_proposal`, `discard_proposed`, `auto_discard_state`, `set_auto_discard`, `auto_discard`, `note`, `set_approved`, `choose`, `undo`, `get`, `list_orders`. All raise `GimgError` with codes ``order.*`` on bad input.
"""
from __future__ import annotations

import contextlib
import copy
import math
import os
import re
import random
from datetime import datetime, timezone
from pathlib import Path

from . import brandsheet, fsutil, grade, paths, projects, schema
from .errors import GimgError

STATES = ("new", "candidate", "discarded")
SEED_LIMIT = 2 ** 32
_PROFILE_PARAMS = ("width", "height", "steps", "cfg", "sampler", "model", "tileable")
_ORDER_FILE = "order.json"
_FULL_PARAMS = {"type": "object", "properties": {
    "width": {"type": "integer", "minimum": 1}, "height": {"type": "integer", "minimum": 1},
    "model": {"type": "string", "minLength": 1}, "tileable": {"enum": ["xy", "x", "y"]}}}
DRAFT_STEPS = 8
DRAFT_SCALE = 0.5
SIDE_STEP = 64
FAILURE_LIMIT = 3  # failed batches in a row that block a brand order (``brand.failureLimit`` of the project config changes it)
RESET_SCORE = 5  # an attempt scoring at least this puts the counter back to zero; one below it is a failure (once per batch)
DISCARD_BELOW = grade.PASS_SCORE  # a calibrar (one source with `gimg grade`): the discard is proposed for the attempts under this grade (``brand.discardBelow`` changes it)
DISCARD_DIR = "discarded"  # a discarded attempt's files live here, inside the order folder (recoverable)
_rng = random.SystemRandom()


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _check_id(key, profile) -> None:
    """key and profile must satisfy the order schema (``key`` and ``profileName`` patterns) and D25."""
    _check_fields_of({"key": key, "profile": profile, "prompt": "x"})
    paths.check_key(key)


def _check_fields_of(probe: dict) -> None:
    errors = schema.validate(probe, schema.load_schema("order"))
    if errors:
        raise GimgError("order.invalid", errors=errors)


def _order_dir(project: str, key: str, profile: str) -> Path:
    """Folder of one order. Every public entry point builds it, so key and profile are validated here."""
    _check_id(key, profile)
    return paths.inside(paths.project_data_dir(project), "orders/%s/@%s" % (key, profile))


def _order_file(project: str, key: str, profile: str) -> Path:
    return _order_dir(project, key, profile) / _ORDER_FILE


def attempt_image(project: str, key: str, profile: str, attempt: dict) -> Path:
    """Where the image of an attempt record lives: its ``image`` field, relative to the order folder
    (``attempts/<id>.png``, or ``attempts/q<entry>.png`` for an attempt made by a queue entry).
    The path is resolved and must stay inside the order folder (D25). Path only; nothing is read."""
    return _where(_order_dir(project, key, profile), attempt["image"])


def _where(folder: Path, rel: str) -> Path:
    """`rel` inside `folder` (D25). A discard moves the files between ``attempts/`` and ``discarded/`` before the record is saved,
    so a read in that instant finds the file in the other folder: it is looked for there when it is not where the record says."""
    path = paths.inside(folder, rel)
    if not path.is_file():
        for here, there in (("attempts/", DISCARD_DIR + "/"), (DISCARD_DIR + "/", "attempts/")):
            if rel.startswith(here):
                other = paths.inside(folder, there + rel[len(here):])
                if other.is_file():
                    return other
    return path


def raw_image_name(entry_id: int) -> str:
    """The ``raw`` field of the attempt made by queue entry `entry_id`: what the model gave, before composing (F2.8)."""
    return "attempts/q%d.raw.png" % int(entry_id)


def raw_image(project: str, key: str, profile: str, attempt: dict) -> Path:
    """Where the raw image of an attempt lives: its ``raw`` field, else its ``image`` (an attempt made before F2.8, or
    one that was never composed, has no ``raw``). Same guard as `attempt_image`; path only, nothing is read."""
    rel = attempt.get("raw")
    return _where(_order_dir(project, key, profile), rel if isinstance(rel, str) else attempt["image"])


def compose_names(attempt: dict) -> tuple:
    """``(raw, image)``, relative to the order folder, that a composed `attempt` has: its ``raw`` (else its ``image`` as
    ``<stem>.raw.png``: an attempt made before F2.8) and the composed file (the raw one without ``.raw``:
    ``attempts/q3.raw.png`` -> ``attempts/q3.png``; a ``raw`` that does not end in ``.raw.png`` leaves ``image`` as it is).
    Pure: nothing is read or checked."""
    raw = attempt.get("raw")
    if not isinstance(raw, str):
        image = attempt["image"]
        raw = image[:-4] + ".raw.png" if image.endswith(".png") else image + ".raw.png"
    image = raw[:-len(".raw.png")] + ".png" if raw.endswith(".raw.png") else attempt["image"]
    return raw, image


def compose_paths(project: str, key: str, profile: str, attempt: dict) -> tuple:
    """`compose_names` of `attempt` as paths ``(raw, image)`` inside its order folder (D25). Path only; nothing is read."""
    raw, image = compose_names(attempt)
    folder = _order_dir(project, key, profile)
    return paths.inside(folder, raw), paths.inside(folder, image)


def compose_lock_path(project: str, key: str, profile: str, attempt_id: int) -> Path:
    """What `fsutil.lock` / `fsutil.try_lock` take to compose attempt `attempt_id` (``<order folder>/compose-<id>.lock``):
    the worker and `compose.recompose` never compose the same attempt at once. Path only; nothing is created."""
    return _order_dir(project, key, profile) / ("compose-%d" % int(attempt_id))


def pending_image_path(project: str, key: str, profile: str, entry_id: int) -> Path:
    """Where the engine writes the image of queue entry `entry_id` before it is final:
    ``attempts/.pending-<entry>.png`` (same filesystem as the final ``attempts/q<entry>.png``)."""
    return _order_dir(project, key, profile) / "attempts" / (".pending-%d.png" % int(entry_id))


def entry_image_name(entry_id: int) -> str:
    """The ``image`` field of the attempt made by queue entry `entry_id` (unique across the generator)."""
    return "attempts/q%d.png" % int(entry_id)


def draft_params(profile_cfg: dict, params: dict) -> dict:
    """The params of a draft (D32), from the profile and the params the attempt would have (a copy).

    Without ``draft`` in the profile: sides x 0.5, 8 steps, same model. With it: ``scale`` (else 1), ``steps`` and
    ``model`` (else the ones `params` already has). With a `scale` other than 1 each side becomes
    ``max(64, int(side * scale / 64 + 0.5) * 64)`` (half rounds up); with none, or 1, the sides are not touched.
    cfg and sampler do not change."""
    out = copy.deepcopy(params)
    declared = profile_cfg.get("draft")
    if declared is None:
        scale, out["steps"] = DRAFT_SCALE, DRAFT_STEPS
    else:
        scale = declared.get("scale", 1)
        if "steps" in declared:
            out["steps"] = declared["steps"]
        if "model" in declared:
            out["model"] = declared["model"]
    if scale != 1:
        for side in ("width", "height"):
            if side in out:
                out[side] = max(SIDE_STEP, int(out[side] * scale / SIDE_STEP + 0.5) * SIDE_STEP)
    return out


def _profile(config: dict, profile: str) -> dict:
    found = config["profiles"].get(profile)
    if found is None:
        raise GimgError("order.profile_unknown", profile=profile)
    return found


def _neg(value) -> str:
    """The negative prompt trimmed; whitespace-only (or absent) is none (``""``)."""
    return value.strip() if isinstance(value, str) else ""


def _check_fields(prompt=None, params=None, seed=None, negative=None) -> None:
    """Validate loose fields (overrides) with the order schema, through a dummy order."""
    probe = {"key": "x", "profile": "x", "prompt": "x" if prompt is None else prompt}
    if negative is not None:
        probe["negative"] = negative
    if params is not None:
        probe["params"] = params
    if seed is not None:
        probe["seed"] = seed
    _check_fields_of(probe)


def _read(project: str, key: str, profile: str) -> dict:
    path = _order_file(project, key, profile)
    try:
        data = fsutil.read_json(path)
    except FileNotFoundError:
        raise GimgError("order.unknown", project=project, order=key, profile=profile)
    except (OSError, ValueError):
        raise GimgError("order.corrupt", path=str(path))
    return _shape(data, path)


def _shape(data, path) -> dict:
    if (not isinstance(data, dict) or not isinstance(data.get("attempts"), list)
            or not isinstance(data.get("profile"), str) or not isinstance(data.get("key"), str)
            or "chosen" not in data or not isinstance(data.get("chosenHistory"), list)):
        raise GimgError("order.corrupt", path=str(path))
    return data


def _modify(project: str, key: str, profile: str, change):
    """Locked read-modify-write: `change(order)` edits in place and returns the call's result."""
    path = _order_file(project, key, profile)
    if not path.exists():  # do not create folders or lock files for an unknown order
        raise GimgError("order.unknown", project=project, order=key, profile=profile)
    with fsutil.lock(path):
        order = _read(project, key, profile)
        result = change(order)
        order["updatedAt"] = _now()
        fsutil.write_json(path, order)
    return result


def _attempt(order: dict, attempt_id) -> dict:
    for item in order["attempts"]:
        if type(attempt_id) is int and item["id"] == attempt_id:
            return item
    raise GimgError("order.attempt_unknown", attempt=attempt_id, order=order["key"], profile=order["profile"])


def submit(project: str, order: dict) -> dict:
    """Create or update an order (D18); returns the stored record (a copy).
    (`create_missing` is the variant that never touches an existing order.)

    `order` follows the ``order`` schema (``count`` is accepted but not stored: it is for the caller to
    pass to `attempt_specs`). Resubmitting the same key + profile replaces prompt, references, params
    seed (a missing ``seed`` clears it), initImage and strength (missing ones clear them), draft (a missing one is false) and
    text (a missing one is ``{}``; its keys must be in the profile's ``compose.fields``, else ``order.text_unknown_field``)
    and keeps attempts, chosen and history. Does not enqueue."""
    return _submit(project, order, False)[0]


def create_missing(project: str, order: dict) -> tuple:
    """Like `submit`, but atomic get-or-create: under the lock of ``order.json``, an order that already exists is returned
    untouched. Returns ``(record, created)``."""
    return _submit(project, order, True)


def discard_if_empty(project: str, key: str, profile: str) -> None:
    """Undo the creation of an order (`create_missing`): under the lock, remove it only if it still has no attempts."""
    path = _order_file(project, key, profile)
    with fsutil.lock(path):
        try:
            record = _read(project, key, profile)
        except GimgError:
            return
        if record["attempts"]:
            return
        with contextlib.suppress(OSError):
            path.unlink()
            (path.parent / "attempts").rmdir()


def _submit(project: str, order: dict, only_new: bool) -> tuple:
    errors = schema.validate(order, schema.load_schema("order"))
    if errors:
        raise GimgError("order.invalid", errors=errors)
    paths.check_key(order["key"])
    config = projects.get(project)["config"]
    profile_cfg = _profile(config, order["profile"])
    key, profile = order["key"], order["profile"]
    _check_text(profile_cfg, profile, order.get("text", {}))
    fields = {
        "prompt": order["prompt"],
        "references": list(order.get("references", [])),
        "params": copy.deepcopy(order.get("params", {})),
        "seed": order.get("seed"),
        "draft": bool(order.get("draft", False)),
        "initImage": order.get("initImage"),
        "strength": order.get("strength"),
        "text": dict(order.get("text", {})),
        "mode": order.get("mode", "free"),
    }
    brand = fields["mode"] == "brand"
    for name in _BRAND_ONLY:
        if brand and name in order:
            fields[name] = order[name]
    if _neg(order.get("negative")):
        fields["negative"] = _neg(order["negative"])
    path = _order_file(project, key, profile)
    with fsutil.lock(path):
        now = _now()
        try:
            record = _read(project, key, profile)
        except GimgError as exc:
            if exc.code != "order.unknown":
                raise
            record = {"key": key, "profile": profile, "createdAt": now, "attempts": [],
                      "chosen": None, "chosenHistory": []}
            created = True
        else:
            if only_new:
                return copy.deepcopy(record), False
            created = False
        previous = record.get("subject")
        if "subject" not in record and brand:  # back from free, which drops it: the last brand batch keeps it
            previous = next((b["subject"] for b in reversed(record.get("batches", [])) if "subject" in b), None)
        if previous is not None and previous != fields.get("subject"):
            reset_failures(record)
        record.update(fields)
        for name in _BRAND_ONLY:
            if not brand or name not in fields:  # a resubmission drops what the new order does not carry
                record.pop(name, None)
        if not _neg(order.get("negative")):  # only orders with a negative carry the key, so stored orders keep their shape
            record.pop("negative", None)
        record["updatedAt"] = now
        fsutil.write_json(path, record)
    return copy.deepcopy(record), created


def check_order(project: str, order: dict) -> list:
    """Everything `submit` and the first enqueue would reject, checked on the candidate order before anything is
    stored: schema, text fields, an ``initImage`` that is not a file of the project (``order.init_image_missing``, or
    ``path.*``), machine limits (``limit.*``), prompt length, count and seed range. Returns the
    candidate specs of its attempts (as `attempt_specs` would build them), for the caller to check further."""
    errors = schema.validate(order, schema.load_schema("order"))
    if errors:
        raise GimgError("order.invalid", errors=errors)
    paths.check_key(order["key"])
    found = projects.get(project)
    profile_cfg = _profile(found["config"], order["profile"])
    _check_text(profile_cfg, order["profile"], order.get("text", {}))
    init = order.get("initImage")
    if init is not None and not paths.inside(found["root"], init).is_file():
        raise GimgError("order.init_image_missing", path=init)
    candidate = {"prompt": order["prompt"], "references": list(order.get("references", [])),
                 "params": copy.deepcopy(order.get("params", {})), "seed": order.get("seed"),
                 "draft": bool(order.get("draft", False)), "initImage": order.get("initImage"),
                 "strength": order.get("strength"), "text": dict(order.get("text", {})),
                 "negative": _neg(order.get("negative")), "mode": order.get("mode", "free"),
                 "sheetVersion": order.get("sheetVersion")}
    specs = build_specs(candidate, profile_cfg, order.get("count", 1))
    from . import limits
    machine = limits.load_machine()
    for spec in specs:
        limits.check(spec, machine)
    return specs


def _check_text(profile_cfg: dict, profile: str, text: dict) -> None:
    """The keys of `text` must be fields the profile composes (``compose.fields``)."""
    allowed = list((profile_cfg.get("compose") or {}).get("fields", []))
    for field in text:
        if field not in allowed:
            raise GimgError("order.text_unknown_field", field=field, profile=profile, fields=", ".join(allowed) or "-")


def set_text(project: str, key: str, profile: str, text: dict, replace: bool = False) -> dict:
    """Merge `text` into the order's ``text`` (the fields it names are replaced, the others stay), or with `replace`
    make it the order's whole ``text``; returns the order's whole ``text``. Same checks as `submit` (schema, then ``compose.fields`` of the profile)."""
    if not isinstance(text, dict):
        raise GimgError("order.invalid", errors=[{"path": "/text", "code": "type", "params": {"expected": "object"}}])
    _check_fields_of({"key": key, "profile": profile, "prompt": "x", "text": text})
    profile_cfg = _profile(projects.get(project)["config"], profile)
    _check_text(profile_cfg, profile, text)

    def change(order):
        merged = {} if replace else dict(order.get("text") or {})
        merged.update(text)
        order["text"] = merged
        return dict(merged)

    return _modify(project, key, profile, change)


def attempt_specs(project: str, key: str, profile: str, count: int = 1, *,
                  seed=None, prompt=None, params=None, draft=None, template=None, model=None, negative=None, record=None) -> list:
    """Specs of `count` attempts to enqueue; never changes the stored order (D19-D20). `record` is a candidate order
    (`plan_attempt`) used instead of the stored one.

    Each spec is ``{"seed", "prompt", "params", "references", "draft", "initImage", "strength", "text"}`` (the last three are the order's, ``None`` or ``{}`` if absent):
    - seed: `seed` if given, else the order's seed, then ``seed + i`` for attempt i (0-based);
      with neither, a random integer in ``[0, 2**32)`` per attempt (`random.SystemRandom`).
    - params: profile settings (width, height, steps, cfg, sampler, model; only those the profile
      defines) overridden by the order's params, then by `params` (steps, cfg, sampler), then, for a draft,
      by `draft_params`; a ``steps`` in `params` wins over the draft's steps.
    - draft: `draft` if given (True/False), else the order's ``draft``.
    - prompt: `prompt` (a retouched one) or the order's, plus the profile ``style`` appended as
      ``prompt + ", " + style`` when the style is non-empty (otherwise the prompt alone).
    - negative: `negative` (a retouched one) or the order's; kept in the spec as ``negative`` only when it is not
      empty (the profile ``style`` is not appended to it).
    - template: the id of a composition template (F4b), kept in each spec as ``template`` when given; `queue.enqueue`
      checks it exists (``compose.template_unknown``).
    - model: a catalog id (F4d) that replaces the profile's (and the draft's) model in each spec; unknown is ``model.unknown``;
      `queue.enqueue` checks it against the machine profile."""
    _check_fields(prompt, params, seed, negative)
    order = get(project, key, profile) if record is None else record
    profile_cfg = _profile(projects.get(project)["config"], profile)
    specs = build_specs(order, profile_cfg, count, seed=seed, prompt=prompt, params=params, draft=draft,
                        negative=negative)
    if template is not None:
        for spec in specs:
            spec["template"] = template
    if model is not None:
        from . import models
        models.check_known(model)
        for spec in specs:
            spec["params"]["model"] = model
    return specs


def build_specs(order: dict, profile_cfg: dict, count: int = 1, *, seed=None, prompt=None, params=None,
                draft=None, negative=None) -> list:
    """The pure part of `attempt_specs`: specs from an order record (stored or candidate) and its profile."""
    if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= 50:
        raise GimgError("order.count_invalid", min=1, max=50)
    base_seed = order.get("seed") if seed is None else seed
    if base_seed is not None and base_seed + count - 1 >= SEED_LIMIT:
        raise GimgError("order.seed_range", seed=base_seed, count=count, max=SEED_LIMIT - 1)
    full = {k: profile_cfg[k] for k in _PROFILE_PARAMS if k in profile_cfg}
    full.update(order["params"])
    full.update(params or {})
    is_draft = bool(order.get("draft", False)) if draft is None else bool(draft)
    if is_draft:
        full = draft_params(profile_cfg, full)
        if "steps" in (params or {}):
            full["steps"] = params["steps"]
    text = order["prompt"] if prompt is None else prompt
    brand = order.get("mode") == "brand"
    style = "" if brand else profile_cfg.get("style", "")  # the sheet's prompt is final: no style after it
    if style:
        text = "%s, %s" % (text, style)
    max_prompt = schema.load_schema("order")["properties"]["prompt"]["maxLength"]
    if len(text) > max_prompt:
        raise GimgError("order.prompt_too_long", length=len(text), max=max_prompt)
    neg = _neg(order.get("negative") if negative is None else negative)
    base = base_seed
    return [{
        "seed": _rng.randrange(SEED_LIMIT) if base is None else base + i,
        "prompt": text,
        "params": copy.deepcopy(full),
        "references": list(order["references"]),
        "draft": is_draft,
        "initImage": order.get("initImage"),
        "strength": order.get("strength"),
        "text": dict(order.get("text") or {}),
        "mode": "brand" if brand else "free",
        **({"sheetVersion": order["sheetVersion"]} if brand and order.get("sheetVersion") else {}),
        **({"negative": neg} if neg else {}),  # only attempts with a negative carry the key
    } for i in range(count)]


_BRAND_KEYS = ("mode", "piece", "subject", "cleanZone")
_BRAND_ONLY = ("piece", "subject", "cleanZone", "sheetVersion")  # what only a brand order carries


def _sheet(project: str) -> dict:
    """The resolved brand sheet of the project; no sheet declared is ``brand.no_sheet`` (any other problem keeps its code)."""
    try:
        return brandsheet.resolve(project)
    except GimgError as exc:
        if exc.code == "brandsheet.none":
            raise GimgError("brand.no_sheet", project=project)
        raise


def _free_checks(project: str, prompt: str):
    """Lint of a free prompt against the project's sheet (``mode: free``, never blocks), or ``None`` without a valid sheet."""
    try:
        sheet = brandsheet.resolve(project)
    except GimgError:
        return None
    return brandsheet.lint(sheet, prompt, None, "free")["checks"]


def _brand_build(project: str, sheet: dict, piece: str, subject: str, zone) -> tuple:
    """Assemble and lint (mode brand): ``(prompt, checks)``, or ``brand.blocked`` with the failing checks."""
    built = brandsheet.assemble(sheet, piece, subject, zone)
    res = brandsheet.lint(sheet, built["prompt"], piece, "brand", zone)
    if res["blocked"]:
        raise GimgError("brand.blocked", errors=brandsheet.blocking_errors(res["checks"]), project=project, piece=piece)
    return built["prompt"], res["checks"]


def prepare(project: str, order: dict) -> tuple:
    """What `queue.submit_order` does to an order before it is checked: ``(order, info)`` (the order is a copy).

    A free order (``mode`` absent or ``free``) is kept as it is; ``info["checks"]`` is its lint against the project's
    sheet (warnings only) when the project has a valid one. A brand order needs ``piece`` and a non-blank ``subject``, and
    no ``prompt``: the sheet assembles it (``brand.no_sheet``, ``order.piece_required``, ``order.subject_required``,
    ``order.brand_prompt``, ``brand.blocked``). ``profile`` comes from the piece type (another one is
    ``order.profile_mismatch``); ``seed`` and ``count`` default to the piece's; ``info["model"]`` is the piece's model when
    the project's profile has another; ``sheetVersion`` is stored. ``sheetVersion``, ``modeChanges`` and ``batches`` sent by a client are dropped."""
    if not isinstance(order, dict):
        return order, {}
    order = dict(order)
    order.pop("sheetVersion", None)
    order.pop("modeChanges", None)
    order.pop("batches", None)
    order.pop("failures", None)
    order.pop("troubleshooting", None)
    probe = {"key": "x", "profile": "x", "prompt": "x", **{k: order[k] for k in _BRAND_KEYS if k in order}}
    _check_fields_of(probe)
    if order.get("mode", "free") != "brand":
        for name in ("piece", "subject", "cleanZone"):
            order.pop(name, None)
        checks = _free_checks(project, order["prompt"]) if isinstance(order.get("prompt"), str) else None
        return order, ({"checks": checks} if checks is not None else {})
    if "prompt" in order:
        raise GimgError("order.brand_prompt")
    piece, subject = order.get("piece"), order.get("subject")
    if not piece:
        raise GimgError("order.piece_required")
    if not isinstance(subject, str) or not subject.strip():
        raise GimgError("order.subject_required")
    sheet = _sheet(project)
    if piece not in sheet["pieceTypes"]:
        raise GimgError("brandsheet.unknown_piece", piece=str(piece))
    defaults = brandsheet.piece_defaults(sheet, piece)
    if order.get("profile") not in (None, defaults["profile"]):
        raise GimgError("order.profile_mismatch", piece=piece, profile=order["profile"], expected=defaults["profile"])
    order["profile"] = defaults["profile"]
    prompt, checks = _brand_build(project, sheet, piece, subject, order.get("cleanZone"))
    order["prompt"] = prompt
    order["sheetVersion"] = sheet["version"]
    if order.get("seed") is None and defaults["seed"] is not None:
        order["seed"] = defaults["seed"]
    if "count" not in order and defaults["count"] is not None:
        order["count"] = defaults["count"]
    info = {"checks": checks}
    model = _piece_model(project, defaults)
    if model is not None:
        info["model"] = model
    return order, info


def _piece_model(project: str, defaults: dict):
    """The piece's model (from `brandsheet.piece_defaults`) when the project's profile has another, else ``None``."""
    own = (projects.get(project)["config"].get("profiles") or {}).get(defaults["profile"], {}).get("model")
    if defaults["model"] is not None and defaults["model"] != own:
        return defaults["model"]
    return None


def piece_model(project: str, piece: str):
    """`_piece_model` of a piece of the project's sheet (what `prepare` puts in ``info["model"]``)."""
    return _piece_model(project, brandsheet.piece_defaults(_sheet(project), piece))


def plan_attempt(project: str, key: str, profile: str, *, subject=None, clean_zone=None, mode=None, prompt=None) -> tuple:
    """What `queue.new_attempts` does before it builds specs: ``(candidate, changes, checks)`` without storing anything.

    `candidate` is the order as it would be after the attempt; `changes` (``None`` when there are none) is what
    `apply_changes` stores in it; `checks` is the lint to report (or ``None``).
    - free order: `subject`, `clean_zone` or ``mode="brand"`` are ``order.not_brand``; nothing changes.
    - brand order: the prompt is assembled again from the stored (or the given) subject and clean zone with the sheet as it
      is now, and linted (``brand.blocked``). A `prompt` is ``order.brand_prompt`` unless ``mode="free"``: then the order
      becomes free with that prompt, loses ``piece``, ``subject``, ``cleanZone`` and ``sheetVersion`` (its attempts keep
      theirs) and the change goes to ``modeChanges`` (with a subject or clean zone: ``order.mode_conflict``)."""
    probe = {"key": "x", "profile": "x", "prompt": "x"}
    for name, value in (("mode", mode), ("subject", subject), ("cleanZone", clean_zone)):
        if value is not None:
            probe[name] = value
    _check_fields_of(probe)
    if prompt is not None:
        _check_fields(prompt=prompt)
    order = get(project, key, profile)
    current = order.get("mode", "free")
    if current != "brand":
        if subject is not None or clean_zone is not None or mode == "brand":
            raise GimgError("order.not_brand", order=key, profile=profile)
        return order, None, _free_checks(project, order["prompt"] if prompt is None else prompt)
    if mode == "free":
        if prompt is None or subject is not None or clean_zone is not None:
            raise GimgError("order.mode_conflict", reason="mode free needs a prompt and takes no subject or cleanZone")
        changes = {"mode": "free", "prompt": prompt, **{name: None for name in _BRAND_ONLY}}
        candidate = {k: v for k, v in {**order, **changes}.items() if v is not None}
        return candidate, changes, _free_checks(project, prompt)
    if prompt is not None:
        raise GimgError("order.brand_prompt")
    new_subject = order["subject"] if subject is None else subject
    if not new_subject.strip():
        raise GimgError("order.subject_required")
    zone = order.get("cleanZone") if clean_zone is None else clean_zone
    sheet = _sheet(project)
    built, checks = _brand_build(project, sheet, order["piece"], new_subject, zone)
    changes = {"subject": new_subject, "cleanZone": zone if (zone or "").strip() else None, "prompt": built,
               "sheetVersion": sheet["version"]}
    candidate = {k: v for k, v in {**order, **changes}.items() if v is not None}
    return candidate, changes, checks


def apply_changes(project: str, key: str, profile: str, changes: dict) -> None:
    """Store the `changes` of `plan_attempt` in the order (a ``None`` value removes the key).

    The mode is checked again under the lock: a switch to free is noted in ``modeChanges`` (nothing changes if the order
    is free by now), and brand changes for an order that became free meanwhile are ``order.not_brand``."""
    def change(order):
        if order.get("mode") != "brand":
            if changes.get("mode") == "free":
                return
            raise GimgError("order.not_brand", order=key, profile=profile)
        if changes.get("mode") == "free":
            order.setdefault("modeChanges", []).append({"from": "brand", "to": "free", "at": _now()})
        if changes.get("subject") is not None and changes["subject"] != order.get("subject"):
            reset_failures(order)  # a new subject starts the count again
        for name, value in changes.items():
            if value is None:
                order.pop(name, None)
            else:
                order[name] = copy.deepcopy(value)

    _modify(project, key, profile, change)


def add_batch(project: str, key: str, profile: str, record: dict) -> None:
    """Append the record of a batch (``{id, size, mode, warnings, createdAt, ...}``, see `queue.enqueue`) to the order's ``batches``."""
    _modify(project, key, profile, lambda order: order.setdefault("batches", []).append(copy.deepcopy(record)))


def drop_batch(project: str, key: str, profile: str, batch_id: int) -> None:
    """Undo `add_batch`: remove the latest record of batch `batch_id` (its entries were never queued)."""
    def change(order):
        batches = order.get("batches", [])
        for index in range(len(batches) - 1, -1, -1):
            if batches[index]["id"] == batch_id:
                del batches[index]
                break

    _modify(project, key, profile, change)


def attempt_for_entry(project: str, key: str, profile: str, entry_id: int):
    """The attempt made by queue entry `entry_id` (a copy), or ``None``."""
    for item in get(project, key, profile)["attempts"]:
        if item.get("queueEntry") == entry_id and type(entry_id) is int:
            return copy.deepcopy(item)
    return None


def _check_spec(spec: dict) -> None:
    """The spec of an attempt to store needs ``seed``, ``prompt`` and valid ``params`` (``order.spec_invalid`` / ``order.invalid``)."""
    missing = [k for k in ("seed", "prompt", "params") if k not in spec]
    if missing:
        raise GimgError("order.spec_invalid", missing=", ".join(missing))
    params = spec["params"]
    if isinstance(params, dict):
        extra = {k: v for k, v in params.items() if k not in ("width", "height", "model", "tileable")}
        errors = schema.validate(params, _FULL_PARAMS)
        if errors:
            raise GimgError("order.invalid", errors=errors)
        _check_fields(spec["prompt"], extra, spec["seed"])
    else:
        _check_fields(spec["prompt"], params, spec["seed"])


def _new_record(order: dict, spec: dict, new_id: int, image: str, init_image=None, strength=None) -> dict:
    """The fields every new attempt has (`add_attempt` and `add_derived`), in state ``new``."""
    record = {
        "id": new_id,
        "state": "new",
        "seed": spec["seed"],
        "prompt": spec["prompt"],
        "params": copy.deepcopy(spec["params"]),
        "references": list(spec.get("references", order["references"])),
        "initImage": init_image,
        "strength": strength,
        "image": image,
        "note": "",
        "createdAt": _now(),
    }
    record["mode"] = "brand" if spec.get("mode") == "brand" else "free"
    if record["mode"] == "brand" and isinstance(spec.get("sheetVersion"), str):
        record["sheetVersion"] = spec["sheetVersion"]
    if type(spec.get("batch")) is int:  # the batch (its first entry's id) of the queue entry that made it
        record["batch"] = spec["batch"]
    if spec.get("draft") is True:  # only drafts carry the key, so stored orders keep their shape
        record["draft"] = True
    if isinstance(spec.get("negative"), str) and spec["negative"]:  # same for the negative prompt
        record["negative"] = spec["negative"]
    return record


def add_attempt(project: str, key: str, profile: str, spec: dict, entry_id=None) -> int:
    """Append an attempt in state ``new`` (used by the worker after generating); returns its id.

    Ids are sequential from 1. `spec` needs ``seed``, ``prompt`` and ``params``; ``references``
    defaults to the order's; ``engine`` / ``engineVersion`` / ``log`` (strings, optional), ``command`` (list of strings) and ``modelFiles`` (name by kind) are stored as given when they have that type (D34). F2.8: ``raw`` (a string, the raw image),
    ``compose`` (an object, what was composed) and ``composeError`` (``{"code": str, "params": object}``, the composition failed) are
    stored as given when they have that type. Without `entry_id`, ``image`` is ``attempts/<id>.png``, relative to the order
    folder. With `entry_id` (the queue entry that made it) ``image`` is ``attempts/q<entry>.png`` and the
    attempt records ``queueEntry``; the call is idempotent per entry: if an attempt with that
    ``queueEntry`` exists, its id is returned and nothing is added."""
    if entry_id is not None and (type(entry_id) is not int or entry_id < 1):
        raise GimgError("order.spec_invalid", missing="entry_id")
    _check_spec(spec)

    def change(order):
        if entry_id is not None:
            for item in order["attempts"]:
                if item.get("queueEntry") == entry_id:
                    return item["id"]
        new_id = max((a["id"] for a in order["attempts"]), default=0) + 1
        image = "attempts/%d.png" % new_id if entry_id is None else entry_image_name(entry_id)
        record = _new_record(order, spec, new_id, image, spec.get("initImage"), spec.get("strength"))
        if entry_id is not None:
            record["queueEntry"] = entry_id
        for extra in ("engine", "engineVersion", "log"):  # which engine made it (the manifest repeats the first two)
            if isinstance(spec.get(extra), str):
                record[extra] = spec[extra]
        command, files = spec.get("command"), spec.get("modelFiles")  # D34: how to repeat it
        if isinstance(command, list) and all(isinstance(a, str) for a in command):
            record["command"] = list(command)
        if isinstance(files, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
            record["modelFiles"] = dict(files)
        if isinstance(spec.get("raw"), str):
            paths.inside(_order_dir(project, key, profile), spec["raw"])  # D25: the guard of `set_composed`
            record["raw"] = spec["raw"]
        if isinstance(spec.get("compose"), dict):
            record["compose"] = copy.deepcopy(spec["compose"])
        error = spec.get("composeError")
        if isinstance(error, dict) and isinstance(error.get("code"), str) and isinstance(error.get("params"), dict):
            record["composeError"] = {"code": error["code"], "params": copy.deepcopy(error["params"])}
            if isinstance(error.get("templateId"), str):
                record["composeError"]["templateId"] = error["templateId"]
            if isinstance(error.get("layout"), dict) and error["layout"]:
                record["composeError"]["layout"] = copy.deepcopy(error["layout"])
            if "raw" in record:  # not composed: the raw image is the one to show until it is
                record["image"] = record["raw"]
        order["attempts"].append(record)
        return new_id

    return _modify(project, key, profile, change)


_CROP_TMP = ".crop."  # temp-file marker of `add_derived` in attempts/
_CROP_TMP_RE = re.compile(r"^\.\d+" + re.escape(_CROP_TMP) + r".*\.tmp$")


def add_derived(project: str, key: str, profile: str, spec: dict, derived_from: dict, png_data: bytes) -> dict:
    """Append a derived attempt (`gimg crop`) and write its image, as one step; returns the record (a copy).

    The record is a new one in state ``new`` with sequential id, ``image`` ``attempts/<id>.png`` (no ``queueEntry``, ``raw``,
    ``compose`` or ``composeError``) and ``derivedFrom`` = a copy of `derived_from` (``{"profile", "key", "attempt", "box",
    "lockRatio"}``). `spec` has ``seed``, ``prompt`` and ``params`` as `add_attempt` asks, plus the optional ``references``,
    ``negative`` and ``draft`` it copies. `png_data` are the bytes of the image.

    Everything happens under the lock of ``order.json``: the image is written to a temporary file in ``attempts/`` and
    renamed to its final name, then the order is saved. If anything fails the final file is removed and the order is
    not saved, so there is never an image without record nor a record without image (D25: the path is guarded)."""
    _check_spec(spec)
    if not isinstance(derived_from, dict) or not isinstance(png_data, (bytes, bytearray)):
        raise GimgError("order.spec_invalid", missing="derivedFrom")
    path = _order_file(project, key, profile)
    if not path.exists():
        raise GimgError("order.unknown", project=project, order=key, profile=profile)
    folder = _order_dir(project, key, profile)
    with fsutil.lock(path):
        order = _read(project, key, profile)
        new_id = max((a["id"] for a in order["attempts"]), default=0) + 1
        image = "attempts/%d.png" % new_id
        final = paths.inside(folder, image)
        record = _new_record(order, spec, new_id, image)
        record["derivedFrom"] = copy.deepcopy(derived_from)
        order["attempts"].append(record)
        order["updatedAt"] = _now()
        for stale in (final.parent.iterdir() if final.parent.is_dir() else ()):  # attempts/ may not exist yet
            if not _CROP_TMP_RE.match(stale.name):  # remains of a crop killed mid-write (only add_derived
                continue                              # makes them, under this lock); any other hidden file stays
            with contextlib.suppress(OSError):
                stale.unlink()
        fsutil.write_bytes_atomic(final, png_data, prefix=".%d%s" % (new_id, _CROP_TMP))
        try:
            fsutil.write_json(path, order)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(final)
            raise
    return copy.deepcopy(record)


def set_composed(project: str, key: str, profile: str, attempt_id: int, compose: dict) -> dict:
    """Record that attempt `attempt_id` was (re)composed: ``image`` becomes the composed file, ``raw`` the raw one,
    ``compose`` what was done, and ``composeError`` goes away. Returns the attempt (a copy).

    The raw image is the attempt's ``raw``, else its ``image`` as ``<stem>.raw.png`` (an attempt made before F2.8); the
    composed file is the raw one without ``.raw`` (``attempts/q3.raw.png`` -> ``attempts/q3.png``). Both stay inside the
    order folder (D25). Nothing is read or written on disk: that is the caller's job."""
    if not isinstance(compose, dict):
        raise GimgError("order.spec_invalid", missing="compose")

    def change(order):
        item = _attempt(order, attempt_id)
        raw, item["image"] = compose_names(item)
        item["raw"] = raw
        item["compose"] = copy.deepcopy(compose)
        item.pop("composeError", None)
        paths.inside(_order_dir(project, key, profile), item["image"])
        paths.inside(_order_dir(project, key, profile), raw)
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def set_compose_error(project: str, key: str, profile: str, attempt_id: int, error: dict, template_id=None,
                      layout=None) -> dict:
    """Record that the composition of attempt `attempt_id` failed (or, with ``compose.pending``, has not finished):
    ``composeError`` becomes ``{"code", "params"}`` and ``compose`` goes away; ``image`` becomes the raw image, which
    stands in until `set_composed`. Returns the attempt (a copy). Nothing is read or written on disk.

    The template of the composition (F4b) is kept as ``composeError.templateId`` so that composing again does not fall
    back to another: `template_id`, else the one of the error or of the ``compose`` being replaced. The same goes for
    the layout of the elements (F4c): `layout` (``{}`` for none), else the one of the error or of the ``compose``."""
    if not (isinstance(error, dict) and isinstance(error.get("code"), str) and isinstance(error.get("params"), dict)):
        raise GimgError("order.spec_invalid", missing="composeError")

    def change(order):
        item = _attempt(order, attempt_id)
        kept = template_id or (item.get("composeError") or {}).get("templateId") \
            or (item.get("compose") or {}).get("templateId")
        kept_layout = layout if layout is not None else \
            (item.get("composeError") or {}).get("layout") or (item.get("compose") or {}).get("layout")
        item["composeError"] = {"code": error["code"], "params": copy.deepcopy(error["params"])}
        if isinstance(kept, str):
            item["composeError"]["templateId"] = kept
        if kept_layout:
            item["composeError"]["layout"] = copy.deepcopy(kept_layout)
        item.pop("compose", None)
        if isinstance(item.get("raw"), str):
            paths.inside(_order_dir(project, key, profile), item["raw"])
            item["image"] = item["raw"]
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def set_score(project: str, key: str, profile: str, attempt_id: int, score: dict) -> dict:
    """Store the grade of attempt `attempt_id`: ``score`` = ``{"value": 0-10, "traits": [...], "unmeasured": [...],
    "sheetVersion"}`` (the last is optional). ``state`` is not touched. Returns the attempt (a copy)."""
    value = score.get("value") if isinstance(score, dict) else None
    if type(value) not in (int, float) or not 0 <= value <= 10:
        raise GimgError("order.spec_invalid", missing="score")

    def change(order):
        item = _attempt(order, attempt_id)
        item["score"] = copy.deepcopy(score)
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def graded(project: str, mode) -> bool:
    """Whether an attempt of this ``mode`` gets a grade: a brand one, or any of a project with a brand sheet (that one only
    informs: `informative`)."""
    return mode == "brand" or bool((projects.get(project)["config"].get("brand") or {}).get("sheet"))


def grade_attempt(project: str, key: str, profile: str, attempt: dict, lang=None):
    """Measure `attempt` against the project's brand and store its grade (`set_score`); returns the attempt (a copy), or
    ``None`` when there is no grade (nothing stored). The raw image is measured when there is one (composing adds text)."""
    palette, refs, traits = grade.project_inputs(project, lang=lang)
    res = grade.grade(raw_image(project, key, profile, attempt), palette, refs, traits)
    if res.get("score") is None:
        return None
    score = {"value": res["score"], "traits": res["traits"], "unmeasured": res["unmeasured"]}
    version = None  # graded against the current sheet: its version, not the attempt's
    with contextlib.suppress(Exception):
        version = brandsheet.resolve(project).get("version")
    if version:
        score["sheetVersion"] = version
    return set_score(project, key, profile, attempt["id"], score)


def regrade(project: str, key: str, profile: str, attempt_id: int, lang=None) -> dict:
    """Recalculate the grade of one attempt, by hand; returns the attempt. Only the score changes: no state, failure, stop or
    discard. A draft or a free attempt of a project without a sheet is ``grade.not_gradable``; nothing to grade against is
    ``grade.no_score`` (the stored grade stays)."""
    attempt = _attempt(get(project, key, profile), attempt_id)
    if attempt.get("draft") is True or not graded(project, attempt.get("mode")):
        raise GimgError("grade.not_gradable", attempt=attempt_id)
    done = grade_attempt(project, key, profile, attempt, lang)
    if done is None:
        raise GimgError("grade.no_score", attempt=attempt_id)
    return done


def stale_grades(project: str, key: str | None = None, profile: str | None = None) -> list:
    """``[{key, profile, id}]`` of the attempts (of one order, or of the whole project) whose grade was calculated with another
    version of the sheet. Without a sheet nothing is stale; a configured sheet that does not resolve is its own error."""
    found = list_orders(project) if key is None else [get(project, key, profile)]
    if not (projects.get(project)["config"].get("brand") or {}).get("sheet"):
        return []
    version = brandsheet.resolve(project).get("version")
    return [{"key": o["key"], "profile": o["profile"], "id": a["id"]} for o in found for a in o["attempts"]
            if version and (a.get("score") or {}).get("sheetVersion") not in (None, version)]


def regrade_stale(project: str, key: str | None = None, profile: str | None = None, lang=None,
                  guard=contextlib.nullcontext) -> tuple:
    """`regrade` each of `stale_grades`, each inside ``guard()`` (the service's heavy slot). Returns ``(done, failed)``: the
    items recalculated and ``(item, GimgError)`` of those that could not be (they stay stale). ``api.heavy_busy`` stops the
    run; asking again goes on with what is still stale."""
    done, failed = [], []
    for item in stale_grades(project, key, profile):
        try:
            with guard():
                regrade(project, item["key"], item["profile"], item["id"], lang)
        except GimgError as exc:
            if exc.code == "api.heavy_busy":
                raise
            failed.append((item, exc))
        else:
            done.append(item)
    return done, failed


def clear_compose_error(project: str, key: str, profile: str, attempt_id: int) -> dict:
    """Drop ``composeError`` (and ``compose``) of attempt `attempt_id`, for a profile that no longer composes: its ``image``
    is then the raw one, which already is what `set_compose_error` left. Returns the attempt (a copy). Nothing on disk."""
    def change(order):
        item = _attempt(order, attempt_id)
        item.pop("composeError", None)
        item.pop("compose", None)
        if isinstance(item.get("raw"), str):
            paths.inside(_order_dir(project, key, profile), item["raw"])
            item["image"] = item["raw"]
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def failure_limit(project: str) -> int:
    """How many failed batches in a row block a brand order of the project (``brand.failureLimit``, else `FAILURE_LIMIT`)."""
    limit = (projects.get(project)["config"].get("brand") or {}).get("failureLimit")
    return limit if type(limit) is int and limit >= 1 else FAILURE_LIMIT


def reset_failures(order: dict) -> None:
    """Put the order's failure counter back to zero (an order that never failed keeps no ``failures``)."""
    if isinstance(order.get("failures"), dict):
        order["failures"]["count"] = 0
        order["failures"]["reasons"] = []
    if isinstance(order.get("troubleshooting"), dict):
        order["troubleshooting"]["extendPending"] = False  # a restart leaves no extension waiting
        order["troubleshooting"]["extendUsed"] = False  # and a new cycle may use one again


def add_failure(order: dict, project: str, *, batch=None, attempt=None, reason=None) -> dict:
    """Count one failure in `order` (edits it in place): ``failures.count`` +1, ``limit`` as the project has it now, and
    the reason ``{batch?, attempt?, trait?, text?, at}`` appended. Returns ``order["failures"]``."""
    record = order.setdefault("failures", {"count": 0, "limit": FAILURE_LIMIT, "reasons": []})
    record["limit"] = failure_limit(project)
    record["count"] += 1
    item = {k: v for k, v in (("batch", batch), ("attempt", attempt)) if v is not None}
    item.update(reason or {})
    item["at"] = _now()
    record["reasons"].append(item)
    return record


def _reason_traits(project: str):
    """The traits a reason may name (the sheet's ``acceptance`` traits and unmeasured ones), or ``None`` without a usable sheet."""
    try:
        acceptance = brandsheet.resolve(project).get("acceptance") or {}
    except GimgError:
        return None
    return set(acceptance.get("traits") or ()) | {u["id"] for u in acceptance.get("unmeasured") or ()}


def check_reason(project: str, reason, required: bool = False):
    """A "No" reason, ``{"trait": <trait of the sheet or "other">, "text"?: note}`` (``other`` needs the note); returns it
    normalised, ``None`` if absent and not `required`. Anything else is ``order.reason_invalid``."""
    if reason is None and not required:
        return None

    def bad(why):
        return GimgError("order.reason_invalid", reason=why)

    if not isinstance(reason, dict) or not reason or not set(reason) <= {"trait", "text"}:
        raise bad("an object with trait and, optionally, text")
    trait, text = reason.get("trait"), reason.get("text")
    if not isinstance(trait, str) or not trait or len(trait) > 80:
        raise bad("trait is required")
    if text is not None and not (isinstance(text, str) and text.strip() and len(text) <= 500):
        raise bad("text must be a non-empty string of at most 500 characters")
    if trait == "other":
        if text is None:
            raise bad("other needs a text")
    elif trait == "score":  # the reason of a discard by grade (`discard_proposed`, a failure by grade): its text is the grade
        try:
            finite = math.isfinite(float(text))
        except (TypeError, ValueError):
            finite = False
        if not finite:  # "nan", "inf"... are no grade
            raise bad("score needs its grade as text")
    else:
        known = _reason_traits(project)
        if known is not None and trait not in known:
            raise bad("unknown trait %s" % trait)
    return {k: v for k, v in (("trait", trait), ("text", text)) if v is not None}


def mark(project: str, key: str, profile: str, attempt_id: int, state: str, reason=None) -> dict:
    """Set an attempt's state (new|candidate|discarded); the chosen one cannot be discarded.

    `reason` (``{"trait", "text"?}``, see `check_reason`) is the "No" of the person and goes with ``discarded`` only; it is stored in
    the attempt (and removed when the attempt leaves ``discarded``). In a brand order, when every attempt of a batch is
    discarded (the batch has all its ``size`` attempts, so a cancelled or failed entry never makes one) the batch fails: once, with
    this reason, in ``failures`` and in its ``batches`` record (``failed``, ``reason``)."""
    if state not in STATES:
        raise GimgError("order.state_invalid", state=str(state), states=", ".join(STATES))
    if reason is not None and state != "discarded":
        raise GimgError("order.reason_invalid", reason="only with discarded")
    reason = check_reason(project, reason)

    def change(order):
        item = _attempt(order, attempt_id)
        if state == "discarded" and order["chosen"] == attempt_id:
            raise GimgError("order.discard_chosen", attempt=attempt_id)
        set_state(project, key, profile, item, state)
        item.pop("reason", None)
        if state == "discarded":
            if reason:
                item["reason"] = reason
            _fail_whole_batch(order, project, item, reason)
        return copy.deepcopy(item)

    return modify_moving(project, key, profile, _only(attempt_id), change)


class _MoreToLock(Exception):
    """`modify_moving`: the order grew an attempt to move whose compose lock is not held."""


def _only(attempt_id):
    """The `touched` of `modify_moving` for one attempt (none if the order does not have it: `change` says so)."""
    return lambda order: [a["id"] for a in order["attempts"] if type(attempt_id) is int and a["id"] == attempt_id]


def modify_moving(project: str, key: str, profile: str, touched, change):
    """`_modify` for a `change` that may move the files of the attempts ``touched(order)`` (their ids): their compose locks
    are held, so no composition is writing them meanwhile. The compose locks are taken first, in id order, and then the
    order's: the same order the worker and `compose.recompose` follow (D25: nothing waits for a compose lock inside
    `_modify`). If by then `touched` names an attempt that is not locked, nothing is changed and it starts again. Only the
    order file is read: like `_modify`, it works when the project configuration does not load."""
    while True:
        ids = set(touched(_read(project, key, profile)))  # not `get`: it loads the project; `order.unknown` as `_modify`

        def checked(order):
            if not set(touched(order)) <= ids:
                raise _MoreToLock()
            return change(order)

        with contextlib.ExitStack() as locks:
            for attempt_id in sorted(ids):
                locks.enter_context(fsutil.lock(compose_lock_path(project, key, profile, attempt_id)))
            try:
                return _modify(project, key, profile, checked)
            except _MoreToLock:
                continue


def set_state(project: str, key: str, profile: str, item: dict, state: str) -> None:
    """Set ``item["state"]`` (edits the attempt in place, inside `_modify`). Discarding moves its image (and the raw one) from
    ``attempts/`` to ``discarded/`` and notes ``discardedAt``; leaving ``discarded`` moves them back. The grade and the note stay in the attempt; the reason is not
    touched here: `mark` removes it when the attempt leaves ``discarded`` and sets the new one when it is discarded again.
    Leaving ``discarded`` with the image in neither folder raises ``order.file_missing`` before anything changes (the raw one
    may be missing)."""
    was = item.get("state") == "discarded"
    if state != "discarded" and was:
        _check_image_present(project, key, profile, item, DISCARD_DIR, "attempts")
    item["state"] = state
    if state == "discarded" and not was:
        _relocate(project, key, profile, item, "attempts", DISCARD_DIR)
        item["discardedAt"] = _now()
    elif state != "discarded" and was:
        _relocate(project, key, profile, item, DISCARD_DIR, "attempts")
        item.pop("discardedAt", None)


def _check_image_present(project: str, key: str, profile: str, item: dict, source: str, target: str) -> None:
    """``order.file_missing`` if the ``image`` of `item` is in `source` and its file is neither there nor in `target`."""
    rel = item.get("image")
    if not isinstance(rel, str) or not rel.startswith(source + "/"):
        return
    folder = _order_dir(project, key, profile)
    if not paths.inside(folder, rel).is_file() and not paths.inside(folder, target + rel[len(source):]).is_file():
        raise GimgError("order.file_missing", attempt=item.get("id"), path=rel)


def _relocate(project: str, key: str, profile: str, item: dict, source: str, target: str) -> None:
    """Move the files ``image`` and ``raw`` of `item` from the folder `source` to `target` (both inside the order folder, D25) and
    rewrite the fields. A file that is not there is left alone, and so is its field (the record then still says where it is)."""
    folder = _order_dir(project, key, profile)
    for field in ("image", "raw"):
        rel = item.get(field)
        if not isinstance(rel, str) or not rel.startswith(source + "/"):
            continue
        new = target + rel[len(source):]
        origin, goal = paths.inside(folder, rel), paths.inside(folder, new)
        if origin.is_file():
            goal.parent.mkdir(parents=True, exist_ok=True)
            os.replace(origin, goal)
        elif not goal.is_file():
            continue
        item[field] = new


def _fail_whole_batch(order: dict, project: str, item: dict, reason) -> None:
    """`item` was discarded by the person: if that leaves its batch with every attempt discarded, the batch is a failure
    (once, see `count_batch_failure`). A batch of drafts never is (Q-29)."""
    if order.get("mode") != "brand" or type(item.get("batch")) is not int or item.get("draft") is True:
        return
    for record in order.get("batches", ()):
        if record["id"] == item["batch"] and not record.get("failed"):
            mine = [a for a in order["attempts"] if a.get("batch") == record["id"]]
            if len(mine) >= record["size"] and all(a["state"] == "discarded" for a in mine):
                record["failed"] = True
                if reason:
                    record["reason"] = dict(reason)
                count_batch_failure(order, project, record["id"], attempt=item["id"], reason=reason)


def count_batch_failure(order: dict, project: str, batch: int, *, attempt=None, reason=None) -> None:
    """The person failed batch `batch` (edits `order` in place): one failure, unless the batch is already in the counter (its
    failure by grade, still in ``failures.reasons``: a reset empties them). Then nothing is added and the person's
    `reason`, if any (not one by grade), takes the place of the one in that entry."""
    entries = (order.get("failures") or {}).get("reasons") or ()
    live = next((r for r in entries if r.get("batch") == batch), None)
    if live is None:
        add_failure(order, project, batch=batch, attempt=attempt, reason=reason)
    elif reason and reason.get("trait") != "score":
        live.pop("trait", None)
        live.pop("text", None)
        live.update(reason)


def _discard_config(project: str) -> tuple:
    """``(calibrated, below)`` of the project config: ``brand.gradeCalibrated`` and ``brand.discardBelow`` (`DISCARD_BELOW`)."""
    brand = projects.get(project)["config"].get("brand") or {}
    below = brand.get("discardBelow")
    from .queue import STOP_SCORE  # here: queue imports this module
    below = below if type(below) in (int, float) and 0 < below <= STOP_SCORE else DISCARD_BELOW
    return brand.get("gradeCalibrated") is True, below


def informative(item: dict) -> bool:
    """Whether the grade of attempt `item` only informs (it is not a brand attempt): it never fails, stops, discards or moves
    a delivery file. ``mode`` is the attempt's own, absent = free."""
    return item.get("mode") != "brand"


def _grade_under(order: dict, item: dict, below):
    """The grade of `item` if it is to be discarded for it (under `below`, a brand attempt, not discarded nor chosen), else
    ``None``."""
    value = (item.get("score") or {}).get("value")
    if informative(item):
        return None
    if item["state"] != "discarded" and item["id"] != order["chosen"] and type(value) in (int, float) and value < below:
        return value
    return None


def _score_reason(value) -> dict:
    return {"trait": "score", "text": "%.1f" % value}


def _in_batch(item: dict, batch) -> bool:
    """Whether `item` belongs to `batch` (the id of its first entry); every attempt when `batch` is ``None``."""
    return batch is None or item.get("batch") == batch


def discard_proposal(project: str, key: str, profile: str, batch=None) -> dict:
    """The discard that is proposed ("Descartar los N"): ``{enabled, below, attempts: [{id, score}]}``. It lists the attempts of
    a brand order (``enabled``; no calibration needed: the person decides, only `auto_discard` waits for it) that are not
    discarded nor chosen and whose grade is under ``brand.discardBelow`` (`DISCARD_BELOW`); with `batch`, only those of that
    batch (the id of its first entry). Nothing is changed."""
    order = get(project, key, profile)
    _, below = _discard_config(project)
    enabled = order.get("mode") == "brand"
    listed = []
    for item in order["attempts"] if enabled else ():
        value = _grade_under(order, item, below) if _in_batch(item, batch) else None
        if value is not None:
            listed.append({"id": item["id"], "score": value})
    return {"enabled": enabled, "below": below, "attempts": listed}


def _settings_file(project: str) -> Path:
    """gimg's own settings of a project (never the person's configuration nor the sheet): ``<data>/projects/<p>/settings.json``."""
    return paths.project_data_dir(project) / "settings.json"


def _auto_discard_switch(project: str) -> bool:
    """What the person set with `set_auto_discard`; never set: the sheet's ``acceptance.autoDiscard`` (off without a usable
    sheet). A settings file that cannot be read means off: it may hold a "no"."""
    try:
        stored = fsutil.read_json(_settings_file(project), default={})
        value = stored.get("autoDiscard")
    except (OSError, ValueError, AttributeError):
        return False
    if value is not None:
        return value is True
    try:
        return (brandsheet.resolve(project).get("acceptance") or {}).get("autoDiscard") is True
    except GimgError:
        return False


def auto_discard_state(project: str) -> dict:
    """The automatic discard of a project: ``{enabled, calibrated, below}``. ``enabled`` is what the worker obeys: the grade is
    calibrated (``brand.gradeCalibrated``) and the switch is on (`set_auto_discard`, by default the sheet's)."""
    calibrated, below = _discard_config(project)
    return {"enabled": calibrated and _auto_discard_switch(project), "calibrated": calibrated, "below": below}


def set_auto_discard(project: str, enabled: bool) -> dict:
    """Switch the automatic discard of a project on or off; returns `auto_discard_state`. Switching it on while the grade is
    not calibrated is ``brand.not_calibrated``; switching it off is always accepted."""
    calibrated, _ = _discard_config(project)
    if enabled and not calibrated:
        raise GimgError("brand.not_calibrated", project=project)
    path = _settings_file(project)
    with fsutil.lock(path):
        try:
            stored = fsutil.read_json(path, default={})
        except ValueError:
            stored = {}
        stored = stored if isinstance(stored, dict) else {}
        stored["autoDiscard"] = bool(enabled)
        fsutil.write_json(path, stored)
    return auto_discard_state(project)


def auto_discard(project: str, key: str, profile: str, attempt_id: int) -> bool:
    """The automatic discard of one graded attempt, when `auto_discard_state` is enabled: discards it (reason: its grade) if it
    is of a brand order, not chosen nor already discarded, and graded under ``below``. Unlike `mark`, it never counts the
    "whole batch discarded" failure, which is for discards by hand. Returns whether it discarded."""
    state = auto_discard_state(project)
    if not state["enabled"]:
        return False

    def change(order):
        item = _attempt(order, attempt_id)
        value = _grade_under(order, item, state["below"]) if order.get("mode") == "brand" else None
        if value is None:
            return False
        set_state(project, key, profile, item, "discarded")
        item["reason"] = _score_reason(value)
        return True

    return modify_moving(project, key, profile, _only(attempt_id), change)


def discard_proposed(project: str, key: str, profile: str, batch=None) -> dict:
    """Apply `discard_proposal`: discard those attempts (files to ``discarded/``, the grade as their reason; a batch left
    with every attempt discarded fails, as with `mark`); with `batch`, only those of that batch, as `discard_proposal`.
    What is discarded is decided and saved in one locked change. Returns ``{enabled, below, attempts}`` with what was
    discarded; nothing happens while the proposal is off."""
    proposal = discard_proposal(project, key, profile, batch=batch)
    if not proposal["attempts"]:
        return proposal
    below = proposal["below"]

    def touched(order):
        if order.get("mode") != "brand":  # it may have become free since the proposal
            return []
        return [a["id"] for a in order["attempts"] if _in_batch(a, batch) and _grade_under(order, a, below) is not None]

    def change(order):
        if order.get("mode") != "brand":
            return {"enabled": False, "below": below, "attempts": []}
        done = []
        for item in order["attempts"]:
            value = _grade_under(order, item, below) if _in_batch(item, batch) else None
            if value is None:
                continue
            set_state(project, key, profile, item, "discarded")
            item["reason"] = _score_reason(value)
            _fail_whole_batch(order, project, item, item["reason"])
            done.append({"id": item["id"], "score": value})
        return {"enabled": True, "below": below, "attempts": done}

    return modify_moving(project, key, profile, touched, change)


def note(project: str, key: str, profile: str, attempt_id: int, text: str) -> dict:
    """Replace an attempt's note (``""`` clears it)."""
    if not isinstance(text, str):
        raise GimgError("order.note_invalid")

    def change(order):
        item = _attempt(order, attempt_id)
        item["note"] = text
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def set_approved(project: str, key: str, profile: str, attempt_id: int, when) -> dict:
    """Set (`when`, an ISO time) or drop (None) the ``approved`` mark of an attempt: it passed and is kept in
    ``aprobadas/`` unless it is the chosen one. Returns the attempt (a copy)."""
    def change(order):
        item = _attempt(order, attempt_id)
        if when is None:
            item.pop("approved", None)
        else:
            item["approved"] = when
        return copy.deepcopy(item)

    return _modify(project, key, profile, change)


def check_choosable(attempt: dict) -> None:
    """The one eligibility rule: a discarded attempt, a draft and one whose composition failed (its ``image`` is the raw
    one; `gimg compose` fixes it) cannot be chosen (raises, else returns)."""
    if attempt["state"] == "discarded":
        raise GimgError("order.choose_discarded", attempt=attempt["id"])
    if attempt.get("draft") is True:
        raise GimgError("order.choose_draft", attempt=attempt["id"])
    if "composeError" in attempt:
        raise GimgError("order.choose_uncomposed", attempt=attempt["id"])


def choose(project: str, key: str, profile: str, attempt_id: int) -> dict:
    """Choose an attempt; returns ``{"old": id|None, "new": id}`` for delivery to act on.

    The previous chosen (even ``None``) is pushed to ``chosenHistory``. A discarded attempt and a draft
    cannot be chosen. Choosing the already chosen attempt changes nothing (``old == new``, no push)."""
    def change(order):
        item = _attempt(order, attempt_id)
        check_choosable(item)
        old = order["chosen"]
        if old != attempt_id:
            order["chosenHistory"].append(old)
            order["chosen"] = attempt_id
        return {"old": old, "new": attempt_id}

    return _modify(project, key, profile, change)


def undo(project: str, key: str, profile: str) -> dict:
    """Pop the last chosen from the history (may be ``None``); returns ``{"old", "new"}``.

    Errors with ``order.history_empty`` if there is nothing to undo, ``order.undo_discarded`` if the previous chosen is
    discarded and ``order.undo_uncomposed`` if its composition failed (`check_choosable` refuses it for the same reason)."""
    def change(order):
        if not order["chosenHistory"]:
            raise GimgError("order.history_empty", order=order["key"], profile=order["profile"])
        old = order["chosen"]
        target = order["chosenHistory"][-1]
        if target is not None:
            destination = _attempt(order, target)
            if destination["state"] == "discarded":
                raise GimgError("order.undo_discarded", attempt=target)
            if "composeError" in destination:  # its image is the raw one: it would be delivered as if composed
                raise GimgError("order.undo_uncomposed", attempt=target)
        order["chosenHistory"].pop()
        order["chosen"] = target
        return {"old": old, "new": order["chosen"]}

    return _modify(project, key, profile, change)


def get(project: str, key: str, profile: str) -> dict:
    """The order record (a fresh copy); ``order.unknown`` if it does not exist."""
    projects.get(project)
    return _read(project, key, profile)


def peek(project: str, key: str, profile: str):
    """The order record, read without lock or checks, or ``None`` if it cannot be read (for the queue, which only looks)."""
    try:
        return _shape(fsutil.read_json(_order_file(project, key, profile)), "")
    except (GimgError, OSError, ValueError):
        return None


def list_orders(project: str, profile: str | None = None, chosen: bool | None = None, skip_corrupt: bool = False) -> list:
    """Orders of a project sorted by (key, profile). `chosen` True/False keeps only orders with/without
    a chosen attempt; `profile` keeps one profile."""
    projects.get(project)
    base = paths.project_data_dir(project) / "orders"
    found = []
    for folder, _dirs, files in os.walk(base):
        if _ORDER_FILE not in files or not os.path.basename(folder).startswith("@"):
            continue
        file = Path(folder) / _ORDER_FILE
        try:
            record = _shape(fsutil.read_json(file), file)
        except (OSError, ValueError, GimgError):
            if skip_corrupt:  # `failures.list_rows`: an unreadable order is not the rows' business
                continue
            raise GimgError("order.corrupt", path=str(file))
        if profile is not None and record["profile"] != profile:
            continue
        if chosen is not None and (record["chosen"] is not None) != chosen:
            continue
        found.append(record)
    _current_limit(project, found)
    return sorted(found, key=lambda r: (r["key"], r["profile"]))


def _current_limit(project: str, records: list) -> None:
    """The listed counters show the limit configured now, as the order's own page does (`failures.view`); the stored one
    stands in when the project's configuration cannot be read. Nothing is written."""
    counted = [r["failures"] for r in records if isinstance(r.get("failures"), dict)]
    if not counted:
        return
    try:
        limit = failure_limit(project)
    except GimgError:
        return
    for record in counted:
        record["limit"] = limit

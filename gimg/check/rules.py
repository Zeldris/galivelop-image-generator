"""Acceptance rules and the `gimg check` executor (FC.2).

A rule says which primitive measures what and which range of the value cumple: ``{"id", "piece"?, "prim", "params"?,
"metric", "min"?, "max"?, "severity"}``. `severity` is ``hard`` (if it fails the image is not approved) or ``soft``
(adds to the percentage). The report has one entry per rule (value, ok, the data to draw it) and the score is the
percentage of rules met; with a failed hard rule there is no score (``None``). Nothing here is an opaque number."""
from __future__ import annotations

import json
import os

from ..errors import GimgError
from . import grid as _grid
from . import prims

SEVERITIES = ("hard", "soft")
# primitive -> (metrics it can judge, params it needs, params it allows besides those)
PRIMS = {
    "free_zone": (("free_pct",), ("zone",), ("bg",)),
    "object_box": (("area_pct", "x", "y", "w", "h"), (), ("bg",)),
    "horizon": (("y", "strength"), (), ()),
    "safe_crop": (("object_inside_pct",), ("ratio",), ("bg",)),
    "color_share": (("share",), ("families", "family"), ()),
}


def _bad(rule, reason):
    rid = rule.get("id") if isinstance(rule, dict) and isinstance(rule.get("id"), str) else "?"
    return GimgError("check.bad_rule", id=rid, reason=reason)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_params(rule, params):
    """Type of each param, so a wrong one is `check.bad_rule` and not a TypeError in the primitive."""
    if "zone" in params:
        z = params["zone"]
        if not (isinstance(z, list) and len(z) == 4 and all(_num(v) for v in z)):
            raise _bad(rule, "params.zone (list of 4 numbers)")
    if "ratio" in params and not _num(params["ratio"]):
        raise _bad(rule, "params.ratio (number)")
    if "families" in params:
        f = params["families"]
        if not (isinstance(f, list) and f and all(isinstance(v, str) for v in f)):
            raise _bad(rule, "params.families (list of strings)")
    if "family" in params and not isinstance(params["family"], str):
        raise _bad(rule, "params.family (string)")
    if "bg" in params:
        b = params["bg"]
        if not (isinstance(b, str) or (isinstance(b, list) and len(b) == 3
                                       and all(isinstance(v, int) and not isinstance(v, bool) for v in b))):
            raise _bad(rule, "params.bg (string or 3 integers)")


def validate_rule(rule) -> dict:
    """The rule itself or ``GimgError("check.bad_rule")`` naming what is wrong."""
    if not isinstance(rule, dict):
        raise _bad(rule, "not an object")
    known = {"id", "piece", "prim", "params", "metric", "min", "max", "severity"}
    extra = sorted(set(rule) - known)
    if extra:
        raise _bad(rule, "unknown field " + extra[0])
    if not isinstance(rule.get("id"), str) or not rule["id"]:
        raise _bad(rule, "id")
    if "piece" in rule and not isinstance(rule["piece"], str):
        raise _bad(rule, "piece")
    if rule.get("prim") not in PRIMS:
        raise _bad(rule, "prim (%s)" % ", ".join(PRIMS))
    metrics, needs, allows = PRIMS[rule["prim"]]
    if rule.get("metric") not in metrics:
        raise _bad(rule, "metric (%s)" % ", ".join(metrics))
    params = rule.get("params", {})
    if not isinstance(params, dict):
        raise _bad(rule, "params")
    for k in needs:
        if k not in params:
            raise _bad(rule, "params." + k)
    for k in params:
        if k not in needs + allows:
            raise _bad(rule, "unknown param " + k)
    _check_params(rule, params)
    if rule.get("severity") not in SEVERITIES:
        raise _bad(rule, "severity (hard, soft)")
    if "min" not in rule and "max" not in rule:
        raise _bad(rule, "min or max")
    for k in ("min", "max"):
        if k in rule and (isinstance(rule[k], bool) or not isinstance(rule[k], (int, float))):
            raise _bad(rule, k)
    if "min" in rule and "max" in rule and rule["min"] > rule["max"]:
        raise _bad(rule, "min > max")
    return rule


def validate(rules) -> list:
    if not isinstance(rules, list):
        raise GimgError("check.bad_rule", id="?", reason="not a list")
    seen = set()
    for r in rules:
        validate_rule(r)
        if r["id"] in seen:
            raise _bad(r, "duplicate id")
        seen.add(r["id"])
    return rules


def load_rules(path) -> list:
    """Rules from a JSON file: the list itself or ``{"rules": [...]}`` (or a sheet's ``acceptance``)."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        raise GimgError("check.bad_rules_file", path=str(path))
    if isinstance(data, dict):
        data = (data.get("acceptance") or data).get("rules")
    return validate(data)


def _evaluate(grid, rule) -> tuple:
    """``(value, evidence)`` of one rule; evidence = ``{"kind", "rel": [x,y,w,h]}`` or a horizon ``{"kind", "y"}``."""
    p, prim, metric = rule.get("params", {}), rule["prim"], rule["metric"]
    bg = p.get("bg")
    if prim == "free_zone":
        r = prims.free_zone(grid, p["zone"], bg)
        return r["free_pct"], {"kind": "zone", "rel": r["zone"]}
    if prim == "object_box":
        r = prims.object_box(grid, bg)
        rel = r["box"]["rel"] if r["box"] else None
        if metric == "area_pct":
            value = r["area_pct"]
        else:
            value = rel[("x", "y", "w", "h").index(metric)] if rel else None
        return value, {"kind": "box", "rel": rel}
    if prim == "horizon":
        r = prims.horizon(grid)
        return r[metric], {"kind": "line", "y": r["y"]}
    if prim == "safe_crop":
        r = prims.safe_crop(grid, p["ratio"], bg)
        return r["object_inside_pct"], {"kind": "crop", "rel": r["crop"]["rel"]}
    fams = p["families"]
    r = prims.color_share(grid, fams)
    name = p["family"]
    shares = {**r["by_family"], "other": r["other"]}
    if name not in shares:
        raise _bad(rule, "params.family (%s)" % ", ".join(shares))
    return shares[name], {"kind": "none"}


def run(image, rules, piece=None) -> dict:
    """Report of `image` against `rules` (those of `piece`, or without piece, when given). Raises ``check.no_rules`` if none
    apply. ``{"image", "score", "ok", "rules": [{id, piece, severity, ok, value, min, max, reason, evidence}]}``."""
    validate(rules)
    chosen = [r for r in rules if piece is None or r.get("piece") in (None, piece)]
    if not chosen:
        raise GimgError("check.no_rules", piece=str(piece))
    grid = _grid.load(image)
    out = []
    for rule in chosen:
        value, evidence = _evaluate(grid, rule)
        lo, hi = rule.get("min"), rule.get("max")
        ok = value is not None and (lo is None or value >= lo) and (hi is None or value <= hi)
        out.append({"id": rule["id"], "piece": rule.get("piece"), "severity": rule["severity"], "ok": ok,
                    "value": value, "min": lo, "max": hi, "evidence": evidence})
    hard_failed = [r["id"] for r in out if r["severity"] == "hard" and not r["ok"]]
    met = sum(1 for r in out if r["ok"])
    return {"image": str(image), "score": None if hard_failed else round(100.0 * met / len(out), 1),
            "ok": not hard_failed and met == len(out), "hard_failed": hard_failed, "rules": out}


def evidence_png(image, report, out_path, scale=2) -> str:
    """Draws on the reduced image the region each rule measured (green met, red failed; a soft failure in amber) and
    writes it to `out_path` as PNG."""
    from .. import png
    grid = _grid.load(image)
    w, h = grid.width * scale, grid.height * scale
    buf = bytearray(w * h * 4)
    for y, row in enumerate(grid.rows):
        for x, (r, g, b, a) in enumerate(row):
            for dy in range(scale):
                i = ((y * scale + dy) * w + x * scale) * 4
                for dx in range(scale):
                    buf[i + dx * 4:i + dx * 4 + 4] = bytes((r, g, b, 255))

    def px(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            buf[(y * w + x) * 4:(y * w + x) * 4 + 4] = bytes(c + (255,))

    def box(rel, c):
        x0, y0 = round(rel[0] * w), round(rel[1] * h)
        x1, y1 = round((rel[0] + rel[2]) * w) - 1, round((rel[1] + rel[3]) * h) - 1
        for x in range(x0, x1 + 1):
            px(x, y0, c), px(x, y1, c)
        for y in range(y0, y1 + 1):
            px(x0, y, c), px(x1, y, c)

    for r in report["rules"]:
        c = (0, 200, 0) if r["ok"] else ((230, 0, 0) if r["severity"] == "hard" else (240, 160, 0))
        ev = r["evidence"]
        if ev["kind"] in ("zone", "box", "crop") and ev.get("rel"):
            box(ev["rel"], c)
        elif ev["kind"] == "line":
            y = min(h - 1, round(ev["y"] * h))
            for x in range(w):
                px(x, y, c)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(png.rgba_bytes(w, h, bytes(buf)))
    return str(out_path)

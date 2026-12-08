"""Grade 0-10 of an image against the brand (0.9.0 «Nota», `gimg grade`): numbers from `measure`, one value 0-1 per trait.

Stdlib plus ``ffmpeg``/``ffprobe`` (through `measure`); the image is only read. Traits (`TRAITS`):

- ``palette``: share of pixels within CIEDE2000 <= `DELTA_E2000` of some palette colour (no palette: unmeasured).
- ``luminance`` / ``saturation``: ``1 - min(1, |image - mean of the references| / TOL)`` on YAVG / SATAVG (no references: unmeasured).
- ``frame``: 1 if there is NO frame (a border band of `FRAME_BAND` of each side that is almost uniform and of a
  different luminance than a ring just inside it, up to `FRAME_REACH`), 0 if there is one.
- ``engraving``: closeness of the edge density (share of pixels whose luminance gradient exceeds `EDGE_GRAD`) to the
  median of the references (no references: unmeasured).

Grade = 10 * sum(weight * value) / sum(weight) over the measured traits. There is a grade only if ``palette`` or a
reference trait (`ANCHORED`) was measured with weight > 0; otherwise ``None`` (``frame`` alone says nothing of the brand).
"""
from __future__ import annotations

import os
import statistics
import sys
import threading
from collections import OrderedDict

from . import measure
from .measure import image_size, parse_hex, pixels, rgb_lab, signalstats

# --- thresholds: TO CALIBRATE (a calibrar) against the approved images and the discards of the Portal ---------------
DELTA_E2000 = 10.0   # a calibrar: CIEDE2000 within which a pixel counts as «in the palette»
LUM_TOL = 40.0       # a calibrar: YAVG difference (0-255) that gives value 0
SAT_TOL = 40.0       # a calibrar: SATAVG difference (0-255) that gives value 0
FRAME_BAND = 0.04    # a calibrar: width of the border band, as a share of each side
FRAME_STD = 12.0     # a calibrar: highest luma standard deviation of a band that counts as «uniform»
FRAME_LUM_DIFF = 25.0  # a calibrar: least luma difference between the band and a ring inside it
FRAME_REACH = 0.15     # a calibrar: widest frame looked for, as a share of each side
EDGE_GRAD = 30.0     # a calibrar: luma gradient (0-255) above which a pixel counts as an edge
EDGE_TOL = 0.15      # a calibrar: edge density difference that gives value 0
# ---------------------------------------------------------------------------------------------------------------------

PASS_SCORE = 7.0     # a calibrar: grade from which an image counts as good (approved >= it, discards < it)

TRAITS = ("palette", "luminance", "saturation", "frame", "engraving")
ANCHORED = ("palette", "luminance", "saturation", "engraving")  # measured against the brand

REF_CACHE_MAX = 64   # references whose measure is kept in memory (the sheet's are measured once per process, not per attempt)
_REF_CACHE: OrderedDict = OrderedDict()
_REF_LOCK = threading.Lock()


def _ref_measure(path, what) -> object:
    """`what` (``"stats"``: `signalstats`; ``"edges"``: `edge_density`) of reference `path`, cached by path, mtime and
    size (a changed file is measured again), at most `REF_CACHE_MAX` entries, least recently used out first."""
    measure._check_file(path)  # measure.unreadable, not FileNotFoundError, for a missing reference
    st = os.stat(path)
    key = (os.path.abspath(path), st.st_mtime_ns, st.st_size, what)
    with _REF_LOCK:
        if key in _REF_CACHE:
            _REF_CACHE.move_to_end(key)
            return _REF_CACHE[key]
    value = signalstats(path) if what == "stats" else edge_density(*_grid(path))
    with _REF_LOCK:
        _REF_CACHE[key] = value
        while len(_REF_CACHE) > REF_CACHE_MAX:
            _REF_CACHE.popitem(last=False)
    return value


def ciede2000(lab1, lab2) -> float:
    """CIEDE2000 (Sharma, Wu and Dalal, 2005) between two Lab colours, kL = kC = kH = 1."""
    import math

    l1, a1, b1 = lab1
    l2, a2, b2 = lab2
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    cbar7 = ((c1 + c2) / 2) ** 7
    g = 0.5 * (1 - math.sqrt(cbar7 / (cbar7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if (b1 or a1p) else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if (b2 or a2p) else 0.0
    dl, dc = l2 - l1, c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    else:
        dh = h2p - h1p
        if dh > 180:
            dh -= 360
        elif dh < -180:
            dh += 360
    dhp = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    lbar, cbarp = (l1 + l2) / 2, (c1p + c2p) / 2
    if c1p * c2p == 0:
        hbar = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbar = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbar = (h1p + h2p + 360) / 2
    else:
        hbar = (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hbar - 30)) + 0.24 * math.cos(math.radians(2 * hbar))
         + 0.32 * math.cos(math.radians(3 * hbar + 6)) - 0.20 * math.cos(math.radians(4 * hbar - 63)))
    dtheta = 30 * math.exp(-(((hbar - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cbarp ** 7 / (cbarp ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (lbar - 50) ** 2 / math.sqrt(20 + (lbar - 50) ** 2)
    sc = 1 + 0.045 * cbarp
    sh = 1 + 0.015 * cbarp * t
    rt = -math.sin(math.radians(2 * dtheta)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhp / sh) ** 2 + rt * (dc / sc) * (dhp / sh))


def _palette_value(pix, palette_rgb) -> float:
    labs = [rgb_lab(c) for c in palette_rgb]
    cache, near = {}, 0
    for p in pix:
        if p not in cache:
            lab = rgb_lab(p)
            cache[p] = any(ciede2000(lab, q) <= DELTA_E2000 for q in labs)
        near += cache[p]
    return near / (len(pix) or 1)


def _luma(p) -> float:
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def _grid(path) -> tuple:
    """``(luma rows, width, height)`` of the image as `measure.pixels` scales it."""
    w, h = image_size(path)
    tw = min(measure.PALETTE_WIDTH, w)
    th = max(1, round(h * tw / w))
    flat = [_luma(p) for p in pixels(path)]
    return [flat[y * tw:(y + 1) * tw] for y in range(th)], tw, th


def has_frame(rows, w, h) -> bool:
    """Whether the luma grid has a frame. Deliberate limit: a frame wider than `FRAME_REACH` of a side is NOT seen,
    since from the border it looks the same as a flat background with a margin around the drawing (which is no frame)."""
    bx, by = max(1, round(w * FRAME_BAND)), max(1, round(h * FRAME_BAND))
    if w <= 2 * bx or h <= 2 * by:
        return False
    band = [v for y, row in enumerate(rows) for x, v in enumerate(row)
            if x < bx or x >= w - bx or y < by or y >= h - by]
    if statistics.pstdev(band) >= FRAME_STD:
        return False
    level = statistics.fmean(band)
    # A frame ends close to the edge: some ring just inside the band is mostly of another luminance. The whole interior
    # is not compared: a dark drawing with a margin on a flat background is not a frame.
    x, y = bx, by
    while x <= round(w * FRAME_REACH) and y <= round(h * FRAME_REACH) and 2 * x < w and 2 * y < h:
        ring = rows[y][x:w - x] + rows[h - 1 - y][x:w - x]
        ring += [rows[i][j] for i in range(y + 1, h - 1 - y) for j in (x, w - 1 - x)]
        if abs(statistics.median(ring) - level) > FRAME_LUM_DIFF:
            return True
        x, y = x + 1, y + 1
    return False


def edge_density(rows, w, h) -> float:
    edges = total = 0
    for y in range(h - 1):
        for x in range(w - 1):
            g = abs(rows[y][x + 1] - rows[y][x]) + abs(rows[y + 1][x] - rows[y][x])
            edges += g > EDGE_GRAD
            total += 1
    return edges / total if total else 0.0


def _near(value, target, tol) -> float:
    return 1 - min(1.0, abs(value - target) / tol)


def project_inputs(name, palette=None, refs=None, lang=None) -> tuple:
    """``(palette, refs, traits)`` for grading against project `name`: the given `palette` and `refs` first, then the
    project's ``brand.palette`` (missing: ``None``, the trait goes unmeasured) and the ``acceptance`` of its sheet (traits, references inside the project that owns them; a missing one is warned about on stderr)."""
    from . import brandsheet, i18n, paths, projects
    project = projects.get(name)
    refs = list(refs or ())
    brand_cfg = project["config"].get("brand") or {}
    if palette is None:
        palette = brand_cfg.get("palette") or None
    traits = None
    if brand_cfg.get("sheet"):
        resolved = brandsheet.resolve(name)
        acc = resolved.get("acceptance") or {}
        traits = acc.get("traits") or None
        if not refs and acc.get("references"):
            owner = resolved["origin"]["acceptance.references"]["project"]  # inherited ones live in its root
            root = projects.get(owner)["root"]
            for ref in acc["references"]:
                path = paths.inside(root, ref)
                if path.is_file():
                    refs.append(str(path))
                else:
                    print(i18n.t("grade.missing_reference", lang, project=owner, path=ref), file=sys.stderr)
    return palette, refs, traits


def grade(image, palette=None, refs=(), traits=None) -> dict:
    """`palette`: hex strings; `refs`: image paths; `traits`: ``{id: weight 0-100}`` (None or empty: the five, weight 1)."""
    weights = dict(traits) if traits else {t: 1 for t in TRAITS}
    palette_rgb = [parse_hex(c) for c in palette] if palette else []
    refs = list(refs or ())
    cache = {}

    def ref_stats():
        if "ref" not in cache:
            cache["ref"] = [_ref_measure(r, "stats") for r in refs]
        return cache["ref"]

    def grid():
        if "grid" not in cache:
            cache["grid"] = _grid(image)
        return cache["grid"]

    measured, unmeasured = [], []
    for tid, weight in weights.items():
        value = None
        if tid == "palette" and palette_rgb:
            value = _palette_value(pixels(image), palette_rgb)
        elif tid in ("luminance", "saturation") and refs:
            idx, tol = (0, LUM_TOL) if tid == "luminance" else (1, SAT_TOL)
            value = _near(signalstats(image)[idx], statistics.fmean(s[idx] for s in ref_stats()), tol)
        elif tid == "frame":
            value = 0.0 if has_frame(*grid()) else 1.0
        elif tid == "engraving" and refs:
            target = statistics.median(_ref_measure(r, "edges") for r in refs)
            value = _near(edge_density(*grid()), target, EDGE_TOL)
        if value is None:
            unmeasured.append(tid)
        else:
            measured.append({"id": tid, "value": round(value, 3), "weight": weight, "score": round(10 * value, 1)})
    total = sum(t["weight"] for t in measured)
    score = None
    if any(t["id"] in ANCHORED and t["weight"] > 0 for t in measured):
        score = round(10 * sum(t["weight"] * t["value"] for t in measured) / total, 1)
    return {"image": str(image), "score": score, "traits": measured, "unmeasured": unmeasured}

"""Check primitives (FC.1): each measures ONE thing on a `Grid` and returns a dict with the value and the data to
draw evidence (boxes and zones in relative 0-1 coordinates and in original pixels), never a verdict."""
from __future__ import annotations

import math
from collections import Counter

from .. import measure
from ..errors import GimgError
from .grid import Grid

TOL = measure.DELTA_E      # CIE76, same as `gimg measure`
NOISE_PCT = 0.1            # an object smaller than this share of the grid is noise
ALPHA_MIN = 128            # below this alpha a pixel counts as background


def _rgb(p):
    return p[:3]


def background(grid: Grid, bg=None) -> tuple:
    """`bg` (rgb or #hex) or the most common colour of the grid border; ``None`` if the whole border is transparent."""
    if bg is not None:
        return measure.parse_hex(bg) if isinstance(bg, str) else tuple(bg)
    cells = list(grid.rows[0]) + list(grid.rows[-1])
    for row in grid.rows[1:-1]:
        cells += [row[0], row[-1]]
    opaque = [_rgb(p) for p in cells if p[3] >= ALPHA_MIN]
    return Counter(opaque).most_common(1)[0][0] if opaque else None


def _mask(grid: Grid, bg=None, tol=TOL) -> list:
    """Per cell, True if it is NOT background."""
    color = background(grid, bg)
    lab = measure.rgb_lab(color) if color is not None else None  # transparent border: only alpha tells object from background
    cache = {}
    out = []
    for row in grid.rows:
        r = []
        for p in row:
            if p[3] < ALPHA_MIN:
                r.append(False)
                continue
            if lab is None:
                r.append(True)
                continue
            c = _rgb(p)
            if c not in cache:
                cache[c] = measure.delta_e(measure.rgb_lab(c), lab) >= tol
            r.append(cache[c])
        out.append(r)
    return out


def _zone(zone) -> tuple:
    try:
        x, y, w, h = (float(v) for v in zone)
    except (TypeError, ValueError):
        raise GimgError("check.bad_zone", value=str(zone))
    if not all(math.isfinite(v) for v in (x, y, w, h)) or x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > 1 + 1e-9 or y + h > 1 + 1e-9:
        raise GimgError("check.bad_zone", value=str(zone))
    return x, y, w, h


def _cells(grid: Grid, x, y, w, h) -> tuple:
    """Grid cell ranges (x0, x1, y0, y1) of a relative zone, at least one cell."""
    x0 = min(grid.width - 1, int(x * grid.width + 1e-9))
    y0 = min(grid.height - 1, int(y * grid.height + 1e-9))
    x1 = max(x0 + 1, min(grid.width, round((x + w) * grid.width)))
    y1 = max(y0 + 1, min(grid.height, round((y + h) * grid.height)))
    return x0, x1, y0, y1


def free_zone(grid: Grid, zone, bg=None, tol=TOL) -> dict:
    """Share (percent) of `zone` (x,y,w,h relative 0-1) that is background."""
    zone = _zone(zone)
    mask = _mask(grid, bg, tol)
    x0, x1, y0, y1 = _cells(grid, *zone)
    total = (x1 - x0) * (y1 - y0)
    busy = sum(1 for y in range(y0, y1) for x in range(x0, x1) if mask[y][x])
    return {"free_pct": round(100.0 * (total - busy) / total, 2), "zone": list(zone)}


def _bbox(mask):
    """Cell box (x0, y0, x1, y1 exclusive) of the non-background cells, ignoring noise, or None."""
    h, w = len(mask), len(mask[0])
    count = sum(sum(r) for r in mask)
    if count == 0 or 100.0 * count / (w * h) < NOISE_PCT:
        return None, count
    xs = [x for r in mask for x, v in enumerate(r) if v]
    ys = [y for y, r in enumerate(mask) if any(r)]
    return (min(xs), min(ys), max(xs) + 1, max(ys) + 1), count


def object_box(grid: Grid, bg=None, tol=TOL) -> dict:
    """Box of what is not background: ``{"box": {"px": [x,y,w,h], "rel": [x,y,w,h]}, "area_pct"}`` (area_pct = share of
    the image that is object) or ``{"box": None, "area_pct": 0.0}`` if there is no object (noise under 0.1 % ignored)."""
    mask = _mask(grid, bg, tol)
    box, count = _bbox(mask)
    if box is None:
        return {"box": None, "area_pct": 0.0}
    x0, y0, x1, y1 = box
    rel = [x0 / grid.width, y0 / grid.height, (x1 - x0) / grid.width, (y1 - y0) / grid.height]
    px = [round(x0 * grid.scale), round(y0 * grid.scale),
          min(grid.orig_width, round(x1 * grid.scale)) - round(x0 * grid.scale),
          min(grid.orig_height, round(y1 * grid.scale)) - round(y0 * grid.scale)]
    return {"box": {"px": px, "rel": [round(v, 4) for v in rel]},
            "area_pct": round(100.0 * count / (grid.width * grid.height), 2)}


def horizon(grid: Grid) -> dict:
    """Row (relative 0-1, the edge between two rows) of the biggest jump in the row-mean luminance, and that jump
    (0-1 of relative luminance) as `strength`. A 1-row image has no jump: y 0.0, strength 0.0."""
    means = []
    for row in grid.rows:
        vals = [measure.luminance(_rgb(p)) for p in row]
        means.append(sum(vals) / len(vals))
    best, at = 0.0, 0
    for i in range(1, len(means)):
        d = abs(means[i] - means[i - 1])
        if d > best:
            best, at = d, i
    return {"y": round(at / grid.height, 4), "strength": round(best, 4)}


def safe_crop(grid: Grid, ratio, bg=None, tol=TOL) -> dict:
    """Centred crop of `ratio` (width / height, 2.3 = 2.3:1): ``{"crop": {"px", "rel"}, "object_inside_pct"}`` =
    percent of the object (non-background cells) inside the crop; 100.0 if there is no object."""
    try:
        r = float(ratio)
    except (TypeError, ValueError):
        raise GimgError("check.bad_ratio", value=str(ratio))
    if not r > 0 or r != r or r == float("inf"):
        raise GimgError("check.bad_ratio", value=str(ratio))
    W, H = grid.orig_width or grid.width, grid.orig_height or grid.height
    # image wider than the ratio keeps its height and loses width; otherwise it keeps its width
    cw, ch = (H * r, float(H)) if W / H >= r else (float(W), W / r)
    cx, cy = (W - cw) / 2, (H - ch) / 2
    rel = [cx / W, cy / H, cw / W, ch / H]
    px = [round(cx), round(cy), round(cw), round(ch)]
    mask = _mask(grid, bg, tol)
    total = sum(sum(m) for m in mask)
    inside = 0
    gx0, gx1 = rel[0] * grid.width, (rel[0] + rel[2]) * grid.width
    gy0, gy1 = rel[1] * grid.height, (rel[1] + rel[3]) * grid.height
    for y, row in enumerate(mask):
        for x, v in enumerate(row):
            if v and gx0 - 1e-9 <= x + 0.5 <= gx1 + 1e-9 and gy0 - 1e-9 <= y + 0.5 <= gy1 + 1e-9:
                inside += 1
    pct = 100.0 if total == 0 else round(100.0 * inside / total, 2)
    return {"crop": {"px": px, "rel": [round(v, 4) for v in rel]}, "object_inside_pct": pct}


def color_share(grid: Grid, families, tol=TOL) -> dict:
    """Share per palette family (`measure.family_share`); `families` is ``["NAME=#hex,#hex", ...]`` or the parsed list."""
    if families and isinstance(families[0], str):
        families = measure.parse_families(families)
    pix = [_rgb(p) for row in grid.rows for p in row if p[3] >= ALPHA_MIN]
    return measure.family_share(pix, families, tol)

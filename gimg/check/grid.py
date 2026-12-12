"""Reduced RGBA grid of an image (FC.1): what every check primitive measures on.

Width at most `MAX_WIDTH`, proportion kept, `scale` = original pixels per grid cell, to go back to original
coordinates. PNG RGB/RGBA is read with `png.read_rgba`; anything else (or a PNG that module rejects) goes through ffmpeg.
Failures are ``GimgError`` with a ``check.*`` code.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from .. import measure, png
from ..errors import GimgError

MAX_WIDTH = 256


@dataclass
class Grid:
    width: int
    height: int
    scale: float          # original pixels per grid cell
    rows: list            # height lists of width (r, g, b, a) tuples
    orig_width: int = 0
    orig_height: int = 0


def _from_png(path):
    w, h, rgba = png.read_rgba(path)
    return w, h, rgba


def _reduce(w, h, rgba):
    tw = min(MAX_WIDTH, w)
    th = max(1, round(h * tw / w))
    rows = []
    for y in range(th):
        sy = min(h - 1, int((y + 0.5) * h / th))
        row = []
        for x in range(tw):
            sx = min(w - 1, int((x + 0.5) * w / tw))
            i = (sy * w + sx) * 4
            row.append((rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]))
        rows.append(row)
    return tw, th, rows


def load(path) -> Grid:
    if not os.path.isfile(path):
        raise GimgError("check.unreadable", path=str(path))
    try:
        w, h, rgba = _from_png(path)
        tw, th, rows = _reduce(w, h, rgba)
    except GimgError:
        try:
            w, h = measure.image_size(path)
        except GimgError as exc:
            raise GimgError("check.unreadable", path=str(path)) if exc.code == "measure.unreadable" else exc
        tw = min(MAX_WIDTH, w)
        th = max(1, round(h * tw / w))
        try:
            data = measure._ffmpeg(path, "scale=%d:%d:flags=area,format=rgba" % (tw, th),
                                   "-f", "rawvideo", "-pix_fmt", "rgba", "-")
        except GimgError as exc:
            if exc.code == "measure.tool_failed":
                raise GimgError("check.unreadable", path=str(path))
            raise
        if len(data) != tw * th * 4:
            raise GimgError("check.unreadable", path=str(path))
        rows = [[tuple(data[(y * tw + x) * 4:(y * tw + x) * 4 + 4]) for x in range(tw)] for y in range(th)]
    return Grid(tw, th, w / tw, rows, w, h)

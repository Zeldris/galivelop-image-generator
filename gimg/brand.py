"""The brand process (D37), small enough for the command line and the interface to share: matte, trace, wordmark, lockup and system.

- `matte(src, out=None, **opts)`: the PNG `src` with its flat background made transparent (`matte.remove_bg`). The default
  `out` is next to `src`, with ``-alpha`` before the extension; the original is never written.
- `trace(src, out=None, mode="color", ...)`: the PNG `src` as an SVG (`trace.to_svg`); ``matte=True`` removes the
  background first. ``mode`` is ``color``, ``mono`` or ``silhouette`` (``silueta`` also works).
- `lockup(emblem, wordmark, out=None, layout="h"|"v")`: the emblem SVG and the wordmark SVG in one, as paths only (proportions of
  the sheet: wordmark height 0.45 and gap 0.25 of the emblem diameter in ``h``; width 1.6 in ``v``).
- `system(src, name, font, out_dir)`: the seven files of the logo system (matte, traces, wordmark, both lockups, contact sheet).
- `wordmark(text, font, out=None, weight=DEFAULT_WEIGHT (800), spacing=None)`: `text` set in the font file `font` and turned into paths, with no
  ``<text>`` and no need for the font afterwards. ``rsvg-convert`` draws the text big in black; the result is cropped
  to the ink and traced in mono mode. The font reaches ``rsvg-convert`` through a throwaway fontconfig file that adds a
  copy of it to the system fonts (a variable font gets the weight asked for). ``spacing=None`` is the family's tracking:
  `SPACING` (0.01 em) for Big Shoulders Display and `SPACING_OTHER` (0.12 em) for any other font; a given value always wins.

Each returns a dict (``out`` is the written path) and raises `GimgError` (``brand.*``): the ``ValueError`` of the
modules below becomes ``brand.bad_option``. Stdlib plus ``rsvg-convert`` (only for the wordmark), called without a shell.
"""
from __future__ import annotations

import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import time
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

from . import fsutil, i18n, matte as _matte, measure, png, trace as _trace
from .errors import GimgError

TOOL = "rsvg-convert"
TIMEOUT_S = 120
MAX_TEXT = 60
FONT_PX = 260
MAX_PIXELS = 1 << 24  # the limit of `png.read_rgba`
PAD_PX = 6
MIN_TRANSPARENT = 0.02  # a matte that frees less than this found no flat background
DEFAULT_WEIGHT = 800  # CSS weight of the wordmark when none is asked: the family's ExtraBold
SPACING = 0.01  # em between letters: the family's tracking (Big Shoulders Display 800, hojas de docs/marcas/)
SPACING_OTHER = 0.12  # em between letters for any other font
SPACING_FAMILIES = ("big shoulders display", "big shoulders")
SPACING_SUFFIXES = ("sc", "variable", "thin", "extralight", "light", "regular", "medium", "semibold", "bold", "extrabold",
                    "black", "italic", "heavy", "demibold", "ultralight", "ultrabold")  # trailing words of a family name that are not a different design
MODES = {"color": "color", "mono": "mono", "silhouette": "silueta", "silueta": "silueta"}


def _bad(exc) -> GimgError:
    return GimgError("brand.bad_option", reason=str(exc))


def default_out(src, suffix: str, ext: str) -> str:
    """`src` with `suffix` before a new extension, in the same folder: ``a/b.png`` -> ``a/b-alpha.png``."""
    p = Path(src)
    return str(p.with_name(p.stem + suffix + ext))


def _check_out(src, out) -> str:
    out = str(out)
    if os.path.exists(out) and os.path.exists(str(src)) and os.path.samefile(out, str(src)):
        raise GimgError("brand.out_is_input", path=out)
    return out


def write_file(path: str, data: bytes) -> None:
    """Atomic write; the file gets the mode of a plain open(); any OSError is ``brand.write_failed``."""
    folder = os.path.dirname(os.path.abspath(path))
    try:
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".brand-", suffix=".tmp")
    except OSError as exc:
        raise GimgError("brand.write_failed", path=str(path), reason=str(exc.strerror or exc))
    try:
        fsutil.honour_umask(fd)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    except BaseException as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        if isinstance(exc, OSError):
            raise GimgError("brand.write_failed", path=str(path), reason=str(exc.strerror or exc))
        raise


def _opaque(rgba) -> bool:
    return all(a >= 250 for a in rgba[3::4])


def matte(src, out=None, tol: float = 60, soft: float = 110, border: int = 6, grow: int = 3,
          holes: bool = False, bg: str | None = None) -> dict:
    """Write the transparent copy of `src` (see the module docstring); ``tol``/``soft``/``holes`` are ``t0``/``t1``/``holes`` of
    `remove_bg`. `bg` is the background to remove, as a hex colour; None: the colour of the border."""
    out = _check_out(src, out or default_out(src, "-alpha", ".png"))
    width, height, rgba = png.read_rgba(src)
    try:
        bg = _matte.border_color(width, height, rgba, border) if bg is None else _trace.parse_hex(bg)
        res = _matte.remove_bg(width, height, rgba, t0=tol, t1=soft, border=border, grow=grow, holes=holes, bg=bg)
        data = png.rgba_bytes(width, height, res)
    except ValueError as exc:
        raise _bad(exc)
    write_file(out, data)
    clear = sum(1 for a in res[3::4] if a == 0)
    return {"src": str(src), "out": out, "size": [width, height], "background": "#%02x%02x%02x" % bg,
            "transparent": round(clear / (width * height), 4)}


FIT_ANCHORS = ("left", "center", "right")
FIT_NOISE = 0.005  # rows and columns with less ink than this share do not count for the motif box


def _fit_paper(width, height, rgba, paper):
    """``(r, g, b)``: the `paper` hex, or with ``auto`` the median of the border (four bands of 8 px)."""
    if paper != "auto":
        try:
            return _trace.parse_hex(paper)
        except ValueError as exc:
            raise _bad(exc)
    band = min(8, width, height)
    chan = ([], [], [])
    for y in range(height):
        xs = range(width) if (y < band or y >= height - band) else list(range(band)) + list(range(width - band, width))
        for x in xs:
            i = (y * width + x) * 4
            chan[0].append(rgba[i])
            chan[1].append(rgba[i + 1])
            chan[2].append(rgba[i + 2])
    return tuple(sorted(c)[len(c) // 2] for c in chan)


def _fit_box(width, height, rgba, paper, tol):
    """``[x0, y0, x1, y1]`` (end excluded) of the ink, ignoring the noisy rows and columns; ``None`` without ink."""
    limit = tol * tol
    pr, pg, pb = paper
    cols, rows = [0] * width, [0] * height
    for y in range(height):
        i, n = y * width * 4, 0
        for x in range(width):
            dr, dg, db = rgba[i] - pr, rgba[i + 1] - pg, rgba[i + 2] - pb
            if dr * dr + dg * dg + db * db > limit:
                cols[x] += 1
                n += 1
            i += 4
        rows[y] = n
    xs = [x for x in range(width) if cols[x] >= max(2, FIT_NOISE * height)]
    ys = [y for y in range(height) if rows[y] >= max(2, FIT_NOISE * width)]
    if not xs or not ys:
        return None
    return [xs[0], ys[0], xs[-1] + 1, ys[-1] + 1]


def fit(src, out=None, anchor: str = "right", min_x=None, max_x=None, margin: float = 24, paper: str = "auto",
        tol: float = 40, feather: float = 400, feather_y: float = 60, max_scale: float = 1.0) -> dict:
    """Reframe `src` so its motif (the ink over the paper) lands in a zone, filling the rest with the paper.

    The output has the size of `src` and is opaque. The whole image is scaled by ``s = min(max_scale, zone/box)`` (bilinear)
    and moved so the box of the motif sits on `anchor` of the zone (``[min_x or margin, max_x or W - margin]`` in x,
    ``[margin, H - margin]`` in y; vertically it is centered); its edges that stay inside the canvas fade into the paper
    over `feather` px (x) and `feather_y` px (y). A motif already inside the zone at scale 1 leaves the image as it is.
    """
    out = _check_out(src, out or default_out(src, "-fit", ".png"))
    if anchor not in FIT_ANCHORS:
        raise GimgError("brand.bad_option", reason="anchor must be one of %s (got %r)" % (", ".join(FIT_ANCHORS), anchor))
    if not (0 <= tol <= 442) or feather < 0 or feather_y < 0 or margin < 0 or not max_scale > 0:
        raise GimgError("brand.bad_option", reason="tol 0-442, margin, feather and feather-y 0 or more, max-scale above 0")
    width, height, rgba = png.read_rgba(src)
    x0z = margin if min_x is None else min_x
    x1z = width - margin if max_x is None else max_x
    if x0z < 0 or x1z > width or margin * 2 >= height:
        raise GimgError("brand.bad_option", reason="min-x and max-x must lie inside 0-%d and the margin must leave room" % width)
    if x0z >= x1z:
        raise GimgError("brand.empty_zone", min_x=round(x0z, 2), max_x=round(x1z, 2))
    ink = _fit_paper(width, height, rgba, paper)
    box = _fit_box(width, height, rgba, ink, tol)
    if box is None:
        raise GimgError("brand.no_ink", tol=tol, paper="#%02x%02x%02x" % ink)
    y0z, y1z = margin, height - margin
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(max_scale, (x1z - x0z) / bw, (y1z - y0z) / bh)
    if s == 1.0 and box[0] >= x0z and box[2] <= x1z and box[1] >= y0z and box[3] <= y1z:
        dx = dy = 0
    else:
        if anchor == "right":
            dx = x1z - box[2] * s
        elif anchor == "left":
            dx = x0z - box[0] * s
        else:
            dx = (x0z + x1z) / 2 - (box[0] + box[2]) * s / 2
        dy = (y0z + y1z) / 2 - (box[1] + box[3]) * s / 2
        dx, dy = int(round(dx)), int(round(dy))
    if s == 1.0 and dx == 0 and dy == 0:
        data = bytearray(rgba)
        data[3::4] = b"\xff" * (width * height)
    else:
        sw, sh = max(1, int(round(width * s))), max(1, int(round(height * s)))
        data = _fit_compose(width, height, rgba, ink, sw, sh, dx, dy, feather, feather_y, margin, box)
    write_file(out, png.rgba_bytes(width, height, bytes(data)))
    after = [round(box[0] * s + dx, 1), round(box[1] * s + dy, 1), round(box[2] * s + dx, 1), round(box[3] * s + dy, 1)]
    return {"src": str(src), "out": out, "size": [width, height], "paper": "#%02x%02x%02x" % ink, "box": box,
            "box_after": after, "scale": round(s, 4), "shift": [dx, dy], "zone": [x0z, y0z, x1z, y1z]}


def _fit_ramp(i, size, edge_lo, edge_hi, span_lo, span_hi=None):
    """Alpha of the pixel `i` of ``size``: 0 to 1 over `span_lo` / `span_hi` px from each edge that is inside the canvas."""
    span_hi = span_lo if span_hi is None else span_hi
    a = 1.0
    if edge_lo and span_lo > 0:
        a = min(a, (i + 0.5) / span_lo)
    if edge_hi and span_hi > 0:
        a = min(a, (size - i - 0.5) / span_hi)
    return a


def _fit_compose(width, height, rgba, paper, sw, sh, dx, dy, feather, feather_y, margin=0, box=None) -> bytearray:
    """The canvas of `paper` with `rgba` scaled to ``sw x sh`` (bilinear) at ``(dx, dy)``, faded where its edges are inside.

    An edge within `margin` px of the canvas edge counts as on it: no fade, and the image is stretched (clamped sampling) to the edge.
    With `box` (the motif box in `rgba` pixels) the fade never enters the box: it is cut to the margin outside it."""
    if box is None:
        box = [0, 0, width, height]
    xr, yr = width / sw, height / sh  # source pixels per scaled one
    fx_lo, fx_hi = min(feather, box[0] / xr), min(feather, (width - box[2]) / xr)
    fy_lo, fy_hi = min(feather_y, box[1] / yr), min(feather_y, (height - box[3]) / yr)
    out = bytearray(bytes((paper[0], paper[1], paper[2], 255)) * (width * height))
    x_lo, x_hi = (0 if dx <= margin else dx), (width if dx + sw >= width - margin else dx + sw)
    y_lo, y_hi = (0 if dy <= margin else dy), (height if dy + sh >= height - margin else dy + sh)
    cols = []  # per canvas column: x, byte offset of the left tap and of the right one, weight of the right, alpha
    for x in range(x_lo, x_hi):
        u = (x - dx + 0.5) * xr - 0.5
        i0 = max(0, min(width - 1, int(math.floor(u))))
        i1 = min(width - 1, i0 + 1)
        cols.append((x, i0 * 4, i1 * 4, min(1.0, max(0.0, u - i0)),
                     _fit_ramp(x - dx, sw, x_lo > 0, x_hi < width, fx_lo, fx_hi)))
    for y in range(y_lo, y_hi):
        v = (y - dy + 0.5) * yr - 0.5
        j0 = max(0, min(height - 1, int(math.floor(v))))
        j1 = min(height - 1, j0 + 1)
        w2 = min(1.0, max(0.0, v - j0))
        ay = _fit_ramp(y - dy, sh, y_lo > 0, y_hi < height, fy_lo, fy_hi)
        r0, r1, base = j0 * width * 4, j1 * width * 4, y * width * 4
        for x, a0, a1, w1, ax in cols:
            alpha = ax * ay
            o = base + x * 4
            for c in range(3):
                top = rgba[r0 + a0 + c] + (rgba[r0 + a1 + c] - rgba[r0 + a0 + c]) * w1
                bot = rgba[r1 + a0 + c] + (rgba[r1 + a1 + c] - rgba[r1 + a0 + c]) * w1
                out[o + c] = int(round(paper[c] + (top + (bot - top) * w2 - paper[c]) * alpha))
    return out
def _check_palette_colors(palette, colors) -> None:
    """``brand.bad_option`` if both `palette` and `colors` are given."""
    if palette and colors is not None:
        raise GimgError("brand.bad_option", reason="--palette and --colors exclude each other")


def _check_weight_spacing(weight, spacing) -> None:
    """``brand.bad_option`` unless `weight` is a whole number 1-1000 and `spacing` is None or -0.5 to 2 (em)."""
    if isinstance(weight, bool) or not isinstance(weight, int) or not 1 <= weight <= 1000 or (spacing is not None and (isinstance(spacing, bool) or not isinstance(spacing, (int, float)) or not -0.5 <= spacing <= 2)):
        raise GimgError("brand.bad_option", reason="weight 1-1000 and spacing between -0.5 and 2 em")


def parse_palette(text) -> list:
    """``"#aabbcc,#112233"`` -> ``["#aabbcc", "#112233"]`` (a list passes through); a bad color is ``brand.bad_option``."""
    items = [s.strip() for s in text.split(",")] if isinstance(text, str) else list(text)
    items = [s for s in items if s]
    try:
        for item in items:
            _trace.parse_hex(item)
    except ValueError as exc:
        raise _bad(exc)
    return items


def trace(src, out=None, mode: str = "color", palette=None, colors=None, dp_tol: float = 1.2, min_island: float = 12,
          matte: bool = False, ink_only: bool = False, paper=None, lang=None, **opts) -> dict:
    """Write the SVG of `src` (`lang`: language of the warnings); ``opts`` go to `trace.to_svg` (``color``, ``max_side``, ``title``...).

    ``ink_only``: one ``currentColor`` path with every colour but the paper (``paper``, default the palette colour closest to white).
    """
    if paper and not ink_only:
        raise GimgError("brand.bad_option", reason="--paper only goes with --ink-only")
    if ink_only:
        opts.update(ink_only=True, paper=paper)
    if mode not in MODES:
        raise GimgError("brand.bad_option", reason="mode must be one of %s (got %r)" % (", ".join(MODES), mode))
    _check_palette_colors(palette, colors)
    out = _check_out(src, out or default_out(src, "", ".svg"))
    width, height, rgba = png.read_rgba(src)
    had_alpha = not _opaque(rgba)
    notes = []
    try:
        if matte:
            rgba = _matte.remove_bg(width, height, rgba)
        if colors is not None:
            opts["ncolores"] = colors
        svg = _trace.to_svg(width, height, rgba, MODES[mode], palette=parse_palette(palette) if palette else None,
                            dp_tol=dp_tol, min_island=min_island, notes=notes, **opts)
    except ValueError as exc:
        raise _bad(exc)
    write_file(out, svg.encode("utf-8"))
    return {"src": str(src), "out": out, "size": [width, height], "mode": mode, "paths": svg.count("<path"),
            "bytes": len(svg.encode("utf-8")), "matted": bool(matte),
            "opaque_background": not had_alpha and not matte, "warnings": [i18n.t(key, lang, **params) for key, params in notes]}


# ---------- wordmark ----------

def _name_table(data: bytes, path) -> str:
    """The family name of an sfnt font (name 16, else 1); anything else is ``brand.font_unreadable``."""
    try:
        base = struct.unpack(">I", data[12:16])[0] if data[:4] == b"ttcf" else 0
        if data[base:base + 4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
            raise ValueError("not a TrueType or OpenType font")
        count = struct.unpack(">H", data[base + 4:base + 6])[0]
        for i in range(count):
            tag, _sum, off, length = struct.unpack(">4sIII", data[base + 12 + i * 16:base + 28 + i * 16])
            if tag == b"name":
                table = data[off:off + length]
                _fmt, n, string_off = struct.unpack(">HHH", table[:6])
                names = {}
                for j in range(n):
                    plat, _enc, _lang, name_id, ln, so = struct.unpack(">6H", table[6 + j * 12:18 + j * 12])
                    raw = table[string_off + so:string_off + so + ln]
                    text = raw.decode("utf-16-be" if plat in (0, 3) else "latin-1", errors="replace").strip()
                    if text and name_id in (1, 16):
                        names.setdefault(name_id, text)
                if names:
                    return names.get(16) or names[1]
        raise ValueError("no family name")
    except (struct.error, ValueError) as exc:
        raise GimgError("brand.font_unreadable", path=str(path), reason=str(exc))


def _font_family(font) -> str:
    """The family of the font file `font`; a file that cannot be opened or parsed is ``brand.font_unreadable``."""
    try:
        with open(font, "rb") as fh:
            data = fh.read(64 * 1024 * 1024)
    except OSError as exc:
        raise GimgError("brand.font_unreadable", path=str(font), reason=str(exc.strerror or exc))
    return _name_table(data, font)


def default_spacing(family) -> float:
    """The tracking in em when none is given: `SPACING` for Big Shoulders Display (also the variable "Big Shoulders", the
    "SC" variants and a weight or style that a static file carries in its family name, such as "Big Shoulders Display
    ExtraBold", "Extra Bold", "Display-Bold" or "Display 800", case and spacing aside), `SPACING_OTHER` for any other family. Other cuts of the superfamily ("Text",
    "Inline Display", "Stencil") are other designs, with no sheet in `docs/marcas/`: they keep `SPACING_OTHER`."""
    words = str(family).lower().replace("-", " ").split()
    while len(words) > 1:
        if len(words) > 2 and words[-2] + words[-1] in SPACING_SUFFIXES:  # "extra bold", "semi bold"
            del words[-2:]
        elif words[-1] in SPACING_SUFFIXES or (words[-1].isdigit() and 100 <= int(words[-1]) <= 900 and int(words[-1]) % 100 == 0):
            words.pop()
        else:
            break
    return SPACING if " ".join(words) in SPACING_FAMILIES else SPACING_OTHER


def _fontconfig(folder: str) -> str:
    conf = os.path.join(folder, "fonts.conf")
    posix = lambda p: escape(Path(p).as_posix())
    with open(conf, "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                 '<include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                 '<dir>%s</dir><cachedir>%s</cachedir></fontconfig>'
                 % (posix(os.path.join(folder, "fonts")), posix(os.path.join(folder, "cache"))))
    return conf


def _rsvg(argv, env) -> None:
    if shutil.which(argv[0]) is None:
        raise GimgError("brand.tool_missing", tool=TOOL)
    try:
        done = subprocess.run(argv, capture_output=True, stdin=subprocess.DEVNULL, timeout=TIMEOUT_S, env=env)
    except subprocess.TimeoutExpired:
        raise GimgError("brand.timeout", tool=TOOL, seconds=TIMEOUT_S)
    except FileNotFoundError:
        raise GimgError("brand.tool_missing", tool=TOOL)
    except OSError as exc:
        raise GimgError("brand.tool_failed", tool=TOOL, reason=str(exc.strerror or exc)[:300])
    if done.returncode != 0:
        lines = [ln.strip() for ln in done.stderr.decode("utf-8", errors="replace").splitlines() if ln.strip()]
        raise GimgError("brand.tool_failed", tool=TOOL, reason=(lines[-1][:300] if lines else "exit code %d" % done.returncode))


def _touches_edge(width: int, height: int, rgba) -> bool:
    """True if any pixel of the outer ring is not fully transparent (the text was cut off)."""
    alpha = rgba[3::4]
    return (any(alpha[:width]) or any(alpha[(height - 1) * width:]) or any(alpha[::width])
            or any(alpha[width - 1::width]))


def _crop(width: int, height: int, rgba, pad: int):
    """The box of the ink (alpha >= 128) plus `pad` transparent pixels, as ``(w, h, rgba)``; ``None`` if there is none."""
    alpha = rgba[3::4]
    rows = [y for y in range(height) if any(a >= 128 for a in alpha[y * width:(y + 1) * width])]
    if not rows:
        return None
    cols = [x for x in range(width) if any(a >= 128 for a in alpha[x::width])]
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    res = bytearray(w * h * 4)
    for y in range(y0, y1):
        s = (y * width + x0) * 4
        d = ((y - y0 + pad) * w + pad) * 4
        res[d:d + (x1 - x0) * 4] = rgba[s:s + (x1 - x0) * 4]
    return w, h, res


def wordmark(text: str, font, out=None, weight: int = DEFAULT_WEIGHT, spacing=None, title: str = "", *, _family=None) -> dict:
    """Write the SVG of `text` in `font`, as paths (see the module docstring). ``spacing`` is in em; ``None`` is the family's (`default_spacing`)."""
    text = " ".join("".join(ch for ch in str(text) if ch.isspace() or unicodedata.category(ch) != "Cc").split())
    if not text:
        raise GimgError("brand.empty_text")
    if len(text) > MAX_TEXT:
        raise GimgError("brand.text_too_long", max=MAX_TEXT)
    _check_weight_spacing(weight, spacing)
    family = _family if _family is not None else _font_family(font)  # `_family`: the caller already read it (`system`)
    if spacing is None:
        spacing = default_spacing(family)
    out = _check_out(font, out or "wordmark.svg")
    gap = spacing * FONT_PX
    canvas_w = int(len(text) * (FONT_PX * 1.3 + gap)) + FONT_PX
    canvas_h = int(FONT_PX * 1.8)
    if canvas_w * canvas_h > MAX_PIXELS:
        raise GimgError("brand.wordmark_no_fit", reason="too long for this spacing: use a shorter text or less spacing")
    if shutil.which(TOOL) is None:
        raise GimgError("brand.tool_missing", tool=TOOL)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><text x="%d" y="%d" font-family="%s" '
           'font-weight="%d" font-size="%d" letter-spacing="%s" fill="#000">%s</text></svg>'
           % (canvas_w, canvas_h, FONT_PX // 4, int(FONT_PX * 1.3), escape(family, {'"': "&quot;"}), weight, FONT_PX,
              round(gap, 2), escape(text)))
    with tempfile.TemporaryDirectory(prefix="gimg-brand-") as tmp:
        os.makedirs(os.path.join(tmp, "fonts"))
        shutil.copyfile(font, os.path.join(tmp, "fonts", "font" + (Path(font).suffix.lower() or ".ttf")))
        env = dict(os.environ, FONTCONFIG_FILE=_fontconfig(tmp))
        src, big = os.path.join(tmp, "w.svg"), os.path.join(tmp, "w.png")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(svg)
        _rsvg([TOOL, "-o", big, src], env)
        if not os.path.exists(big):
            raise GimgError("brand.tool_failed", tool=TOOL, reason="no output")
        width, height, rgba = png.read_rgba(big)
    if _touches_edge(width, height, rgba):
        raise GimgError("brand.wordmark_no_fit", reason="the letters reach the edge of the drawing: use a shorter text or less spacing")
    box = _crop(width, height, rgba, PAD_PX)
    if box is None:
        raise GimgError("brand.empty_wordmark", family=family)
    w, h, rgba = box
    try:
        res = _trace.to_svg(w, h, rgba, "mono", ncolores=1, max_side=1000, dp_tol=0.8, min_island=6,
                            title=title or text)
    except ValueError as exc:
        raise _bad(exc)
    write_file(out, res.encode("utf-8"))
    return {"out": str(out), "text": text, "font": str(font), "family": family, "weight": weight, "spacing": spacing,
            "size": [w, h], "paths": res.count("<path"), "bytes": len(res.encode("utf-8"))}


# ---------- lockup and system ----------

_SVG = re.compile(r"^\s*(?:<\?xml[^>]*\?>\s*)?<svg\b([^>]*)>(.*)</svg>\s*$", re.S)
_VIEWBOX = re.compile(r'viewBox="\s*([-\d.eE]+)[ ,]+([-\d.eE]+)[ ,]+([-\d.eE]+)[ ,]+([-\d.eE]+)\s*"')
_FORBIDDEN = re.compile(r"<(text|image|foreignObject|script|use|style|defs|a)\b|\s(id|href|xlink:href)\s*=|\son\w+\s*=", re.I)
_TITLE = re.compile(r"<title>.*?</title>", re.S)
_PATH_D = re.compile(r'<path\b[^>]*?\sd="([^"]*)"', re.S)
_PATH_TOKEN = re.compile(r"[A-Za-z]|-?\d*\.?\d+(?:[eE][-+]?\d+)?")
LAYOUTS = ("h", "v")
SYSTEM_FILES = ("emblema-alpha.png", "emblema.svg", "emblema-mono.svg", "wordmark.svg", "lockup-h.svg", "lockup-v.svg",
                "contactos.png")
LIGHT, DARK = "#f1e4d0", "#0f1428"
INK_ON_LIGHT, INK_ON_DARK = "#221c16", "#f1e4d0"


_TRANSLIT = {ord(k): v for k, v in {"ø": "o", "Ø": "O", "ß": "ss", "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "đ": "d", "Đ": "D",
                                    "ł": "l", "Ł": "L"}.items()}


def slugify(name: str) -> str:
    """``"Tarkor Ñandú"`` -> ``"tarkor-nandu"``: accents out, ASCII letters and digits, hyphens between; ``""`` if none."""
    plain = str(name).translate(_TRANSLIT)
    plain = unicodedata.normalize("NFKD", plain).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def _read_svg(path) -> dict:
    """``{"vb": (x, y, w, h), "inner": str, "root": str (the attributes of ``<svg>``), "box": (x0, y0, x1, y1)}`` of a traced SVG; ``brand.bad_svg`` if it is not one."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read(32 * 1024 * 1024)
    except (OSError, UnicodeDecodeError) as exc:
        raise GimgError("brand.bad_svg", path=str(path), reason=str(getattr(exc, "strerror", None) or exc))
    m = _SVG.match(text)
    vb = _VIEWBOX.search(m.group(1)) if m else None
    nums = None
    if vb:
        try:
            nums = [float(v) for v in vb.groups()]
        except ValueError:
            vb = None
    if not m or not vb:
        raise GimgError("brand.bad_svg", path=str(path), reason="not an SVG with a viewBox (the one of `brand trace` or `brand wordmark`)")
    if _FORBIDDEN.search(_TITLE.sub("<title></title>", text)):  # the text of a title is a name, not markup
        raise GimgError("brand.bad_svg", path=str(path), reason="it has <text>, <image>, <use>, <style>, <defs>, <script>, <foreignObject>, ids, links or handlers: only paths")
    x, y, w, h = nums
    if not all(math.isfinite(v) for v in nums) or not (w > 0 and h > 0):
        raise GimgError("brand.bad_svg", path=str(path), reason="the viewBox has no area")
    inner = _TITLE.sub("", m.group(2))
    return {"vb": (x, y, w, h), "inner": inner, "root": m.group(1), "box": _ink_box(inner) or (x, y, x + w, y + h)}


def _bez(p0, p1, p2, p3):
    """Extremes of one cubic coordinate: the ends plus the roots of its derivative inside (0, 1)."""
    vals = [p0, p3]
    a, b, c = -p0 + 3 * p1 - 3 * p2 + p3, 2 * (p0 - 2 * p1 + p2), p1 - p0
    roots = []
    if abs(a) < 1e-12:
        if abs(b) > 1e-12:
            roots.append(-c / b)
    else:
        disc = b * b - 4 * a * c
        if disc >= 0:
            sq = disc ** 0.5
            roots += [(-b + sq) / (2 * a), (-b - sq) / (2 * a)]
    for t in roots:
        if 0 < t < 1:
            u = 1 - t
            vals.append(u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3)
    return vals


def _ink_box(inner: str):
    """The box of the absolute paths in `inner` (curve extremes, not control points); ``None`` if there are other shapes,
    relative commands or a ``transform``."""
    if re.search(r"<(rect|circle|ellipse|polygon|polyline|line)\b", inner) or "transform" in inner:
        return None
    xs, ys = [], []
    for d in _PATH_D.findall(inner):
        cmd, nums, cur = None, [], (0.0, 0.0)
        toks = _PATH_TOKEN.findall(d) + ["Z"]
        for tok in toks:
            if tok.isalpha():
                if tok not in "MLCZ":
                    return None
                if cmd == "C" and nums or cmd in ("M", "L") and nums:
                    return None
                cmd, nums = tok, []
                continue
            nums.append(float(tok))
            need = 6 if cmd == "C" else 2
            if cmd in ("M", "L", "C") and len(nums) == need:
                if cmd == "C":
                    (x1, y1, x2, y2, x3, y3) = nums
                    xs += _bez(cur[0], x1, x2, x3)
                    ys += _bez(cur[1], y1, y2, y3)
                    cur = (x3, y3)
                else:
                    xs.append(nums[0])
                    ys.append(nums[1])
                    cur = (nums[0], nums[1])
                nums = []
            elif cmd is None:
                return None
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def _num(v: float) -> str:
    return ("%.3f" % v).rstrip("0").rstrip(".")


_HEXCOLOR = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")
ROSE_POINTS = (4, 8, 16)
_ROSE_LEN = {0: 1.0, 1: 0.62, 2: 0.4}  # arm length (fraction of R) by order: main, diagonal, third order
_ROSE_BASE, _ROSE_HALF = 0.3, 0.16  # kite: side vertices at this fraction of the arm along it, this far to each side


def _rose_color(name: str, value, allow_none: bool = False) -> str:
    v = str(value).strip()
    if v.lower() == "currentcolor":
        return "currentColor"
    if allow_none and v.lower() == "none":
        return "none"
    if _HEXCOLOR.fullmatch(v):
        return v.lower()
    raise _bad("%s must be #rgb, #rrggbb%s or currentColor (got %r)" % (name, ", none" if allow_none else "", value))


def rose(out, png_out=None, size: int = 1024, points: int = 8, stroke: float = 0.02, ink: str = "#13212b",
         accent: str = "#0072a8", ring: bool = True, ticks: int = 32, margin: float = 0.08, paper: str = "#fbfcfd") -> dict:
    """A geometric compass rose drawn by code as an exact SVG (``0 0 S S``): kite arms split along their axis (one half
    filled, the other outline only, same turning direction on all), a small centre circle, an optional ring and radial
    ticks, one stroke width throughout, no text. `ink` fills the main arms, `accent` the rest; ``currentColor`` makes it
    one-ink. Every arm is a closed ``<path class="arm">`` (the filled half is a ``class="half"`` path over it)."""
    def number(name, v, ok, rule):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not ok(v):
            raise _bad("%s must be %s (got %r)" % (name, rule, v))
        return v
    number("size", size, lambda v: v == int(v) and 64 <= v <= 8192, "a whole number from 64 to 8192")
    if points not in ROSE_POINTS or isinstance(points, bool):
        raise _bad("points must be one of 4, 8 or 16 (got %r)" % (points,))
    number("stroke", stroke, lambda v: 0 < v < 0.1, "greater than 0 and under 0.1")
    number("margin", margin, lambda v: 0 <= v < 0.4, "from 0 up to (not including) 0.4")
    number("ticks", ticks, lambda v: v == int(v) and 0 <= v <= 360, "a whole number from 0 to 360")
    ink, accent = _rose_color("ink", ink), _rose_color("accent", accent)
    paper = _rose_color("paper", paper, allow_none=True)
    size, ticks = int(size), int(ticks)
    c, big_r = size / 2, size / 2 * (1 - 2 * margin)
    arms = []  # (angle in degrees, order) from the smallest arms to the main ones, so the main ones paint on top
    for order, step, first in ((2, 45, 22.5), (1, 90, 45), (0, 90, 0)):
        if order == 2 and points < 16 or order == 1 and points < 8:
            continue
        arms += [(first + step * i - 90, order) for i in range(int(360 // step))]
    body = []
    for ang, order in arms:
        length = big_r * _ROSE_LEN[order]
        color = ink if order == 0 else accent
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux

        def pt(along, side):
            return "%s %s" % (_num(c + along * ux + side * px), _num(c + along * uy + side * py))
        base, half = _ROSE_BASE * length, _ROSE_HALF * length
        c0, tip, v1, v2 = pt(0, 0), pt(length, 0), pt(base, half), pt(base, -half)
        body.append('<path class="arm" fill="none" stroke="%s" d="M%s L%s L%s L%s Z"/>' % (color, c0, v1, tip, v2))
        body.append('<path class="half" fill="%s" stroke="%s" d="M%s L%s L%s Z"/>' % (color, color, c0, v1, tip))
    hub_r = _num(0.06 * big_r)
    if paper == "none":  # nothing paints the hub over the arms: cut it out of them so it stays an open hole
        body = ['<defs><mask id="rose-hub" maskUnits="userSpaceOnUse" x="0" y="0" width="%d" height="%d">'
                '<rect width="%d" height="%d" fill="#fff"/><circle cx="%s" cy="%s" r="%s" fill="#000"/></mask></defs>'
                '<g mask="url(#rose-hub)">%s</g>' % (size, size, size, size, _num(c), _num(c), hub_r, "".join(body))]
    if ring:
        body.append('<circle class="ring" cx="%s" cy="%s" r="%s" fill="none" stroke="%s"/>' % (_num(c), _num(c), _num(0.72 * big_r), ink))
    for i in range(ticks):
        a = math.radians((i + 0.5) * 360 / ticks - 90)
        cs, sn = math.cos(a), math.sin(a)
        body.append('<path class="tick" fill="none" stroke="%s" d="M%s %s L%s %s"/>' % (
            ink, _num(c + 0.84 * big_r * cs), _num(c + 0.84 * big_r * sn), _num(c + 0.92 * big_r * cs), _num(c + 0.92 * big_r * sn)))
    body.append('<circle class="hub" cx="%s" cy="%s" r="%s" fill="%s" stroke="%s"/>' % (_num(c), _num(c), hub_r, paper, ink))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img"><title>Compass rose</title>'
           '<g stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</g></svg>\n'
           % (size, size, _num(stroke * size), "".join(body)))
    out = str(out)
    if png_out and shutil.which(TOOL) is None:
        raise GimgError("brand.tool_missing", tool=TOOL)
    write_file(out, svg.encode("utf-8"))
    if png_out:
        if os.path.exists(str(png_out)):
            os.unlink(str(png_out))
        _rsvg([TOOL, "-w", str(size), "-h", str(size), "-o", str(png_out), out], dict(os.environ))
        if not os.path.exists(str(png_out)):
            raise GimgError("brand.tool_failed", tool=TOOL, reason="no output")
    return {"out": out, "png": str(png_out) if png_out else None, "size": size, "bytes": len(svg.encode("utf-8")),
            "arms": points}


def _place(piece: dict, x: float, y: float, scale: float) -> str:
    """`piece` drawn with its ink box's corner at ``(x, y)`` and scaled by `scale`."""
    x0, y0 = piece["box"][:2]
    return '<g transform="translate(%s %s) scale(%s)">%s</g>' % (_num(x - x0 * scale), _num(y - y0 * scale), _num(scale), piece["inner"])


def lockup(emblem, wordmark, out=None, layout: str = "h", cap: float = 0.45, gap: float = 0.25, width: float = 1.6,
           margin: float = 0.0, color=None, title: str = "", force: bool = False) -> dict:
    """Write one SVG with the `emblem` and the `wordmark` (both SVG files of this module), as paths only.

    The diameter D is the longer side of the emblem's ink box. ``h``: the wordmark's height is ``cap`` x D, ``gap`` x D to the
    right of the emblem, both centered vertically. ``v``: the wordmark's width is ``width`` x D, ``gap`` x D under the emblem,
    both centered horizontally. ``margin`` (x D) is free space around. ``color`` replaces ``currentColor`` in the wordmark.
    ``brand.exists`` if `out` is there and not `force`.
    """
    if layout not in LAYOUTS:
        raise GimgError("brand.bad_option", reason="layout must be one of %s (got %r)" % (", ".join(LAYOUTS), layout))
    if not (0.01 <= cap <= 5 and 0 <= gap <= 5 and 0.01 <= width <= 10 and 0 <= margin <= 2):
        raise GimgError("brand.bad_option", reason="cap 0.01-5, gap 0-5, width 0.01-10 and margin 0-2 (in emblem diameters)")
    out = str(out or "lockup-%s.svg" % layout)
    for src in (emblem, wordmark):
        _check_out(src, out)
    if os.path.lexists(out) and not force:
        raise GimgError("brand.exists", folder=os.path.dirname(os.path.abspath(out)), files=os.path.basename(out))
    em, wm = _read_svg(emblem), _read_svg(wordmark)
    if color:
        if not _trace._COLOR.fullmatch(str(color)):  # the same expression as `trace.to_svg`'s ``color``
            raise GimgError("brand.bad_option", reason="color %r is not #rgb, #rrggbb or a color name" % (color,))
        wm = dict(wm, inner=wm["inner"].replace("currentColor", str(color)))
    ew, eh = em["box"][2] - em["box"][0], em["box"][3] - em["box"][1]
    ww, wh = wm["box"][2] - wm["box"][0], wm["box"][3] - wm["box"][1]
    if min(ew, eh, ww, wh) <= 0:
        raise GimgError("brand.bad_svg", path=str(emblem if min(ew, eh) <= 0 else wordmark), reason="the drawing has no ink")
    d = max(ew, eh)
    pad, space = margin * d, gap * d
    if layout == "h":
        s = cap * d / wh
        ww2, wh2 = ww * s, wh * s
        total_w, total_h = ew + space + ww2, max(eh, wh2)
        parts = [_place(em, pad, pad + (total_h - eh) / 2, 1.0), _place(wm, pad + ew + space, pad + (total_h - wh2) / 2, s)]
    else:
        s = width * d / ww
        ww2, wh2 = ww * s, wh * s
        total_w, total_h = max(ew, ww2), eh + space + wh2
        parts = [_place(em, pad + (total_w - ew) / 2, pad, 1.0), _place(wm, pad + (total_w - ww2) / 2, pad + eh + space, s)]
    w, h = total_w + 2 * pad, total_h + 2 * pad
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" role="img">%s%s</svg>\n'
           % (_num(w), _num(h), "<title>%s</title>" % _trace.clean_title(title) if title else "", "".join(parts)))
    write_file(out, svg.encode("utf-8"))
    return {"out": out, "layout": layout, "size": [round(w, 1), round(h, 1)], "paths": svg.count("<path"),
            "bytes": len(svg.encode("utf-8"))}


# ---------- overlay ----------

_SVG_NS = "http://www.w3.org/2000/svg"
_URL_REF = re.compile(r"url\(\s*(['\"]?)#([^)'\"\s]+)\1\s*\)")
_PAINT = re.compile(r"(?P<k>(?:^|;)\s*(?:fill|stroke)\s*:\s*)(?P<v>[^;]*)", re.I)
_ZERO_ALPHA = re.compile(r"(?:rgb|hsl)a?\(.*(?:,|/)\s*0(?:\.0*)?%?\s*\)")
_BAD_TAGS = ("script", "foreignobject", "image", "animate", "set", "animatetransform", "animatemotion")


def _local(tag) -> str:
    return tag.rsplit("}", 1)[-1].lower() if isinstance(tag, str) else ""


def _overlay_motif(path, box, recolor, skip_rect):
    """``(root, (x, y, w, h))``: the motif's element tree, cleaned and with the ids prefixed, and the box it is placed by."""
    from xml.etree import ElementTree as ET
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read(32 * 1024 * 1024)
        root = ET.fromstring(text)
    except (OSError, UnicodeDecodeError) as exc:
        raise GimgError("brand.bad_overlay_svg", path=str(path), reason=str(getattr(exc, "strerror", None) or exc))
    except ET.ParseError as exc:
        raise GimgError("brand.bad_overlay_svg", path=str(path), reason="it is not well-formed XML (%s)" % exc)
    if _local(root.tag) != "svg":
        raise GimgError("brand.bad_overlay_svg", path=str(path), reason="the root element is not <svg>")
    if box is None:
        m = re.fullmatch(r"\s*(\S+)[ ,]+(\S+)[ ,]+(\S+)[ ,]+(\S+)\s*", root.get("viewBox", ""))
        try:
            box = tuple(float(v) for v in m.groups()) if m else None
        except ValueError:
            box = None
        if box is None:
            raise GimgError("brand.bad_overlay_svg", path=str(path), reason="it has no usable viewBox (give --box x,y,w,h)")
    if not all(math.isfinite(v) for v in box) or not (box[2] > 0 and box[3] > 0):
        raise GimgError("brand.bad_overlay_svg", path=str(path), reason="the box has no area")
    ids = {el.get("id") for el in root.iter() if el.get("id")}
    scope = "mo-" + root.get("id") if root.get("id") else "mo-root"  # the id that scopes the motif's CSS rules

    def fix(value):
        return _URL_REF.sub(lambda m: "url(#mo-%s)" % m.group(2) if m.group(2) in ids else m.group(0), value)

    def paint(value):
        v = value.strip().lower()
        return value if v in _NO_PAINT or _ZERO_ALPHA.fullmatch(v) else recolor

    def css(text):
        """The stylesheet `text`: ids prefixed, ``fill`` / ``stroke`` recolored, and (without at-rules) its rules scoped to the motif."""
        def rule(m):
            sel = m.group(1)
            sel = re.sub(r"#([\w-]+)", lambda i: "#mo-" + i.group(1) if i.group(1) in ids else i.group(0), sel)
            if "@" not in text:
                sel = ",".join("#%s %s" % (scope, part.strip()) for part in sel.split(",") if part.strip())
            body = m.group(2)
            if recolor:
                body = re.sub(r"(?<![\w-])(fill|stroke)(\s*:\s*)([^;}!]*)",
                              lambda d: d.group(1) + d.group(2) + paint(d.group(3)), body)
            return sel + "{" + body + "}"
        return re.sub(r"([^{}]+)\{([^{}]*)\}", rule, fix(text))

    for parent in list(root.iter()):
        for child in list(parent):
            tag = _local(child.tag)
            if tag in _BAD_TAGS:
                raise GimgError("brand.bad_overlay_svg", path=str(path), reason="it has <%s>: only shapes, groups and gradients" % tag)
            if (skip_rect and tag == "rect") or (recolor and tag in ("lineargradient", "radialgradient")):
                parent.remove(child)
    for el in root.iter():
        for name in list(el.attrib):
            val = el.attrib[name]
            if name.lower().startswith("on"):
                raise GimgError("brand.bad_overlay_svg", path=str(path), reason="it has event handlers")
            if name == "id":
                val = "mo-" + val
            elif name.rsplit("}", 1)[-1] == "href":
                if not val.startswith("#"):
                    raise GimgError("brand.bad_overlay_svg", path=str(path), reason="it links outside itself")
                val = "#mo-" + val[1:] if val[1:] in ids else val
            else:
                val = fix(val)
            if recolor and name in ("fill", "stroke"):
                val = paint(val)
            if recolor and name == "style":
                val = _PAINT.sub(lambda m: m.group("k") + paint(m.group("v")), val)
            el.set(name, val)
        if _local(el.tag) == "style" and el.text:
            el.text = css(el.text)
    if any(_local(el.tag) == "style" and el.text for el in root.iter()):
        root.set("id", scope)
    return root, box


def overlay(base, motif, out=None, fit: float = 0.5, box=None, recolor=None, skip_rect: bool = False) -> dict:
    """Write `base` unchanged plus the `motif` SVG placed centred on its viewBox, in a nested ``<svg>``.

    The motif's box (its viewBox, or `box` = ``(x, y, w, h)`` in its units) is scaled uniformly so that its longer side is
    ``fit`` x the base's viewBox width. ``recolor`` (``#rgb``/``#rrggbb``/``currentColor``) paints every fill and stroke that is not ``none``;
    ``skip_rect`` drops the motif's ``<rect>``. The motif's ids get the prefix ``mo-``.
    """
    if not 0 < fit <= 10:
        raise GimgError("brand.bad_option", reason="fit must be above 0 and at most 10 (got %s)" % fit)
    if recolor is not None and str(recolor).lower() == "currentcolor":
        recolor = "currentColor"
    elif recolor is not None and not _HEXCOLOR.fullmatch(str(recolor)):
        raise GimgError("brand.bad_option", reason="recolor %r is not #rgb, #rrggbb or currentColor" % (recolor,))
    if isinstance(box, str):
        try:
            box = tuple(float(v) for v in box.split(","))
        except ValueError:
            box = ()
        if len(box) != 4:
            raise GimgError("brand.bad_option", reason="box must be x,y,w,h (four numbers)")
    out = str(out or "overlay.svg")
    for src in (base, motif):
        _check_out(src, out)
    try:
        with open(base, "r", encoding="utf-8") as fh:
            text = fh.read(32 * 1024 * 1024)
    except (OSError, UnicodeDecodeError) as exc:
        raise GimgError("brand.bad_overlay_svg", path=str(base), reason=str(getattr(exc, "strerror", None) or exc))
    m = _SVG.match(text)
    vb = _VIEWBOX.search(m.group(1)) if m else None
    if not vb:
        raise GimgError("brand.bad_overlay_svg", path=str(base), reason="not an SVG with a viewBox")
    vx, vy, vw, vh = (float(v) for v in vb.groups())
    if not all(math.isfinite(v) for v in (vx, vy, vw, vh)) or not (vw > 0 and vh > 0):
        raise GimgError("brand.bad_overlay_svg", path=str(base), reason="the viewBox has no area")
    root, (bx, by, bw, bh) = _overlay_motif(motif, box, recolor, skip_rect)
    s = fit * vw / max(bw, bh)
    w, h = bw * s, bh * s
    x, y = vx + (vw - w) / 2, vy + (vh - h) / 2
    from xml.etree import ElementTree as ET
    ET.register_namespace("", _SVG_NS)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    for attr in ("x", "y", "width", "height", "viewBox", "preserveAspectRatio", "role"):
        root.attrib.pop(attr, None)
    root.set("x", _num(x))
    root.set("y", _num(y))
    root.set("width", _num(w))
    root.set("height", _num(h))
    root.set("viewBox", " ".join(_num(v) for v in (bx, by, bw, bh)))
    root.set("overflow", "visible")
    if recolor:
        root.set("fill", recolor)  # what the motif leaves unpainted is black by default: it takes the colour too
    nested = ET.tostring(root, encoding="unicode")
    end = text.rindex("</svg>")
    svg = text[:end] + nested + text[end:]
    write_file(out, svg.encode("utf-8"))
    return {"out": out, "size": [round(vw, 1), round(vh, 1)], "scale": round(s, 6), "box": [round(x, 3), round(y, 3), round(w, 3), round(h, 3)],
            "bytes": len(svg.encode("utf-8"))}


def _fit(piece: dict, x: float, y: float, w: float, h: float, ink=None) -> str:
    """`piece` centered in the box ``x, y, w, h``, as large as fits; `ink` is the ``color`` its ``currentColor`` resolves to."""
    vx, vy, vw, vh = piece["vb"]
    k = min(w / vw, h / vh)
    pw, ph = vw * k, vh * k
    inner = '<svg x="%s" y="%s" width="%s" height="%s" viewBox="%s %s %s %s">%s</svg>' % (
        _num(x + (w - pw) / 2), _num(y + (h - ph) / 2), _num(pw), _num(ph), _num(vx), _num(vy), _num(vw), _num(vh), piece["inner"])
    return '<g color="%s">%s</g>' % (ink, inner) if ink else inner


SQUARE = 128
_PAINT_ATTR = re.compile(r'(?<![\w:.-])(fill|stroke)="([^"]*)"')
_STYLE = re.compile(r'(?<![\w:.-])style="([^"]*)"')
_DECL = re.compile(r'(?<![\w-])(fill|stroke)(\s*:\s*)((?:[^;!]|!(?!\s*important))*)(!\s*important)?')
_NO_PAINT = ("", "none", "currentcolor", "inherit", "unset", "transparent")


def _paints(value: str) -> bool:
    """False for no paint, ``transparent``, a malformed ``rgb()`` / ``hsl()`` (rsvg drops it) and any color with alpha 0
    (``rgba(…, 0)``, ``#0000``, ``hsla(…, 0)``)."""
    return _color_of(value) is not None


def _invisible(norm: str) -> bool:
    return bool(re.fullmatch(r"#[0-9a-f]{6}00", norm))


def _square_ink(inner: str, ink: str, root: str = "") -> str:
    """`inner` with every fill and stroke that paints (not ``none``) turned into `ink`, as attributes and as declarations
    of a ``style`` attribute; unpainted paths inherit it. The paint attributes of the root ``<svg>`` (`root`: its attributes:
    ``fill``, ``stroke``, ``stroke-width``, ``style``...) go on the wrapping ``<g>``, recolored the same way, so open strokes stay strokes."""
    def decl(m):
        if not _paints(m.group(3)):
            return m.group(0)
        important = m.group(4)  # `!important` stays, with the space it had before it
        return "%s%s%s%s" % (m.group(1), m.group(2), ink, (m.group(3)[len(m.group(3).rstrip()):] + important) if important else "")

    def recolor(text):
        text = _STYLE.sub(lambda m: 'style="%s"' % _DECL.sub(decl, m.group(1)), text)
        return _PAINT_ATTR.sub(lambda m: m.group(0) if not _paints(m.group(2)) else '%s="%s"' % (m.group(1), ink), text)

    kept = _root_text(root, ("fill", "stroke"))
    if not _has_fill(kept):  # an `inherit`, `unset` or malformed root fill gives way to the ink: one fill attribute only
        kept = _PAINT_ATTR.sub(lambda m: "" if m.group(1) == "fill" else m.group(0), kept).strip()
    return "<g %s%s>%s</g>" % ("" if _has_fill(kept) else 'fill="%s" ' % ink, recolor(kept), recolor(inner))


_ROOT_ATTR = re.compile(r"""(?<![\w:.-])([\w-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")


def _root_text(root: str, only=None) -> str:
    """The root's attributes (`only`: those named ``style`` or starting with one of these) rewritten with double quotes."""
    return " ".join('%s="%s"' % (n, v.replace('"', "&quot;")) for n, v in _root_attrs(root)
                    if only is None or n == "style" or n.startswith(tuple(only)))


def _root_attrs(root: str) -> list:
    """The ``(name, value)`` pairs of the root's attributes, written with double or single quotes."""
    return [(n, d if d or not q else q) for n, d, q in _ROOT_ATTR.findall(root)]


_NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "lime": "#00ff00", "blue": "#0000ff", "yellow": "#ffff00",
          "cyan": "#00ffff", "aqua": "#00ffff", "magenta": "#ff00ff", "fuchsia": "#ff00ff", "gray": "#808080", "grey": "#808080",
          "silver": "#c0c0c0", "maroon": "#800000", "olive": "#808000", "green": "#008000", "purple": "#800080", "teal": "#008080",
          "navy": "#000080", "orange": "#ffa500"}
_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?"  # CSS numbers take an exponent (`1e2`); values come lowercased
_C = r"(%s)(%%?)" % _NUM
_M = r"(%s|none)(%%?)" % _NUM  # the space form also takes `none` (0)
_ALPHA = r"\s*(?:%s\s*%s\s*)?"
_RGB = tuple(re.compile(r"rgba?\(\s*%s\)" % body) for body in (  # the comma form or the space form with `/`, never mixed
    r"(%s)()\s*,\s*(%s)()\s*,\s*(%s)()%s" % (_NUM, _NUM, _NUM, _ALPHA % (",", _C)),  # commas: all numbers or all %
    r"(%s)(%%)\s*,\s*(%s)(%%)\s*,\s*(%s)(%%)%s" % (_NUM, _NUM, _NUM, _ALPHA % (",", _C)),
    r"%s\s+%s\s+%s%s" % (_M, _M, _M, _ALPHA % ("/", _M))))
_HSL = tuple(re.compile(r"hsla?\(\s*%s\)" % body) for body in (
    r"(%s(?:deg|grad|rad|turn)?)\s*,\s*(%s%%)\s*,\s*(%s%%)%s" % (_NUM, _NUM, _NUM, _ALPHA % (",", _C)),
    r"(%s(?:deg|grad|rad|turn)?|none)\s+(%s%%|none)\s+(%s%%|none)%s" % (_NUM, _NUM, _NUM, _ALPHA % ("/", _M))))
_HUE = {"": 1.0, "deg": 1.0, "grad": 0.9, "rad": 180 / math.pi, "turn": 360.0}
_SHAPE = re.compile(r"<(path|rect|circle|ellipse|polygon|polyline|line)\b([^>]*)>")
_TAG = re.compile(r"<(/?)(g|path|rect|circle|ellipse|polygon|polyline|line)\b([^>]*)>")
_CLASS = re.compile(r'(?<![\w:.-])class\s*=')


def _has_fill(attrs: str) -> bool:
    return _own_paint(attrs, "fill")


def _ink(value: str):
    """The color that the paint `value` counts as (`_norm_color` without its alpha), or None if it paints nothing."""
    if value.strip().lower() in _NO_PAINT:
        return None
    return _color_of(value)


def _color_of(value: str):
    """`_norm_color` without its alpha, or None if `value` is no paint (``none``, ``transparent``, malformed, alpha 0); a keyword
    such as ``currentColor`` or ``inherit`` stays (`_ink` drops those)."""
    n = _norm_color(value)
    if n in ("", "none", "transparent") or _invisible(n):
        return None
    return n[:7] if re.fullmatch(r"#[0-9a-f]{8}", n) else n


def _hex_alpha(rgb, alpha) -> str:
    """``#rrggbb``, or ``#rrggbbaa`` when `alpha` (0-1) is not fully opaque."""
    a = round(min(max(alpha, 0.0), 1.0) * 255)
    return "#%02x%02x%02x" % tuple(rgb) + ("" if a == 255 else "%02x" % a)


def _alpha_of(num, pct) -> float:
    return 1.0 if num is None else _val(num) / (100 if pct else 1)


def _val(text: str) -> float:
    """A channel as `_RGB` / `_HSL` capture it, without its unit; ``none`` is 0."""
    return 0.0 if text == "none" else float(text)


_COLOR_FN = re.compile(r"(?:rgba?|hsla?)\(.*\)", re.S)


def _norm_color(value: str) -> str:
    """`value` as lowercase ``#rrggbb`` (``#rrggbbaa`` if it is not opaque) when it is a hex color (3, 4, 6 or 8 digits), a
    basic CSS color name, ``rgb()`` / ``rgba()`` or ``hsl()`` / ``hsla()``; anything else, lowercased."""
    v = value.strip().lower()
    if re.fullmatch(r"#[0-9a-f]{3,4}", v):
        v = "#" + "".join(c * 2 for c in v[1:])
    if re.fullmatch(r"#[0-9a-f]{8}", v):
        return v[:7] if v.endswith("ff") else v
    for pat in _RGB:
        rgb = pat.fullmatch(v)
        if rgb:
            g = rgb.groups()  # out of range channels are clamped, as CSS (and rsvg) do
            chans = [_val(g[i]) * (2.55 if g[i + 1] else 1) for i in (0, 2, 4)]
            return _hex_alpha([round(min(max(c, 0), 255)) for c in chans], _alpha_of(g[6], g[7]))
    for pat in _HSL:
        hsl = pat.fullmatch(v)
        if hsl:
            hue = re.fullmatch(r"(.*?)(deg|grad|rad|turn|)", hsl.group(1))
            h = _val(hue.group(1)) * _HUE[hue.group(2)] % 360
            sat, light = (min(max(_val(hsl.group(i).rstrip("%")), 0), 100) / 100 for i in (2, 3))
            c = (1 - abs(2 * light - 1)) * sat
            if math.isfinite(h):
                x = c * (1 - abs((h / 60) % 2 - 1))
                r, g2, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(h // 60) % 6]
            else:  # an infinite hue (`1e400`): rsvg paints it with no chroma, all three channels at `m` (a gray)
                r = g2 = b = 0
            m = light - c / 2
            return _hex_alpha([round((n + m) * 255) for n in (r, g2, b)], _alpha_of(hsl.group(4), hsl.group(5)))
    if _COLOR_FN.fullmatch(v):
        return ""  # a malformed rgb() / hsl(): rsvg drops it, as if the paint were not set
    return _NAMED.get(v, v)


def _paint_colors(inner: str, root: str = "") -> set:
    """The distinct colors that `inner` paints with (attributes and ``style`` declarations), as `_norm_color` writes them;
    ``none``, ``currentColor`` and strokes that are not there do not count, but a shape with no ``fill`` at all paints the
    default black (unless a ``<g>`` or the root (`root`: the attributes of ``<svg>``) sets a fill, or it has a ``class`` or the
    drawing a ``<style>``: then it is not counted); a ``<line>`` has no area, so it only paints by its stroke."""
    root = _root_text(root)  # single quotes too
    inner, root = _mute(inner, root), _mute_attrs(root)
    has_css = "<style" in inner.lower()  # with a stylesheet the color may come from CSS: not counted
    # A <g> paint counts only through the shapes that inherit it (below), not by itself: a group of lines paints no fill,
    # and a group stroke that every child overrides paints nothing.
    flat = inner if has_css else _TAG.sub(lambda m: m.group(0) if m.group(1) or m.group(2) != "g"
                                          else "<g%s>" % _no_paint(m.group(3), ("fill", "stroke")), inner)
    found = [m.group(2) for m in _PAINT_ATTR.finditer(flat)]
    for st in _STYLE.finditer(flat):
        found += [m.group(3) for m in _DECL.finditer(st.group(1))]
    colors = {_ink(v) for v in found} - {None}  # alpha aside: same color
    root_paint = {}  # property -> value the root sets; it counts only if a shape inherits it (rsvg: stroke too)
    for m in _PAINT_ATTR.finditer(root):
        root_paint[m.group(1)] = m.group(2)
    for st in _STYLE.finditer(root):
        for m in _DECL.finditer(st.group(1)):
            root_paint[m.group(1)] = m.group(3)
    inherited = set()
    if not has_css:
        def paints(attrs):
            return {p: _paint_value(attrs, p) for p in ("fill", "stroke") if _own_paint(attrs, p)}
        groups = [paints(root)]  # one dict per open <g> (the first, the root): what its shapes inherit
        for m in _TAG.finditer(inner):
            closing, tag, attrs = m.groups()
            if tag == "g":
                if closing:
                    if groups:
                        groups.pop()
                elif not attrs.rstrip().endswith("/"):
                    groups.append(paints(attrs))
            elif not closing:
                above = set().union(*groups[1:]) if len(groups) > 1 else set()
                for prop in ("fill", "stroke") if tag != "line" else ("stroke",):  # a <line> has no area: an inherited fill paints nothing
                    if _own_paint(attrs, prop) or _CLASS.search(attrs):
                        continue
                    if prop not in above:
                        inherited.add(prop)
                    near = next((g[prop] for g in reversed(groups[1:]) if prop in g), None)  # the nearest <g> paint
                    near_ink = None if near is None else _ink(near)
                    if near_ink:
                        colors.add(near_ink)
                    elif prop == "fill" and not any("fill" in g for g in groups):
                        colors.add("#000000")
    else:
        inherited = {"fill", "stroke"}
    for prop, v in root_paint.items():
        root_ink = _ink(v)
        if prop in inherited and root_ink:
            colors.add(root_ink)
    return colors


def _paint_value(attrs: str, prop: str):
    """The value that the attribute or ``style`` declaration `prop` of `attrs` gives (a declaration wins, the last one wins), or None."""
    found = [m.group(2) for m in _PAINT_ATTR.finditer(attrs) if m.group(1) == prop]
    found += [d.group(3) for st in _STYLE.finditer(attrs) for d in _DECL.finditer(st.group(1)) if d.group(1) == prop]
    found = [v for v in found if _norm_color(v) != ""]  # rsvg drops a malformed rgb() / hsl(): the one before it stands
    return found[-1] if found else None


def _own_paint(attrs: str, prop: str) -> bool:
    """Whether `attrs` gives `prop` a value of its own: ``inherit`` / ``unset`` (both inherited properties) take the parent's,
    and rsvg drops an empty or malformed ``rgb()`` / ``hsl()``, so they climb the stack of ``<g>`` up to the root as if the
    attribute were not there."""
    value = _paint_value(attrs, prop)
    return value is not None and value.strip().lower() not in ("inherit", "unset") and _norm_color(value) != ""


def _opacity(attrs: str, name: str):
    """The number (``50%`` is .5) that the attribute or ``style`` declaration `name` of `attrs` gives (the last one wins), or None."""
    found = [a or b for a, b in re.findall(r"""(?<![\w:.-])%s\s*=\s*(?:"([^"]*)"|'([^']*)')""" % re.escape(name), attrs)]
    for st in _STYLE.finditer(attrs):
        found += [m.group(1) for m in re.finditer(r"(?<![\w-])%s\s*:\s*([^;!]*)" % re.escape(name), st.group(1))]
    value = None
    for raw in found:
        raw = raw.strip()
        try:
            value = float(raw.rstrip("%")) / (100 if raw.endswith("%") else 1)
        except ValueError:
            pass
    return value


def _mute_attrs(attrs: str, fill0: bool = False, stroke0: bool = False) -> str:
    """`attrs` with the paints that ``fill-opacity`` / ``stroke-opacity`` 0 (own, or inherited: `fill0`, `stroke0`) make
    invisible turned into ``none``."""
    attrs = attrs.rstrip()
    if attrs.endswith("/"):
        attrs = attrs[:-1]
    for prop, inherited in (("fill", fill0), ("stroke", stroke0)):
        own = _opacity(attrs, prop + "-opacity")
        if (own <= 0) if own is not None else inherited:
            attrs = _paint_none(attrs, prop)
    return attrs


def _paint_none(attrs: str, prop: str) -> str:
    """`attrs` with `prop` turned into ``none``, added as an attribute only when it has no value of its own: one attribute each."""
    attrs = _no_paint(attrs, (prop,))
    return attrs if _paint_value(attrs, prop) is not None else attrs + ' %s="none"' % prop


def _no_paint(attrs: str, props=("fill",)) -> str:
    """`attrs` with its `props` (attributes and ``style`` declarations) turned into ``none``: the element paints none of them itself."""
    attrs = _PAINT_ATTR.sub(lambda m: '%s="none"' % m.group(1) if m.group(1) in props else m.group(0), attrs)
    for prop in props:
        attrs = _STYLE.sub(lambda m: 'style="%s"' % re.sub(r"(?<![\w-])%s(\s*:\s*)[^;]*" % prop, r"%s\g<1>none" % prop,
                                                            m.group(1)), attrs)
    return attrs


def _mute(inner: str, root: str = "") -> str:
    """`inner` as far as paint counting goes, in one pass with a stack of the open ``<g>``: shapes under ``opacity`` 0
    (own, a group's or the root's) are gone, and ``fill-opacity`` / ``stroke-opacity`` 0, inherited too, turn that paint
    into ``none`` (a partial opacity is like the alpha of a color: the same ink)."""
    def state(attrs, up):
        o = _opacity(attrs, "opacity")
        fo, so = _opacity(attrs, "fill-opacity"), _opacity(attrs, "stroke-opacity")
        sw = _opacity(attrs, "stroke-width")  # a stroke of width 0 paints nothing, like stroke-opacity 0
        # stroke-opacity 0 and stroke-width 0 are kept apart: an own width does not undo an inherited opacity 0
        return (up[0] or (o is not None and o <= 0), up[1] if fo is None else fo <= 0,
                up[2] if so is None else so <= 0, up[3] if sw is None else sw <= 0)
    stack = [state(root, (False, False, False, False))]
    out, last = [], 0
    for m in _TAG.finditer(inner):
        closing, tag, attrs = m.groups()
        if tag == "g":
            if closing:
                if len(stack) > 1:
                    stack.pop()
            elif not attrs.rstrip().endswith("/"):
                stack.append(state(attrs, stack[-1]))
        elif not closing:
            out.append(inner[last:m.start()])
            last = m.end()
            muted, fill0, op0, w0 = state(attrs, stack[-1])
            if not muted:
                kept = _mute_attrs(attrs, fill0, op0)
                if w0:  # a width 0 (own or inherited) hides the stroke whatever its own stroke-opacity says
                    kept = _paint_none(kept, "stroke")
                if tag == "line":  # a <line> has no area: no fill paints, whatever its own fill-opacity says
                    kept = _no_paint(kept)
                out.append("<%s%s>" % (tag, kept))
    out.append(inner[last:])
    return "".join(out)


def square(drawing, out=None, fill=None, ink=None, chamfer: int = 28, pad: int = 24, pngs=None, force: bool = False) -> dict:
    """The family symbol: a flat `fill` square of 128 with a 45-degree `chamfer` cut off its top right corner and the SVG
    `drawing` (paths only, as `trace` / `wordmark` make them) fitted inside `pad`, all of it in the one color `ink`
    (``fill`` / ``stroke`` attributes and ``style`` declarations alike; a paint with ``opacity`` / ``fill-opacity`` / ``stroke-opacity`` 0 is invisible and does not count as ink; ``flattened`` in the result counts the paint colors it had, if more than one).

    `pngs` are sides in pixels: each also gets ``<out stem>-<side>.png`` (needs rsvg-convert). Returns the files, the colors
    and the WCAG contrast of `ink` on `fill`; `brand.exists` if a file is there and not `force`."""
    if isinstance(chamfer, bool) or not isinstance(chamfer, (int, float)) or not (0 <= chamfer <= 64):
        raise GimgError("brand.bad_square", reason="chamfer must be a number from 0 to 64 (got %r)" % (chamfer,))
    if isinstance(pad, bool) or not isinstance(pad, (int, float)) or not (0 <= pad <= 48):
        raise GimgError("brand.bad_square", reason="pad must be a number from 0 to 48 (got %r)" % (pad,))
    colors = []
    for name, value in (("fill", fill), ("ink", ink)):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(value or "")):
            raise GimgError("brand.bad_square", reason="%s must be #rrggbb (got %r)" % (name, value))
        colors.append(str(value).lower())
    fill, ink = colors
    sides = []
    for side in (pngs or ()):
        if isinstance(side, bool) or not isinstance(side, int) or not (1 <= side <= 8192):
            raise GimgError("brand.bad_square", reason="a PNG side is a whole number from 1 to 8192 (got %r)" % (side,))
        if side not in sides:
            sides.append(side)
    out = _check_out(drawing, out or default_out(drawing, "-square", ".svg"))
    files = {side: str(Path(out).with_name("%s-%d.png" % (Path(out).stem, side))) for side in sides}
    clash = [f for f in (out, *files.values()) if os.path.exists(f)]
    if clash and not force:
        raise GimgError("brand.exists", folder=os.path.dirname(os.path.abspath(out)), files=", ".join(os.path.basename(f) for f in clash))
    piece = _read_svg(drawing)
    x0, y0, x1, y1 = piece["box"]
    bw, bh, room = x1 - x0, y1 - y0, SQUARE - 2 * pad
    if bw <= 0 or bh <= 0:
        raise GimgError("brand.bad_svg", path=str(drawing), reason="the drawing has no ink")
    if room <= 0:
        raise GimgError("brand.bad_square", reason="pad leaves no room for the drawing")
    k = min(room / bw, room / bh)
    flattened = len(_paint_colors(piece["inner"], piece["root"]))
    art = _place(dict(piece, inner=_square_ink(piece["inner"], ink, piece["root"])), (SQUARE - bw * k) / 2, (SQUARE - bh * k) / 2, k)
    d = "M0 0 H%s L%d %s V%d H0 Z" % (_num(SQUARE - chamfer), SQUARE, _num(chamfer), SQUARE)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img"><path fill="%s" d="%s"/>%s</svg>\n'
           % (SQUARE, SQUARE, fill, d, art))
    if sides and shutil.which(TOOL) is None:
        raise GimgError("brand.tool_missing", tool=TOOL)
    # All or nothing: the SVG and every PNG are made under temporary names next to their targets and only renamed at the end.
    staged = {}  # temporary path -> final path
    try:
        folder = os.path.dirname(os.path.abspath(out))
        try:
            os.makedirs(folder, exist_ok=True)
            fd, tmp_svg = tempfile.mkstemp(dir=folder, prefix=".brand-", suffix=".svg.tmp")
        except OSError as exc:
            raise GimgError("brand.write_failed", path=str(out), reason=str(exc.strerror or exc))
        staged[tmp_svg] = out
        try:
            fsutil.honour_umask(fd)
            with os.fdopen(fd, "wb") as fh:
                fh.write(svg.encode("utf-8"))
        except OSError as exc:
            raise GimgError("brand.write_failed", path=str(out), reason=str(exc.strerror or exc))
        for side, path in files.items():
            try:
                fd_png, tmp_png = tempfile.mkstemp(dir=folder, prefix=".brand-", suffix=".png.tmp")
                fsutil.honour_umask(fd_png)
                os.close(fd_png)
            except OSError as exc:
                raise GimgError("brand.write_failed", path=str(path), reason=str(exc.strerror or exc))
            staged[tmp_png] = path
            _rsvg([TOOL, "-f", "png", "-w", str(side), "-h", str(side), "-o", tmp_png, tmp_svg], dict(os.environ))
            if os.path.getsize(tmp_png) == 0:
                raise GimgError("brand.tool_failed", tool=TOOL, reason="no output")
        _commit(staged)
    finally:
        for tmp in staged:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    contrast = measure.contrast_ratio(measure.luminance(measure.parse_hex(ink)), measure.luminance(measure.parse_hex(fill)))
    res = {"out": out, "pngs": list(files.values()), "fill": fill, "ink": ink, "contrast": round(contrast, 2)}
    if flattened > 1:
        res["flattened"] = flattened  # the drawing had this many paint colors: all of them are now the ink
    return res


def _commit(staged: dict) -> None:
    """Move every temporary onto its final path, all or nothing as far as practical: an existing target is first moved
    to a backup; if any rename fails, the new files are removed and the backups put back (``brand.write_failed``)."""
    backups, placed = {}, []  # final path -> backup path; final paths already holding the new file
    try:
        for tmp, final in staged.items():
            if os.path.lexists(final):
                fd, backup = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(final)), prefix=".brand-", suffix=".bak")
                os.close(fd)
                backups[final] = backup
                os.replace(final, backup)
            os.replace(tmp, final)
            placed.append(final)
    except OSError as exc:
        for final in placed:
            try:
                os.unlink(final)
            except OSError:
                pass
        for final, backup in backups.items():
            try:
                os.replace(backup, final)
            except OSError:
                pass
        raise GimgError("brand.write_failed", path=str(final), reason=str(exc.strerror or exc))
    finally:
        for backup in backups.values():
            try:
                os.unlink(backup)
            except OSError:
                pass


def _contact_svg(pieces: dict) -> tuple:
    """The SVG text and ``(width, height)`` of the contact sheet: every piece on light and on dark, then the small sizes."""
    col, row, margin, last = 640, 200, 40, 180
    rows = ("emblem", "mono", "wordmark", "lockup_h", "lockup_v")
    height = row * len(rows) + last
    parts = []
    for c, (bg, ink) in enumerate(((LIGHT, INK_ON_LIGHT), (DARK, INK_ON_DARK))):
        x0 = c * col
        parts.append('<rect x="%d" y="0" width="%d" height="%d" fill="%s"/>' % (x0, col, height, bg))
        for r, key in enumerate(rows):
            parts.append(_fit(pieces[key], x0 + margin, r * row + 20, col - 2 * margin, row - 40, ink))
        x = x0 + margin
        for size in (16, 32, 64, 128):
            parts.append(_fit(pieces["emblem"], x, len(rows) * row + (last - size) / 2, size, size, ink))
            x += size + 32
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>'
            % (2 * col, height, 2 * col, height, "".join(parts)), (2 * col, height))


def contact_sheet(files: dict, tmp: str) -> tuple:
    """Draw ``files["contactos.png"]`` from the five SVGs of `files` (keys of `SYSTEM_FILES`); `tmp` is scratch space.
    Returns the size of the sheet; ``brand.tool_missing`` / ``brand.tool_failed`` / ``brand.bad_svg`` as `system`."""
    if shutil.which(TOOL) is None:
        raise GimgError("brand.tool_missing", tool=TOOL)
    pieces = {"emblem": _read_svg(files["emblema.svg"]), "mono": _read_svg(files["emblema-mono.svg"]),
              "wordmark": _read_svg(files["wordmark.svg"]), "lockup_h": _read_svg(files["lockup-h.svg"]),
              "lockup_v": _read_svg(files["lockup-v.svg"])}
    sheet_svg, size = _contact_svg(pieces)
    sheet_src = os.path.join(tmp, "contactos.svg")
    with open(sheet_src, "w", encoding="utf-8") as fh:
        fh.write(sheet_svg)
    if os.path.exists(files["contactos.png"]):
        os.unlink(files["contactos.png"])
    _rsvg([TOOL, "-o", files["contactos.png"], sheet_src], dict(os.environ))
    if not os.path.exists(files["contactos.png"]):
        raise GimgError("brand.tool_failed", tool=TOOL, reason="no output")
    return size


def targets_of(slug: str, out_dir) -> dict:
    """``{key: path}`` of the seven files of the system `slug` in `out_dir`."""
    return {key: os.path.join(str(out_dir), "%s-%s" % (slug, key)) for key in SYSTEM_FILES}


def check_targets(targets: dict, out_dir, force: bool = False, src=None) -> list:
    """Refuse a `out_dir` that is no folder or a target that is one (``brand.write_failed``), and files already there
    unless `force` (``brand.exists``); returns the names that will be overwritten."""
    if src is not None:
        for path in targets.values():
            _check_out(src, path)
    if os.path.lexists(str(out_dir)) and not os.path.isdir(str(out_dir)):
        raise GimgError("brand.write_failed", path=str(out_dir), reason="not a folder")
    for path in targets.values():
        if os.path.isdir(path):
            raise GimgError("brand.write_failed", path=path, reason="it is a folder")
    clash = [os.path.basename(p) for p in targets.values() if os.path.lexists(p)]
    if clash and not force:
        raise GimgError("brand.exists", folder=str(out_dir), files=", ".join(clash))
    return clash


def system(src, name: str, font, out_dir, weight: int = DEFAULT_WEIGHT, spacing=None, palette=None, colors=None, text=None,
           cap: float = 0.45, gap: float = 0.25, width: float = 1.6, force: bool = False, holes: bool = False,
           margin: float = 0.0, mono: bool = False) -> dict:
    """The logo system of `name` from the emblem PNG `src`, in `out_dir`: ``<slug>-emblema-alpha.png``, ``-emblema.svg``,
    ``-emblema-mono.svg``, ``-wordmark.svg``, ``-lockup-h.svg``, ``-lockup-v.svg`` and ``-contactos.png`` (see `SYSTEM_FILES`).

    Everything is built in a throwaway folder and copied in at the end, so a failure while working leaves `out_dir` as it
    was (only an I/O failure in the final copy can leave some files); a file already there is ``brand.exists`` unless `force`. The wordmark text is `text`, else `name` in capitals.
    The lockups take ``margin`` (see `lockup`) and, with `mono`, the one-ink emblem instead of the color one: the whole
    lockup in ``currentColor``, as the family's sheets ask.
    """
    t0 = time.monotonic()
    slug = slugify(name)
    if not str(name).strip():
        raise GimgError("brand.empty_text")
    if not slug:
        raise GimgError("brand.bad_name", name=str(name))
    targets = targets_of(slug, out_dir)
    clash = check_targets(targets, out_dir, force, src)
    _check_palette_colors(palette, colors)
    line = text if text else str(name).strip().upper()
    if not str(line).strip():
        raise GimgError("brand.empty_text")
    if len(line) > MAX_TEXT:
        raise GimgError("brand.text_too_long", max=MAX_TEXT)
    _check_weight_spacing(weight, spacing)
    if not 0 <= margin <= 2:
        raise GimgError("brand.bad_option", reason="margin 0-2 (in emblem diameters)")
    if len(os.path.basename(next(iter(targets.values()))).encode("utf-8")) > 255:
        raise GimgError("brand.bad_name", name=str(name))
    family = _font_family(font)  # an unreadable font fails here, before the matte and the traces
    if spacing is None:
        spacing = default_spacing(family)
    if shutil.which(TOOL) is None:  # after the caller's own mistakes: those are reported with or without the tool
        raise GimgError("brand.tool_missing", tool=TOOL)
    with tempfile.TemporaryDirectory(prefix="gimg-brand-") as tmp:
        t = {key: os.path.join(tmp, key) for key in SYSTEM_FILES}
        m = matte(src, t["emblema-alpha.png"], holes=holes)
        if m["transparent"] < MIN_TRANSPARENT:
            raise GimgError("brand.no_matte", path=str(src), transparent=round(m["transparent"] * 100, 1))
        title = str(name).strip()
        color = trace(t["emblema-alpha.png"], t["emblema.svg"], "color", palette, colors, title=title)
        try:
            one_ink = trace(t["emblema-alpha.png"], t["emblema-mono.svg"], "mono", title=title)
        except GimgError as exc:  # no ink left: only the lockups that use it stop; otherwise its silhouette
            if mono or exc.code != "brand.bad_option":
                raise
            one_ink = trace(t["emblema-alpha.png"], t["emblema-mono.svg"], "silhouette", title=title)
        word = wordmark(line, font, t["wordmark.svg"], weight, spacing, title=title, _family=family)
        emblem = t["emblema-mono.svg" if mono else "emblema.svg"]
        lh = lockup(emblem, t["wordmark.svg"], t["lockup-h.svg"], "h", cap, gap, width, margin, title=title, force=True)
        lv = lockup(emblem, t["wordmark.svg"], t["lockup-v.svg"], "v", cap, gap, width, margin, title=title, force=True)
        sheet_size = contact_sheet(t, tmp)
        for key in SYSTEM_FILES:
            with open(t[key], "rb") as fh:
                write_file(targets[key], fh.read())
    files = {key: targets[key] for key in SYSTEM_FILES}
    return {"src": str(src), "name": str(name).strip(), "slug": slug, "out_dir": str(out_dir), "files": files, "spacing": spacing,
            "paths": {"emblem": color["paths"], "mono": one_ink["paths"], "wordmark": word["paths"], "lockup_h": lh["paths"],
                      "lockup_v": lv["paths"]},
            "contact_size": list(sheet_size), "overwritten": sorted(clash), "seconds": round(time.monotonic() - t0, 1)}


__all__ = ["contact_sheet", "targets_of", "check_targets", "matte", "fit", "trace", "wordmark", "lockup", "system", "slugify", "parse_palette", "default_out", "MODES", "SPACING", "SPACING_OTHER", "default_spacing", "LAYOUTS",
           "SYSTEM_FILES", "TOOL"]

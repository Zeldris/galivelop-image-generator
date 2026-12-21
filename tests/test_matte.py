import math
import unittest
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import matte

BG = (0, 160, 0)
FG = (200, 40, 40)


def disc(size=40, radius=14.0, hole=0.0, bg=BG, fg=FG, soft=True):
    """A disc (with a hole of radius `hole` showing the background color) on a flat background; soft edge."""
    px = bytearray()
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            r = math.hypot(x - c, y - c)
            cov = max(0.0, min(1.0, radius + 0.5 - r)) if soft else float(r <= radius)
            if hole and r <= hole:
                cov = 0.0
            px += bytes(int(round(cov * f + (1 - cov) * b)) for f, b in zip(fg, bg)) + b"\xff"
    return size, size, px


def at(px, size, x, y):
    i = (y * size + x) * 4
    return tuple(px[i:i + 4])


class RemoveBgTests(unittest.TestCase):
    def test_disc_on_green_keeps_the_disc_and_clears_the_background(self):
        w, h, px = disc()
        out = matte.remove_bg(w, h, px)
        self.assertEqual(len(out), len(px))
        self.assertEqual(at(out, w, 0, 0)[3], 0)
        self.assertEqual(at(out, w, 20, 3)[3], 0)
        self.assertEqual(at(out, w, 20, 20), FG + (255,))
        self.assertEqual(at(px, w, 0, 0), BG + (255,), "the input must not be touched")

    def test_border_color_is_the_median_of_the_border(self):
        w, h, px = disc(bg=(10, 20, 30))
        self.assertEqual(matte.border_color(w, h, px), (10, 20, 30))

    def test_inside_color_equal_to_the_background_is_kept(self):
        w, h, px = disc(size=60, radius=26, hole=10)
        self.assertEqual(at(px, w, 30, 30)[:3], BG)
        out = matte.remove_bg(w, h, px)
        self.assertEqual(at(out, w, 30, 30), BG + (255,))  # same color as the background, not connected to the border
        self.assertEqual(at(out, w, 30, 8), FG + (255,))
        self.assertEqual(at(out, w, 1, 1)[3], 0)

    def test_holes_empties_an_enclosed_background_region_and_default_keeps_it(self):
        w, h, px = disc(size=60, radius=26, hole=10)
        kept = matte.remove_bg(w, h, px)
        self.assertEqual(at(kept, w, 30, 30), BG + (255,))
        out = matte.remove_bg(w, h, px, holes=True)
        self.assertEqual(at(out, w, 30, 30)[3], 0)  # the enclosed region goes like the outside
        self.assertEqual(at(out, w, 30, 8), FG + (255,))
        self.assertEqual(at(out, w, 1, 1)[3], 0)
        self.assertEqual(at(px, w, 30, 30), BG + (255,), "the input must not be touched")

    def test_ring_around_a_transparent_hole_of_the_input_is_emptied_without_holes(self):
        bg = (0, 255, 0)
        w, h, px = disc(size=40, radius=14, hole=6, bg=bg)
        for k in range(w * h):  # the core of the hole is already transparent in the input
            if math.hypot(k % w - 19.5, k // w - 19.5) <= 3.5:
                px[k * 4 + 3] = 0
        out = matte.remove_bg(w, h, px)
        for x in range(14, 20):
            self.assertEqual(at(out, w, x, 20)[3], 0, x)
        self.assertEqual(at(out, w, 12, 20), FG + (255,))

    def test_cut_emblem_with_a_small_white_tab_on_the_edge_keeps_its_white_ring(self):
        w = h = 40
        px = bytearray(w * h * 4)  # transparent everywhere but the emblem
        for k in range(w * h):
            x, y = k % w, k // w
            r = math.hypot(x - 19.5, y - 19.5)
            if 3.5 < r <= 7:
                px[k * 4:k * 4 + 4] = bytes((255, 255, 255, 255))  # white ring around a transparent hole
            elif 7 < r <= 14:
                px[k * 4:k * 4 + 4] = bytes(FG + (255,))
            elif x < 3 and 18 <= y < 22:  # a few opaque white pixels on the border: not a real background color
                px[k * 4:k * 4 + 4] = bytes((255, 255, 255, 255))
        out = matte.remove_bg(w, h, px)
        self.assertEqual(at(out, w, 15, 20), (255, 255, 255, 255), "the ring is part of the emblem")
        self.assertEqual(at(out, w, 10, 20), FG + (255,))

    def test_transparent_hole_of_an_already_cut_input_keeps_a_dark_core(self):
        ink = (20, 20, 20)
        w, h, px = disc(size=40, radius=14, fg=(184, 134, 43), bg=(0, 0, 0))
        for k in range(w * h):
            x, y = k % w, k // w
            r = math.hypot(x - 19.5, y - 19.5)
            if 2.5 < r <= 8:
                px[k * 4:k * 4 + 3] = bytes(ink)
            if r > 14.5 or r <= 2.5:  # the border is all transparent, and so is a hole inside the dark core
                px[k * 4:k * 4 + 4] = bytes((0, 0, 0, 0))
        out = matte.remove_bg(w, h, px)
        self.assertEqual(at(out, w, 19, 14), ink + (255,))
        self.assertEqual(at(out, w, 10, 20), (184, 134, 43, 255))

    def test_holes_with_a_tinted_ring_leaves_no_background_color(self):
        tint = (BG[0] + 25, BG[1] - 20, BG[2] + 10)  # distance ~33 from the background, enclosed by the disc
        w, h, px = disc(size=60, radius=26, hole=10, bg=tint)
        for k in range(w * h):  # outside: the flat background, so the enclosed ring is the only tinted part
            x, y = k % w, k // w
            if math.hypot(x - 29.5, y - 29.5) > 26.5:
                px[k * 4:k * 4 + 3] = bytes(BG)
        self.assertEqual(at(matte.remove_bg(w, h, px), w, 30, 30)[3], 255)
        self.assertEqual(at(matte.remove_bg(w, h, px, holes=True), w, 30, 30)[3], 0)

    def test_gradient_background_comes_out_clean_with_the_defaults(self):
        w, h, px = disc(size=60, radius=14)
        c = (w - 1) / 2
        for k in range(w * h):  # the background drifts up to 35 away from the border color near the subject
            x, y = k % w, k // w
            r = math.hypot(x - c, y - c)
            if r > 14.5:
                near = max(0.0, 1 - (r - 14.5) / 12)
                px[k * 4:k * 4 + 3] = bytes((BG[0] + int(30 * near), BG[1] - int(18 * near), BG[2] + int(5 * near)))
        out = matte.remove_bg(w, h, px)
        left = [at(out, w, x, y) for y in range(h) for x in range(w)
                if math.hypot(x - c, y - c) > 15.0 and at(out, w, x, y)[3] != 0]
        self.assertEqual(left, [])  # nothing of the background stays
        self.assertEqual(at(out, w, 30, 30), FG + (255,))

    def test_edge_has_no_halo_of_the_background_color(self):
        w, h, px = disc(size=60, radius=22)
        out = matte.remove_bg(w, h, px, t0=20, t1=200)
        edge = [p for p in (at(out, w, x, y) for y in range(h) for x in range(w)) if 64 <= p[3] < 255]
        self.assertGreater(len(edge), 10)
        for p in edge:  # despill: the color of a partly transparent pixel is the disc's, not a mix with green
            self.assertLess(math.dist(p[:3], FG), 45, p)

    def test_grow_reaches_the_soft_edge_and_zero_does_not(self):
        w, h, px = disc(size=60, radius=22)
        with_grow = matte.remove_bg(w, h, px, t0=20, t1=200, grow=3)
        without = matte.remove_bg(w, h, px, t0=20, t1=200, grow=0)
        soft = lambda o: sum(1 for k in range(w * h) if 0 < o[k * 4 + 3] < 255)
        self.assertGreater(soft(with_grow), soft(without))

    def test_grow_has_a_cap(self):
        w, h, px = disc(size=20, radius=6)
        with self.assertRaisesRegex(ValueError, "grow between 0 and %d" % matte.MAX_GROW):
            matte.remove_bg(w, h, px, grow=matte.MAX_GROW + 1)
        matte.remove_bg(w, h, px, grow=matte.MAX_GROW)

    def test_edge_cases(self):
        out = matte.remove_bg(1, 1, bytearray([9, 9, 9, 255]))
        self.assertEqual(tuple(out), (9, 9, 9, 0))  # one pixel: it is the border, so it is background
        flat = bytearray(bytes(BG + (255,)) * 100)
        self.assertEqual(set(matte.remove_bg(10, 10, flat)[3::4]), {0})  # all background
        noisy = bytearray()
        for k in range(100):  # all different from the border median: nothing is connected, all stays
            noisy += bytes(BG + (255,)) if k % 10 in (0, 9) or k < 10 or k >= 90 else bytes((255, 255, 255, 255))
        out = matte.remove_bg(10, 10, noisy, border=1)
        self.assertEqual(at(out, 10, 5, 5)[3], 255)

    def test_input_alpha_under_128_is_background(self):
        w, h, px = disc(size=30, radius=8)
        for k in range(w * h):  # the larger part of a 3 px frame is transparent with a garbage color
            x, y = k % w, k // w
            if min(x, y, w - 1 - x, h - 1 - y) < 3 and x < 22:
                px[k * 4:k * 4 + 4] = bytes((250, 0, 250, 0))
        self.assertEqual(matte.border_color(w, h, px, border=3), BG)  # not the garbage color
        out = matte.remove_bg(w, h, px, border=3)
        self.assertEqual(at(out, w, 0, 0)[3], 0)
        self.assertEqual(at(out, w, 15, 15), FG + (255,))
        self.assertEqual(at(out, w, 5, 5)[3], 0)

    def test_bad_arguments_say_why(self):
        px = bytearray(4 * 4)
        with self.assertRaisesRegex(ValueError, "t0 and t1 must satisfy"):
            matte.remove_bg(2, 2, px, t0=50, t1=50)
        with self.assertRaisesRegex(ValueError, "do not fit a 3x3"):
            matte.remove_bg(3, 3, px)
        with self.assertRaisesRegex(ValueError, "border must be at least 1"):
            matte.remove_bg(2, 2, px, border=0)


class ChromaKeyTests(unittest.TestCase):
    """The pure chroma backgrounds of a cut-out sheet (map pieces, plan F2.8): green #00ff00 and magenta #ff00ff."""

    CHROMA = {"green": (0, 255, 0), "magenta": (255, 0, 255)}
    SUBJECTS = {"red": (200, 40, 40), "gold": (184, 134, 43), "stone": (58, 52, 45)}

    def test_both_chroma_backgrounds_clear_and_keep_the_subject(self):
        for cname, bg in self.CHROMA.items():
            for sname, fg in self.SUBJECTS.items():
                with self.subTest(chroma=cname, subject=sname):
                    w, h, px = disc(bg=bg, fg=fg)
                    self.assertEqual(matte.border_color(w, h, px), bg)
                    out = matte.remove_bg(w, h, px)
                    self.assertEqual(at(out, w, 0, 0)[3], 0)
                    self.assertEqual(at(out, w, 20, 2)[3], 0)
                    self.assertEqual(at(out, w, 20, 20), fg + (255,))
                    self.assertEqual(at(px, w, 0, 0), bg + (255,), "the input must not be touched")

    def test_chroma_fix_runs_only_for_green_and_magenta_backgrounds(self):
        from unittest import mock
        casos = {"green": ((0, 255, 0), True), "magenta": ((255, 0, 255), True), "red": ((255, 0, 0), False),
                 "yellow": ((255, 255, 0), False), "blue": ((0, 0, 255), False), "cyan": ((0, 255, 255), False)}
        for name, (bg, corre) in casos.items():
            with self.subTest(bg=name), mock.patch.object(matte, "_chroma_edge") as fix:
                w, h, px = disc(bg=bg, fg=(120, 120, 120))
                matte.remove_bg(w, h, px)
                self.assertEqual(fix.called, corre)

    def test_near_green_and_the_reach_limit(self):
        for bg, esperado in (((40, 230, 70), True), ((43, 227, 70), True), ((90, 255, 0), True),
                             ((91, 255, 0), False), ((0, 255, 91), False), ((255, 90, 255), True),
                             ((255, 91, 255), False), ((0, 160, 0), False), ((255, 0, 0), False), ((255, 255, 0), False)):
            with self.subTest(bg=bg):
                self.assertEqual(matte._is_chroma(bg), esperado)

    def test_edge_has_no_halo_of_the_chroma_color(self):
        for cname, bg in self.CHROMA.items():
            with self.subTest(chroma=cname):
                w, h, px = disc(size=60, radius=24, bg=bg)
                out = matte.remove_bg(w, h, px)
                partial = [at(out, w, x, y) for y in range(h) for x in range(w) if 0 < at(out, w, x, y)[3] < 255]
                self.assertTrue(partial, "the soft edge must keep some partial alpha")
                for r, g, b, a in (q for q in partial if q[3] >= 128):  # a nearly clear pixel hardly shows
                    # despilled: the edge color is the subject's, not a mix with the chroma
                    self.assertLess(math.dist((r, g, b), FG), 60, "edge pixel %r still carries the chroma" % ((r, g, b, a),))

    def test_mixed_subject_with_saturated_tones_keeps_every_inner_pixel(self):
        mixes = {"green": (0, 255, 0), "magenta": (255, 0, 255)}
        subjects = {"green": ((0, 125, 0), (184, 134, 43)), "magenta": ((255, 105, 180), (40, 30, 50))}  # leaf+gold; pink+dark
        for cname, bg in mixes.items():
            with self.subTest(chroma=cname):
                size = 60
                px = bytearray()
                for y in range(size):
                    for x in range(size):
                        inside = 10 <= x < 50 and 10 <= y < 50
                        px += bytes(subjects[cname][x >= 30] if inside else bg) + b"\xff"
                out = matte.remove_bg(size, size, px)
                soft = [(x, y) for y in range(14, 46) for x in range(14, 46) if at(out, size, x, y)[3] != 255]
                self.assertEqual(soft, [], "the subject lost pixels more than 3 px inside")
                self.assertEqual(at(out, size, 2, 2)[3], 0)

    def test_dark_outline_and_bright_rim_on_chroma_stay_opaque_with_their_color(self):
        gold = (200, 160, 0)
        for name, ring in (("outline", (20, 20, 20)), ("rim", (255, 250, 200))):
            with self.subTest(ring=name):
                size = 60
                px = bytearray()
                for y in range(size):
                    for x in range(size):
                        edge = min(x - 10, 49 - x, y - 10, 49 - y)  # 0 on the subject's outer pixel
                        inside = edge >= 0
                        px += bytes(ring if inside and edge < 2 else gold if inside else (0, 255, 0)) + b"\xff"
                out = matte.remove_bg(size, size, px)
                for x in (10, 11, 30):  # the ring pixels of one row, then the gold behind them
                    self.assertEqual(at(out, size, x, 30), (ring if x < 12 else gold) + (255,))

    def test_band_rings_equal_the_simple_dilation(self):
        import random
        def simple(clear, w, h):  # CHROMA_BAND whole-image dilations, as before the one-scan optimization
            n, edge, band = w * h, bytearray(clear), bytearray(w * h)
            for _ in range(matte.CHROMA_BAND):
                grown = bytearray(edge)
                for k in range(n):
                    x = k % w
                    if not edge[k] and ((x and edge[k - 1]) or (x < w - 1 and edge[k + 1])
                                        or (k >= w and edge[k - w]) or (k < n - w and edge[k + w])):
                        grown[k] = 1
                        band[k] = 1
                edge = grown
            return band
        rnd = random.Random(7)
        for cb in (1, 2, 3, 4):
            for w, h in ((1, 1), (1, 9), (7, 5), (23, 17)):
                for density in (0.05, 0.3, 0.7):
                    clear = bytearray(1 if rnd.random() < density else 0 for _ in range(w * h))
                    with self.subTest(band=cb, w=w, h=h, density=density), \
                            mock.patch.object(matte, "CHROMA_BAND", cb):
                        self.assertEqual(matte._band(clear, w, w * h), simple(clear, w, h))

    def test_brand_matte_command_reads_and_writes_files_for_both(self):
        import os
        import tempfile
        from pathlib import Path

        from gvig import brand, png
        for cname, bg in self.CHROMA.items():
            with self.subTest(chroma=cname), tempfile.TemporaryDirectory() as d:
                w, h, px = disc(bg=bg)
                src = os.path.join(d, "pieza.png")
                Path(src).write_bytes(png.rgba_bytes(w, h, px))
                res = brand.matte(src)
                self.assertEqual(res["background"], "#%02x%02x%02x" % bg)
                self.assertGreater(res["transparent"], 0.4)
                ow, oh, out = png.read_rgba(res["out"])
                self.assertEqual(at(out, ow, 0, 0)[3], 0)
                self.assertEqual(at(out, ow, 20, 20), FG + (255,))


if __name__ == "__main__":
    unittest.main()

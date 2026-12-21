"""FC.1: check primitives (`gvig/check`) on synthetic PNGs. Failures are checked by error code."""
import shutil
import tempfile
import unittest
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)
from gvig import check, png
from gvig.errors import GvigError

W, B, R = (255, 255, 255, 255), (0, 0, 0, 255), (255, 0, 0, 255)


def make(path, w, h, fn):
    pix = []
    for y in range(h):
        for x in range(w):
            pix.extend(fn(x, y))
    Path(path).write_bytes(png.rgba_bytes(w, h, bytes(pix)))
    return check.load(path)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def grid(self, w, h, fn):
        return make(self.tmp / "a.png", w, h, fn)

    def square(self):
        """100x100 white with a black 20x20 square at 40,40."""
        return self.grid(100, 100, lambda x, y: B if 40 <= x < 60 and 40 <= y < 60 else W)


class GridTest(Base):
    def test_reduces_and_keeps_scale(self):
        g = self.grid(512, 256, lambda x, y: W)
        self.assertEqual((g.width, g.height), (256, 128))
        self.assertEqual(g.scale, 2.0)

    def test_small_image_not_enlarged(self):
        g = self.grid(1, 1, lambda x, y: W)
        self.assertEqual((g.width, g.height, g.scale), (1, 1, 1.0))

    def test_missing_file(self):
        with self.assertRaises(GvigError) as c:
            check.load(self.tmp / "no.png")
        self.assertEqual(c.exception.code, "check.unreadable")

    def test_not_an_image(self):
        p = self.tmp / "x.png"
        p.write_bytes(b"not an image at all")
        with self.assertRaises(GvigError) as c:
            check.load(p)
        self.assertEqual(c.exception.code, "check.unreadable")


class FreeZoneTest(Base):
    def test_free_and_busy(self):
        g = self.square()
        self.assertEqual(check.free_zone(g, (0, 0, 0.3, 0.3))["free_pct"], 100.0)
        self.assertEqual(check.free_zone(g, (0.4, 0.4, 0.2, 0.2))["free_pct"], 0.0)

    def test_given_bg(self):
        g = self.square()
        self.assertEqual(check.free_zone(g, (0, 0, 1, 1), bg="#000000")["free_pct"], 4.0)

    def test_all_background_and_1x1(self):
        self.assertEqual(check.free_zone(self.grid(1, 1, lambda x, y: R), (0, 0, 1, 1))["free_pct"], 100.0)

    def test_bad_zone(self):
        for z in ((0.5, 0, 0.6, 1), (0, 0, 0, 1), "x"):
            with self.assertRaises(GvigError) as c:
                check.free_zone(self.square(), z)
            self.assertEqual(c.exception.code, "check.bad_zone")


class ObjectBoxTest(Base):
    def test_box(self):
        r = check.object_box(self.square())
        self.assertEqual(r["box"]["px"], [40, 40, 20, 20])
        self.assertEqual(r["box"]["rel"], [0.4, 0.4, 0.2, 0.2])
        self.assertEqual(r["area_pct"], 4.0)

    def test_scaled_back_to_original(self):
        g = self.grid(1000, 500, lambda x, y: B if 400 <= x < 600 and 100 <= y < 300 else W)
        for got, want in zip(check.object_box(g)["box"]["px"], [400, 100, 200, 200]):
            self.assertAlmostEqual(got, want, delta=4)  # one grid cell = 3.9 px

    def test_no_object(self):
        self.assertEqual(check.object_box(self.grid(8, 8, lambda x, y: W)), {"box": None, "area_pct": 0.0})

    def test_noise_ignored(self):
        g = self.grid(200, 200, lambda x, y: B if (x, y) == (5, 5) else W)
        self.assertIsNone(check.object_box(g)["box"])


class ReviewFixesTest(Base):
    def test_black_object_on_transparent_border_is_found(self):
        g = self.grid(20, 20, lambda x, y: B if 8 <= x < 12 and 8 <= y < 12 else (0, 0, 0, 0))
        self.assertEqual(check.object_box(g)["box"]["px"], [8, 8, 4, 4])
        self.assertEqual(check.free_zone(g, (0.4, 0.4, 0.2, 0.2))["free_pct"], 0.0)

    def test_nan_zone_is_bad_zone(self):
        with self.assertRaises(GvigError) as cm:
            check.free_zone(self.square(), (float("nan"), 0, 1, 1))
        self.assertEqual(cm.exception.code, "check.bad_zone")

    def test_missing_ffprobe_code_has_a_message(self):
        import json
        from unittest import mock
        from gvig import measure
        p = self.tmp / "a.jpg"
        p.write_bytes(b"x")
        with mock.patch.object(measure, "_run", side_effect=GvigError("measure.tool_missing", tool="ffprobe")):
            with self.assertRaises(GvigError) as cm:
                check.load(p)
        es = json.loads((Path(__file__).parent.parent / "gvig" / "locales" / "es.json").read_text(encoding="utf-8"))
        self.assertIn("error." + cm.exception.code, es)


class HorizonTest(Base):
    def test_line(self):
        g = self.grid(20, 100, lambda x, y: W if y < 30 else B)
        r = check.horizon(g)
        self.assertEqual(r["y"], 0.3)
        self.assertGreater(r["strength"], 0.9)

    def test_flat_and_one_row(self):
        self.assertEqual(check.horizon(self.grid(10, 10, lambda x, y: W))["strength"], 0.0)
        self.assertEqual(check.horizon(self.grid(1, 1, lambda x, y: W)), {"y": 0.0, "strength": 0.0})


class SafeCropTest(Base):
    def test_inside_and_outside(self):
        # 100x100, ratio 2: crop 100x50 centred (y 25..75)
        r = check.safe_crop(self.square(), 2)
        self.assertEqual(r["crop"]["px"], [0, 25, 100, 50])
        self.assertEqual(r["object_inside_pct"], 100.0)
        g = self.grid(100, 100, lambda x, y: B if 40 <= x < 60 and y < 20 else W)
        self.assertEqual(check.safe_crop(g, 2)["object_inside_pct"], 0.0)

    def test_ratio_taller_than_image(self):
        self.assertEqual(check.safe_crop(self.square(), 0.5)["crop"]["px"], [25, 0, 50, 100])

    def test_no_object_and_1x1(self):
        self.assertEqual(check.safe_crop(self.grid(1, 1, lambda x, y: W), 2.3)["object_inside_pct"], 100.0)

    def test_bad_ratio(self):
        for v in (0, -1, "x"):
            with self.assertRaises(GvigError) as c:
                check.safe_crop(self.square(), v)
            self.assertEqual(c.exception.code, "check.bad_ratio")


class ColorShareTest(Base):
    FAM = ["red=#ff0000", "white=#ffffff"]

    def test_share(self):
        g = self.grid(10, 10, lambda x, y: R if x < 3 else W)
        r = check.color_share(g, self.FAM)
        self.assertEqual(r["by_family"], {"red": 30.0, "white": 70.0})

    def test_other(self):
        r = check.color_share(self.grid(1, 1, lambda x, y: B), self.FAM)
        self.assertEqual(r["other"], 100.0)

    def test_bad_family(self):
        with self.assertRaises(GvigError) as c:
            check.color_share(self.square(), ["nocolors"])
        self.assertEqual(c.exception.code, "measure.bad_family")


if __name__ == "__main__":
    unittest.main()

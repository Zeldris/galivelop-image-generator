"""FC.2: acceptance rules, the `gvig check` executor, its evidence image and the sheet schema."""
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import tests  # noqa: F401  (isolates the environment)
from gvig import check, cli, png, schema as S
from gvig.errors import GvigError

W, B = (255, 255, 255, 255), (0, 0, 0, 255)


def rule(**kw):
    base = {"id": "r1", "prim": "free_zone", "params": {"zone": [0, 0, 0.3, 1]}, "metric": "free_pct", "min": 90,
            "severity": "hard"}
    base.update(kw)
    return base


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        pix = bytearray()
        for y in range(100):
            for x in range(100):
                pix.extend(B if 60 <= x < 90 and 40 <= y < 70 else W)
        self.img = self.tmp / "a.png"
        self.img.write_bytes(png.rgba_bytes(100, 100, bytes(pix)))

    def code(self, fn, *a, **k):
        with self.assertRaises(GvigError) as c:
            fn(*a, **k)
        return c.exception


class ValidateTest(Base):
    def test_good_rule(self):
        self.assertEqual(check.validate([rule()]), [rule()])

    def test_bad_rules_name_the_reason(self):
        for bad, why in [(rule(prim="nope"), "prim"), (rule(metric="area_pct"), "metric"), (rule(severity="x"), "severity"),
                         ({k: v for k, v in rule().items() if k != "min"}, "min or max"), (rule(min=9, max=1), "min > max"),
                         (rule(params={}), "params.zone"), (rule(params={"zone": [0, 0, 1, 1], "z": 1}), "unknown param z"),
                         (rule(extra=1), "unknown field extra"), (rule(min=True), "min")]:
            e = self.code(check.validate, [bad])
            self.assertEqual(e.code, "check.bad_rule")
            self.assertIn(why, e.params["reason"])

    def test_param_types_are_bad_rule_not_typeerror(self):
        cs = {"prim": "color_share", "metric": "share", "min": 1}
        for bad, why in [(rule(**cs, params={"families": 5, "family": "A"}), "params.families"),
                         (rule(**cs, params={"families": ["A=#fff"], "family": ["A"]}), "params.family"),
                         (rule(params={"zone": [0, 0, 1, 1], "bg": 5}), "params.bg"),
                         (rule(params={"zone": "abc"}), "params.zone"),
                         (rule(prim="safe_crop", metric="object_inside_pct", params={"ratio": "2"}), "params.ratio")]:
            e = self.code(check.validate, [bad])
            self.assertEqual(e.code, "check.bad_rule")
            self.assertIn(why, e.params["reason"])

    def test_duplicate_id(self):
        e = self.code(check.validate, [rule(), rule()])
        self.assertIn("duplicate", e.params["reason"])

    def test_rules_file(self):
        f = self.tmp / "r.json"
        f.write_text(json.dumps({"rules": [rule()]}))
        self.assertEqual(len(check.load_rules(f)), 1)
        f.write_text("{")
        self.assertEqual(self.code(check.load_rules, f).code, "check.bad_rules_file")


class RunTest(Base):
    def test_score_and_values(self):
        rules = [rule(), rule(id="obj", prim="object_box", params={}, metric="area_pct", min=5, max=15, severity="soft"),
                 rule(id="x", prim="object_box", params={}, metric="x", min=0.5, severity="soft")]
        rep = check.run(self.img, rules)
        by = {r["id"]: r for r in rep["rules"]}
        self.assertEqual(by["r1"]["value"], 100.0)
        self.assertEqual(by["obj"]["value"], 9.0)
        self.assertTrue(all(r["ok"] for r in rep["rules"]))
        self.assertEqual((rep["score"], rep["ok"]), (100.0, True))

    def test_soft_failure_lowers_score(self):
        rep = check.run(self.img, [rule(), rule(id="s", prim="object_box", params={}, metric="area_pct", min=50, severity="soft")])
        self.assertEqual(rep["score"], 50.0)
        self.assertFalse(rep["ok"])

    def test_hard_failure_has_no_score(self):
        rep = check.run(self.img, [rule(id="h", params={"zone": [0.5, 0, 0.5, 1]}, min=99), rule(id="s", severity="soft")])
        self.assertIsNone(rep["score"])
        self.assertEqual(rep["hard_failed"], ["h"])

    def test_piece_filter(self):
        rules = [rule(piece="cover"), rule(id="o", piece="icon"), rule(id="any")]
        self.assertEqual([r["id"] for r in check.run(self.img, rules, "icon")["rules"]], ["o", "any"])
        self.assertEqual(self.code(check.run, self.img, [rule(piece="cover")], "icon").code, "check.no_rules")

    def test_color_share_and_unknown_family(self):
        r = rule(id="c", prim="color_share", params={"families": ["INK=#000000"], "family": "INK"}, metric="share",
                 min=8, max=10)
        self.assertTrue(check.run(self.img, [r])["rules"][0]["ok"])
        bad = rule(id="c", prim="color_share", params={"families": ["INK=#000000"], "family": "GOLD"}, metric="share", min=1)
        self.assertIn("params.family", self.code(check.run, self.img, [bad]).params["reason"])

    def test_evidence_image(self):
        rep = check.run(self.img, [rule(), rule(id="h", prim="horizon", params={}, metric="strength", min=0, severity="soft")])
        out = self.tmp / "sub" / "ev.png"
        check.evidence_png(self.img, rep, out)
        w, h, _ = png.read_rgba(out)
        self.assertEqual((w, h), (200, 200))
        g = check.load(out)
        self.assertIn((0, 200, 0, 255), [p for row in g.rows for p in row])


class NoObjectTest(Base):
    def test_position_metric_without_object_fails(self):
        blank = self.tmp / "blank.png"
        blank.write_bytes(png.rgba_bytes(100, 100, bytes(W) * 10000))
        r = check.run(blank, [rule(prim="object_box", params={}, metric="x", min=0, severity="soft")])["rules"][0]
        self.assertIsNone(r["value"])
        self.assertFalse(r["ok"])


class CliTest(Base):
    def run_cli(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(list(argv))
        return rc, buf.getvalue()

    def test_report_and_exit_code(self):
        f = self.tmp / "r.json"
        f.write_text(json.dumps([rule(), rule(id="no", params={"zone": [0.5, 0, 0.5, 1]}, min=99, severity="soft")]))
        ev = self.tmp / "ev.png"
        rc, text = self.run_cli("--json", "check", str(self.img), "--rules", str(f), "--evidence", str(ev))
        data = json.loads(text)
        self.assertEqual((rc, data["score"]), (1, 50.0))
        self.assertTrue(ev.is_file())
        rc, text = self.run_cli("--lang", "en", "check", str(self.img), "--rules", str(f))
        self.assertIn("50.0% of the rules met", text)
        self.assertIn("[NO] no (soft)", text)

    def test_needs_a_source(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["check", str(self.img)])
        self.assertNotEqual(rc, 0)


class SchemaTest(unittest.TestCase):
    def test_schema_accepts_and_rejects_rules(self):
        sch = S.load_schema("brand-sheet")
        base = {"schemaVersion": 1, "name": "dev"}
        ok = {**base, "acceptance": {"rules": [rule()]}}
        self.assertEqual(S.validate(ok, sch), [])
        bad = {**base, "acceptance": {"rules": [rule(prim="nope")]}}
        self.assertTrue(S.validate(bad, sch))
        bad = {**base, "acceptance": {"rules": [{"id": "a"}]}}
        self.assertTrue(S.validate(bad, sch))


if __name__ == "__main__":
    unittest.main()

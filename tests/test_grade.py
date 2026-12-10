"""Grade 0-10 (0.9.0 «Nota»): `gimg/grade.py` and `gimg grade`.

CIEDE2000 is pure maths (pairs of Sharma et al. 2005); the rest runs `ffmpeg` on synthetic images and is skipped
without it, except in the CI (same pattern as `tests/test_measure.py`). Every failing case checks the code."""
import io
import json
import os
import shutil
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from gimg import brandsheet, cli, grade
from gimg.errors import GimgError
from tests.test_brandsheet import PORTAL, Env
from tests.test_measure import Base, CON_FFMPEG, color_png, half_png

SHARMA = [
    ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
    ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
    ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
    ((50.0, -1.3802, -84.2814), (50.0, 0.0, -82.7485), 1.0000),
    ((50.0, -1.1848, -84.8006), (50.0, 0.0, -82.7485), 1.0000),
    ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
    ((50.0, 2.5, 0.0), (61.0, -5.0, 29.0), 22.8977),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
    ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
]


def stripes_png(path, size="64x64"):
    """Black and white vertical stripes: lots of edges."""
    flt = "color=c=white:s=%s,geq=lum='if(lt(mod(X,4),2),0,255)':cb=128:cr=128" % size
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", flt, "-frames:v", "1", str(path)], check=True)


def framed_png(path, size="64x64"):
    flt = "color=c=black:s=%s,drawbox=x=6:y=6:w=52:h=52:color=white:t=fill" % size
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", flt, "-frames:v", "1", str(path)], check=True)


class MathTests(unittest.TestCase):
    def test_pares_de_sharma(self):
        for a, b, esperado in SHARMA:
            self.assertAlmostEqual(grade.ciede2000(a, b), esperado, places=3)
            self.assertAlmostEqual(grade.ciede2000(b, a), esperado, places=3)

    def test_iguales_dan_cero(self):
        self.assertEqual(grade.ciede2000((50, 10, 10), (50, 10, 10)), 0.0)


@CON_FFMPEG
class GradeTests(Base):
    def test_paleta_total_y_ninguna(self):
        img = self.tmp / "rojo.png"
        color_png(img, "red")
        res = grade.grade(img, palette=["#ff0000"], traits={"palette": 1})
        self.assertEqual(res["score"], 10.0)
        self.assertEqual(res["traits"][0]["value"], 1.0)
        res = grade.grade(img, palette=["#0000ff"], traits={"palette": 1})
        self.assertEqual(res["score"], 0.0)

    def test_sin_paleta_ni_refs_son_no_medidos(self):
        img = self.tmp / "gris.png"
        color_png(img, "gray")
        res = grade.grade(img)
        self.assertEqual(res["unmeasured"], ["palette", "luminance", "saturation", "engraving"])
        self.assertEqual([t["id"] for t in res["traits"]], ["frame"])
        self.assertIsNone(res["score"])  # the frame alone is no grade

    def test_pesos_cero_en_lo_anclado_no_dan_nota(self):
        img = self.tmp / "gris.png"
        color_png(img, "gray")
        self.assertIsNone(grade.grade(img, traits={"frame": 0, "palette": 100})["score"])
        self.assertIsNone(grade.grade(img, palette=["#808080"], traits={"frame": 1, "palette": 0})["score"])

    def test_nada_medido_nota_none(self):
        img = self.tmp / "gris.png"
        color_png(img, "gray")
        res = grade.grade(img, traits={"palette": 1})
        self.assertIsNone(res["score"])
        self.assertEqual(res["unmeasured"], ["palette"])

    def test_id_desconocido_va_a_no_medidos(self):
        img = self.tmp / "gris.png"
        color_png(img, "gray")
        res = grade.grade(img, palette=["#808080"], traits={"palette": 1, "mística": 5})
        self.assertEqual(res["unmeasured"], ["mística"])
        self.assertEqual(res["score"], 10.0)

    def test_luminancia_y_saturacion_frente_a_refs(self):
        img, ref, lejos = self.tmp / "a.png", self.tmp / "ref.png", self.tmp / "lejos.png"
        color_png(img, "gray")
        color_png(ref, "gray")
        color_png(lejos, "white")
        res = grade.grade(img, refs=[ref], traits={"luminance": 1, "saturation": 1})
        self.assertEqual(res["score"], 10.0)
        res = grade.grade(img, refs=[lejos], traits={"luminance": 1})
        self.assertEqual(res["score"], 0.0)

    def test_peso_decide_la_nota(self):
        img = self.tmp / "rojo.png"
        color_png(img, "red")
        traits = {"palette": 3, "frame": 1}
        res = grade.grade(img, palette=["#0000ff"], traits=traits)
        self.assertEqual(res["score"], 2.5)  # (3*0 + 1*1) / 4 * 10 = 2.5
        res = grade.grade(img, palette=["#0000ff"], traits={"palette": 1, "frame": 3})
        self.assertEqual(res["score"], 7.5)

    def test_marco_detectado(self):
        con, sin = self.tmp / "marco.png", self.tmp / "liso.png"
        framed_png(con)
        half_png(sin, "gray", "gray", "64x64")
        self.assertEqual(grade.grade(con, traits={"frame": 1})["traits"][0]["value"], 0.0)
        self.assertEqual(grade.grade(sin, traits={"frame": 1})["traits"][0]["value"], 1.0)

    def test_dibujo_oscuro_con_margen_sobre_fondo_liso_no_es_marco(self):
        icono = self.tmp / "icono.png"
        flt = "color=c=0xf2ead8:s=64x64,drawbox=x=14:y=14:w=36:h=36:color=0x202020:t=fill"  # ~30 % of ink
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", flt, "-frames:v", "1", str(icono)], check=True)
        self.assertEqual(grade.grade(icono, traits={"frame": 1})["traits"][0]["value"], 1.0)

    def test_grabado_cerca_y_lejos_de_la_mediana(self):
        rayas, lisa = self.tmp / "rayas.png", self.tmp / "lisa.png"
        stripes_png(rayas)
        color_png(lisa, "gray", "64x64")
        self.assertEqual(grade.grade(rayas, refs=[rayas], traits={"engraving": 1})["score"], 10.0)
        self.assertEqual(grade.grade(lisa, refs=[rayas], traits={"engraving": 1})["score"], 0.0)

    def test_las_referencias_se_miden_una_vez_por_proceso(self):
        img, ref = self.tmp / "a.png", self.tmp / "ref.png"
        color_png(img, "gray")
        color_png(ref, "gray")
        grade._REF_CACHE.clear()
        self.addCleanup(grade._REF_CACHE.clear)
        traits = {"luminance": 1, "engraving": 1}
        with mock.patch.object(grade, "signalstats", wraps=grade.signalstats) as stats:
            for _ in range(3):
                grade.grade(img, refs=[ref], traits=traits)
            self.assertEqual([c.args[0] for c in stats.call_args_list].count(ref), 1)
            color_png(ref, "white", "32x32")  # another file at the same path: measured again
            self.assertEqual(grade.grade(img, refs=[ref], traits={"luminance": 1})["score"], 0.0)
            self.assertEqual([c.args[0] for c in stats.call_args_list].count(ref), 2)
        old = grade.REF_CACHE_MAX
        grade.REF_CACHE_MAX = 1
        self.addCleanup(setattr, grade, "REF_CACHE_MAX", old)
        grade.grade(img, refs=[ref, img], traits=traits)
        self.assertEqual(len(grade._REF_CACHE), 1)

    def test_marco_mas_ancho_que_el_alcance_no_se_ve(self):
        """Deliberate limit of `has_frame`: from the border, a frame wider than `FRAME_REACH` is a margin."""
        ancho = self.tmp / "ancho.png"
        flt = "color=c=black:s=64x64,drawbox=x=20:y=20:w=24:h=24:color=white:t=fill"  # 20 px > 0.15 * 64
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", flt, "-frames:v", "1", str(ancho)], check=True)
        self.assertEqual(grade.grade(ancho, traits={"frame": 1})["traits"][0]["value"], 1.0)
        self.assertIn("FRAME_REACH", grade.has_frame.__doc__)

    def test_imagen_ilegible_es_error_con_codigo(self):
        self.assertEqual(self.code(grade.grade, self.tmp / "no.png", traits={"frame": 1}), "measure.unreadable")

    def test_hex_malo(self):
        img = self.tmp / "gris.png"
        color_png(img, "gray")
        self.assertEqual(self.code(grade.grade, img, palette=["zzz"]), "measure.bad_hex")


@CON_FFMPEG
class CliTests(Base):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_json_de_una_imagen(self):
        img = self.tmp / "rojo.png"
        color_png(img, "red")
        code, out, _ = self.run_cli("grade", str(img), "--palette", "#ff0000", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["traits"][0]["id"], "palette")
        self.assertEqual(data["score"], 10.0)
        self.assertIn("luminance", data["unmeasured"])

    def test_tabla_con_no_medido(self):
        img = self.tmp / "rojo.png"
        color_png(img, "red")
        code, out, _ = self.run_cli("grade", str(img), "--lang", "es")
        self.assertEqual(code, 0)
        self.assertIn("nota sin nota", out)
        self.assertIn("No medido", out)

    def test_aprobadas_y_descartes(self):
        ok, mal = self.tmp / "ok", self.tmp / "mal"
        ok.mkdir()
        mal.mkdir()
        color_png(ok / "a.png", "red")
        color_png(mal / "b.png", "blue")
        (mal / "nota.txt").write_text("no es imagen")
        code, out, _ = self.run_cli("grade", "--palette", "#ff0000", "--approved", str(ok), "--discarded", str(mal),
                                    "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["approved"]["min"], 10.0)
        self.assertEqual(data["discarded"]["median"], 5.0)  # palette 0, frame 1 -> weights 1:1
        self.assertTrue(data["separates"])  # approved 10 >= 7 and discard 5 < 7
        code, out, _ = self.run_cli("grade", "--palette", "#ff0000", "--approved", str(ok), "--discarded", str(mal),
                                    "--lang", "es")
        self.assertIn("separa: sí", out)
        self.assertIn("mínimo 10.0, mediana 10.0", out)

    def test_no_separa(self):
        ok = self.tmp / "ok"
        ok.mkdir()
        color_png(ok / "a.png", "blue")
        _, out, _ = self.run_cli("grade", "--palette", "#ff0000", "--approved", str(ok), "--discarded", str(ok),
                                 "--lang", "es")
        self.assertIn("separa: no", out)

    def test_sin_notas_dice_que_no_hay_datos(self):
        ok = self.tmp / "ok"
        ok.mkdir()
        color_png(ok / "a.png", "blue")
        _, out, _ = self.run_cli("grade", "--approved", str(ok), "--discarded", str(ok), "--lang", "es")
        self.assertIn("separa: sin datos", out)
        self.assertNotIn("separa: no\n", out)

    def test_con_proyecto_calibra_con_su_umbral(self):
        ok, mal = self.tmp / "ok", self.tmp / "mal"
        ok.mkdir()
        mal.mkdir()
        color_png(ok / "a.png", "red")
        color_png(mal / "b.png", "blue")  # nota 5
        with mock.patch.object(grade, "project_inputs", return_value=(["#ff0000"], [], None)), \
                mock.patch("gimg.orders._discard_config", return_value=(False, 4)):
            _, out, _ = self.run_cli("grade", "--project", "p", "--approved", str(ok), "--discarded", str(mal), "--json")
        self.assertFalse(json.loads(out)["separates"])  # 5 no queda por debajo de 4

    def test_sin_nada_que_puntuar(self):
        code, _, err = self.run_cli("grade", "--lang", "en")
        self.assertNotEqual(code, 0)
        self.assertIn("nothing to grade", err)

    def test_carpeta_inexistente(self):
        code, _, err = self.run_cli("grade", "--approved", str(self.tmp / "nada"), "--lang", "en")
        self.assertNotEqual(code, 0)
        self.assertIn("is not a folder", err)


class ProjectInputsTests(Env):
    def family(self, refs=("refs/q311.png",)):
        """`dev` inherits the acceptance (and its references) of `portal`; neither of the two gets a reference file."""
        sheet = dict(PORTAL, acceptance={"traits": {"palette": 1}, "references": list(refs)})
        parent = self.project("portal", sheet)
        child = self.project("dev", {"schemaVersion": 1, "name": "dev", "extends": "portal"})
        return parent, child

    def inputs(self, name="dev"):
        err = io.StringIO()
        with redirect_stderr(err), mock.patch.dict(os.environ, {"GIMG_LANG": "en"}):
            refs = grade.project_inputs(name)[1]
        return refs, err.getvalue()

    def test_without_brand_palette_the_palette_is_none_not_an_error(self):
        self.family()
        with redirect_stderr(io.StringIO()):
            self.assertIsNone(grade.project_inputs("dev")[0])

    def test_inherited_references_resolve_in_the_owner_root(self):
        parent, child = self.family()
        for root in (parent, child):
            (root / "refs").mkdir()
        (parent / "refs" / "q311.png").write_bytes(b"x")
        (child / "refs" / "other.png").write_bytes(b"x")
        self.assertEqual(self.inputs(), ([str(parent / "refs" / "q311.png")], ""))

    def test_a_missing_reference_is_warned_about(self):
        self.family()
        refs, err = self.inputs()
        self.assertEqual(refs, [])
        self.assertIn('reference "refs/q311.png" of the sheet of project "portal" is missing', err)

    def test_hostile_references_are_refused_by_the_guard(self):
        self.family()
        real = brandsheet.resolve("dev")
        for ref, code in (("a\nb.png", "path.control"), ("a\x00.png", "path.nul"), ("/etc/passwd", "path.absolute"),
                          ("~/a.png", "path.tilde"), ("refs/../../a.png", "path.dotdot")):
            hostile = dict(real, acceptance={"references": [ref]})  # past the schema: the guard itself
            with self.subTest(ref=ref), mock.patch.object(brandsheet, "resolve", return_value=hostile):
                with self.assertRaises(GimgError) as cm:
                    self.inputs()
                self.assertEqual(cm.exception.code, code)

    def test_a_symlink_leaving_the_owner_root_is_refused(self):
        parent, child = self.family()
        (child / "fuera.png").write_bytes(b"x")  # inside the child, outside the owner of the reference
        (parent / "refs").mkdir()
        (parent / "refs" / "q311.png").symlink_to(child / "fuera.png")
        with self.assertRaises(GimgError) as cm:
            self.inputs()
        self.assertEqual(cm.exception.code, "path.outside")

    def test_cli_grades_a_project_without_brand_palette(self):
        root = self.project("proj", rel=None)
        path = root / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg.pop("brand", None)
        path.write_text(json.dumps(cfg))
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(grade, "grade", return_value={"image": "x.png", "score": None, "traits": [],
                                                             "unmeasured": ["palette"]}) as graded, \
                redirect_stdout(out), redirect_stderr(err):
            code = cli.main(["grade", "x.png", "--project", "proj", "--lang", "es"])
        self.assertEqual((code, err.getvalue()), (0, ""))
        self.assertIsNone(graded.call_args.args[1])
        self.assertIn("palette: No medido", out.getvalue())


class RefMissingTests(unittest.TestCase):
    def test_missing_reference_is_measure_unreadable(self):
        with self.assertRaises(GimgError) as ctx:
            grade._ref_measure("/nonexistent/gimg-ref.png", "stats")
        self.assertEqual(ctx.exception.code, "measure.unreadable")


if __name__ == "__main__":
    unittest.main()

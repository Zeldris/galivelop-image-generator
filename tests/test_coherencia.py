"""docs/metodo/coherencia.py: lo que flota, se cruza, tapa o está cortado, antes de mirar la imagen."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from gvig import png

DOCS = Path(__file__).resolve().parent.parent / "docs" / "metodo"


def module(name):
    spec = importlib.util.spec_from_file_location(name, DOCS / f"{name}.py")
    found = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(found)
    return found


coherencia, metodo = module("coherencia"), module("metodo")


def stick(name, low, high, x=0, **more):
    """Un palo de una punta (altura sobre el suelo) a la otra, de 2 m si está tendido."""
    flat = max(4 - (high - low) ** 2, 0) ** .5
    points = [[x + flat * t, 10, low + (high - low) * t, 0] for t in (0, .25, .5, .75, 1)]
    return {"name": name, "points": points, **more}


def keys(*pieces, doors=()):
    return [k for k, _ in coherencia.scene({"pieces": list(pieces), "doors": list(doors)})]


class Scene(unittest.TestCase):
    def test_lying_and_planted_are_fine(self):
        self.assertEqual(keys(stick("tendida", 0, .05), stick("clavada", -.3, 1.7)), [])

    def test_floats(self):
        self.assertEqual(keys(stick("lanza", .3, .3)), ["flota:lanza"])

    def test_one_end_in_the_air(self):
        self.assertEqual(keys(stick("lanza", 0, 1)), ["al-aire:lanza"])

    def test_standing_but_barely_planted(self):
        self.assertEqual(keys(stick("lanza", -.02, 1.97)), ["suelta:lanza"])

    def test_declared_support(self):
        leaning = stick("lanza", 0, 1, on=["roca"])
        self.assertEqual(keys(leaning, stick("roca", 0, .05)), [])
        self.assertEqual(keys(leaning), ["apoyo:lanza"])

    def test_a_foot_in_the_air(self):
        tower = {"name": "torre", "points": [[0, 10, 0, 0]], "feet": [[0, 10, 0, 0], [3, 10, 0, -.5]]}
        self.assertEqual(keys(tower), ["pies:torre"])

    def test_in_front_of_a_door_only_when_nearer(self):
        door = {"name": "choza", "box": [100, 100, 140, 150], "distance": 20}
        post = stick("poste", -.3, 1.7, box=[110, 90, 118, 150])
        self.assertEqual(keys(post, doors=[door]), ["puerta:poste"])
        self.assertEqual(keys(post, doors=[{**door, "distance": 5}]), [])

    def test_crossed_in_the_image(self):
        a = stick("lanza", 0, .05, line=[[0, 0], [10, 10]])
        self.assertEqual(keys(a, stick("pica", 0, .05, line=[[0, 10], [10, 0]])), ["cruza:lanza+pica"])
        self.assertEqual(keys(a, stick("pica", 0, .05, line=[[20, 10], [30, 0]])), [])


class Image(unittest.TestCase):
    def seams(self, paint):
        width, height = 64, 48
        rgba = bytearray()
        for y in range(height):
            for x in range(width):
                v = paint(x, y)
                rgba += bytes((v, v, v, 255))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "a.png"
            path.write_bytes(png.rgba_bytes(width, height, bytes(rgba)))
            return [k for k, _ in coherencia.image(path)]

    def test_a_patch_is_seen(self):
        found = self.seams(lambda x, y: 140 if 20 <= x < 44 and 10 <= y < 34 else 100)
        self.assertEqual(found, ["corte:v20,10", "corte:v44,10", "corte:h20,10", "corte:h20,34"])

    def test_horizon_and_slopes_are_not_cuts(self):
        self.assertEqual(self.seams(lambda x, y: 140 if y < 20 else 100), [])
        self.assertEqual(self.seams(lambda x, y: 140 if x > y else 100), [])


class Gate(unittest.TestCase):
    """Sin pasar el filtro, el método ni deja pintar ni deja enseñar."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "e.json").write_text(json.dumps({"pieces": [stick("lanza", .3, .3)]}), encoding="utf-8")

    def lacks(self, **sheet):
        return metodo.incoherent(self.root, {"type": "fondo", **sheet})

    def test_needs_a_scene_or_a_reason(self):
        self.assertIn("falta «scene»", self.lacks()[0])
        self.assertEqual(self.lacks(no_scene="solo cielo"), [])
        self.assertEqual(metodo.incoherent(self.root, {"type": "objeto"}), [])
        self.assertIn("no existe", self.lacks(scene="otra.json")[0])

    def test_blocks_until_fixed_or_accepted(self):
        self.assertIn("lanza: flota", self.lacks(scene="e.json")[0])
        self.assertEqual(self.lacks(scene="e.json", coherence_ok={"flota:lanza": "la sostiene un hilo"}), [])
        self.assertEqual(len(self.lacks(scene="e.json", coherence_ok={"flota:lanza": " "})), 1)

    def test_ready_asks_for_it(self):
        (self.root / "fichas").mkdir()
        for name in ("bases.json", "reglas.json"):
            (self.root / name).write_text("[]", encoding="utf-8")
        found = metodo.missing(self.root, "k", {"category": "fantasia", "type": "fondo", "scene": "e.json"})
        self.assertTrue([x for x in found if x.startswith("incoherencia: lanza: flota")], found)

    def test_show_looks_at_the_picture_too(self):
        picture = self.root / "a.png"
        picture.write_bytes(png.rgba_bytes(48, 48, b"".join(
            bytes((v, v, v, 255)) for y in range(48) for x in range(48) for v in (140 if 10 <= x < 30 < y else 100,))))
        found = metodo.incoherent(self.root, {"type": "fondo", "no_scene": "x"}, str(picture))
        self.assertIn("incoherencia: corte vertical recto en x = 10, de y = 31 a 47 [corte:v10,31]", found)


if __name__ == "__main__":
    unittest.main()

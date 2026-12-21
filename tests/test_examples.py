import copy
import hashlib
import json
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
import unittest
from pathlib import Path
from unittest import mock

import tests  # noqa: F401  (isolates the environment)
from gvig import compose, png, schema as S

ROOT = Path(__file__).resolve().parent.parent


def read(rel):
    with open(ROOT / rel, encoding="utf-8") as fh:
        return json.load(fh)



def og_params(root):
    """The generation params of a project's `og` profile, as its config declares them (any catalog model)."""
    profile = json.loads((root / "galivelop-images.json").read_text(encoding="utf-8"))["profiles"]["og"]
    return {k: profile[k] for k in ("width", "height", "steps", "cfg", "sampler", "model")}

class ExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project_schema = S.load_schema("project-config")
        cls.order_schema = S.load_schema("order")
        cls.machine_schema = S.load_schema("machine-profile")
        cls.project = read("examples/galivelop-images.json")
        cls.order = read("examples/order.json")

    def errs(self, instance, sch):
        return sorted((e.path, e.code) for e in S.validate(instance, sch))

    def order_with(self, **changes):
        order = copy.deepcopy(self.order)
        order.update(changes)
        return order

    def test_examples_valid(self):
        self.assertEqual(S.validate(self.project, self.project_schema), [])
        self.assertEqual(S.validate(self.order, self.order_schema), [])
        steam = read("gvig/machine_profiles/steam-deck.json")
        self.assertEqual(S.validate(steam, self.machine_schema), [])

    def test_order_bad_keys(self):
        for key in ("a/../b", "../x", "/abs", "A", "a//b", "a/"):
            self.assertEqual(self.errs(self.order_with(key=key), self.order_schema),
                             [("/key", "pattern")], key)

    def test_order_key_rejects_trailing_newline(self):
        self.assertEqual(self.errs(self.order_with(key="fauna/x\n"), self.order_schema),
                         [("/key", "pattern")])

    def test_order_profile_rejects_hyphen_and_newline(self):
        for name in ("banner-thumb", "banner\n", "1x", "Banner"):
            self.assertEqual(self.errs(self.order_with(profile=name), self.order_schema),
                             [("/profile", "pattern")], name)

    def test_order_bad_references(self):
        for ref in ("/etc/passwd", "../x.png", "a/../../x.png", "~/x", "a\\b.png",
                    "a\n/../../etc/passwd", "a\x00b", "a\x7f"):
            self.assertEqual(self.errs(self.order_with(references=[ref]), self.order_schema),
                             [("/references/0", "pattern")], repr(ref))
        self.assertEqual(self.errs(self.order_with(references=[""]), self.order_schema),
                         [("/references/0", "minLength"), ("/references/0", "pattern")])

    def test_order_good_reference_with_dots_in_name(self):
        order = self.order_with(references=["refs/a..b.png"])
        self.assertEqual(S.validate(order, self.order_schema), [])

    def test_order_count_zero(self):
        self.assertEqual(self.errs(self.order_with(count=0), self.order_schema),
                         [("/count", "minimum")])

    def test_order_unknown_property(self):
        self.assertEqual(self.errs(self.order_with(extra=1), self.order_schema),
                         [("/extra", "additionalProperties")])

    def test_project_profile_without_width(self):
        proj = copy.deepcopy(self.project)
        del proj["profiles"]["banner"]["width"]
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/profiles/banner", "required")])

    def test_project_unknown_property(self):
        proj = copy.deepcopy(self.project)
        proj["profiles"]["banner"]["colour"] = "red"
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/profiles/banner/colour", "additionalProperties")])

    def test_project_template_without_png(self):
        proj = copy.deepcopy(self.project)
        proj["delivery"]["template"] = "{key}-{profile}.jpg"
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/delivery/template", "pattern")])

    def test_project_template_rules(self):
        bad = ("/etc/x.png", "../{key}-{profile}.png", "fixed.png", "{key}.png",
               "{foo}-{key}-{profile}.png", "~/{key}-{profile}.png", "a/../{key}-{profile}.png",
               "{key}-{profile}.png\n", "{key} {profile}.png", "{key}-{profile}.png/")
        for tpl in bad:
            proj = copy.deepcopy(self.project)
            proj["delivery"]["template"] = tpl
            self.assertEqual(self.errs(proj, self.project_schema),
                             [("/delivery/template", "pattern")], repr(tpl))
        for tpl in ("{key}-{profile}.png", "img/{profile}/{key}.png", "a..b/{key}_{profile}.png"):
            proj = copy.deepcopy(self.project)
            proj["delivery"]["template"] = tpl
            self.assertEqual(S.validate(proj, self.project_schema), [], tpl)

    def test_project_delivery_dir_newline(self):
        proj = copy.deepcopy(self.project)
        proj["delivery"]["dir"] = "a\n/../../etc"
        self.assertEqual(self.errs(proj, self.project_schema), [("/delivery/dir", "pattern")])

    def test_project_hyphenated_profile_name(self):
        proj = copy.deepcopy(self.project)
        proj["profiles"]["banner-thumb"] = proj["profiles"]["banner"]
        proj["profiles"]["banner\n"] = proj["profiles"]["banner"]
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/profiles/banner\n", "propertyNames"),
                          ("/profiles/banner-thumb", "propertyNames")])

    def test_project_min_version_non_ascii_digits(self):
        proj = copy.deepcopy(self.project)
        proj["minVersion"] = "\u0661.\u0660.\u0660"
        self.assertEqual(self.errs(proj, self.project_schema), [("/minVersion", "pattern")])
        proj["minVersion"] = "1.0.0\n"
        self.assertEqual(self.errs(proj, self.project_schema), [("/minVersion", "pattern")])

    def test_order_params_non_finite(self):
        for value in (float("nan"), float("inf")):
            order = self.order_with(params={"cfg": value})
            self.assertEqual(self.errs(order, self.order_schema), [("/params/cfg", "type")])

    def test_whole_float_size_is_valid(self):
        proj = copy.deepcopy(self.project)
        proj["profiles"]["banner"]["width"] = 1280.0
        self.assertEqual(S.validate(proj, self.project_schema), [])
        proj["profiles"]["banner"]["width"] = 1280.5
        self.assertEqual(self.errs(proj, self.project_schema), [("/profiles/banner/width", "type")])

    def test_shared_defs_are_identical_across_schemas(self):
        seen = {}
        for name in ("project-config", "order", "machine-profile", "models", "brand-sheet"):
            for key, definition in S.load_schema(name).get("$defs", {}).items():
                seen.setdefault(key, []).append((name, definition))
        for key in ("name", "profileName", "relativePath", "steps", "cfg", "sampler"):
            self.assertTrue(seen.get(key), key)
        for key, copies in seen.items():
            for name, definition in copies[1:]:
                self.assertEqual(definition, copies[0][1], "%s: %s vs %s" % (key, name, copies[0][0]))

    def test_readme_examples_validate(self):
        for readme in ("README.md", "README.es.md"):
            with open(ROOT / readme, encoding="utf-8") as fh:
                blocks = re.findall(r"```json\n(.*?)```", fh.read(), re.S)
            projects = orders = 0
            for block in blocks:
                data = json.loads(block)
                if "profiles" in data:
                    projects += 1
                    self.assertEqual(S.validate(data, self.project_schema), [], readme)
                if "key" in data:
                    orders += 1
                    self.assertEqual(S.validate(data, self.order_schema), [], readme)
            self.assertGreaterEqual(projects, 1, readme)
            self.assertGreaterEqual(orders, 1, readme)

    def test_project_unsafe_delivery_dir_and_manifest(self):
        proj = copy.deepcopy(self.project)
        proj["delivery"]["dir"] = "../out"
        proj["manifest"] = "/tmp/m.json"
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/delivery/dir", "pattern"), ("/manifest", "pattern")])

    def test_project_bad_profile_name_and_empty_profiles(self):
        proj = copy.deepcopy(self.project)
        proj["profiles"]["Bad_Name"] = proj["profiles"]["banner"]
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/profiles/Bad_Name", "propertyNames")])
        proj["profiles"] = {}
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/profiles", "minProperties")])

    def test_project_bad_min_version_and_size(self):
        proj = copy.deepcopy(self.project)
        proj["minVersion"] = "1.0"
        proj["profiles"]["banner"]["width"] = 63
        proj["profiles"]["banner"]["height"] = 5000
        self.assertEqual(self.errs(proj, self.project_schema),
                         [("/minVersion", "pattern"),
                          ("/profiles/banner/height", "maximum"),
                          ("/profiles/banner/width", "minimum")])

    def test_machine_profile_errors(self):
        steam = read("gvig/machine_profiles/steam-deck.json")
        steam["engine"]["paramsBackend"] = "ram"
        steam["engine"]["maxVram"] = "bad"
        del steam["timeoutS"]
        self.assertEqual(self.errs(steam, self.machine_schema),
                         [("", "required"), ("/engine/maxVram", "pattern"),
                          ("/engine/paramsBackend", "enum")])


PILOT_PROJECTS = ("galivelop-developer", "galivelop-image-generator", "galivelop-voice-generator",
                  "galivelop-workflow", "portal", "tarkor", "toveriai")
R1_SEEDS = (3, 4)
# `portal` se rehízo con la hoja de estilo de marca (examples/portal/README.md): sin perfil `og`, sin r1/r2 ni compose.
OG_PROJECTS = tuple(n for n in PILOT_PROJECTS if n != "portal")


class PilotExampleTests(unittest.TestCase):
    """F2.6: `examples/<proyecto>/` of the seven pilot projects, with the r1 orders that must reproduce
    `ronda.sh r1` (same prompt as `prompts/og.txt`, seeds 3 and 4, 1280x640, 6 steps, the fast model)."""

    @classmethod
    def setUpClass(cls):
        cls.order_schema = S.load_schema("order")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = mock.patch.dict(os.environ, {"GIMG_CONFIG_HOME": tmp.name + "/cfg",
                                           "GIMG_DATA_HOME": tmp.name + "/data"})
        env.start()
        self.addCleanup(env.stop)

    def test_the_seven_pilot_projects_have_a_config(self):
        found = sorted(p.parent.name for p in (ROOT / "examples").glob("*/galivelop-images.json"))
        # galivelop-evaluator (2026-11-28) entra solo con su hoja: sin pedidos r1 ni og que reproducir.
        # galivelop (2026-12-15, web corporativa) entra igual: solo con config y hoja, sus pedidos GV-15 vienen después.
        self.assertEqual(found, sorted(PILOT_PROJECTS + ("galivelop-evaluator", "galivelop")))

    def test_pilot_configs_load_and_fit_the_deck(self):
        from gvig import limits, models, projects
        deck = limits.load_machine("steam-deck")
        known = models.ids()
        for name in PILOT_PROJECTS:
            root = ROOT / "examples" / name
            config = projects.load_config(root)
            self.assertEqual(config["name"], name)
            self.assertEqual(config["delivery"]["dir"], "entrega", name)
            if name in OG_PROJECTS:
                self.assertIn("og", config["profiles"], name)
            for profile, cfg in config["profiles"].items():
                self.assertEqual((cfg["width"] % 64, cfg["height"] % 64), (0, 0), (name, profile))
                try:
                    limits.check({"params": cfg, "references": []}, deck)
                except limits.LimitError as exc:
                    self.fail("%s/%s: %s" % (name, profile, exc))
                self.assertIn(cfg["model"], known, (name, profile))

    def test_r1_orders_reproduce_ronda_r1(self):
        from gvig import orders, projects
        for name in OG_PROJECTS:
            root = ROOT / "examples" / name
            order = read("examples/%s/orders/r1-og.json" % name)
            self.assertEqual(S.validate(order, self.order_schema), [], name)
            prompt = (root / "prompts" / "og.txt").read_text(encoding="utf-8").strip()
            self.assertEqual(order["prompt"], prompt, name)
            projects.add(root)
            orders.submit(name, order)
            specs = orders.attempt_specs(name, order["key"], order["profile"], order["count"])
            self.assertEqual([s["seed"] for s in specs], list(R1_SEEDS), name)
            self.assertEqual({s["prompt"] for s in specs}, {prompt}, name)
            self.assertEqual(specs[0]["params"],
                             og_params(root), name)
            self.assertEqual(specs[0]["references"], [], name)

    def test_r2_orders_use_their_prompt_files_and_seeds(self):
        from gvig import orders, projects
        cases = [(name, "r2-luz", "r2-luz.txt", 3) for name in OG_PROJECTS]
        cases += [(name, "r2-control", "estilo.txt", 7) for name in OG_PROJECTS]
        cases.append(("tarkor", "r2-luz-r1", "r2-luz-r1.txt", 3))
        added = set()
        for name, stem, prompt_file, seed in cases:
            root = ROOT / "examples" / name
            order = read("examples/%s/orders/%s.json" % (name, stem))
            self.assertEqual(S.validate(order, self.order_schema), [], (name, stem))
            self.assertEqual((order["key"], order["profile"], order["count"]),
                             ("estilo/" + stem, "og", 1), (name, stem))
            prompt = (root / "prompts" / prompt_file).read_text(encoding="utf-8").strip()
            self.assertEqual(order["prompt"], prompt, (name, stem))
            if name not in added:
                projects.add(root)
                added.add(name)
            orders.submit(name, order)
            specs = orders.attempt_specs(name, order["key"], order["profile"], order["count"])
            self.assertEqual([s["seed"] for s in specs], [seed], (name, stem))
            self.assertEqual(specs[0]["params"],
                             og_params(root), (name, stem))
            # The second seed of R1 comes from `gvig attempt new --seed 7`, not from count.
            extra = orders.attempt_specs(name, order["key"], order["profile"], 1, seed=7)
            self.assertEqual([s["seed"] for s in extra], [7], (name, stem))

    def test_gitignore_keeps_pilot_deliveries_out_of_git(self):
        lines = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("/examples/*/entrega/", lines)
        self.assertIn("/examples/*/galivelop-images.manifest.json", lines)


COMPOSE_PROJECTS = {  # proyecto -> lockup elegido (docs/marcas/README.md; Tarkor: hoja.md §4-5, E3)
    "tarkor": "tarkor-lockup-v.svg",
    "toveriai": "toveriai-a-lockup.svg",
    "galivelop-image-generator": "galivelop-image-generator-b-lockup.svg",
    "galivelop-workflow": "galivelop-workflow-b-lockup.svg",
}
# r9 redibujó el logo de Galivelop IG; su copia de `examples/` queda congelada con el dibujo medido de las piezas og
# hasta que se vuelvan a medir con el nuevo (pendiente en la bitácora): se fija su huella en vez de exigir la identidad.
REDRAWN_COPY_SHA256 = {"galivelop-image-generator": "3fc7178dff3d93a01e37862d2b65106950a0aae3d5ce177ab10ccad017116187"}
FACTOR_TITULO, FACTOR_SUB = 0.56, 0.5  # los de examples/pilot/componer.py (`ajustar`)


class ComposeExampleTests(unittest.TestCase):
    """F2.10 E4: `compose` del perfil `og` de cinco ejemplos (plantilla, logo y texto dentro de cada uno)."""

    def each(self):
        for name, logo in COMPOSE_PROJECTS.items():
            root = ROOT / "examples" / name
            cfg = read("examples/%s/galivelop-images.json" % name)["profiles"]["og"]
            yield name, logo, root, cfg

    def test_configs_validate_and_declare_compose(self):
        sch = S.load_schema("project-config")
        for name, logo, root, cfg in self.each():
            self.assertEqual(S.validate(read("examples/%s/galivelop-images.json" % name), sch), [], name)
            self.assertEqual((cfg["targetWidth"], cfg["targetHeight"]), (1200, 630), name)
            self.assertEqual(cfg["draft"], {"scale": 0.5, "steps": 4}, name)
            self.assertEqual(cfg["compose"]["template"], "plantillas/og.svg", name)
            self.assertEqual(cfg["compose"]["logo"], "logos/" + logo, name)
            self.assertEqual(cfg["compose"]["fit"], "cover", name)
            if name == "tarkor":  # E3: el wordmark va dentro del lockup; el único texto es el lema (hoja.md §5)
                self.assertEqual(cfg["compose"]["fields"], ["lema"], name)
                continue
            # El titular va en title1, title2 (y title3 si hace falta una tercera línea); luego el subtítulo.
            self.assertEqual(cfg["compose"]["fields"][:2], ["title1", "title2"], name)
            self.assertIn("subtitle", cfg["compose"]["fields"], name)

    def test_logo_copies_are_identical_to_their_originals(self):
        for name, logo, root, cfg in self.each():
            copy_ = (root / "logos" / logo).read_bytes()
            original = (ROOT / "docs" / "marcas" / name / "logos" / logo).read_bytes()
            if name in REDRAWN_COPY_SHA256:
                self.assertEqual(hashlib.sha256(copy_).hexdigest(), REDRAWN_COPY_SHA256[name], name)
                self.assertNotEqual(copy_, original, name)  # avisa cuando se quite la exención
            else:
                self.assertEqual(copy_, original, name)

    def test_frozen_logo_is_what_the_og_social_pieces_use(self):
        pieces = read("examples/galivelop-image-generator/piezas.json")
        logos = [str(v) for v in json.dumps(pieces).split('"') if v.endswith("-b-lockup.svg")]
        self.assertEqual(len(logos), 4)
        for logo in logos:
            self.assertEqual(logo, "examples/galivelop-image-generator/logos/galivelop-image-generator-b-lockup.svg")

    def test_resolve_assets_finds_template_and_logo(self):
        for name, logo, root, cfg in self.each():
            template, found = compose.resolve_assets(root, cfg["compose"])
            self.assertEqual(template, (root / "plantillas" / "og.svg").resolve(), name)
            self.assertEqual(found, (root / "logos" / logo).resolve(), name)

    def test_template_holes_are_the_declared_fields(self):
        for name, logo, root, cfg in self.each():
            source = (root / "plantillas" / "og.svg").read_text(encoding="utf-8")
            holes = set(re.findall(r"\{\{([A-Za-z0-9]+)\}\}", source))
            self.assertEqual(holes, set(cfg["compose"]["fields"]) | {"logo"}, name)

    def test_text_lines_fit_their_column(self):
        for name, logo, root, cfg in self.each():
            svg = ET.parse(root / "plantillas" / "og.svg").getroot()
            _x, _y, col, _h = (int(v) for v in svg.get("data-caja").split(","))
            text = read("examples/%s/textos/og.json" % name)
            self.assertEqual(set(text), set(cfg["compose"]["fields"]), name)
            for el in svg.iter("{http://www.w3.org/2000/svg}text"):
                field = el.get("id").removeprefix(compose.ELEMENT_PREFIX)  # `gvig-<campo>`: editable (F4c)
                factor = FACTOR_TITULO if field.startswith("title") else FACTOR_SUB
                size = float(el.get("font-size"))
                self.assertLessEqual(len(text[field]) * size * factor, col, (name, field, text[field]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("rsvg-convert"), "hacen falta ffmpeg y rsvg-convert")
    def test_each_template_composes_a_synthetic_raw_at_1200x630(self):
        from tests.test_compose import striped_png
        for name, logo, root, cfg in self.each():
            with tempfile.TemporaryDirectory() as tmp:
                raw, out = Path(tmp) / "raw.png", Path(tmp) / "out.png"
                striped_png(raw, 1280, 640)
                compose.render(root, cfg, raw, out, read("examples/%s/textos/og.json" % name), profile="og")
                self.assertEqual(png.size(out), (1200, 630), name)


class TarkorOgE3Tests(unittest.TestCase):
    """`og` de Tarkor en E3 (docs/marcas/tarkor/hoja.md §4-5 y §9): lockup vertical centrado sobre la noche generada,
    emblema al 45 % del alto, lema en Inter hueso debajo; sin velo, sin marco, wordmark nunca como `<text>`."""

    ROOT_T = ROOT / "examples" / "tarkor"
    NS = "{http://www.w3.org/2000/svg}"
    EMBLEMA_ALTO, LOCKUP_ALTO = 902.0, 1336.31  # viewBox de tarkor-lockup-v.svg (gvig brand lockup)

    def setUp(self):
        self.cfg = read("examples/tarkor/galivelop-images.json")["profiles"]["og"]["compose"]
        self.source = (self.ROOT_T / "plantillas" / "og.svg").read_text(encoding="utf-8")
        self.svg = ET.fromstring(self.source)

    def test_compose_uses_the_vertical_lockup_and_the_brand_fonts(self):
        self.assertEqual(self.cfg["logo"], "logos/tarkor-lockup-v.svg")
        self.assertEqual(self.cfg["fonts"], ["Cinzel", "Inter"])
        self.assertEqual(self.cfg["fields"], ["lema"])
        self.assertEqual(read("examples/tarkor/textos/og.json"), {"lema": "El mundo sigue aunque tú te detengas."})

    def test_template_has_no_veil_frame_or_old_palette(self):
        for forbidden in ("url(#velo)", "<rect", "linearGradient", "#E0703A", "Metamorphous", "Almendra"):
            self.assertNotIn(forbidden, self.source, forbidden)
        self.assertEqual(self.svg.get("viewBox"), "0 0 1200 630")
        texts = list(self.svg.iter(self.NS + "text"))
        self.assertEqual([t.get("id") for t in texts], ["gvig-lema"])
        self.assertNotIn("Tarkor", "".join(t.text or "" for t in texts))  # el wordmark va en el lockup

    def test_lockup_is_centred_with_the_emblem_at_45_percent(self):
        (image,) = list(self.svg.iter(self.NS + "image"))
        self.assertEqual(image.get("id"), "gvig-logo")
        self.assertEqual(image.get("href"), "{{logo}}")
        x, y, w, h = (float(image.get(k)) for k in ("x", "y", "width", "height"))
        self.assertEqual(x + w / 2, 600)
        self.assertAlmostEqual(w / h, 1446.4 / self.LOCKUP_ALTO, places=1)
        self.assertAlmostEqual(h * self.EMBLEMA_ALTO / self.LOCKUP_ALTO / 630, 0.45, delta=0.01)
        t = h * (self.LOCKUP_ALTO - 1128) / self.LOCKUP_ALTO  # altura de la T del wordmark = margen libre
        self.assertAlmostEqual(y, t, delta=8)

    def test_lema_is_one_line_of_inter_bone_below_the_lockup(self):
        (image,) = list(self.svg.iter(self.NS + "image"))
        (lema,) = list(self.svg.iter(self.NS + "text"))
        self.assertEqual(lema.text, "{{lema}}")
        self.assertEqual(lema.get("text-anchor"), "middle")
        self.assertEqual(float(lema.get("x")), 600)
        self.assertGreater(float(lema.get("y")), float(image.get("y")) + float(image.get("height")))
        self.assertTrue(lema.get("font-family").startswith("Inter"))
        self.assertEqual(lema.get("font-weight"), "400")
        self.assertEqual(lema.get("fill"), "#f1e4d0")
        self.assertEqual(lema.get("fill-opacity"), "0.82")
        self.assertEqual(lema.get("data-gvig-color"), "#f1e4d0")

    def test_lockups_carry_the_gold_instead_of_currentcolor(self):
        # Embebido por `<image>` (data URI), `currentColor` sale negro: el oro va dentro del SVG (hoja §4, wordmark en oro).
        for name in ("tarkor-lockup-v.svg", "tarkor-lockup-h.svg"):
            for folder in (self.ROOT_T / "logos", ROOT / "docs" / "marcas" / "tarkor" / "logos"):
                source = (folder / name).read_text(encoding="utf-8")
                self.assertNotIn("currentColor", source, folder / name)
                self.assertIn('fill="#b8862b"', source, folder / name)

    def test_piezas_follow_the_sheet(self):
        data = read("examples/tarkor/piezas.json")
        self.assertEqual((data["fuente"], data["fuente_texto"]), ("Cinzel", "Inter"))
        por_id = {p["id"]: p for p in data["piezas"]}
        self.assertEqual(set(por_id), {"og", "cabecera", "avatar"})
        og = por_id["og"]
        self.assertEqual(og["logo"], "examples/tarkor/logos/tarkor-lockup-v.svg")
        self.assertEqual(og["titulo"], "El mundo sigue aunque tú te detengas.")
        self.assertEqual(por_id["cabecera"]["logo"], "examples/tarkor/logos/tarkor-lockup-h.svg")
        self.assertEqual(por_id["avatar"]["logo"], "examples/tarkor/logos/tarkor-emblema.svg")
        self.assertIsNone(por_id["avatar"]["fondo"])
        for p in data["piezas"]:
            if p["fondo"] is not None:
                self.assertTrue(p["velo"].endswith(":0"), p["id"])  # sin velo (hoja §9)
                self.assertEqual(p["color_texto"], "#f1e4d0", p["id"])
            self.assertTrue((ROOT / p["logo"]).is_file(), p["logo"])


class ChannelProfileTests(unittest.TestCase):
    """The profiles the brand sheets asked for (hojas-repos gaps): each one delivers the size of its channel."""

    WANTED = {
        "tarkor": {"lateral": (704, 1344), "linkedin": (1584, 396), "discord": (960, 540), "panorama": (1600, 900)},
        "toveriai": {"icon": (512, 512)},
    }

    def test_delivered_sizes(self):
        for project, wanted in self.WANTED.items():
            profiles = read("examples/%s/galivelop-images.json" % project)["profiles"]
            for name, size in wanted.items():
                with self.subTest(project=project, profile=name):
                    cfg = profiles[name]
                    self.assertEqual(compose.target_size(cfg), size)
                    self.assertEqual((cfg["width"] % 64, cfg["height"] % 64), (0, 0))
                    self.assertLessEqual(cfg["width"] * cfg["height"], 1048576)
                    gen, out = cfg["width"] / cfg["height"], size[0] / size[1]
                    self.assertLess(abs(gen - out) / out, 0.05, "the crop to the target loses over 5 %")


if __name__ == "__main__":
    unittest.main()


class MapPieceProfileTests(unittest.TestCase):
    """Plan F2.8 punto 8c: the map's `cartela` (1024x512) and `banda` (1024x256), both generated at their delivered size."""

    def test_cartela_and_banda(self):
        profiles = read("examples/tarkor/galivelop-images.json")["profiles"]
        for name, size in {"cartela": (1024, 512), "banda": (1024, 256)}.items():
            with self.subTest(profile=name):
                cfg = profiles[name]
                self.assertEqual((cfg["width"], cfg["height"]), size)
                self.assertEqual(compose.target_size(cfg), size)
                self.assertLessEqual(cfg["width"] * cfg["height"], 1048576)
                self.assertEqual((cfg["cfg"], cfg["sampler"]), (1.0, "euler"))

"""F4a: checks on the web interface in gvig/ui without a browser (CSP rules, imports, texts, API routes, contrast)."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from gvig import brand, brandshop, matte, server
from tests.test_server import ServerBase

UI = Path(server.UI_DIR)
LOCALES = Path(server.LOCALES_DIR)
JS = sorted(UI.rglob("*.js"))
HTML = sorted(UI.rglob("*.html"))
CSS = sorted(UI.rglob("*.css"))


def read(path):
    return path.read_text(encoding="utf-8")


def rel(path):
    return str(path.relative_to(UI))


class Csp(unittest.TestCase):
    def test_there_are_files(self):
        self.assertGreater(len(JS), 15)
        self.assertTrue(HTML)

    def test_html_has_no_inline_script_style_or_handlers(self):
        for path in HTML:
            text = read(path)
            for tag in re.findall(r"<script\b[^>]*>", text, re.I):
                self.assertRegex(tag, r"\bsrc=", rel(path) + ": inline <script>")
            self.assertNotRegex(text, r"(?i)<script\b[^>]*>\s*\S[^<]*</script>", rel(path))
            self.assertNotRegex(text, r"(?i)<style\b", rel(path))
            self.assertNotRegex(text, r"(?i)<[^>]+\sstyle\s*=", rel(path) + ": style attribute")
            self.assertNotRegex(text, r"(?i)<[^>]+\son[a-z]+\s*=", rel(path) + ": on* attribute")

    def test_js_has_no_html_injection_or_eval(self):
        banned = re.compile(r"\.(innerHTML|outerHTML)\b|insertAdjacentHTML|\beval\s*\(|new\s+Function\b|document\.write\b"
                            r"|setAttribute\(\s*['\"](style|on\w+)['\"]")
        for path in JS:
            code = re.sub(r"/\*.*?\*/|//[^\n]*", "", read(path), flags=re.S)
            self.assertIsNone(banned.search(code), rel(path))

    def test_no_else_after_a_loop_body_without_braces(self):
        # `else if (a) for (…) if (b) x; else …` ties the else to the inner if: in dom.js#h() that dropped every
        # attribute after `aria` (no href, no onclick) and nothing could be clicked.
        dangling = re.compile(r"\b(for|while)\s*\([^\n{]*\)\s*if\s*\([^\n{]*;[ \t]*\n\s*else\b")
        for path in JS:
            code = re.sub(r"/\*.*?\*/|//[^\n]*", "", read(path), flags=re.S)
            self.assertIsNone(dangling.search(code), rel(path))

    def test_css_has_no_external_urls(self):
        for path in CSS:
            for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", read(path)):
                self.assertTrue(url.startswith(("/ui/", "data:")), "%s: %s" % (rel(path), url))

    def test_balanced_brackets(self):
        # no JS engine here: a cheap check of (), [] and {} outside strings, comments and template text
        for path in JS:
            self.assertEqual(_unbalanced(read(path)), None, rel(path))


def _unbalanced(src):
    stack, i, n = [], 0, len(src)
    pairs = {")": "(", "]": "[", "}": "{"}
    tmpl = []  # brace depth at which each open template literal resumes
    while i < n:
        c = src[i]
        if c == "/" and src[i:i + 2] == "//":
            i = src.find("\n", i)
            i = n if i < 0 else i
        elif c == "/" and src[i:i + 2] == "/*":
            i = src.find("*/", i) + 2
        elif c in "'\"":
            j = i + 1
            while src[j] != c:
                j += 2 if src[j] == "\\" else 1
            i = j + 1
        elif c == "`":
            i = _template(src, i + 1, stack, tmpl)
        elif c in "([{":
            stack.append(c)
            i += 1
        elif c in ")]}":
            if not stack or stack.pop() != pairs[c]:
                return "unbalanced %r near offset %d" % (c, i)
            i += 1
        elif c == "/" and _regex_start(src, i):
            j = i + 1
            while src[j] != "/" or src[j - 1] == "\\" and src[j - 2] != "\\":
                j += 1
                if src[j] == "[":
                    j = src.find("]", j)
            i = j + 1
        else:
            i += 1
    return None if not stack else "unclosed %s" % "".join(stack)


def _template(src, i, stack, tmpl):
    """Skip a template literal starting after its backtick; recursive for ${...}. Returns the index after it."""
    n = len(src)
    while i < n:
        c = src[i]
        if c == "\\":
            i += 2
        elif c == "`":
            return i + 1
        elif src[i:i + 2] == "${":
            depth, i = 1, i + 2
            start = i
            while depth:
                d = src[i]
                if d == "`":
                    i = _template(src, i + 1, stack, tmpl)
                    continue
                if d in "'\"":
                    j = i + 1
                    while src[j] != d:
                        j += 2 if src[j] == "\\" else 1
                    i = j
                elif d == "{":
                    depth += 1
                elif d == "}":
                    depth -= 1
                i += 1
            err = _unbalanced(src[start:i - 1])
            if err:
                raise AssertionError("in template: " + err)
        else:
            i += 1
    raise AssertionError("unterminated template")


def _regex_start(src, i):
    j = i - 1
    while j >= 0 and src[j] in " \t":
        j -= 1
    return j < 0 or src[j] in "(,=:[!&|?{};+-*%<>~^" or src[max(0, j - 5):j + 1] in ("return",)


IMPORT = re.compile(r"import\s*(?:([\w$*{},\s]+?)\s*from\s*)?['\"]([^'\"]+)['\"]")
EXPORT = re.compile(r"export\s+(?:async\s+)?(?:function\*?|const|let|var|class)\s+([\w$]+)")
EXPORT_LIST = re.compile(r"export\s*\{([^}]*)\}")


def exports_of(path):
    text = read(path)
    names = set(EXPORT.findall(text))
    for group in EXPORT_LIST.findall(text):
        names.update(p.split(" as ")[-1].strip() for p in group.split(",") if p.strip())
    if re.search(r"export\s+default\b", text):
        names.add("default")
    return names


class ReviewFixes(unittest.TestCase):
    """Arreglos de la revisión de F4a (docs/records/revision-F4a-2026-11-05.md), comprobados en estático."""

    def js(self, name):
        return read(UI / "js" / name)

    def test_chosen_filter_sends_true_false_and_mock_rejects_1_0(self):
        text = self.js("components/project-view.js")
        self.assertNotRegex(text, r"chosen:[^\n]*\b[01]\b")
        self.assertIn("'true'", text)
        self.assertIn("'false'", text)
        mock = read(UI / "mock" / "api-mock.js")
        self.assertIn("api.bad_param", mock)

    def test_gallery_is_not_a_live_region_and_is_reconciled_by_key(self):
        text = self.js("components/order-view.js")
        self.assertNotRegex(text, r"live:\s*'polite'")
        self.assertIn("cardsByKey", text)

    def test_panel_signature_leaves_out_chosen_and_text(self):
        text = self.js("components/order-view.js")
        sig = re.search(r"const sig = JSON\.stringify\(\[([^\]]*)\]\)", text).group(1)
        self.assertNotIn("chosen", sig)
        self.assertNotIn("text", sig)
        self.assertIn("setChosen", self.js("components/text-panel.js"))

    def test_measure_requests_are_not_duplicated(self):
        self.assertIn("inflight", self.js("components/measure-chip.js"))

    def test_skip_link_is_handled_by_a_listener(self):
        self.assertIn("a.skip", self.js("app.js"))
        self.assertIn("preventDefault", self.js("app.js"))
        self.assertRegex(read(UI / "index.html"), r'<main id="main"[^>]*tabindex="-1"')

    def test_queue_bar_repaints_only_on_change_and_keeps_focus(self):
        text = self.js("components/queue-bar.js")
        self.assertIn("lastSig", text)
        self.assertIn("data-fid", text)

    def test_one_key_shortcuts_can_be_turned_off(self):
        self.assertIn("oneKeyEnabled", self.js("components/shortcuts.js"))
        self.assertIn("oneKeyEnabled", self.js("components/order-view.js"))
        for lang in ("es", "en"):
            d = json.loads(read(LOCALES / (lang + ".json")))
            self.assertIn("ui.shortcuts.oneKey", d)

    def test_order_view_checks_host_after_loading(self):
        self.assertIn("host.isConnected", self.js("components/order-view.js"))

    def test_template_selector_is_labelled_and_used_by_card_panel_and_measure(self):
        slots = read(UI / "js" / "components" / "slots.js")
        self.assertRegex(slots, r"h\('label', \{ for: `template-")
        self.assertIn("composeError.templateId", slots)
        self.assertIn("list.length < 2", slots)
        self.assertIn("templateSlot(ctx, attempt)", read(UI / "js" / "components" / "attempt-card.js"))
        # la tarjeta y la comparación comparten `measureSlot`, que es quien llama a `measureFor`
        self.assertIn("measureFor(ctx,", read(UI / "js" / "components" / "attempt-card.js"))
        for name in ("attempt-card.js", "compare-view.js"):
            self.assertIn("measureSlot(ctx,", read(UI / "js" / "components" / name))
        self.assertIn("s.template = template.value", read(UI / "js" / "components" / "retouch-panel.js"))
        self.assertIn("api.templates(project, profile)", read(UI / "js" / "components" / "order-view.js"))
        self.assertNotIn("templateSoon", "".join(read(f) for f in JS))

    def test_image_version_does_not_depend_on_compose_at(self):
        comp = UI / "js" / "components"
        for name in ("attempt-card.js", "compare-view.js", "measure-chip.js"):
            text = read(comp / name)
            self.assertIn("imageVersion(", text, name)
        self.assertNotIn("compose.at", read(comp / "measure-chip.js"))
        self.assertNotRegex(read(UI / "mock" / "api-mock.js"), r"compose[^\n]*\bat:")

    def test_attempt_prompt_loses_the_profile_style_before_resending(self):
        comp = UI / "js" / "components"
        self.assertIn("export function stripStyle", read(comp / "attempt-util.js"))
        for name in ("retouch-panel.js", "order-view.js"):
            self.assertIn("stripStyle(", read(comp / name), name)

    def test_text_panel_paints_the_fields_of_every_template(self):
        self.assertIn("ctx.templates", read(UI / "js" / "components" / "text-panel.js"))

    def test_measure_does_not_send_a_zone_without_colour(self):
        self.assertIn("textColor ? zoneParam", read(UI / "js" / "components" / "slots.js"))
        self.assertIn("ctx.zone && ctx.textColor", read(UI / "js" / "components" / "measure-chip.js"))

    def test_the_measured_zone_is_the_one_of_the_template_of_each_attempt(self):
        slots = read(UI / "js" / "components" / "slots.js")
        self.assertIn("zoneParam(tpl ? tpl.zone : ctx.measure.zone)", slots)  # the profile's zone is only the fallback
        self.assertIn("const { tpl } = templateOf(ctx, attempt)", slots[slots.index("export function measureFor"):])
        for name in ("attempt-card.js", "compare-view.js"):
            self.assertNotIn("ctx.measure.zone", read(UI / "js" / "components" / name), name)

    def test_failed_compose_reloads_the_order_and_select_keeps_focus(self):
        text = self.js("components/order-view.js")
        self.assertIn("finally", text)
        self.assertNotIn("'button, a, input, summary'", text)

    def test_retry_resends_the_model_of_the_entry_when_it_is_not_the_profile_one(self):
        text = self.js("components/order-view.js")
        retry = text[text.index("retry: guard("):text.index("cancel: guard(")]
        self.assertRegex(retry, r"e\.params\.model !== profileCfg\.model\s*\?\s*\{ model: e\.params\.model \}")
        # recreate and vary go through the retouch panel, which loads the model of the attempt into its selector and sends it
        panel = self.js("components/retouch-panel.js")
        self.assertIn("modelSel.value = opt && p.model !== model ? p.model : ''", panel)
        self.assertIn("s.model = modelSel.value", panel)

    def test_estimate_is_per_entry(self):
        text = self.js("components/order-view.js")
        self.assertNotIn("estimateMs / Math.max", text)
        self.assertIn("res.estimateMs * n", text)


class Imports(unittest.TestCase):
    def resolve(self, path, spec):
        if spec.startswith("/ui/"):
            return UI / spec[4:]
        self.assertTrue(spec.startswith("."), "%s: bare import %s" % (rel(path), spec))
        return (path.parent / spec).resolve()

    def test_relative_imports_resolve_and_export_what_is_imported(self):
        checked = 0
        for path in JS:
            for names, spec in IMPORT.findall(read(path)):
                target = self.resolve(path, spec)
                self.assertTrue(target.is_file(), "%s imports %s" % (rel(path), spec))
                if not names or names.strip().startswith("*"):
                    continue
                inner = re.search(r"\{([^}]*)\}", names)
                wanted = [p.split(" as ")[0].strip() for p in inner.group(1).split(",") if p.strip()] if inner else []
                if re.match(r"\s*[\w$]+\s*(,|$)", names):
                    wanted.append("default")
                for name in wanted:
                    self.assertIn(name, exports_of(target), "%s imports %s from %s" % (rel(path), name, spec))
                    checked += 1
        self.assertGreater(checked, 40)

    def test_dynamic_imports_resolve(self):
        for path in JS:
            for spec in re.findall(r"import\(\s*['\"]([^'\"]+)['\"]\s*\)", read(path)):
                self.assertTrue(self.resolve(path, spec).is_file(), "%s: %s" % (rel(path), spec))

    def test_html_assets_exist(self):
        for path in HTML:
            for spec in re.findall(r"""(?:src|href)=["'](/ui/[^"']+)""", read(path)):
                self.assertTrue((UI / spec[4:]).is_file(), spec)


KEY = re.compile(r"""['"`](ui\.[\w.]*[\w$]|ui\.[\w.]*\$\{)""")


class Texts(unittest.TestCase):
    def setUp(self):
        self.locales = {lang: json.loads(read(LOCALES / (lang + ".json"))) for lang in ("es", "en")}
        self.es = {k for k in self.locales["es"] if k.startswith("ui.")}
        self.used, self.prefixes = set(), set()
        for path in JS + HTML:
            text = read(path)
            for m in re.finditer(r"""(?:['"`]|=")(ui\.[\w.]*)(\$\{)?""", text):
                key = m.group(1)
                if m.group(2) or key.endswith("."):  # ui.state.${x} or 'ui.state.' + x: a family of keys
                    self.prefixes.add(key if key.endswith(".") else key.rsplit(".", 1)[0] + ".")
                elif "." in key:
                    self.used.add(key)

    def test_every_key_used_exists_in_both_languages(self):
        self.assertGreater(len(self.used), 100)
        for prefix in self.prefixes:
            self.assertTrue(any(k.startswith(prefix) for k in self.es), prefix)
        for lang, dictionary in self.locales.items():
            missing = sorted(k for k in self.used if k not in dictionary)
            self.assertEqual(missing, [], lang)

    def test_same_ui_keys_in_both_languages(self):
        self.assertEqual(self.es, {k for k in self.locales["en"] if k.startswith("ui.")})

    def test_no_unused_ui_keys(self):
        unused = sorted(k for k in self.es if k not in self.used and not any(k.startswith(p) for p in self.prefixes))
        self.assertEqual(unused, [])

    def test_placeholders_match(self):
        for key in self.es:
            self.assertEqual(set(re.findall(r"\{(\w+)\}", self.locales["es"][key])),
                             set(re.findall(r"\{(\w+)\}", self.locales["en"][key])), key)


class BrandModeSwitch(unittest.TestCase):
    """0.8.0 paso 5a: conmutador Marca/Libre, constructor del prompt montado y comprobación en vivo, comprobados en estático."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_the_check_list_is_shared_and_failures_link_to_their_field(self):
        shared = self.comp("check-list.js")
        self.assertIn("export function checkList(checks, { onField = null } = {})", shared)
        self.assertIn("onField(field)", shared)
        self.assertIn("FIELD_OF", shared)
        prompt = self.comp("brand-prompt.js")
        self.assertIn("import { checkList } from './check-list.js'", prompt)
        self.assertNotIn("function checkList", prompt)
        self.assertIn("import { checkList } from './check-list.js'", self.comp("new-order.js"))

    def test_the_new_order_imports_the_builder_and_defaults_by_sheet(self):
        panel = self.comp("new-order.js")
        self.assertIn("import { promptBuilder } from './brand-prompt.js'", panel)
        self.assertIn("let mode = brandReason ? 'free' : 'brand'", panel)
        for needle in ("!sheet.present", "!sheet.valid", "!pieceTypes.length", "disabled: value === 'brand' && Boolean(brandReason)", "no-mode-why", "e.code === 'brand.blocked'"):
            self.assertIn(needle, panel)

    def test_a_brand_body_sends_mode_piece_and_subject_but_never_the_prompt(self):
        body = self.comp("new-order.js")
        body = body[body.index("function buildBody"):body.index("function setMode")]
        brand = body[body.index("if (mode === 'brand')"):body.index("} else {")]
        for needle in ("mode: 'brand'", "piece: s.piece", "subject: s.subject", "body.cleanZone = s.cleanZone"):
            self.assertIn(needle, brand)
        self.assertNotIn("prompt:", brand)
        self.assertNotIn("profile:", brand)  # the piece decides the profile
        self.assertIn("prompt: prompt.value.trim()", body[body.index("} else {"):])  # free mode as before
        self.assertIn("if (s.status !== 'ready')", body)  # in brand nothing is queued without a check

    def test_the_live_check_debounces_and_drops_old_answers(self):
        prompt = self.comp("brand-prompt.js")
        self.assertIn("DEBOUNCE_MS = 300", prompt)
        self.assertIn("setTimeout(run, DEBOUNCE_MS)", prompt)
        run = prompt[prompt.index("async function run()"):prompt.index("function schedule()")]
        self.assertIn("const mine = ++seq", run)
        self.assertEqual(run.count("if (mine !== seq) return"), 2)  # after the answer and after the failure
        self.assertLess(run.index("await api.brandPrompt"), run.index("if (mine !== seq) return"))
        self.assertIn("seq += 1", prompt[prompt.index("function schedule()"):])  # a key press invalidates what is in flight
        for state in ("'empty'", "'loading'", "'blocked'", "'error'", "'ready'"):
            self.assertIn(state, prompt)
        for needle in ("aria: { live: 'polite'", "role: 'status'", "ui.prompt.retry", "ui.prompt.known", "ui.prompt.copy", "h('details'"):
            self.assertIn(needle, prompt)

    def test_the_subject_tab_keeps_its_two_cards(self):
        prompt = self.comp("brand-prompt.js")
        for needle in ("export async function brandPrompt(host, project, pieceTypes)", "mountButton: true", "api.brandLint(project, body)", "data: { card: 'lint' }"):
            self.assertIn(needle, prompt)

    def test_the_retouch_panel_sends_subject_and_zone_in_a_brand_order(self):
        panel = self.comp("retouch-panel.js")
        self.assertIn("order.mode === 'brand'", panel)
        spec = panel[panel.index("const spec = "):panel.index("const another")]
        brand = spec[spec.index("if (builder) {"):spec.index("} else {")]
        self.assertIn("s.subject = b.subject", brand)
        self.assertIn("s.cleanZone = b.cleanZone", brand)
        self.assertNotIn("s.prompt", brand)
        self.assertIn("s.prompt = text", spec[spec.index("} else {"):])
        self.assertIn("mode: 'free', prompt: built", panel)  # «Pasar a imagen libre»: the documented way (api.md)
        self.assertIn("sendable.push(another, batch)", panel)

    def test_the_new_texts_exist_in_both_languages_with_the_same_placeholders(self):
        keys = ("ui.check.goTo", "ui.prompt.cantQueue", "ui.prompt.known", "ui.prompt.retry", "ui.newOrder.modeBrand", "ui.newOrder.modeFree",
                "ui.newOrder.noSheet", "ui.newOrder.sheetInvalid", "ui.newOrder.toFree", "ui.retouch.toFree", "ui.retouch.toFreeConfirm")
        es, en = (json.loads(read(LOCALES / (lang + ".json"))) for lang in ("es", "en"))
        for key in keys:
            self.assertIn(key, es)
            self.assertIn(key, en)
            self.assertEqual(set(re.findall(r"\{(\w+)\}", es[key])), set(re.findall(r"\{(\w+)\}", en[key])), key)


class ApiRoutes(unittest.TestCase):
    def setUp(self):
        self.text = read(UI / "js" / "api.js")

    def patterns(self):
        """name -> route pattern of every entry of `paths` in api.js (query strings dropped)."""
        body = self.text[self.text.index("export const paths"):self.text.index("/* ---- llamadas con nombre")]
        entries = {}
        for m in re.finditer(r"^  (\w+): (.*?)(?=^  \w+: |^\};)", body, re.S | re.M):
            entries[m.group(1)] = m.group(2)
        out = {}

        def build(name):
            if name in out:
                return out[name]
            strings = [x for pair in re.findall(r"`([^`]*)`|'([^']*)'", entries[name]) for x in pair if x]
            template = next(x for x in strings if x.startswith(("/api", "${paths.")))
            template = re.sub(r"\$\{paths\.(\w+)\([^)]*\)\}", lambda mm: build(mm.group(1)), template)
            template = re.sub(r"\$\{[^}]*\}", "{}", template)
            template = re.sub(r"(?<=[^/])\{\}.*$", "", template).split("?")[0]
            out[name] = template
            return template

        for name in entries:
            build(name)
        return out

    def methods(self):
        found = re.findall(r"^  \w+: .*?=> (get|post|put)\(paths\.(\w+)", self.text, re.M)
        return {name: method.upper() for method, name in found}

    def test_every_path_matches_a_registered_route_with_its_method(self):
        routes = {(r.method, tuple("{}" if p.startswith("{") else p for p in r.parts)) for r in server.ROUTES}
        patterns = self.patterns()
        self.assertGreater(len(patterns), 15)
        methods = self.methods()
        used = set(methods) | {n for f in JS if f.name != "api.js" for n in re.findall(r"\bpaths\.(\w+)\(", read(f))}
        self.assertIn("image", used)
        for name, pattern in patterns.items():
            if name not in used:  # helper that only builds other paths (`attempt`)
                continue
            parts = tuple("{}" if p == "{}" else p for p in pattern.strip("/").split("/"))
            method = methods.get(name, "GET")  # paths used as <img src>, text or SVG are GET
            self.assertIn((method, parts), routes, "paths.%s -> %s %s" % (name, method, pattern))

    def test_every_named_call_uses_an_existing_path(self):
        patterns = self.patterns()
        for _method, name in re.findall(r"=> (get|post|put)\(paths\.(\w+)", self.text):
            self.assertIn(name, patterns)
        for path in JS:
            for name in re.findall(r"\bpaths\.(\w+)\(", read(path)):
                self.assertIn(name, patterns, rel(path))


class CropEditor(unittest.TestCase):
    """FM 0.6.0: el editor de recorte, comprobado en estático (el recorrido de verdad está en test_ui_browser.py)."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_the_card_offers_crop_in_more_actions_and_marks_derived_attempts(self):
        card = self.comp("attempt-card.js")
        self.assertIn("openCropEditor(ctx, attempt, cropBtn)", card)
        self.assertIn("ui.attempt.cropOf", card)
        self.assertIn("a.derivedFrom", card)
        self.assertLess(card.index("const more = h('details'"), card.index("cropBtn,"))

    def test_the_call_matches_the_endpoint(self):
        api = read(UI / "js" / "api.js")
        self.assertIn("/crop`", api)
        self.assertIn("post(paths.crop(", api)
        order = self.comp("order-view.js")
        self.assertIn("api.crop(project, from ? from.profile : profile, from ? from.key : key, a.id, body)", order)
        self.assertIn("profiles: cfg.profiles", order)

    def test_the_editor_asks_the_raw_image_and_sends_the_api_shape(self):
        crop = self.comp("crop-editor.js")
        self.assertIn("raw: true", crop)
        self.assertIn("{ box: toBox(box), lockRatio: locked", crop)
        self.assertIn("api.heavy_busy", crop)
        self.assertIn("RATIO_TOLERANCE = 0.01", crop)
        self.assertIn("ENLARGE_WARN = 2", crop)
        self.assertIn("getContext('2d')", crop)
        self.assertIn("ctx.profileCfg", crop)
        self.assertIn("cfg.compose", crop)
        self.assertIn("saveLocked", crop)
        for needle in ("showModal()", "trapDialog(dlg, { opener", "startBoxDrag(ev", "boxKey(ev"):
            self.assertIn(needle, crop)

    def test_repeat_takes_the_origin_batch_and_goes_to_the_viewed_order(self):
        crop = self.comp("crop-editor.js")
        self.assertIn("!a.derivedFrom && a.id !== df.attempt", crop)
        self.assertIn("api.order(ctx.project, df.profile, df.key)", crop)
        self.assertIn("to: { profile: ctx.profile, key: ctx.key }", crop)

    def test_the_crop_stage_leaves_room_for_the_44_px_handles(self):
        css = read(UI / "css" / "components.css")
        self.assertRegex(css, r"\.crop-stage \{[^}]*padding: 22px")
        self.assertIn("crop-inner", self.comp("crop-editor.js"))

    def test_the_ratio_tolerance_is_the_one_of_the_server(self):
        from gvig import crop as server_crop
        self.assertEqual(server_crop.RATIO_TOLERANCE, 0.01)

    def test_touch_handles_are_44_px(self):
        css = read(UI / "css" / "components.css")
        self.assertRegex(css, r"\.crop-handle \{[^}]*width: 44px; height: 44px")

    def test_the_mock_serves_the_crop_endpoint(self):
        self.assertIn("r7 === 'crop'", read(UI / "mock" / "api-mock.js"))


class NextStepStrip(unittest.TestCase):
    """0.10.0 §2.7: the strip of steps, checked statically (the real walk is in test_ui_browser.py)."""

    def test_the_order_header_mounts_the_strip_and_repaints_it_with_the_steps(self):
        view = read(UI / "js" / "components" / "order-view.js")
        self.assertIn("isBrand(order) ? nextStepStrip(ctx, goStep) : null", view)
        self.assertIn("order.steps]), () => [", view)

    def test_the_mock_serves_the_steps_of_a_brand_order(self):
        mock = read(UI / "mock" / "api-mock.js")
        self.assertIn("return ok({ ...order, piece: piece.id, steps, delivery: deliveryOf(r1, order) });", mock)
        self.assertIn("`steps.after_${after}`", mock)


class LayoutEditor(unittest.TestCase):
    """F4c.3: el editor de elementos, comprobado en estático (no hay navegador: el recorrido es de la persona)."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_the_applied_layout_falls_back_to_the_one_of_the_compose_error(self):
        self.assertIn("(attempt.composeError || attempt.compose || {}).layout", self.comp("layout-editor.js"))
        self.assertNotIn("attempt.compose && attempt.compose.layout", self.comp("layout-editor.js"))

    def test_the_slot_opens_the_editor_only_with_elements_and_a_composed_attempt(self):
        slots = self.comp("slots.js")
        self.assertIn("editorSlot(ctx, attempt)", self.comp("attempt-card.js"))
        self.assertIn("openLayoutEditor(ctx, attempt, tpl, button)", slots)
        self.assertRegex(slots, r"!\(tpl\.elements \|\| \[\]\)\.length|!tpl\.elements")
        self.assertIn("!attempt.compose || attempt.composeError", slots)
        self.assertNotIn("editSoon", "".join(read(f) for f in JS))

    def test_the_html_preview_is_gone(self):
        self.assertFalse((UI / "js" / "components" / "compose-preview.js").exists())
        self.assertNotIn("compose-preview", "".join(read(f) for f in JS + CSS))
        self.assertNotIn("previewText", "".join(read(f) for f in JS))

    def test_apply_reset_and_save_use_the_api_shapes(self):
        editor, order = self.comp("layout-editor.js"), self.comp("order-view.js")
        self.assertIn("setLayout(attempt, changedLayout(items))", editor)
        self.assertIn("setLayout(attempt, {})", editor)
        self.assertIn("{ layout }", order)
        self.assertIn("from: { key, attempt: a.id }, name, dest", order)
        self.assertIn("base: true", editor)
        self.assertIn("MEASURE_DELAY_MS = 400", editor)
        self.assertIn("base=1", read(UI / "js" / "api.js"))

    def test_template_name_pattern_is_the_one_of_the_server(self):
        from gvig import compose
        editor = self.comp("layout-editor.js")
        self.assertIn("NAME_PATTERN = /^[a-z0-9][a-z0-9-]{0,39}$/", editor)
        self.assertIn("[a-z0-9][a-z0-9-]{0,39}", compose._TEMPLATE_ID.pattern)
        self.assertIn("name !== 'default'", editor)
        self.assertIn("compose || {}).templatesDir", editor)

    def test_dialog_traps_focus_stops_global_keys_and_returns_focus(self):
        editor = self.comp("layout-editor.js")
        for needle in ("showModal()", "trapDialog(dlg", "startBoxDrag(ev", "boxKey(ev", "ev.shiftKey", "ev.altKey"):
            self.assertIn(needle, editor)
        trap = self.comp("dialog-trap.js")
        for needle in ("ev.key !== 'Tab'", "ev.stopPropagation()", "back.focus()", "export function trapDialog"):
            self.assertIn(needle, trap)
        self.assertNotIn("setAttribute('style'", editor)

    def test_the_drag_and_the_arrows_live_in_box_drag_and_both_editors_use_them(self):
        drag = self.comp("box-drag.js")
        for needle in ("setPointerCapture", "releasePointerCapture", "pointercancel", "export function resizeBox", "export function boxKey"):
            self.assertIn(needle, drag)
        self.assertIn("from './box-drag.js'", self.comp("layout-editor.js"))
        for gone in ("setPointerCapture", "function resizeBox", "const ARROWS"):
            self.assertNotIn(gone, self.comp("layout-editor.js"))

    def test_both_editors_share_the_focus_trap(self):
        for name in ("layout-editor.js", "crop-editor.js"):
            src = self.comp(name)
            self.assertIn("import { trapDialog } from './dialog-trap.js'", src)
            self.assertIn("trapDialog(dlg, { opener", src)
            self.assertNotIn("FOCUSABLE", src)
            self.assertNotIn("ev.key !== 'Tab'", src)

    @staticmethod
    def fn_body(src, name):
        """El cuerpo de `function name(...) {` hasta su llave de cierre (a la sangría de la declaración)."""
        m = re.search(r"^( *)function %s\([^\n]*\{\n(.*?)^\1\}\n" % name, src, re.S | re.M)
        assert m, name
        return m.group(2)

    def test_crop_editor_sweep_b_review_fixes(self):
        crop = self.comp("crop-editor.js")
        layout = self.comp("layout-editor.js")
        for name, src in (("crop", crop), ("layout", layout)):  # el foco se devuelve tras `dlg.remove()` del `close` propio
            close, trap = src.find("dlg.addEventListener('close'"), src.find("trapDialog(dlg")
            self.assertTrue(0 <= close < trap, name)
        close_body = crop[crop.index("dlg.addEventListener('close'"):crop.index("trapDialog(dlg")]
        self.assertIn("cancelAnimationFrame(previewFrame)", close_body)
        # el arrastre solo hace la parte ligera y el `refresh` completo llega al soltar
        drag = crop[crop.index("const drag = "):crop.index("boxNode.addEventListener('pointerdown'")]
        self.assertIn("refreshBox()", drag)
        self.assertNotIn("refresh();", drag.split("onEnd")[0])
        self.assertRegex(drag, r"onEnd: \(\) => \{[^}]*refresh\(\)")
        # `previewFrame` se declara antes de la primera función que lo usa (sin TDZ)
        self.assertLess(crop.index("let previewFrame"), crop.index("const src = paths.image"))
        self.assertLess(crop.index("let previewReason"), crop.index("const src = paths.image"))
        # «Repetir» desactivado con aviso y sin que el bucle de `select` lo reactive después
        refresh = self.fn_body(crop, "refresh")
        self.assertIn("repeatLocked", refresh)
        self.assertGreater(refresh.index("repeatSel.disabled = busy || !size || saveLocked;"), refresh.index("querySelectorAll('.ed-side"))
        # el error se muestra solo en el diálogo modal
        self.assertNotIn("toastError", self.fn_body(layout, "showError"))
        self.assertNotIn("toastError", layout)

    def test_crop_editor_sweep_b(self):
        crop = self.comp("crop-editor.js")
        self.assertNotIn("toastError", crop)  # el error va dentro del diálogo, el toast queda tapado
        self.assertIn("repeatGo.disabled = busy || !size || saveLocked;", crop)
        self.assertIn("requestAnimationFrame(", crop)
        self.assertIn("if (!closed) paintPreview(", crop)
        for name in ("refresh", "refreshBox"):  # ninguna pinta directo: solo programa la vista previa
            body = self.fn_body(crop, name)
            self.assertNotIn("paintPreview(", body)
        self.assertIn("schedulePreview(", self.fn_body(crop, "refreshBox"))
        self.assertIn("refreshBox()", self.fn_body(crop, "refresh"))
        self.assertIn("= toBox(b);", crop)
        self.assertNotIn("x1: b.x + b.w", crop)

    def test_local_templates_get_an_export_link_with_download(self):
        slots = self.comp("slots.js")
        self.assertIn("tpl.source !== 'local'", slots)
        self.assertRegex(slots, r"download: `\$\{tpl\.id\}\.svg`")


class F4dUi(unittest.TestCase):
    """F4d.2: panel de pedido nuevo, piezas, marca, modelo y cola movible, comprobados en estático."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_the_new_order_body_follows_the_api_and_the_schema(self):
        panel = self.comp("new-order.js")
        pattern = json.loads(read(Path(server.__file__).parent / "schemas" / "order.schema.json"))["properties"]["key"]["pattern"]
        self.assertIn("KEY_PATTERN = /%s/" % pattern.replace("/", "\\/"), panel)
        for needle in ("api.newOrder(project, body)", "body.template = ", "body.model = ", "body.params = ", "novalidate", "showModal()",
                       "ev.stopPropagation()", "opener.focus()", "disabled: m.allowed === false", "m.reason.message"):
            self.assertIn(needle, panel)
        self.assertIn("newOrder: (p, body) => post(paths.newOrder(p), body)", read(UI / "js" / "api.js"))
        self.assertNotIn("newOrderSoon", "".join(read(f) for f in JS))

    def test_banned_words_only_warn(self):
        panel = self.comp("new-order.js")
        self.assertIn("bannedWord(allText(), banned)", panel)
        self.assertNotIn("banned", panel[panel.index("function buildBody"):panel.index("function showError")])
        self.assertIn("export function bannedWord", self.comp("attempt-util.js"))

    def test_attempts_can_carry_a_model_and_blocked_ones_are_disabled(self):
        retouch = self.comp("retouch-panel.js")
        self.assertIn("s.model = modelSel.value", retouch)
        self.assertIn("negative.value.trim() === (order.negative || '')", retouch)  # the «changed» mark sees the negative
        self.assertIn("negative.addEventListener('input', checkPrompt)", retouch)
        self.assertIn("disabled: m.allowed === false", retouch)
        self.assertIn("api.models()", self.comp("order-view.js"))

    def test_the_queue_moves_only_queued_entries_and_clearing_asks_first(self):
        bar = self.comp("queue-bar.js")
        self.assertIn("if (e.state === 'queued') {", bar)
        for to in ("up", "down", "top"):
            self.assertIn("mover('%s'" % to, bar)
        self.assertIn("api.move(e.id, to2)", bar)
        self.assertIn("if (!ok) return;\n  try {\n    const cancelled = await api.clearQueue(project)", bar)
        self.assertIn("confirmAction(", bar)
        self.assertIn("showModal()", self.comp("confirm.js"))
        api = read(UI / "js" / "api.js")
        self.assertIn("post(paths.move(id), { to })", api)
        self.assertIn("post(paths.clear(), project ? { project } : {})", api)

    def test_the_project_tabs_use_the_new_views(self):
        view = self.comp("project-view.js")
        for needle in ("piecesTab(panel, project, cfg", "brandTab(panel, project, cfg, info", "newOrderButton(project)"):
            self.assertIn(needle, view)
        self.assertIn("api.check(project)", self.comp("brand-tab.js"))
        self.assertIn("STATUS_CHIP", self.comp("brand-tab.js"))
        self.assertIn("paths.asset(project, name, 'template', x.id)", self.comp("pieces-tab.js"))

    def test_the_brand_tab_has_subtabs_and_the_sheet_calls(self):
        tab = self.comp("brand-tab.js")
        for needle in ("role: 'tablist'", "role: 'tab'", "'ArrowRight'", "'ArrowLeft'", "SUBTABS = ['hoja', 'probar', 'check', 'troubleshooting', 'taller', 'recursos']",
                       "sheetView(host, project, cfg, info, ", "brandPrompt(host, project, now.pieceTypes"):
            self.assertIn(needle, tab)
        api = read(UI / "js" / "api.js")
        for needle in ("get(`${paths.brandSheet(p)}", "post(paths.brandPrompt(p), body)", "post(paths.brandLint(p), body)"):
            self.assertIn(needle, api)
        self.assertIn("api.brandSheet(project, { edit: true })", self.comp("sheet-view.js"))
        self.assertIn("api.brandPrompt(project, body)", self.comp("brand-prompt.js"))
        self.assertIn("api.brandLint(project, body)", self.comp("brand-prompt.js"))
        mock = read(UI / "mock" / "api-mock.js")
        for needle in ("r3 === 'sheet'", "r3 === 'prompt'", "r3 === 'lint'", "origin: 'inherited'"):
            self.assertIn(needle, mock)

    def test_brand_tab_review_fixes(self):
        tab = self.comp("brand-tab.js")
        self.assertEqual(tab.count("gvig brand init --project ${shellQuote(project)}"), 2)
        self.assertNotIn("`gvig brand init ${project}`", tab)
        self.assertNotIn("Promise.all([pending", tab)  # one failing builder does not take the others down
        self.assertIn("fail(e)", tab)
        self.assertNotIn("rememberSub(first)", tab)
        self.assertIn("rememberSub(s, project)", tab)

    def test_inherited_piece_types_use_the_profile_of_their_project(self):
        for name in ("sheet-view.js", "pieces-tab.js"):
            self.assertIn("profileProject", self.comp(name), name)
        self.assertIn("profileProject: 'portal'", read(UI / "mock" / "api-mock.js"))
        for lang in ("es", "en"):
            keys = json.loads(read(Path(server.__file__).parent / "locales" / (lang + ".json")))
            for key in ("ui.pieces.profileParent", "ui.pieces.orderAriaParent", "ui.pieces.seeParent"):
                self.assertIn(key, keys)


class ResourcesUi(unittest.TestCase):
    """0.10.0 step 6c (docs/interfaz/marca.md §2.11): the «Recursos» subtab of the brand tab."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_the_subtab_uses_the_resources_api_and_the_shared_dialogs(self):
        res, api = self.comp("resources.js"), read(UI / "js" / "api.js")
        for needle in ("api.brandResources(project)", "api.changeReference(project, { ...body_, dryRun: true })",
                       "api.changeReference(project, body_)", "paths.brandResourceImage(project, r.path, foreign(r))",
                       "planBody(plan, project", "askTemplate(", "api.saveTemplate(project, profile, { from: { key, attempt }",
                       "e.code === 'brandsheet.changed'", "opener: () => refocus(focusKey)", "confirmAction("):
            self.assertIn(needle, res)
        for needle in ("/brand/resources`", "/brand/resources/image?path=${enc(path)}", "'&from=' + enc(from)",
                       "/brand/resources/references`", "post(paths.brandReferences(p), body)"):
            self.assertIn(needle, api)
        self.assertIn("recursos: (host) => resourcesPanel(host, project, cfg, info", self.comp("brand-tab.js"))
        self.assertIn("export function askTemplate(ctx, opener)", self.comp("layout-editor.js"))  # one dialog, two callers
        self.assertNotIn("type: 'file'", res)  # nothing is uploaded from the UI

    def test_each_action_shows_only_where_it_can_work(self):
        res = self.comp("resources.js")
        self.assertIn("sheet && r.referable && !r.reference ?", res)  # «Usar como referencia»: a sheet and a file inside
        self.assertIn("sheet && r.reference ?", res)                  # «Quitar de referencias», also for a missing file
        self.assertIn("r.source === 'chosen' && hasAttempt ?", res)   # «Entrégalo primero», with its button
        self.assertIn("hasAttempt && composes ?", res)                # «Usar como capa»: only attempts
        self.assertIn("data.sheet ? form :", res)                     # no sheet: the notice, no «Añadir por ruta»
        self.assertIn("action !== 'inherit' && !data.references.own && lost > 0", res)  # Q-47: the warning

    def test_the_mock_serves_the_resources_with_the_shapes_of_the_api(self):
        mock = read(UI / "mock" / "api-mock.js")
        for needle in ("r3 === 'resources'", "r4 === 'references'", "references: { own, project:", "'resources.not_found'",
                       "'resources.not_image'", "'resources.already_reference'", "'resources.not_reference'",
                       "source: path ? 'delivered' : 'chosen'", "referenceProject: own ? p : 'portal'",
                       "value = REFS.own !== null ? [...REFS.own, path] : [path]"):
            self.assertIn(needle, mock)


class Step5bUi(unittest.TestCase):
    """0.8.0 paso 5b: tandas en la cola y la galería, «No» con motivo, «Ninguno vale» y el marcador de fallos."""

    def comp(self, name):
        return read(UI / "js" / "components" / name)

    def test_no_with_a_reason_and_none_are_good_go_through_the_reason_picker(self):
        ov = self.comp("order-view.js")
        rp = self.comp("reason-picker.js")
        self.assertIn("askReason", ov)
        self.assertIn("api.failBatch(project, profile, key, id, got)", ov)
        self.assertIn("api.mark(project, profile, key, a.id, st, reason)", ov)
        self.assertIn("reasonChoices(sheet)", rp)
        self.assertIn("{ none: true }", rp)
        self.assertIn("ev.currentTarget", self.comp("attempt-card.js"))


    def test_the_queue_groups_by_batch_and_calls_the_batch_routes(self):
        bar = self.comp("queue-bar.js")
        for needle in ("function group(", "batchId(e)", "api.moveBatch(id, to2)", "api.cancelBatch(id)", "confirmAction(", "held === 'troubleshooting'",
                       "ev.key === 'Enter'", "'ArrowRight'", "ev.key !== '[' && ev.key !== ']'"):
            self.assertIn(needle, bar)
        api = read(UI / "js" / "api.js")
        for needle in ("`/api/queue/batches/${enc(id)}/move`", "`/api/queue/batches/${enc(id)}/cancel`", "post(paths.batchMove(id), { to })",
                       "post(paths.batchCancel(id), {})", "`${paths.order(p, profile, key)}/batches/${enc(id)}/fail`",
                       "post(paths.failBatch(p, profile, key, batch), { reason })", "{ state: st, reason } : { state: st }"):
            self.assertIn(needle, api)
        self.assertNotIn("batchCancel(id)).then", api)

    def test_the_gallery_and_the_header_follow_the_brand_order_api(self):
        view = self.comp("order-view.js")
        for needle in ("sectionsOf(order,", "batchHead(ctx, head)", "blockedReason(order)", "data: { slot: 'troubleshoot' }", "api.brandSheet(project)"):
            self.assertIn(needle, view)
        # a retried entry of a brand order sends the subject and the clean zone, never the prompt (order.brand_prompt)
        retry = view[view.index("retry: guard"):view.index("cancel: guard")]
        self.assertIn("...(brandOrder ? {} : text !== null", retry)
        # ...those of the batch of the entry (order.batches[]), not the current ones of the order
        self.assertIn("batchSpecOf(ctx.order, e)", retry)
        self.assertIn("{ subject: spec.subject }", retry)
        self.assertIn("{ cleanZone: spec.cleanZone }", retry)
        self.assertNotIn("e.subject", retry)
        # Recreate loads the subject of the batch of the attempt, falling back to that of the order
        retouch = self.comp("retouch-panel.js")
        self.assertIn("batchSpecOf(ctx.order, attempt)", retouch[retouch.index("load(attempt)"):retouch.index("vary(attempt)")])
        brand = self.comp("brand-order.js")
        spec = brand[brand.index("export function batchSpecOf"):brand.index("export function failuresOf")]
        self.assertIn("(order.batches || []).find((r) => r.id === b)", spec)
        self.assertIn("order.subject || ''", spec)
        # «Ninguno vale» is not offered on the batch with the chosen attempt, which the section counts (order.discard_chosen)
        self.assertIn("sectionsOf(order, attempts, loose)", view)
        self.assertIn("!sec.attempts.some((a) => a.id === order.chosen)", view)
        self.assertIn("const rest = sec.attempts.filter((a) => a !== chosen);", view)
        self.assertIn("...rest.map(cardOf)", view)
        # 0.9.0: inside a batch the cards come by grade, highest first (an attempt without one goes last)
        self.assertIn("if (sec.id !== null) rest.sort((a, b) => grade(b) - grade(a));", view)
        # the queue drawer follows `position` alone: no batch pulled together at the place of its first entry
        bar = self.comp("queue-bar.js")
        order_fn = bar[bar.index("export function queuedOrder"):bar.index("export function batchId")]
        self.assertNotIn("head.set", order_fn)
        self.assertIn("pos(a) - pos(b) || a.id - b.id", order_fn)
        self.assertIn("b.disabled = wait || Boolean(ctx.blocked)", retouch)
        self.assertIn("disabled: Boolean(ctx.blocked)", self.comp("attempt-card.js"))
        self.assertIn("modeBadge(o.mode)", self.comp("project-view.js"))

    def test_locales_have_the_same_step_5b_keys_in_both_languages(self):
        loc = {lang: json.loads(read(LOCALES / (lang + ".json"))) for lang in ("es", "en")}
        for key in ("ui.queue.batches", "ui.queue.batchesOne", "ui.queue.batchCancel", "ui.queue.held"):
            for lang in loc:
                self.assertIn(key, loc[lang])
        self.assertEqual(set(loc["es"]), set(loc["en"]))


    def test_the_troubleshooting_form_and_the_marca_subtab_follow_the_api(self):
        api = read(UI / "js" / "api.js")
        for needle in ("`/api/projects/${enc(p)}/troubleshooting`", "`${paths.order(p, profile, key)}/troubleshooting/extend`",
                       "post(paths.troubleshooting(p), body)", "post(paths.extend(p, profile, key), {})"):
            self.assertIn(needle, api)
        form = self.comp("troubleshoot.js")
        for needle in ("tabindex: '-1'", "role: 'alert'", "confirmAction(", "failedAttemptIds(order)", "reasonsText(f.reasons, ctx.sheet)",
                       "body.redesign", "api.troubleshootingRows(project)", "data: { slot: 'ts-retry' }"):
            self.assertIn(needle, form)
        view = self.comp("order-view.js")
        self.assertIn("troubleshootForm(ctx, { onSave: ctx.actions.saveRow, onExtend: ctx.actions.extend })", view)
        self.assertIn("'order.not_blocked' || e.code === 'order.extend_pending' || e.code === 'order.extend_used'", view)
        for needle in ("disabled: used", "extensionUsed", "ui.ts.extendUsed"):  # one extension per cycle: the button is disabled with its reason
            self.assertIn(needle, form)
        self.assertIn("order.troubleshooting && order.troubleshooting.state]", view)  # the panel is rebuilt when the state changes
        tab = self.comp("brand-tab.js")
        self.assertIn("['hoja', 'probar', 'check', 'troubleshooting', 'taller', 'recursos']", tab)
        self.assertIn("troubleshootTable(project)", tab)
        prompt = self.comp("brand-prompt.js")
        self.assertIn("k.row.redesign ? 'ui.prompt.knownRedesign' : 'ui.prompt.known'", prompt)
        self.assertIn("row.key ??", prompt)  # the row is an object {key, ...}: never printed as JSON
        self.assertIn("`${row.key} @ ${row.profile}`", prompt)  # readable label, as in the troubleshooting table
        ts = self.comp("troubleshoot.js")
        self.assertIn("ui.ts.countOne", ts)  # singular row count
        self.assertIn("refocus", ts)  # focus returns to the opener after cancelling the confirmation
        self.assertNotIn("aria: { live: 'polite' }", ts)  # no live region over the whole table
        self.assertIn("role: 'status'", ts)
        self.assertIn("plain: true", ts)  # empty-problem notice is not wrapped by describeError

    def test_locales_have_the_same_step_5c_keys_in_both_languages(self):
        loc = {lang: json.loads(read(LOCALES / (lang + ".json"))) for lang in ("es", "en")}
        for key in ("ui.brand.sub.troubleshooting", "ui.prompt.knownRedesign", "ui.ts.title", "ui.ts.save", "ui.ts.extend", "ui.ts.extendedNotice",
                    "ui.ts.col.attempts", "ui.ts.retry", "ui.ts.countOne"):
            for lang in loc:
                self.assertIn(key, loc[lang])
        self.assertEqual(re.findall(r"\{(\w+)\}", loc["es"]["ui.prompt.knownRedesign"]), re.findall(r"\{(\w+)\}", loc["en"]["ui.prompt.knownRedesign"]))


class Served(ServerBase):
    TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml",
             ".png": "image/png", ".ttf": "font/ttf", ".woff2": "font/woff2", ".json": "application/json"}

    def test_root_and_every_file(self):
        resp, payload = self.call(path="/")
        self.assertEqual(resp.status, 200)
        self.assertEqual(payload, (UI / "index.html").read_bytes())
        served = [p for p in UI.rglob("*") if p.is_file() and p.suffix in self.TYPES]
        self.assertGreater(len(served), 30)
        for path in served:
            resp, payload = self.call(path="/ui/" + path.relative_to(UI).as_posix())
            name = rel(path)
            self.assertEqual(resp.status, 200, name)
            self.assertEqual(resp.getheader("Content-Type").split(";")[0], self.TYPES[path.suffix], name)
            self.assertIn("script-src 'self'", resp.getheader("Content-Security-Policy"), name)
            self.assertEqual(payload, path.read_bytes(), name)

    def test_every_file_has_a_served_type(self):
        for path in UI.rglob("*"):
            if path.is_file() and path.name != "OFL.txt":  # the licence travels with the fonts and is not served
                self.assertIn(path.suffix, server.STATIC_TYPES, rel(path))

    def test_r9_fonts_are_declared_and_served(self):
        css = read(UI / "css" / "tokens.css")
        for family, name in (("Big Shoulders Display", "BigShouldersDisplay"), ("Literata", "Literata"),
                             ("JetBrains Mono", "JetBrainsMono")):
            self.assertIn('font-family: "%s"' % family, css)
            self.assertIn("/ui/fonts/%s.ttf" % name, css)
            resp, payload = self.call(path="/ui/fonts/%s.ttf" % name)
            self.assertEqual(resp.status, 200, name)
            self.assertEqual(resp.getheader("Content-Type").split(";")[0], "font/ttf", name)
            self.assertEqual(payload[:4], b"\x00\x01\x00\x00", name)
        for old in ("Sora", "Inter"):
            self.assertFalse((UI / "fonts" / (old + ".ttf")).exists(), old)

    def test_locale_has_the_interface_texts(self):
        resp, payload = self.call(path="/api/locales/es")
        self.assertIn("ui.loading", json.loads(payload))


def _lum(hexcolor):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def theme_blocks():
    css = read(UI / "css" / "tokens.css")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    light = re.search(r"^:root \{(.*?)\n\}", css, re.S | re.M).group(1)
    auto = re.search(r"@media \(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme=\"light\"\]\) \{(.*?)\n  \}", css, re.S).group(1)
    dark = re.search(r":root\[data-theme=\"dark\"\] \{(.*?)\n\}", css, re.S).group(1)
    var = lambda block: dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})\b", block))
    base = var(light)
    return {"light": base, "dark(auto)": {**base, **var(auto)}, "dark(selector)": {**base, **var(dark)}}


TEXT_PAIRS = [("text", "bg"), ("text", "surface"), ("text", "surface-2"), ("text-2", "bg"), ("text-2", "surface"),
              ("text-2", "surface-2"), ("accent-text", "bg"), ("accent-text", "surface"), ("accent-text", "surface-2"),
              ("on-accent", "accent-fill"), ("ok", "bg"), ("ok", "surface"), ("warn", "bg"), ("warn", "surface"),
              ("bad", "bg"), ("bad", "surface"), ("text", "accent-soft"), ("text-2", "accent-soft"),
              ("family", "bg"), ("family", "surface"), ("on-status", "ok"), ("on-status", "warn"), ("on-status", "bad"),
              ("text-3", "bg"), ("text-3", "surface"), ("text-3", "surface-2")]
NONTEXT_PAIRS = [("border", "bg"), ("border", "surface"), ("border", "surface-2"), ("focus", "bg"), ("focus", "surface"),
                 ("focus", "surface-2"), ("accent", "bg"), ("accent", "surface"), ("accent", "surface-2")]
# r10: the progress bar is outlined with --border and filled with --accent on --surface-2


class DashedChamfer(unittest.TestCase):
    def test_every_dashed_card_has_a_dashed_diagonal(self):
        """Revisión de r10: el chaflán recorta el borde y ::after dibuja la diagonal; con borde discontinuo, a trazos."""
        css = "\n".join(p.read_text(encoding="utf-8") for p in sorted((UI / "css").glob("*.css")))
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
        dashed_after = set()
        for selectors, body in rules:
            if "repeating-linear-gradient" in body:
                dashed_after.update(s.strip() for s in selectors.split(",") if s.strip().endswith("::after"))
        checked = 0
        for selectors, body in rules:
            if not re.search(r"border-style:\s*dashed", body):
                continue
            for sel in (s.strip() for s in selectors.split(",")):
                if sel.startswith((".attempt", ".project-card", ".card")):
                    checked += 1
                    self.assertIn(sel + "::after", dashed_after, sel)
        self.assertGreaterEqual(checked, 3)


class EditorThinBoxes(unittest.TestCase):
    def test_handles_and_name_leave_the_text_visible(self):
        """Revisión de r10: en cajas finas el rótulo y las asas tapaban el texto que encuadran."""
        css = re.sub(r"/\*.*?\*/", "", read(UI / "css" / "components.css"), flags=re.S)
        self.assertRegex(css, r"\.ed-box \{[^}]*container-type:\s*size")
        self.assertRegex(css, r"\.ed-handle \{[^}]*opacity:\s*0[;\s]")
        self.assertRegex(css, r"\.ed-box:hover \.ed-handle, \.ed-box:focus-within \.ed-handle \{\s*opacity:\s*1")
        self.assertRegex(css, r"@container \(max-height: 40px\) \{\s*\.ed-name \{\s*top:\s*100%")


class Contrast(unittest.TestCase):
    def test_text_pairs_reach_aa(self):
        for theme, tokens in theme_blocks().items():
            for fg, bg in TEXT_PAIRS:
                self.assertGreaterEqual(ratio(tokens[fg], tokens[bg]), 4.5, "%s: --%s on --%s" % (theme, fg, bg))

    def test_borders_and_focus_reach_three(self):
        for theme, tokens in theme_blocks().items():
            for fg, bg in NONTEXT_PAIRS:
                self.assertGreaterEqual(ratio(tokens[fg], tokens[bg]), 3.0, "%s: --%s on --%s" % (theme, fg, bg))

    def test_primary_button_fill_is_the_declared_one(self):
        for theme, tokens in theme_blocks().items():
            self.assertEqual(tokens["accent-fill"].lower(), "#7c5cd6", theme)
            self.assertEqual(tokens["accent"].lower(), "#7c5cd6", theme)
            self.assertEqual(tokens["on-accent"].lower(), "#ffffff", theme)
        self.assertGreaterEqual(ratio("#ffffff", "#7C5CD6"), 4.5)

    def test_on_image_over_the_veil_reaches_aa_on_a_white_image(self):
        """--on-image va sobre --overlay, que es translúcido: el peor caso es el velo sobre una imagen blanca."""
        css = (UI / "css" / "tokens.css").read_text(encoding="utf-8")
        veils = re.findall(r"--overlay:\s*rgb\((\d+) (\d+) (\d+) / (\.\d+|[01](?:\.\d+)?)\)", css)
        self.assertEqual(len(veils), 3, "un --overlay por bloque de tema")
        for theme, tokens in theme_blocks().items():
            self.assertEqual(tokens["on-image"].lower(), "#ffffff", theme)
        for r, g, b, alpha in veils:
            a = float(alpha)
            mixed = "#%02x%02x%02x" % tuple(round(int(v) * a + 255 * (1 - a)) for v in (r, g, b))
            self.assertGreaterEqual(ratio("#ffffff", mixed), 4.5, "--on-image sobre --overlay %s" % alpha)

    def test_accent_text_is_never_a_fill(self):
        """--on-accent sobre --accent-text no llega a 4,5:1 en oscuro: --accent-text es solo tinta, nunca relleno."""
        for path in sorted((UI / "css").glob("*.css")) + sorted((UI / "js").rglob("*.js")):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(background|background-color|fill)\s*:\s*var\(--accent-text\)", path.name)

    def test_r10_values_and_tokens_in_both_themes(self):
        blocks = theme_blocks()
        for theme, tokens in blocks.items():
            for name in ("family", "rule", "text-3", "grid", "accent-text"):
                self.assertIn(name, tokens, "%s: falta --%s" % (theme, name))
            self.assertNotIn("brand", tokens, theme)  # r10 has one violet, --accent
        light, dark = blocks["light"], blocks["dark(selector)"]
        self.assertEqual((light["bg"].lower(), light["family"].lower()), ("#fbfcfd", "#0072a8"))
        self.assertEqual((dark["bg"].lower(), dark["family"].lower()), ("#0d171e", "#5cc8f2"))
        self.assertEqual((light["accent-text"].lower(), dark["accent-text"].lower()), ("#7453cc", "#9577f3"))
        self.assertEqual(blocks["dark(auto)"], dark)  # the media query and the selector agree

    def test_border_and_rule_are_the_sheets(self):
        blocks = theme_blocks()
        for theme, tokens in blocks.items():
            self.assertEqual(tokens["border"].lower(), "#6f8493", theme)
            self.assertNotIn("border-strong", tokens, theme)
        self.assertEqual(blocks["light"]["rule"].lower(), "#b9cbd6")
        self.assertEqual(blocks["dark(selector)"]["rule"].lower(), "#2b3d49")
        self.assertEqual(blocks["dark(auto)"]["rule"].lower(), "#2b3d49")
        for theme, tokens in blocks.items():  # controls sit on these three fills
            for bg in ("bg", "surface", "surface-2"):
                self.assertGreaterEqual(ratio(tokens["border"], tokens[bg]), 3.0, "%s: --border on --%s" % (theme, bg))

    def test_controls_use_border_and_dividers_use_rule(self):
        css = "".join(read(UI / "css" / n) for n in ("base.css", "components.css", "layout.css"))
        self.assertNotIn("border-strong", css)
        for sel in (r"\.btn \{", r"input\[type=\"text\"\][^{]*\{", r"\.chip \{"):
            self.assertIn("var(--border)", re.search(sel + r"[^}]*\}", css, re.S).group(0), sel)
        for sel in (r"\.card \{", r"\.tabs \{"):  # the card draws its line (and its chamfer) with --edge
            self.assertIn("var(--rule)", re.search(sel + r"[^}]*\}", css, re.S).group(0), sel)

    def test_chip_status_text_reaches_aa_on_its_fill(self):
        css = read(UI / "css" / "base.css")
        fill = re.search(r"\.chip \{[^}]*?background: var\(--([\w-]+)\)", css, re.S).group(1)
        self.assertIn(fill, ("bg", "surface"))
        for theme, tokens in theme_blocks().items():
            for status in ("ok", "warn", "bad", "family"):
                self.assertGreaterEqual(ratio(tokens[status], tokens[fill]), 4.5, "%s: --%s on chip --%s" % (theme, status, fill))

    def test_light_is_the_default_theme(self):
        css = re.sub(r"/\*.*?\*/", "", read(UI / "css" / "tokens.css"), flags=re.S)
        self.assertIn("color-scheme: light;", re.search(r"^:root \{(.*?)\n\}", css, re.S | re.M).group(1))
        self.assertIn("prefers-color-scheme: dark", css)
        self.assertNotIn("gradient", css)

    def test_inherited_rules_of_the_sheet(self):
        """r10: no radii but the status dot and the spinner, no blur, no gradient but the 24 px grid."""
        names = ("tokens.css", "base.css", "components.css", "layout.css")
        css = re.sub(r"/\*.*?\*/", "", "".join(read(UI / "css" / n) for n in names), flags=re.S)
        for banned in ("backdrop-filter", "blur(", "drop-shadow", "--r:", "--r-s:", "var(--r)", "var(--r-s)"):
            self.assertNotIn(banned, css, banned)
        rounded = re.findall(r"([^{}]+)\{[^{}]*border-radius[^{}]*\}", css)
        self.assertTrue(rounded)
        for group in rounded:
            for sel in group.split(","):  # cada selector del grupo, no solo el último
                self.assertRegex(sel.strip(), r"(\.dot|\.spin)$", "border-radius fuera de las excepciones: " + sel.strip())
        grads = re.findall(r"([^{}]+)\{([^{}]*gradient[^{}]*)\}", css)
        # la única otra: la diagonal discontinua del chaflán, trazos de corte seco (DashedChamfer), no un degradado
        dashes = [(g, b) for g, b in grads if all(s.strip().endswith("::after") for s in g.split(","))]
        for _, body in dashes:
            self.assertRegex(body, r"repeating-linear-gradient\(135deg, var\(--edge\) 0 3px, transparent 3px 6px\)")
        self.assertEqual([g.strip() for g, b in grads if (g, b) not in dashes], ["body"])
        self.assertIn("var(--grid)", re.search(r"body \{[^}]*\}", css, re.S).group(0))
        for token in ("--chamfer-l: 28px", "--chamfer: 14px", "--chamfer-s: 10px", "--grid-step: 24px"):
            self.assertIn(token, css, token)
        self.assertIn("clip-path", re.search(r"\.card \{[^}]*\}", css, re.S).group(0))

    @staticmethod
    def chamfer_outline_problems(css, js):
        """Retro R1 (2026-11-13): un contorno con desfase positivo sobre un elemento con chaflán lo recorta el
        `clip-path`. Elementos con chaflán: los que llevan `clip-path: polygon` en el CSS y las clases que el JS pone
        junto a `.card` (en `h('…card…')`, en `class: '…'` o con `classList`). Devuelve los problemas: toda regla con
        `outline` cuyo sujeto sea uno de ellos necesita un `outline-offset` negativo, propio o heredado de otra regla
        del mismo sujeto y estado; y el `:focus-visible` global (desfase positivo) no puede llegar a un `.card`
        sin una regla de foco propia con desfase negativo."""
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        # LIMITACION conocida: este regex aplana los bloques `@media`/`@supports` (sus reglas internas cuentan como si
        # fueran globales), asi que una regla de foco dentro de un `@media` que no aplica se evalua de mas: solo
        # puede dar rojo de mas, nunca verde de mas. Si salta por eso, mover la regla fuera del `@media`.
        rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
        negative = lambda body: (lambda m: bool(m) and m.group(1).strip().startswith(("-", "calc(-")))(
            re.search(r"outline-offset\s*:\s*([^;]+)", body))
        tokens = lambda compound: set(re.findall(r"^[a-z]+|\.[a-zA-Z_-]+", re.sub(r":[a-z-]+(\([^)]*\))?", "", compound)))
        subject = lambda one: re.split(r"\s+|>|\+|~", one.strip())[-1]
        chamfered = set()
        for sel, body in rules:
            if re.search(r"clip-path\s*:\s*polygon", body):
                chamfered |= {t for s in sel.split(",") if "::" not in s for t in tokens(subject(s))}
        extra = re.findall(r"'[a-z]*((?:\.[a-z-]+)*\.card(?:\.[a-z-]+)*)'", js)  # h('article.card.attempt')
        extra += ["." + c.replace(" ", ".") for c in re.findall(r"class(?:Name)?\s*[:=]\s*['\"`]((?:[^'\"`]*[^\w'\"`-])?card(?![\w-])[^'\"`]*)['\"`]", js)]
        extra += ["." + c for c in re.findall(r"classList\.(?:add|toggle)\(\s*'card'(?:\s*,\s*'([a-z -]+)')?", js)]
        for combo in extra:
            chamfered |= {"." + c for c in combo.split(".") if c.strip() and c.strip() != "card"}
        problems = []
        if not {".card", "dialog", ".attempt"} <= chamfered:
            problems.append("faltan elementos con chaflán: %s" % sorted(chamfered))
        state = lambda one: tuple(re.findall(r":[a-z-]+", subject(one)))
        for i, (sel, body) in enumerate(rules):
            shorthand = re.search(r"(^|;)\s*outline\s*:", body)
            if not shorthand and not re.search(r"(^|;)\s*outline-offset\s*:", body):
                continue
            for one in sel.split(","):
                # `outline` pinta en el sujeto; un `outline-offset` suelto (longhand) también en el hijo de un chaflán
                hit = tokens(subject(one)) if shorthand else set().union(*map(tokens, re.split(r"\s+|>|\+|~", one.strip())))
                if not hit & chamfered or negative(body):
                    continue
                inherited = any(negative(b) and state(o) == state(one) and tokens(subject(o)) & tokens(subject(one))
                                for j, (s2, b) in enumerate(rules) if j != i for o in s2.split(","))
                if not inherited:
                    problems.append("%s: %s" % (one.strip(), body.strip()))
        # el foco de un elemento con chaflán: por cada declaración gana `!important`, luego la mayor especificidad y,
        # a igual especificidad, la posterior. Entra toda regla cuyo selector acabe en `:focus`/`:focus-visible` y cuyo
        # sujeto sea universal o lleve una clase/etiqueta con chaflán (también compuestos, `:is()`, `:not()`);
        # con ancestros (descendientes) o `#id`/`[attr]` solo cuenta lo que empeora (desfase positivo o anillo quitado)
        def specificity(one):
            one = re.sub(r"::[a-z-]+|:where\([^()]*\)", " ", one)
            one = re.sub(r":(?:is|not|has)\(([^()]*)\)", r" \1 ", one)   # aprox.: suma los argumentos
            return (len(re.findall(r"#[\w-]+", one)),
                    len(re.findall(r"\.[\w-]+|\[[^\]]*\]|:[a-z-]+", re.sub(r"#[\w-]+", "", one))),
                    len(re.findall(r"(?:^|[\s>+~])[a-z][\w-]*", one)))

        def split_subject(one):
            depth, cut = 0, 0
            for pos, ch in enumerate(one):
                depth += ch == "(" or ch == "["
                depth -= ch == ")" or ch == "]"
                if depth == 0 and ch in " >+~":
                    cut = pos + 1
            return one[cut:].strip(), bool(one[:cut].strip())
        entries = []   # (important, specificity, orden, propiedad, valor, solo_empeora, sujeto)
        for i, (sel, body) in enumerate(rules):
            for one in re.split(r",(?![^()]*\))", sel):
                one = one.strip()
                if not re.search(r":focus(-visible)?$", one):
                    continue
                subject, ancestors = split_subject(one)
                names = set(re.findall(r"\.[\w-]+", subject)) | set(re.findall(r"^[a-z][\w-]*", subject))
                opaque = bool(re.search(r"#[\w-]|\[", subject))
                if names and not names & chamfered and not opaque:
                    continue
                for prop, value in re.findall(r"(?:^|;)\s*(outline(?:-style|-width|-color|-offset)?)\s*:\s*([^;]+)", body):
                    important = "!important" in value
                    value = value.replace("!important", "").strip()
                    entries.append((important, specificity(one), i, prop, value, ancestors or opaque, names))
        for target in sorted(chamfered):
            offset, removed = None, False
            for important, _, _, prop, value, only_worse, names in sorted(entries, key=lambda e: e[:3]):
                if names and target not in names and not (".card" in names and target == ".card"):
                    continue
                if prop == "outline-offset":
                    bad = not value.startswith(("-", "calc(-"))
                    if not only_worse or bad:
                        offset = value
                elif prop in ("outline", "outline-style", "outline-width", "outline-color"):
                    gone = (value == "transparent") if prop == "outline-color" else bool(re.search(r"(^|\s)(none|0(px)?)(\s|$)", value))
                    if not only_worse or gone:
                        removed = gone
            if removed:
                problems.append("el anillo de `:focus-visible` de `%s` lo quita una regla de la cascada" % target)
            if target == ".card" and any(e[6] == set() and e[3] == "outline-offset" for e in entries):
                if offset is None or not offset.startswith(("-", "calc(-")):
                    problems.append("`:focus-visible` global con desfase positivo y ninguna regla `.card:focus-visible` negativa "
                                    "que gane en la cascada (el desfase que queda es %r)" % offset)
        return problems
        return problems

    def test_outlines_on_chamfered_elements_stay_inside(self):
        css = "".join(read(UI / "css" / n) for n in ("base.css", "layout.css", "components.css"))
        js = "".join(read(f) for f in (UI / "js").rglob("*.js"))
        self.assertEqual(self.chamfer_outline_problems(css, js), [])

    def test_the_chamfer_outline_check_catches_each_gap(self):
        """Cada hueco del test anterior, probado con CSS y JS de juguete: el análisis tiene que dar su motivo."""
        base = (".card { clip-path: polygon(0 0, 100% 0, 100% 100%); } dialog { clip-path: polygon(0 0, 1px 1px); } "
                ".attempt { clip-path: polygon(0 0, 2px 2px); } :focus-visible { outline: 2px solid red; outline-offset: 2px; } ")
        js = "h('article.card.attempt')"
        ok = base + ".card:focus-visible { outline-offset: calc(-1 * 2px); }"
        self.assertEqual(self.chamfer_outline_problems(ok, js), [])
        # 1. el `:focus-visible` global llega a un `.card` sin regla propia
        self.assertTrue(any("global" in p for p in self.chamfer_outline_problems(base, js)))
        # 2. una clase puesta fuera de `h('…card…')`
        late = ok + ".halo:hover { outline: 2px solid; outline-offset: 2px; }"
        self.assertEqual(self.chamfer_outline_problems(late, js), [])
        problems = self.chamfer_outline_problems(late, js + " x.className = 'card halo'; y = {class: 'card halo'}")
        self.assertEqual([p.split(":")[0] for p in problems], [".halo"])
        problems = self.chamfer_outline_problems(late, js + " x.classList.add('card', 'halo')")
        self.assertEqual([p.split(":")[0] for p in problems], [".halo"])
        # 3. desfase heredado: la regla del estado no repite el desfase, pero otra del mismo sujeto y estado sí
        inherited = ok + ".card:hover { outline: 1px solid; } .card:hover { outline-offset: -2px; }"
        self.assertEqual(self.chamfer_outline_problems(inherited, js), [])
        bad = ok + ".card:hover { outline: 1px solid; }"
        self.assertEqual([p.split(":")[0] for p in self.chamfer_outline_problems(bad, js)], [".card"])
        # `outline-offset` suelto sobre un hijo de un chaflán (como `.attempt .figure .open:focus-visible`)
        longhand = ok + ".attempt .figure .open:focus-visible { outline-offset: -4px; }"
        self.assertEqual(self.chamfer_outline_problems(longhand, js), [])
        bad = ok + ".attempt .figure .open:focus-visible { outline-offset: 4px; }"
        self.assertEqual([p.split(":")[0] for p in self.chamfer_outline_problems(bad, js)], [".attempt .figure .open"])
        # una clase con guion (`project-card`) no es `card`
        problems = self.chamfer_outline_problems(late, js + " h('a', {class: 'project-card halo'}); y = {class: 'piece-card halo'}")
        self.assertEqual(problems, [])
        # un desfase positivo propio sigue fallando
        bad = ok + ".attempt:hover { outline: 1px solid; outline-offset: 3px; }"
        self.assertEqual([p.split(":")[0] for p in self.chamfer_outline_problems(bad, js)], [".attempt"])
        # la cascada: una regla de foco posterior que devuelve el desfase positivo o quita el anillo hace fallar
        for later in (".card:focus-visible { outline-offset: 4px; }", ".card:focus-visible { outline: none; }",
                      ".card:focus-visible { outline-style: none; }", ".card:focus-visible { outline-width: 0; }"):
            self.assertTrue(self.chamfer_outline_problems(ok + later, js), later)
        # selectores de foco que no son `.card:focus-visible` a secas: compuestos, `:is()`, descendientes, `!important`
        for later in (".card.attempt:focus-visible { outline: none; }", ":is(.card):focus-visible { outline: none; }",
                      ".card:not(.x):focus-visible { outline: none; }", "main .card:focus-visible { outline-offset: 4px; }",
                      ".attempt:focus-visible { outline-width: 0; }", ":focus-visible { outline-offset: 4px !important; }",
                      ".card:focus { outline: none; }", "dialog:focus-visible { outline: none; }"):
            self.assertTrue(self.chamfer_outline_problems(ok + later, js), later)
        # un descendiente de otra cosa o una clase sin chaflán no cuentan
        self.assertEqual(self.chamfer_outline_problems(ok + ".other:focus-visible { outline: none; }", js), [])
        self.assertEqual(self.chamfer_outline_problems(ok + ".tabs :focus-visible { outline-offset: -3px; }", js), [])
        # una regla con `!important` negativa sí rescata frente a una normal posterior
        self.assertEqual(self.chamfer_outline_problems(base + ".card:focus-visible { outline-offset: -2px !important; } "
                                                       ".card:focus-visible { outline-offset: 4px; }", js), [])
        # una regla global posterior pero menos específica no pisa la del `.card`
        self.assertEqual(self.chamfer_outline_problems(ok + ":focus-visible { outline-offset: 4px; }", js), [])
        # y una global posterior que quita el anillo sí lo quita
        self.assertTrue(self.chamfer_outline_problems(ok + ":focus-visible { outline: none; }", js))
        # una regla de foco anterior de un `.card` cuyo desfase negativo sí gana
        self.assertEqual(self.chamfer_outline_problems(base + ".card:focus-visible { outline-offset: 4px; } "
                                                       ".card:focus-visible { outline-offset: -2px; }", js), [])

    def test_the_scrolling_dialog_bodies_do_not_shift_their_content(self):
        """El cuerpo de la ayuda y el formulario llevan `padding` para que el contorno de foco no lo recorte el
        `overflow: auto`; un margen solo lateral dejaba el contenido 4 px más abajo. El margen negativo cancela el
        relleno arriba y a los lados: el contenido queda donde estaría sin ellos. (Abajo no se cancela: un margen negativo ahí metería el cuerpo
        bajo el pie, que lo pisaría.)"""
        css = re.sub(r"/\*.*?\*/", "", read(UI / "css" / "components.css"), flags=re.S)
        body = next(b for sel, b in re.findall(r"([^{}]+)\{([^{}]*)\}", css)
                    if "#shortcuts-body" in sel and "dialog.new-order > form" in sel)
        def sides(prop):
            # Supuestos explicitos: 1em = 1rem = 16 px (no se evalua el tamano de fuente real) y `auto` = 0.
            raw = re.search(r"(?:^|;)\s*%s\s*:\s*([^;]+)" % prop, body).group(1)
            vals = raw.split()
            if "!important" in raw or "(" in raw or not 1 <= len(vals) <= 4:
                self.fail("`%s: %s`: `sides()` no sabe evaluar `!important`, `calc()` ni más de cuatro valores" % (prop, raw.strip()))
            top, right, bottom, left = {1: lambda: vals * 4, 2: lambda: vals * 2, 3: lambda: vals + [vals[1]], 4: lambda: vals}[len(vals)]()
            def px(v):
                if v == "auto":
                    if prop == "padding":
                        self.fail("`padding: auto` no es valido")
                    return 0.0   # `auto` = 0 solo para el margen lateral; si importara de verdad, `sides()` habria que cambiarla
                if v.endswith("rem"):
                    return float(v[:-3]) * 16   # base de 16 px
                if v.endswith("em"):
                    return float(v[:-2]) * 16   # sin tamaño de fuente propio a mano: la misma base
                if v.endswith("px"):
                    return float(v[:-2])
                try:
                    return float(v)
                except ValueError:
                    self.fail("`%s: %s`: unidad que `sides()` no sabe convertir (%r)" % (prop, " ".join(vals), v))
            return [px(v) for v in (top, right, bottom, left)]
        padding, margin = sides("padding"), sides("margin")
        net = [p + m for p, m in zip(padding, margin)]
        self.assertEqual([net[0], net[1], net[3]], [0, 0, 0], body)
        self.assertGreaterEqual(margin[2], 0, body)

    def test_review_fixes_of_buttons_focus_and_selects(self):
        """Revisión de r10: el hover primario no cambia el relleno (--accent-text bajo blanco es 3,4:1 en oscuro), las
        reglas de desactivado van detrás de las de hover, el peligro sigue rojo al pasar el puntero, el foco y la
        comparación van dentro del chaflán y los `select` conservan la grafía de los nombres."""
        css = re.sub(r"/\*.*?\*/", "", read(UI / "css" / "base.css") + read(UI / "css" / "components.css"), flags=re.S)
        rules = [(sel.strip(), body) for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]
        def where(selector):
            hits = [i for i, (sel, _) in enumerate(rules) if selector in [x.strip() for x in sel.split(",")]]
            self.assertTrue(hits, selector)
            return hits
        for i in where(".btn-primary:hover"):
            self.assertNotIn("background", rules[i][1])
        last_hover = max(where(".btn:hover") + where(".btn-primary:hover") + where(".btn-danger:hover"))
        for sel in (".btn:disabled", ".btn-primary:disabled", ".btn-danger:disabled"):
            self.assertGreater(min(where(sel)), last_hover, sel + " va antes de un hover")
        self.assertIn("var(--bad)", rules[where(".btn-danger:hover")[0]][1])
        self.assertRegex(rules[where(".card:focus-visible")[0]][1], r"outline-offset:\s*calc\(-1")
        self.assertRegex(rules[where(".attempt.is-compared")[0]][1], r"outline-offset:\s*-")
        for i in where("select"):
            self.assertNotIn("text-transform", rules[i][1])


class BrandWorkshopLimits(unittest.TestCase):
    """Each field of the brand workshop, taken on its own, stays within the range that the server validates (a combination of
    fields can still be refused: a tolerance from the soft edge up, for one, is for `matte.remove_bg`)."""
    JS = read(UI / "js" / "components" / "brand-workshop.js")

    def field(self, id_):
        m = re.search(r"'%s'[^\n]*?\{([^}]*)\}" % id_, self.JS)
        self.assertTrue(m, id_)
        return {k: float(v) for k, v in re.findall(r"\b(min|max):\s*(-?[\d.]+)", m.group(1))}

    def test_pieces_are_the_system_files_but_the_contact_sheet(self):
        m = re.search(r"const PIECES = \[([^\]]*)\]", self.JS)
        self.assertEqual(re.findall(r"'([^']+)'", m.group(1)), [k for k in brand.SYSTEM_FILES if k != "contactos.png"])

    def test_the_files_of_each_piece_step_are_the_ones_of_the_server(self):
        m = re.search(r"const STEP_FILES = \{(.*?)\};", self.JS)
        found = {step: tuple(re.findall(r"'([^']+)'", files)) for step, files in re.findall(r"(\w+): \[([^\]]*)\]", m.group(1))}
        self.assertEqual(found, brandshop.STEP_FILES)

    def test_the_name_texts_are_as_long_as_the_server_allows(self):
        self.assertEqual(re.findall(r"id: 'shop-(?:name|wtext)', type: 'text', maxlength: (\d+)", self.JS),
                         [str(brand.MAX_TEXT)] * 2)

    def test_the_border_minimum_is_the_one_of_the_matte(self):
        self.assertEqual(self.field("shop-border")["min"], 1)
        with self.assertRaises(ValueError) as ctx:
            matte.remove_bg(4, 4, bytes(64), border=0)
        self.assertIn("border must be at least 1", str(ctx.exception))
        matte.remove_bg(4, 4, bytes(64), border=1)

    def test_the_tolerances_reach_the_largest_rgb_distance(self):
        top = (3 * 255 ** 2) ** 0.5
        for id_ in ("shop-tol", "shop-soft"):
            self.assertGreaterEqual(self.field(id_)["max"], top, id_)
            self.assertLess(self.field(id_)["max"], top + 1, id_)

    def test_the_tolerance_hints_say_the_real_range(self):
        for lang in ("es", "en"):
            msgs = json.loads((LOCALES / ("%s.json" % lang)).read_text(encoding="utf-8"))
            for key in ("tolHint", "softHint"):
                self.assertIn("(0-442)", msgs["ui.brand.shop." + key], (lang, key))

    def test_the_matte_is_not_sent_with_a_tolerance_from_the_soft_edge_up(self):
        m = re.search(r"action\(k\('matteGo'\), \(\) => \(([^\n]*)", self.JS)
        self.assertTrue(m)
        self.assertIn("numOf(tol, 60) < numOf(soft, 110)", m.group(1))
        self.assertIn("k('needTolBelowSoft')", m.group(1))
        self.assertIn("tol.addEventListener('input', refresh)", self.JS)
        self.assertIn("soft.addEventListener('input', refresh)", self.JS)
        for lang in ("es", "en"):
            msgs = json.loads((LOCALES / ("%s.json" % lang)).read_text(encoding="utf-8"))
            self.assertIn("ui.brand.shop.needTolBelowSoft", msgs)

    def test_the_grow_maximum_is_the_one_of_the_matte(self):
        self.assertLessEqual(self.field("shop-grow")["max"], matte.MAX_GROW)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class ScoreReasonText(unittest.TestCase):
    """The reason of a failure or discard by grade (``{trait: "score", text}``) has a label that keeps the grade."""

    SCRIPT = """
import { readFileSync } from 'node:fs';
globalThis.window = {};
globalThis.document = { documentElement: {} };
const { api } = await import('./api.js');
const { load } = await import('./i18n.js');
const { reasonsText, traitLabel } = await import('./components/brand-order.js');
const out = {};
for (const l of ['es', 'en']) {
  api.locales = async () => JSON.parse(readFileSync(`${process.argv[2]}/${l}.json`, 'utf8'));
  await load(l);
  out[l] = [reasonsText([{ trait: 'score', text: '6.2' }, { trait: 'score', text: '3.0' }], null), traitLabel(null, 'score')];
}
console.log(JSON.stringify(out));
"""

    def test_the_grade_is_shown_in_both_languages(self):
        with tempfile.TemporaryDirectory() as tmp:
            js = Path(tmp) / "js"
            shutil.copytree(UI / "js", js)
            (js / "package.json").write_text('{"type": "module"}', encoding="utf-8")
            (js / "probe.js").write_text(self.SCRIPT, encoding="utf-8")
            done = subprocess.run(["node", str(js / "probe.js"), str(LOCALES)], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), {"es": ["nota 6,2, nota 3,0", "nota baja"],
                                                   "en": ["grade 6.2, grade 3.0", "low grade"]})


class DiscardsUi(unittest.TestCase):
    """Descarte propuesto por tanda y «Ninguno vale» en una tanda fallada por nota (nota-090, interfaz de descartes)."""

    def probe(self, script):
        """Corre `script` con api.js importado como `api` y un transporte que apunta cada petición en `calls`."""
        node = shutil.which("node")
        if not node:
            self.skipTest("sin node")
        src = (UI / "js" / "api.js").as_uri()
        code = ("const m = await import(%s); const calls = [];"
                " m.setTransport(async (method, url, body) => { calls.push([method, url, body]); return {status: 200, json: {}}; });"
                " const api = m.api; %s console.log(JSON.stringify(calls));") % (json.dumps(src), script)
        out = subprocess.run([node, "--input-type=module", "-e", code], capture_output=True, text=True, timeout=60, check=True)
        return json.loads(out.stdout)

    def test_the_batch_button_sends_its_batch(self):
        calls = self.probe("await api.applyDiscardProposal('p', 'pf', 'a/b', 7); await api.applyDiscardProposal('p', 'pf', 'a/b');"
                           " await api.discardProposal('p', 'pf', 'a/b', 7); await api.discardProposal('p', 'pf', 'a/b');")
        base = "/api/projects/p/orders/pf/a%2Fb/discard-proposal"
        self.assertEqual(calls[0], ["POST", base + "?lang=es", {"batch": 7}])
        self.assertEqual(calls[1], ["POST", base + "?lang=es", {}])
        self.assertEqual(calls[2][:2], ["GET", base + "?batch=7&lang=es"])
        self.assertEqual(calls[3][:2], ["GET", base + "?lang=es"])
        view = read(UI / "js" / "components" / "order-view.js")
        self.assertIn("proposalActions(mine, () => ctx.actions.applyProposal(sec.id))", view)
        self.assertIn("api.applyDiscardProposal(project, profile, key, batch)", view)
        self.assertNotRegex(read(UI / "js" / "components" / "discards.js"), r"\b(get|post)\(")

    def test_none_ok_is_not_offered_in_a_batch_failed_by_score(self):
        view = read(UI / "js" / "components" / "order-view.js")
        can_fail = view[view.index("const canFail = "):view.index("head.actions = canFail")]
        self.assertIn("!sec.rec.failed", can_fail)
        self.assertIn("!sec.rec.scoreFailed", can_fail)

    def test_none_ok_is_not_offered_in_a_batch_of_drafts(self):
        view = read(UI / "js" / "components" / "order-view.js")
        can_fail = view[view.index("const canFail = "):view.index("head.actions = canFail")]
        self.assertIn("!sec.attempts.every((a) => a.draft)", can_fail)


class TrayTab(unittest.TestCase):
    """0.11.0 step 4a: the Bandeja tab, the header pill and the B key (docs/interfaz/marca.md 2.9)."""

    def test_the_router_and_the_project_view_know_the_fourth_tab(self):
        self.assertIn("'bandeja'", read(UI / "js" / "router.js").split("const tab = ")[1].split("\n")[0])
        view = read(UI / "js" / "components" / "project-view.js")
        self.assertIn("const TABS = ['pedidos', 'piezas', 'marca', 'bandeja'];", view)
        self.assertIn("trayTab(panel, project", view)

    def test_the_tab_calls_the_tray_routes_with_the_person_as_answerer(self):
        api = read(UI / "js" / "api.js")
        self.assertIn("post(paths.trayAnswer(p, id), { answer, by: 'person' })", api)
        self.assertIn("post(paths.trayReject(p, id), { reason })", api)
        tab = read(UI / "js" / "components" / "tray-tab.js")
        for call in ("api.tray(", "api.trayApply(", "api.trayReject(", "api.trayAnswer("):
            self.assertIn(call, tab)

    def test_an_expired_sheet_task_is_not_asked_again_and_an_edit_keeps_the_proposal(self):
        tab = read(UI / "js" / "components" / "tray-tab.js")
        self.assertIn("if (expired && task.type !== 'sheet') {", tab)
        send = tab.split("const send = async () => {")[1]
        self.assertLess(send.index("JSON.parse"), send.index("api.trayReject"))  # the answer is read before the reject
        self.assertIn("again.value = area.value", send)  # a failed answer after the reject puts the proposal back in the editor

    def test_an_expired_task_has_no_apply_button_and_every_filter_has_a_text(self):
        tab = read(UI / "js" / "components" / "tray-tab.js")
        self.assertIn("if (answered) {", tab)  # Aplicar / Editar / Rechazar only for an answered task, never an expired one
        expired = tab.split("if (expired && task.type !== 'sheet') {")[1].split("if (pending) {")[0]  # the only button of an expired task is «Volver a pedir»
        self.assertNotIn("act: 'apply'", expired)
        self.assertIn("act: 'ask-again'", expired)
        for f in re.search(r"FILTERS = \[(.*?)\]", tab).group(1).replace("'", "").split(", "):
            for lang in ("es", "en"):
                self.assertIn("ui.tray.filter." + f, json.loads(read(LOCALES / (lang + ".json"))))

    def test_the_count_comes_with_the_queue_poll_and_the_pill_hides_at_zero(self):
        poll = read(UI / "js" / "queue-poll.js")
        self.assertIn("api.trayCount()", poll)
        pill = read(UI / "js" / "components" / "tray-pill.js")
        self.assertIn("host.hidden = !(tray && tray.total > 0)", pill)
        self.assertIn('id="tray-pill"', read(UI / "index.html"))
        self.assertIn("initTrayPill(el('tray-pill'))", read(UI / "js" / "app.js"))

    def test_the_b_key_goes_to_the_tray_and_is_listed_in_the_help(self):
        keys = read(UI / "js" / "components" / "shortcuts.js")
        self.assertIn("e.key === 'b' || e.key === 'B'", keys)
        self.assertIn("[['B'], 'ui.shortcuts.tray']", keys)
        self.assertIn("goTray: () => router.navigate(trayTarget())", read(UI / "js" / "app.js"))

    def test_the_tray_paths_exist_in_the_server(self):
        routes = {(r.method, tuple("{}" if p.startswith("{") else p for p in r.parts)) for r in server.ROUTES}
        self.assertIn(("GET", ("api", "tray", "count")), routes)
        self.assertIn(("POST", ("api", "projects", "{}", "tray", "{}", "answer")), routes)

    def test_the_mock_serves_the_tray(self):
        mock = read(UI / "mock" / "api-mock.js")
        self.assertIn("r0 === 'tray' && r1 === 'count'", mock)
        self.assertIn("r2 === 'tray'", mock)


class AppScreen(unittest.TestCase):
    """0.12.0 step 4: the Application screen (#/app), its header link and its two calls."""

    def setUp(self):
        self.view = read(UI / "js" / "components" / "app-view.js")
        self.locales = {lang: json.loads(read(LOCALES / (lang + ".json"))) for lang in ("es", "en")}

    def test_the_route_the_link_and_the_crumbs_know_the_screen(self):
        self.assertIn("seg[0] === 'app' && seg.length === 1) return { name: 'app', query }", read(UI / "js" / "router.js"))
        self.assertIn('id="app-link" href="#/app" data-i18n="ui.app.link"', read(UI / "index.html"))
        app = read(UI / "js" / "app.js")
        self.assertIn("route.name === 'app') await appView(host)", app)
        self.assertIn("route.name === 'app') parts.push(sep()", app)

    def test_the_screen_calls_the_two_routes_and_the_paths_exist_in_the_server(self):
        api = read(UI / "js" / "api.js")
        self.assertIn("app: () => get(paths.app())", api)
        self.assertIn("appUpdate: () => post(paths.appUpdate(), {})", api)
        for call in ("api.app()", "api.appUpdate()"):
            self.assertIn(call, self.view)
        routes = {(r.method, tuple(r.parts)) for r in server.ROUTES}
        self.assertIn(("GET", ("api", "app")), routes)
        self.assertIn(("POST", ("api", "app", "update")), routes)

    def test_the_update_button_is_only_for_an_installed_app_that_runs_from_its_folder_and_has_a_newer_one(self):
        self.assertIn("canUpdate: fromApp && hasManifest && info.upToDate === false && published !== null", self.view)
        self.assertEqual(self.view.count("act: 'update'"), 1)
        self.assertIn("if (s.canUpdate) buttons.push(", self.view)

    def test_the_restart_notice_comes_from_the_versions_and_from_restart_service(self):
        self.assertIn("info.runningVersion !== info.version", self.view)
        self.assertIn("updated && updated.restartService", self.view)
        for command in ("gvig serve --stop", "gvig ui"):
            self.assertIn("'%s'" % command, self.view)

    def test_a_failed_read_or_update_leaves_the_screen_with_a_retry(self):
        self.assertIn("catch (e) {\n      if (mine !== seq) return;\n      replace(body, h('p.notice.notice-bad'", self.view)
        self.assertIn("toastError(describeError(e, t));\n      await load(null, true);", self.view)
        self.assertIn("data: { act: 'recheck' }", self.view)

    def test_the_screen_never_offers_to_uninstall(self):
        code = lambda text: re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)  # the comment says it never does
        for text in [code(self.view), code(read(UI / "js" / "api.js")), read(UI / "index.html")]:
            self.assertNotRegex(text.lower(), r"uninstall|desinstal")
        for lang, texts in self.locales.items():
            for key, value in texts.items():
                if key.startswith("ui.app."):
                    self.assertNotRegex(value.lower(), r"uninstall|desinstal", (lang, key))

    def test_the_app_texts_exist_in_both_languages_with_the_same_placeholders(self):
        keys = sorted(k for k in self.locales["es"] if k.startswith("ui.app."))
        self.assertGreater(len(keys), 15)
        for lang in ("es", "en"):
            for key in keys:
                self.assertTrue(self.locales[lang].get(key), (lang, key))
        for key in keys:
            self.assertEqual(sorted(re.findall(r"\{(\w+)\}", self.locales["es"][key])),
                             sorted(re.findall(r"\{(\w+)\}", self.locales["en"][key])), key)

    def test_the_mock_serves_the_two_routes(self):
        mock = read(UI / "mock" / "api-mock.js")
        self.assertIn("if (r0 === 'app') {", mock)
        self.assertIn("r1 === 'update' && method === 'POST'", mock)
        self.assertIn("'app.not_installed'", mock)


class TrayAskButtons(unittest.TestCase):
    """0.11.0 step 4b: the «Pedir … a la bandeja» buttons, «Volver a pedir», the blocked Aplicar and the keys."""

    COMP = UI / "js" / "components"

    def test_the_ask_posts_the_task_and_swaps_the_button_for_the_chip(self):
        self.assertIn("post(paths.tray(p), body)", read(UI / "js" / "api.js"))
        ask = read(self.COMP / "tray-ask.js")
        self.assertIn("api.trayAsk(project,", ask)
        self.assertIn("api.tray(project, 'pending')", ask)  # a pending task of the same type and order: the chip
        self.assertIn("to.project(project, 'bandeja')", ask)
        self.assertIn("data: { slot: 'in-tray', type }", ask)

    def test_every_host_screen_that_exists_mounts_its_button(self):
        hosts = {"retouch-panel.js": "trayAsk(ctx.project, 'subject'", "score-chip.js": "trayAsk(ctx.project, 'judgment'",
                 "troubleshoot.js": "trayAsk(ctx.project, 'redesign'", "order-view.js": "trayAsk(ctx.project, 'choice'",
                 "brand-tab.js": "trayAsk(project, 'sheet')"}
        for name, call in hosts.items():
            src = read(self.COMP / name)
            self.assertIn("import { trayAsk } from './tray-ask.js';", src, name)
            self.assertIn(call, src, name)

    def test_the_tray_tab_asks_again_on_expired_and_blocks_a_vetoed_subject(self):
        tab = read(self.COMP / "tray-tab.js")
        self.assertIn("if (expired && task.type !== 'sheet') {", tab)
        self.assertIn("data: { act: 'ask-again' }", tab)
        self.assertIn("api.brandPrompt(project,", tab)
        self.assertIn("applyBtn.disabled = true", tab)
        self.assertIn("data: { slot: 'apply-blocked' }", tab)

    def test_the_cards_have_the_keys_of_the_design(self):
        tab = read(self.COMP / "tray-tab.js")
        for key in ("'ArrowDown'", "'ArrowUp'", "'ArrowRight'", "'ArrowLeft'", "'Enter'"):
            self.assertIn(key, tab)
        self.assertIn("list.addEventListener('keydown', cardKeys)", tab)

    def test_the_new_texts_exist_in_both_languages(self):
        keys = ["ui.tray.ask." + k for k in ("subject", "judgment", "redesign", "choice", "sheet", "inTray", "inTrayHint", "done")] + [
            "ui.tray." + k for k in ("askAgain", "askedAgain", "applyBlocked", "applyChecking", "applyCheckFailed", "applyVetoed")]
        for lang in ("es", "en"):
            loc = json.loads(read(LOCALES / (lang + ".json")))
            for k in keys:
                self.assertIn(k, loc, lang)

    def test_the_mock_creates_tasks(self):
        mock = read(UI / "mock" / "api-mock.js")
        self.assertIn("if (!r3 && method === 'POST')", mock)
        self.assertIn("tray.order_required", mock)


if __name__ == "__main__":
    unittest.main()

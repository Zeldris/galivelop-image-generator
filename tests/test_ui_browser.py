"""F4a: the web interface run for real in a headless Firefox (WebDriver BiDi) or Chrome (DevTools protocol), against a
real `gvig serve` (in a thread) on the fake engine, temporary folders and an example project. Nothing is generated: the
fake engine writes placeholder images. Every scenario ends by asserting the page reported no exception, no console
error, no CSP violation and no failed load. The browser is chosen by tests/browser.py (the system's default; see
``GIMG_TEST_BROWSER``); skipped when none is found."""
import contextlib
import copy
import fcntl
import http.server
import io
import json
import os
import re
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import quote

from gvig import __version__, appinstall, cli, orders, paths, png, queue, server, worker
from gvig.errors import GvigError
from tests import browser
from tests.test_appinstall import FakeNet
from tests.test_brandsheet import PORTAL, SUBJECT

ROOT = Path(__file__).resolve().parent.parent
TOOLS = shutil.which("ffmpeg") is not None and shutil.which("rsvg-convert") is not None
ELEMENTS_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='630' viewBox='0 0 1200 630'>"
    "<rect width='1200' height='630' fill='#102030' fill-opacity='0.2'/>"
    "<text id='gvig-title1' data-gvig-box='40 40 500 60' data-gvig-color='#FFFFFF' x='40' y='90' font-size='40' fill='#ffffff'>{{title1}}</text>"
    "<text id='gvig-subtitle' data-gvig-box='40 140 500 40' data-gvig-color='#FFFFFF' x='40' y='170' font-size='20' fill='#ffffff'>{{subtitle}}</text>"
    "<g id='gvig-logo' data-gvig-box='40 500 200 60'><image href='{{logo}}' x='40' y='500' width='200' height='60'/></g>"
    "</svg>")
CLARO_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='630' viewBox='0 0 1200 630'>"
             "<text x='40' y='90' font-size='40' fill='#000000'>{{title1}}</text></svg>")
PROJECT = "tarkor"
PROFILE = "og"
KEY = "fondos/r1"
# the status is anchored (BiDi «HTTP 404», CDP «status of 404»): a «404» in the port must not forgive a 500
PREVIEW_GONE = re.compile(r"^log: (?:HTTP 404 |Failed to load resource: .*status of 404 \(Not Found\) )\S*/api/queue/\d+/preview\?")
SHEET_REFUSED = re.compile(r"^log: (?:HTTP 422 |Failed to load resource: .*status of 422 \(Unprocessable Content\) )\S*/api/projects/[^/]+/brand/sheet\?")


def run_cli(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        code = cli.main(list(argv))
    if code != 0:
        raise AssertionError("gvig %s exited %s" % (" ".join(argv), code))
    return out.getvalue()


@unittest.skipUnless(browser.find_browser(), "no Firefox/Chrome found (set GIMG_TEST_BROWSER)")
class BrowserLifetime(unittest.TestCase):
    def test_close_shuts_the_browser_down_even_outside_our_process_group(self):
        # A flatpak or host browser is not in our process group: killpg alone left it running. After close(), its
        # remote debugging port must refuse new connections.
        b = browser.Browser()
        url = b.ws_url
        b.close()
        with self.assertRaises(OSError) as caught:
            browser.WebSocket(url, timeout=3).close()
        self.assertIsInstance(caught.exception, (ConnectionRefusedError, ConnectionResetError, TimeoutError),
                              "the debugging port still answers after close(): %r" % caught.exception)

    def test_the_page_reports_exceptions_csp_violations_and_failed_loads(self):
        # every UI test ends with «no problems»: that only means something if this browser does report them
        class Strict(http.server.BaseHTTPRequestHandler):  # a page of our own: no gvig data involved
            def do_GET(self):
                self.send_response(200 if self.path == "/" else 404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Security-Policy", "default-src 'self'")
                self.end_headers()
                self.wfile.write(b"<!doctype html><link rel=icon href='data:,'><h1>strict</h1>")

            def log_message(self, *args):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Strict)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        b = browser.Browser()
        self.addCleanup(b.close)
        page = b.new_page()
        page.goto("http://127.0.0.1:%d/" % srv.server_port)
        page.wait("document.querySelector('h1')")
        b.take_problems()
        page.evaluate("""(() => { setTimeout(() => { throw new Error('gvig-boom') }, 0);
            const i = new Image(); i.src = 'http://example.invalid/csp.png';
            return fetch('/nope-gvig').then(r => r.status) })()""")
        page.pump(1)
        problems = b.take_problems()
        found = "\n".join(problems)
        for expected in ("gvig-boom", "nope-gvig"):
            self.assertIn(expected, found)
        # a DNS or network failure of that URL is not enough: one line must name the policy and the URL
        self.assertTrue([p for p in problems if "example.invalid" in p
                         and re.search("securitypolicyviolation|Content Security Policy", p)], found)
        page.close()


@unittest.skipUnless(browser.find_browser(), "no Firefox/Chrome found (set GIMG_TEST_BROWSER)")
class UiBase(unittest.TestCase):
    """One server and one browser for the whole class; each test opens a fresh tab."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(browser.scratch_dir("gvig-ui-")).resolve()  # never in /tmp (a small tmpfs)
        cls.env = mock.patch.dict(os.environ, {
            "GVIG_CONFIG_HOME": str(cls.tmp / "cfg"), "GVIG_DATA_HOME": str(cls.tmp / "data"),
            "GVIG_LANG": "es", "GVIG_ENGINE": "fake", "GVIG_AUTOSTART": "0"})
        cls.env.start()
        cls.nograde = mock.patch.object(worker, "_grade_attempt")  # the fake engine's image grades low: it would count failures
        cls.nograde.start()
        try:
            cls.root = cls.tmp / "proj"
            shutil.copytree(ROOT / "examples" / PROJECT, cls.root)
            cls.customize_project()
            run_cli("project", "add", str(cls.root))
            cls.prepare()
            cls.srv = server.make_server(0)
            cls.port = cls.srv.port
            server.start_thread(cls.srv)
            cls.browser = browser.Browser()
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def customize_project(cls):
        """The copied example gets a template with editable elements (``gvig-*``), a second plain template and a
        ``templatesDir`` so a template can be saved into the project."""
        (cls.root / "plantillas" / "og.svg").write_text(ELEMENTS_SVG)
        (cls.root / "plantillas" / "claro.svg").write_text(CLARO_SVG)
        path = cls.root / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        # El ejemplo trae su hoja real desde el 2026-11-28; aquí se parte de un proyecto sin hoja y las clases que
        # la necesitan añaden la de prueba (add_brand_sheet).
        cfg.get("brand", {}).pop("sheet", None)
        (cls.root / "marca.json").unlink(missing_ok=True)
        compose = cfg["profiles"][PROFILE]["compose"]
        compose["fields"] = ["title1", "subtitle"]  # los huecos de ELEMENTS_SVG (el ejemplo real solo lleva `lema`)
        compose["templates"] = {"claro": {"template": "plantillas/claro.svg", "fields": ["title1"]}}
        compose["templatesDir"] = "plantillas-extra"
        path.write_text(json.dumps(cfg))

    @classmethod
    def prepare(cls):
        """Hook: submit orders / run the worker before the server starts."""

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "browser", None):
            cls.browser.close()
        if getattr(cls, "srv", None):
            cls.srv.shutdown()
            cls.srv.server_close()
        cls.nograde.stop()
        cls.env.stop()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def submit(cls, key=KEY, profile=PROFILE, count=2, work=True, **extra):
        order = {"key": key, "profile": profile, "prompt": "A test scene. The image is completely textless.",
                 "seed": 3, "count": count}
        order.update(extra)
        order = {k: v for k, v in order.items() if v is not None}  # `prompt=None`: a brand order sends none
        f = cls.tmp / ("order-%s.json" % key.replace("/", "-"))
        f.write_text(json.dumps(order))
        run_cli("order", "submit", PROJECT, str(f))
        if work:
            run_cli("work")

    def setUp(self):
        self.page = self.browser.new_page()
        self.browser.take_problems()
        self.addCleanup(self.close_page)

    def close_page(self):
        self.shut(self.page)

    def shut(self, page):
        """Closes the tab itself and forgets it."""
        page.close()
        if page in self.browser.pages:
            self.browser.pages.remove(page)

    def replace_page(self, width, height):
        """Closes the current tab and opens one with that size."""
        self.shut(self.page)
        self.page = self.browser.new_page(width=width, height=height)

    # helpers ---------------------------------------------------------------------------------------------------
    def open(self, route="/", wait="document.querySelector('#main h1')"):
        self.page.goto("http://127.0.0.1:%d/ui/index.html#%s" % (self.port, route))
        self.page.wait(wait)

    def set_language(self, lang):
        """Loads the interface and picks `lang` in its selector. Writing the saved language by hand loses a race: the
        page saves its own once its texts arrive."""
        self.open("/")
        self.js("(() => { const s = document.getElementById('lang'); s.value = %s;"
                " s.dispatchEvent(new Event('change')); })()" % json.dumps(lang))
        self.page.wait("document.documentElement.lang === %s && localStorage.getItem('gvig.lang') === %s"
                       % (json.dumps(lang), json.dumps(lang)))

    def js(self, expression):
        return self.page.evaluate(expression)

    def click(self, selector):
        self.page.wait("document.querySelector(%s)" % json.dumps(selector))
        self.js("document.querySelector(%s).click()" % json.dumps(selector))

    def no_problems(self):
        self.page.pump(0.3)
        # a preview lives only while its entry runs: asking for it just as the entry ends is a 404 by design (a race
        # Firefox reported in NewOrderScreen on 2026-12-05)
        self.assertEqual([p for p in self.browser.take_problems() if not PREVIEW_GONE.search(p)], [])

    def api(self, method, path, body=None):
        return self.js("fetch(%s, {method: %s, headers: {'Content-Type': 'application/json'}, body: %s}).then(r => r.json())"
                       % (json.dumps(path), json.dumps(method), json.dumps(json.dumps(body)) if body is not None else "undefined"))


class Browse(UiBase):
    """Projects, a project's tabs and filters, language and theme."""

    @classmethod
    def prepare(cls):
        cls.submit("fondos/uno", count=1, work=False)
        cls.submit("redes/dos", profile="social", count=1, work=False)
        run_cli("work")

    def test_project_cards_are_links_and_their_meta_is_spaced(self):
        self.open("/", "document.querySelector('a.project-card')")
        self.assertEqual(self.js("document.querySelector('a.project-card').getAttribute('href')"), "#/p/tarkor/pedidos")
        gap = self.js("""(() => { const s = document.querySelectorAll('.project-card .meta span');
            const a = s[0].getBoundingClientRect(), b = s[1].getBoundingClientRect();
            return b.top >= a.bottom - 1 ? 99 : b.left - a.right; })()""")  # wrapped onto another line counts as apart
        self.assertGreaterEqual(gap, 4, "the spans of .meta touch each other")
        self.click("a.project-card")
        self.page.wait("location.hash === '#/p/tarkor/pedidos' && document.querySelector('.order-row')")
        self.no_problems()

    def test_tabs_navigate_and_paint(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('.order-row')")
        self.click("nav.tabs a[href='#/p/tarkor/piezas']")
        perfiles = len(json.loads((self.root / "galivelop-images.json").read_text(encoding="utf-8"))["profiles"])
        self.page.wait("document.querySelectorAll('.piece-card').length === %d" % perfiles)  # one card per profile
        self.assertEqual(self.js("document.querySelector('nav.tabs a[aria-current=page]').textContent"), "Piezas")
        self.click("nav.tabs a[href='#/p/tarkor/marca']")
        self.page.wait("document.querySelector('.check-list .check-item')")  # sin hoja se abre en «Comprobación»
        self.assertIn("bien", self.js("document.querySelector('#tab-panel section b').textContent"))
        self.click("#sub-hoja")
        self.page.wait("document.querySelector('[data-card=no-sheet]')")
        self.assertGreaterEqual(self.js("document.querySelectorAll('.swatch').length"), 3)
        self.click("nav.tabs a[href='#/p/tarkor/pedidos']")
        self.page.wait("document.querySelector('.order-row')")
        self.no_problems()

    def test_filters(self):
        self.open("/p/tarkor/pedidos", "document.querySelectorAll('.order-row').length === 2")
        self.js("(() => { const s = document.getElementById('f-profile'); s.value = 'social'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelectorAll('.order-row').length === 1 && document.querySelector('.order-row .key').textContent === 'redes/dos'")
        self.js("(() => { const s = document.getElementById('f-state'); s.value = 'chosen'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelector('.order-list .empty')")
        self.js("(() => { for (const id of ['f-profile', 'f-state']) { const s = document.getElementById(id); s.value = ''; s.dispatchEvent(new Event('change')); } })()")
        self.page.wait("document.querySelectorAll('.order-row').length === 2")
        self.no_problems()

    def test_order_rows_are_links_with_a_thumbnail(self):
        self.open("/p/tarkor/pedidos", "document.querySelectorAll('.order-row').length === 2")
        self.assertTrue(self.js("[...document.querySelectorAll('.order-row')].every(a => a.getAttribute('href').startsWith('#/p/tarkor/o/'))"))
        self.page.wait("[...document.querySelectorAll('.order-row img.thumb')].every(i => i.complete && i.naturalWidth > 0)")
        self.click(".order-row[aria-label='fondos/uno @ og']")
        self.page.wait("document.querySelector('.gallery .attempt')")
        self.assertEqual(self.js("document.querySelector('h1').textContent"), "fondos/uno")
        self.no_problems()

    def test_new_order_buttons_open_the_panel_with_the_profile(self):
        self.open("/p/tarkor/piezas", "document.querySelector('.piece-card')")
        self.click(".piece-card[data-profile=square] button[data-slot=new-order]")
        self.page.wait("document.querySelector('dialog.new-order[open]')")
        self.assertEqual(self.js("document.getElementById('no-profile').value"), "square")
        self.js("document.querySelector('dialog.new-order button[type=button]:not(.btn-icon)').click()")
        self.page.wait("!document.querySelector('dialog.new-order')")
        self.no_problems()

    def test_language_and_theme(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('.order-row')")
        self.js("(() => { const s = document.getElementById('lang'); s.value = 'en'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelector('nav.tabs a').textContent === 'Orders'")
        self.js("(() => { const s = document.getElementById('theme'); s.value = 'dark'; s.dispatchEvent(new Event('change')); })()")
        self.assertEqual(self.js("document.documentElement.dataset.theme"), "dark")
        self.js("(() => { const s = document.getElementById('theme'); s.value = 'light'; s.dispatchEvent(new Event('change')); })()")
        self.assertEqual(self.js("document.documentElement.dataset.theme"), "light")
        self.js("(() => { const s = document.getElementById('lang'); s.value = 'es'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelector('nav.tabs a').textContent === 'Pedidos'")
        self.js("localStorage.removeItem('gvig.theme')")
        self.no_problems()

    def test_help_and_unknown_route(self):
        self.open("/", "document.querySelector('a.project-card')")
        self.click("#help")
        self.page.wait("document.querySelector('#shortcuts[open] dt')")
        self.page.key("Escape")
        self.page.wait("!document.querySelector('#shortcuts[open]')")
        self.open("/nada/por/aqui", "document.querySelector('.empty a.btn')")
        self.no_problems()



def order_route(key, profile=PROFILE):
    return "/p/%s/o/%s/%s" % (PROJECT, profile, quote(key, safe=""))


class OrderPages(UiBase):
    """Helpers to open an order and press its buttons; `ORDER_PROFILE` is the profile of the orders."""

    ORDER_PROFILE = PROFILE

    def order(self, key):
        self.open(order_route(key, self.ORDER_PROFILE), "document.querySelectorAll('.gallery .attempt[data-kind=attempt]').length >= 2")
        self.page.wait("[...document.querySelectorAll('.gallery img')].every(i => i.complete && i.naturalWidth > 0)")

    def data(self, key):
        return self.api("GET", "/api/projects/%s/orders/%s/%s" % (PROJECT, self.ORDER_PROFILE, quote(key, safe="")))

    def card(self, n):
        return ".gallery .attempt[data-attempt='%d']" % n

    def pressed(self, n, cls):
        return "document.querySelector(\"%s %s\").getAttribute('aria-pressed') === 'true'" % (self.card(n), cls)

    def hold(self, ending):
        """Retains the requests whose path ends in ``ending`` (kept in ``__held``) until ``__release()``."""
        self.js("""(() => { window.__held = []; let open = false; const real = window.fetch.bind(window);
            window.fetch = (u, o) => open || !new URL(String(u), location.href).pathname.endsWith(%s) ? real(u, o)
                : new Promise((ok) => window.__held.push(() => ok(real(u, o))));
            window.__release = () => { open = true; window.__held.forEach((f) => f()); }; })()""" % json.dumps(ending))

    def press(self, selector, text=None):
        """Clicks the button inside ``selector`` whose text contains ``text``."""
        self.js("""(() => { const root = document.querySelector(%s);
            const b = [...root.querySelectorAll('button, a')].find(x => x.textContent.includes(%s));
            if (!b) throw new Error('no button ' + %s); b.click(); })()""" % (
            json.dumps(selector), json.dumps(text or ""), json.dumps(text)))


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class NextStepStrip(OrderPages):
    """0.10.0 §2.7: the strip of steps of a brand order. One order per scenario."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)
        cls.sheet_steps("cover", ["crop"])
        cls.sheet_steps("icon", ["matte", "trace"], chroma=None)
        path = cls.root / "marca.json"  # a type that is cropped on a profile without composition: it can save in place
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["pieceTypes"]["cut"] = dict(sheet["pieceTypes"]["icon"], workshop=["crop"])
        path.write_text(json.dumps(sheet), encoding="utf-8")

    @classmethod
    def sheet_steps(cls, piece, workshop, **fields):
        """Sets the workshop of a piece type; a field given as None is removed."""
        path = cls.root / "marca.json"
        sheet = json.loads(path.read_text(encoding="utf-8"))
        spec = sheet["pieceTypes"][piece]
        spec.update(fields, workshop=workshop)
        for name in [k for k, v in fields.items() if v is None]:
            del spec[name]
        path.write_text(json.dumps(sheet), encoding="utf-8")

    @classmethod
    def prepare(cls):
        for key in ("portada/sin", "portada/crop", "portada/entrega"):
            cls.submit(key, count=2, seed=500, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        cls.submit("iconos/halo", profile="social", count=2, seed=500, mode="brand", piece="icon", subject=SUBJECT, prompt=None)
        cls.submit("iconos/derivado", profile="social", count=2, seed=500, mode="brand", piece="cut", subject=SUBJECT, prompt=None)

    def states(self):
        return self.js("[...document.querySelectorAll('.next-steps li')].map(l => l.dataset.step + ':' + l.dataset.state).join(' ')")

    def primary(self):
        return self.js("[...document.querySelectorAll('.next-steps .btn-primary')].map(b => b.dataset.go).join(' ')")

    def focused(self):
        return self.js("document.activeElement.dataset.go || document.activeElement.dataset.attempt || ''")

    def choose_first(self):
        self.js("document.querySelector(%s).dispatchEvent(new KeyboardEvent('keydown', {key: 'e', bubbles: true}))" % json.dumps(self.card(1)))
        self.page.wait("document.querySelector('.next-steps li[data-step=choose][data-state=done]')")

    def test_without_a_chosen_attempt_the_later_steps_are_disabled_with_their_reason(self):
        self.order("portada/sin")
        self.assertEqual(self.states(), "generate:done choose:current crop:blocked deliver:blocked")
        self.assertEqual(self.primary(), "choose")
        self.assertEqual(self.js("[...document.querySelectorAll('.next-steps [data-go]:disabled')].map(b => b.dataset.go).join(' ')"), "crop deliver")
        self.assertIn("antes hay que elegir un intento", self.js("document.querySelector('.next-steps li[data-step=crop]').textContent"))
        self.assertIn("✓", self.js("document.querySelector('.next-steps [data-go=generate]').textContent"))
        # ←/→ move between the enabled steps, not between the cards of the gallery
        self.js("document.querySelector('.next-steps [data-go=generate]').focus()")
        self.page.key("ArrowRight")
        self.assertEqual(self.focused(), "choose")
        self.page.key("ArrowRight")
        self.assertEqual(self.focused(), "choose")
        self.page.key("ArrowLeft")
        self.assertEqual(self.focused(), "generate")
        self.click(".next-steps [data-go=choose]")
        self.assertRegex(self.focused(), r"^\d+$")
        self.no_problems()

    def test_the_workshop_step_is_the_only_primary_and_crop_opens_the_editor(self):
        self.order("portada/crop")
        self.choose_first()
        self.assertEqual(self.states(), "generate:done choose:done crop:current deliver:done")  # choosing delivers
        self.assertEqual(self.primary(), "crop")
        # with «deliver» also current, the workshop step wins wherever it stands in the list
        self.assertEqual(self.js("import('/ui/js/components/next-step.js').then(m => m.mainStep("
                                 "[{id: 'deliver', state: 'current'}, {id: 'crop', state: 'current'}]).id)"), "crop")
        self.click(".next-steps [data-go=crop]")
        self.page.wait("document.querySelector('dialog[open] .crop-stage, dialog[open] img')")
        self.no_problems()

    def test_the_deliver_step_delivers_the_chosen_attempt_again(self):
        self.order("portada/entrega")
        self.choose_first()
        self.js("""import('/ui/js/api.js').then(async (m) => { window.__chosen = [];
            const get = m.api.order, choose = m.api.choose;
            m.api.order = async (...a) => { const o = await get(...a);
                for (const s of o.steps) if (s.id === 'deliver') s.state = window.__chosen.length ? 'done' : 'current';
                return o; };
            m.api.choose = (...a) => { window.__chosen.push(a[3]); return choose(...a); };
            return true; })""")
        self.press(".gallery-bar", "⟳")
        self.page.wait("document.querySelector('.next-steps li[data-step=deliver][data-state=current]')")
        self.click(".next-steps [data-go=deliver]")
        self.page.wait("window.__chosen.length === 1 && document.querySelector('.next-steps li[data-step=deliver][data-state=done]')")
        self.assertEqual(self.js("window.__chosen"), [self.data("portada/entrega")["chosen"]])
        self.click(".next-steps [data-go=deliver]")  # done: the focus goes to the delivered root
        self.assertEqual(self.js("(document.activeElement.closest('[data-folder]') || {dataset: {}}).dataset.folder || ''"), "root")
        self.no_problems()

    def test_after_the_crop_the_derived_attempt_can_be_chosen(self):
        self.ORDER_PROFILE = "social"
        self.order("iconos/derivado")
        self.choose_first()
        self.click(".next-steps [data-go=crop]")
        self.page.wait("document.querySelector('dialog[open] .crop-box:not([hidden])')")
        self.press("dialog[open]", "Guardar como intento derivado")
        self.page.wait("[...document.querySelectorAll('dialog[open] h2')].some(h => h.textContent.includes('Elegir el recorte'))")
        self.press("dialog[open]", "Elegir el recorte")
        self.page.wait("document.querySelector('dialog[open] .compare')")  # the same replace confirmation as a card
        self.press("dialog[open]", "Sustituir")
        self.page.wait("document.querySelector('.next-steps li[data-step=crop][data-state=done]')")
        self.assertEqual(self.data("iconos/derivado")["chosen"], 3)
        self.no_problems()

    def test_matte_links_to_the_workshop_and_warns_without_chroma(self):
        self.ORDER_PROFILE = "social"
        self.order("iconos/halo")
        self.choose_first()
        self.assertEqual(self.primary(), "matte")
        self.assertEqual(self.js("document.querySelector('.next-steps a[data-go=matte]').getAttribute('href')"),
                         "#/p/%s/marca?src=social%%7Ciconos%%2Fhalo%%7C1&piece=icon&name=halo" % PROJECT)
        self.assertIn("puede dejar halo", self.js("document.querySelector('.next-steps li[data-step=matte]').textContent"))
        self.sheet_steps("icon", ["matte", "trace"], chroma="#00ff00")
        self.press(".gallery-bar", "⟳")  # reloads the order and the sheet
        self.page.wait("!document.querySelector('.next-steps [data-slot=halo]')")
        self.no_problems()


class WorkshopLinked(OrderPages):
    """0.10.0 §2.7: the workshop opened from the strip of an order (`?src=&piece=&name=`). No real step is run: the
    calls are captured in the page and the pieces are seeded on disk."""

    SRC = "social%7Ciconos%2Fhalo%7C1"
    GO = "[...document.querySelectorAll('#brand-shop .shop-action button')].find(b => b.textContent === %s)"

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)
        NextStepStrip.sheet_steps.__func__(cls, "cover", ["crop"])
        NextStepStrip.sheet_steps.__func__(cls, "icon", ["matte", "trace"], chroma="#00ff00")
        path = cls.root / "marca.json"  # a `logo` type with the same steps: it still gets the whole workshop
        sheet = json.loads(path.read_text(encoding="utf-8"))
        sheet["pieceTypes"]["logo"] = sheet["pieceTypes"]["icon"]
        sheet["pieceTypes"]["cover"] = dict(sheet["pieceTypes"]["cover"])
        path.write_text(json.dumps(sheet), encoding="utf-8")

    @classmethod
    def prepare(cls):
        cls.submit("portada/otra", count=1, seed=500, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        cls.submit("iconos/otro", profile="social", count=1, seed=500, mode="brand", piece="icon", subject=SUBJECT, prompt=None)
        cls.submit("iconos/halo", profile="social", count=2, seed=500, mode="brand", piece="icon", subject=SUBJECT, prompt=None)

    def workshop(self, query):
        self.open("/p/%s/marca?s=taller&%s" % (PROJECT, query), "document.querySelector('#brand-shop .shop-step')")

    def linked(self, piece="icon"):
        self.workshop("src=%s&piece=%s&name=halo" % (self.SRC, piece))
        self.page.wait("document.querySelector('#brand-shop input[name=shop-attempt]:checked')")

    def sections(self):
        return self.js("[...document.querySelectorAll('#brand-shop .shop-step')].map(s => s.getAttribute('aria-labelledby').split('-')[1]).join(' ')")

    def capture(self, method, answer):
        self.js("""import('/ui/js/api.js').then(m => { window.__bodies = [];
            m.api.%s = (project, body) => { window.__bodies.push(body); return Promise.resolve(%s); }; return true; })"""
                % (method, json.dumps(answer)))

    def run_step(self, label, n):
        go = self.GO % json.dumps(label)
        self.page.wait("!(%s).disabled" % go)
        self.js("(%s).click(); true" % go)
        self.page.wait("window.__bodies.length === %d" % n)
        return self.js("window.__bodies[%d]" % (n - 1))

    def test_a_piece_shows_only_its_steps_with_its_name_and_chroma(self):
        self.linked()
        self.assertEqual(self.sections(), "name source matte trace save")
        self.assertEqual(self.js("[...document.querySelectorAll('#brand-shop .shop-n')].map(n => n.textContent).join('')"), "01234")
        self.assertEqual(self.js("document.getElementById('shop-name').value"), "halo")
        self.assertEqual(self.js("document.getElementById('shop-bg').value"), "#00ff00")
        self.assertIsNone(self.js("document.getElementById('shop-wtext')"))
        self.no_problems()

    def test_logo_and_a_piece_without_workshop_steps_show_everything(self):
        for piece in ("logo", "cover"):
            self.linked(piece)
            self.assertEqual(self.sections(), "name source matte trace word lock save", piece)
        self.no_problems()

    def test_the_matte_sends_the_link_and_the_background_that_can_be_cleared(self):
        self.linked()
        self.capture("brandMatte", {})
        body = self.run_step("Quitar fondo", 1)
        self.assertEqual(body["link"], {"profile": "social", "key": "iconos/halo", "attempt": 1, "piece": "icon"})
        self.assertEqual(body["source"], {"profile": "social", "key": "iconos/halo", "attempt": 1})
        self.assertEqual(body["background"], "#00ff00")
        self.js("document.getElementById('shop-bg').value = ''")
        self.assertEqual(self.run_step("Quitar fondo", 2)["background"], "")
        self.no_problems()

    def test_the_filtered_source_lists_only_orders_of_the_piece_and_links_each(self):
        self.linked()
        self.assertEqual(self.js("[...document.getElementById('shop-order').options].map(o => o.value).filter(Boolean).sort()"),
                         ["iconos/halo", "iconos/otro"])
        # the other profile only holds an order of another piece: nothing to pick there
        self.js("(() => { const s = document.getElementById('shop-profile'); s.value = %s; s.dispatchEvent(new Event('change')); })()" % json.dumps(PROFILE))
        self.page.wait("document.getElementById('shop-order').disabled && !document.getElementById('shop-order').textContent.includes('Cargando')")
        self.js("(() => { const s = document.getElementById('shop-profile'); s.value = 'social'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.getElementById('shop-order').options.length === 3")
        self.js("(() => { const s = document.getElementById('shop-order'); s.value = 'iconos/otro'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelectorAll('#brand-shop input[name=shop-attempt]').length === 1")
        self.click("#brand-shop input[name=shop-attempt]")
        self.capture("brandMatte", {})
        self.assertEqual(self.run_step("Quitar fondo", 1)["link"], {"profile": "social", "key": "iconos/otro", "attempt": 1, "piece": "icon"})
        self.no_problems()

    def test_a_draft_with_a_wordmark_shows_the_whole_workshop(self):
        shop = paths.project_data_dir(PROJECT) / "brand" / "halo"
        shop.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, shop, ignore_errors=True)
        (shop / "halo-wordmark.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2 2"><path d="M0 0h2v2z"/></svg>')
        self.linked()
        self.page.wait("document.getElementById('shop-wtext')")
        self.assertEqual(self.sections(), "name source matte trace word lock save")
        self.assertEqual(self.js("[...document.querySelectorAll('#brand-shop .shop-n')].map(n => n.textContent).join('')"), "0123456")
        self.no_problems()

    def test_a_trace_only_piece_also_shows_the_matte(self):
        path = self.root / "marca.json"
        before = path.read_text(encoding="utf-8")
        self.addCleanup(path.write_text, before, encoding="utf-8")
        NextStepStrip.sheet_steps.__func__(type(self), "icon", ["trace"])
        self.linked()
        self.assertEqual(self.sections(), "name source matte trace save")
        self.no_problems()

    def test_without_a_piece_nothing_new_is_sent(self):
        self.workshop("src=" + self.SRC)
        self.page.wait("document.querySelector('#brand-shop input[name=shop-attempt]:checked')")
        self.assertTrue(self.js("document.getElementById('shop-bg').closest('.field').hidden"))
        self.capture("brandMatte", {})
        body = self.run_step("Quitar fondo", 1)
        self.assertNotIn("link", body)
        self.assertNotIn("background", body)
        self.no_problems()

    def test_a_partial_save_needs_only_its_pieces_and_links_back_to_the_order(self):
        shop = paths.project_data_dir(PROJECT) / "brand" / "halo"
        shop.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, shop, ignore_errors=True)
        (shop / "halo-emblema-alpha.png").write_bytes(png.rgba_bytes(2, 2, bytes([20, 90, 40, 255]) * 4))
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2 2"><path d="M0 0h2v2z"/></svg>'
        for name in ("emblema.svg", "emblema-mono.svg"):
            (shop / ("halo-" + name)).write_text(svg)
        self.linked()
        self.assertIn("3 de 3", self.js("document.querySelector('#brand-shop .btn-toggle').textContent"))
        files = {k: "/x/halo-" + k for k in ("emblema-alpha.png", "emblema.svg", "emblema-mono.svg")}
        self.capture("brandSave", {"out_dir": "/x", "files": files, "contact_size": None, "overwritten": []})
        self.run_step("Guardar sistema", 1)
        self.page.wait("document.querySelector('#brand-shop [data-slot=back]')")
        self.assertEqual(self.js("document.querySelector('#brand-shop [data-slot=back]').getAttribute('href')"),
                         "#/p/%s/o/social/iconos%%2Fhalo?a=1" % PROJECT)
        self.assertIn("emblema-mono.svg", self.js("document.querySelector('#brand-shop [data-slot=saved]').textContent"))
        self.assertEqual(self.js("document.querySelectorAll('#brand-shop img[src*=contactos]').length"), 0)
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class OrderScreen(OrderPages):
    """The order: attempts, verdicts, choosing, retouching, compare, lightbox, texts, editor. One order per scenario."""

    KEYS = ("fondos/voto", "fondos/elegir", "fondos/comparar", "fondos/retoque", "fondos/textos", "fondos/editor",
            "fondos/volver", "fondos/plantilla", "fondos/guardar", "fondos/atajos", "fondos/estrecho",
            "fondos/deshacer")

    @classmethod
    def prepare(cls):
        for key in cls.KEYS:
            cls.submit(key, count=3 if key == "fondos/deshacer" else 2, work=False, text={"title1": "Titulo", "subtitle": "Sub"})
        run_cli("work")

    def test_cards_show_images_and_metadata(self):
        self.order("fondos/voto")
        self.assertEqual(self.js("document.querySelectorAll('.gallery .attempt').length"), 2)
        self.assertEqual(self.js("document.querySelector('.gallery .attempt .meta .id').textContent"), "q2")
        self.assertTrue(self.js("document.querySelector('.gallery img').naturalWidth > 0"))
        self.no_problems()

    def test_vote_note_and_undo_vote(self):
        key = "fondos/voto"
        self.order(key)
        self.press(self.card(1), "Sí")
        self.page.wait(self.pressed(1, ".btn-yes"))
        self.assertEqual(self.data(key)["attempts"][0]["state"], "candidate")
        self.press(self.card(1), "No")
        self.page.wait("document.querySelector(\".discards [data-discard='1']\")")  # it leaves the gallery for «Descartes»
        self.assertEqual(self.data(key)["attempts"][0]["state"], "discarded")
        self.press(".discards [data-discard='1']", "Recuperar")  # restoring clears the verdict
        self.page.wait("document.querySelector(\"%s\") && !(%s)" % (self.card(1), self.pressed(1, ".btn-no")))
        self.js("""(() => { const i = document.querySelector("%s input.note"); i.value = 'me gusta la luz';
            i.dispatchEvent(new Event('change')); })()""" % self.card(2))
        notes = lambda: [a["note"] for a in self.data(key)["attempts"] if a["id"] == 2]
        deadline = time.monotonic() + 10  # the save is a request: a fixed 0.6 s failed under load (2026-12-06)
        while notes() != ["me gusta la luz"] and time.monotonic() < deadline:
            self.page.pump(0.2)
        self.assertEqual(notes(), ["me gusta la luz"])
        self.no_problems()

    def test_choose_and_undo(self):
        key = "fondos/elegir"
        self.order(key)
        self.press(self.card(2), "Elegir")
        self.page.wait("document.querySelector('.delivered')")
        self.assertEqual(self.data(key)["chosen"], 2)
        self.assertTrue(self.js("document.querySelector('.delivered').textContent.includes('q2')"))
        self.press(".delivered", "Deshacer")
        self.page.wait("!document.querySelector('.delivered')")
        self.assertIsNone(self.data(key)["chosen"])
        self.no_problems()

    def test_undo_forgets_the_waiting_choice_and_a_double_click_undoes_one(self):
        key = "fondos/deshacer"
        self.order(key)
        shown = "document.querySelector('.delivered b') && document.querySelector('.delivered b').textContent === 'q%d'"
        for n in (1, 2):
            self.press(self.card(n), "Elegir")
            self.page.wait(shown % n)
        self.hold("/choose")
        self.press(self.card(3), "Elegir")
        self.page.wait("window.__held.length === 1")
        self.press(self.card(1), "Elegir")  # waits for its turn
        self.js("""(() => { const prev = window.fetch; window.__undo = [];
            window.fetch = (u, o) => new URL(String(u), location.href).pathname.endsWith('/undo')
                ? new Promise((ok) => window.__undo.push(() => ok(prev(u, o)))) : prev(u, o); })()""")
        self.press(".delivered", "Deshacer")
        self.press(".delivered", "Deshacer")
        self.assertEqual(self.js("window.__undo.length"), 1)
        self.js("window.__release()")
        self.page.wait(shown % 3)
        self.js("window.__undo[0]()")
        self.page.wait(shown % 2)
        self.assertEqual(self.data(key)["chosen"], 2)
        self.assertEqual(self.js("window.__held.length"), 1)  # the waiting choice was never sent

    def test_keyboard_shortcuts(self):
        self.order("fondos/atajos")
        self.js("document.querySelector(\"%s\").focus()" % self.card(2))
        self.page.key("ArrowRight")
        self.page.wait("document.activeElement.dataset.attempt === '1'")
        self.page.key("c")
        self.page.wait(self.pressed(1, ".btn-toggle"))
        self.page.key("c")
        self.page.wait("!(%s)" % self.pressed(1, ".btn-toggle"))
        self.page.key("f")
        self.page.wait("document.querySelector('.gallery-bar .btn-toggle').getAttribute('aria-pressed') === 'true'")
        self.page.key("f")
        self.page.key("Enter")
        self.page.wait("document.querySelector('#lightbox[open]')")
        self.assertTrue(self.js("document.getElementById('lightbox-img').getAttribute('src').includes('/attempts/1/image')"))
        self.page.key("Escape")
        self.page.wait("!document.querySelector('#lightbox[open]')")
        self.page.key("q")
        self.page.wait("!document.getElementById('queue-drawer').hidden")
        self.page.key("Escape")
        self.page.wait("document.getElementById('queue-drawer').hidden")
        self.no_problems()

    def test_compare_and_lightbox(self):
        self.order("fondos/comparar")
        self.press(self.card(1), "Comparar")
        self.page.wait("document.querySelector('p.hint')")
        self.press(self.card(2), "Comparar")
        self.page.wait("document.querySelector('section.compare figure img')")
        self.assertEqual(self.js("document.querySelectorAll('section.compare figure').length"), 2)
        before = self.js("document.querySelector('section.compare figcaption b').textContent")
        self.press("section.compare", "Intercambiar")
        self.page.wait("document.querySelector('section.compare figcaption b').textContent !== %s" % json.dumps(before))
        self.press("section.compare", "Cerrar")
        self.page.wait("!document.querySelector('section.compare')")
        self.click(self.card(1) + " button.open")
        self.page.wait("document.querySelector('#lightbox[open]') && document.getElementById('lightbox-img').naturalWidth > 0")
        self.click("#lightbox-close")
        self.page.wait("!document.querySelector('#lightbox[open]')")
        self.no_problems()

    def test_texts_panel_saves_and_recomposes(self):
        key = "fondos/textos"
        self.order(key)
        self.page.wait("document.getElementById('text-title1')")
        self.assertEqual(self.js("document.getElementById('text-title1').value"), "Titulo")
        self.js("""(() => { const i = document.getElementById('text-title1'); i.value = 'Otro';
            i.dispatchEvent(new Event('input')); })()""")
        self.press("section[aria-labelledby=text-h]", "Guardar")
        self.page.wait("document.querySelector('.toast-ok')")
        self.assertEqual(self.data(key)["text"]["title1"], "Otro")
        recompose = "document.querySelector(\"section[aria-labelledby=text-h] .panel-actions button:nth-child(2)\")"
        self.assertTrue(self.js(recompose + ".disabled"))
        self.press(self.card(2), "Elegir")
        self.page.wait("document.querySelector('.delivered')")
        self.page.wait("!" + recompose + ".disabled")
        self.press("section[aria-labelledby=text-h]", "Recomponer")
        self.page.wait("document.querySelectorAll('.toast-ok').length >= 2")
        self.no_problems()

    def test_retouch_queues_more_attempts_with_model_and_template(self):
        key = "fondos/retoque"
        self.order(key)
        self.page.wait("document.getElementById('retouch-model') && document.getElementById('retouch-template')")
        models = self.js("[...document.getElementById('retouch-model').options].filter(o => o.value && !o.disabled).map(o => o.value)")
        self.assertTrue(models, "no allowed model offered")
        self.js("""(() => { const p = document.getElementById('retouch-prompt'); p.value = 'Otra escena. The image is completely textless.';
            p.dispatchEvent(new Event('input'));
            const m = document.getElementById('retouch-model'); m.value = %s; m.dispatchEvent(new Event('change'));
            const t = document.getElementById('retouch-template'); t.value = 'claro'; t.dispatchEvent(new Event('change')); })()""" % json.dumps(models[0]))
        self.press("section[aria-labelledby=retouch-h]", "Otra semilla")
        self.page.wait("document.querySelector('.gallery .attempt[data-kind=entry]')")
        self.assertIn("En cola", self.js("document.querySelector('.gallery .attempt[data-kind=entry]').textContent"))
        queued = [e for e in self.api("GET", "/api/queue") if e["key"] == key and e["state"] == "queued"]
        self.assertEqual(len(queued), 1)
        self.assertEqual(queued[0]["params"].get("model"), models[0])
        self.assertEqual(queued[0].get("template"), "claro")
        self.assertEqual(queued[0]["prompt"][:11], "Otra escena")
        run_cli("work")
        self.press(".gallery-bar", "Actualizar")
        self.page.wait("document.querySelectorAll('.gallery .attempt[data-kind=attempt]').length === 3")
        self.page.wait("[...document.querySelectorAll('.gallery img')].every(i => i.complete && i.naturalWidth > 0)")
        self.no_problems()

    def test_template_selector_recomposes(self):
        key = "fondos/plantilla"
        self.order(key)
        self.js("document.querySelector(\"%s details\").open = true" % self.card(2))
        self.js("(() => { const s = document.getElementById('template-2'); s.value = 'claro'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelector('.toast-ok')")
        self.page.wait("document.getElementById('template-2').value === 'claro' && !document.getElementById('template-2').disabled")
        a = [x for x in self.data(key)["attempts"] if x["id"] == 2][0]
        self.assertEqual(a["compose"]["templateId"], "claro")
        self.no_problems()

    # the editor -------------------------------------------------------------------------------------------------
    def open_editor(self, key, n=2):
        self.order(key)
        self.js("document.querySelector(\"%s details\").open = true" % self.card(n))
        self.press(self.card(n) + " .slot[data-slot=editor]", "Editar")
        self.page.wait("document.querySelector('dialog.editor[open]') && document.querySelectorAll('.ed-box').length === 3")
        self.page.wait("document.querySelector('.ed-img').complete && document.querySelector('.ed-box').style.width")

    def test_editor_moves_a_box_with_the_keyboard_and_applies(self):
        key = "fondos/editor"
        self.open_editor(key)
        self.assertEqual(self.js("document.activeElement.dataset.element"), "title1")
        for _ in range(3):
            self.page.key("ArrowRight")
        self.page.key("ArrowDown", shift=True)
        self.assertEqual(self.js("document.querySelector('.ed-item output').textContent"), "43, 50 · 500×60")
        self.press("dialog.editor", "Aplicar")
        self.page.wait("!document.querySelector('dialog.editor')")
        a = [x for x in self.data(key)["attempts"] if x["id"] == 2][0]
        self.assertEqual(a["compose"]["layout"], {"title1": {"x": 43, "y": 50, "w": 500, "h": 60}})
        self.no_problems()

    def test_editor_on_a_narrow_screen_shows_the_whole_image_and_no_overlap(self):
        # A una columna (≤1000 px), la escena con `overflow: hidden` era un contenedor desplazable: su fila encogía (la
        # imagen salía cortada; a 360 px, 18 px de alto) y la ayuda de debajo pisaba la lista de elementos.
        self.replace_page(768, 900)
        self.open_editor("fondos/estrecho")
        self.page.key("ArrowDown", shift=True)
        box = lambda s: self.js("(() => { const r = document.querySelector(%s).getBoundingClientRect();"
                                " return [r.top, r.bottom, r.height]; })()" % json.dumps(s))
        stage, img, main, side = box(".ed-stage"), box(".ed-img"), box(".ed-main"), box(".ed-side")
        self.assertGreater(img[2], 300)
        self.assertAlmostEqual(stage[2], img[2], delta=1, msg="la escena corta la imagen")
        self.assertAlmostEqual(stage[0], img[0], delta=1, msg="la imagen se desplazó dentro de la escena")
        last = self.js("document.querySelector('.ed-main').lastElementChild.getBoundingClientRect().bottom")
        self.assertLessEqual(last, main[1] + 1, "la ayuda se sale de su columna")
        self.assertLessEqual(main[1], side[0], "la ayuda pisa la lista de elementos")
        self.no_problems()

    # Sondeo de maquetación: la página no se desplaza a lo ancho, nada visible sale del ancho de la ventana y ningún
    # elemento en flujo pisa a su hermano siguiente. Devuelve la lista de problemas legibles.
    FIT_PROBE = r"""(() => {
      const W = innerWidth, out = [];
      const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + [...e.classList].map(c => '.' + c).join('');
      const shown = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
        return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('.sr-only'); };
      if (document.documentElement.scrollWidth > W + 1) out.push('página ' + document.documentElement.scrollWidth + ' px de ancho');
      const clipped = e => { for (let a = e.parentElement; a; a = a.parentElement) {
        const o = getComputedStyle(a).overflowX; if (o !== 'visible') return true; } return false; };
      const side = (e, n) => !n || ['absolute', 'fixed'].includes(getComputedStyle(n).position) ||
        ['absolute', 'fixed'].includes(getComputedStyle(e).position);
      const overlap = (r, q) => Math.min(r.right, q.right) - Math.max(r.left, q.left) > 2 &&
        Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 2;
      for (const e of document.querySelectorAll('body *')) {   // una sola pasada por el DOM
        if (!shown(e)) continue;
        const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
        if ((r.right > W + 1 || r.left < -1) && !clipped(e)) out.push(name(e) + ' sale del ancho (' + Math.round(r.left) + '..' + Math.round(r.right) + ')');
        // un hermano siguiente en flujo no lo pisa
        const n = e.nextElementSibling;
        if (n && shown(n) && cs.display !== 'contents' && !side(e, n) && overlap(r, n.getBoundingClientRect()))
          out.push(name(e) + ' pisa a ' + name(n));
        // contenido que se sale de su caja y pisa al hermano siguiente de la caja
        const p = e.parentElement, pn = p && p.nextElementSibling;
        if (pn && shown(pn) && getComputedStyle(p).overflowY === 'visible' && !side(e, pn) && overlap(r, pn.getBoundingClientRect()))
          out.push(name(e) + ' se sale de ' + name(p) + ' y pisa a ' + name(pn));
        // cajas que recortan (hidden/clip) con contenido más alto que ellas: algo queda cortado
        if (e.clientHeight > 2 && (cs.overflowY === 'hidden' || cs.overflowY === 'clip') && e.scrollHeight > e.clientHeight + 2)
          out.push(name(e) + ' corta su contenido (' + e.scrollHeight + ' > ' + e.clientHeight + ')');
        // cajas con `overflow: auto/scroll` cuyo contenido se sale a lo ancho (salvo las pestañas, que se desplazan a propósito)
        if (['auto', 'scroll'].includes(cs.overflowX) && e.scrollWidth > e.clientWidth + 1 && !e.matches('.tabs'))
          out.push(name(e) + ' se desplaza a lo ancho (' + e.scrollWidth + ' > ' + e.clientWidth + ')');
      }
      return [...new Set(out)].slice(0, 12);
    })()"""

    def test_the_fit_probe_sees_what_sticks_out_of_an_auto_overflow_box(self):
        # (el hijo se estiliza por CSSOM: la CSP no deja `style=""` en el HTML)
        self.open("/", "document.querySelector('a.project-card')")
        self.js("""(() => { const d = document.createElement('div'); d.id = 'probe-box'; d.style.cssText = 'overflow:auto;width:100px';
            const c = document.createElement('div'); c.style.cssText = 'width:300px;height:10px';
            d.append(c); document.body.append(d); return true; })()""")
        self.assertEqual([p for p in self.js(self.FIT_PROBE) if "probe-box" in p], ["div#probe-box se desplaza a lo ancho (300 > 100)"])

    def test_main_screens_fit_at_360_768_and_1280(self):
        # Retro R2 (2026-11-13): la imagen cortada del editor solo se vio a mano; este barrido hace de red a tres anchos.
        screens = [
            ("proyectos", lambda: self.open("/", "document.querySelector('a.project-card')")),
            ("pedidos", lambda: self.open("/p/tarkor/pedidos", "document.querySelector('a.order-row')")),
            ("piezas", lambda: self.open("/p/tarkor/piezas", "document.querySelector('.piece-card')")),
            ("pedido", lambda: self.order("fondos/voto")),
            ("nuevo pedido", lambda: (self.open("/p/tarkor/piezas", "document.querySelector('.piece-card')"),
                                      self.click(".piece-card button[data-slot=new-order]"),
                                      self.page.wait("document.querySelector('dialog.new-order[open]')"))),
            ("atajos", lambda: (self.open("/", "document.querySelector('a.project-card')"), self.click("#help"),
                                self.page.wait("document.querySelector('#shortcuts[open] dt')"))),
            ("editor", lambda: self.open_editor("fondos/estrecho")),
        ]
        for width in (360, 768, 1280):
            self.replace_page(width, 800)
            for label, go in screens:
                with self.subTest(width=width, screen=label):
                    try:
                        go()
                        self.page.pump(0.2)
                        self.assertEqual(self.js(self.FIT_PROBE), [])
                    finally:   # un diálogo modal abierto inutilizaría las pantallas siguientes
                        self.js("document.querySelectorAll('dialog[open]').forEach(d => d.close())")
        self.no_problems()

    def test_editor_goes_back_to_the_template(self):
        key = "fondos/volver"  # its own order: the tests of a class run in name order
        self.open_editor(key)
        for _ in range(3):
            self.page.key("ArrowRight")
        self.press("dialog.editor", "Aplicar")
        self.page.wait("!document.querySelector('dialog.editor')")
        self.open_editor(key)
        self.assertEqual(self.js("document.querySelector('.ed-item output').textContent"), "43, 40 · 500×60")
        self.press("dialog.editor", "Volver")
        self.page.wait("!document.querySelector('dialog.editor')")
        a = [x for x in self.data(key)["attempts"] if x["id"] == 2][0]
        self.assertEqual(a["compose"].get("layout") or {}, {})
        self.no_problems()

    def test_editor_saves_a_template_that_shows_up_in_the_selector(self):
        key = "fondos/guardar"
        self.open_editor(key)
        self.page.key("ArrowLeft")
        self.press("dialog.editor", "Guardar como")
        self.page.wait("document.querySelector('dialog.editor-save[open]')")
        self.js("""(() => { const i = document.getElementById('ed-name'); i.value = 'Mal Nombre';
            document.querySelector('dialog.editor-save form').requestSubmit(); })()""")
        self.page.wait("document.getElementById('ed-name-error').textContent")
        self.js("""(() => { const i = document.getElementById('ed-name'); i.value = 'movida';
            document.querySelector('dialog.editor-save form').requestSubmit(); })()""")
        self.page.wait("!document.querySelector('dialog.editor-save') && !document.querySelector('dialog.editor')")
        self.page.wait("document.querySelector(\"#template-1 option[value=movida]\")")
        listed = self.api("GET", "/api/projects/%s/profiles/%s/templates" % (PROJECT, PROFILE))
        self.assertIn("movida", [t["id"] for t in listed])
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class CropScreen(OrderPages):
    """The crop editor on `social` (1280x640, no compose); `og` composes and is blocked."""

    ORDER_PROFILE = "social"
    KEYS = ("fondos/recorte", "fondos/recorte-libre", "fondos/recorte-repetir")

    @classmethod
    def prepare(cls):
        for key in cls.KEYS:
            cls.submit(key, profile="social", count=2, work=False)
        cls.submit("fondos/recorte-og", count=2, work=False)
        run_cli("work")

    def open_crop(self, key, n=2):
        self.order(key)
        self.js("document.querySelector(\"%s details\").open = true" % self.card(n))
        self.press(self.card(n), "Recortar")
        self.page.wait("document.querySelector('dialog.crop[open]') && !document.querySelector('.crop-box').hidden"
                       " && document.querySelector('.crop-box').style.width")

    def crop_box(self):
        return self.js("[...document.querySelectorAll('.crop-nums input')].map(i => Number(i.value))")

    def test_crop_moves_the_box_with_the_arrows_and_saves_a_derived_attempt(self):
        key = "fondos/recorte"
        self.open_crop(key)
        self.assertEqual(self.js("document.activeElement.className"), "crop-box")
        self.js("document.querySelector('input[name=crop-grid][value=\"2\"]').click()")
        self.page.wait("document.querySelector('[data-cell=\"1\"]')")
        self.js("document.querySelector('[data-cell=\"1\"]').click()")
        x0, y0, x1, y1 = self.crop_box()
        self.assertEqual((x0, y0), (0, 0))
        self.assertEqual(self.js("document.activeElement.className"), "crop-box")
        self.page.key("ArrowRight")  # mover, paso 10 px
        self.assertEqual(self.crop_box(), [10, 0, x1 + 10, y1])
        self.js("document.querySelector('input[name=crop-mode][value=size]').click(); document.querySelector('.crop-box').focus()")
        self.page.key("ArrowDown")  # tamaño: con la proporción bloqueada también cambia el ancho
        b = self.crop_box()
        self.assertEqual(b[1], 0)
        self.assertEqual(b[3], y1 + 10)
        self.assertEqual(self.js("document.querySelector('.crop-preview').width > 0"), True)
        self.press("dialog.crop", "Guardar como intento derivado")
        self.page.wait("!document.querySelector('dialog.crop')", timeout=60)  # saving writes an image; slow under load
        derived = [a for a in self.data(key)["attempts"] if a.get("derivedFrom")]
        self.assertEqual(len(derived), 1)
        self.assertEqual(derived[0]["derivedFrom"]["box"], b)
        self.assertEqual(derived[0]["derivedFrom"]["attempt"], 2)
        self.page.wait("document.querySelector(\".gallery .attempt .badges\") && document.body.textContent.includes('Recorte de q2')")
        self.no_problems()

    def test_crop_is_blocked_with_its_reason_when_the_profile_composes(self):
        self.open(order_route("fondos/recorte-og", PROFILE), "document.querySelectorAll('.gallery .attempt[data-kind=attempt]').length >= 2")
        self.page.wait("[...document.querySelectorAll('.gallery img')].every(i => i.complete && i.naturalWidth > 0)")
        self.js("document.querySelector(\"%s details\").open = true" % self.card(2))
        self.press(self.card(2), "Recortar")
        self.page.wait("document.querySelector('dialog.crop[open]') && !document.querySelector('.crop-box').hidden")
        self.assertIn("Este perfil compone texto y logo", self.js("document.querySelector('dialog.crop .crop-compose:not([hidden])').textContent"))
        self.assertTrue(self.js("[...document.querySelectorAll('dialog.crop button')].find(b => b.textContent.includes('Guardar como')).disabled"))
        self.press("dialog.crop", "Llevar a otro pedido")  # sigue disponible para elegir otro perfil
        self.js("(() => { const s = document.getElementById('crop-to-profile'); s.value = 'social'; s.dispatchEvent(new Event('change', {bubbles: true})); })()")
        self.page.wait("!document.querySelector('dialog.crop .crop-compose:not([hidden])')")
        self.no_problems()

    def test_crop_blocks_a_box_outside_the_image_with_its_reason_and_frees_the_ratio(self):
        key = "fondos/recorte-libre"
        self.open_crop(key)
        _, _, x1, y1 = self.crop_box()
        self.js("""(() => { const i = document.querySelector('.crop-nums input[data-field=x1]');
            i.value = %d; i.dispatchEvent(new Event('change', {bubbles: true})); })()""" % (x1 + 500))
        self.page.wait("document.querySelector('dialog.crop [role=status]:not([hidden])')")
        self.assertTrue(self.js("[...document.querySelectorAll('dialog.crop button')].find(b => b.textContent.includes('Guardar como')).disabled"))
        self.assertIn("sale de la imagen", self.js("document.querySelector('dialog.crop .notice-warn:not([hidden])').textContent"))
        self.js("document.querySelector('input[name=crop-ratio][value=\"0\"]').click()")
        self.js("""(() => { const i = document.querySelector('.crop-nums input[data-field=x1]');
            i.value = %d; i.dispatchEvent(new Event('change', {bubbles: true}));
            const j = document.querySelector('.crop-nums input[data-field=y1]');
            j.value = %d; j.dispatchEvent(new Event('change', {bubbles: true})); })()""" % (x1 - 3, y1))
        self.page.wait("![...document.querySelectorAll('dialog.crop button')].find(b => b.textContent.includes('Guardar como')).disabled")
        self.no_problems()

    def set_field(self, name, value):
        self.js("""(() => { const i = document.querySelector('.crop-nums input[data-field=%s]'); i.focus();
            i.value = %s; i.dispatchEvent(new Event('change', {bubbles: true})); })()""" % (name, value))

    def save_disabled(self):
        return self.js("[...document.querySelectorAll('dialog.crop button')].find(b => b.textContent.includes('Guardar como')).disabled")

    def pick_destination(self, profile):
        self.press("dialog.crop", "Llevar a otro pedido")
        self.js("(() => { const s = document.getElementById('crop-to-profile'); s.value = %s; s.dispatchEvent(new Event('change', {bubbles: true})); })()"
                % json.dumps(profile))

    def test_save_waits_while_the_destination_panel_changes_the_ratio(self):
        self.open_crop("fondos/recorte-libre")
        self.assertFalse(self.save_disabled())
        self.pick_destination("square")  # 1:1: la caja sigue al destino, no al perfil del pedido
        self.assertTrue(self.save_disabled())
        self.assertIn("1024", self.js("document.getElementById('crop-output').textContent"))
        self.no_problems()

    def test_closing_the_destination_panel_goes_back_to_the_ratio_of_the_order(self):
        self.open_crop("fondos/recorte-libre")
        self.pick_destination("square")
        x0, y0, x1, y1 = self.crop_box()
        self.assertEqual(x1 - x0, y1 - y0)
        self.press("dialog.crop", "Llevar a otro pedido")  # cierra el panel
        x0, y0, x1, y1 = self.crop_box()
        self.assertEqual(x1 - x0, 2 * (y1 - y0))
        self.assertFalse(self.save_disabled())
        self.no_problems()

    def test_repeat_lists_only_the_originals_of_the_source_batch(self):
        key = "fondos/recorte-repetir"
        self.open()  # una página del mismo origen para llamar a la API antes de abrir el pedido
        res = self.api("POST", "/api/projects/%s/orders/%s/%s/attempts/2/crop" % (PROJECT, self.ORDER_PROFILE, quote(key, safe="")),
                       {"box": [0, 0, 640, 320], "lockRatio": True})
        self.assertEqual(res["attempt"]["id"], 3, res)
        self.open_crop(key, n=3)
        self.page.wait("document.querySelectorAll('#crop-repeat-pick option').length")
        self.assertEqual(self.js("[...document.querySelectorAll('#crop-repeat-pick option')].map(o => o.value)"), ["1"])
        self.no_problems()

    def test_dragging_a_corner_with_the_ratio_locked_keeps_the_ratio_exactly(self):
        self.open_crop("fondos/recorte-libre")
        self.set_field("x1", 101)
        x0, y0, x1, y1 = self.crop_box()
        self.assertEqual((x1 - x0, y1 - y0), (101, 51))
        self.js("""(() => { const img = document.querySelector('.ed-img'); const k = img.clientWidth / img.naturalWidth;
            const hd = document.querySelector('.crop-handle.h-se');
            const ev = (type, x) => hd.dispatchEvent(new PointerEvent(type, {bubbles: true, button: 0, pointerId: 7, clientX: x, clientY: 0}));
            ev('pointerdown', 0); ev('pointermove', 99 * k); ev('pointerup', 99 * k); })()""")
        x0, y0, x1, y1 = self.crop_box()
        self.assertEqual((x1 - x0, y1 - y0), (200, 100))
        self.no_problems()

    def test_a_typed_box_value_keeps_the_keyboard_focus(self):
        self.open_crop("fondos/recorte-libre")
        self.set_field("x1", 300)
        self.assertEqual(self.js("document.activeElement.dataset.field"), "x1")
        self.assertEqual(self.js("document.activeElement.value"), "300")
        self.no_problems()

    def test_everything_in_the_footer_waits_while_a_request_is_running(self):
        self.open_crop("fondos/recorte-libre")
        self.js("window.fetch = () => new Promise(() => {})")  # la petición no termina
        self.press("dialog.crop", "Guardar como intento derivado")
        self.page.wait("document.getElementById('crop-to-profile').disabled")
        self.assertTrue(self.js("document.getElementById('crop-to-key').disabled"))
        self.assertTrue(self.js("document.getElementById('crop-step').disabled"))

    def test_the_handles_have_room_inside_the_stage(self):
        self.open_crop("fondos/recorte-libre")
        self.assertTrue(self.js("""(() => { const s = document.querySelector('.crop-stage').getBoundingClientRect();
            const hd = document.querySelector('.crop-handle.h-nw').getBoundingClientRect();
            return hd.left >= s.left && hd.top >= s.top; })()"""))
        self.no_problems()


class NewOrderScreen(UiBase):
    @classmethod
    def prepare(cls):
        cls.submit("fondos/previo", count=1, work=True)

    def test_create_an_order_from_the_panel(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('.order-row')")
        self.click("button[data-slot=new-order]")
        self.page.wait("document.querySelector('dialog.new-order[open]') && document.getElementById('no-copy')")
        self.assertTrue(self.js("document.getElementById('no-mode-brand').disabled"))  # no sheet: brand is off and free is the default
        self.assertTrue(self.js("document.getElementById('no-mode-free').checked"))
        # an invalid key and an empty prompt are refused without leaving
        self.js("document.querySelector('dialog.new-order form').requestSubmit()")
        self.page.wait("!document.getElementById('no-error').hidden")
        self.js("""(() => { const set = (id, v) => { const e = document.getElementById(id); e.value = v;
            e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); };
            set('no-key', 'fondos/nuevo'); set('no-prompt', 'Algo nuevo. The image is completely textless.');
            set('no-seed', '7'); set('no-count', '2'); })()""")
        self.js("document.querySelector('dialog.new-order form').requestSubmit()")
        self.page.wait("location.hash === '#/p/tarkor/o/og/fondos%2Fnuevo'")
        self.page.wait("document.querySelectorAll('.gallery .attempt[data-kind=entry]').length === 2")
        self.click(".queue-pill")
        self.page.wait("document.querySelectorAll('#queue-drawer .queue-entry').length >= 2")
        self.assertIn("fondos/nuevo", self.js("document.querySelector('#queue-drawer .queue-entry').textContent"))
        run_cli("work")
        self.page.wait("document.querySelectorAll('.gallery .attempt[data-kind=attempt]').length === 2", timeout=20)
        self.no_problems()

    def test_copy_from_fills_the_form(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('.order-row')")
        self.click("button[data-slot=new-order]")
        self.page.wait("!document.getElementById('no-copy').closest('.field').hidden")
        self.js("(() => { const s = document.getElementById('no-copy'); s.value = 'fondos/previo'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.getElementById('no-prompt').value.includes('test scene')")
        self.assertEqual(self.js("document.getElementById('no-text-title1').value"), "")
        self.no_problems()


class QueueDrawer(UiBase):
    def setUp(self):
        run_cli("queue", "clear")
        for n in range(3):
            self.submit("fila/p%d" % n, count=1, work=False)
        super().setUp()

    ORDER = ("JSON.stringify([...document.querySelectorAll('#queue-drawer .queue-entry .who')]"
             ".map(w => w.textContent.split(' · ')[1].split(' @ ')[0])) === %s")

    def order_is(self, *keys):
        return self.ORDER % json.dumps(json.dumps(list(keys), separators=(",", ":")))

    def test_move_and_clear(self):
        self.open("/", "document.querySelector('.queue-pill')")
        self.page.wait("document.querySelector('.queue-pill').textContent.includes('3 en cola')")
        self.click(".queue-pill")
        self.page.wait("document.querySelectorAll('#queue-drawer .queue-entry').length === 3")
        self.page.wait(self.order_is("fila/p0", "fila/p1", "fila/p2"))
        self.click("#queue-drawer .queue-entry:nth-child(2) [data-fid^=top-]")
        self.page.wait(self.order_is("fila/p1", "fila/p0", "fila/p2"))
        self.click("#queue-drawer .queue-entry:nth-child(2) [data-fid^=down-]")
        self.page.wait(self.order_is("fila/p1", "fila/p2", "fila/p0"))
        self.click("#queue-drawer .queue-entry:nth-child(3) [data-fid^=up-]")
        self.page.wait(self.order_is("fila/p1", "fila/p0", "fila/p2"))
        # cancelling the confirmation keeps everything
        self.click("[data-fid=clear-all]")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.click("dialog.confirm button:not(.btn-danger)")
        self.page.wait("!document.querySelector('dialog.confirm')")
        self.assertEqual(len([e for e in self.api("GET", "/api/queue") if e["state"] == "queued"]), 3)
        self.click("[data-fid=clear-all]")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.click("dialog.confirm button.btn-danger")
        self.page.wait("!document.querySelector('dialog.confirm')")
        self.page.wait("document.querySelectorAll('#queue-drawer .queue-entry').length === 0")
        self.assertEqual([e for e in self.api("GET", "/api/queue") if e["state"] == "queued"], [])
        self.no_problems()


    def test_pause_and_resume(self):
        """R1, leve: the drawer pauses and resumes the queue; the pill says so, also after a poll."""
        self.addCleanup(run_cli, "queue", "resume")  # the mark lives in the shared data folder
        self.open("/", "document.querySelector('.queue-pill')")
        self.click(".queue-pill")
        self.page.wait("document.querySelector('[data-fid=pause]')")
        self.assertEqual(self.js("document.querySelector('[data-fid=pause]').getAttribute('aria-pressed')"), "false")
        self.click("[data-fid=pause]")
        self.page.wait("document.querySelector('.queue-pill.is-paused')")
        self.assertIn("en pausa", self.js("document.querySelector('.queue-pill').textContent"))
        self.assertIs(self.api("GET", "/api/health")["paused"], True)
        self.page.wait("document.querySelector('[data-fid=pause]').getAttribute('aria-pressed') === 'true'")
        self.click("[data-fid=pause]")
        self.page.wait("!document.querySelector('.queue-pill.is-paused')")
        self.assertIs(self.api("GET", "/api/health")["paused"], False)
        run_cli("queue", "pause")  # paused from the CLI: the next poll shows it
        self.page.wait("document.querySelector('.queue-pill.is-paused')", timeout=10)
        self.no_problems()

    def test_a_queue_answer_from_before_the_click_does_not_undo_the_pause(self):
        """A GET /api/queue launched before «Pausar cola» and answered after it must not put the old pause back."""
        self.addCleanup(run_cli, "queue", "resume")
        self.open("/", "document.querySelector('.queue-pill')")
        self.assertTrue(self.js("""import('/ui/js/api.js').then(m => { window.__api = m.api; window.__real = m.api.queueState;
            window.__pending = []; m.api.queueState = () => new Promise(res => window.__pending.push(res)); return true; })"""))
        # refreshNow() asks for the queue synchronously, so the resolver pushed during that call is the old answer;
        # any other pending one comes from the poll timer and is not the one to hold back
        self.assertTrue(self.js("""import('/ui/js/queue-poll.js').then(m => { const n = window.__pending.length; window.__poll = m.refreshNow();
            window.__old = window.__pending[n]; return window.__pending.length === n + 1 && typeof window.__old === 'function'; })"""))
        self.assertTrue(self.js("typeof window.__old === 'function'"))  # the old answer is held back: paused false
        self.click(".queue-pill")
        self.click("[data-fid=pause]")
        self.page.wait("document.querySelector('.queue-pill.is-paused')")
        self.js("window.__pending.filter(res => res !== window.__old).forEach(res => res({entries: [], paused: true})); window.__old({entries: [], paused: false})")  # arrives after the click
        self.assertTrue(self.js("window.__poll.then(() => true)"))  # the first refresh is done, with the stale answer last
        self.js("window.__api.queueState = window.__real; true")
        self.page.pump(0.3)
        self.assertTrue(self.js("!!document.querySelector('.queue-pill.is-paused')"))
        self.assertIs(self.api("GET", "/api/health")["paused"], True)
        self.no_problems()

    def test_a_queue_answer_without_the_header_keeps_the_last_known_pause(self):
        self.addCleanup(run_cli, "queue", "resume")
        self.open("/", "document.querySelector('.queue-pill')")
        run_cli("queue", "pause")
        self.page.wait("document.querySelector('.queue-pill.is-paused')", timeout=10)
        self.assertTrue(self.js("""import('/ui/js/api.js').then(m => { window.__api = m.api; window.__real = m.api.queueState;
            m.api.queueState = async () => ({entries: [], paused: null}); return true; })"""))
        self.assertTrue(self.js("import('/ui/js/queue-poll.js').then(m => m.refreshNow()).then(() => true)"))  # termina con `paused: null`
        self.js("window.__api.queueState = window.__real; true")
        self.page.pump(0.3)
        self.assertTrue(self.js("!!document.querySelector('.queue-pill.is-paused')"))
        self.no_problems()


class BrandShop(UiBase):
    """«Sistema de logo» in the Marca tab: steps stay disabled with their reason until the piece exists, and the origin
    can come from the URL (`?src=profile|key|attempt`). The steps that need the tools (matte on a real flat background,
    rsvg) are covered by tests/test_brand.py and the API tests; no step is run here. This class is also where the browser
    tests of the workshop form live."""

    @classmethod
    def prepare(cls):
        cls.submit("fondos/marca", count=2)

    def disabled(self, text):
        return self.js("""[...document.querySelectorAll('#brand-shop .shop-action')].filter(a => a.textContent.includes(%s))
            .every(a => a.querySelector('button').disabled)""" % json.dumps(text))

    def test_steps_wait_for_their_piece_and_say_why(self):
        self.open("/p/tarkor/marca?s=taller", "document.querySelector('#brand-shop .shop-step')")
        self.assertEqual(self.js("document.querySelectorAll('#brand-shop .shop-step').length"), 7)
        self.assertTrue(self.js("document.getElementById('shop-name').value.toLowerCase().includes('tarkor')"))
        for label in ("Quitar fondo", "Pasar a SVG en color", "Lockup horizontal", "Guardar sistema"):
            self.assertTrue(self.disabled(label), label)
        self.assertIn("intento de origen", self.js("document.querySelector('#brand-shop .shop-why').textContent"))
        self.no_problems()

    def test_the_source_comes_from_the_url_and_enables_the_matte(self):
        src = quote("%s|%s|1" % (PROFILE, "fondos/marca"), safe="")
        self.open("/p/tarkor/marca?src=" + src, "document.querySelector('#brand-shop input[name=shop-attempt]:checked')")
        self.page.wait("![...document.querySelectorAll('#brand-shop .shop-action button')].find(b => b.textContent === 'Quitar fondo').disabled")
        self.assertTrue(self.disabled("Pasar a SVG en color"))  # still needs the matte
        self.no_problems()

    def test_the_wordmark_spacing_is_sent_only_when_the_field_has_a_value(self):
        self.open("/p/tarkor/marca?s=taller", "document.querySelector('#shop-wspacing')")
        self.js("""import('/ui/js/api.js').then(m => { window.__api = m.api; window.__real = m.api.brandWordmark; window.__bodies = [];
            m.api.brandWordmark = (project, body) => { window.__bodies.push(body); return Promise.resolve({}); }; return true; })""")
        self.addCleanup(lambda: self.js("window.__api.brandWordmark = window.__real; true"))
        self.assertEqual(self.js("document.getElementById('shop-wspacing').value"), "")
        self.js("""const f = document.getElementById('shop-wfont'); f.value = 'Inter'; f.dispatchEvent(new Event('input', {bubbles: true})); true""")
        go = """[...document.querySelectorAll('#brand-shop .shop-action button')].find(b => /wordmark/i.test(b.textContent))"""
        self.page.wait("!(%s).disabled" % go)
        self.js("(%s).click(); true" % go)
        self.page.wait("window.__bodies.length === 1")
        self.assertFalse(self.js("'spacing' in window.__bodies[0]"))
        self.js("const s = document.getElementById('shop-wspacing'); s.value = '0.05'; s.dispatchEvent(new Event('input', {bubbles: true})); true")
        self.page.wait("!(%s).disabled" % go)
        self.js("(%s).click(); true" % go)
        self.page.wait("window.__bodies.length === 2")
        self.assertEqual(self.js("window.__bodies[1].spacing"), 0.05)
        self.no_problems()

    def seed_shop(self, slug):
        """A workshop of another brand on disk, with its matte piece; removed when the test ends."""
        shop = paths.project_data_dir(PROJECT) / "brand" / slug
        shop.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, shop, ignore_errors=True)
        (shop / ("%s-emblema-alpha.png" % slug)).write_bytes(png.rgba_bytes(2, 2, bytes([20, 90, 40, 255]) * 4))

    def open_with_shops(self):
        self.open("/p/tarkor/marca?s=taller", "document.querySelector('#brand-shop .btn-toggle')")

    def test_a_name_without_workshop_does_not_adopt_another_brand(self):
        self.seed_shop("portal")
        self.open_with_shops()
        self.assertTrue(self.js("document.getElementById('shop-name').value.toLowerCase().includes('tarkor')"))
        self.assertEqual(self.js("document.querySelectorAll('#brand-shop .shop-img').length"), 0)  # no piece of `portal`
        self.assertTrue(self.disabled("Pasar a SVG en color"))
        self.assertEqual(self.js("document.querySelector('#brand-shop .btn-toggle').getAttribute('aria-pressed')"), "false")
        self.no_problems()

    def test_picking_a_workshop_syncs_the_wordmark_text(self):
        self.seed_shop("portal")
        self.open_with_shops()
        self.assertEqual(self.js("document.getElementById('shop-wtext').value"), self.js("document.getElementById('shop-name').value.toUpperCase()"))
        self.click("#brand-shop .btn-toggle")
        self.page.wait("document.getElementById('shop-name').value === 'portal'")
        self.assertEqual(self.js("document.getElementById('shop-wtext').value"), "PORTAL")
        self.assertEqual(self.js("document.querySelectorAll('#brand-shop .shop-img').length > 0"), True)  # its piece is shown
        self.no_problems()

    def test_picking_a_workshop_keeps_a_text_typed_for_that_name(self):
        self.seed_shop("portal")
        self.open_with_shops()
        self.js("""(() => { const n = document.getElementById('shop-name'); n.value = 'portal'; n.dispatchEvent(new Event('input'));
            const w = document.getElementById('shop-wtext'); w.value = 'EL PORTAL'; w.dispatchEvent(new Event('input')); })()""")
        self.click("#brand-shop .btn-toggle")
        self.page.wait("document.querySelector('#brand-shop .btn-toggle').getAttribute('aria-pressed') === 'true'")
        self.assertEqual(self.js("document.getElementById('shop-wtext').value"), "EL PORTAL")
        self.no_problems()

    def test_a_project_without_brand_dir_cannot_save_there(self):
        self.open("/p/tarkor/marca?s=taller", "document.getElementById('shop-dest')")
        has_dir = self.js("!document.querySelector('#shop-dest option[value=project]').disabled")
        cfg = json.loads((self.root / "galivelop-images.json").read_text(encoding="utf-8"))
        self.assertEqual(has_dir, bool((cfg.get("brand") or {}).get("dir")))

    def test_the_attempt_card_links_to_the_brand_tab(self):
        self.open(order_route("fondos/marca"), "document.querySelector('.gallery .attempt')")
        href = self.js("document.querySelector('.gallery .attempt details a[href*=\"/marca?src=\"]').getAttribute('href')")
        self.assertTrue(href.startswith("#/p/tarkor/marca?src="), href)


def add_brand_sheet(root):
    """The portal sheet (cover → og, icon → social) as the project's brand sheet."""
    sheet = copy.deepcopy(PORTAL)
    sheet["pieceTypes"]["cover"]["profile"] = PROFILE
    sheet["pieceTypes"]["icon"]["profile"] = "social"
    (root / "marca.json").write_text(json.dumps(sheet), encoding="utf-8")
    path = root / "galivelop-images.json"
    cfg = json.loads(path.read_text())
    cfg.setdefault("brand", {})["sheet"] = "marca.json"
    path.write_text(json.dumps(cfg))


class BrandSheetScreen(UiBase):
    """0.7.0 §2.10: the Marca tab with a brand sheet: subtabs with ←/→, the palette by roles, «Probar un sujeto»."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    def selected(self):
        return self.js("document.querySelector('[role=tab][aria-selected=true]').dataset.sub")

    def test_the_subtabs_move_with_the_arrows_and_the_sheet_shows_its_palette(self):
        self.open("/p/tarkor/marca", "document.querySelector('[data-role=paper]')")
        self.assertEqual(self.selected(), "hoja")  # with a sheet it opens there
        self.assertEqual(self.js("document.querySelector('[data-role=paper] code').textContent"), "#fbfcfd")
        self.assertEqual(self.js("document.querySelectorAll('.role-row').length"), 4)
        self.assertEqual(self.js("document.querySelector('[data-sheet=chain]').textContent"), "tarkor")
        self.assertEqual(self.js("document.querySelectorAll('[data-card=pieces] tbody tr').length"), 2)
        self.assertEqual(self.js("document.querySelectorAll('[data-card=pieces] [data-slot=new-order]').length"), 2)
        self.js("document.getElementById('sub-hoja').focus(); true")
        for expected in ("probar", "check", "troubleshooting", "taller", "recursos", "hoja"):
            self.page.key("ArrowRight")
            self.page.wait("document.querySelector('[role=tab][aria-selected=true]').dataset.sub === %s" % json.dumps(expected))
            self.assertIn("s=" + expected, self.js("location.hash"))
            self.assertEqual(self.js("document.activeElement.dataset.sub"), expected)
        self.page.key("ArrowLeft")
        self.page.wait("document.querySelector('[role=tab][aria-selected=true]').dataset.sub === 'recursos'")
        self.assertTrue(self.js("document.querySelector('#subpanel-hoja').hidden"))
        self.assertTrue(self.js("document.querySelector('#brand-shop') !== null"))
        self.no_problems()

    def test_the_check_subtab_lists_the_sheet_rows(self):
        self.open("/p/tarkor/marca?s=check", "document.querySelector('.check-item')")
        self.assertEqual(self.selected(), "check")
        self.page.wait("[...document.querySelectorAll('.check-item code')].some(c => c.textContent === 'sheet.valid')")
        self.no_problems()

    def test_pieces_come_by_piece_type_with_their_profile_inside(self):
        self.open("/p/tarkor/piezas", "document.querySelector('.piece-type .piece-card')")
        self.assertEqual(self.js("document.querySelectorAll('.piece-type').length"), 2)
        self.assertEqual(self.js("document.querySelector('.piece-type[data-piece=cover] .piece-card').dataset.profile"), PROFILE)
        self.no_problems()

    def test_probar_builds_a_prompt_and_checks_a_free_one(self):
        self.open("/p/tarkor/marca?s=probar", "document.getElementById('bp-subject')")
        self.js("(() => { const s = document.getElementById('bp-subject'); s.value = %s; s.dispatchEvent(new Event('input')); })()" % json.dumps(SUBJECT))
        self.js("document.getElementById('bp-piece').value = 'cover'; true")
        self.click("[data-card=prompt] .btn-primary")
        self.page.wait("document.querySelector('[data-slot=prompt]')")
        self.assertTrue(self.js("document.querySelector('[data-slot=prompt]').textContent.startsWith(%s)" % json.dumps(SUBJECT[:40])))
        self.assertEqual(self.js("[...document.querySelectorAll('[data-list=segments] li')].map(l => l.dataset.role).join()"),
                         "subject,register,closing,palette")
        self.assertGreaterEqual(self.js("document.querySelectorAll('[data-out=prompt] [data-check]').length"), 5)
        self.assertEqual(self.js("document.querySelector('[data-slot=defaults] code').textContent"), PROFILE)
        self.assertEqual(self.api("GET", "/api/queue"), [])  # nothing was queued
        self.js("(() => { const s = document.getElementById('bl-prompt'); s.value = 'a red fox'; s.dispatchEvent(new Event('input')); })()")
        self.click("[data-card=lint] .btn")
        self.page.wait("document.querySelector('[data-out=lint] [data-check=words]')")
        self.assertEqual(self.js("document.querySelector('[data-out=lint] [data-check=words]').dataset.status"), "warn")
        self.assertIn("palabras", self.js("document.querySelector('[data-out=lint] [data-check=words]').textContent"))
        self.no_problems()

    def test_a_brand_order_sends_the_subject_and_never_the_prompt(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('button[data-slot=new-order]')")
        self.click("button[data-slot=new-order]")
        self.page.wait("document.querySelector('dialog.new-order[open]') && document.getElementById('no-subject')")
        self.assertFalse(self.js("document.getElementById('no-subject').closest('[data-box=brand]').hidden"))
        self.assertTrue(self.js("document.getElementById('no-prompt').closest('[data-box=free]').hidden"))
        self.assertTrue(self.js("document.querySelector('dialog.new-order button[type=submit]').disabled"))  # no subject yet
        self.js("(() => { const s = document.getElementById('no-subject'); s.value = %s; s.dispatchEvent(new Event('input')); })()" % json.dumps(SUBJECT))
        self.page.wait("document.querySelector('dialog.new-order [data-out=prompt] [data-slot=prompt]')")
        self.page.wait("!document.querySelector('dialog.new-order button[type=submit]').disabled || document.querySelector('dialog.new-order [data-slot=why] .notice-bad')")
        self.assertNotEqual(self.js("document.getElementById('no-key').value"), "")  # a key is proposed: <piece>/<slug>
        self.no_problems()


class BrandBatches(UiBase):
    """0.8.0 paso 5b: tandas de marca en la cola del cajón (agrupadas por `batch.id`), cancelar una tanda entera."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def brand(cls, key, count=3, seed=311):
        cls.submit(key, work=False, count=count, seed=seed, mode="brand", piece="cover", subject=SUBJECT, prompt=None)

    @classmethod
    def prepare(cls):
        for key in ("portada/a", "portada/b", "portada/c"):
            cls.brand(key)
        cls.submit("fondos/suelta", count=1, work=False)

    def queued(self, key):
        return [e for e in self.api("GET", "/api/queue") if e["key"] == key]

    def test_entries_of_a_batch_are_one_group_with_its_header_and_the_pill_counts_batches(self):
        self.open("/", "document.querySelector('.queue-pill')")
        self.page.wait("document.querySelector('.queue-pill').textContent.includes('tandas en cola (9 imágenes)')")
        self.assertIn("1 en cola", self.js("document.querySelector('.queue-pill').textContent"))  # the loose entry
        self.click(".queue-pill")
        self.page.wait("document.querySelectorAll('#queue-drawer .queue-batch').length >= 3")
        batch = self.queued("portada/a")[0]["batch"]
        head = "#queue-drawer .queue-batch[data-batch='%d'] .queue-batch-head" % batch["id"]
        text = self.js("document.querySelector(%s).textContent" % json.dumps(head))
        for part in ("portada/a @ og", "0 de 3", "semillas 311-313"):
            self.assertIn(part, text)
        opened = "document.querySelector('#queue-drawer .queue-batch[data-batch=\"%d\"] details').open" % batch["id"]
        self.assertFalse(self.js(opened))
        self.js("document.querySelector(%s).focus(); true" % json.dumps(head))
        self.page.key("Enter")
        self.page.wait(opened)
        self.assertEqual(self.js("document.querySelectorAll('#queue-drawer .queue-batch[data-batch=\"%d\"] details .queue-entry').length" % batch["id"]), 3)
        self.page.key("ArrowRight")  # head -> first button
        self.assertEqual(self.js("document.activeElement.tagName"), "BUTTON")
        self.js("document.querySelector(%s).focus(); true" % json.dumps(head))
        self.page.key("]")
        self.assertTrue(self.js("document.activeElement.classList.contains('queue-batch-head')"))
        self.assertNotEqual(self.js("document.activeElement.parentElement.dataset.batch"), str(batch["id"]))
        self.no_problems()

    def test_moving_a_batch_moves_all_its_entries_together_and_cancelling_asks_first(self):
        self.open("/", "document.querySelector('.queue-pill')")
        self.click(".queue-pill")
        b = self.queued("portada/c")[0]["batch"]["id"]
        self.page.wait("document.querySelector('[data-fid=\"top-b%d\"]')" % b)
        self.click("[data-fid='top-b%d']" % b)
        self.page.wait("document.querySelector('[data-fid=\"top-b%d\"]').disabled" % b)
        line = [e for e in self.api("GET", "/api/queue") if e["state"] == "queued"]
        line.sort(key=lambda e: (e.get("position", e["id"]), e["id"]))
        self.assertEqual([e["key"] for e in line[:3]], ["portada/c"] * 3)
        # cancel: the dialog first; refusing leaves everything queued
        self.click("[data-fid='cancel-b%d']" % b)
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.assertIn("tanda %d" % b, self.js("document.querySelector('dialog.confirm').textContent"))
        self.js("[...document.querySelectorAll('dialog.confirm button')].find(x => x.textContent === 'Cancelar').click(); true")
        self.page.wait("!document.querySelector('dialog.confirm')")
        self.assertEqual({e["state"] for e in self.queued("portada/c")}, {"queued"})
        self.click("[data-fid='cancel-b%d']" % b)
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.js("document.querySelector('dialog.confirm .btn-danger').click(); true")
        self.page.wait("!document.querySelector('[data-fid=\"cancel-b%d\"]')" % b)
        self.assertEqual({e["state"] for e in self.queued("portada/c")}, {"cancelled"})
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class BrandGallery(OrderPages):
    """0.8.0 paso 5b: la galería por tandas, el distintivo Marca/Libre, el marcador de fallos y el pedido bloqueado."""

    KEYS = {"portada/g1": 1, "portada/g2": 2, "portada/g3": 3}  # clave -> tandas falladas a mano

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        for key, failed in cls.KEYS.items():
            cls.submit(key, count=2, seed=500, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
            for n in range(max(2, failed) - 1):  # the order's own batch plus these, newest last
                run_cli("attempt", "new", PROJECT, key, PROFILE, "--count", "2", "--seed", str(600 + 10 * n))
                run_cli("work")
            for rec in orders.get(PROJECT, key, PROFILE)["batches"][:failed]:
                run_cli("order", "fail", PROJECT, key, PROFILE, str(rec["id"]), "--reason", "horizon")

    def test_the_gallery_has_one_section_per_batch_newest_first_and_the_header_says_mode_and_failures(self):
        self.open(order_route("portada/g1"), "document.querySelectorAll('.gallery .batch-head').length >= 2")
        heads = self.js("[...document.querySelectorAll('.gallery .batch-head h3')].map(h => h.textContent)")
        self.assertEqual(len(heads), 2)
        self.assertTrue(heads[0].startswith("Tanda 2 · "), heads)
        self.assertTrue(heads[1].startswith("Tanda 1 · "), heads)
        self.assertIn("sujeto: «A wide sea chart", heads[1])
        self.assertIn("2 intentos", heads[1])
        self.assertEqual(self.js("document.querySelector('.order-status [data-mode]').dataset.mode"), "brand")
        self.assertEqual(self.js("document.querySelector('.order-status [data-mode]').textContent"), "Marca")
        self.assertIn("Fallos 1 de 3", self.js("document.querySelector('.fail-marker').textContent"))
        self.assertIn("■□□", self.js("document.querySelector('.fail-marker').textContent"))
        self.assertIsNone(self.js("document.querySelector('[data-slot=fail-notice]')"))
        # the first batch is the failed one: its header says so, with the sheet's label
        self.assertIn("FALLO: Horizonte", self.js("document.querySelector('.gallery .batch-head[data-batch] [data-slot=batch-failed]').textContent"))
        # the cards come after their header, newest section first; the failed batch was discarded whole, so its header
        # stays and its cards live in «Descartes»
        order = self.js("[...document.querySelectorAll('.gallery > *')].map(n => n.classList.contains('batch-head') ? 'H' : 'A').join('')")
        self.assertEqual(order, "HAAH")
        self.assertEqual(self.js("document.querySelector('.gallery .attempt [data-mode]').textContent"), "Marca")
        self.no_problems()

    def test_the_second_failure_warns_with_the_reasons(self):
        self.open(order_route("portada/g2"), "document.querySelector('[data-slot=fail-notice]')")
        text = self.js("document.querySelector('[data-slot=fail-notice]').textContent")
        self.assertIn("Un fallo más y toca rediseñar.", text)
        self.assertIn("Motivos hasta ahora: Horizonte ×2", text)
        self.assertIn("Fallos 2 de 3", self.js("document.querySelector('.fail-marker').textContent"))
        self.no_problems()

    def test_a_blocked_order_cannot_queue_and_says_why(self):
        self.open(order_route("portada/g3"), "document.querySelector('.order-status [data-slot=blocked]')")
        reason = self.js("document.querySelector('[data-slot=troubleshoot]').textContent")
        self.assertIn("3 fallos de 3", reason)
        self.assertTrue(self.js("document.querySelector('.order-panel .panel-actions .btn-primary').disabled"))
        self.assertIn("3 fallos de 3", self.js("document.querySelector('.order-panel .panel-actions .btn-primary').title"))
        self.assertTrue(self.js("[...document.querySelectorAll('.gallery .attempt details .btn')].filter(b => /Recrear|Variar/.test(b.textContent)).every(b => b.disabled)"))
        self.page.key("g")
        self.page.pump(0.5)
        self.assertEqual([e for e in self.api("GET", "/api/queue") if e["key"] == "portada/g3" and e["state"] == "queued"], [])
        self.no_problems()

    def test_the_order_list_has_the_mode_and_failures_columns(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('.order-row [data-col=mode]')")
        self.page.wait("document.querySelector('.order-row [data-col=failures]')")
        rows = self.js("[...document.querySelectorAll('.order-row')].filter(r => r.textContent.includes('portada/g2')).map(r => r.querySelector('[data-col=failures]').textContent)")
        self.assertEqual(len(rows), 1)
        self.assertIn("Fallos 2 de 3", rows[0])
        self.assertEqual(self.js("document.querySelector('.order-row [data-col=mode]').textContent"), "Marca")
        self.no_problems()


class BrandPromptHeld(OrderPages):
    """0.8.1: nada de marca se encola ni se copia con una comprobación sin responder (`/brand/prompt` retenida)."""

    KEYS = ("portada/v1", "portada/f1")
    HOLD = """(() => { window.__held = []; window.__posts = []; const real = window.fetch.bind(window);
        window.fetch = (u, o) => { const path = new URL(String(u.url || u), location.href).pathname; // sin `?lang=`
            if (o && o.method === 'POST' && path.endsWith('/attempts')) {
                window.__posts.push(JSON.parse(o.body));
                return real(u, o).then((r) => { window.__status = r.status; return r; }); }
            if (path.endsWith('/brand/prompt')) return new Promise((ok) => window.__held.push((r) => ok(r || real(u, o))));
            return real(u, o); };
        window.__release = (body) => window.__held.splice(0).forEach((f) => f(body
            ? new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json' } }) : null)); })()"""
    VARY = "[...document.querySelectorAll('.gallery .attempt details .btn')].find(b => b.textContent.includes('Variar')).click()"

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        for key in cls.KEYS:
            cls.submit(key, count=2, seed=800, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        cls.submit("portada/copia", count=1, seed=900, mode="brand", piece="cover", subject=SUBJECT, prompt=None,
                   params={"steps": 7})

    def set_value(self, element, value, event="input"):
        self.js("(() => { const s = document.getElementById(%s); s.value = %s; s.dispatchEvent(new Event(%s)); })()"
                % (json.dumps(element), json.dumps(value), json.dumps(event)))

    def held_brand_order(self, key):
        self.order(key)
        self.page.wait("document.querySelector('.order-panel [data-out=prompt] [data-slot=prompt]')")
        self.js(self.HOLD)

    def release(self, body=None):
        self.page.wait("window.__held.length > 0")
        self.js("window.__release(%s)" % json.dumps(body))

    def test_vary_waits_for_the_check_and_queues_only_when_ready(self):
        self.held_brand_order("portada/v1")
        self.js(self.VARY)
        self.page.pump(0.6)
        self.assertEqual(self.js("window.__posts"), [], "queued before the check answered")
        self.release({"prompt": "x", "blocked": True, "checks": []})
        self.page.wait("document.querySelector('.order-panel [data-slot=why] .notice-bad')")
        self.page.pump(0.3)
        self.assertEqual(self.js("window.__posts"), [], "queued although the check blocks")
        self.js(self.VARY)
        self.release()
        self.page.wait("window.__posts.length === 1")
        self.assertIn(self.js("window.__posts[0].seed"), (801, 802))
        self.no_problems()

    def test_to_free_in_the_retouch_waits_for_the_check_and_keeps_the_parameters(self):
        self.held_brand_order("portada/f1")
        button = "document.querySelector('.order-panel [data-slot=to-free]')"
        self.set_value("retouch-subject", SUBJECT + " at dawn")
        self.assertTrue(self.js(button + ".disabled"), "enabled while the assembled prompt is the old one")
        self.release()
        self.page.wait("!%s.disabled" % button)
        self.set_value("retouch-negative", "blurry")
        self.set_value("retouch-steps", "9")
        self.js(button + ".click()")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.js("[...document.querySelectorAll('dialog.confirm button')].find(x => x.textContent !== 'Cancelar').click()")
        self.page.wait("window.__posts.length === 1")
        body = self.js("window.__posts[0]")
        self.assertEqual((body.get("mode"), body.get("negative"), body.get("steps"), body.get("draft"), body.get("count")),
                         ("free", "blurry", 9, False, 1), body)
        self.assertIn("at dawn", body["prompt"])
        self.assertNotIn("subject", body)
        self.page.wait("window.__status")  # the server's answer
        self.assertLess(self.js("window.__status"), 300, "the server refused the free body")
        self.assertEqual(self.data("portada/f1")["mode"], "free")
        self.page.wait("document.querySelector('.order-status [data-mode]').dataset.mode === 'free'")
        self.no_problems()

    def new_order(self):
        self.open("/p/tarkor/pedidos", "document.querySelector('button[data-slot=new-order]')")
        self.click("button[data-slot=new-order]")
        self.page.wait("document.querySelector('dialog.new-order[open]') && !document.getElementById('no-copy').closest('.field').hidden")

    def ready(self):
        self.page.wait("!document.querySelector('dialog.new-order button[type=submit]').disabled")

    def test_a_profile_change_made_by_the_piece_keeps_what_was_copied(self):
        self.new_order()
        self.set_value("no-copy", "portada/copia", "change")
        self.page.wait("document.getElementById('no-copy-note').textContent.includes('steps 7')")
        self.ready()
        self.set_value("no-piece", "icon", "change")
        self.page.wait("document.getElementById('no-profile').value === 'social'")
        self.page.pump(0.5)  # the lists of the new profile arrive
        self.assertIn("steps 7", self.js("document.getElementById('no-copy-note').textContent"), "the piece wiped the copy")
        self.assertFalse(self.js("document.getElementById('no-copy-note').closest('.field').hidden"))
        self.no_problems()

    def test_new_order_follows_the_piece_and_offers_free_only_after_the_check(self):
        self.new_order()
        button = "document.querySelector('dialog.new-order [data-slot=to-free]')"
        self.set_value("no-piece", "icon", "change")
        self.set_value("no-subject", SUBJECT)
        self.page.wait("document.getElementById('no-profile').value === 'social'")
        self.ready()
        self.click("#no-mode-free")
        self.set_value("no-profile", PROFILE, "change")
        self.js(self.HOLD)
        self.set_value("no-subject", SUBJECT + " at dawn")
        self.click("#no-mode-brand")
        self.assertTrue(self.js(button + ".disabled"), "enabled while the assembled prompt is the old one")
        self.assertEqual(self.js("document.getElementById('no-profile').value"), PROFILE, "followed the stale defaults")
        self.release()
        self.page.wait("!%s.disabled && document.getElementById('no-profile').value === 'social'" % button)
        self.js(button + ".click()")
        self.assertIn("at dawn", self.js("document.getElementById('no-prompt').value"))
        self.no_problems()


class BrandMarks(OrderPages):
    """0.8.0 paso 5b: «No» con motivo (o sin él) y «Ninguno vale» en un pedido de marca."""

    KEYS = ("portada/n1", "portada/n2", "portada/n3", "portada/n4", "portada/n5", "portada/n6")

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        for key in cls.KEYS:
            cls.submit(key, count=2, seed=700, mode="brand", piece="cover", subject=SUBJECT, prompt=None)

    def order_json(self, key):
        return self.api("GET", "/api/projects/%s/orders/%s/%s" % (PROJECT, PROFILE, quote(key, safe="")))

    def attempt_no(self):
        return "document.querySelector('.gallery .attempt .btn-no')"

    def test_no_with_a_reason_sends_it_and_the_discard_without_one_still_works(self):
        self.open(order_route("portada/n1"), "document.querySelector('.gallery .attempt .btn-no')")
        self.js(self.attempt_no() + ".click()")
        self.page.wait("document.querySelector('dialog.reason[open] [data-trait=horizon]')")
        self.assertTrue(self.js("!!document.querySelector('dialog.reason [data-trait=other]')"))
        self.js("document.querySelector('dialog.reason [data-trait=horizon]').click()")
        self.page.wait("document.querySelector('.discards [data-discard]')")
        order = self.order_json("portada/n1")
        self.assertEqual([a.get("reason") for a in order["attempts"] if a["state"] == "discarded"], [{"trait": "horizon"}])
        self.assertEqual(order["failures"]["count"], 0)
        self.assertEqual(self.js("document.querySelector('dialog.reason')"), None)
        # «otro» pide una nota
        self.js("[...document.querySelectorAll('.gallery .attempt .btn-no')].find(b => b.getAttribute('aria-pressed') !== 'true').click()")
        self.page.wait("document.querySelector('dialog.reason[open]')")
        self.js("document.querySelector('dialog.reason [data-trait=other]').click()")
        self.js("document.querySelector('dialog.reason [data-slot=reason-text]').value = 'demasiado oscuro'")
        self.js("document.querySelector('dialog.reason [data-slot=reason-other-ok]').click()")
        self.page.wait("document.querySelector('.fail-marker')")
        reasons = self.order_json("portada/n1")["failures"]["reasons"]
        self.assertEqual([r.get("text") for r in reasons if r["trait"] == "other"], ["demasiado oscuro"])
        self.no_problems()

    def test_a_second_n_without_a_reason_discards_anyway(self):
        self.open(order_route("portada/n2"), "document.querySelector('.gallery .attempt')")
        self.js("document.querySelector('.gallery .attempt').focus()")
        self.page.key("n")
        self.page.wait("document.querySelector('dialog.reason[open]')")
        self.page.key("n")
        self.page.wait("!document.querySelector('dialog.reason') && document.querySelector('.discards [data-discard]')")
        order = self.order_json("portada/n2")
        self.assertEqual([a.get("reason") for a in order["attempts"] if a["state"] == "discarded"], [None])
        self.no_problems()

    def test_none_are_good_confirms_a_reason_and_updates_the_marker(self):
        self.open(order_route("portada/n3"), "document.querySelector('.gallery .batch-head [data-slot=batch-fail]')")
        self.assertFalse(self.js("!!document.querySelector('.fail-marker')"))
        self.js("document.querySelector('[data-slot=batch-fail]').click()")
        self.page.wait("document.querySelector('dialog.reason[open] [data-trait=palette]')")
        self.assertEqual(self.js("document.querySelector('dialog.reason [data-slot=reason-none]')"), None)
        self.js("document.querySelector('dialog.reason [data-trait=palette]').click()")
        self.page.wait("document.querySelector('.fail-marker')")
        self.assertIn("Fallos 1 de 3", self.js("document.querySelector('.fail-marker').textContent"))
        self.assertIn("FALLO", self.js("document.querySelector('[data-slot=batch-failed]').textContent"))
        self.assertIsNone(self.js("document.querySelector('[data-slot=batch-fail]')"))
        self.no_problems()


    def test_a_batch_failed_with_other_shows_its_note(self):
        self.open(order_route("portada/n4"), "document.querySelector('.gallery .batch-head [data-slot=batch-fail]')")
        self.js("document.querySelector('[data-slot=batch-fail]').click()")
        self.page.wait("document.querySelector('dialog.reason[open] [data-trait=other]')")
        self.js("document.querySelector('dialog.reason [data-trait=other]').click()")
        self.js("document.querySelector('dialog.reason [data-slot=reason-text]').value = 'demasiado oscuro'")
        self.js("document.querySelector('dialog.reason [data-slot=reason-other-ok]').click()")
        self.page.wait("document.querySelector('[data-slot=batch-failed]')")
        self.assertIn("demasiado oscuro", self.js("document.querySelector('[data-slot=batch-failed]').textContent"))
        self.no_problems()

    def test_the_repeat_of_the_n_that_opened_the_dialog_does_not_discard(self):
        self.open(order_route("portada/n5"), "document.querySelector('.gallery .attempt')")
        self.js("document.querySelector('.gallery .attempt').focus()")
        self.page.key("n")
        self.page.wait("document.querySelector('dialog.reason[open]')")
        self.js("document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'n', repeat: true, bubbles: true, cancelable: true})); true")
        self.page.pump(0.5)
        self.assertTrue(self.js("!!document.querySelector('dialog.reason[open]')"), "the auto-repeated N discarded without a reason")
        self.assertEqual([a for a in self.order_json("portada/n5")["attempts"] if a["state"] == "discarded"], [])
        self.js("document.querySelector('dialog.reason').close(); true")
        self.no_problems()

    def test_arrows_up_and_down_follow_the_rows_split_by_batch_headers(self):
        run_cli("attempt", "new", PROJECT, "portada/n6", PROFILE, "--count", "2", "--seed", "800")
        run_cli("work")
        self.open(order_route("portada/n6"), "document.querySelectorAll('.gallery .attempt').length === 4")
        self.js("document.querySelector('.gallery').style.gridTemplateColumns = 'repeat(3, minmax(0, 1fr))'; true")
        index = "[...document.querySelectorAll('.gallery [data-kind]')].indexOf(document.activeElement)"
        for start, key, end in ((0, "ArrowDown", 2), (1, "ArrowDown", 3), (3, "ArrowUp", 1), (2, "ArrowUp", 0)):
            self.js("document.querySelectorAll('.gallery [data-kind]')[%d].focus(); true" % start)
            self.page.key(key)
            self.assertEqual(self.js(index), end, "%s from card %d" % (key, start))
        self.no_problems()

    def test_the_mode_chip_of_the_cards_follows_the_order_mode(self):
        self.open(order_route("portada/n2"), "document.querySelector('.gallery .attempt')")
        # an attempt without its own `mode` takes the order's: the card must be rebuilt when only that changes
        self.js("""(() => { const real = window.fetch; window.fetch = async (u, o) => { const r = await real(u, o);
            if (!String(u).includes('/orders/og/portada') || (o && o.method && o.method !== 'GET')) return r;
            const d = await r.json(); d.mode = window.orderMode || d.mode; (d.attempts || []).forEach((a) => delete a.mode);
            return new Response(JSON.stringify(d), {status: r.status, headers: r.headers}); }; })()""")
        refresh = "[...document.querySelectorAll('.gallery-bar button')].find(b => b.textContent.includes('\u27f3')).click(); true"
        chips = "[...document.querySelectorAll('.gallery .attempt .badges [data-mode]')].map(c => c.dataset.mode)"
        self.js(refresh)
        self.page.pump(0.5)
        self.assertEqual(set(self.js(chips)), {"brand"})
        self.js("window.orderMode = 'free'; true")
        self.js(refresh)
        self.page.wait("document.querySelector('.order-status [data-mode=free]')")
        self.assertEqual(self.js(chips), [], "the cards kept the chip of the old mode")
        self.no_problems()


class BrandQueueOrder(UiBase):
    """Revisión de 0.8.0 5a-5b: el cajón pinta la cola en el orden del trabajador, también si una entrada suelta se coló en una tanda."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        cls.submit("portada/q", work=False, count=3, seed=411, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        cls.submit("fondos/suelta", count=1, work=False)

    def test_a_loose_entry_moved_up_shows_between_the_two_runs_of_the_batch(self):
        self.open("/", "document.querySelector('.queue-pill')")
        self.click(".queue-pill")
        loose = [e for e in self.api("GET", "/api/queue") if e["key"] == "fondos/suelta"][0]["id"]
        kinds = "[...document.querySelectorAll('#queue-drawer > .stack > *')].map(n => n.classList.contains('queue-batch') ? 'B' : 'E').join('')"
        self.page.wait("document.querySelector('[data-fid=\"up-%d\"]')" % loose)
        self.assertEqual(self.js(kinds), "BE")
        self.click("[data-fid='up-%d']" % loose)
        self.page.wait(kinds + " === 'BEB'")  # the loose entry now stands between the batch's entries, as the worker will take them
        self.assertIn("puesto 3", self.js("document.querySelector('#queue-drawer > .stack > .queue-entry').textContent"))
        self.assertEqual(self.js("document.querySelectorAll('#queue-drawer [data-fid^=\"head-b\"]').length"), 2)
        self.assertEqual(self.js("new Set([...document.querySelectorAll('#queue-drawer [data-fid]')].map(n => n.dataset.fid)).size"),
                         self.js("document.querySelectorAll('#queue-drawer [data-fid]').length"))  # no repeated keys
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class BrandReview(OrderPages):
    """Revisión de 0.8.0 5a-5b: la elegida cuenta en su tanda, «Recrear» usa el sujeto de la tanda y lo más nuevo de un pedido libre va arriba."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        cls.submit("portada/r1", count=2, seed=800, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        run_cli("attempt", "new", PROJECT, "portada/r1", PROFILE, "--count", "1", "--seed", "900", "--subject", SUBJECT.replace("Galician", "Atlantic"))
        run_cli("work")
        run_cli("choose", PROJECT, "portada/r1", PROFILE, "1")
        cls.submit("fondos/r2", count=3, seed=10)
        run_cli("attempt", "new", PROJECT, "fondos/r2", PROFILE, "--count", "1", "--seed", "99")
        run_cli("work")

    def test_the_batch_with_the_chosen_attempt_counts_it_and_offers_no_none_are_good(self):
        self.open(order_route("portada/r1"), "document.querySelectorAll('.gallery .batch-head').length === 2")
        heads = self.js("[...document.querySelectorAll('.gallery .batch-head')].map(h => [h.querySelector('h3').textContent, !!h.querySelector('[data-slot=batch-fail]')])")
        first, second = [h for h in heads if h[0].startswith("Tanda 1")][0], [h for h in heads if h[0].startswith("Tanda 2")][0]
        self.assertIn("2 intentos", first[0])  # the chosen one counts
        self.assertFalse(first[1], "«Ninguno vale» on the batch holding the chosen attempt (order.discard_chosen)")
        self.assertTrue(second[1])
        self.assertEqual(self.js("document.querySelectorAll('.gallery .attempt[data-attempt=\"1\"]').length"), 1)  # not painted twice
        self.no_problems()

    def test_recreate_loads_the_subject_of_the_batch_of_the_attempt(self):
        self.open(order_route("portada/r1"), "document.querySelector('.gallery .attempt[data-attempt=\"2\"]')")
        self.assertIn("Atlantic", self.data("portada/r1")["subject"])  # the order moved on to the newer subject
        self.js("[...document.querySelectorAll('.gallery .attempt[data-attempt=\"2\"] details .btn')].find(b => /Recrear/.test(b.textContent)).click(); true")
        self.page.wait("document.getElementById('retouch-subject') && document.getElementById('retouch-subject').value !== ''")
        self.assertTrue(self.js("document.getElementById('retouch-subject').value.startsWith(%s)" % json.dumps(SUBJECT[:30])))
        self.no_problems()

    def test_in_a_free_order_the_newest_single_attempt_is_above_the_batch(self):
        self.open(order_route("fondos/r2"), "document.querySelectorAll('.gallery .attempt[data-kind=attempt]').length === 4")
        self.assertEqual(self.js("document.querySelector('.gallery > [data-kind]').dataset.attempt"), "4")
        self.no_problems()


class BrandTroubleshoot(OrderPages):
    """0.8.0 paso 5c: el formulario de troubleshooting del pedido bloqueado, el registro en Marca y el «ya falló antes»."""

    BLOCKED = ("portada/t-focus", "portada/t-save", "portada/t-error", "portada/t-extend", "portada/t-extend-error", "portada/t-stale")

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def fail_three(cls, key, profile=PROFILE, piece="cover"):
        cls.submit(key, profile=profile, count=2, seed=500, mode="brand", piece=piece, subject=SUBJECT, prompt=None)
        for n in range(2):
            run_cli("attempt", "new", PROJECT, key, profile, "--count", "2", "--seed", str(600 + 10 * n))
            run_cli("work")
        for rec in orders.get(PROJECT, key, profile)["batches"][:3]:
            run_cli("order", "fail", PROJECT, key, profile, str(rec["id"]), "--reason", "horizon")

    @classmethod
    def prepare(cls):
        for key in cls.BLOCKED:
            cls.fail_three(key)
        # t-sig: a fourth finished batch, not failed yet (failing it raises the counter of an already blocked order)
        cls.submit("portada/t-sig", count=2, seed=500, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        for n in range(3):
            run_cli("attempt", "new", PROJECT, "portada/t-sig", PROFILE, "--count", "2", "--seed", str(600 + 10 * n))
            run_cli("work")
        for rec in orders.get(PROJECT, "portada/t-sig", PROFILE)["batches"][:3]:
            run_cli("order", "fail", PROJECT, "portada/t-sig", PROFILE, str(rec["id"]), "--reason", "horizon")
        # t-cycle: a row closes the first cycle (its batches stay marked as failed) and a second one blocks again
        cls.fail_three("portada/t-cycle")
        run_cli("troubleshoot", "add", PROJECT, "portada/t-cycle", PROFILE, "--problem", "primer ciclo", "--attempt", "1")
        for n in range(3):
            run_cli("attempt", "new", PROJECT, "portada/t-cycle", PROFILE, "--count", "2", "--seed", str(700 + 10 * n), "--subject", SUBJECT)
            run_cli("work")
        for rec in orders.get(PROJECT, "portada/t-cycle", PROFILE)["batches"][3:6]:
            run_cli("order", "fail", PROJECT, "portada/t-cycle", PROFILE, str(rec["id"]), "--reason", "horizon")
        cls.fail_three("portada/rows-cover")
        cls.submit("iconos/rows-icon", profile="social", count=1, seed=5, mode="brand", piece="icon", subject=SUBJECT, prompt=None)
        run_cli("troubleshoot", "add", PROJECT, "portada/rows-cover", PROFILE, "--problem", "el horizonte sale plano", "--attempt", "1",
                "--redesign", "bajar la linea del horizonte", "--term", "Galician")
        run_cli("troubleshoot", "add", PROJECT, "iconos/rows-icon", "social", "--problem", "el icono sale sucio")

    def blocked(self, key):
        self.open(order_route(key), "document.querySelector('[data-slot=ts-form]')")

    def fill(self, selector, value):
        self.js("(() => { const e = document.querySelector(%s); e.value = %s; e.dispatchEvent(new Event('input')); })()" % (json.dumps(selector), json.dumps(value)))

    def test_a_blocked_order_focuses_the_form_title_and_announces_it(self):
        self.blocked("portada/t-focus")
        self.assertEqual(self.js("document.activeElement.id"), "ts-title")
        self.assertEqual(self.js("document.activeElement.getAttribute('tabindex')"), "-1")
        self.assertIn("3 fallos de 3", self.js("document.querySelector('[data-slot=ts-form] [role=alert]').textContent"))
        self.assertIn("Horizonte", self.js("document.getElementById('ts-problem').value"))
        self.assertRegex(self.js("document.getElementById('ts-attempts').value"), r"^q\d+(, q\d+)+$")
        self.no_problems()

    def test_noting_the_row_sends_what_was_written_reloads_and_opens_the_panel_with_an_empty_subject(self):
        self.blocked("portada/t-save")
        self.fill("#ts-problem", "el islote sale plano")
        self.fill("#ts-attempts", "q1, q2")
        self.fill("#ts-redesign", "subir el islote")
        self.fill("#ts-terms", "islet, plano")
        self.click("[data-slot=ts-save]")
        self.page.wait("!document.querySelector('[data-slot=ts-form]')")
        rows = [r for r in self.api("GET", "/api/projects/%s/troubleshooting" % PROJECT) if r["key"] == "portada/t-save"]
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["problem"], rows[0]["attempts"], rows[0]["redesign"], rows[0]["terms"]),
                         ("el islote sale plano", [1, 2], "subir el islote", ["islet", "plano"]))
        self.assertEqual(self.data("portada/t-save")["failures"]["count"], 0)
        self.page.wait("document.activeElement && document.activeElement.id === 'retouch-subject'")
        self.assertEqual(self.js("document.getElementById('retouch-subject').value"), "")
        self.assertEqual(self.js("document.querySelector('.fail-marker')"), None)
        self.no_problems()

    def test_a_row_saved_with_a_failed_reload_leaves_no_form_to_record_it_twice(self):
        self.blocked("portada/t-stale")
        self.js("""(() => { const real = window.fetch; window.failReload = true; window.fetch = (u, o) =>
            window.failReload && String(u).includes('/orders/og/portada') && (!o || !o.method || o.method === 'GET')
              ? Promise.reject(new TypeError('offline')) : real(u, o); })()""")
        self.fill("#ts-redesign", "una sola fila")
        self.click("[data-slot=ts-save]")
        self.page.wait("document.querySelector('[data-slot=ts-stale]')")
        self.assertIn("ya está apuntada", self.js("document.querySelector('[data-slot=ts-stale]').textContent"))
        self.assertIsNone(self.js("document.querySelector('[data-slot=ts-save]')"), "the form stayed: another click records a duplicate row")
        rows = [r for r in self.api("GET", "/api/projects/%s/troubleshooting" % PROJECT) if r["key"] == "portada/t-stale"]
        self.assertEqual(len(rows), 1)
        self.js("window.failReload = false; document.querySelector('[data-slot=troubleshoot] button').click(); true")
        self.page.wait("!document.querySelector('[data-slot=ts-stale]') && document.getElementById('retouch-subject')")
        self.no_problems()

    def test_a_failed_save_says_why_and_keeps_what_was_written(self):
        self.blocked("portada/t-error")
        self.fill("#ts-redesign", "no se pierde")
        self.fill("#ts-attempts", "q999")
        self.click("[data-slot=ts-save]")
        self.page.wait("document.querySelector('[data-slot=ts-error] [role=alert]')")
        self.assertIn("no tiene el intento 999", self.js("document.querySelector('[data-slot=ts-error]').textContent"))
        self.assertEqual(self.js("document.getElementById('ts-redesign').value"), "no se pierde")
        self.assertEqual(self.js("document.getElementById('ts-attempts').value"), "q999")
        self.assertEqual([r for r in self.api("GET", "/api/projects/%s/troubleshooting" % PROJECT) if r["key"] == "portada/t-error"], [])
        self.page.pump(0.3)
        self.browser.take_problems()  # the failed request is the point of the test (a console line for the 404)

    def test_one_more_batch_asks_first_and_enables_the_buttons_with_a_notice(self):
        self.blocked("portada/t-extend")
        self.click("[data-slot=ts-extend]")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.js("[...document.querySelectorAll('dialog.confirm button')].find(x => x.textContent === 'Cancelar').click(); true")
        self.page.wait("!document.querySelector('dialog.confirm')")
        self.assertEqual(self.data("portada/t-extend")["troubleshooting"]["state"], "blocked")
        self.click("[data-slot=ts-extend]")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.js("document.querySelector('dialog.confirm .btn-danger').click(); true")
        self.page.wait("document.querySelector('[data-slot=ts-extended]')")
        self.assertEqual(self.data("portada/t-extend")["troubleshooting"]["state"], "extended")
        self.assertIn("una tanda más", self.js("document.querySelector('[data-slot=ts-extended]').textContent"))
        self.assertFalse(self.js("document.querySelector('.order-panel .panel-actions .btn-primary').disabled"))
        self.assertEqual(self.js("document.querySelector('[data-slot=ts-form]')"), None)
        self.no_problems()

    def test_one_more_batch_on_an_order_that_is_no_longer_blocked_says_so(self):
        self.blocked("portada/t-extend-error")
        run_cli("troubleshoot", "add", PROJECT, "portada/t-extend-error", PROFILE, "--problem", "otra sesion")
        self.click("[data-slot=ts-extend]")
        self.page.wait("document.querySelector('dialog.confirm[open]')")
        self.js("document.querySelector('dialog.confirm .btn-danger').click(); true")
        self.page.wait("[...document.querySelectorAll('#toasts .toast')].some(x => x.textContent.includes('no está en troubleshooting'))")
        self.page.wait("!document.querySelector('[data-slot=ts-form]')")
        self.page.pump(0.3)
        self.browser.take_problems()  # the 409 is the point of the test

    def test_a_counter_that_rises_on_a_blocked_order_keeps_the_form_and_what_was_written(self):
        self.blocked("portada/t-sig")
        self.fill("#ts-redesign", "no se pierde")
        self.js("document.getElementById('ts-redesign').focus(); true")
        last = orders.get(PROJECT, "portada/t-sig", PROFILE)["batches"][3]["id"]
        run_cli("order", "fail", PROJECT, "portada/t-sig", PROFILE, str(last), "--reason", "horizon")
        self.js("[...document.querySelectorAll('button')].find(x => x.textContent.includes('⟳')).click(); true")
        self.assertEqual(self.data("portada/t-sig")["failures"]["count"], 4)
        self.page.pump(1.0)  # the refresh repaints with the new counter
        self.assertEqual(self.js("document.getElementById('ts-redesign').value"), "no se pierde")
        self.assertEqual(self.js("document.activeElement.id"), "ts-redesign")
        self.no_problems()

    def test_the_attempts_proposed_are_only_those_of_the_batches_of_the_current_cycle(self):
        self.blocked("portada/t-cycle")
        ids = self.js("document.getElementById('ts-attempts').value")
        old = [r["id"] for r in orders.get(PROJECT, "portada/t-cycle", PROFILE)["batches"][:3]]
        self.assertTrue(ids, "the form proposes attempts")
        first = [a["id"] for a in orders.get(PROJECT, "portada/t-cycle", PROFILE)["attempts"] if a.get("batch") in old]
        for n in first:
            self.assertNotIn("q%d" % n, ids.split(", "), "q%d belongs to the cycle already closed" % n)
        self.no_problems()

    def test_the_marca_subtab_lists_the_rows_links_the_attempts_and_filters_by_piece(self):
        self.open("/p/%s/marca?s=troubleshooting" % PROJECT, "document.querySelector('[data-slot=ts-table]')")
        self.assertEqual(self.js("document.querySelector('#sub-troubleshooting').getAttribute('aria-selected')"), "true")
        self.assertIn("el horizonte sale plano", self.js("document.querySelector('[data-slot=ts-table]').textContent"))
        self.assertIn("bajar la linea del horizonte", self.js("document.querySelector('[data-slot=ts-table]').textContent"))
        link = self.js("document.querySelector('[data-slot=ts-table] a[data-attempt=\"1\"][href*=\"rows-cover\"]').getAttribute('href')")
        self.assertIn("/o/og/portada%2Frows-cover?a=1", link)
        self.js("(() => { const f = document.getElementById('ts-filter'); f.value = 'icon'; f.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelectorAll('[data-slot=ts-table] tbody tr').length === 1")
        self.assertIn("el icono sale sucio", self.js("document.querySelector('[data-slot=ts-table] tbody').textContent"))
        self.assertEqual(self.js("document.activeElement.id"), "ts-filter")
        self.no_problems()

    def test_the_marca_subtab_says_why_loading_failed_and_retries(self):
        self.open("/p/%s/marca?s=hoja" % PROJECT, "document.querySelector('#sub-troubleshooting')")
        self.js("window.__fetch = window.fetch; window.fetch = (u, o) => String(u).includes('/troubleshooting') ? Promise.resolve(new Response(JSON.stringify({error: {code: 'project.unknown', params: {}, message: 'proyecto roto'}}), {status: 404})) : window.__fetch(u, o); true")
        self.click("#sub-troubleshooting")
        self.page.wait("document.querySelector('#subpanel-troubleshooting [role=alert]')")
        self.assertIn("proyecto roto", self.js("document.querySelector('#subpanel-troubleshooting').textContent"))
        self.js("window.fetch = window.__fetch; true")
        self.click("[data-slot=ts-retry]")
        self.page.wait("document.querySelector('[data-slot=ts-table]')")
        self.page.pump(0.3)
        self.browser.take_problems()  # the 404 of the first load is the point of the test

    def test_the_known_term_notice_shows_the_redesign_of_the_row_and_does_not_block(self):
        self.open("/p/%s/marca?s=probar" % PROJECT, "document.getElementById('bp-subject')")
        self.fill("#bp-subject", SUBJECT)
        self.page.wait("document.querySelector('[data-slot=known]')")
        text = self.js("document.querySelector('[data-slot=known]').textContent")
        self.assertIn("Ya falló antes: «Galician»", text)
        self.assertIn("Rediseño apuntado: bajar la linea del horizonte", text)
        self.no_problems()


class BrandScores(OrderPages):
    """0.9.0 paso 5b: el chip de nota de la tarjeta, su desglose, el orden por nota y el chip D31 sin la paleta."""

    KEY = "portada/s1"
    TRAITS = [{"id": "palette", "value": 0.91, "weight": 3, "score": 9.1}, {"id": "frame", "value": 1.0, "weight": 1, "score": 10.0}]

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        cls.submit(cls.KEY, count=4, seed=800, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        from gvig import failures
        config = cls.root / "galivelop-images.json"
        cfg = json.loads(config.read_text(encoding="utf-8"))
        cfg.setdefault("brand", {})["gradeCalibrated"] = True  # only then does a low grade count
        config.write_text(json.dumps(cfg), encoding="utf-8")
        for attempt, value in ((1, 4.2), (2, 8.1), (3, 6.4)):  # q4 keeps no grade (the worker's grading is patched out)
            score = {"value": value, "traits": cls.TRAITS, "unmeasured": ["luminance"]}
            if attempt == 3:
                score["sheetVersion"] = "another-sheet"  # graded with a sheet that is no longer the current one
            orders.set_score(PROJECT, cls.KEY, PROFILE, attempt, score)
            # what the worker does after grading q1; the good grades are stored without it, to keep a failed batch to show
            if attempt == 1 and not failures.fail_on_score(PROJECT, cls.KEY, PROFILE, 1, score):
                raise AssertionError("the grade under 5 did not count as a failure")
        other = [{"id": "palette", "value": 0.41, "weight": 3, "score": 4.1}, {"id": "frame", "value": 0.0, "weight": 1, "score": 0.0}]
        orders.set_score(PROJECT, cls.KEY, PROFILE, 1, {"value": 4.2, "traits": other, "unmeasured": []})

    def test_a_batch_failed_by_its_grade_says_so_in_its_header_and_counts(self):
        self.open_graded()
        self.assertEqual(self.js("document.querySelector('.gallery .batch-head [data-slot=batch-failed]').textContent"), "FALLO: nota 4,2")
        self.assertIn("Fallos 1 de 3", self.js("document.querySelector('.fail-marker').textContent"))
        self.no_problems()

    def test_compare_shows_both_grades_and_the_trait_where_they_differ_most(self):
        self.open_graded()
        self.press(self.card(2), "Comparar")
        self.press(self.card(1), "Comparar")
        self.page.wait("document.querySelectorAll('section.compare [data-slot=score-chip]').length === 2")
        self.page.wait("[...document.querySelectorAll('section.compare [data-slot=score-chip]')].every(c => c.dataset.level !== 'pending')")
        chips = self.js("[...document.querySelectorAll('section.compare [data-slot=score-chip]')].map(c => c.textContent)")
        self.assertEqual(chips, ["8,1 / 10 · propuesta", "4,2 / 10 · bajo el umbral"])
        # sin zona de texto y con la paleta en la nota no queda nada que medir: ni chip D31 vacío (como en la tarjeta)
        self.assertEqual(self.js("document.querySelectorAll('section.compare .measure').length"), 0)
        gap = self.js("document.querySelector('section.compare [data-slot=score-gap]').textContent")
        self.assertEqual(gap, "Donde más difieren las notas: Sin marco en el borde (100 % en A, 0 % en B)")
        self.no_problems()

    def chip(self, n):
        return "document.querySelector(\"%s [data-slot=score-chip]\")" % self.card(n)

    def regrade(self, n, value):
        """Changes (``None``: removes) the grade of attempt ``n`` behind the page's back, until the test ends."""
        def put(score):
            def change(order):
                item = next(a for a in order["attempts"] if a["id"] == n)
                item.pop("score", None)
                if score:
                    item["score"] = score
            orders._modify(PROJECT, self.KEY, PROFILE, change)
        before = next(a for a in orders.get(PROJECT, self.KEY, PROFILE)["attempts"] if a["id"] == n).get("score")
        self.addCleanup(put, before)
        put({"value": value, "traits": self.TRAITS, "unmeasured": []} if value is not None else None)

    def refresh(self, wait):
        self.press(".gallery-bar, #main", "Actualizar")
        self.page.wait(wait)

    def details(self, n, slot):
        return "document.querySelector(\"%s details[data-slot=%s]\")" % (self.card(n), slot)

    def test_a_rebuilt_card_keeps_more_and_the_breakdown_open_each_on_its_own(self):
        self.open_graded()
        self.js(self.details(2, "more") + ".open = true")
        self.regrade(2, 8.3)
        self.refresh("%s.textContent.startsWith('8,3')" % self.chip(2))
        self.assertEqual(self.js("[%s.open, %s.open]" % (self.details(2, "more"), self.details(2, "score-details"))), [True, False])
        self.js("%s.open = false; %s.open = true" % (self.details(2, "more"), self.details(2, "score-details")))
        self.regrade(2, 8.4)
        self.refresh("%s.textContent.startsWith('8,4')" % self.chip(2))
        self.assertEqual(self.js("[%s.open, %s.open]" % (self.details(2, "more"), self.details(2, "score-details"))), [False, True])
        self.no_problems()

    def test_a_card_that_moves_up_with_its_new_grade_keeps_the_focus(self):
        self.open_graded()
        self.js("document.querySelector(\"%s\").focus()" % self.card(4))
        self.regrade(4, 9.9)
        self.refresh("%s.textContent.startsWith('9,9')" % self.chip(4))
        self.assertEqual(self.js("document.querySelector('.gallery .attempt').dataset.attempt"), "4")
        self.assertEqual(self.js("document.activeElement.dataset.attempt || document.activeElement.tagName"), "4")
        self.no_problems()

    def test_the_batch_header_follows_a_grade_that_changes_alone(self):
        self.open_graded()
        header = "document.querySelector('.gallery .batch-head [data-slot=batch-failed]').textContent"
        self.regrade(1, 3.1)  # same attempts and states, only the lowest grade moves
        self.refresh("%s.textContent.startsWith('3,1')" % self.chip(1))
        self.assertEqual(self.js(header), "FALLO: nota 3,1")
        self.no_problems()

    def open_graded(self):
        self.open(order_route(self.KEY), "%s && %s.dataset.level === 'ok'" % (self.chip(2), self.chip(2)))
        self.page.wait("%s.dataset.level === 'bad'" % self.chip(1))

    def test_the_cards_of_a_batch_come_by_grade_and_each_says_its_number_and_word(self):
        self.open_graded()
        ids = self.js("[...document.querySelectorAll('.gallery .attempt[data-kind=attempt]')].map(c => c.dataset.attempt)")
        self.assertEqual(ids, ["2", "3", "1", "4"])  # 8,1 · 6,4 · 4,2 · no grade
        self.assertEqual(self.js(self.chip(2) + ".textContent"), "8,1 / 10 · propuesta")
        self.assertEqual(self.js(self.chip(1) + ".textContent"), "4,2 / 10 · bajo el umbral")
        self.assertEqual(self.js(self.chip(3) + ".textContent"), "6,4 / 10 · nota de la hoja anterior")
        self.assertEqual(self.js(self.chip(4) + ".textContent"), "sin nota")
        self.assertIsNone(self.js("document.querySelector(\"%s details.score-details\")" % self.card(4)))
        self.no_problems()

    def test_d_opens_the_breakdown_on_its_table_and_escape_goes_back_to_the_card(self):
        self.open_graded()
        details = "document.querySelector(\"%s details.score-details\")" % self.card(2)
        self.js("document.querySelector(\"%s\").focus()" % self.card(2))
        self.page.key("d")
        self.page.wait(details + ".open")
        self.assertEqual(self.js("document.activeElement.tagName"), "TABLE")
        rows = self.js("[...%s.querySelectorAll('tbody tr')].map(r => r.textContent)" % details)
        self.assertEqual(len(rows), 2)
        for expected in ("Ajuste a paleta", "91 %", "2,7 / 3"):
            self.assertIn(expected, rows[0])
        self.assertIn("Luminancia", self.js(details + ".querySelector('[data-slot=score-partial]').textContent"))
        unmeasured = self.js(details + ".querySelector('[data-slot=score-unmeasured]').textContent")
        self.assertIn("No medido", unmeasured)
        self.assertIn("Horizonte", unmeasured)
        self.page.key("Escape")
        self.page.wait("!" + details + ".open")
        self.assertEqual(self.js("document.activeElement.dataset.attempt"), "2")
        self.no_problems()

    @unittest.skipUnless(TOOLS, "ffmpeg is needed to measure")
    def test_the_measure_chip_leaves_the_palette_to_the_breakdown_when_there_is_a_grade(self):
        self.open_graded()
        measure = lambda n: "document.querySelector(\"%s .measure\")" % self.card(n)
        self.js("document.querySelector(\"%s\").scrollIntoView()" % self.card(4))
        self.page.wait("%s && %s.textContent.includes('%%')" % (measure(4), measure(4)))  # no grade: the palette stays in the chip
        self.js("document.querySelector(\"%s\").scrollIntoView()" % self.card(2))
        self.page.pump(0.5)
        self.page.wait("!%s || (!%s.querySelector('.spin') && %s.textContent !== 'Sin medir')" % (measure(2), measure(2), measure(2)))
        self.assertNotIn("%", self.js("%s ? %s.textContent : ''" % (measure(2), measure(2))))
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class FreeScores(OrderPages):
    """0.10.0 step 4: informative grade of free work in a project with sheet, and grades of a previous sheet."""

    KEY = "libre/s1"
    TRAITS = [{"id": "palette", "value": 0.91, "weight": 3, "score": 9.1}]

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        cls.submit(cls.KEY, count=3, seed=900)

    def setUp(self):
        super().setUp()
        for attempt, value in ((1, 4.2), (2, 8.1), (3, 6.4)):
            score = {"value": value, "traits": self.TRAITS, "unmeasured": []}
            if attempt == 3:
                score["sheetVersion"] = "another-sheet"
            orders.set_score(PROJECT, self.KEY, PROFILE, attempt, score)

    def chip(self, n):
        return "document.querySelector(\'%s [data-slot=score-chip]\')" % self.card(n).replace("'", '"')

    def open_free(self):
        self.open(order_route(self.KEY), "%s && document.querySelector('[data-action=regrade]')" % self.chip(1))

    def test_a_free_grade_is_informative_in_the_card_the_order_and_compare(self):
        self.open_free()
        ids = self.js("[...document.querySelectorAll('.gallery .attempt[data-kind=attempt]')].map(c => c.dataset.attempt)")
        self.assertEqual(ids, ["2", "3", "1"])
        self.assertEqual(self.js(self.chip(2) + ".textContent"), "8,1 / 10 · informativa")
        self.assertEqual(self.js(self.chip(1) + ".textContent"), "4,2 / 10 · informativa")
        self.assertEqual(self.js(self.chip(1) + ".className"), "chip")
        self.press(self.card(2), "Comparar")
        self.press(self.card(1), "Comparar")
        self.page.wait("document.querySelectorAll('section.compare [data-slot=score-chip]').length === 2")
        self.assertEqual(self.js("[...document.querySelectorAll('section.compare [data-slot=score-chip]')].map(c => c.dataset.level)"),
                         ["info", "info"])
        self.no_problems()

    def test_an_attempt_without_mode_stays_informative_in_a_brand_order(self):
        def mode(value):
            orders._modify(PROJECT, self.KEY, PROFILE, lambda order: order.update(mode=value))

        def old_attempts(order):
            for attempt in order["attempts"]:
                attempt.pop("mode", None)

        before = orders._modify(PROJECT, self.KEY, PROFILE, lambda order: order.get("mode"))
        self.addCleanup(mode, before)
        mode("brand")
        orders._modify(PROJECT, self.KEY, PROFILE, old_attempts)
        self.open_free()
        self.assertEqual(self.js(self.chip(2) + ".dataset.level"), "info")
        self.no_problems()

    def test_stale_grades_of_the_order_say_busy_then_failures_then_are_recalculated(self):
        self.open_free()
        notice = "document.querySelector('[data-slot=regrade]')"
        self.assertIn("La marca ha cambiado, ¿recalcular las notas?", self.js(notice + ".textContent"))
        with mock.patch.object(server, "HEAVY_WAIT_S", 0):
            server._HEAVY.acquire()
            try:
                self.click("[data-action=regrade]")
                self.page.wait("document.querySelector('[data-slot=regrade-problem]')")
            finally:
                server._HEAVY.release()
        self.assertIn("otra tarea pesada", self.js(notice + ".textContent"))
        with mock.patch.object(orders, "regrade", side_effect=GvigError("grade.no_score", attempt=3)):
            self.page.wait("!document.querySelector('[data-action=regrade]').disabled")
            self.click("[data-action=regrade]")
            self.page.wait("document.querySelector('[data-slot=regrade-failed]')")
        self.assertIn("libre/s1 @ og · q3:", self.js(notice + ".textContent"))
        self.page.wait("!document.querySelector('[data-action=regrade]').disabled")
        self.click("[data-action=regrade]")
        self.page.wait("!document.querySelector('[data-action=regrade]')")
        self.page.wait("%s.dataset.level === 'info'" % self.chip(3))
        self.assertIsNone(self.js("document.querySelector('[data-slot=regrade-failed]')"))
        self.page.pump(0.3)
        self.assertEqual([p for p in self.browser.take_problems() if "409" not in p], [])

    def test_stale_grades_are_offered_in_the_orders_of_the_project(self):
        self.open("/p/%s/pedidos" % PROJECT, "document.querySelector('[data-action=regrade]')")
        self.click("[data-action=regrade]")
        self.page.wait("!document.querySelector('[data-action=regrade]')")
        self.assertEqual(self.api("GET", "/api/projects/%s/scores" % PROJECT), {"stale": []})
        self.no_problems()

    def test_a_card_calculates_its_grade_and_without_sheet_nothing_offers_it(self):
        self.open_free()
        self.click("%s [data-action=score]" % self.card(3))
        self.page.wait("%s.dataset.level === 'info'" % self.chip(3))
        self.page.wait("!document.querySelector('[data-action=score], [data-action=regrade]')")
        config = self.root / "galivelop-images.json"
        before = config.read_text(encoding="utf-8")
        self.addCleanup(config.write_text, before, encoding="utf-8")
        cfg = json.loads(before)
        cfg["brand"].pop("sheet")
        config.write_text(json.dumps(cfg), encoding="utf-8")
        orders.set_score(PROJECT, self.KEY, PROFILE, 3, {"value": 6.4, "traits": [], "sheetVersion": "another-sheet"})
        self.page.goto("about:blank")
        self.open(order_route(self.KEY), self.chip(1))
        self.assertIsNone(self.js("document.querySelector('[data-action=score], [data-action=regrade]')"))
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class BrandDiscards(OrderPages):
    """0.9.0 paso 5b: los descartes recuperables, el descarte propuesto y el interruptor del descarte automático."""

    TRAITS = [{"id": "palette", "value": 0.41, "weight": 3, "score": 4.1}, {"id": "frame", "value": 1.0, "weight": 1, "score": 10.0}]
    SECTION = "document.querySelector('details.discards')"
    SWITCH = "document.querySelector('[data-card=acceptance] [data-slot=auto-discard]')"
    WHY = "document.querySelector('[data-card=acceptance] [data-slot=auto-discard-why]')"

    @classmethod
    def calibrate(cls, on):
        """``brand.gradeCalibrated`` of the project: what turns the automatic-discard switch on in the server."""
        path = cls.root / "galivelop-images.json"
        cfg = json.loads(path.read_text())
        cfg.setdefault("brand", {})["gradeCalibrated"] = on
        path.write_text(json.dumps(cfg))

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)
        cls.calibrate(True)

    @classmethod
    def prepare(cls):
        cls.submit("portada/d1", count=2, seed=900, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        cls.submit("portada/d2", count=3, seed=910, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        for attempt, value in ((1, 5.2), (2, 8.1), (3, 6.0)):  # the worker's grading is patched out
            orders.set_score(PROJECT, "portada/d2", PROFILE, attempt, {"value": value, "traits": cls.TRAITS, "unmeasured": []})
        cls.submit("fondos/foco", count=3, seed=920)
        cls.submit("fondos/todos", count=1, seed=930)  # a single image: no batch, so no header is left in the gallery

    def mark_discarded(self, key, n):
        self.api("POST", "/api/projects/%s/orders/%s/%s/attempts/%d/mark" % (PROJECT, PROFILE, quote(key, safe=""), n),
                 {"state": "discarded"})

    def test_the_focus_in_the_discards_follows_its_card_and_then_the_restored_one(self):
        key = "fondos/foco"
        self.open(order_route(key), "document.querySelector('.gallery .attempt')")
        for n in (1, 2, 3):
            self.mark_discarded(key, n)
        self.open(order_route(key) + "?a=0", "document.querySelectorAll('.discards [data-discard]').length === 3")
        self.js(self.SECTION + ".open = true")
        # a repaint of the section (here, the error of U) leaves the focus on the same card
        self.js("""(() => { const real = window.fetch; window.fetch = (u, o) => String(u).includes('/mark')
            ? (window.fetch = real, Promise.reject(new TypeError('offline'))) : real(u, o); })()""")
        self.js(self.discarded(2) + ".focus(); true")
        self.page.key("u")
        self.page.wait(self.discarded(2) + ".querySelector('[data-slot=restore-error]')")
        self.assertEqual(self.js("document.activeElement.dataset.discard"), "2")
        # «Recuperar» with the focus on its button: it goes to the restored card, not to the neighbour's button
        self.js(self.discarded(2) + ".querySelector('[data-action=restore]').focus(); true")
        self.js("document.activeElement.click(); true")
        self.page.wait("document.querySelector(\"%s\") && !%s" % (self.card(2), self.discarded(2)))
        self.page.pump(0.3)
        self.assertEqual(self.js("document.activeElement.dataset.attempt"), "2")
        self.assertEqual([a["state"] for a in self.data(key)["attempts"]], ["discarded", "new", "discarded"])
        self.browser.take_problems()

    def test_an_order_with_every_attempt_discarded_does_not_say_it_has_none(self):
        key = "fondos/todos"
        self.open(order_route(key), "document.querySelector('.gallery .attempt')")
        self.mark_discarded(key, 1)
        self.open(order_route(key) + "?a=0", "document.querySelector('.discards [data-discard]')")
        self.assertEqual(self.js("document.querySelector('.gallery .empty p').textContent"), "Todos los intentos están descartados.")
        self.no_problems()

    def discarded(self, n):
        return "document.querySelector(\".discards [data-discard='%d']\")" % n

    def discard(self, n):
        """«No» with a reason on the card of attempt ``n``, until it is in «Descartes» and out of the gallery."""
        self.press(self.card(n), "No")
        self.click("dialog.reason[open] [data-trait=horizon]")
        self.page.wait("%s && !document.querySelector(\"%s\")" % (self.discarded(n), self.card(n)))

    def back_in_the_gallery(self, n):
        self.page.wait("document.querySelector(\"%s\") && !%s" % (self.card(n), self.SECTION))

    def test_a_discard_leaves_the_gallery_for_the_folded_section_and_comes_back(self):
        key = "portada/d1"
        self.order(key)
        self.discard(1)
        self.assertEqual(self.js(self.SECTION + ".querySelector('summary').textContent"), "Descartes (1)")
        self.assertFalse(self.js(self.SECTION + ".open"))  # folded
        card = self.discarded(1)
        self.assertEqual(self.js(card + ".querySelector('.id').textContent"), "q1")
        self.assertRegex(self.js(card + ".querySelector('[data-slot=discard-reason]').textContent"), r"^a mano: \S")
        self.assertEqual(self.js(card + ".querySelector('[data-slot=discard-grade]').textContent"), "sin nota")
        self.assertTrue(self.js(card + ".querySelector('[data-slot=discard-when]').textContent.length > 0"))
        self.assertEqual(self.data(key)["attempts"][0]["state"], "discarded")
        self.press("#toasts", "Deshacer")  # the toast undoes it
        self.back_in_the_gallery(1)
        self.assertEqual(self.data(key)["attempts"][0]["state"], "new")
        self.discard(1)  # and so does U on its card
        self.js(self.SECTION + ".open = true")
        self.js(card + ".scrollIntoView(); true")
        self.page.wait("%s.querySelector('img').complete && %s.querySelector('img').naturalWidth > 0" % (card, card))
        self.js(card + ".focus(); true")
        self.page.key("u")
        self.back_in_the_gallery(1)
        self.page.wait("document.activeElement.dataset.attempt === '1'")  # focus moves after reload() resolves
        self.assertEqual(self.data(key)["attempts"][0]["state"], "new")
        self.no_problems()

    def test_the_proposed_discard_is_offered_in_the_batch_header_and_applied(self):
        self.open(order_route("portada/d2"), "document.querySelector('.gallery .batch-head [data-slot=proposal-apply]')")
        self.assertEqual(self.js("document.querySelector('.gallery .batch-head [data-slot=proposal-count]').textContent"), "2 bajo el umbral")
        self.assertEqual(self.js("document.querySelector('.gallery [data-slot=proposal-apply]').textContent"), "Descartar los 2")
        badged = self.js("[...document.querySelectorAll('.gallery .attempt')].filter(c => c.querySelector('[data-slot=proposed]')).map(c => c.dataset.attempt).sort()")
        self.assertEqual(badged, ["1", "3"])
        self.assertEqual(self.js("document.querySelector(\"%s [data-slot=proposed]\").textContent" % self.card(1)), "Descarte propuesto")
        self.click(".gallery [data-slot=proposal-apply]")
        self.page.wait("document.querySelectorAll('.discards [data-discard]').length === 2")
        self.assertEqual(self.js("[...document.querySelectorAll('.gallery .attempt[data-kind=attempt]')].map(c => c.dataset.attempt)"), ["2"])
        self.assertIsNone(self.js("document.querySelector('.gallery [data-slot=proposal-count]')"))
        reason = self.js(self.discarded(1) + ".querySelector('[data-slot=discard-reason]').textContent")
        self.assertIn("nota 5,2", reason)
        self.assertIn("Ajuste a paleta 41 %", reason)
        self.assertEqual(self.js(self.discarded(1) + ".querySelector('[data-slot=discard-grade]').textContent"), "5,2")
        self.no_problems()

    def auto(self):
        return self.api("GET", "/api/projects/%s/auto-discard" % PROJECT)

    def test_the_switch_turns_the_automatic_discard_on_and_off(self):
        self.open("/p/%s/marca" % PROJECT, "%s && !%s.disabled" % (self.SWITCH, self.SWITCH))
        self.assertFalse(self.js(self.SWITCH + ".checked"))
        self.assertIn("7,0", self.js(self.WHY + ".textContent"))
        self.js(self.SWITCH + ".click(); true")
        self.page.wait("%s.checked && !%s.disabled" % (self.SWITCH, self.SWITCH))
        self.assertTrue(self.auto()["enabled"])
        self.js(self.SWITCH + ".click(); true")
        self.page.wait("!%s.checked && !%s.disabled" % (self.SWITCH, self.SWITCH))
        self.assertFalse(self.auto()["enabled"])
        self.no_problems()

    def test_the_switch_is_disabled_with_the_reason_while_the_grade_is_not_calibrated(self):
        self.calibrate(False)
        self.addCleanup(self.calibrate, True)
        self.open("/p/%s/marca" % PROJECT, "%s && %s.textContent" % (self.WHY, self.WHY))
        self.assertTrue(self.js(self.SWITCH + ".disabled"))
        self.assertFalse(self.js(self.SWITCH + ".checked"))
        self.assertIn("no está calibrada", self.js(self.WHY + ".textContent"))
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class DeliveryList(OrderPages):
    """0.10.0 §2.8: the delivery column and the two filters of the orders list of a project with a brand sheet."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        for key in ("portada/l1", "portada/l2", "portada/l3"):
            cls.submit(key, count=2, mode="brand", piece="cover", subject=SUBJECT, prompt=None)
        from gvig import delivery, failures
        config = cls.root / "galivelop-images.json"
        cfg = json.loads(config.read_text(encoding="utf-8"))
        cfg["brand"].update(gradeCalibrated=True, failureLimit=1)
        config.write_text(json.dumps(cfg), encoding="utf-8")

        def ids(key):
            return [a["id"] for a in orders.get(PROJECT, key, PROFILE)["attempts"]]
        delivery.choose(PROJECT, "portada/l1", PROFILE, ids("portada/l1")[0])
        delivery.approve(PROJECT, "portada/l1", PROFILE, ids("portada/l1")[1])
        orders.set_score(PROJECT, "portada/l2", PROFILE, ids("portada/l2")[0], {"value": 8.5, "traits": [], "unmeasured": []})
        delivery.sync(PROJECT, "portada/l2", PROFILE)
        score = {"value": 2.0, "traits": [], "unmeasured": []}
        orders.set_score(PROJECT, "portada/l3", PROFILE, ids("portada/l3")[0], score)
        if not failures.fail_on_score(PROJECT, "portada/l3", PROFILE, ids("portada/l3")[0], score):
            raise AssertionError("the grade did not count as a failure")

    def keys(self, state, expected):
        self.js("(() => { const s = document.getElementById('f-state'); s.value = '%s'; "
                "s.dispatchEvent(new Event('change')); })()" % state)
        self.page.wait("[...document.querySelectorAll('.order-row .key')].map(k => k.textContent).join() === '%s'" % expected)

    def test_rows_say_their_delivery_and_filter_by_judgement_and_troubleshooting(self):
        self.open("/p/tarkor/pedidos", "document.querySelectorAll('.order-row').length === 3")
        cells = self.js("[...document.querySelectorAll('.order-row')].map(r => r.querySelector('.key').textContent + '=' + "
                        "r.querySelector('[data-col=delivery]').textContent).sort()")
        self.assertEqual(cells, ["portada/l1=entregada · 1 aprobada", "portada/l2=sin entregar · 1 pendiente",
                                 "portada/l3=sin entregar"])
        self.keys("judge", "portada/l2")
        self.keys("blocked", "portada/l3")
        self.no_problems()


@unittest.skipUnless(TOOLS, "ffmpeg and rsvg-convert are needed to compose")
class DeliveryScreen(OrderPages):
    """0.10.0 §2.8: delivery by folders in the order view of a project with a brand sheet. One order per scenario."""

    KEYS = ("portada/e1", "portada/e2", "portada/e3", "portada/e4", "portada/e5", "portada/e6", "portada/e7", "portada/e8",
            "portada/e9", "portada/e10")
    DIALOG = "document.querySelector('dialog.confirm[open]')"

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def prepare(cls):
        for key in cls.KEYS:
            cls.submit(key, count=2, mode="brand", piece="cover", subject=SUBJECT, prompt=None)

    def ids(self, key):
        return sorted(a["id"] for a in self.data(key)["attempts"])

    def folder_count(self, folder):
        return self.js("document.querySelector('.delivery [data-folder=%s] .n').textContent" % folder)

    def waits_count(self, folder, n):
        self.page.wait("document.querySelector('.delivery [data-folder=%s] .n').textContent === '%d'" % (folder, n))

    def choose(self, n):
        self.press(self.card(n), "Elegir")

    def root_file(self, key):
        """Where `choose` puts the chosen file of `key`, before anything is delivered."""
        base = self.data(key)["delivery"]["paths"]["root"]
        template = json.loads((self.root / "galivelop-images.json").read_text())["delivery"]["template"]
        return self.root / base / template.replace("{key}", key).replace("{profile}", PROFILE)

    def test_the_card_counts_the_folders_and_shows_the_leeme(self):
        key = "portada/e1"
        self.order(key)
        one = self.ids(key)[0]
        self.assertEqual([self.folder_count(f) for f in ("root", "approved", "pending", "discards")], ["0"] * 4)
        self.choose(one)
        self.waits_count("root", 1)
        paths_ = self.js("[...document.querySelectorAll('.delivery code.path')].map(c => c.textContent)")
        self.assertEqual(paths_[0], self.data(key)["delivery"]["root"])
        self.assertTrue(paths_[1].endswith("aprobadas"), paths_)
        self.assertEqual(self.js("document.querySelectorAll('.delivery [data-slot=copy]').length"), 4)
        self.click(".delivery [data-slot=readme]")
        self.page.wait("document.querySelector('dialog.readme[open] pre')")
        self.assertIn("q%d" % one, self.js("document.querySelector('dialog.readme pre').textContent"))
        self.no_problems()

    def test_replacing_the_delivered_one_asks_with_both_images(self):
        key = "portada/e2"
        self.order(key)
        one, two = self.ids(key)
        self.choose(one)
        self.waits_count("root", 1)
        self.choose(two)
        self.page.wait(self.DIALOG)
        self.assertEqual(self.js(self.DIALOG + ".querySelectorAll('.pair img').length"), 2)
        self.assertIn("q%d pasa a aprobadas/, q%d pasa a la raíz" % (one, two), self.js(self.DIALOG + ".textContent"))
        self.assertEqual(self.js("document.activeElement.textContent"), "Cancelar")
        self.js("document.activeElement.click()")
        self.page.wait("!" + self.DIALOG)
        self.assertEqual(self.data(key)["chosen"], one)
        self.choose(two)
        self.page.wait(self.DIALOG)
        self.press("dialog.confirm[open]", "Sustituir")
        self.waits_count("approved", 1)
        self.assertEqual(self.data(key)["chosen"], two)
        self.no_problems()

    def test_choosing_another_while_the_first_is_being_delivered_is_not_lost(self):
        key = "portada/e8"
        self.order(key)
        one, two = self.ids(key)
        self.hold("/choose")
        self.choose(one)
        self.page.wait("window.__held.length === 1")
        self.choose(two)
        self.choose(one)  # back to the one under way: nothing is left to do after it
        self.choose(two)
        self.assertEqual(self.js("window.__held.length"), 1)
        self.js("window.__release()")
        self.page.wait(self.DIALOG)
        self.assertIn("q%d pasa a aprobadas/, q%d pasa a la raíz" % (one, two), self.js(self.DIALOG + ".textContent"))
        self.press("dialog.confirm[open]", "Sustituir")
        self.waits_count("approved", 1)
        self.assertEqual(self.data(key)["chosen"], two)
        self.no_problems()

    def test_the_waiting_choice_asks_even_if_the_order_could_not_be_read_again(self):
        key = "portada/e10"
        self.order(key)
        one, two = self.ids(key)
        self.hold("/choose")
        self.choose(one)
        self.page.wait("window.__held.length === 1")
        self.choose(two)
        self.js("""(() => { const prev = window.fetch; window.__cut = 0;
            window.fetch = (u, o) => window.__cut || (o && o.method && o.method !== 'GET')
                || !/\\/orders\\/[^/]+\\/[^/]+$/.test(new URL(String(u), location.href).pathname) ? prev(u, o)
                : (window.__cut = 1, Promise.reject(new TypeError('cut'))); })()""")
        self.js("window.__release()")
        self.page.wait(self.DIALOG)
        self.assertEqual(self.js("window.__cut"), 1)
        self.press("dialog.confirm[open]", "Cancelar")
        self.page.wait("!" + self.DIALOG)
        self.assertEqual(self.data(key)["chosen"], one)

    def test_choosing_another_does_not_wait_for_the_stale_grades(self):
        key = "portada/e9"
        self.order(key)
        one, two = self.ids(key)
        self.hold("/scores")
        self.choose(one)
        self.waits_count("root", 1)
        self.page.wait("window.__held.length === 1")  # painted, with the last request of the reload unanswered
        self.choose(two)
        self.page.wait(self.DIALOG)
        self.press("dialog.confirm[open]", "Cancelar")
        self.page.wait("!" + self.DIALOG)
        self.js("window.__release()")
        self.assertEqual(self.data(key)["chosen"], one)
        self.no_problems()

    def test_replacing_asks_even_if_the_card_has_no_root_file(self):
        key = "portada/e6"
        self.order(key)
        one, two = self.ids(key)
        self.choose(one)
        self.waits_count("root", 1)
        (self.root / self.data(key)["delivery"]["root"]).unlink()
        self.open("/")
        self.order(key)
        self.waits_count("root", 0)
        self.choose(two)
        self.page.wait(self.DIALOG)
        self.press("dialog.confirm[open]", "Cancelar")
        self.page.wait("!" + self.DIALOG)
        self.assertEqual(self.data(key)["chosen"], one)
        self.no_problems()

    def test_approving_without_choosing_leaves_the_root_alone(self):
        key = "portada/e3"
        self.order(key)
        one = self.ids(key)[0]
        self.press(self.card(one), "Aprobar sin elegir")
        self.waits_count("approved", 1)
        self.assertIsNone(self.data(key)["chosen"])
        self.assertEqual(self.folder_count("root"), "0")
        self.page.wait("document.querySelector(\"%s [data-slot=approved]\")" % self.card(one))
        self.assertTrue(self.js("!document.querySelector(\"%s [data-action=approve]\")" % self.card(one)))
        self.no_problems()

    def test_a_foreign_file_blocks_until_confirmed(self):
        key = "portada/e4"
        self.order(key)
        one = self.ids(key)[0]
        target = self.root_file(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"mine")
        self.choose(one)
        self.page.wait(self.DIALOG)
        self.assertIn(target.name, self.js(self.DIALOG + ".textContent"))
        self.press("dialog.confirm[open]", "Cancelar")
        self.page.wait("!" + self.DIALOG)
        self.assertIsNone(self.data(key)["chosen"])
        self.assertEqual(target.read_bytes(), b"mine")
        self.choose(one)
        self.page.wait(self.DIALOG)
        self.press("dialog.confirm[open]", "Guardar copia y seguir")
        self.waits_count("root", 1)
        self.assertEqual(self.data(key)["chosen"], one)
        self.assertNotEqual(target.read_bytes(), b"mine")
        self.assertEqual([p for p in self.browser.take_problems() if "409" not in p], [])

    def test_delivering_from_resources_asks_before_replacing_a_foreign_file(self):
        from gvig import orders
        key = "portada/e7"
        self.order(key)
        one = self.ids(key)[0]
        target = self.root_file(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"mine")
        self.addCleanup(target.unlink, missing_ok=True)  # the folder is shared by every order of the class
        orders._modify(PROJECT, key, PROFILE, lambda o: o.update(chosen=one))  # chosen, never delivered
        card = '[data-resource="chosen:%s:%s"]' % (PROFILE, key)
        self.open("/p/%s/marca?s=recursos" % PROJECT, q(card + " [data-act=deliver]"))
        self.click(card + " [data-act=deliver]")
        self.page.wait(self.DIALOG)
        self.assertIn(target.name, self.js(self.DIALOG + ".textContent"))
        self.press("dialog.confirm[open]", "Guardar copia y seguir")
        self.page.wait("!" + q(card))
        self.assertNotEqual(target.read_bytes(), b"mine")
        self.assertEqual([p for p in self.browser.take_problems() if "409" not in p], [])

    def test_delivery_errors_stay_on_the_card_with_the_path(self):
        key = "portada/e5"
        self.order(key)
        one, two = self.ids(key)
        self.press(self.card(one), "Aprobar sin elegir")
        self.waits_count("approved", 1)
        readme = self.root / self.data(key)["delivery"]["paths"]["root"] / "LEEME.md"
        self.addCleanup(readme.unlink, missing_ok=True)  # the folder is shared by every order of the class
        readme.write_text("edited by hand", encoding="utf-8")
        self.press(self.card(two), "No")
        self.page.wait("document.querySelector('dialog.reason[open]')")
        self.press("dialog.reason[open]", "Sin motivo")
        self.page.wait("document.querySelector('.delivery [data-slot=delivery-problem]')")
        text = self.js("document.querySelector('.delivery [data-slot=delivery-problem]').textContent")
        self.assertIn("delivery.foreign_file", text)
        self.assertIn(self.data(key)["delivery"]["paths"]["root"], text)
        self.assertEqual(self.data(key)["attempts"][1]["state"], "discarded")
        self.no_problems()


CHILD_SHEET = {"schemaVersion": 1, "name": "tarkor", "extends": "base", "closing": "Child closing."}


def q(selector):
    return "document.querySelector(%s)" % json.dumps(selector)


def tiny_png():
    """A valid 1×1 white PNG."""
    import struct
    import zlib

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xff\xff\xff")) + chunk(b"IEND", b""))


class BrandResources(UiBase):
    """0.10.0 step 6c (§2.11): the «Recursos» subtab. `tarkor` inherits from `base` (the portal sheet), whose only
    reference is `refs/q311.png` in the root of `base`."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)
        cls.base = cls.tmp / "base"
        shutil.copytree(cls.root, cls.base)
        cfg_path = cls.base / "galivelop-images.json"
        cfg = json.loads(cfg_path.read_text())
        cfg["name"] = "base"
        cfg_path.write_text(json.dumps(cfg))
        cls.sheet = cls.root / "marca.json"
        for path in (cls.base / "refs" / "q311.png", cls.root / "marca" / "ref.png"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(tiny_png())

    @classmethod
    def prepare(cls):
        run_cli("project", "add", str(cls.base))

    INHERITED = '[data-resource="base:refs/q311.png"]'
    MINE = '[data-resource="marca/ref.png"]'
    GONE = '[data-resource="marca/gone.png"]'

    def setUp(self):
        from gvig import sheetedit
        self.sheet.write_text(json.dumps(CHILD_SHEET), encoding="utf-8")
        shutil.rmtree(sheetedit._history_dir(PROJECT), ignore_errors=True)
        super().setUp()

    def own(self):
        return json.loads(self.sheet.read_text(encoding="utf-8"))

    def text(self, selector):
        return self.js(q(selector) + ".textContent")

    def open_resources(self, wait):
        self.open("/p/%s/marca?s=recursos" % PROJECT, q(wait))

    def add(self, path):
        self.js("(() => { const el = document.getElementById('resources-path'); el.focus(); el.value = %s; return true; })()"
                % json.dumps(path))
        self.click("[data-resources=add] button[type=submit]")

    def confirm_open(self):
        self.page.wait(q("dialog.confirm[open]"))
        self.assertEqual(self.js("document.activeElement.textContent"), "Cancelar")  # the safe answer has the focus

    def test_adding_by_path_leaves_the_inherited_list_and_it_can_go_back(self):
        self.open_resources(self.INHERITED)
        self.assertEqual(self.text(self.INHERITED + " [data-chip=reference]"), "referencia de base")
        self.assertIn("from=base", self.js(q(self.INHERITED + " img") + ".src"))
        self.page.wait(q(self.INHERITED + " img") + ".naturalWidth === 1")  # served from the root of the parent
        self.assertIn("«base» (1)", self.text("[data-resources=inherited]"))
        self.assertFalse(self.js("!!" + q(self.INHERITED + " [data-act=use]")))  # it is not a file of this project
        self.assertFalse(self.js("!!" + q("[data-act=inherit]")))
        self.add("marca/ref.png")
        self.confirm_open()
        self.assertIn("«base» que deja de usar: 1", self.text("dialog [data-resources=leaves]"))  # Q-47
        self.assertIn("marca/ref.png", self.text('dialog [data-change="acceptance.references"]'))
        self.assertEqual(self.own(), CHILD_SHEET)  # the dry run wrote nothing
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q(self.MINE + " [data-act=remove]"))
        self.assertEqual(self.own()["acceptance"]["references"], ["marca/ref.png"])
        self.assertFalse(self.js("!!" + q(self.INHERITED)))  # the own list replaces the inherited one
        self.assertEqual(self.text(self.MINE + " [data-chip=reference]"), "es referencia")
        self.assertEqual(self.js("document.activeElement.closest('[data-resource]').dataset.resource"), "marca/ref.png")
        self.assertEqual(self.js("document.getElementById('resources-path').value"), "")
        self.js(q("[data-act=inherit]") + ".focus(); true")
        self.click("[data-act=inherit]")
        self.confirm_open()
        self.assertFalse(self.js("!!" + q("dialog [data-resources=leaves]")))
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q(self.INHERITED))
        self.assertNotIn("references", self.own().get("acceptance", {}))
        self.assertTrue(self.js("document.activeElement.id === 'resources-path'"))  # its button is gone: the field
        self.no_problems()

    def edit_closing(self, text):
        """From «Recursos» (already built), opens the registers card of «Hoja» and types a closing."""
        self.click("#sub-hoja")
        self.page.wait(q("[data-edit=registers]"))
        self.click("[data-edit=registers]")
        self.page.wait(q("form[data-editing=registers]"))
        self.js("%s.value = %s; true" % (q('[data-field="closing"] textarea'), json.dumps(text)))

    def test_saving_in_the_sheet_leaves_the_references_usable(self):
        self.open_resources(self.INHERITED)
        self.add("marca/nope.png")  # what is typed by path survives the refresh
        self.page.wait("!" + q("#resources-path-error") + ".hidden")
        self.edit_closing("Edited in the browser.")
        self.click("[data-sheet=save]")
        self.confirm_open()
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]"))
        self.click("#sub-recursos")
        self.page.wait(q(self.INHERITED))
        self.assertEqual(self.js("document.getElementById('resources-path').value"), "marca/nope.png")
        self.add("marca/ref.png")
        self.page.wait(q("dialog.confirm[open]") + " || " + q("[data-resources=changed]"))
        self.assertFalse(self.js("!!" + q("[data-resources=changed]")))

    def test_a_reference_change_asks_before_losing_what_is_typed_in_the_sheet(self):
        self.open_resources(self.INHERITED)
        self.edit_closing("Not saved yet.")
        self.click("#sub-recursos")
        self.add("marca/ref.png")
        self.confirm_open()
        self.assertTrue(self.js("!!" + q("dialog [data-resources=unsaved]")))
        self.click("dialog.confirm .btn:not(.btn-primary)")
        self.page.wait("!" + q("dialog.confirm"))
        self.assertEqual(self.own(), CHILD_SHEET)
        self.click("#sub-hoja")
        self.assertEqual(self.js(q('[data-field="closing"] textarea') + ".value"), "Not saved yet.")

    def test_a_path_that_is_not_there_or_leaves_the_root_says_why_next_to_the_field(self):
        self.open_resources(self.INHERITED)
        self.add("")
        self.page.wait("!" + q("#resources-path-error") + ".hidden")
        self.assertEqual(self.text("#resources-path-error"), "Escribe la ruta del archivo.")
        self.add("marca/nope.png")
        self.page.wait(q("#resources-path-error") + ".textContent.includes('marca/nope.png')")  # the API names the path
        self.assertEqual(self.js("document.activeElement.id"), "resources-path")
        self.add("../fuera.png")
        self.page.wait("(() => { const p = %s; return !p.hidden && p.textContent && !p.textContent.includes('nope'); })()"
                       % q("#resources-path-error"))
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.own(), CHILD_SHEET)

    def test_a_reference_that_no_longer_exists_is_marked_and_removed_and_esc_gives_the_focus_back(self):
        self.sheet.write_text(json.dumps(dict(CHILD_SHEET, acceptance={"references": ["marca/ref.png", "marca/gone.png"]})),
                              encoding="utf-8")
        self.open_resources(self.GONE)
        self.assertTrue(self.js(q(self.GONE) + ".classList.contains('is-missing')"))
        self.assertFalse(self.js("!!" + q(self.GONE + " img")))
        self.assertIn("ya no existe", self.text(self.GONE))
        self.assertEqual(self.js("document.querySelectorAll('[data-resource]').length"), 2)
        self.click("[data-filter=delivered]")
        self.page.wait(q("[data-resources=empty-filter]"))
        self.assertEqual(self.js("document.activeElement.dataset.filter"), "delivered")
        self.assertEqual(self.js("document.activeElement.getAttribute('aria-pressed')"), "true")
        self.click("[data-filter=reference]")
        self.page.wait("document.querySelectorAll('[data-resource]').length === 2")
        self.click(self.GONE + " [data-act=remove]")
        self.confirm_open()
        self.assertFalse(self.js("!!" + q("dialog [data-resources=leaves]")))  # the list is already its own
        self.page.key("Escape")
        self.page.wait("!" + q("dialog.confirm"))
        self.assertEqual(self.js("document.activeElement.dataset.act"), "remove")
        self.assertEqual(self.js("document.activeElement.closest('[data-resource]').dataset.resource"), "marca/gone.png")
        self.assertEqual(len(self.own()["acceptance"]["references"]), 2)
        self.click(self.GONE + " [data-act=remove]")
        self.confirm_open()
        self.click("dialog.confirm .btn-danger")
        self.page.wait(q(self.MINE) + " && !" + q(self.GONE))
        self.assertEqual(self.own()["acceptance"]["references"], ["marca/ref.png"])
        self.assertEqual(self.js("document.activeElement.id"), "resources-path")


class BrandSheetEdit(UiBase):
    """0.10.0 step 6c (§2.12): the cards of the sheet are edited from the UI. `tarkor` inherits from `base` (the portal
    sheet) and only has its own closing."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)
        cls.base = cls.tmp / "base"
        shutil.copytree(cls.root, cls.base)
        cfg_path = cls.base / "galivelop-images.json"
        cfg = json.loads(cfg_path.read_text())
        cfg["name"] = "base"
        cfg_path.write_text(json.dumps(cfg))
        cls.sheet = cls.root / "marca.json"
        cls.parent_text = (cls.base / "marca.json").read_text(encoding="utf-8")

    @classmethod
    def prepare(cls):
        run_cli("project", "add", str(cls.base))

    def setUp(self):
        from gvig import sheetedit
        self.sheet.write_text(json.dumps(CHILD_SHEET), encoding="utf-8")
        (self.base / "marca.json").write_text(self.parent_text, encoding="utf-8")
        for name in (PROJECT, "base"):
            shutil.rmtree(sheetedit._history_dir(name), ignore_errors=True)
        super().setUp()

    def own(self, root=None):
        return json.loads(((root or self.root) / "marca.json").read_text(encoding="utf-8"))

    def edit(self, card, project=PROJECT):
        self.open("/p/%s/marca" % project, q("[data-edit=%s]" % card))
        self.click("[data-edit=%s]" % card)
        self.page.wait(q("form[data-editing=%s]" % card))

    def fill(self, field, value, control="input, textarea"):
        self.js("""(() => { const el = %s.querySelector(%s); el.focus(); el.value = %s;
            el.dispatchEvent(new Event('input', {bubbles: true})); return true; })()"""
                % (q('[data-field="%s"]' % field), json.dumps(control), json.dumps(value)))

    def save(self):
        self.click("[data-sheet=save]")

    def confirm_open(self):
        self.page.wait(q("dialog.confirm[open]"))
        self.assertEqual(self.js("document.activeElement.textContent"), "Cancelar")  # the safe answer has the focus

    def text(self, selector):
        return self.js(q(selector) + ".textContent")

    def focused_field(self):
        return self.js("document.activeElement.closest('[data-field]').dataset.field")

    def test_a_colour_is_confirmed_before_and_after_saved_as_own_and_undone(self):
        self.edit("palette")
        self.assertEqual(self.focused_field(), "palette.paper.$value")
        self.assertFalse(self.js("!!" + q("[data-revert]")))  # nothing own in the palette: nothing to go back to
        self.fill("palette.paper.$value", "#fafafa")
        self.save()
        self.confirm_open()
        change = self.text('dialog [data-change="palette.paper.$value"]')
        self.assertIn("(sin valor propio)", change)
        self.assertIn("#fafafa", change)
        self.assertIn("tarkor: marca.json", self.text("dialog [data-plan=files]"))
        self.assertIn("gvig brand md --write", self.text("dialog [data-plan=no-markdown]"))
        self.assertIn("desactualizadas en: tarkor", self.text("dialog [data-plan=stale]"))
        self.assertFalse(self.js("!!" + q("dialog [data-plan=children]")))  # nobody inherits from tarkor
        self.assertEqual(self.own(), CHILD_SHEET)  # the dry run wrote nothing
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]") + " && " + q("[data-role=paper] code") + ".textContent === '#fafafa'")
        self.assertEqual(self.own()["palette"]["paper"]["$value"], "#fafafa")
        self.assertEqual(self.js(q("[data-role=paper] [data-origin]") + ".dataset.origin"), "own")
        self.assertEqual(self.js(q("[data-role=ink] [data-origin]") + ".dataset.origin"), "inherited")
        self.assertRegex(self.text("[data-sheet=undo-date]"), r"Último guardado: .*\d")
        self.click("[data-sheet=undo]")
        self.confirm_open()
        self.click("dialog.confirm .btn-danger")
        self.page.wait(q("[data-role=paper] code") + ".textContent === '#fbfcfd' && !" + q("[data-sheet=undo]"))
        self.assertEqual(self.own(), CHILD_SHEET)
        self.no_problems()

    def test_a_server_error_shows_next_to_its_field_and_esc_cancels_the_card(self):
        self.edit("palette")
        self.fill("palette.paper.$value", "#12")
        self.save()
        error = '[data-error="palette.paper.$value"]'
        self.page.wait("!%s.hidden" % q(error))
        self.assertIn("/palette/paper/$value", self.text(error))  # the server's own message, with its path
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.js("document.activeElement.getAttribute('aria-invalid')"), "true")
        self.assertEqual(self.focused_field(), "palette.paper.$value")
        self.assertTrue(self.js(q('[data-error="palette.ink.$value"]') + ".hidden"))
        self.page.key("Escape")
        self.page.wait("!" + q("form[data-editing]"))
        self.assertEqual(self.js("document.activeElement.dataset.edit"), "palette")
        self.assertFalse(self.js(q("[data-card=palette] .sheet-card-body") + ".hidden"))
        self.assertEqual(self.own(), CHILD_SHEET)

    def test_back_to_inherited_only_where_the_value_is_own(self):
        self.edit("registers")
        self.assertEqual(self.js("[...document.querySelectorAll('[data-revert]')].map(b => b.dataset.revert).join()"), "closing")
        marks = self.js("[...document.querySelectorAll('.sheet-unit')].map(u => u.dataset.unit + ':' + u.querySelector('[data-origin]').dataset.origin).join()")
        self.assertEqual(marks, "registers.engraved:inherited,registers.line:inherited,closing:own")
        self.click("[data-revert=closing]")
        self.assertTrue(self.js(q("[data-unit=closing] fieldset") + ".disabled"))
        self.assertEqual(self.js(q("[data-revert=closing]") + ".getAttribute('aria-pressed')"), "true")
        self.save()
        self.confirm_open()
        change = self.text("dialog [data-change=closing]")
        self.assertIn("Child closing.", change)
        self.assertIn("(vuelve al heredado)", change)
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]") + " && !" + q("[data-card=registers]") + ".textContent.includes('Child closing.')")
        self.assertNotIn("closing", self.own())
        self.assertIn("No photographic rendering", self.text("[data-card=registers]"))  # the parent's closing again

    def test_the_parent_exceptions_are_not_edited_nor_copied_into_the_child(self):
        self.edit("vetoes")
        rows = "document.querySelectorAll('[data-exception=row]').length"
        self.assertEqual(self.js(rows), 0)
        self.assertIn("Las excepciones heredadas", self.text('[data-unit="vetoes.exceptions"]'))
        self.click("[data-add=exception]")
        self.js("""(() => { const [term, pieces] = document.querySelectorAll('[data-exception=row] input');
            term.value = 'boat'; pieces.value = 'cover'; return true; })()""")
        self.save()
        self.confirm_open()
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]"))
        self.assertEqual(self.own()["vetoes"]["exceptions"], [{"term": "boat", "pieces": ["cover"]}])
        self.click("[data-edit=vetoes]")
        self.assertEqual(self.js(rows), 1)  # only the child's own one
        self.no_problems()

    def test_an_inherited_value_cannot_be_emptied_and_an_own_one_returns_to_it(self):
        self.edit("palette")
        field = "palette.paper.promptName"
        self.fill(field, "")
        self.save()
        self.page.wait("!%s.hidden" % q('[data-error="%s"]' % field))
        self.assertIn("no se puede vaciar", self.text('[data-error="%s"]' % field))
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.own(), CHILD_SHEET)
        self.sheet.write_text(json.dumps(dict(CHILD_SHEET, vetoes={"fillPhrase": "own phrase"})), encoding="utf-8")
        self.edit("vetoes")
        self.fill("vetoes.fillPhrase", "")
        self.save()
        self.confirm_open()
        self.assertIn("(vuelve al heredado)", self.text('dialog [data-change="vetoes.fillPhrase"]'))

    def test_only_one_card_is_edited_and_typed_changes_are_not_lost_silently(self):
        self.edit("palette")
        self.fill("palette.paper.$value", "#fafafa")
        self.click("[data-edit=registers]")
        self.page.wait(q("dialog.confirm[open]"))
        self.click("dialog.confirm .btn:not(.btn-danger)")
        self.page.wait("!" + q("dialog.confirm"))
        self.assertFalse(self.js("!!" + q("form[data-editing=registers]")))
        self.assertEqual(self.js(q('[data-field="palette.paper.$value"] input') + ".value"), "#fafafa")
        self.click("[data-edit=registers]")
        self.page.wait(q("dialog.confirm[open]"))
        self.click("dialog.confirm .btn-danger")
        self.page.wait(q("form[data-editing=registers]"))
        self.assertEqual(self.js("document.querySelectorAll('form[data-editing]').length"), 1)
        self.click("[data-edit=palette]")  # nothing typed in registers: no question
        self.page.wait(q("form[data-editing=palette]") + " && !" + q("form[data-editing=registers]"))
        self.assertFalse(self.js("!!" + q("dialog.confirm")))

    def test_a_sheet_changed_on_disk_is_not_saved_and_offers_to_reload(self):
        self.edit("registers")
        self.fill("closing", "Edited in the browser.")
        by_hand = dict(CHILD_SHEET, closing="Edited by hand.")
        self.sheet.write_text(json.dumps(by_hand), encoding="utf-8")
        self.save()
        self.page.wait(q("[data-sheet=changed]"))
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.own(), by_hand)
        self.click("[data-sheet=reload]")
        self.page.wait("!%s && %s.textContent.includes('Edited by hand.')" % (q("form[data-editing]"), q("[data-card=registers]")))
        self.assertEqual(self.own(), by_hand)

    def test_a_parent_lists_who_inherits_and_cancel_writes_nothing(self):
        self.edit("vetoes", "base")
        self.assertFalse(self.js("!!" + q("form [data-origin]")))  # no parent: no own/inherited marks
        self.fill("vetoes.colorWords", "teal", "input")
        self.click('[data-field="vetoes.colorWords"] [data-add=item]')
        self.click('[data-field="vetoes.colorWords"] [data-item=white] button')
        self.save()
        self.confirm_open()
        self.assertIn('["golden","red","teal"]', self.text('dialog [data-change="vetoes.colorWords"]'))
        kids = self.text("dialog [data-plan=children]")
        self.assertIn("tarkor", kids)
        self.assertIn("directo", kids)
        self.assertIn("desactualizadas en: base, tarkor", self.text("dialog [data-plan=stale]"))
        self.click("dialog.confirm .btn:not(.btn-primary)")
        self.page.wait("!" + q("dialog.confirm"))
        self.assertEqual((self.base / "marca.json").read_text(encoding="utf-8"), self.parent_text)
        self.assertTrue(self.js("!!" + q("form[data-editing=vetoes]")))  # still editing, nothing lost
        self.assertEqual(self.js("document.activeElement.dataset.sheet"), "save")

    def test_prompt_words_are_edited_on_the_identity_card(self):
        self.edit("identity")
        self.fill("promptWords", "90", "input")
        self.save()
        self.confirm_open()
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]") + " && " + q("[data-sheet=words]") + ".textContent.includes('de 90 a 200')")
        self.assertEqual(self.own()["promptWords"], {"min": 90, "max": 200})
        self.assertEqual(self.js(q("[data-sheet=words] [data-origin]") + ".dataset.origin"), "own")
        self.assertEqual(self.js("document.activeElement.dataset.sheet"), "done")
        self.no_problems()

    def send(self):
        """Save, check the confirmation and accept it."""
        self.save()
        self.confirm_open()
        self.click("dialog.confirm .btn-primary")

    def test_a_piece_type_is_edited_within_its_range_and_goes_back_to_inherited(self):
        self.edit("pieces")
        count = '[data-field="pieceTypes.icon.count"]'
        self.assertEqual(self.js("(el => el.min + '-' + el.max)(%s)" % q(count + " input")), "1-50")  # the schema range
        self.assertIn("(1–50)", self.text(count + " label"))
        self.assertEqual(self.js(q('[data-unit="pieceTypes.icon"] [data-origin]') + ".dataset.origin"), "inherited")
        self.assertFalse(self.js("!!" + q("[data-revert]")))  # no own piece type: nothing to go back to
        self.fill("pieceTypes.icon.count", "99", "input")
        self.save()
        error = '[data-error="pieceTypes.icon.count"]'
        self.page.wait("!%s.hidden" % q(error))
        self.assertIn("/pieceTypes/icon/count", self.text(error))  # the server's message, next to its field
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.focused_field(), "pieceTypes.icon.count")
        self.assertEqual(self.own(), CHILD_SHEET)
        refused = self.browser.take_problems()  # the refused dry run is the only thing the console may hold so far
        self.assertEqual([p for p in refused if not SHEET_REFUSED.match(p)], [])
        self.fill("pieceTypes.icon.count", "7", "input")
        self.save()
        self.confirm_open()
        self.assertIn("7", self.text('dialog [data-change="pieceTypes.icon.count"]'))
        self.click("dialog.confirm .btn-primary")
        self.page.wait(q("[data-sheet=done]") + " && " + q("[data-piece=icon]") + ".cells[5].textContent === '7'")
        own = self.own()["pieceTypes"]["icon"]
        self.assertEqual((own["count"], sorted(own)), (7, ["count", "label", "profile", "register"]))
        self.assertEqual(self.js(q("[data-piece=icon] [data-origin]") + ".dataset.origin"), "own")
        self.click("[data-edit=pieces]")
        self.page.wait(q("form[data-editing=pieces]"))
        self.assertEqual(self.js("[...document.querySelectorAll('[data-revert]')].map(b => b.dataset.revert).join()"), "pieceTypes.icon")
        self.click('[data-revert="pieceTypes.icon"]')
        self.send()
        self.page.wait("!" + q("form[data-editing]") + " && " + q("[data-piece=icon] [data-origin]") + ".dataset.origin === 'inherited'")
        self.assertEqual(self.own(), CHILD_SHEET)
        self.no_problems()

    def test_acceptance_gets_a_trait_only_a_person_judges(self):
        self.edit("acceptance")
        self.click("[data-add=labelled]")
        self.assertEqual(self.js("document.activeElement.closest('[data-labelled]').dataset.labelled"), "row")  # the new row has the focus
        self.js("""(() => { const row = [...document.querySelectorAll('[data-labelled=row]')].pop();
            row.querySelectorAll('input').forEach((el, i) => { el.value = ['mood', 'Ánimo', 'Mood'][i]; el.dispatchEvent(new Event('input', {bubbles: true})); });
            return true; })()""")
        self.send()
        self.page.wait(q("[data-sheet=done]") + " && " + q("[data-card=acceptance]") + ".textContent.includes('Ánimo')")
        self.assertIn({"id": "mood", "label": {"es": "Ánimo", "en": "Mood"}}, self.own()["acceptance"]["unmeasured"])
        self.no_problems()

    def test_a_sheet_with_errors_is_edited_and_its_save_refused_until_it_is_mended(self):
        self.sheet.write_text(json.dumps({**CHILD_SHEET, "promptWords": {"min": 0, "max": 200}}), encoding="utf-8")
        self.edit("registers")
        self.assertIn("/promptWords/min", self.text("[data-sheet=errors]"))
        self.assertIn("se puede editar igual", self.text("[data-sheet=broken]"))
        self.assertEqual(self.text("[data-sheet=chain]"), "tarkor")  # the own sheet, not resolved
        self.fill("closing", "Other closing.", "textarea")
        self.save()
        self.page.wait(q("form [data-sheet=save-error]"))
        self.assertIn("/promptWords/min", self.text("form [data-sheet=save-error]"))  # refused for the error that remains
        self.assertFalse(self.js("!!" + q("dialog.confirm")))
        self.assertEqual(self.own()["closing"], "Child closing.")
        self.page.key("Escape")
        self.page.wait("!" + q("form[data-editing]"))
        self.click("#sub-probar")
        self.page.wait(q("#subpanel-probar .notice-warn"))
        self.click("#sub-hoja")
        self.click("[data-edit=identity]")
        self.page.wait(q("form[data-editing=identity]"))
        self.fill("promptWords", "90", "input")
        self.send()
        self.page.wait(q("[data-sheet=done]") + " && !" + q("[data-sheet=errors]") + " && " + q("[data-sheet=chain]") + ".textContent.includes('base')")
        self.assertEqual(self.own()["promptWords"], {"min": 90, "max": 200})
        self.click("#sub-probar")  # built again from the mended sheet
        self.page.wait(q("#subpanel-probar textarea") + " && !" + q("#subpanel-probar .notice-warn"))


@unittest.skipUnless(browser.find_browser(), "no Firefox/Chrome found (set GIMG_TEST_BROWSER)")
class TrayScreen(UiBase):
    """0.11.0 step 4a: the Bandeja tab, its filters, Aplicar and Responder yo, and the header pill."""

    @classmethod
    def prepare(cls):
        cls.submit("fondos/uno", count=1)
        run_cli("agent", "ask", "--project", PROJECT, "--type", "choice", "--order", "%s/fondos/uno" % PROFILE)
        run_cli("agent", "answer", "1", "--project", PROJECT, "--by", "claude", "--answer", '{"attempt": 1, "reason": "la mas limpia"}')
        run_cli("agent", "ask", "--project", PROJECT, "--type", "judgment", "--order", "%s/fondos/uno" % PROFILE)

    def test_the_pill_counts_the_pending_and_links_to_the_tray_and_b_goes_there(self):
        self.open("/", "document.querySelector('[data-slot=tray-pill]')")
        self.assertIn("1", self.js("document.querySelector('[data-slot=tray-pill]').textContent"))
        self.assertEqual(self.js("document.querySelector('[data-slot=tray-pill]').getAttribute('href')"), "#/p/tarkor/bandeja")
        self.js("document.dispatchEvent(new KeyboardEvent('keydown', {key: 'B', bubbles: true}))")
        self.page.wait("location.hash === '#/p/tarkor/bandeja'")
        self.no_problems()

    def test_filters_show_pending_then_answered_and_apply_closes_the_task(self):
        self.open("/p/tarkor/bandeja", "document.querySelector('.tray-card')")
        self.assertEqual(self.js("document.querySelectorAll('.tray-card').length"), 1)
        self.assertEqual(self.js("document.querySelector('.tray-card').dataset.type"), "judgment")
        self.assertTrue(self.js("document.querySelector('[data-slot=last-read]').textContent.includes('gvig agent todo')"))
        self.click("[data-filter=answered]")
        self.page.wait("document.querySelector('.tray-card[data-state=answered]')")
        self.assertTrue(self.js("document.querySelector('.tray-card [data-act=apply]') !== null"))
        self.click(".tray-card [data-act=apply]")
        self.page.wait("!document.querySelector('.tray-card') && document.querySelector('.empty')")
        self.click("[data-filter=closed]")
        self.page.wait("document.querySelector('.tray-card[data-state=applied]')")
        self.assertFalse(self.js("document.querySelector('.tray-card [data-act=apply]') !== null"))
        self.no_problems()

    def test_answer_myself_sends_the_json_as_the_person_and_shows_a_server_error(self):
        self.open("/p/tarkor/bandeja", "document.querySelector('.tray-card[data-state=pending] [data-act=answer]')")
        self.click(".tray-card [data-act=answer]")
        self.page.wait("document.querySelector('[data-slot=editor] textarea')")
        self.js("(() => { const a = document.querySelector('[data-slot=editor] textarea'); a.value = '{\"nope\": 1}'; })()")
        self.click("[data-act=send]")
        self.page.wait("document.querySelector('.toast-bad')")  # tray.invalid_answer: the editor stays open
        self.assertTrue(self.js("document.querySelector('[data-slot=editor]') !== null"))
        self.page.pump(0.3)
        self.browser.take_problems()  # the 400 is expected: it is the console line of the failed request


class AppScreen(UiBase):
    """0.12.0 step 4: the Application screen. The network is a fake one and HOME a temporary folder: nothing real is
    asked, downloaded or written. The 409 and 502 of the failed cases are the expected console lines of the requests."""
    NEWER = "99.0.0"

    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        shutil.rmtree(self.home, ignore_errors=True)
        self.home.mkdir()
        env = mock.patch.dict(os.environ, {"HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("XDG_DATA_HOME", None)
        shutil.rmtree(appinstall.app_dir(), ignore_errors=True)  # the data folder is shared by the class: no install yet
        appinstall.manifest_path().unlink(missing_ok=True)
        self.net = FakeNet()
        fetch = mock.patch("gvig.appinstall.fetch_url", side_effect=self.net)
        fetch.start()
        self.addCleanup(fetch.stop)
        self.addCleanup(self.reset_language)

    def reset_language(self):
        self.page.evaluate("localStorage.removeItem('gvig.lang')")

    def from_app(self, where="app"):
        patcher = mock.patch.object(server, "_installed_from", return_value=where)
        patcher.start()
        self.addCleanup(patcher.stop)

    def install(self, version):
        self.net.add(version)
        appinstall.install(fetch=self.net, home=self.home)

    def open_app(self, route, wait):
        self.set_language("es")  # a tab of another test may have left English
        self.open(route, wait)

    def text(self, slot):
        return self.js("(document.querySelector('[data-slot=%s]') || {}).textContent || null" % slot)

    def focused_act(self):
        return self.js("(document.activeElement && document.activeElement.dataset.act) || null")

    def expected_failure(self):
        self.page.pump(0.3)
        problems = self.browser.take_problems()
        self.assertTrue(all(re.search(r"409|502", p) for p in problems), problems)

    def test_from_the_repository_says_so_and_has_no_update_button(self):
        self.net.add(self.NEWER)
        self.open_app("/app", "document.querySelector('[data-slot=app-card]')")
        self.assertEqual(self.text("installed"), "Instalada desde el repositorio")
        self.assertEqual(self.text("published"), self.NEWER)
        self.assertIsNotNone(self.text("repo"))
        self.assertFalse(self.js("document.querySelector('[data-act=update]') !== null"))
        self.assertIn("Aplicación", self.js("document.querySelector('#crumbs').textContent"))
        self.no_problems()

    def test_without_network_it_says_it_could_not_check_and_keeps_the_installed_version(self):
        self.install(__version__)
        self.from_app()
        self.net.offline = True
        self.open_app("/app", "document.querySelector('[data-slot=app-card]')")
        self.assertIn("No se pudo consultar", self.text("offline"))
        self.assertTrue(self.text("installed").startswith(__version__))
        self.assertEqual(self.text("published"), "–")
        self.assertFalse(self.js("document.querySelector('[data-act=update]') !== null"))
        self.net.offline = False
        self.net.add(__version__)
        self.click("[data-act=recheck]")
        self.page.wait("document.querySelector('[data-slot=state]')")
        self.assertEqual(self.text("state"), "Al día")
        self.assertIsNone(self.text("restart"))
        self.assertEqual(self.focused_act(), "recheck")  # repainting removed the clicked button: focus comes back
        self.no_problems()

    def test_a_newer_release_is_updated_and_the_restart_is_explained(self):
        self.install(__version__)
        self.net.add(self.NEWER)
        self.from_app()
        self.open_app("/", "document.querySelector('#app-link')")
        self.click("#app-link")
        self.page.wait("document.querySelector('[data-act=update]')")
        self.assertEqual(self.text("state"), "Hay una nueva versión: " + self.NEWER)
        self.assertIsNone(self.text("restart"))  # nothing was updated: no notice
        gate, real_get = threading.Event(), self.net.get

        def slow_download(url):
            if url.endswith(".tar.gz"):
                self.assertTrue(gate.wait(30), "the test did not release the download")
            return real_get(url)

        self.net.get = slow_download
        self.click("[data-act=update]")
        self.page.wait("document.querySelector('[data-slot=updating]')")
        self.assertTrue(self.js("document.querySelector('[data-act=recheck]').disabled"))  # no read over the update
        gate.set()
        self.page.wait("document.querySelector('[data-slot=restart]')")
        self.assertEqual(self.focused_act(), "recheck")
        notice = self.text("restart")
        for needle in ("Hay que reiniciar el servicio", self.NEWER, "gvig serve --stop", "gvig ui"):
            self.assertIn(needle, notice)
        self.assertTrue(self.text("installed").startswith(self.NEWER))
        self.assertEqual(self.text("state"), "Al día")
        self.assertFalse(self.js("document.querySelector('[data-act=update]') !== null"))
        self.assertEqual(appinstall.read_manifest()["version"], self.NEWER)
        self.js("location.reload()")  # the notice does not depend on the answer of the update: the versions say it
        self.page.wait("document.querySelector('[data-slot=restart]')")
        self.no_problems()

    def test_a_failed_update_shows_the_translated_error_and_leaves_the_screen_working(self):
        self.install(__version__)
        self.net.add(self.NEWER, sums="%s  galivelop-image-generator-v%s.tar.gz\n" % ("0" * 64, self.NEWER))
        self.from_app()
        self.open_app("/app", "document.querySelector('[data-act=update]')")
        self.click("[data-act=update]")
        self.page.wait("document.querySelector('.toast-bad')")
        self.assertIn("SHA256SUMS", self.js("document.querySelector('.toast-bad').textContent"))
        self.page.wait("document.querySelector('[data-act=update]:not([disabled])')")  # the screen is read again
        self.assertEqual(self.focused_act(), "update")
        self.assertTrue(self.text("installed").startswith(__version__))
        self.assertIsNone(self.text("restart"))
        self.expected_failure()

    def test_in_english_and_with_the_server_refusing_the_update(self):
        self.install(__version__)
        self.net.add(self.NEWER)
        self.from_app()
        self.open_app("/app", "document.querySelector('[data-act=update]')")
        self.js("(() => { const s = document.getElementById('lang'); s.value = 'en'; s.dispatchEvent(new Event('change')); })()")
        self.page.wait("document.querySelector('[data-act=update]') && document.querySelector('[data-act=update]').textContent === 'Update to %s'" % self.NEWER)
        self.from_app("repo")  # the server now says it runs from a repository
        self.click("[data-act=update]")
        self.page.wait("document.querySelector('[data-slot=repo]')")  # refused, read again: no button any more
        self.assertFalse(self.js("document.querySelector('[data-act=update]') !== null"))
        self.expected_failure()


@unittest.skipUnless(browser.find_browser(), "no Firefox/Chrome found (set GIMG_TEST_BROWSER)")
class TrayAskButtons(OrderPages):
    """0.11.0 step 4b: the «Pedir … a la bandeja» buttons, «Volver a pedir», the blocked Aplicar and the keys."""

    @classmethod
    def customize_project(cls):
        super().customize_project()
        add_brand_sheet(cls.root)

    @classmethod
    def brand(cls, key):
        cls.submit(key, count=2, seed=500, mode="brand", piece="cover", subject=SUBJECT, prompt=None)

    @classmethod
    def ask(cls, key, kind):
        run_cli("agent", "ask", "--project", PROJECT, "--type", kind, "--order", "%s/%s" % (PROFILE, key))

    @classmethod
    def prepare(cls):
        for key in ("portada/ask-choice", "portada/ask-subject", "portada/ask-vetoed", "portada/ask-clean", "portada/ask-expire"):
            cls.brand(key)
        cls.ask("portada/ask-subject", "subject")  # pending: the button turns into the chip
        cls.ask("portada/ask-vetoed", "subject")
        cls.ask("portada/ask-clean", "subject")
        cls.ask("portada/ask-expire", "judgment")
        for n, key in ((2, "vetoed"), (3, "clean")):
            body = {"subject": SUBJECT + (" golden" if key == "vetoed" else "")}
            run_cli("agent", "answer", str(n), "--project", PROJECT, "--by", "claude", "--answer", json.dumps(body))
        run_cli("attempt", "new", PROJECT, "portada/ask-expire", PROFILE, "--count", "1", "--seed", "9")  # the order changes: task 4 expires
        run_cli("work")

    def task(self, n):
        return ".tray-card[data-task='%d']" % n

    def test_the_choice_button_creates_the_task_and_leaves_the_chip_in_its_place(self):
        self.order("portada/ask-choice")
        btn = "[data-slot=tray-ask][data-type=choice] [data-act=tray-ask]"
        self.page.wait("document.querySelector(%s)" % json.dumps(btn))
        self.click(btn)
        self.page.wait("document.querySelector('[data-slot=tray-ask][data-type=choice] [data-slot=in-tray]')")
        self.assertEqual(self.js("document.querySelector('[data-slot=in-tray]').getAttribute('href')"), "#/p/tarkor/bandeja")
        self.assertFalse(self.js("!!document.querySelector(%s)" % json.dumps(btn)))
        got = self.api("GET", "/api/projects/%s/tray?state=pending" % PROJECT)["tasks"]
        self.assertEqual([x["type"] for x in got if x["order"]["key"] == "portada/ask-choice"], ["choice"])
        self.open(order_route("portada/ask-choice"), "document.querySelector('[data-slot=tray-ask][data-type=choice] [data-slot=in-tray]')")
        self.assertFalse(self.js("!!document.querySelector('[data-act=tray-ask][data-type=choice]')"))  # a pending task: chip, not button
        self.no_problems()

    def test_a_pending_subject_shows_the_chip_in_the_retouch_panel_and_a_new_order_the_button(self):
        self.order("portada/ask-subject")
        self.page.wait("document.querySelector('[data-slot=tray-ask][data-type=subject] [data-slot=in-tray]')")
        self.assertFalse(self.js("!!document.querySelector('[data-act=tray-ask][data-type=subject]')"))
        self.order("portada/ask-choice")
        self.page.wait("document.querySelector('[data-slot=tray-ask][data-type=subject] [data-act=tray-ask]')")
        self.no_problems()

    def test_a_vetoed_subject_blocks_apply_with_the_reason_and_keeps_edit_open(self):
        self.open("/p/tarkor/bandeja?f=answered", "document.querySelector('.tray-card[data-state=answered]')")
        card = self.task(2)
        self.page.wait("document.querySelector(%s + ' [data-slot=apply-blocked]')" % json.dumps(card))
        self.assertTrue(self.js("document.querySelector(%s + ' [data-act=apply]').disabled" % json.dumps(card)))
        self.assertIn("golden", self.js("document.querySelector(%s + ' [data-slot=apply-blocked]').parentNode.textContent" % json.dumps(card)))
        self.assertFalse(self.js("document.querySelector(%s + ' [data-act=edit]').disabled" % json.dumps(card)))
        self.page.wait("!document.querySelector(%s + ' [data-slot=apply-check] .spin')" % json.dumps(card))
        # the clean subject passes: Aplicar opens once the check ends
        self.page.wait("document.querySelector(%s + ' [data-act=apply]') && !document.querySelector(%s + ' [data-act=apply]').disabled" % (json.dumps(self.task(3)), json.dumps(self.task(3))))
        self.assertFalse(self.js("!!document.querySelector(%s + ' [data-slot=apply-blocked]')" % json.dumps(self.task(3))))
        self.no_problems()

    def test_an_expired_task_is_asked_again(self):
        self.open("/p/tarkor/bandeja?f=closed", "document.querySelector('.tray-card[data-state=expired]')")
        self.assertFalse(self.js("!!document.querySelector('.tray-card[data-state=expired] [data-act=apply]')"))
        self.click(".tray-card[data-state=expired] [data-act=ask-again]")
        self.page.wait("document.querySelector('.toast-ok')")
        pend = [x for x in self.api("GET", "/api/projects/%s/tray?state=pending" % PROJECT)["tasks"] if x["order"]["key"] == "portada/ask-expire"]
        self.assertEqual([x["type"] for x in pend], ["judgment"])
        self.no_problems()

    def test_the_arrows_move_between_cards_and_between_their_buttons_and_enter_opens(self):
        self.open("/p/tarkor/bandeja?f=answered", "document.querySelectorAll('.tray-card').length >= 2")
        self.page.wait("!document.querySelector('.tray-card [data-slot=apply-check] .spin')")
        cards = self.js("[...document.querySelectorAll('.tray-card')].map(c => c.dataset.task)")
        self.js("document.querySelector('.tray-card').focus()")
        self.page.key("ArrowDown")
        self.assertEqual(self.js("document.activeElement.dataset.task"), cards[1])
        self.page.key("ArrowUp")
        self.assertEqual(self.js("document.activeElement.dataset.task"), cards[0])
        self.page.key("Enter")  # opens the card: its first button (task 3 is the clean subject, so Aplicar is open)
        self.assertEqual(self.js("document.activeElement.dataset.act"), "apply")
        self.page.key("ArrowRight")
        self.assertEqual(self.js("document.activeElement.dataset.act"), "edit")
        self.page.key("ArrowRight")
        self.assertEqual(self.js("document.activeElement.dataset.act"), "reject")
        self.assertEqual(self.js("document.activeElement.closest('.tray-card').dataset.task"), cards[0])
        self.page.key("ArrowLeft")
        self.assertEqual(self.js("document.activeElement.dataset.act"), "edit")
        self.no_problems()


@unittest.skipUnless(browser.find_browser(), "no Firefox/Chrome found (set GIMG_TEST_BROWSER)")
class TrayAskSheet(UiBase):
    """0.11.0 step 4b: «Pedir hoja inicial a la bandeja» in the Marca tab of a project without a sheet."""

    def test_the_sheet_button_creates_the_task_and_leaves_the_chip(self):
        self.open("/p/tarkor/marca?s=hoja", "document.querySelector('[data-card=no-sheet] [data-act=tray-ask]')")
        self.click("[data-card=no-sheet] [data-act=tray-ask]")
        self.page.wait("document.querySelector('[data-card=no-sheet] [data-slot=in-tray]')")
        got = self.api("GET", "/api/projects/%s/tray?state=pending" % PROJECT)["tasks"]
        self.assertEqual([x["type"] for x in got], ["sheet"])
        self.open("/p/tarkor/marca?s=hoja", "document.querySelector('[data-card=no-sheet] [data-slot=in-tray]')")
        self.assertFalse(self.js("!!document.querySelector('[data-act=tray-ask]')"))
        self.no_problems()


class QueueGpuWait(UiBase):
    """GR.2: a running entry that waits for another application's GPU says so (no bar, no estimate), and a queued
    entry shows why the worker put it back."""

    CARD = "document.querySelector('#queue-drawer .queue-entry')"
    WHAT = CARD + ".querySelector('.what').textContent"

    def setUp(self):
        run_cli("queue", "clear")
        self.submit("fila/gpu", count=1, work=False)
        queue.worker_lock_path().parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(queue.worker_lock_path()), os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # a live worker: the entry is not recovered as an orphan
        self.addCleanup(os.close, fd)
        self.addCleanup(self.finish_entry)
        self.entry = queue.claim()["id"]
        super().setUp()
        self.addCleanup(lambda: self.page.evaluate("localStorage.removeItem('gvig.lang')"))

    def finish_entry(self):
        state = queue.get(self.entry)["state"]
        if state == "running":
            queue.finish(self.entry, "cancelled")
        elif state == "queued":
            queue.cancel(self.entry)

    def drawer(self):
        self.open("/", "document.querySelector('.queue-pill')")
        self.click(".queue-pill")
        self.page.wait(self.CARD)

    def wait(self, **wait):
        queue.set_gpu_wait(self.entry, wait)

    def test_named_app_without_bar_or_estimate_then_the_bar_comes_back(self):
        self.wait(app="blender", pid=4242, entry=None, sinceS=75)
        self.drawer()
        self.page.wait("%s.includes('esperando a la GPU: la usa blender (pid 4242), 1:15')" % self.WHAT, timeout=10)
        self.assertNotRegex(self.js(self.WHAT), r"quedan|sin estimación")
        self.assertFalse(self.js(self.CARD + ".querySelector('progress').hasAttribute('value')"))  # indeterminate
        queue.set_gpu_wait(self.entry, None)  # it got the GPU
        queue.set_progress(self.entry, {"step": 2, "steps": 4, "etaS": 30})
        self.page.wait("%s.includes('paso 2 de 4') && !%s.includes('esperando')" % (self.WHAT, self.WHAT), timeout=10)
        self.assertEqual(self.js(self.CARD + ".querySelector('progress').value"), 2)
        self.no_problems()

    def test_unknown_app(self):
        self.wait(app=None, pid=None, entry=None, sinceS=5)
        self.drawer()
        self.page.wait("%s.includes('esperando a la GPU: la usa otro programa, 0:05')" % self.WHAT, timeout=10)
        self.no_problems()

    def test_the_name_of_the_app_is_text_never_html(self):
        self.wait(app="<b>x</b>", pid=7, entry=None, sinceS=1)
        self.drawer()
        self.page.wait("%s.includes('la usa <b>x</b> (pid 7)')" % self.WHAT, timeout=10)
        self.assertFalse(self.js(self.CARD + ".querySelector('b')"))
        self.no_problems()

    def test_english(self):
        self.wait(app="blender", pid=4242, entry=None, sinceS=75)
        self.set_language("en")
        self.drawer()
        self.page.wait("%s.includes('waiting for the GPU: blender is using it (pid 4242), 1:15')" % self.WHAT, timeout=10)
        self.no_problems()

    def test_the_order_card_says_it_too(self):
        self.wait(app=None, pid=None, entry=None, sinceS=0)
        self.open("/p/tarkor/o/og/fila%2Fgpu", "document.querySelector('.status-block')")
        self.page.wait("document.querySelector('.status-block').textContent.includes('esperando a la GPU: la usa otro programa')", timeout=10)
        self.assertFalse(self.js("document.querySelector('.status-block progress').hasAttribute('value')"))
        self.no_problems()

    def test_waiting_for_ollama_names_the_models_as_text_without_bar_or_estimate(self):
        queue.set_ollama_wait(self.entry, {"models": ["<b>x</b>", "llama3:8b", 7], "sinceS": 75, "limitS": 1800})
        self.drawer()
        self.page.wait("%s.includes('esperando a que Ollama descargue <b>x</b>, llama3:8b, 1:15')" % self.WHAT, timeout=10)
        self.assertFalse(self.js(self.CARD + ".querySelector('b')"))
        self.assertNotRegex(self.js(self.WHAT), r"quedan|sin estimación")
        self.assertFalse(self.js(self.CARD + ".querySelector('progress').hasAttribute('value')"))
        queue.set_ollama_wait(self.entry, None)
        queue.set_progress(self.entry, {"step": 2, "steps": 4, "etaS": 30})
        self.page.wait("%s.includes('paso 2 de 4') && !%s.includes('esperando')" % (self.WHAT, self.WHAT), timeout=10)
        self.assertEqual(self.js(self.CARD + ".querySelector('progress').value"), 2)
        self.no_problems()

    def test_the_order_card_says_it_waits_for_ollama_in_english(self):
        queue.set_ollama_wait(self.entry, {"models": [], "sinceS": 5, "limitS": 1800})
        self.set_language("en")
        self.open("/p/tarkor/o/og/fila%2Fgpu", "document.querySelector('.status-block')")
        self.page.wait("document.querySelector('.status-block').textContent.includes('waiting for Ollama to unload its models, 0:05')", timeout=10)
        self.assertFalse(self.js("document.querySelector('.status-block progress').hasAttribute('value')"))
        self.no_problems()

    def send_back(self):
        queue.requeue(self.entry, queue.make_error("engine.gpu_lock", grun={"code": "machine.bad_resources", "params": {
            "path": "/home/user/.local/state/galivelop/resources.json", "field": "json"}}))

    def test_a_long_reason_leaves_the_cancel_button_inside_the_card(self):
        self.send_back()
        self.open("/p/tarkor/o/og/fila%2Fgpu", "document.querySelector('.status-block button')")
        self.assertIn("resources.json", self.js("document.querySelector('.status-block').textContent"))
        self.assertTrue(self.js("""(() => {
            const block = document.querySelector('.status-block'), box = block.closest('figure').getBoundingClientRect();
            return [...block.querySelectorAll('b, button')].every((x) => {
              const r = x.getBoundingClientRect(); return r.top >= box.top && r.bottom <= box.bottom; });
          })()"""), "the state or the button is cut by the card")
        self.no_problems()

    def test_a_queued_entry_shows_why_it_went_back_without_looking_failed(self):
        self.send_back()
        self.drawer()
        self.page.wait("%s.textContent.includes('/state/galivelop/resources.json')" % self.CARD, timeout=10)
        self.assertTrue(self.js(self.CARD + ".classList.contains('is-queued')"))
        self.assertFalse(self.js("!!document.querySelector('#queue-drawer [data-fid^=go-]')"))
        self.no_problems()


if __name__ == "__main__":
    unittest.main()

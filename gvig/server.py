"""Local HTTP API (F3, D25): router, security checks, JSON errors, static files of ``gvig/ui``.

Routes are lines in ``ROUTES`` (method, pattern, handler); ``@route("GET", "/api/x/{p}")`` adds one. A handler takes a
`Request` and returns a dict/list (sent as JSON, 200) or a `Reply`. It raises `GvigError` for user errors.
"""
from __future__ import annotations

import contextlib
import json
import os
import stat as _stat
import sys
import threading
import time
import traceback
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote

from . import __version__, appinstall, brand, brandsheet, brandshop, build_id, compose, crop, delivery, doctor, failures, i18n, measure, models, next_steps, orders, paths, projects, queue, resources, sheetedit, tray
from .errors import GvigError

API_VERSION = 1
BUILD = build_id()  # the code this server runs (F4e: `arrancar.sh` replaces a server of older code)
MAX_BODY = 1024 * 1024
READ_TIMEOUT = 30
UI_DIR = Path(__file__).resolve().parent / "ui"
LOCALES_DIR = Path(__file__).resolve().parent / "locales"

STATIC_TYPES = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
    ".woff2": "font/woff2", ".ttf": "font/ttf", ".json": "application/json; charset=utf-8",
}
STATIC_CSP = ("default-src 'self'; img-src 'self' data: blob:; script-src 'self'; style-src 'self'; "
              "frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
SVG_CSP = "sandbox; default-src 'none'; style-src 'unsafe-inline'"
BASE_HEADERS = {
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin", "Cross-Origin-Opener-Policy": "same-origin",
}

# --- error code -> HTTP status (docs/plan.md, «Errores e idioma»); first match wins, no match = 500 ---
_EXACT = {
    403: ("api.bad_host", "api.bad_origin"),
    404: ("project.unknown", "order.unknown", "order.profile_unknown", "order.attempt_unknown", "queue.unknown", "queue.batch_not_found", "order.batch_unknown",
          "api.not_found", "tray.unknown_task", "resources.not_found", "compose.template_missing", "compose.logo_missing", "brandsheet.none", "brandsheet.missing"),
    # the project's sheet exists but its content (or its parents) cannot be used; listed for reference:
    # the `brandsheet.` prefix below already gives 422 to these and to any new content code
    422: ("brand.blocked", "brand.no_sheet", "brandsheet.invalid", "brandsheet.unreadable", "brandsheet.extends_missing", "brandsheet.extends_broken",
          "brandsheet.extends_cycle",
          "brandsheet.incomplete", "brandsheet.unknown_register", "brandsheet.no_tone",
          "brandsheet.markdown_marker_in_data"),
    405: ("api.method_not_allowed",), 411: ("api.length_required",), 413: ("api.body_too_large",),
    415: ("api.content_type",),
    # appinstall: the release (GitHub, the network, the archive) is the upstream that failed, not the request
    502: ("app.no_network", "app.release_not_found", "app.rate_limited", "app.bad_release", "app.asset_missing", "app.sha_missing", "app.sha_mismatch",
          "app.unsafe_archive", "app.bad_archive", "app.bad_url", "app.too_large", "app.archive_too_large"),
    409: ("tray.not_pending", "tray.not_answered", "tray.closed", "tray.expired", "tray.sheet_exists", "tray.ambiguous_task", "compose.template_exists", "compose.busy", "measure.busy", "api.heavy_busy", "compose.nothing_to_do", "compose.no_attempts", "serve.already_running", "serve.port_busy", "serve.not_running", "order.discard_chosen", "order.file_missing", "order.troubleshooting", "order.batch_failed", "order.not_blocked", "order.extend_pending", "order.extend_used",
          "order.history_empty", "queue.not_cancellable", "queue.not_movable", "queue.batch_not_cancellable", "queue.batch_not_movable", "delivery.target_taken", "delivery.foreign_file", "brand.exists", "brand.missing_piece", "export.exists", "brandsheet.exists", "brandsheet.changed", "brandsheet.history_empty", "resources.already_reference", "resources.not_reference", "resources.no_parent",
          # a hoja.md with broken markers: the file on disk is in a state the sheet edit/undo cannot proceed from
          "brandsheet.markdown_markers",
          "brand.not_calibrated", "grade.not_gradable", "grade.no_score",
          # a file of the installed app could not be removed (permissions, busy): the disk state blocks it
          "app.remove_failed", "app.write_failed", "app.bad_path",
          # this server runs from a repository (it cannot replace itself) / an update is already running
          "app.not_installed", "app.busy"),
    400: ("tray.invalid_answer", "tray.order_required", "tray.bad_type", "tray.bad_task", "tray.bad_answerer", "measure.zone_outside", "order.seed_range", "api.bad_request", "order.prompt_too_long", "order.text_unknown_field", "order.piece_required", "order.subject_required", "order.brand_prompt", "order.profile_mismatch", "order.not_brand", "order.mode_conflict", "order.reason_invalid", "order.init_image_missing", "compose.field_unknown", "compose.template_unknown", "compose.element_unknown", "compose.bad_layout", "compose.bad_element", "compose.templates_dir_missing", "api.bad_json", "brandsheet.unknown_piece", "brandsheet.convert_unsupported", "brandsheet.field_locked", "brandsheet.bad_path", "brandsheet.not_own", "brandsheet.nothing_to_edit", "resources.not_image",
          "brandsheet.bad_mode",  # CLI only (`brand md` mode); listed so `.bad_` stays 400 before the 422 prefix
          "api.bad_param", "brand.no_matte", "brand.dir_missing", "brand.no_palette", "brand.font_unknown", "brand.empty_text", "brand.text_too_long", "brand.empty_wordmark", "brand.wordmark_no_fit", "brand.font_unreadable", "brand.bad_square", "brand.no_ink", "brand.empty_zone",
          "export.size_not_for_ico", "export.icon_sizes_only_ico", "export.upscale", "export.too_big",
          "check.no_rules", "cli.check_no_source", "export.bad_crop", "export.crop_outside", "export.bad_anchor", "crop.outside", "crop.ratio_mismatch", "crop.compose_unsupported"),
}
# Server-side faults whose names match the 400 patterns below: checked first.
_SERVER_FAULTS = ("compose.svg_too_big", "engine.unknown", "engine.bad_delay", "machine.invalid", "machine.bad_path", "machine.bad_name",
                  "model.catalog_invalid", "png.invalid", "png.bad_key", "order.spec_invalid", "queue.bad_progress",
                  "compose.bad_fit", "compose.bad_size", "project.config_invalid",
                  # CLI only (`brand md --check`): no endpoint checks hoja.md (`markdown_markers` is a 409: the sheet
                  # edit and undo endpoints raise it)
                  "brandsheet.markdown_stale",
                  # a hand-damaged tray.json is the file's fault, not the request's (`.bad_` would make it a 400)
                  "tray.bad_file")
_PREFIX = (("order.choose_", 409), ("order.undo_", 409), ("path.", 400), ("key.", 400), ("limit.", 400), ("app.", 400),
           # any other brandsheet.* code is about the sheet's content: 422 (retro 2026-11-18, P1)
           ("brandsheet.", 422))
_SUFFIX = ((".invalid", 400), ("_invalid", 400), (".unknown", 400))
_BAD = ".bad_"


def status_for(code: str) -> int:
    """HTTP status of a `GvigError` code; 500 when the table has no entry."""
    if code in _SERVER_FAULTS:
        return 500
    for status, codes in _EXACT.items():
        if code in codes:
            return status
    for prefix, status in _PREFIX:
        if code.startswith(prefix):
            return status
    if _BAD in code:
        return 400
    for suffix, status in _SUFFIX:
        if code.endswith(suffix):
            return status
    return 500


# --- router ---
@dataclass
class Reply:
    status: int = 200
    body: object = b""          # bytes, or any JSON value when json=True
    content_type: str = "application/octet-stream"
    headers: dict = field(default_factory=dict)
    json: bool = False


@dataclass
class Request:
    method: str
    params: dict
    query: dict
    body: dict | None
    lang: str
    server: object
    headers: object


@dataclass
class Route:
    method: str
    parts: tuple
    handler: object


ROUTES: list = []
# Variables that may hold "/" once decoded (a key like "fauna/aullador-rojo"); every other segment may not.
SLASH_VARS = {"key"}


def route(method: str, pattern: str):
    def register(handler):
        ROUTES.append(Route(method, tuple(pattern.strip("/").split("/")), handler))
        return handler
    return register


def _match(parts: tuple, segments: list):
    if len(parts) != len(segments):
        return None
    params = {}
    for part, seg in zip(parts, segments):
        if part.startswith("{") and part.endswith("}"):
            name = part[1:-1]
            if "/" in seg and name not in SLASH_VARS:
                return None
            params[name] = seg
        elif part != seg:
            return None
    return params


def _bad_segment(seg: str) -> bool:
    return seg == "" or "\x00" in seg or "\\" in seg or ".." in seg.split("/") or "" in seg.split("/")


def split_path(raw: str):
    """Raw path (no query) -> decoded segments, or None if any segment is unacceptable (404)."""
    if not raw.startswith("/"):
        return None
    if raw == "/":
        return []
    segments = []
    for piece in raw[1:].split("/"):
        try:
            seg = unquote(piece, errors="strict")
        except UnicodeDecodeError:
            return None
        if _bad_segment(seg):
            return None
        segments.append(seg)
    return segments


# --- language ---
def supported_langs() -> list:
    return sorted(p.stem for p in LOCALES_DIR.glob("*.json"))


def pick_lang(query: dict, accept: str | None) -> str:
    langs = supported_langs()
    asked = (query.get("lang") or [""])[0]
    if asked in langs:
        return asked
    ranked = []
    for index, item in enumerate((accept or "").split(",")):
        tag, _, rest = item.strip().partition(";")
        q = 1.0
        if rest.strip().startswith("q="):
            try:
                q = float(rest.strip()[2:])
            except ValueError:
                q = 0.0
        primary = tag.strip().lower().split("-")[0]
        if primary in langs and q > 0:
            ranked.append((-q, index, primary))
    if ranked:
        return min(ranked)[2]
    return i18n.default_lang()


def error_body(exc: GvigError, lang: str) -> dict:
    body = queue.make_error(exc.code, exc.errors, **exc.params)
    if exc.errors:
        from . import schema
        body["errors"] = [schema.format_error(e, lang) for e in exc.errors]
    body["message"] = exc.message(lang)
    return {"error": body}


def safe_error_body(exc: GvigError, lang: str) -> dict:
    """`error_body`, or a minimal body (message = code) if rendering the error itself fails."""
    try:
        return error_body(exc, lang)
    except Exception:  # noqa: BLE001 - a missing param or a bad schema line must not kill the response
        return {"error": {"code": exc.code, "params": {}, "message": exc.code}}


# --- handler ---
class Handler(BaseHTTPRequestHandler):
    server_version = "gvig"
    sys_version = ""
    timeout = READ_TIMEOUT

    def log_message(self, fmt, *args):  # quiet: the service has its own log
        if os.environ.get("GIMG_DEBUG") == "1":
            super().log_message(fmt, *args)

    def send_error(self, code, message=None, explain=None):  # malformed request line etc.
        lang = i18n.default_lang()
        if code == 501:
            exc, status = GvigError("api.method_not_allowed", method=self.command or "?"), 405
        elif code == 404:
            exc, status = GvigError("api.not_found", path=""), 404
        else:
            exc, status = GvigError("api.bad_request"), code if 400 <= code < 500 else 400
        self._write(Reply(status, safe_error_body(exc, lang), json=True))

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def do_GET(self):
        self._dispatch()

    do_POST = do_PUT = do_GET
    do_HEAD = do_DELETE = do_OPTIONS = do_PATCH = do_GET

    def _write(self, reply: Reply, no_store: bool = True):
        if reply.json:
            data = json.dumps(reply.body, ensure_ascii=False).encode("utf-8")
            ctype = "application/json; charset=utf-8"
        else:
            data = reply.body if isinstance(reply.body, bytes) else str(reply.body).encode("utf-8")
            ctype = reply.content_type
        self.send_response(reply.status)
        for name, value in BASE_HEADERS.items():
            self.send_header(name, value)
        if reply.status != 304:  # a 304 has no body, so no length or type of one
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
        if no_store and "Cache-Control" not in reply.headers:
            self.send_header("Cache-Control", "no-store")
        for name, value in reply.headers.items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD" and reply.status != 304:
            self.wfile.write(data)
        self.close_connection = True

    def _fail(self, exc: GvigError, lang: str):
        self._write(Reply(status_for(exc.code), safe_error_body(exc, lang), json=True))

    # the five checks of D25, in order
    def _check_origin(self):
        port = self.server.server_address[1]
        hosts = {"127.0.0.1:%d" % port, "localhost:%d" % port}
        host = self.headers.get("Host")
        if host is None or host.lower() not in hosts:
            raise GvigError("api.bad_host")
        origin = self.headers.get("Origin")
        if origin is not None and origin.lower() not in {"http://" + h for h in hosts}:
            raise GvigError("api.bad_origin")
        site = self.headers.get("Sec-Fetch-Site")
        if site is not None and site.lower() not in ("same-origin", "none"):
            raise GvigError("api.bad_origin")

    def _read_body(self):
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            raise GvigError("api.content_type")
        length = self.headers.get("Content-Length")
        if self.headers.get("Transfer-Encoding") or length is None or not length.isascii() or not length.isdigit():
            raise GvigError("api.length_required")
        if len(length) > 8 or int(length) > MAX_BODY:
            raise GvigError("api.body_too_large", limit=MAX_BODY)
        try:
            raw = self.rfile.read(int(length))
        except (TimeoutError, OSError):
            raise GvigError("api.bad_json")
        if len(raw) != int(length):
            raise GvigError("api.bad_json")
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise GvigError("api.bad_json")
        if not isinstance(body, dict):
            raise GvigError("api.bad_json")
        return body

    def _dispatch(self):
        self.server.begin_request()
        try:
            self._dispatch_one()
        finally:
            self.server.end_request()

    def _dispatch_one(self):
        raw, _, qs = self.path.partition("?")
        query = parse_qs(qs, keep_blank_values=True)
        lang = pick_lang(query, self.headers.get("Accept-Language"))
        try:
            self._check_origin()
            if self.command not in ("GET", "POST", "PUT"):
                raise GvigError("api.method_not_allowed", method=self.command)
            body = self._read_body() if self.command in ("POST", "PUT") else None
            segments = split_path(raw)
            reply = None
            if segments is not None:
                reply = self._route(segments, query, body, lang)
            if reply is None:
                raise GvigError("api.not_found", path=raw[:200])
            self._write(reply, no_store=segments[:1] == ["api"])
        except GvigError as exc:
            self._fail(exc, lang)
        except Exception as exc:  # noqa: BLE001 - nothing but the type and text leaves the process
            if os.environ.get("GIMG_DEBUG") == "1":
                traceback.print_exc(file=sys.stderr)
            self._fail(GvigError("api.unexpected", message="%s: %s" % (type(exc).__name__, exc)), lang)

    def _route(self, segments, query, body, lang):
        wrong_method = False
        for entry in ROUTES:
            params = _match(entry.parts, segments)
            if params is None:
                continue
            if entry.method != self.command:
                wrong_method = True
                continue
            result = entry.handler(Request(self.command, params, query, body, lang, self.server, self.headers))
            return result if isinstance(result, Reply) else Reply(200, result, json=True)
        if wrong_method:
            raise GvigError("api.method_not_allowed", method=self.command)
        if self.command == "GET":
            return _static(segments)
        return None


def _static(segments):
    """``/`` -> ui/index.html; ``/ui/<path>`` -> files of ``gvig/ui`` with a known extension. None = 404."""
    if not segments:
        rel = "index.html"
    elif segments[0] == "ui" and len(segments) > 1:
        rel = "/".join(segments[1:])
    else:
        return None
    ctype = STATIC_TYPES.get(os.path.splitext(rel)[1].lower())
    if ctype is None:
        return None
    try:
        target = paths.inside(UI_DIR, rel)
        if not target.is_file():
            return None
        data = target.read_bytes()
    except (GvigError, OSError):
        return None
    return Reply(200, data, ctype, {"Content-Security-Policy": STATIC_CSP, "Cache-Control": "no-cache"})


# --- routes of F3.1 ---
def _running_job():
    """``(job, model)`` for `/api/health`: the entry the live worker is drawing, and its model; ``(None, None)`` if none.
    The engine is one `sd-cli` process per image, so the model in memory is the one of the running entry
    (``params.model``) and the engine cannot tell how much memory it takes: ``memoryBytes`` is always ``None``.
    While the entry waits (`queue.WAITS`) nothing is loaded yet: ``job.waiting`` names the wait and ``model`` is
    ``None``. Read-only and lock-free (`queue.peek_entries`): a probe never waits on the queue lock nor recovers."""
    if queue.worker_alive() is not True:
        return None, None
    running = queue.peek_entries(["running"])
    if not running:
        return None, None
    entry = running[0]
    progress = entry.get("progress")
    batch = entry.get("batch")
    index, size = (batch.get("index"), batch.get("size")) if isinstance(batch, dict) else (None, None)
    waiting = next((name for name in queue.WAITS if entry.get(name)), None)
    job = {"id": entry["id"], "project": entry.get("project"), "order": entry.get("key"),
           "batch": ({"index": index + 1, "size": size}
                     if isinstance(index, int) and isinstance(size, int) else None),
           "since": entry.get("startedAt"), "waiting": waiting,
           "progress": progress if isinstance(progress, dict) else None}
    name = (entry.get("params") or {}).get("model")
    loaded = waiting is None and isinstance(name, str) and name
    return job, ({"name": name, "memoryBytes": None} if loaded else None)


@route("GET", "/api/health")
def health(req):
    try:
        from . import engine
        provider = engine.get_engine().provider
    except GvigError:
        provider = None
    job, model = _running_job()
    return {"ok": True, "api": API_VERSION, "version": __version__, "build": BUILD, "pid": os.getpid(),
            "port": req.server.server_address[1], "engine": provider, "worker": queue.worker_alive() is True,
            "paused": queue.is_paused(), "job": job, "model": model}


@route("GET", "/api/locales/{lang}")
def locales(req):
    lang = req.params["lang"]
    if lang not in supported_langs():
        raise GvigError("api.not_found", path=lang)
    with open(LOCALES_DIR / (lang + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


# --- read routes of F3.2 (the same functions the CLI calls) ---
def _int_param(name: str, value: str) -> int:
    if not value.isascii() or not value.isdigit() or len(value) > 9:
        raise GvigError("api.bad_param", name=name)
    return int(value)


def _bool_query(req, name: str):
    raw = (req.query.get(name) or [None])[0]
    if raw is None:
        return None
    if raw not in ("true", "false"):
        raise GvigError("api.bad_param", name=name)
    return raw == "true"


def _config_profile(config: dict, profile: str) -> dict:
    found = config["profiles"].get(profile)
    if found is None:
        raise GvigError("order.profile_unknown", profile=profile)
    return found


@route("GET", "/api/projects")
def projects_list(req):
    out = []
    for name, entry in projects.list_projects().items():
        item = {"name": name, "root": entry["root"], "ok": True, "profiles": [], "orders": 0, "delivered": 0}
        try:
            item["profiles"] = list(projects.get(name)["config"]["profiles"])
            found = orders.list_orders(name)
            item["orders"] = len(found)
            item["delivered"] = sum(1 for o in found if o["chosen"] is not None)
        except GvigError as exc:  # a broken project must not take the list down
            item["ok"] = False
            item["error"] = safe_error_body(exc, req.lang)["error"]
        out.append(item)
    return out


@route("GET", "/api/projects/{p}")
def project_show(req):
    project = projects.get(req.params["p"])
    return {**project, **brandsheet.status(project["name"], req.lang)}


@route("GET", "/api/projects/{p}/orders")
def orders_list(req):
    name = req.params["p"]
    profile = (req.query.get("profile") or [None])[0] or None
    if profile is not None:
        _config_profile(projects.get(name)["config"], profile)
    found = orders.list_orders(name, profile, _bool_query(req, "chosen"))
    delivery.add_counts(name, found)
    return found


def _delivered_to(project: str, key: str, profile: str, chosen) -> str | None:
    """Path (relative to the project root, never absolute) of the delivered file, or None if nothing is chosen."""
    if chosen is None:
        return None
    try:
        return delivery.delivered_file(project, key, profile)
    except GvigError:
        return None


@route("GET", "/api/projects/{p}/orders/{profile}/{key}")
def order_show(req):
    q = req.params
    order = failures.view(q["p"], orders.get(q["p"], q["key"], q["profile"]))
    order["deliveredTo"] = _delivered_to(q["p"], q["key"], q["profile"], order["chosen"])
    try:
        status = delivery.status(q["p"], q["key"], q["profile"])
    except GvigError:  # a broken sheet or manifest must not hide the order
        status = None
    if status is not None:
        order["delivery"] = status
    steps = next_steps.steps(q["p"], order, status)
    if steps is not None:
        order["steps"] = steps
    return order


def _etag(st) -> str:
    return '"%x-%x"' % (st.st_size, st.st_mtime_ns)


def _file_reply(req, path, ctype: str, cache: str = "private, no-cache", etag: bool = True):
    """Serve `path` (already guarded); 404 if it is not a file. With `etag`, honour ``If-None-Match`` (304)."""
    try:
        with open(path, "rb") as fh:
            st = os.fstat(fh.fileno())
            if not _stat.S_ISREG(st.st_mode):
                raise GvigError("api.not_found", path=path.name)
            tag = _etag(st)
            wanted = req.headers.get("If-None-Match") if etag else None
            headers = {"Cache-Control": cache}
            if etag:
                headers["ETag"] = tag
            if wanted is not None and (wanted.strip() == "*" or tag in [w.strip() for w in wanted.split(",")]):
                return Reply(304, b"", ctype, headers)
            return Reply(200, fh.read(), ctype, headers)
    except OSError:
        raise GvigError("api.not_found", path=path.name)


def _guarded(call):
    """Run a path-resolving `call`; a path that fails the D25 guard is simply not found (404)."""
    try:
        return call()
    except GvigError as exc:
        if exc.code.startswith("path."):
            raise GvigError("api.not_found", path="") from exc
        raise


def _attempt_of(req) -> tuple:
    q = req.params
    order = orders.get(q["p"], q["key"], q["profile"])
    attempt_id = _int_param("id", q["id"])
    for item in order["attempts"]:
        if item["id"] == attempt_id:
            return order, item
    raise GvigError("order.attempt_unknown", attempt=attempt_id, order=order["key"], profile=order["profile"])


_ATT = "/api/projects/{p}/orders/{profile}/{key}/attempts/{id}"


@route("GET", _ATT + "/image")
def attempt_image(req):
    _order, attempt = _attempt_of(req)
    q = req.params
    raw = (req.query.get("raw") or [""])[0]
    if raw not in ("", "0", "1"):
        raise GvigError("api.bad_param", name="raw")
    find = orders.raw_image if raw == "1" else orders.attempt_image
    path = _guarded(lambda: find(q["p"], q["key"], q["profile"], attempt))
    return _file_reply(req, path, "image/png")


@route("GET", _ATT + "/log")
def attempt_log(req):
    _order, attempt = _attempt_of(req)
    q = req.params
    rel = attempt.get("log")
    if not isinstance(rel, str):
        raise GvigError("api.not_found", path="log")
    folder = _guarded(lambda: orders.attempt_image(q["p"], q["key"], q["profile"], {"image": "."}))
    path = _guarded(lambda: paths.inside(folder, rel))
    return _file_reply(req, path, "text/plain; charset=utf-8", cache="no-store", etag=False)


def _template_param(value, allow_empty=True):
    """A template id from a body or a query: a string (``None`` is the default template); anything else is a bad param."""
    if value is not None and not isinstance(value, str):
        raise GvigError("api.bad_param", name="template" if allow_empty else "id")
    return value


@route("GET", "/api/projects/{p}/profiles/{profile}/templates")
def profile_templates(req):
    q = req.params
    proj = projects.get(q["p"])
    _config_profile(proj["config"], q["profile"])
    return compose.templates_with_elements(proj, q["profile"])


@route("POST", "/api/projects/{p}/profiles/{profile}/templates")
def profile_template_save(req):
    q = req.params
    body = _fields(req.body, ("from", "name", "dest"))
    origin = body.get("from")
    if not (isinstance(origin, dict) and set(origin) == {"key", "attempt"} and isinstance(origin["key"], str)):
        raise GvigError("api.bad_param", name="from")
    attempt_id = _attempt_id(origin["attempt"])
    name = body.get("name")
    if not isinstance(name, str):
        raise GvigError("api.bad_param", name="name")
    dest = body.get("dest", "local")
    if not isinstance(dest, str):
        raise GvigError("api.bad_param", name="dest")
    _config_profile(projects.get(q["p"])["config"], q["profile"])
    return Reply(201, compose.save_template(q["p"], origin["key"], q["profile"], attempt_id, name, dest), json=True)


@route("GET", "/api/projects/{p}/profiles/{profile}/assets/{kind}")
def profile_asset(req):
    q = req.params
    if q["kind"] not in ("template", "logo"):
        raise GvigError("api.not_found", path=q["kind"])
    project = projects.get(q["p"])
    _config_profile(project["config"], q["profile"])
    cfg = (compose.merged_profile(project, q["profile"]) or {}).get("compose")
    wanted = _template_param(req.query.get("id", [None])[0], allow_empty=False)
    if wanted is not None:
        cfg = compose.effective(cfg, wanted)  # compose.template_unknown for an id that does not exist
    if not cfg:
        raise GvigError("compose.template_missing", path="")
    template, logo = compose.resolve_assets(project["root"], cfg)
    path = template if q["kind"] == "template" else logo
    if path is None:
        raise GvigError("compose.logo_missing", path="")
    reply = _file_reply(req, path, "image/svg+xml", cache="no-store", etag=False)
    reply.headers["Content-Security-Policy"] = SVG_CSP
    return reply


@route("GET", "/api/queue")
def queue_list(req):
    state = (req.query.get("state") or [None])[0]
    if state is not None and state not in queue.STATES:
        raise GvigError("queue.bad_state", state=state, states=", ".join(queue.STATES))
    entries = queue.list_entries(None if state is None else [state])
    provider = None
    memo = {}
    out = []
    for entry in entries:
        item = queue.entry_view(entry, req.lang)
        item.pop("preview", None)
        if entry["state"] in ("queued", "running"):
            try:  # the estimate is optional: a bad engine setting must not take the whole queue down
                if provider is None:
                    from . import engine
                    provider = engine.get_engine().provider
                estimate = queue.estimate_for(entry, provider, memo)
            except GvigError:
                estimate = None
            if estimate is not None:
                item["estimateMs"] = estimate
        out.append(item)
    return Reply(200, out, json=True, headers={"X-Queue-Paused": "1" if queue.is_paused() else "0"})


@route("GET", "/api/queue/{id}/preview")
def queue_preview(req):
    entry = queue.get(_int_param("id", req.params["id"]))
    shown = entry.get("preview")
    if not isinstance(shown, str):
        raise GvigError("api.not_found", path="preview")
    data = paths.data_dir().resolve()
    try:
        rel = os.path.relpath(Path(shown).resolve(), data)
    except (OSError, ValueError, RuntimeError):
        raise GvigError("api.not_found", path="preview")
    path = _guarded(lambda: paths.inside(data, rel))
    return _file_reply(req, path, "image/png", cache="no-store", etag=False)


# --- write routes of F3.3 (the same functions the CLI calls) ---
HEAVY_WAIT_S = float(os.environ.get("GIMG_HEAVY_WAIT_S") or 60)  # tests set the attribute
_HEAVY = threading.BoundedSemaphore(1)


@contextlib.contextmanager
def _heavy():
    """One heavy task (ffmpeg/rsvg: compose, measure) at a time; the second waits `HEAVY_WAIT_S`, then 409
    `api.heavy_busy` (the holder may be any heavy task, so the text names none)."""
    if not _HEAVY.acquire(timeout=HEAVY_WAIT_S):
        raise GvigError("api.heavy_busy")
    try:
        yield
    finally:
        _HEAVY.release()


def _after_enqueue() -> None:
    """The one place where the server starts the worker after an enqueue (a no-op unless `gvig serve` runs it)."""
    from . import service
    service.kick()


def _fields(body: dict, allowed: tuple) -> dict:
    for name in body:
        if name not in allowed:
            raise GvigError("api.bad_param", name=name)
    return body


def _attempt_id(value) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise GvigError("api.bad_param", name="attempt")
    return value


def _str_field(body: dict, name: str) -> str:
    value = body.get(name)
    if not isinstance(value, str):
        raise GvigError("api.bad_param", name=name)
    return value


@route("POST", "/api/projects/{p}/orders")
def order_submit(req):
    order = dict(req.body)
    template = _template_param(order.pop("template", None))  # not part of the order file: it goes to the attempts
    model = order.pop("model", None)  # idem: the model of the attempts (F4d)
    if model is not None and not isinstance(model, str):
        raise GvigError("api.bad_param", name="model")
    entries, provider, checks = queue.submit_order_checked(req.params["p"], order, template=template, model=model)
    _after_enqueue()
    # the order itself is read back by its own key: `submit` normalises it (profile, params)
    record = failures.view(req.params["p"], orders.get(req.params["p"], entries[0]["key"], entries[0]["profile"])) if entries else None
    view = queue.queued_view(entries, provider, req.lang)
    return Reply(201, {"order": record, **view, **({"checks": checks} if checks is not None else {})}, json=True)


_ORD = "/api/projects/{p}/orders/{profile}/{key}"


@route("PUT", _ORD + "/text")
def order_text(req):
    q = req.params
    text = req.body.get("text")
    if not isinstance(_fields(req.body, ("text",)).get("text"), dict):
        raise GvigError("api.bad_param", name="text")
    orders.set_text(q["p"], q["key"], q["profile"], text, replace=True)
    return orders.get(q["p"], q["key"], q["profile"])


@route("POST", _ORD + "/attempts")
def attempt_new(req):
    q, body = req.params, _fields(req.body, ("count", "seed", "prompt", "negative", "steps", "cfg", "sampler", "draft", "template", "model", "subject", "cleanZone", "mode"))
    model = body.get("model")
    if model is not None and not isinstance(model, str):
        raise GvigError("api.bad_param", name="model")
    draft = body.get("draft")
    if draft is not None and not isinstance(draft, bool):
        raise GvigError("api.bad_param", name="draft")
    overrides = {k: body[k] for k in ("steps", "cfg", "sampler") if body.get(k) is not None}
    for name in ("subject", "cleanZone", "mode"):
        if body.get(name) is not None and not isinstance(body[name], str):
            raise GvigError("api.bad_param", name=name)
    entries, provider, checks = queue.new_attempts_checked(q["p"], q["key"], q["profile"], body.get("count", 1),
                                           seed=body.get("seed"), prompt=body.get("prompt"), params=overrides,
                                           draft=draft, template=_template_param(body.get("template")), model=model,
                                           negative=body.get("negative"), subject=body.get("subject"),
                                           clean_zone=body.get("cleanZone"), mode=body.get("mode"))
    _after_enqueue()
    view = queue.queued_view(entries, provider, req.lang)
    return Reply(202, {**view, **({"checks": checks} if checks is not None else {})}, json=True)


@route("POST", _ATT + "/mark")
def attempt_mark(req):
    q = req.params
    body = _fields(req.body, ("state", "reason"))
    state = _str_field(body, "state")
    return _synced(req, orders.mark(q["p"], q["key"], q["profile"], _int_param("id", q["id"]), state,
                                    reason=body.get("reason")))


@route("POST", _ORD + "/batches/{id}/fail")
def batch_fail(req):
    q = req.params
    body = _fields(req.body, ("reason",))
    if "reason" not in body:
        raise GvigError("api.bad_param", name="reason")
    return _synced(req, failures.fail_batch(q["p"], q["key"], q["profile"], _int_param("id", q["id"]),
                                            body["reason"]))


@route("GET", _ORD + "/discard-proposal")
def discard_proposal(req):
    q = req.params
    batch = (req.query.get("batch") or [None])[0]
    batch = None if batch is None else _int_param("batch", batch)  # only that batch (its first entry's id)
    return orders.discard_proposal(q["p"], q["key"], q["profile"], batch=batch)


@route("POST", _ORD + "/discard-proposal")
def discard_proposal_apply(req):
    q = req.params
    body = _fields(req.body, ("batch",))
    batch = None if body.get("batch") is None else _int(body, "batch", None)  # optional, as the GET's ?batch=
    return _synced(req, orders.discard_proposed(q["p"], q["key"], q["profile"], batch=batch))


@route("GET", "/api/projects/{p}/auto-discard")
def auto_discard_state(req):
    return orders.auto_discard_state(req.params["p"])


@route("POST", "/api/projects/{p}/auto-discard")
def auto_discard_set(req):
    enabled = _fields(req.body, ("enabled",)).get("enabled")
    if not isinstance(enabled, bool):
        raise GvigError("api.bad_param", name="enabled")
    return orders.set_auto_discard(req.params["p"], enabled)


@route("POST", _ORD + "/troubleshooting/extend")
def troubleshooting_extend(req):
    q = req.params
    _fields(req.body, ())
    got = failures.extend(q["p"], q["key"], q["profile"])
    _after_enqueue()  # the extension releases what the order held
    return got


@route("GET", "/api/projects/{p}/troubleshooting")
def troubleshooting_list(req):
    return failures.list_rows(req.params["p"])


@route("POST", "/api/projects/{p}/troubleshooting")
def troubleshooting_add(req):
    row = failures.add_row(req.params["p"], req.body)
    _after_enqueue()  # the row releases what the order held
    return Reply(201, row, json=True)


_TRAY = "/api/projects/{p}/tray"


@route("GET", _TRAY)
def tray_list(req):
    p = req.params["p"]
    state = (req.query.get("state") or [None])[0] or None
    if state is not None and state not in ("pending", "answered", "applied", "expired"):
        raise GvigError("api.bad_param", name="state")
    tray.refresh(p)
    return {"tasks": tray.list_tasks(p, state), "lastRead": tray.last_read(p)}


@route("POST", _TRAY)
def tray_ask(req):
    body = _fields(req.body, ("type", "question", "order", "context"))
    if body.get("context") is not None and not isinstance(body["context"], dict):
        raise GvigError("api.bad_param", name="context")
    task = tray.ask(req.params["p"], _str_field(body, "type"), body.get("question"), body.get("order"),
                    body.get("context"), req.lang)
    return Reply(201, task, json=True)


@route("GET", "/api/tray/count")
def tray_count(req):
    return tray.count_all()


@route("POST", _TRAY + "/{id}/answer")
def tray_answer(req):
    body = _fields(req.body, ("answer", "by"))
    if "answer" not in body:
        raise GvigError("api.bad_param", name="answer")
    return tray.answer(req.params["p"], _int_param("id", req.params["id"]), body["answer"], _str_field(body, "by"))


@route("POST", _TRAY + "/{id}/reject")
def tray_reject(req):
    body = _fields(req.body, ("reason",))
    return tray.reject(req.params["p"], _int_param("id", req.params["id"]), body.get("reason"))


@route("POST", _TRAY + "/{id}/apply")
def tray_apply(req):
    """Only marks the answer as applied: the forms of the interface apply it with the routes that already exist."""
    _fields(req.body, ())
    return tray.mark_applied(req.params["p"], _int_param("id", req.params["id"]))


@route("POST", _TRAY + "/{id}/expire")
def tray_expire(req):
    _fields(req.body, ())
    return tray.expire(req.params["p"], _int_param("id", req.params["id"]))


# --- the app itself (0.12.0 step 4): what `gvig app status` and `gvig app update` do; never uninstall ---
_APP_UPDATE = threading.Lock()  # one update at a time: the second asks answers `app.busy` at once, it does not wait


def _installed_from() -> str:
    """``app`` when this server runs from the folder `gvig app install` fills (``<data>/app/<version>``), else
    ``repo``. A server that runs from a repository never replaces itself."""
    try:
        return "app" if appinstall.app_dir().resolve() in Path(__file__).resolve().parents else "repo"
    except (OSError, RuntimeError):
        return "repo"


def _running_folders() -> set:
    """The version folders this server may run from, for `appinstall.update` never to prune them: the one its code is
    in (resolved: ``current`` is a link) and the one named as its version."""
    folders = {__version__}
    try:
        parts = Path(__file__).resolve().relative_to(appinstall.app_dir().resolve()).parts
    except (OSError, RuntimeError, ValueError):
        return folders
    if len(parts) > 1:
        folders.add(parts[0])
    return folders


@route("GET", "/api/app")
def app_status(req):
    """`appinstall.status()` (it asks GitHub: at most ~35 s, only this request waits) plus where this server runs from
    and its own version; from the installed app, also the versions a running service may use (null: any)."""
    out = dict(appinstall.status(), installedFrom=_installed_from(), runningVersion=__version__)
    if out["installedFrom"] == "app":
        try:
            in_use = appinstall.versions_in_use()
        except (GvigError, OSError):  # informational: a damaged queue file must not hide the version screen
            in_use = None
        out["serviceVersionsInUse"] = None if in_use is None else sorted(in_use)
    return out


@route("POST", "/api/app/update")
def app_update(req):
    """Installs the published release if it is newer (`appinstall.update()`). Only from the installed app
    (`app.not_installed`, 409) and one at a time (`app.busy`, 409). This server keeps running the code it loaded, so
    after an update it always asks for a restart (`restartService`)."""
    _fields(req.body, ())
    if _installed_from() != "app":
        raise GvigError("app.not_installed")
    if not _APP_UPDATE.acquire(blocking=False):
        raise GvigError("app.busy")
    try:
        result = appinstall.update(in_use=_running_folders())
    finally:
        _APP_UPDATE.release()
    if result["updated"]:
        result["restartService"] = True
    return dict(result, installedFrom="app", runningVersion=__version__)


@route("POST", _ATT + "/note")
def attempt_note(req):
    q = req.params
    text = _fields(req.body, ("text",)).get("text")
    return orders.note(q["p"], q["key"], q["profile"], _int_param("id", q["id"]), text)


def _force(body) -> bool:
    force = body.get("force", False)
    if not isinstance(force, bool):
        raise GvigError("api.bad_param", name="force")
    return force


def _synced(req, result):
    """After a mark or a discard: bring the delivery folders up to date (a problem there does not undo the mark)."""
    q = req.params
    problem = delivery.try_sync(q["p"], q["key"], q["profile"])
    if problem is not None and isinstance(result, dict):
        result["deliveryError"] = problem.code
    return result


@route("POST", _ATT + "/approve")
def attempt_approve(req):
    q = req.params
    body = _fields(req.body, ("force",))
    return delivery.approve(q["p"], q["key"], q["profile"], _int_param("id", q["id"]), force=_force(body))


@route("GET", _ORD + "/delivery/readme")
def delivery_readme(req):
    q = req.params
    return delivery.readme(q["p"], q["key"], q["profile"])


@route("POST", _ORD + "/choose")
def order_choose(req):
    q = req.params
    body = _fields(req.body, ("attempt", "force"))
    attempt = _attempt_id(body.get("attempt"))
    result = delivery.choose(q["p"], q["key"], q["profile"], attempt, force=_force(body))
    result["deliveredTo"] = _delivered_to(q["p"], q["key"], q["profile"], result["new"])
    return result


@route("POST", _ORD + "/undo")
def order_undo(req):
    q = req.params
    body = _fields(req.body, ("force",))
    result = delivery.undo(q["p"], q["key"], q["profile"], force=_force(body))
    result["deliveredTo"] = _delivered_to(q["p"], q["key"], q["profile"], result["new"])
    return result


@route("POST", _ATT + "/compose")
def attempt_compose(req):
    q = req.params
    body = _fields(req.body, ("text", "template", "layout"))
    text = body.get("text")
    if text is not None and not (isinstance(text, dict) and all(isinstance(v, str) for v in text.values())):
        raise GvigError("api.bad_param", name="text")
    template = _template_param(body.get("template"))
    layout = body.get("layout")
    if layout is not None and not isinstance(layout, dict):
        raise GvigError("compose.bad_layout", element="", reason="not an object")
    attempt_id = _int_param("id", q["id"])
    with _heavy():
        return compose.recompose(q["p"], q["key"], q["profile"], attempt_id, text or None, template, layout)


@route("POST", _ATT + "/crop")
def attempt_crop(req):
    q = req.params
    body = _fields(req.body, ("box", "lockRatio", "to"))
    lock = body.get("lockRatio", True)
    if not isinstance(lock, bool):
        raise GvigError("api.bad_param", name="lockRatio")
    attempt_id = _int_param("id", q["id"])
    with _heavy():
        return crop.crop(q["p"], q["key"], q["profile"], attempt_id, body.get("box"), lock, body.get("to"))


@route("POST", _ATT + "/score")
def attempt_score(req):
    q = req.params
    _fields(req.body, ())
    attempt_id = _int_param("id", q["id"])
    with _heavy():
        return orders.regrade(q["p"], q["key"], q["profile"], attempt_id, req.lang)


def _regrade(req, key=None, profile=None) -> dict:
    """The stale grades of an order or of the whole project, recalculated one heavy slot at a time."""
    _fields(req.body, ())
    done, failed = orders.regrade_stale(req.params["p"], key, profile, req.lang, guard=_heavy)
    return {"recalculated": done,
            "failed": [{**item, "error": safe_error_body(exc, req.lang)["error"]} for item, exc in failed]}


@route("GET", "/api/projects/{p}/scores")
def project_scores(req):
    return {"stale": orders.stale_grades(req.params["p"])}


@route("POST", "/api/projects/{p}/scores")
def project_scores_apply(req):
    return _regrade(req)


@route("GET", "/api/projects/{p}/orders/{profile}/{key}/scores")
def order_scores(req):
    q = req.params
    return {"stale": orders.stale_grades(q["p"], q["key"], q["profile"])}


@route("POST", "/api/projects/{p}/orders/{profile}/{key}/scores")
def order_scores_apply(req):
    return _regrade(req, req.params["key"], req.params["profile"])


@route("GET", _ATT + "/measure")
def attempt_measure(req):
    q = req.params
    _order, attempt = _attempt_of(req)
    raw = (req.query.get("raw") or [""])[0]
    if raw not in ("", "0", "1"):
        raise GvigError("api.bad_param", name="raw")
    base = (req.query.get("base") or [""])[0]
    if base not in ("", "0", "1") or (base == "1" and raw == "1"):
        raise GvigError("api.bad_param", name="base")
    zone = (req.query.get("zone") or [None])[0]
    text = (req.query.get("text") or [None])[0]
    if (zone is None) != (text is None):
        raise GvigError("api.bad_param", name="zone" if zone is None else "text")
    find = orders.raw_image if raw == "1" or base == "1" else orders.attempt_image
    path = _guarded(lambda: find(q["p"], q["key"], q["profile"], attempt))
    proj = projects.get(q["p"])
    brand = proj["config"].get("brand") or {}
    dest_zone = measure.parse_zone(zone) if base == "1" and zone is not None else None
    # A discard (or its undo) can move the file between resolving it and reading it: retried, but each try takes
    # `_heavy()` on its own, so a really broken file (it fails every time, with ffmpeg's reason) never holds it between tries.
    for tries in (3, 2, 1, 0):
        try:
            with _heavy():
                if dest_zone is not None:  # F4c: the zone is in pixels of the delivered image; the raw one is measured
                    raw_size = measure.image_size(path)
                    zone = ",".join(str(v) for v in compose.zone_to_raw(_config_profile(proj["config"], q["profile"]),
                                                                        *raw_size, dest_zone))
                result = measure.measure(path, brand.get("palette") or None, (), zone, text)
            break
        except GvigError as exc:
            if exc.code not in ("measure.tool_failed", "measure.unreadable") or not tries:  # the file may be back already
                raise
            time.sleep(0.05)
            path = _guarded(lambda: find(q["p"], q["key"], q["profile"], _attempt_of(req)[1]))
    if dest_zone is not None:
        result["contrast"]["zone"] = list(dest_zone)
    result["image"] = attempt["id"]  # by id, never by path (D25)
    result["raw"] = raw == "1"
    result["base"] = base == "1"
    return result


@route("POST", "/api/queue/{id}/cancel")
def queue_cancel(req):
    _fields(req.body, ())
    return queue.entry_view(queue.cancel(_int_param("id", req.params["id"])), req.lang)


@route("POST", "/api/queue/{id}/move")
def queue_move(req):
    to = _fields(req.body, ("to",)).get("to")
    if not isinstance(to, str):
        raise GvigError("api.bad_param", name="to")
    return queue.entry_view(queue.move(_int_param("id", req.params["id"]), to), req.lang)


@route("POST", "/api/queue/batches/{id}/cancel")
def queue_batch_cancel(req):
    _fields(req.body, ())
    return {"entries": [queue.entry_view(e, req.lang) for e in queue.cancel_batch(_int_param("id", req.params["id"]))]}


@route("POST", "/api/queue/batches/{id}/move")
def queue_batch_move(req):
    to = _fields(req.body, ("to",)).get("to")
    if not isinstance(to, str):
        raise GvigError("api.bad_param", name="to")
    return {"entries": [queue.entry_view(e, req.lang) for e in queue.move_batch(_int_param("id", req.params["id"]), to)]}


@route("POST", "/api/queue/pause")
def queue_pause(req):
    _fields(req.body, ())
    return {"paused": True, "changed": queue.pause()}


@route("POST", "/api/queue/resume")
def queue_resume(req):
    _fields(req.body, ())
    return {"paused": False, "changed": queue.resume()}


@route("POST", "/api/queue/clear")
def queue_clear(req):
    project = _fields(req.body, ("project",)).get("project")
    if project is not None and not isinstance(project, str):
        raise GvigError("api.bad_param", name="project")
    return [queue.entry_view(e, req.lang) for e in queue.clear(project)]


@route("GET", "/api/models")
def models_list(req):
    return models.listing(req.lang)


@route("GET", "/api/projects/{p}/check")
def project_check(req):
    projects.get(req.params["p"])  # project.unknown (404) before anything else
    return [{k: v for k, v in c.as_dict(req.lang).items() if v is not None} for c in doctor.run_project(req.params["p"])]


# --- brand workshop (D25, D40): the steps of `gvig brand`, on a draft folder of the project (gvig/brandshop.py) ---
_BRAND = "/api/projects/{p}/brand"


def _number(body: dict, name: str, default):
    """A JSON number (not a bool) of the body, else `default`; the range is the brand function's business."""
    value = body.get(name, default)
    if value is None and default is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise GvigError("api.bad_param", name=name)
    return value


def _flag(body: dict, name: str, default=False):
    value = body.get(name, default)
    if not isinstance(value, bool):
        raise GvigError("api.bad_param", name=name)
    return value


def _int(body: dict, name: str, default):
    value = body.get(name, default)
    if isinstance(value, bool) or not isinstance(value, int):
        raise GvigError("api.bad_param", name=name)
    return value


def _brand_project(req) -> str:
    projects.get(req.params["p"])  # project.unknown (404) before anything else
    return req.params["p"]


def _source_image(project: str, source) -> Path:
    """The PNG of the attempt ``{"profile", "key", "attempt"}``, resolved as `attempt_image` does (D25): not found is 404."""
    if not (isinstance(source, dict) and set(source) == {"profile", "key", "attempt"}
            and isinstance(source["profile"], str) and isinstance(source["key"], str)):
        raise GvigError("api.bad_param", name="source")
    attempt_id = _attempt_id(source["attempt"])
    order = orders.get(project, source["key"], source["profile"])
    for item in order["attempts"]:
        if item["id"] == attempt_id:
            path = _guarded(lambda: orders.attempt_image(project, source["key"], source["profile"], item))
            if not path.is_file():
                raise GvigError("api.not_found", path=path.name)
            return path
    raise GvigError("order.attempt_unknown", attempt=attempt_id, order=order["key"], profile=order["profile"])


def _draft_link(project: str, link, source: dict):
    """The optional ``link`` of a matte: it names the attempt of `source` (already resolved by `_source_image`), of a brand
    order of that piece type."""
    if link is None:
        return None
    if not (isinstance(link, dict) and set(link) == set(brandshop.LINK_KEYS) and isinstance(link["piece"], str)
            and type(link["attempt"]) is int and {k: link[k] for k in source} == source):
        raise GvigError("api.bad_param", name="link")
    order = orders.get(project, link["key"], link["profile"])
    if order.get("mode") != "brand" or order.get("piece") != link["piece"]:
        raise GvigError("api.bad_param", name="link")
    return link


@route("GET", _BRAND)
def brand_list(req):
    return brandshop.listing(_brand_project(req))


@route("POST", _BRAND + "/matte")
def brand_matte(req):
    project = _brand_project(req)
    body = _fields(req.body, ("name", "source", "link", "background", "tol", "soft", "border", "grow", "holes"))
    name = _str_field(body, "name")
    opts = {"tol": _number(body, "tol", 60), "soft": _number(body, "soft", 110), "border": _int(body, "border", 6),
            "grow": _int(body, "grow", 3), "holes": _flag(body, "holes")}
    if body.get("background") is not None:
        opts["background"] = _str_field(body, "background")
    src = _source_image(project, body.get("source"))
    link = _draft_link(project, body.get("link"), body["source"])
    with _heavy():
        return brandshop.matte(project, name, src, link, **opts)


@route("POST", _BRAND + "/trace")
def brand_trace(req):
    project = _brand_project(req)
    body = _fields(req.body, ("name", "mode", "colors", "usePalette", "dp_tol", "min_island"))
    name = _str_field(body, "name")
    mode = _str_field(body, "mode")
    use_palette = body.get("usePalette", False)
    if not isinstance(use_palette, bool):
        raise GvigError("api.bad_param", name="usePalette")
    colors = _int(body, "colors", None) if "colors" in body else None
    opts = {"dp_tol": _number(body, "dp_tol", 1.2), "min_island": _number(body, "min_island", 12)}
    if mode == "mono" and (use_palette or colors is not None):
        raise GvigError("brand.bad_option", reason="colors and usePalette are for the color mode")
    palette = None
    if use_palette:
        if colors is not None:
            raise GvigError("brand.bad_option", reason="colors and usePalette exclude each other")
        palette = (projects.get(project)["config"].get("brand") or {}).get("palette")
        if not palette:
            raise GvigError("brand.no_palette", project=project)
    with _heavy():
        return brandshop.trace(project, name, mode, palette, colors=colors, lang=req.lang, **opts)


@route("POST", _BRAND + "/wordmark")
def brand_wordmark(req):
    project = _brand_project(req)
    body = _fields(req.body, ("name", "text", "font", "weight", "spacing"))
    name = _str_field(body, "name")
    text = body.get("text")
    if text is not None and not isinstance(text, str):
        raise GvigError("api.bad_param", name="text")
    font = _str_field(body, "font")
    opts = {"weight": _int(body, "weight", brand.DEFAULT_WEIGHT), "spacing": _number(body, "spacing", None)}
    with _heavy():  # rsvg-convert
        return brandshop.wordmark(project, name, font, text, **opts)


@route("POST", _BRAND + "/lockup")
def brand_lockup(req):
    project = _brand_project(req)
    body = _fields(req.body, ("name", "layout", "cap", "gap", "width"))
    name = _str_field(body, "name")
    layout = _str_field(body, "layout")
    opts = {"cap": _number(body, "cap", 0.45), "gap": _number(body, "gap", 0.25), "width": _number(body, "width", 1.6)}
    return brandshop.lockup(project, name, layout, **opts)  # text only: no need to queue behind the heavy ones


@route("POST", _BRAND + "/save")
def brand_save(req):
    project = _brand_project(req)
    body = _fields(req.body, ("name", "dest", "force"))
    name = _str_field(body, "name")
    dest = _str_field(body, "dest")
    force = body.get("force", False)
    if not isinstance(force, bool):
        raise GvigError("api.bad_param", name="force")
    with _heavy():  # the contact sheet: rsvg-convert
        return brandshop.save(project, name, dest, force)


@route("GET", _BRAND + "/files/{name}/{file}")
def brand_file(req):
    project = _brand_project(req)
    path = _guarded(lambda: brandshop.file_path(project, req.params["name"], req.params["file"]))
    ctype = "image/svg+xml" if path.suffix == ".svg" else "image/png"
    reply = _file_reply(req, path, ctype, cache="no-cache")
    if ctype == "image/svg+xml":
        reply.headers["Content-Security-Policy"] = SVG_CSP
    return reply


_IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
                ".svg": "image/svg+xml"}


@route("GET", _BRAND + "/resources")
def brand_resources(req):
    return resources.listing(_brand_project(req))


@route("GET", _BRAND + "/resources/image")
def brand_resource_image(req):
    project = _brand_project(req)
    rel = (req.query.get("path") or [None])[0]
    if not isinstance(rel, str):
        raise GvigError("api.bad_param", name="path")
    owner = (req.query.get("from") or [None])[0] or project
    try:
        chain = brandsheet.resolve(project)["chain"]
    except GvigError:
        chain = [project]
    if owner not in chain:
        raise GvigError("api.not_found", path=rel)
    path = _guarded(lambda: paths.inside(projects.get(owner)["root"], rel))
    ctype = _IMAGE_TYPES.get(path.suffix.lower())
    if ctype is None:
        raise GvigError("api.not_found", path=rel)
    reply = _file_reply(req, path, ctype, cache="no-cache")
    if ctype == "image/svg+xml":
        reply.headers["Content-Security-Policy"] = SVG_CSP
    return reply


@route("POST", _BRAND + "/resources/references")
def brand_resource_references(req):
    project = _brand_project(req)
    body = _fields(req.body, ("action", "path", "base", "dryRun"))
    dry = body.get("dryRun", False)
    for name in ("path", "base"):
        if body.get(name) is not None and not isinstance(body[name], str):
            raise GvigError("api.bad_param", name=name)
    if not isinstance(dry, bool):
        raise GvigError("api.bad_param", name="dryRun")
    return resources.change_reference(project, _str_field(body, "action"), body.get("path"), body.get("base"), dry,
                                      req.lang)


# --- server ---
class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._clock = threading.Lock()
        self.last_activity = time.monotonic()  # the idle clock of `gvig serve`
        self.inflight = 0

    def begin_request(self) -> None:
        with self._clock:
            self.inflight += 1
            self.last_activity = time.monotonic()

    def end_request(self) -> None:
        with self._clock:
            self.inflight -= 1
            self.last_activity = time.monotonic()

    def activity(self) -> tuple:
        """``(seconds since the last request began or ended, requests in progress)``."""
        with self._clock:
            return time.monotonic() - self.last_activity, self.inflight

    @property
    def port(self) -> int:
        return self.server_address[1]


def make_server(port: int = 0) -> Server:
    """Bind ``127.0.0.1:<port>`` (0 = any free port) without serving yet; see `start_thread`."""
    return Server(("127.0.0.1", port), Handler)


def start_thread(server: Server) -> threading.Thread:
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True)
    thread.start()
    return thread


# --- brand sheet (D41, 0.7.0): read-only and fast, so none of it goes through `_heavy()` ---
@route("GET", _BRAND + "/sheet")
def brand_sheet(req):
    project = _brand_project(req)
    if (req.query.get("edit") or [None])[0] == "1":  # the view to edit from: a sheet with errors answers too (§2.12)
        return brandsheet.edit_view(project, req.lang)
    return brandsheet.sheet_view(project)


@route("POST", _BRAND + "/sheet")
def brand_sheet_edit(req):
    project = _brand_project(req)
    body = _fields(req.body, ("base", "set", "unset", "dryRun"))
    sets, unset, dry = body.get("set", {}), body.get("unset", []), body.get("dryRun", False)
    if not isinstance(sets, dict):
        raise GvigError("api.bad_param", name="set")
    if not isinstance(unset, list) or not all(isinstance(u, str) for u in unset):
        raise GvigError("api.bad_param", name="unset")
    if not isinstance(dry, bool):
        raise GvigError("api.bad_param", name="dryRun")
    return sheetedit.edit(project, _str_field(body, "base"), sets, unset, dry, req.lang)


@route("POST", _BRAND + "/sheet/undo")
def brand_sheet_undo(req):
    project = _brand_project(req)
    base = _fields(req.body, ("base",)).get("base")
    if base is not None and not isinstance(base, str):
        raise GvigError("api.bad_param", name="base")
    return sheetedit.undo(project, base)


@route("POST", _BRAND + "/prompt")
def brand_prompt(req):
    project = _brand_project(req)
    body = _fields(req.body, ("piece", "subject", "cleanZone", "from"))
    if "from" in body:
        raise GvigError("brandsheet.convert_unsupported")
    zone = body.get("cleanZone")
    if zone is not None and not isinstance(zone, str):
        raise GvigError("api.bad_param", name="cleanZone")
    return brandsheet.prompt_response(project, _str_field(body, "piece"), _str_field(body, "subject"), zone)


@route("POST", _BRAND + "/lint")
def brand_lint(req):
    project = _brand_project(req)
    body = _fields(req.body, ("prompt", "piece"))
    piece = body.get("piece")
    if piece is not None and not isinstance(piece, str):
        raise GvigError("api.bad_param", name="piece")
    res = brandsheet.lint(brandsheet.resolve(project), _str_field(body, "prompt"), piece, "free")
    return {"checks": res["checks"]}

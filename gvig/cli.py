"""Command line front end (`python3 -m gvig`): a thin layer over the core modules."""
from __future__ import annotations

import argparse
import copy
import json
import os

from .envvars import env
import statistics
import sys
import traceback
from pathlib import Path

from . import __version__, appinstall, brand, brandsheet, check, compose, crop, delivery, doctor, engine, export, failures, grade, i18n, measure, orders, projects, queue, resources, service, sheet, sheetedit, tile, tray, worker
from .errors import GvigError
from . import fsutil, paths, schema

LANGS = ("es", "en")


def _prescan_lang(argv) -> str:
    probe = argparse.ArgumentParser(add_help=False)
    probe.add_argument("--lang", choices=LANGS)
    found, _rest = probe.parse_known_args(argv)
    return found.lang or i18n.default_lang()


def _build(lang: str) -> argparse.ArgumentParser:
    def t(key, **params):
        return i18n.t(key, lang, **params)

    def h(key):  # argparse reads `%` in help as a format (3.14 checks it when the parser is built)
        return t(key).replace("%", "%%")

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--lang", choices=LANGS, default=argparse.SUPPRESS, help=h("cli.help.lang"))
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help=h("cli.help.json"))

    parser = argparse.ArgumentParser(prog="gvig", description=t("cli.description"), parents=[common])
    top = parser.add_subparsers(dest="cmd", metavar="<command>", required=True)

    def leaf(group, name, help_key, *args):
        p = group.add_parser(name, help=h(help_key), description=t(help_key), parents=[common])
        for flags, kwargs in args:
            kwargs = dict(kwargs)
            if "help" in kwargs:
                kwargs["help"] = h(kwargs["help"])
            p.add_argument(*flags, **kwargs)
        return p

    def group(parent, name, help_key):
        p = parent.add_parser(name, help=h(help_key), description=t(help_key), parents=[common])
        return p.add_subparsers(dest="sub", metavar="<command>", required=True)

    def arg(name, help_key, **kw):
        return ((name,), dict(help=help_key, **kw))

    def opt(name, help_key, **kw):
        return ((name,), dict(help=help_key, **kw))

    project = arg("project", "cli.arg.project")
    okey, oprofile = arg("key", "cli.arg.key"), arg("profile", "cli.arg.profile")
    attempt = arg("attempt", "cli.arg.attempt", type=int)

    g = group(top, "project", "cli.cmd.project")
    leaf(g, "add", "cli.cmd.project_add", arg("path", "cli.arg.path"))
    leaf(g, "remove", "cli.cmd.project_remove", project)
    leaf(g, "list", "cli.cmd.project_list")

    g = group(top, "order", "cli.cmd.order")
    leaf(g, "submit", "cli.cmd.order_submit", project, arg("file", "cli.arg.file"),
         opt("--draft", "cli.arg.draft", action=argparse.BooleanOptionalAction, default=None),
         opt("--template", "cli.arg.template", metavar="ID"),
         opt("--model", "cli.arg.model", metavar="ID"))
    lst = leaf(g, "list", "cli.cmd.order_list", project,
               opt("--profile", "cli.arg.profile_filter"))
    mutex = lst.add_mutually_exclusive_group()
    mutex.add_argument("--chosen", action="store_true", help=h("cli.arg.chosen"))
    mutex.add_argument("--unchosen", action="store_true", help=h("cli.arg.unchosen"))
    leaf(g, "show", "cli.cmd.order_show", project, okey, oprofile)
    leaf(g, "fail", "cli.cmd.order_fail", project, okey, oprofile,
         arg("batch", "cli.arg.batch_id", type=int),
         opt("--reason", "cli.arg.fail_reason", required=True, metavar="TRAIT"),
         opt("--note", "cli.arg.fail_note", metavar="TEXT"))

    leaf(g, "regrade", "cli.cmd.order_regrade", project,
         opt("--order", "cli.arg.regrade_order", nargs=2, metavar=("KEY", "PROFILE")),
         opt("--check", "cli.arg.regrade_check", action="store_true"))

    g = group(top, "attempt", "cli.cmd.attempt")
    leaf(g, "score", "cli.cmd.attempt_score", project, okey, oprofile, attempt)
    leaf(g, "new", "cli.cmd.attempt_new", project, okey, oprofile,
         opt("--seed", "cli.arg.seed", type=int), opt("--count", "cli.arg.count", type=int, default=1),
         opt("--prompt", "cli.arg.prompt"), opt("--negative", "cli.arg.negative"),
         opt("--subject", "cli.arg.attempt_subject", metavar="TEXT"),
         opt("--clean-zone", "cli.arg.attempt_clean_zone", metavar="TEXT"),
         opt("--mode", "cli.arg.attempt_mode", choices=("free",)), opt("--steps", "cli.arg.steps", type=int),
         opt("--cfg", "cli.arg.cfg", type=float), opt("--sampler", "cli.arg.sampler"),
         opt("--draft", "cli.arg.draft", action=argparse.BooleanOptionalAction, default=None),
         opt("--template", "cli.arg.template", metavar="ID"),
         opt("--model", "cli.arg.model", metavar="ID"))
    leaf(g, "mark", "cli.cmd.attempt_mark", project, okey, oprofile, attempt,
         arg("state", "cli.arg.state", choices=orders.STATES),
         opt("--reason", "cli.arg.fail_reason", metavar="TRAIT"),
         opt("--note", "cli.arg.fail_note", metavar="TEXT"))
    leaf(g, "note", "cli.cmd.attempt_note", project, okey, oprofile, attempt,
         arg("text", "cli.arg.text"))

    g = group(top, "troubleshoot", "cli.cmd.troubleshoot")
    leaf(g, "list", "cli.cmd.troubleshoot_list", project)
    leaf(g, "add", "cli.cmd.troubleshoot_add", project, okey, oprofile,
         opt("--problem", "cli.arg.ts_problem", required=True, metavar="TEXT"),
         opt("--attempt", "cli.arg.ts_attempt", type=int, action="append", default=[], metavar="N"),
         opt("--redesign", "cli.arg.ts_redesign", default="", metavar="TEXT"),
         opt("--term", "cli.arg.ts_term", action="append", default=[], metavar="TERM"),
         opt("--by", "cli.arg.ts_by", metavar="NAME"))
    leaf(g, "extend", "cli.cmd.troubleshoot_extend", project, okey, oprofile)

    force = opt("--force", "cli.arg.delivery_force", action="store_true")
    leaf(top, "choose", "cli.cmd.choose", project, okey, oprofile, attempt, force)
    leaf(top, "undo", "cli.cmd.undo", project, okey, oprofile, force)
    leaf(top, "approve", "cli.cmd.approve", project, okey, oprofile, attempt, force)
    g = group(top, "delivery", "cli.cmd.delivery")
    leaf(g, "sync", "cli.cmd.delivery_sync", project, okey, oprofile, force)
    leaf(g, "readme", "cli.cmd.delivery_readme", project, okey, oprofile)
    leaf(top, "crop", "cli.cmd.crop", project, okey, oprofile, attempt,
         opt("--box", "cli.arg.crop_box", metavar="x0,y0,x1,y1", required=True),
         opt("--free", "cli.arg.crop_free", action="store_true"),
         opt("--to", "cli.arg.crop_to", metavar="KEY"),
         opt("--to-profile", "cli.arg.crop_to_profile", metavar="PROFILE"))
    leaf(top, "compose", "cli.cmd.compose", project, okey, oprofile,
         arg("attempt", "cli.arg.attempt_optional", type=int, nargs="?", default=None),
         opt("--text", "cli.arg.text_kv", action="append", default=[], metavar="FIELD=TEXT"),
         opt("--template", "cli.arg.template", metavar="ID"),
         opt("--layout", "cli.arg.layout", metavar="JSON"))
    leaf(top, "templates", "cli.cmd.templates", project, oprofile)
    g = group(top, "template", "cli.cmd.template")
    leaf(g, "save", "cli.cmd.template_save", project, oprofile, okey, attempt, arg("name", "cli.arg.template_name"),
         opt("--dest", "cli.arg.template_dest", choices=("local", "project"), default="local"))

    leaf(top, "measure", "cli.cmd.measure", arg("image", "cli.arg.image_path"),
         opt("--palette", "cli.arg.palette"),
         opt("--family", "cli.arg.family", action="append", default=[], metavar="NAME=#RRGGBB,..."),
         opt("--project", "cli.arg.measure_project", metavar="PROJECT"),
         opt("--refs", "cli.arg.refs", nargs="+", default=[], metavar="IMAGE"),
         opt("--zone", "cli.arg.zone", metavar="X,Y,W,H"), opt("--text", "cli.arg.text_color", metavar="#RRGGBB"))

    leaf(top, "check", "cli.cmd.check", arg("image", "cli.arg.check_image"),
         opt("--rules", "cli.arg.check_rules", metavar="FILE"),
         opt("--project", "cli.arg.check_project", metavar="PROJECT"),
         opt("--piece", "cli.arg.check_piece", metavar="TYPE"),
         opt("--evidence", "cli.arg.check_evidence", metavar="PNG"))

    leaf(top, "grade", "cli.cmd.grade", arg("images", "cli.arg.grade_images", nargs="*", default=[], metavar="IMAGE"),
         opt("--palette", "cli.arg.palette"),
         opt("--project", "cli.arg.grade_project", metavar="PROJECT"),
         opt("--ref", "cli.arg.grade_ref", action="append", default=[], metavar="IMAGE"),
         opt("--approved", "cli.arg.grade_approved", metavar="DIR"),
         opt("--discarded", "cli.arg.grade_discarded", metavar="DIR"))

    g = group(top, "brand", "cli.cmd.brand")
    leaf(g, "matte", "cli.cmd.brand_matte", arg("image", "cli.arg.brand_png"),
         opt("-o", "cli.arg.brand_out_matte", dest="out", metavar="PNG"),
         opt("--tol", "cli.arg.brand_tol", type=float, default=60),
         opt("--soft", "cli.arg.brand_soft", type=float, default=110),
         opt("--border", "cli.arg.brand_border", type=int, default=6),
         opt("--grow", "cli.arg.brand_grow", type=int, default=3),
         opt("--holes", "cli.arg.brand_holes", action="store_true"))
    leaf(g, "fit", "cli.cmd.brand_fit", arg("image", "cli.arg.brand_png"),
         opt("-o", "cli.arg.brand_out_fit", dest="out", metavar="PNG"),
         opt("--anchor", "cli.arg.brand_fit_anchor", choices=brand.FIT_ANCHORS, default="right"),
         opt("--min-x", "cli.arg.brand_fit_min_x", type=float, metavar="PX"),
         opt("--max-x", "cli.arg.brand_fit_max_x", type=float, metavar="PX"),
         opt("--margin", "cli.arg.brand_fit_margin", type=float, default=24),
         opt("--paper", "cli.arg.brand_fit_paper", default="auto", metavar="auto|#RRGGBB"),
         opt("--tol", "cli.arg.brand_fit_tol", type=float, default=40),
         opt("--feather", "cli.arg.brand_fit_feather", type=float, default=400),
         opt("--feather-y", "cli.arg.brand_fit_feather_y", type=float, default=60),
         opt("--max-scale", "cli.arg.brand_fit_max_scale", type=float, default=1.0))
    leaf(g, "trace", "cli.cmd.brand_trace", arg("image", "cli.arg.brand_png"),
         opt("-o", "cli.arg.brand_out_svg", dest="out", metavar="SVG"),
         opt("--mode", "cli.arg.brand_mode", choices=tuple(brand.MODES), default="color"),
         opt("--palette", "cli.arg.brand_palette", metavar="#HEX,#HEX"),
         opt("--colors", "cli.arg.brand_colors", type=int, metavar="N"),
         opt("--dp-tol", "cli.arg.brand_dp_tol", type=float, default=1.2),
         opt("--min-island", "cli.arg.brand_min_island", type=float, default=12),
         opt("--matte", "cli.arg.brand_matte", action="store_true"),
         opt("--ink-only", "cli.arg.brand_ink_only", action="store_true"),
         opt("--paper", "cli.arg.brand_paper", metavar="#HEX"))
    leaf(g, "wordmark", "cli.cmd.brand_wordmark", arg("text", "cli.arg.brand_text"),
         opt("--font", "cli.arg.brand_font", required=True, metavar="TTF"),
         opt("--weight", "cli.arg.brand_weight", type=int, default=brand.DEFAULT_WEIGHT),
         opt("--spacing", "cli.arg.brand_spacing", type=float),
         opt("-o", "cli.arg.brand_out_svg", dest="out", metavar="SVG"))
    sproj = opt("--project", "cli.arg.sheet_project", required=True, metavar="PROJECT")
    leaf(g, "init", "cli.cmd.brand_init", sproj,
         opt("--extends", "cli.arg.sheet_extends", metavar="PROJECT"),
         opt("--force", "cli.arg.sheet_force", action="store_true"))
    leaf(g, "prompt", "cli.cmd.brand_prompt", sproj,
         opt("--piece", "cli.arg.sheet_piece", required=True, metavar="ID"),
         opt("--subject", "cli.arg.sheet_subject", required=True, metavar="TEXT"),
         opt("--clean-zone", "cli.arg.sheet_clean_zone", metavar="TEXT"))
    leaf(g, "lint", "cli.cmd.brand_lint", sproj,
         opt("--prompt", "cli.arg.sheet_lint_prompt", metavar="TEXT"),
         opt("--file", "cli.arg.sheet_lint_file", metavar="PATH"),
         opt("--piece", "cli.arg.sheet_piece", metavar="ID"),
         opt("--mode", "cli.arg.sheet_mode", choices=("brand", "free"), default="brand"),
         opt("--clean-zone", "cli.arg.sheet_clean_zone", metavar="TEXT"))
    leaf(g, "md", "cli.cmd.brand_md", arg("project", "cli.arg.project"),
         opt("--write", "cli.arg.md_write", metavar="FILE"), opt("--check", "cli.arg.md_check", metavar="FILE"))
    leaf(g, "edit", "cli.cmd.brand_edit", arg("project", "cli.arg.project"),
         opt("--set", "cli.arg.edit_set", action="append", default=[], metavar="PATH=JSON"),
         opt("--unset", "cli.arg.edit_unset", action="append", default=[], metavar="PATH"),
         opt("--base", "cli.arg.edit_base", metavar="HEX"),
         opt("--dry-run", "cli.arg.edit_dry_run", action="store_true"))
    leaf(g, "resources", "cli.cmd.brand_resources", arg("project", "cli.arg.project"))
    leaf(g, "ref", "cli.cmd.brand_ref", arg("action", "cli.arg.ref_action", choices=("add", "remove", "inherit")),
         arg("project", "cli.arg.project"), arg("path", "cli.arg.ref_path", nargs="?"),
         opt("--base", "cli.arg.edit_base", metavar="HEX"),
         opt("--dry-run", "cli.arg.edit_dry_run", action="store_true"))
    leaf(g, "undo", "cli.cmd.brand_undo", arg("project", "cli.arg.project"),
         opt("--base", "cli.arg.edit_base", metavar="HEX"))
    props = (opt("--cap", "cli.arg.brand_cap", type=float, default=0.45),
             opt("--gap", "cli.arg.brand_gap", type=float, default=0.25),
             opt("--width", "cli.arg.brand_width", type=float, default=1.6))
    leaf(g, "lockup", "cli.cmd.brand_lockup", arg("emblem", "cli.arg.brand_emblem_svg"),
         arg("wordmark", "cli.arg.brand_wordmark_svg"),
         opt("--layout", "cli.arg.brand_layout", choices=brand.LAYOUTS, default="h"),
         opt("--margin", "cli.arg.brand_margin", type=float, default=0.0),
         opt("--color", "cli.arg.brand_ink", metavar="COLOR"),
         opt("-o", "cli.arg.brand_out_svg", dest="out", metavar="SVG"),
         opt("--force", "cli.arg.brand_force", action="store_true"), *props)
    leaf(g, "overlay", "cli.cmd.brand_overlay", arg("base", "cli.arg.brand_overlay_base"),
         arg("motif", "cli.arg.brand_overlay_motif"),
         opt("-o", "cli.arg.brand_overlay_out", dest="out", metavar="SVG"),
         opt("--fit", "cli.arg.brand_fit", type=float, default=0.5),
         opt("--box", "cli.arg.brand_box", metavar="x,y,w,h"),
         opt("--recolor", "cli.arg.brand_recolor", metavar="#HEX"),
         opt("--skip-rect", "cli.arg.brand_skip_rect", action="store_true"))
    leaf(g, "square", "cli.cmd.brand_square", arg("drawing", "cli.arg.brand_drawing_svg"),
         opt("--fill", "cli.arg.brand_fill", required=True, metavar="#RRGGBB"),
         opt("--ink", "cli.arg.brand_ink_hex", required=True, metavar="#RRGGBB"),
         opt("--chamfer", "cli.arg.brand_chamfer", type=float, default=28),
         opt("--pad", "cli.arg.brand_pad", type=float, default=24),
         opt("-o", "cli.arg.brand_out_svg", dest="out", metavar="SVG"),
         opt("--png", "cli.arg.brand_png_sizes", metavar="512,128,32"),
         opt("--force", "cli.arg.brand_force", action="store_true"))
    leaf(g, "rose", "cli.cmd.brand_rose",
         opt("-o", "cli.arg.brand_out_svg_rose", dest="out", metavar="SVG", required=True),
         opt("--png", "cli.arg.brand_rose_png", metavar="PNG"),
         opt("--size", "cli.arg.brand_rose_size", type=int, default=1024),
         opt("--points", "cli.arg.brand_rose_points", type=int, default=8),
         opt("--stroke", "cli.arg.brand_rose_stroke", type=float, default=0.02),
         opt("--ink", "cli.arg.brand_rose_ink", default="#13212b", metavar="COLOR"),
         opt("--accent", "cli.arg.brand_rose_accent", default="#0072a8", metavar="COLOR"),
         opt("--paper", "cli.arg.brand_rose_paper", default="#fbfcfd", metavar="COLOR"),
         opt("--no-ring", "cli.arg.brand_rose_no_ring", action="store_true"),
         opt("--ticks", "cli.arg.brand_rose_ticks", type=int, default=32),
         opt("--margin", "cli.arg.brand_rose_margin", type=float, default=0.08))
    leaf(g, "system", "cli.cmd.brand_system", arg("image", "cli.arg.brand_png"),
         opt("--name", "cli.arg.brand_name", required=True),
         opt("--font", "cli.arg.brand_font", required=True, metavar="TTF"),
         opt("--out-dir", "cli.arg.brand_out_dir", required=True, metavar="DIR"),
         opt("--weight", "cli.arg.brand_weight", type=int, default=brand.DEFAULT_WEIGHT),
         opt("--spacing", "cli.arg.brand_spacing", type=float),
         opt("--palette", "cli.arg.brand_palette", metavar="#HEX,#HEX"),
         opt("--colors", "cli.arg.brand_colors", type=int, metavar="N"),
         opt("--text", "cli.arg.brand_wordmark_text"),
         opt("--holes", "cli.arg.brand_holes", action="store_true"),
         opt("--margin", "cli.arg.brand_margin", type=float, default=0.0),
         opt("--mono", "cli.arg.brand_mono_lockup", action="store_true"),
         opt("--force", "cli.arg.brand_force", action="store_true"), *props)

    leaf(top, "sheet", "cli.cmd.sheet", arg("images", "cli.arg.sheet_images", nargs="*", metavar="IMAGE"),
         opt("--out", "cli.arg.sheet_out", required=True, metavar="PNG"),
         opt("--columns", "cli.arg.sheet_columns", type=int, default=sheet.DEFAULT_COLUMNS),
         opt("--width", "cli.arg.sheet_width", type=int, default=sheet.DEFAULT_WIDTH))

    leaf(top, "tile", "cli.cmd.tile", arg("image", "cli.arg.tile_image", metavar="PNG"),
         opt("-o", "cli.arg.tile_out", dest="out", metavar="PNG"),
         opt("--blend", "cli.arg.tile_blend", type=float, default=0.25),
         opt("--preview", "cli.arg.tile_preview", metavar="PNG"),
         opt("--preview-side", "cli.arg.tile_preview_side", type=int, default=256),
         opt("--force", "cli.arg.tile_force", action="store_true"))
    leaf(top, "export", "cli.cmd.export", arg("image", "cli.arg.export_image", metavar="PNG"),
         arg("out", "cli.arg.export_out", metavar="OUT"),
         opt("--size", "cli.arg.export_size", metavar="WxH"),
         opt("--crop", "cli.arg.export_crop", metavar="X,Y,W,H"),
         opt("--anchor", "cli.arg.export_anchor", metavar="center|top|bottom|left|right"),
         opt("--icon-sizes", "cli.arg.export_icon_sizes", metavar="16,32,…"),
         opt("--background", "cli.arg.export_background", default=export.BACKGROUND, metavar="#RRGGBB"),
         opt("--force", "cli.arg.export_force", action="store_true"))

    g = group(top, "queue", "cli.cmd.queue")
    leaf(g, "list", "cli.cmd.queue_list", opt("--state", "cli.arg.queue_state", choices=queue.STATES),
         opt("--id", "cli.arg.queue_id", type=int, action="append", metavar="N"))
    leaf(g, "cancel", "cli.cmd.queue_cancel", arg("entry", "cli.arg.entry", type=int, nargs="?", default=None),
         opt("--batch", "cli.arg.queue_batch", type=int, metavar="ID"))
    leaf(g, "move", "cli.cmd.queue_move", arg("words", "cli.arg.queue_move_words", nargs="+", metavar="[ENTRY] TO"),
         opt("--batch", "cli.arg.queue_batch", type=int, metavar="ID"))
    leaf(g, "pause", "cli.cmd.queue_pause")
    leaf(g, "resume", "cli.cmd.queue_resume")
    leaf(g, "clear", "cli.cmd.queue_clear", opt("--project", "cli.arg.queue_project", metavar="P"))

    g = group(top, "agent", "cli.cmd.agent")
    leaf(g, "todo", "cli.cmd.agent_todo", opt("--project", "cli.arg.agent_project", metavar="P"),
         opt("--state", "cli.arg.agent_state", default="pending", choices=("pending", "answered", "applied", "expired")),
         opt("--by", "cli.arg.agent_read_by", choices=tray.ANSWERERS))
    leaf(g, "ask", "cli.cmd.agent_ask", opt("--project", "cli.arg.agent_project", required=True, metavar="P"),
         opt("--type", "cli.arg.agent_type", required=True, choices=tuple(tray.TYPES)),
         opt("--order", "cli.arg.agent_order", metavar="PROFILE/KEY"), opt("--question", "cli.arg.agent_question", metavar="TEXT"))
    leaf(g, "answer", "cli.cmd.agent_answer", arg("id", "cli.arg.agent_id", type=int),
         opt("--project", "cli.arg.agent_project", metavar="P"),
         opt("--by", "cli.arg.agent_by", required=True, choices=tray.ANSWERERS),
         opt("--file", "cli.arg.agent_file", metavar="F"), opt("--answer", "cli.arg.agent_answer", metavar="JSON"))

    leaf(top, "work", "cli.cmd.work", opt("--once", "cli.arg.once", action="store_true"))
    serve = leaf(top, "serve", "cli.cmd.serve", opt("--port", "cli.arg.serve_port", type=int),
                 opt("--idle-min", "cli.arg.serve_idle", type=int, metavar="N"))
    mode = serve.add_mutually_exclusive_group()
    mode.add_argument("--detach", action="store_true", help=h("cli.arg.serve_detach"))
    mode.add_argument("--status", action="store_true", help=h("cli.arg.serve_status"))
    mode.add_argument("--stop", action="store_true", help=h("cli.arg.serve_stop"))
    leaf(top, "ui", "cli.cmd.ui", opt("--no-browser", "cli.arg.no_browser", action="store_true"))
    g = group(top, "app", "cli.cmd.app")
    leaf(g, "install", "cli.cmd.app_install", opt("--version", "cli.arg.app_version", metavar="X.Y.Z"))
    leaf(g, "update", "cli.cmd.app_update")
    leaf(g, "uninstall", "cli.cmd.app_uninstall", opt("--purge", "cli.arg.app_purge", action="store_true"),
         opt("--yes", "cli.arg.app_yes", action="store_true"))
    leaf(g, "status", "cli.cmd.app_status")
    leaf(top, "doctor", "cli.cmd.doctor", opt("--verify", "cli.arg.verify", action="store_true"))
    leaf(top, "version", "cli.cmd.version")
    return parser


def _synced(args, out) -> None:
    """After a mark or a discard: bring the delivery folders up to date; a problem there is told, not fatal."""
    problem = delivery.try_sync(args.project, args.key, args.profile)
    if problem is not None:
        print(problem.message(out.lang), file=sys.stderr)


class _Out:
    def __init__(self, lang: str, as_json: bool):
        self.lang, self.as_json = lang, as_json

    def t(self, key, **params):
        return i18n.t(key, self.lang, **params)

    def data(self, value) -> None:
        print(json.dumps(value, ensure_ascii=False, indent=2))

    def line(self, key, **params) -> None:
        print(self.t(key, **params))

    def none(self, value):
        return self.t("cli.out.none") if value is None else value


def _entry_json(out: _Out, entry: dict) -> dict:
    return queue.entry_view(entry, out.lang)


def _autostart(out: _Out) -> dict:
    """After an enqueue: make sure the service runs. The entries are queued already, so a failure here is a warning
    on stderr (exit code 0), and is reported in the ``service`` field of ``--json``."""
    if not service.autostart_enabled():
        return {"running": False, "autostart": False}

    def warn(text):
        print(text, file=sys.stderr)

    try:
        state = service.ensure_running(out.lang, warn)
    except KeyboardInterrupt:
        return {"running": False, "autostart": True, "error": "interrupted", "message": "interrupted"}
    except Exception as exc:  # noqa: BLE001 - the entries are queued: nothing here may turn into a failure
        message = exc.message(out.lang) if isinstance(exc, GvigError) else "%s: %s" % (type(exc).__name__, exc)
        warn(out.t("cli.warn.service_failed", error=message))
        return {"running": False, "autostart": True, "error": getattr(exc, "code", type(exc).__name__),
                "message": message}
    return {"running": True, "autostart": True, "url": state["url"], "pid": state["pid"]}


def _queued(out: _Out, entries: list, provider: str, checks=None) -> None:
    if out.as_json:
        view = queue.queued_view(entries, provider, out.lang)
        extra = {} if checks is None else {"checks": checks}
        out.data(dict(view, service=_autostart(out), **extra))
        return
    _check_lines(out, [c for c in checks or () if c["status"] != "ok"])
    estimate = queue.estimate_for(entries[0], provider) if entries else None
    out.line("cli.out.queued", count=len(entries), ids=", ".join(str(e["id"]) for e in entries))
    if estimate is None:
        out.line("cli.out.no_estimate")
    else:
        out.line("cli.out.estimate", seconds=round(estimate / 1000, 1))
    sys.stdout.flush()
    _autostart(out)


def _read_order(source: str) -> dict:
    try:
        if source == "-":
            text = sys.stdin.read()
        else:
            with open(source, encoding="utf-8") as fh:
                text = fh.read()
        return json.loads(text)
    except (OSError, ValueError) as exc:  # includes UnicodeDecodeError
        raise GvigError("cli.order_unreadable", path=source, reason=str(exc))


def _doctor(args, out: _Out) -> int:
    checks = doctor.run(verify=args.verify)
    bad = doctor.failed(checks)
    if out.as_json:
        out.data({"ok": not bad, "checks": [c.as_dict(out.lang) for c in checks]})
        return 1 if bad else 0
    for c in checks:
        out.line("doctor.line", label=c.label(out.lang), message=c.message(out.lang))
        if c.fix_key:
            out.line("doctor.fix_line", fix=c.fix(out.lang))
    out.line("doctor.summary_fail" if bad else "doctor.summary_ok")
    return 1 if bad else 0


STARTER_SHEET = {
    "schemaVersion": 1,
    "palette": {
        "paper": {"$value": "#fbfcfd", "$type": "color", "promptName": "plain flat off-white"},
        "ink": {"$value": "#13212b", "$type": "color", "promptName": "ink grey"},
        "accent": {"$value": "#0072a8", "$type": "color", "promptName": "medium cerulean blue"},
    },
    "registers": {"main": {"label": {"es": "Principal", "en": "Main"},
                           "block": "Simple flat illustration style, clean shapes, calm and clear."}},
    "closing": "No text, no letters, no watermark, no border.",
    "paletteSentence": "Palette strictly limited to {paper}, {ink} and {accent}",
}


def _brand_init(args, out: _Out) -> None:
    project = projects.get(args.project)
    root = Path(project["root"])
    cfg_path = root / projects.CONFIG_FILE
    rel = project["config"].get("brand", {}).get("sheet", "marca.json")
    target = paths.inside(root, rel)
    if target.exists() and not args.force:
        raise GvigError("brandsheet.exists", path=str(target))
    sheet = {"schemaVersion": 1, "name": args.project}
    if args.extends:
        try:
            projects.get(args.extends)
        except GvigError as exc:
            if exc.code == "project.unknown":
                raise GvigError("brandsheet.extends_missing", project=args.project, parent=args.extends)
            raise
        sheet["extends"] = args.extends
    else:
        sheet.update(copy.deepcopy(STARTER_SHEET))
    errors = schema.validate(sheet, schema.load_schema("brand-sheet"))
    if errors:
        raise GvigError("brandsheet.invalid", errors=errors, path=str(target))
    fsutil.write_json(target, sheet)
    linked = project["config"].get("brand", {}).get("sheet") is None
    if linked:
        raw = fsutil.read_json(cfg_path)
        raw.setdefault("brand", {})["sheet"] = rel
        fsutil.write_json(cfg_path, raw)
    res = {"path": str(target), "sheet": rel, "linked": linked, "extends": args.extends}
    out.data(res) if out.as_json else out.line("cli.out.brand_init", path=res["path"])


def _check_lines(out: _Out, checks: list) -> None:
    for c in checks:
        msg = c["message"]
        out.line("cli.out.lint_line", status=c["status"], id=c["id"], message=out.t(msg["key"], **msg["params"]))


def _brand_prompt(args, out: _Out) -> int:
    res = brandsheet.prompt_response(args.project, args.piece, args.subject, args.clean_zone)
    if out.as_json:
        out.data(res)
    else:
        print(res["prompt"])
        out.line("cli.out.prompt_words", words=res["words"])
        _check_lines(out, [c for c in res["checks"] if c["status"] != "ok"])
        for item in res["known"]:
            out.line("cli.out.prompt_known", term=item["term"], order=item["row"]["key"], problem=item["row"]["problem"])
        if res["blocked"]:
            out.line("cli.out.prompt_blocked")
    return 1 if res["blocked"] else 0


def _brand_lint(args, out: _Out) -> int:
    if (args.prompt is None) == (args.file is None):
        raise GvigError("cli.lint_source")
    text = args.prompt
    if args.file is not None:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, ValueError) as exc:
            raise GvigError("cli.prompt_unreadable", path=args.file, reason=str(exc))
    sheet = brandsheet.resolve(args.project)
    res = brandsheet.lint(sheet, text, args.piece, args.mode, args.clean_zone)
    if out.as_json:
        out.data({"checks": res["checks"], "blocked": res["blocked"]})
    else:
        _check_lines(out, res["checks"])
        if res["blocked"]:
            out.line("cli.out.prompt_blocked")
    return 1 if res["blocked"] else 0


def _brand_md(args, out: _Out) -> int:
    if args.write and args.check:
        raise GvigError("cli.md_target")
    lang = getattr(args, "lang", None) or "es"  # the block's language is es unless --lang is explicit
    block = brandsheet.markdown(args.project, lang)
    target = args.write or args.check
    if target is None:
        if out.as_json:
            out.data({"markdown": block})
        else:
            print(block, end="")
        return 0
    path = Path(target)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        text = None
    if args.write:
        fsutil.write_bytes_atomic(path, brandsheet.replace_block(text or "", block, path).encode("utf-8"))
        if out.as_json:
            out.data({"path": str(path), "written": True})
        else:
            out.line("cli.out.md_written", path=path)
        return 0
    if text is None or brandsheet.extract_block(text, path) != block:
        raise GvigError("brandsheet.markdown_stale", path=str(path), project=args.project, md_lang=lang)
    if out.as_json:
        out.data({"path": str(path), "ok": True})
    else:
        out.line("cli.out.md_ok", path=path)
    return 0


def _brand_edit(args, out: _Out) -> int:
    sets = {}
    for item in args.set:
        path, eq, raw = item.partition("=")
        try:
            if not eq:
                raise ValueError("no =")
            sets[path] = json.loads(raw)
        except ValueError:
            raise GvigError("cli.bad_set", item=item)
    res = sheetedit.edit(args.project, args.base, sets, args.unset, args.dry_run, out.lang)
    if out.as_json:
        out.data(res)
        return 0
    for change in res["changes"]:
        out.line("cli.out.edit_change", path=change["path"], before=json.dumps(change["before"], ensure_ascii=False),
                 after=json.dumps(change["after"], ensure_ascii=False))
    for entry in res["files"]:
        out.line("cli.out.edit_dry_file" if res["dryRun"] else "cli.out.edit_file", project=entry["project"],
                 path=entry["path"])
    for name in res["noMarkdown"]:
        out.line("cli.out.edit_no_markdown", project=name)
    return 0


def _brand_resources(args, out: _Out) -> int:
    res = resources.listing(args.project)
    if out.as_json:
        out.data(res)
        return 0
    if not res["resources"]:
        out.line("cli.out.resources_none")
    for item in res["resources"]:
        order = item.get("order")
        out.line("cli.out.resource_row", source=item["source"], path=item["path"] or "-",
                 order="%s/%s#%s" % (order["profile"], order["key"], order["attempt"]) if order else "-",
                 score=item.get("score", "-"), reference=item["reference"] or "-")
    return 0


def _brand_ref(args, out: _Out) -> int:
    if args.action == "inherit" and args.path:
        raise GvigError("cli.ref_inherit_path")
    res = resources.change_reference(args.project, args.action, args.path, args.base, args.dry_run, out.lang)
    if out.as_json:
        out.data(res)
        return 0
    for change in res["changes"]:
        out.line("cli.out.edit_change", path=change["path"], before=json.dumps(change["before"], ensure_ascii=False),
                 after=json.dumps(change["after"], ensure_ascii=False))
    for entry in res["files"]:
        out.line("cli.out.edit_dry_file" if res["dryRun"] else "cli.out.edit_file", project=entry["project"],
                 path=entry["path"])
    for name in res["noMarkdown"]:
        out.line("cli.out.edit_no_markdown", project=name)
    return 0


def _brand_undo(args, out: _Out) -> int:
    res = sheetedit.undo(args.project, args.base)
    if out.as_json:
        out.data(res)
        return 0
    out.line("cli.out.undo_done", restored=res["restored"], remaining=res["remaining"])
    for entry in res["files"]:
        out.line("cli.out.edit_file", project=entry["project"], path=entry["path"])
    return 0


def _brand(args, sub, out: _Out):
    if sub == "edit":
        return _brand_edit(args, out)
    if sub == "undo":
        return _brand_undo(args, out)
    if sub == "resources":
        return _brand_resources(args, out)
    if sub == "ref":
        return _brand_ref(args, out)
    if sub == "md":
        return _brand_md(args, out)
    if sub == "init":
        return _brand_init(args, out)
    if sub == "prompt":
        return _brand_prompt(args, out)
    if sub == "lint":
        return _brand_lint(args, out)
    if sub == "matte":
        res = brand.matte(args.image, args.out, args.tol, args.soft, args.border, args.grow, args.holes)
        key = "cli.out.brand_matte"
    elif sub == "fit":
        res = brand.fit(args.image, args.out, args.anchor, args.min_x, args.max_x, args.margin, args.paper, args.tol,
                        args.feather, args.feather_y, args.max_scale)
        if out.as_json:
            out.data(res)
            return
        out.line("cli.out.brand_fit", out=res["out"], scale=res["scale"], dx=res["shift"][0], dy=res["shift"][1],
                 paper=res["paper"], box=",".join(str(v) for v in res["box"]),
                 box_after=",".join(str(v) for v in res["box_after"]))
        return
    elif sub == "trace":
        res = brand.trace(args.image, args.out, args.mode, args.palette, args.colors, args.dp_tol, args.min_island,
                          args.matte, args.ink_only, args.paper, lang=out.lang)
        key = "cli.out.brand_trace"
        if not out.as_json:
            for note in res["warnings"]:
                print(note, file=sys.stderr)
    elif sub == "lockup":
        res = brand.lockup(args.emblem, args.wordmark, args.out, args.layout, args.cap, args.gap, args.width, args.margin,
                           args.color, force=args.force)
        key = "cli.out.brand_lockup"
    elif sub == "overlay":
        res = brand.overlay(args.base, args.motif, args.out, args.fit, args.box, args.recolor, args.skip_rect)
        key = "cli.out.brand_overlay"
    elif sub == "square":
        try:
            sides = [int(v) for v in args.png.split(",")] if args.png else []
        except ValueError:
            raise GvigError("brand.bad_square", reason="--png is a list of whole numbers, like 512,128,32")
        res = brand.square(args.drawing, args.out, args.fill, args.ink, args.chamfer, args.pad, sides, args.force)
        if out.as_json:
            out.data(res)
            return
        out.line("cli.out.brand_square", **res)
        for path in res["pngs"]:
            out.line("cli.out.brand_file", path=path)
        if res["contrast"] < 4.5:
            out.line("cli.out.brand_square_low", contrast=res["contrast"])
        if res.get("flattened"):
            out.line("cli.out.brand_square_flat", count=res["flattened"])
        return
    elif sub == "rose":
        res = brand.rose(args.out, args.png, args.size, args.points, args.stroke, args.ink, args.accent,
                         not args.no_ring, args.ticks, args.margin, args.paper)
        if out.as_json:
            out.data(res)
            return
        out.line("cli.out.brand_rose", **res)
        if res["png"]:
            out.line("cli.out.brand_file", path=res["png"])
        return
    elif sub == "system":
        res = brand.system(args.image, args.name, args.font, args.out_dir, args.weight, args.spacing, args.palette,
                           args.colors, args.text, args.cap, args.gap, args.width, args.force, args.holes,
                           args.margin, args.mono)
        if out.as_json:
            out.data(res)
            return
        out.line("cli.out.brand_system", slug=res["slug"], out_dir=res["out_dir"], count=len(res["files"]),
                 paths=sum(res["paths"].values()), seconds=res["seconds"])
        for path in res["files"].values():
            out.line("cli.out.brand_file", path=path)
        if res["overwritten"]:
            out.line("cli.out.brand_overwrote", files=", ".join(res["overwritten"]))
        return
    else:
        res = brand.wordmark(args.text, args.font, args.out, args.weight, args.spacing)
        key = "cli.out.brand_wordmark"
    if out.as_json:
        out.data(res)
        return
    out.line(key, **{**res, "width": res["size"][0], "height": res["size"][1]})
    if res.get("opaque_background"):
        out.line("cli.out.brand_opaque")


def _app(args, out: _Out) -> None:
    sub = args.sub
    if sub == "status":
        res = appinstall.status()
        if out.as_json:
            out.data(res)
            return
        if not res["installed"]:
            out.line("cli.out.app_status_none")
        else:
            out.line("cli.out.app_status_installed", version=res["version"], since=res["installedAt"] or out.t("cli.out.none"))
        if res["published"] is None:
            out.line("cli.out.app_status_offline")
        else:
            out.line("cli.out.app_status_published", version=res["published"])
            if res["upToDate"] is not None:
                out.line("cli.out.app_status_uptodate" if res["upToDate"] else "cli.out.app_status_outdated")
    elif sub in ("install", "update"):
        res = appinstall.install(args.version) if sub == "install" else appinstall.update()
        if out.as_json:
            out.data(res)
            return
        flags = res
        if sub == "update":
            if not res["updated"]:
                out.line("cli.out.app_current", version=res["version"])
                return
            if res["previous"]:
                out.line("cli.out.app_updated", previous=res["previous"], version=res["version"])
            else:
                out.line("cli.out.app_updated_new", version=res["version"])
            res = appinstall.read_manifest() or {}
        else:
            out.line("cli.out.app_installed", version=res["version"], folder=res["app"])
        launcher = res.get("launcher")
        if flags.get("launcherSkipped"):
            out.line("cli.out.app_launcher_skipped", path=appinstall.launcher_path())
            if flags.get("desktopDirect"):
                out.line("cli.out.app_desktop_direct", path=appinstall.desktop_path())
        elif launcher:
            out.line("cli.out.app_launcher", path=launcher)
        if flags.get("restartService"):
            out.line("cli.out.app_restart_service", version=flags["version"])
    else:
        confirm = args.yes
        if args.purge and not confirm:
            if out.as_json or not sys.stdin.isatty():
                raise GvigError("app.purge_unconfirmed")
            print(out.t("cli.in.app_purge"), end="", file=sys.stderr, flush=True)  # stdout stays for the result
            confirm = input().strip() == "purge"
        res = appinstall.uninstall(purge=args.purge, confirm=confirm)
        if out.as_json:
            out.data(res)
            return
        for path in res["removed"]:
            out.line("cli.out.app_removed", path=path)
        for path in res["kept"]:
            out.line("cli.out.app_kept", path=path)
        if res.get("serviceRunning"):
            out.line("cli.out.app_service_running")
            if res.get("serviceProbeError"):
                out.line("cli.out.app_service_probe", reason=res["serviceProbeError"])
        out.line("cli.out.app_purged" if args.purge else "cli.out.app_data_kept")


def _run(args, out: _Out) -> int:
    cmd, sub = args.cmd, getattr(args, "sub", None)
    if cmd == "app":
        _app(args, out)
        return 0
    if cmd == "version":
        print(__version__)
    elif cmd == "doctor":
        return _doctor(args, out)
    elif cmd == "project":
        if sub == "add":
            name = projects.add(args.path)
            out.data({"name": name}) if out.as_json else out.line("cli.out.project_added", name=name)
        elif sub == "remove":
            projects.remove(args.project)
            out.data({"removed": args.project}) if out.as_json else out.line(
                "cli.out.project_removed", name=args.project)
        else:
            found = projects.list_projects()
            if out.as_json:
                out.data([{"name": n, "root": v["root"]} for n, v in found.items()])
            elif not found:
                out.line("cli.out.project_none")
            for n, v in found.items():
                if not out.as_json:
                    out.line("cli.out.project_line", name=n, root=v["root"])
    elif cmd == "order":
        _order(args, sub, out)
    elif cmd == "attempt":
        _attempt(args, sub, out)
    elif cmd == "troubleshoot":
        _troubleshoot(args, sub, out)
    elif cmd in ("choose", "undo"):
        if cmd == "choose":
            result = delivery.choose(args.project, args.key, args.profile, args.attempt, force=args.force)
        else:
            result = delivery.undo(args.project, args.key, args.profile, force=args.force)
        if out.as_json:
            out.data(result)
        else:
            out.line("cli.out.chosen" if cmd == "choose" else "cli.out.undone",
                     new=out.none(result["new"]), old=out.none(result["old"]))
            if result.get("replaced"):
                out.line("cli.out.replaced", id=result["replaced"]["attempt"], path=result["replaced"]["movedTo"])
    elif cmd == "approve":
        item = delivery.approve(args.project, args.key, args.profile, args.attempt, force=args.force)
        out.data(item) if out.as_json else out.line("cli.out.approved", id=item["id"])
    elif cmd == "delivery":
        if sub == "readme":
            found = delivery.readme(args.project, args.key, args.profile)
            out.data(found) if out.as_json else print(found["text"], end="")
        else:
            state = delivery.sync(args.project, args.key, args.profile, force=args.force)
            if state is None:
                raise GvigError("brand.no_sheet", project=args.project)
            if out.as_json:
                out.data(state)
            else:
                out.line("cli.out.synced", approved=len(state["approved"]), pending=len(state["pending"]),
                         discards=state["discards"], path=state["paths"]["root"])
    elif cmd == "crop":
        to = None
        if args.to is not None or args.to_profile is not None:
            to = {"profile": args.to_profile if args.to_profile is not None else args.profile,
                  "key": args.to if args.to is not None else args.key}
        res = crop.crop(args.project, args.key, args.profile, args.attempt, crop.parse_box(args.box),
                        lock_ratio=not args.free, to=to)
        if out.as_json:
            out.data(res)
        else:
            made = res["attempt"]
            out.line("cli.out.crop_done", id=made["id"], order=res["key"], profile=res["profile"],
                     width=made["params"]["width"], height=made["params"]["height"],
                     box=",".join(str(v) for v in made["derivedFrom"]["box"]))
            if res["created"]:
                out.line("cli.out.crop_created", order=res["key"], profile=res["profile"])
    elif cmd == "compose":
        _compose(args, out)
    elif cmd == "templates":
        _templates(args, out)
    elif cmd == "template":
        _template_save(args, out)
    elif cmd == "measure":
        _measure(args, out)
    elif cmd == "grade":
        _grade(args, out)
    elif cmd == "check":
        return _check(args, out)
    elif cmd == "brand":
        return _brand(args, sub, out) or 0
    elif cmd == "sheet":
        res = sheet.sheet(args.images, args.out, args.columns, args.width)
        if out.as_json:
            out.data(res)
        else:
            out.line("cli.out.sheet_done", out=res["out"], width=res["size"][0], height=res["size"][1],
                     columns=res["columns"], count=len(res["images"]))
            for i, path in enumerate(res["images"], 1):
                out.line("cli.out.sheet_item", index=i, path=path)
    elif cmd == "tile":
        res = tile.tile(args.image, args.out, args.blend, args.preview, args.preview_side, args.force)
        if out.as_json:
            out.data(res)
        else:
            out.line("cli.out.tile_done", out=res["out"], width=res["size"][0], height=res["size"][1])
            if "preview" in res:
                out.line("cli.out.tile_preview", path=res["preview"], width=res["preview_size"][0],
                         height=res["preview_size"][1])
            for item in res.get("recovered", ()):
                print(tile.describe_recovery(item, out.lang))
            for item in res.get("stale_backups", ()):
                out.line("cli.out.tile_stale_backup", path=item["path"], backup=item["backup"], reason=item["reason"])
    elif cmd == "export":
        res = export.export(args.image, args.out, args.size, args.icon_sizes, args.background, args.force,
                           args.crop, args.anchor)
        if out.as_json:
            out.data(res)
        else:
            out.line("cli.out.export_done", out=res["out"], format=res["format"].upper(), bytes=res["bytes"],
                     sizes=", ".join("%dx%d" % s for s in res["sizes"]))
            if "crop" in res:
                out.line("cli.out.export_crop", crop=",".join(str(v) for v in res["crop"]))
    elif cmd == "queue":
        _queue(args, sub, out)
    elif cmd == "agent":
        _agent(args, sub, out)
    elif cmd == "serve":
        return _serve(args, out)
    elif cmd == "ui":
        return _ui(args, out)
    elif cmd == "work":
        handled = worker.run(once=args.once, lang=out.lang)
        paused = queue.is_paused()
        if out.as_json:
            out.data({"processed": handled, **({"paused": True} if paused else {})})
        else:
            out.line("cli.out.processed", count=handled)
            if paused:
                out.line("cli.out.queue_paused_note")
    return 0


def _migrate(out: _Out) -> None:
    """Move the gimg folders to gvig (0.15.0, `gvig.migrate`) at the start of `serve` and `ui` only; one line on stderr
    per folder that moved or could not move, never on stdout (``--json``). Then, if a release install has no current
    `gvig` launcher (the 0.14 updater writes only the old one), writes it; a failure is a warning, never raised."""
    from . import appinstall, migrate
    report = migrate.run()
    for item in report:
        status, old, new = item["status"], item["old"], item["new"]
        if status == "migrated":
            text = out.t("cli.warn.migrated", old=old, new=new)
        elif status == "busy":
            text = out.t("cli.warn.migrate_busy", reason=out.t("migrate.busy." + item["reason"]))
        elif status == "conflict":
            text = out.t("cli.warn.migrate_conflict", old=old, new=new)
        elif status == "failed":
            text = out.t("cli.warn.migrate_failed", old=old, new=new, error=item["reason"])
        else:
            continue
        print(text, file=sys.stderr)
        if item.get("refresh"):
            print(out.t("cli.warn.migrate_refresh_failed", error=item["refresh"]), file=sys.stderr)
    if any(i["folder"] == "data" and i["status"] == "migrated" for i in report):
        return  # `migrate.run` rewrote the launchers already
    try:
        if appinstall.launcher_stale():
            appinstall.refresh_user_files()
    except Exception as exc:  # noqa: BLE001 - the command goes on without the launcher
        print(out.t("cli.warn.migrate_refresh_failed", error=str(exc)), file=sys.stderr)


def _serve(args, out: _Out) -> int:
    def show(state):
        if out.as_json:
            out.data(state)
        else:
            out.line("cli.out.serve_running", url=state["url"], pid=state["pid"])
        sys.stdout.flush()

    if args.status:
        report = service.status_report()
        state = report if report["running"] else None
        if out.as_json:
            out.data(report)
        elif state is None:
            out.line("cli.out.serve_stopped")
        else:
            out.line("cli.out.serve_status", url=state["url"], pid=state["pid"], since=state["startedAt"])
            if state["model"]:
                out.line("cli.out.serve_model", name=state["model"]["name"])
            job = state["job"]
            if job and job.get("waiting"):
                out.line("cli.out.serve_job_waiting", wait=job["waiting"], id=job["id"], since=job["since"])
            elif job:
                out.line("cli.out.serve_job", id=job["id"], since=job["since"])
        return 0 if state else 1
    if args.stop:
        state = service.stop()
        out.data(state) if out.as_json else out.line("cli.out.serve_stopping", pid=state["pid"])
        return 0
    _migrate(out)  # before the service lock or state touches the folders
    if args.detach:
        show(service.detach(args.port, args.idle_min, out.lang))
        return 0
    idle_s = None if args.idle_min is None else service.resolve_idle_s(args.idle_min)
    service.run(args.port, idle_s, out.lang, announce=show)
    return 0


def _open_browser(url: str) -> bool:
    """Open `url` in the browser with stdout/stderr on /dev/null (the browser must not keep our pipes); never
    raises. Without a display nothing is opened: the URL is printed anyway."""
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    import webbrowser
    sys.stdout.flush()
    sys.stderr.flush()
    saved = []
    try:
        null = os.open(os.devnull, os.O_RDWR)
        try:
            for fd in (1, 2):
                saved.append((fd, os.dup(fd)))
                os.dup2(null, fd)
            return bool(webbrowser.open(url))
        finally:
            for fd, old in saved:
                os.dup2(old, fd)
                os.close(old)
            os.close(null)
    except Exception:  # noqa: BLE001
        return False


def _ui(args, out: _Out) -> int:
    _migrate(out)
    if service.autostart_enabled():
        state = service.ensure_running(out.lang, lambda text: print(text, file=sys.stderr))
    else:
        state = service.status()
        if state is None:
            raise GvigError("serve.not_running")
    opened = False
    if not args.no_browser:
        opened = _open_browser(state["url"])
    if out.as_json:
        out.data(dict(state, opened=opened))
    else:
        out.line("cli.out.ui_url", url=state["url"])
    return 0


def _text_pairs(pairs) -> dict:
    """``["title=Hi", ...]`` as ``{"title": "Hi"}``: split at the first ``=``; a later pair replaces an earlier one."""
    text = {}
    for pair in pairs:
        field, sep, value = pair.partition("=")
        if not sep or not field:
            raise GvigError("cli.text_invalid", value=pair)
        text[field] = value
    return text


def _compose(args, out: _Out) -> None:
    text = _text_pairs(args.text)
    layout = None
    if args.layout is not None:
        try:
            layout = json.loads(args.layout)
        except ValueError as exc:
            raise GvigError("compose.bad_layout", element="", reason=str(exc)[:100])
    item = compose.recompose(args.project, args.key, args.profile, args.attempt, text or None, args.template, layout)
    if out.as_json:
        out.data(item)
    elif "delivered" in item:
        out.line("cli.out.composed_delivered", id=item["id"], path=item["delivered"])
    else:
        out.line("cli.out.composed", id=item["id"], image=item["image"])


def _template_save(args, out: _Out) -> None:
    item = compose.save_template(args.project, args.key, args.profile, args.attempt, args.name, args.dest)
    if out.as_json:
        out.data(item)
    else:
        out.line("cli.out.template_saved", id=item["id"], source=item["source"], template=item["template"])


def _templates(args, out: _Out) -> None:
    proj = projects.get(args.project)
    if proj["config"]["profiles"].get(args.profile) is None:
        raise GvigError("order.profile_unknown", profile=args.profile)
    items = compose.templates_with_elements(proj, args.profile)
    if out.as_json:
        out.data(items)
        return
    if not items:
        out.line("cli.out.templates_none", profile=args.profile)
    for item in items:
        out.line("cli.out.template_line", id=item["id"], template=item["template"], logo=out.none(item["logo"]),
                 fields=", ".join(item["fields"]) or out.t("cli.out.none"),
                 default=out.t("cli.out.template_default") if item["default"] else "")


def _measure(args, out: _Out) -> None:
    palette = args.palette.split(",") if args.palette else None
    if palette is None and args.project:
        brand = projects.get(args.project)["config"].get("brand")
        if not brand or not brand.get("palette"):
            raise GvigError("measure.no_brand_palette", name=args.project)
        palette = brand["palette"]
    res = measure.measure(args.image, palette, args.refs, args.zone, args.text, args.family)
    if out.as_json:
        out.data(res)
        return
    out.line("cli.out.measure_head", image=res["image"])
    out.line("cli.out.measure_luma", yavg=res["yavg"], satavg=res["satavg"])
    if "palette" in res:
        p = res["palette"]
        out.line("cli.out.measure_palette", pct=p["pct"], delta=p["deltaE"], count=len(p["colors"]))
        for color, pct in p["by_color"].items():
            out.line("cli.out.measure_palette_color", color=color, pct=pct)
    if "families" in res:
        f = res["families"]
        out.line("cli.out.measure_families", delta=f["deltaE"], count=len(f["by_family"]))
        for name, pct in f["by_family"].items():
            out.line("cli.out.measure_family", name=name, pct=pct)
        out.line("cli.out.measure_family_other", pct=f["other"])
    for e in res.get("emd", ()):
        out.line("cli.out.measure_emd", **e)
    if "emd_median" in res:
        out.line("cli.out.measure_emd_median", **res["emd_median"])
    if "contrast" in res:
        c = res["contrast"]
        out.line("cli.out.measure_contrast", text=c["text"], zone=",".join(str(v) for v in c["zone"]),
                 mean=c["mean"], p10=c["p10"], p90=c["p90"], worst=c["worst"])


def _check(args, out: _Out) -> int:
    if args.rules:
        rules = check.load_rules(args.rules)
    elif args.project:
        rules = (brandsheet.resolve(args.project).get("acceptance") or {}).get("rules") or []
    else:
        raise GvigError("cli.check_no_source")
    res = check.run(args.image, rules, args.piece)
    if args.evidence:
        res["evidence"] = check.evidence_png(args.image, res, args.evidence)
    if out.as_json:
        out.data(res)
    else:
        if res["score"] is None:
            out.line("cli.out.check_no_score", image=res["image"], failed=", ".join(res["hard_failed"]))
        else:
            out.line("cli.out.check_head", image=res["image"], score=res["score"])
        for r in res["rules"]:
            lo, hi = r["min"], r["max"]
            expected = "%s..%s" % ("" if lo is None else lo, "" if hi is None else hi)
            out.line("cli.out.check_rule", mark="ok" if r["ok"] else "NO", id=r["id"], severity=r["severity"],
                     value=r["value"], expected=expected)
        if res.get("evidence"):
            out.line("cli.out.check_evidence", path=res["evidence"])
    return 0 if res["ok"] else 1


def _grade_inputs(args, lang=None) -> tuple:
    """``(palette, refs, traits)`` of `gvig grade`: flags first, then the project's brand and its sheet."""
    palette = args.palette.split(",") if args.palette else None
    if args.project:
        return grade.project_inputs(args.project, palette, list(args.ref), lang=lang)
    return palette, list(args.ref), None


def _grade_dir(path) -> list:
    if not os.path.isdir(path):
        raise GvigError("grade.bad_dir", path=str(path))
    return sorted(str(Path(path) / n) for n in os.listdir(path)
                  if n.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))


def _grade_print(out: _Out, res: dict) -> None:
    score = res["score"]
    out.line("cli.out.grade_head", image=res["image"], score=out.t("cli.out.grade_none") if score is None else score)
    for tr in res["traits"]:
        out.line("cli.out.grade_trait", id=tr["id"], score=tr["score"], value=tr["value"], weight=tr["weight"])
    for tid in res["unmeasured"]:
        out.line("cli.out.grade_unmeasured", id=tid)


def _grade_group(out: _Out, head: str, files, palette, refs, traits, good) -> dict:
    results = [grade.grade(f, palette, refs, traits) for f in files]
    scores = [r["score"] for r in results if r["score"] is not None]
    median = round(statistics.median(scores), 1) if scores else None
    if not out.as_json:
        out.line(head, count=len(files))
        for r in results:
            _grade_print(out, r)
        if scores:
            out.line("cli.out.grade_summary", min=min(scores), median=median)
    return {"images": results, "min": min(scores) if scores else None, "median": median,
            "ok": bool(scores) and len(scores) == len(results) and all(good(v) for v in scores)}


def _grade(args, out: _Out) -> None:
    if not (args.images or args.approved or args.discarded):
        raise GvigError("cli.grade_no_input")
    palette, refs, traits = _grade_inputs(args, out.lang)
    limit = orders._discard_config(args.project)[1] if args.project else orders.DISCARD_BELOW
    results = [grade.grade(i, palette, refs, traits) for i in args.images]
    calibrating = bool(args.approved or args.discarded)
    if not calibrating:
        if out.as_json:
            out.data(results[0] if len(results) == 1 else results)
        else:
            for r in results:
                _grade_print(out, r)
        return
    if not out.as_json:
        for r in results:
            _grade_print(out, r)
    report = {"images": results}
    if args.approved:
        report["approved"] = _grade_group(out, "cli.out.grade_group_approved", _grade_dir(args.approved), palette, refs, traits,
                                          lambda v: v >= limit)
    if args.discarded:
        report["discarded"] = _grade_group(out, "cli.out.grade_group_discarded", _grade_dir(args.discarded), palette, refs, traits,
                                           lambda v: v < limit)
    if args.approved and args.discarded:
        report["separates"] = report["approved"]["ok"] and report["discarded"]["ok"]
        if not out.as_json:
            if report["approved"]["min"] is None and report["discarded"]["min"] is None:
                out.line("cli.out.grade_separates_no_data")
            else:
                out.line("cli.out.grade_separates_yes" if report["separates"] else "cli.out.grade_separates_no")
    if out.as_json:
        out.data(report)


def _order(args, sub, out: _Out) -> None:
    if sub == "submit":
        order = _read_order(args.file)
        entries, provider, checks = queue.submit_order_checked(args.project, order, args.draft, template=args.template,
                                                               model=args.model)
        _queued(out, entries, provider, checks)
    elif sub == "list":
        chosen = True if args.chosen else False if args.unchosen else None
        found = orders.list_orders(args.project, args.profile, chosen)
        if out.as_json:
            out.data(found)
        elif not found:
            out.line("cli.out.order_none")
        else:
            for o in found:
                out.line("cli.out.order_line", order=o["key"], profile=o["profile"],
                         chosen=out.none(o["chosen"]), attempts=len(o["attempts"]))
    elif sub == "regrade":
        _regrade(args, out)
    elif sub == "fail":
        res = failures.fail_batch(args.project, args.key, args.profile, args.batch, _reason(args))
        _synced(args, out)
        if out.as_json:
            out.data(res)
        else:
            f = res["failures"]
            batches = orders.get(args.project, args.key, args.profile).get("batches", ())
            failed = any(b["id"] == args.batch and b.get("failed") for b in batches)  # a batch of drafts never is
            out.line("cli.out.batch_failed" if failed else "cli.out.batch_drafts_discarded", id=args.batch,
                     count=f["count"], limit=f["limit"])
            state = res["troubleshooting"]["state"]
            if state != "open":
                out.line("cli.out.troubleshoot_extended" if state == "extended" else "cli.out.order_blocked",
                         order=args.key, profile=args.profile)
    else:
        o = failures.view(args.project, orders.get(args.project, args.key, args.profile))
        if out.as_json:
            out.data(o)
            return
        out.line("cli.out.order_head", order=o["key"], profile=o["profile"])
        out.line("cli.out.order_prompt", prompt=o["prompt"])
        if o.get("negative"):
            out.line("cli.out.order_negative", negative=o["negative"])
        out.line("cli.out.order_seed", seed=out.none(o["seed"]))
        out.line("cli.out.order_refs", references=", ".join(o["references"]) or out.t("cli.out.none"))
        if o.get("initImage") is not None:
            out.line("cli.out.order_init" if o.get("strength") is not None else "cli.out.order_init_nostrength",
                     path=o["initImage"], strength=o.get("strength"))
        out.line("cli.out.order_chosen", chosen=out.none(o["chosen"]))
        if o["failures"]["count"] or o["troubleshooting"]["state"] != "open":
            out.line("cli.out.order_failures", count=o["failures"]["count"], limit=o["failures"]["limit"],
                     state=o["troubleshooting"]["state"])
        if o.get("text"):
            for field, value in o["text"].items():
                out.line("cli.out.order_text", field=field, value=value)
        if not o["attempts"]:
            out.line("cli.out.attempts_none")
        for a in o["attempts"]:
            out.line("cli.out.attempt_line", id=a["id"], state=a["state"], seed=a["seed"], image=a["image"],
                     draft=out.t("cli.out.draft_mark") if a.get("draft") else "")
            if a.get("composeError"):
                out.line("cli.out.compose_error_mark", error=queue.error_text(a["composeError"], out.lang))
            if a.get("note"):
                out.line("cli.out.attempt_note", note=a["note"])


def _regrade(args, out: _Out) -> None:
    """``order regrade``: the stale grades of the project (or of ``--order``), recalculated or only listed (``--check``)."""
    key, profile = args.order or (None, None)
    if args.check:
        stale = orders.stale_grades(args.project, key, profile)
        if out.as_json:
            out.data({"stale": stale})
            return
        out.line("cli.out.regrade_stale", count=len(stale))
        for i in stale:
            out.line("cli.out.regrade_item", order=i["key"], profile=i["profile"], id=i["id"])
        return
    done, failed = orders.regrade_stale(args.project, key, profile, out.lang)
    if out.as_json:
        out.data({"recalculated": done,
                  "failed": [{**i, "error": {"code": e.code, "message": e.message(out.lang)}} for i, e in failed]})
        return
    out.line("cli.out.regrade_done", done=len(done), failed=len(failed))
    for i, e in failed:
        out.line("cli.out.regrade_failed", order=i["key"], profile=i["profile"], id=i["id"], reason=e.message(out.lang))


def _reason(args):
    """``--reason TRAIT [--note TEXT]`` as the reason object (``None`` without ``--reason``)."""
    if args.reason is None:
        if args.note is not None:
            raise GvigError("order.reason_invalid", reason="--note needs --reason")
        return None
    return {"trait": args.reason, **({"text": args.note} if args.note is not None else {})}


def _troubleshoot(args, sub, out: _Out) -> None:
    if sub == "list":
        rows = failures.list_rows(args.project)
        if out.as_json:
            out.data(rows)
            return
        if not rows:
            out.line("cli.out.troubleshoot_none")
        for row in rows:
            out.line("cli.out.troubleshoot_row", order=row["key"], profile=row["profile"], at=row["at"],
                     problem=row["problem"], terms=", ".join(row["terms"]) or out.t("cli.out.none"))
    elif sub == "add":
        body = {"key": args.key, "profile": args.profile, "problem": args.problem, "attempts": args.attempt,
                "redesign": args.redesign, "terms": args.term}
        if args.by is not None:
            body["by"] = args.by
        row = failures.add_row(args.project, body)
        out.data(row) if out.as_json else out.line("cli.out.troubleshoot_added", order=args.key, profile=args.profile)
    else:
        row = failures.extend(args.project, args.key, args.profile)
        out.data(row) if out.as_json else out.line("cli.out.troubleshoot_extended", order=args.key, profile=args.profile)
    if sub != "list":  # held entries were released: the worker has to start for them
        _start_released(out)


def _start_released(out: _Out) -> None:
    try:
        waiting = bool(queue.list_runnable())
    except (GvigError, OSError):
        waiting = False
    if waiting:
        sys.stdout.flush()
        _autostart(out)


def _attempt(args, sub, out: _Out) -> None:
    if sub == "new":
        overrides = {k: v for k, v in (("steps", args.steps), ("cfg", args.cfg),
                                       ("sampler", args.sampler)) if v is not None}
        entries, provider, checks = queue.new_attempts_checked(
            args.project, args.key, args.profile, args.count, seed=args.seed, prompt=args.prompt, params=overrides,
            draft=args.draft, template=args.template, model=args.model, negative=args.negative,
            subject=args.subject, clean_zone=args.clean_zone, mode=args.mode)
        _queued(out, entries, provider, checks)
    elif sub == "score":
        item = orders.regrade(args.project, args.key, args.profile, args.attempt, out.lang)
        out.data(item) if out.as_json else out.line("cli.out.attempt_score", id=item["id"],
                                                     score=item["score"]["value"])
    elif sub == "mark":
        item = orders.mark(args.project, args.key, args.profile, args.attempt, args.state, reason=_reason(args))
        out.data(item) if out.as_json else out.line("cli.out.marked", id=item["id"], state=item["state"])
        _synced(args, out)
    else:
        item = orders.note(args.project, args.key, args.profile, args.attempt, args.text)
        out.data(item) if out.as_json else out.line("cli.out.noted", id=item["id"])


def _eta_text(seconds) -> str:
    """``1:16`` or, from an hour, ``1:02:03``."""
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    return ("%d:%02d:%02d" % (hours, rest // 60, rest % 60)) if hours else "%d:%02d" % (rest // 60, rest % 60)


def _queue_running_lines(out: _Out, entry: dict) -> None:
    """The progress of a running entry and, if the engine has written it, where its preview image is."""
    progress = entry.get("progress")
    if isinstance(progress, dict) and isinstance(progress.get("step"), int) and isinstance(progress.get("steps"), int):
        eta = progress.get("etaS")
        if isinstance(eta, (int, float)) and not isinstance(eta, bool) and eta >= 0:
            out.line("cli.out.queue_progress_eta", step=progress["step"], steps=progress["steps"], eta=_eta_text(eta))
        else:
            out.line("cli.out.queue_progress", step=progress["step"], steps=progress["steps"])
    wait = entry.get("gpuWait")
    if isinstance(wait, dict):
        since = wait.get("sinceS")
        since = _eta_text(since) if isinstance(since, (int, float)) and not isinstance(since, bool) and since >= 0 else "0:00"
        app, pid = worker._holder_text(wait.get("app")), wait.get("pid")
        if isinstance(app, str) and app:
            note = " (pid %d)" % pid if isinstance(pid, int) and not isinstance(pid, bool) else ""
            out.line("cli.out.queue_gpu_wait", app=app, pid=note, time=since)
        else:
            out.line("cli.out.queue_gpu_wait_other", time=since)
    wait = entry.get("ollamaWait")
    if isinstance(wait, dict):
        since = wait.get("sinceS")
        since = _eta_text(since) if isinstance(since, (int, float)) and not isinstance(since, bool) and since >= 0 else "0:00"
        models = wait.get("models")
        names = ", ".join(engine.shown_models(models if isinstance(models, list) else []))
        if names:
            out.line("cli.out.queue_ollama_wait", models=names, time=since)
        else:
            out.line("cli.out.queue_ollama_wait_other", time=since)
    preview = entry.get("preview")
    if isinstance(preview, str) and os.path.isfile(preview):
        out.line("cli.out.queue_preview", path=preview)


def _queue(args, sub, out: _Out) -> None:
    if sub == "pause":
        changed = queue.pause()
        out.data({"paused": True, "changed": changed}) if out.as_json else out.line(
            "cli.out.queue_paused" if changed else "cli.out.queue_already_paused")
    elif sub == "resume":
        changed = queue.resume()
        # a paused queue lets the service stop when idle (`service._busy`): bring it back for what is waiting
        try:  # the queue is already resumed: nothing after the change may turn it into a failure
            waiting = changed and bool(queue.list_runnable())
        except (GvigError, OSError):
            waiting = False
        if out.as_json:
            out.data({"paused": False, "changed": changed, **({"service": _autostart(out)} if waiting else {})})
        else:
            out.line("cli.out.queue_resumed" if changed else "cli.out.queue_not_paused")
            if waiting:
                sys.stdout.flush()
                _autostart(out)
    elif sub == "list":
        entries = queue.list_entries(None if args.state is None else [args.state])
        if args.id is not None:
            entries = [e for e in entries if e["id"] in args.id]
        if queue.is_paused() and not out.as_json:
            out.line("cli.out.queue_paused_note")
        if out.as_json:
            out.data([_entry_json(out, e) for e in entries])
        elif not entries:
            out.line("cli.out.queue_none")
        for e in entries if not out.as_json else ():
            out.line("cli.out.queue_line", id=e["id"], state=e["state"], project=e["project"],
                     order=e["key"], profile=e["profile"], seed=e["seed"],
                     draft=out.t("cli.out.draft_mark") if e.get("draft") else "")
            if e["state"] == "running":
                _queue_running_lines(out, e)
            text = queue.error_text(e, out.lang)
            if text:
                out.line("cli.out.queue_error", error=text)
    elif sub == "move":
        words = list(args.words)
        if len(words) != (1 if args.batch is not None else 2) or (len(words) == 2 and not words[0].isdigit()):
            raise GvigError("queue.bad_target")
        if args.batch is not None:
            found = queue.move_batch(args.batch, words[0])
            out.data([_entry_json(out, e) for e in found]) if out.as_json else out.line(
                "cli.out.batch_moved", id=args.batch, to=words[0], ids=", ".join(str(e["id"]) for e in found))
            return
        entry = queue.move(int(words[0]), words[1])
        args.to = words[1]
        out.data(_entry_json(out, entry)) if out.as_json else out.line("cli.out.moved", id=entry["id"], to=args.to)
    elif sub == "clear":
        found = queue.clear(args.project)
        if out.as_json:
            out.data([_entry_json(out, e) for e in found])
        else:
            out.line("cli.out.cleared", count=len(found), ids=", ".join(str(e["id"]) for e in found) or "-")
    else:
        if (args.entry is None) == (args.batch is None):
            raise GvigError("queue.bad_target")
        if args.batch is not None:
            found = queue.cancel_batch(args.batch)
            out.data([_entry_json(out, e) for e in found]) if out.as_json else out.line(
                "cli.out.batch_cancelled", id=args.batch, ids=", ".join(str(e["id"]) for e in found))
            return
        entry = queue.cancel(args.entry)
        if out.as_json:
            out.data(_entry_json(out, entry))
        elif entry["state"] == "running":
            out.line("cli.out.cancel_requested", id=entry["id"])
        else:
            out.line("cli.out.cancelled", id=entry["id"])


def _agent(args, sub, out: _Out) -> None:
    if sub == "todo":
        names = [args.project] if args.project else list(projects.list_projects())
        res = []
        for name in names:
            try:
                tray.refresh(name)
                found = tray.list_tasks(name, args.state)
            except GvigError as exc:  # a damaged tray of one project does not hide the others: say it and go on
                if args.project:
                    raise
                print(i18n.t("cli.out.agent_tray_failed", out.lang, project=name, reason=exc.message(out.lang)), file=sys.stderr)
                continue
            res += [dict(t, project=name) for t in found]
            if args.state == "pending" and args.by:  # only a read of the pending tasks, and only by who says so
                tray.mark_read(name, args.by)
        out.data(res)  # always JSON: an agent reads this
        return
    if sub == "ask":
        order = None
        if args.order is not None:
            profile, _, key = args.order.partition("/")
            if not profile or not key:
                raise GvigError("api.bad_param", name="--order")
            order = {"key": key, "profile": profile}
        task = tray.ask(args.project, args.type, args.question, order, lang=out.lang)
        out.data(dict(task, project=args.project))  # always JSON: an agent reads this
        return
    if (args.file is None) == (args.answer is None):
        raise GvigError("api.bad_param", name="--file/--answer")
    if args.file is not None:
        body = _read_order(args.file)
    else:
        try:
            body = json.loads(args.answer)
        except ValueError as exc:
            raise GvigError("cli.order_unreadable", path="--answer", reason=str(exc))
    project = args.project or tray.locate(args.id)
    task = tray.answer(project, args.id, body, args.by)
    if out.as_json:
        out.data(dict(task, project=project))
    else:
        out.line("cli.out.agent_answered", id=task["id"], project=project, by=args.by)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = _prescan_lang(argv)
    parser = _build(lang)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:  # argparse: usage errors exit 2, --help exits 0
        return exc.code if isinstance(exc.code, int) else 2
    lang = getattr(args, "lang", None) or lang
    out = _Out(lang, getattr(args, "json", False))
    try:
        return _run(args, out)
    except GvigError as exc:
        print(exc.message(lang), file=sys.stderr)
        for item in getattr(exc, "recovered", ()):
            print(tile.describe_recovery(item, lang), file=sys.stderr)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        if env("DEBUG") == "1":
            traceback.print_exc()
        print(i18n.t("cli.unexpected", lang, message="%s: %s" % (type(exc).__name__, exc)),
              file=sys.stderr)
    return 1

"""`gvig doctor`: what is missing for the real engine, and the command that fixes each thing (F2.5, D5, D28, D36).

`run()` returns a list of `Check`; none of them changes anything on disk or starts `sd-cli`. Statuses: ``ok``, ``warn``
(works, but look at it) and ``fail`` (the command exits 1). What the real engine needs (binary, libraries, models,
Ollama) is a ``fail`` when the configured engine is ``sdcpp`` and only a ``warn`` while it is ``fake`` (D36): a fresh
clone with nothing installed is not "broken", it is not installed yet.

Checks, in order: Python, launcher in ``PATH``, ``config.json``, configured engine, machine profile, ``sd-cli`` and the
``libggml*`` next to it (``LD_LIBRARY_PATH`` is that folder, D33), models of the catalog by id, free memory, ``ffmpeg`` and
``rsvg-convert`` (D28: checked, never installed), the fonts of ``compose.fonts`` (F2.8), data folder, flatpak, Ollama.

- **Models:** a model with no file at all is fine when it is optional (``installDefault`` is not true in the catalog) and
  a problem when it is a default one; a model with only some files is always a problem. A file that is there is checked
  by size against ``sizeMb`` (10^6 bytes, rounded: +-1 MB) and, only with ``verify=True``, by sha256.
- **Flatpak:** an editor in flatpak sets ``XDG_DATA_HOME=~/.var/app/<id>/data``, and gvig run from its terminal would use
  another data folder (and models) than from a normal one. The XDG variables are honoured, not ignored; the check warns and
  says to set ``GVIG_DATA_HOME`` / ``GVIG_CONFIG_HOME`` (which win over XDG, `paths`).
- **Fonts (F2.8):** the ``compose.fonts`` of every profile of every registered project, looked up with one
  ``fc-list --format '%{family}\\n'`` (case-insensitive, a line may list several families). Always ``warn``, never ``fail``:
  a missing font only changes how the composed text looks. A project that cannot be read is a ``warn`` too.
- **Ollama:** skipped with ``engine.ollama: ignore``; the URL is the one of `engine_sdcpp.ollama_url` (``GVIG_OLLAMA_URL``)
  or the ``ollama_url`` argument. A service that is off counts as "nothing loaded", as in the engine.
"""
from __future__ import annotations

import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from . import appinstall, brandsheet, envvars
from ._vendor.grun import doctor as grun_doctor
from ._vendor.grun import i18n as grun_i18n
from ._vendor.grun import paths as grun_paths
from . import compose as compose_mod
from . import engine, engine_sdcpp, fsutil, i18n, limits, models, paths, projects
from .errors import GvigError

OK, WARN, FAIL = "ok", "warn", "fail"
REPO = Path(__file__).resolve().parent.parent
TOOL_TIMEOUT_S = 10
HASH_CHUNK = 1 << 20
SIZE_TOLERANCE_MB = 1.0
MIN_PYTHON = (3, 10)
_STATUS_KEYS = {OK: "doctor.status.ok", WARN: "doctor.status.warn", FAIL: "doctor.status.fail"}
# tool -> (version flag, apt package, pacman package)
TOOLS = {"ffmpeg": ("-version", "ffmpeg", "ffmpeg"), "rsvg-convert": ("--version", "librsvg2-bin", "librsvg")}


@dataclass
class Check:
    id: str
    status: str
    key: str
    params: dict = field(default_factory=dict)
    fix_key: Optional[str] = None
    fix_params: dict = field(default_factory=dict)

    def message(self, lang=None) -> str:
        if self.key.startswith("doctor.") and self.params.get("grun"):  # grun's own texts, in its locales
            return grun_i18n.t(self.key, lang or i18n.default_lang(), **self.params["grun"])
        return i18n.t(self.key, lang, **self.params)

    def fix(self, lang=None) -> Optional[str]:
        return i18n.t(self.fix_key, lang, **self.fix_params) if self.fix_key else None

    def label(self, lang=None) -> str:
        return i18n.t(_STATUS_KEYS[self.status], lang)

    def as_dict(self, lang=None) -> dict:
        return {"id": self.id, "status": self.status, "message": self.message(lang), "fix": self.fix(lang)}


def failed(checks) -> bool:
    return any(c.status == FAIL for c in checks)


def _install_cmd(*flags) -> str:
    return " ".join(["bash", shlex.quote(str(REPO / "instalar.sh"))] + list(flags))


def _first_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


def tool_version(exe: str, flag: str) -> Optional[str]:
    """First line of ``<exe> <flag>``, or ``""`` when it runs but prints nothing, or ``None`` when it cannot run."""
    try:
        done = subprocess.run([exe, flag], capture_output=True, text=True, errors="replace", timeout=TOOL_TIMEOUT_S,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    return _first_line(done.stdout) or _first_line(done.stderr)


def sha256_of(path, chunk: int = HASH_CHUNK) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            digest.update(block)
    return digest.hexdigest()


def _python() -> Check:
    version = "%d.%d.%d" % sys.version_info[:3]
    if sys.version_info[:2] >= MIN_PYTHON:
        return Check("python", OK, "doctor.python.ok", {"version": version})
    return Check("python", FAIL, "doctor.python.old", {"version": version, "min": "%d.%d" % MIN_PYTHON},
                 "doctor.fix.python")


def _launcher() -> Check:
    """The `gvig` launcher. The `gimg` alias (until 1.0.0) is not checked: missing it is not an error."""
    found = shutil.which("gvig")
    if found:
        return Check("launcher", OK, "doctor.launcher.ok", {"path": found})
    folder = Path.home() / ".local" / "bin"
    if (folder / "gvig").is_file():
        return Check("launcher", WARN, "doctor.launcher.not_in_path", {"dir": str(folder)},
                     "doctor.fix.path", {"line": 'export PATH="$HOME/.local/bin:$PATH"'})
    return Check("launcher", FAIL, "doctor.launcher.missing", {"dir": str(folder)},
                 "doctor.fix.install", {"cmd": _install_cmd("--only-cli")})


def _installation() -> Check:
    """Informational: the app installed by `gvig app install`, or running from a repository. Always ok."""
    manifest = appinstall.read_manifest()
    if manifest:
        return Check("install", OK, "doctor.install.app", {"version": manifest["version"]})
    return Check("install", OK, "doctor.install.repo")


def _config() -> tuple:
    """(checks, real): `real` is True when the configured engine is ``sdcpp``."""
    out = []
    path = paths.config_dir() / "config.json"
    try:
        fsutil.read_json(path)
    except FileNotFoundError:
        out.append(Check("config", WARN, "doctor.config.missing", {"path": str(path)},
                         "doctor.fix.install", {"cmd": _install_cmd()}))
    except (OSError, ValueError) as exc:
        out.append(Check("config", FAIL, "doctor.config.unreadable", {"path": str(path), "reason": str(exc)},
                         "doctor.fix.config", {"path": str(path)}))
    else:
        out.append(Check("config", OK, "doctor.config.ok", {"path": str(path)}))
    try:
        name = engine._configured_engine()
    except GvigError as exc:
        out.append(Check("engine", FAIL, "doctor.engine.error", {"message": exc.message()},
                         "doctor.fix.config", {"path": str(path)}))
        return out, False
    if name == "sdcpp":
        out.append(Check("engine", OK, "doctor.engine.sdcpp"))
    elif name == "fake":
        out.append(Check("engine", WARN, "doctor.engine.fake", {},
                         "doctor.fix.install", {"cmd": _install_cmd()}))
    else:
        out.append(Check("engine", FAIL, "doctor.engine.unknown", {"engine": name},
                         "doctor.fix.config", {"path": str(path)}))
    return out, name == "sdcpp"


def _machine() -> tuple:
    try:
        machine = limits.load_machine()
    except GvigError as exc:
        return {}, Check("machine", FAIL, "doctor.machine.error", {"message": exc.message()}, "doctor.fix.machine")
    return machine, Check("machine", OK, "doctor.machine.ok", {"name": machine.get("name", limits.DEFAULT_PROFILE)})


def _binary(machine: dict, bad: str) -> list:
    binary = engine_sdcpp.binary_path(machine)
    fix = ("doctor.fix.install", {"cmd": _install_cmd()})
    if not binary.is_file():
        return [Check("binary", bad, "doctor.binary.missing", {"path": str(binary)}, *fix)]
    if not os.access(binary, os.X_OK):
        return [Check("binary", bad, "doctor.binary.not_executable", {"path": str(binary)},
                      "doctor.fix.chmod", {"path": shlex.quote(str(binary))})]
    out = [Check("binary", OK, "doctor.binary.ok", {"path": str(binary)})]
    libs = sorted(p.name for p in binary.parent.glob("libggml*"))
    if libs:
        out.append(Check("libs", OK, "doctor.libs.ok", {"dir": str(binary.parent), "count": len(libs)}))
    else:
        out.append(Check("libs", bad, "doctor.libs.missing", {"dir": str(binary.parent)}, *fix))
    return out


def _model(model_id: str, model: dict, machine: dict, catalog: dict, verify: bool, bad: str) -> Check:
    resolved = models.resolve(model_id, machine, catalog)
    missing = models.missing_files(resolved)
    install = ("doctor.fix.install", {"cmd": _install_cmd()})
    if len(missing) == len(models.KINDS):
        if model.get("installDefault"):
            return Check("model:" + model_id, bad, "doctor.model.absent", {"id": model_id}, *install)
        return Check("model:" + model_id, OK, "doctor.model.optional", {"id": model_id},
                     "doctor.fix.with", {"cmd": _install_cmd("--with", model_id)})
    if missing:
        names = ", ".join("%s/%s" % (k, resolved["files"][k]["name"]) for k in missing)
        flags = ("--with", model_id) if not model.get("installDefault") else ()
        return Check("model:" + model_id, FAIL, "doctor.model.partial", {"id": model_id, "files": names},
                     "doctor.fix.install", {"cmd": _install_cmd(*flags)})
    for kind in models.KINDS:
        entry = resolved["files"][kind]
        size_mb = Path(entry["path"]).stat().st_size / 1e6
        if abs(size_mb - entry["sizeMb"]) > SIZE_TOLERANCE_MB:
            return Check("model:" + model_id, FAIL, "doctor.model.size",
                         {"id": model_id, "file": entry["name"], "got": round(size_mb), "want": entry["sizeMb"]},
                         "doctor.fix.redo", {"path": shlex.quote(str(entry["path"])), "cmd": _install_cmd()})
        if verify and sha256_of(entry["path"]) != entry["sha256"]:
            return Check("model:" + model_id, FAIL, "doctor.model.sha", {"id": model_id, "file": entry["name"]},
                         "doctor.fix.redo", {"path": shlex.quote(str(entry["path"])), "cmd": _install_cmd()})
    if verify:
        return Check("model:" + model_id, OK, "doctor.model.ok_sha", {"id": model_id})
    return Check("model:" + model_id, OK, "doctor.model.ok_size", {"id": model_id})


def _models(machine: dict, verify: bool, bad: str) -> list:
    try:
        catalog = models.load_catalog()
    except GvigError as exc:
        return [Check("models", FAIL, "doctor.models.catalog", {"message": exc.message()})]
    return [_model(mid, catalog["models"][mid], machine, catalog, verify, bad) for mid in models.ids(catalog)]


def _memory(machine: dict) -> list:
    free, needed = engine_sdcpp.read_meminfo_mb(), machine.get("minFreeMemoryMb")
    if free is None or not needed:
        return []
    if free >= needed:
        return [Check("memory", OK, "doctor.memory.ok", {"free": free, "needed": needed})]
    return [Check("memory", WARN, "doctor.memory.low", {"free": free, "needed": needed}, "doctor.fix.memory")]


# A Deck (16 GB shared between CPU and GPU) froze in Tarkor with --max-vram vulkan0=6 and --offload-to-cpu. The shipped
# steam-deck profile uses vulkan0=2, so anything above 2 GB is a warning, not an error: the person may know better.
MAX_SAFE_VRAM_GB = 2
_RISKY_ARGS = ("--offload-to-cpu", "--max-vram")


def _vram_gb(value) -> Optional[float]:
    """GB in a ``maxVram`` such as ``2``, ``"vulkan0=6"`` or ``"6.5"``; ``None`` if it has no number."""
    match = re.search(r"(\d+(?:\.\d+)?)\s*$", str(value))
    return float(match.group(1)) if match else None


def _vram(machine: dict) -> list:
    """A warning for each ``maxVram`` above `MAX_SAFE_VRAM_GB` and each risky flag in a model's ``args``; else one ok."""
    eng = machine.get("engine") or {}
    found = []
    value = eng.get("maxVram")
    if value and (gb := _vram_gb(value)) is not None and gb > MAX_SAFE_VRAM_GB:
        found.append(Check("vram:engine", WARN, "doctor.vram.high",
                           {"where": "engine.maxVram", "value": value, "max": MAX_SAFE_VRAM_GB}, "doctor.fix.vram",
                           {"max": MAX_SAFE_VRAM_GB}))
    for model_id, own in sorted((eng.get("models") or {}).items()):
        args = [str(a) for a in (own or {}).get("args", [])]
        where = "engine.models.%s.args" % model_id
        for arg in args:
            if arg in _RISKY_ARGS or arg.startswith("--max-vram="):
                found.append(Check("vram:%s:%s" % (model_id, arg.split("=")[0]), WARN, "doctor.vram.offload",
                                   {"where": where, "arg": arg}, "doctor.fix.vram", {"max": MAX_SAFE_VRAM_GB}))
    return found or [Check("vram", OK, "doctor.vram.ok", {"max": MAX_SAFE_VRAM_GB})]


def _tools() -> list:
    out = []
    for name, (flag, apt, pacman) in TOOLS.items():
        found = shutil.which(name)
        version = tool_version(found, flag) if found else None
        if found and version is not None:
            out.append(Check("tool:" + name, OK, "doctor.tool.ok", {"tool": name, "version": version or "?"}))
        elif found:
            out.append(Check("tool:" + name, FAIL, "doctor.tool.broken", {"tool": name, "path": found},
                             "doctor.fix.tool", {"tool": name, "apt": apt, "pacman": pacman}))
        else:
            out.append(Check("tool:" + name, FAIL, "doctor.tool.missing", {"tool": name},
                             "doctor.fix.tool", {"tool": name, "apt": apt, "pacman": pacman}))
    return out


def _installed_families():
    """``(families, reason)``: the lower-case family names ``fc-list`` knows and ``None``; or ``None`` and why it cannot
    tell (``reason`` is ``None`` when ``fc-list`` is not in PATH, else what failed: the error, the time limit, the exit code)."""
    exe = shutil.which("fc-list")
    if exe is None:
        return None, None
    try:
        done = subprocess.run([exe, "--format", "%{family}\\n"], capture_output=True, text=True, errors="replace",
                              timeout=TOOL_TIMEOUT_S, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, "timeout after %ds" % TOOL_TIMEOUT_S
    except (OSError, subprocess.SubprocessError) as exc:
        return None, str(getattr(exc, "strerror", None) or exc)[:300]
    if done.returncode != 0:
        lines = [ln.strip() for ln in (done.stderr or "").splitlines() if ln.strip()]
        return None, (lines[-1][:300] if lines else "exit code %d" % done.returncode)
    return {name.strip().lower() for line in done.stdout.splitlines() for name in line.split(",") if name.strip()}, None


def _fonts(only: Optional[str] = None) -> list:
    """The fonts the registered projects (or just `only`) compose with, each ``ok`` or ``warn`` (never ``fail``)."""
    out, wanted = [], {}  # font -> project names
    try:
        names = [only] if only else list(projects.list_projects())
    except (GvigError, OSError, ValueError) as exc:  # the registry itself is unreadable
        return [Check("fonts", WARN, "doctor.fonts.project_error", {"project": "-", "message": str(exc)})]
    for name in names:
        try:
            config = projects.get(name)["config"]
        except GvigError as exc:
            out.append(Check("fonts:" + name, WARN, "doctor.fonts.project_error",
                             {"project": name, "message": exc.message(i18n.default_lang())}))
            continue
        for profile in config["profiles"].values():
            for font in (profile.get("compose") or {}).get("fonts", []):
                if name not in wanted.setdefault(font, []):
                    wanted[font].append(name)
    if not wanted:
        return out + [Check("fonts", OK, "doctor.fonts.none")]
    installed, reason = _installed_families()
    if installed is None and reason is not None:  # it is there but does not work: installing it again would not help
        return out + [Check("fonts", WARN, "doctor.fonts.fc_list_failed", {"reason": reason})]
    if installed is None:
        return out + [Check("fonts", WARN, "doctor.fonts.no_fc_list", {}, "doctor.fix.tool",
                            {"tool": "fc-list", "apt": "fontconfig", "pacman": "fontconfig"})]
    for font, names in sorted(wanted.items()):
        if font.lower() in installed:
            out.append(Check("font:" + font, OK, "doctor.fonts.ok", {"font": font}))
        else:
            out.append(Check("font:" + font, WARN, "doctor.fonts.missing", {"font": font, "projects": ", ".join(names)},
                             "doctor.fix.fonts"))
    return out


def _element_problem(root, profile, template_id):
    """What is wrong with the editable elements (``id="gvig-*"``) of a template, as text, or ``None``: malformed
    elements, or a ``viewBox`` that is not ``0 0 <targetWidth> <targetHeight>`` (then they cannot be edited)."""
    lang = i18n.default_lang()
    try:
        cfg = compose_mod.effective(profile.get("compose"), template_id)
        path = compose_mod._asset(cfg.get("templateRoot") or root, cfg["template"], "compose.template_missing")
        svg = compose_mod._read_svg(path)
        found = compose_mod.elements(svg)
    except GvigError as exc:
        return exc.message(lang)
    width, height = compose_mod.target_size(profile)
    if found and compose_mod.viewbox_of(svg) != (0.0, 0.0, float(width), float(height)):
        return i18n.t("doctor.templates.viewbox", lang, width=width, height=height)
    return None


def _template_files(only: Optional[str] = None) -> list:
    """The template and logo files of every ``compose`` and ``compose.templates`` entry of the registered projects (or
    just `only`): inside the project, a file, of a sane size. A problem is a ``warn`` (composing that template would fail)."""
    out = []
    try:
        names = [only] if only else list(projects.list_projects())
    except (GvigError, OSError, ValueError):
        return out  # `_fonts` already says the registry is unreadable
    for name in names:
        try:
            proj = projects.get(name)
        except GvigError:
            continue  # `_fonts` says it
        count, seen = 0, set()
        for pname in proj["config"]["profiles"]:
            profile = compose_mod.merged_profile(proj, pname)
            seen_ids = {}
            for declared in compose_mod.template_sources(proj, pname):  # an id in two sources: the first wins (F4c)
                if declared["id"] in seen_ids:
                    out.append(Check("template:%s:%s:%s:dup" % (name, pname, declared["id"]), WARN,
                                     "doctor.templates.duplicate",
                                     {"project": name, "profile": pname, "id": declared["id"],
                                      "used": seen_ids[declared["id"]], "ignored": declared["source"]}))
                seen_ids.setdefault(declared["id"], declared["source"])
            for item in compose_mod.templates_of(profile):
                count += 1
                for kind in ("template", "logo"):
                    rel = item[kind]
                    # a local template is relative to its `templateRoot`; the logo always lives in the project
                    base = (compose_mod.effective(profile["compose"], item["id"]).get("templateRoot")
                            if kind == "template" else None) or proj["root"]
                    if not rel or (pname, str(base), rel) in seen:  # a logo inherited by several templates is checked once
                        continue
                    seen.add((pname, str(base), rel))
                    try:
                        compose_mod._asset(base, rel, "compose.%s_missing" % kind)
                    except GvigError as exc:
                        out.append(Check("template:%s:%s:%s" % (name, pname, item["id"]), WARN, "doctor.templates.bad",
                                         {"project": name, "profile": pname, "id": item["id"], "path": rel,
                                          "message": exc.message(i18n.default_lang())}))
                        continue
                    if kind == "template":
                        problem = _element_problem(proj["root"], profile, item["id"])
                        if problem:
                            out.append(Check("template:%s:%s:%s:elements" % (name, pname, item["id"]), WARN,
                                             "doctor.templates.elements",
                                             {"project": name, "profile": pname, "id": item["id"], "message": problem}))
        if count and not [c for c in out if c.id.startswith("template:%s:" % name)]:
            out.append(Check("templates:" + name, OK, "doctor.templates.ok", {"project": name, "count": count}))
    return out


def _folders() -> list:
    out = []
    data = paths.data_dir()
    if not data.exists():
        out.append(Check("data", WARN, "doctor.data.missing", {"path": str(data)}, "doctor.fix.mkdir",
                         {"path": shlex.quote(str(data))}))
    elif not data.is_dir() or not os.access(data, os.W_OK | os.X_OK):
        out.append(Check("data", FAIL, "doctor.data.unwritable", {"path": str(data)}, "doctor.fix.chmod_dir",
                         {"path": shlex.quote(str(data))}))
    else:
        out.append(Check("data", OK, "doctor.data.ok", {"path": str(data)}))
    seen, exports = [], []
    for kind in (paths.DATA, paths.CONFIG):
        own, xdg, fallback = kind
        value = os.environ.get(xdg, "")
        if "/.var/app/" in value and not envvars.env(own):
            seen.append("%s=%s" % (xdg, value))
            # the folder a normal terminal uses now (the old name until it moves), so the advice never splits the data
            base = Path.home().joinpath(*fallback)
            name = paths.choose(base / paths.NAME, base / paths.OLD_NAME).name
            exports.append('export GVIG_%s="%s"' % (own, "/".join(("$HOME",) + fallback + (name,))))
    if seen:
        out.append(Check("flatpak", WARN, "doctor.flatpak.warn",
                         {"vars": ", ".join(seen), "data": str(data), "config": str(paths.config_dir())},
                         "doctor.fix.flatpak", {"lines": "; ".join(exports)}))
    out += _migration()
    return out


_MIGRATION_BUSY = {"service": "doctor.migration.busy_service", "worker": "doctor.migration.busy_worker",
                   "running": "doctor.migration.busy_running", "unknown": "doctor.migration.busy_unknown"}


def _migration() -> list:
    """The gimg -> gvig folder move (0.15.0), read only: pending, refused now and why, or a conflict; nothing when
    there is nothing to move."""
    from . import migrate
    out = []
    for item in migrate.plan():
        where = {"old": shlex.quote(item["old"]), "new": shlex.quote(item["new"])}
        cid = "migration:" + item["folder"]
        if item["state"] == "conflict":
            key = "doctor.migration.conflict_raced" if item.get("raced") else "doctor.migration.conflict"
            out.append(Check(cid, WARN, key, dict(where), "doctor.fix.migration_conflict", dict(where)))
        elif item["state"] == "unavailable":
            out.append(Check(cid, WARN, "doctor.migration.unavailable", dict(where),
                             "doctor.fix.migration_unavailable", dict(where)))
        elif item["state"] == "move" and item["busy"]:
            key = _MIGRATION_BUSY.get(item["busy"], "doctor.migration.busy_unknown")
            out.append(Check(cid, WARN, key, dict(where), "doctor.fix.migration_pending", {}))
        elif item["state"] == "move":
            out.append(Check(cid, WARN, "doctor.migration.pending", dict(where), "doctor.fix.migration_pending", {}))
    return out


def _ollama(machine: dict, bad: str, ollama_url: Optional[str]) -> Check:
    mode = (machine.get("engine") or {}).get("ollama", "abort")
    if mode == "ignore":
        return Check("ollama", OK, "doctor.ollama.ignored")
    try:
        url = ollama_url.rstrip("/") if ollama_url else engine_sdcpp.ollama_url(machine)
    except GvigError as exc:
        return Check("ollama", FAIL, "doctor.ollama.bad_url", {"message": exc.message()}, "doctor.fix.machine")
    loaded = engine_sdcpp.ollama_loaded(url)
    if not loaded:
        return Check("ollama", OK, "doctor.ollama.ok", {"url": url})
    loaded = engine.shown_models(loaded)
    names = ", ".join(loaded)
    if mode == "unload":
        return Check("ollama", WARN, "doctor.ollama.loaded_unload", {"models": names})
    return Check("ollama", bad, "doctor.ollama.loaded", {"models": names},
                 "doctor.fix.ollama", {"cmds": "; ".join("ollama stop " + n for n in loaded)})


# Codes of `grun.doctor.diagnose` (without its ``doctor.``) that are not a warning here: Ollama with models is the
# Ollama check's; the queue ones are about the queue of grun, and gvig's own is not read (see `_grun`).
_GRUN_SKIP = ("ollama_without_gpu", "queue_unreadable", "orphans", "lock_unknown")


def _plain(value) -> str:
    """A value that another program wrote (a path, an application, a pid) made printable: no escape sequences, no
    lone surrogates (non UTF-8 paths), which would fail when printing."""
    return grun_doctor._plain(value)


def _lock_blocker():
    """``(path, denied)`` of what stops `machine_lock.hold` from opening the lock, or ``None``: the lock itself, or the
    nearest folder that exists, where the missing ones and the lock would be created (a broken link needs the folder of its
    destination to exist and be writable). `denied`: no permission; else a file
    where a folder goes or the opposite. It only looks: it creates nothing and takes no lock."""
    lock = grun_paths.machine_lock_path()
    if os.path.exists(lock):
        if os.path.isdir(lock):
            return lock, False
        return None if os.access(lock, os.R_OK | os.W_OK) else (lock, True)
    if os.path.islink(lock):  # broken: opening it creates its destination, but not the folders before it
        folder = Path(os.path.realpath(lock)).parent
        if not os.path.isdir(folder):
            return lock, False
        return None if os.access(folder, os.W_OK | os.X_OK) else (folder, True)
    for folder in lock.parents:
        if os.path.lexists(folder):  # false too under a folder that cannot be entered: the loop gets to that one
            if not os.path.isdir(folder):
                return folder, False
            return None if os.access(folder, os.W_OK | os.X_OK) else (folder, True)
    return None


def _grun(bad: str) -> list:
    """The machine lock and registry through `grun.doctor.diagnose`. Its queue part does not apply (gvig's queue is
    its own: its orphans are recovered by gvig), so it is given a folder that never exists. A lock that cannot be opened
    (`_lock_blocker`) has the status `bad`: the worker generates nothing without it. Any failure of the diagnosis is a
    warning."""
    try:
        report = grun_doctor.diagnose(paths.data_dir() / ".grun-no-queue", app="gvig")
        machine = report["machine"]
        out = []
        blocker = _lock_blocker() if not machine["busy"] else None
        if blocker is not None:
            path, denied = blocker
            out.append(Check("grun:lock", bad, "doctor.grun.lock_denied" if denied else "doctor.grun.lock_kind",
                             {"path": _plain(path)}, "doctor.fix.grun_lock_denied" if denied else "doctor.fix.grun_lock_kind",
                             {"path": _plain(shlex.quote(str(path)))}))
        elif machine["busy"] is False:
            out.append(Check("grun", OK, "doctor.grun.free"))
        elif machine["busy"] and machine["holder"]:  # held without a record: the problem below says so
            holder = machine["holder"]
            out.append(Check("grun", OK, "doctor.grun.busy", {
                "app": _plain(holder.get("app") or "?"),
                "pid": _plain(holder.get("pid") if holder.get("pid") is not None else "?"),
                "entry": _plain(holder.get("entry") if holder.get("entry") is not None else "?")}))
        for item in report["problems"] + report["warnings"]:
            short = item["code"].split(".", 1)[1]
            if short in _GRUN_SKIP or (blocker is not None and short == "machine_busy_undetermined"):  # said above, with its fix
                continue
            params = {k: _plain(v) for k, v in item["params"].items()}
            if short == "bad_resources":
                out.append(Check("grun:" + item["code"], bad, "doctor.grun.bad_resources",
                                 {"path": params.get("path"), "field": params.get("field")},
                                 "doctor.fix.grun_resources", {"path": params.get("path")}))
            else:
                out.append(Check("grun:" + item["code"], WARN, item["code"], {"grun": params}))
        return out
    except Exception as exc:  # noqa: BLE001 - a failing diagnosis never breaks `doctor`
        text = exc.message() if hasattr(exc, "message") and callable(exc.message) else "%s: %s" % (type(exc).__name__, exc)
        return [Check("grun", WARN, "doctor.grun.error", {"message": _plain(text)})]


def _sheet(name: str) -> list:
    """`sheet.*` rows of one project: sheet present, valid, `extends` resolved, text contrast of the paper roles."""
    project = projects.get(name)
    rel = brandsheet.declared(project)
    lang = i18n.default_lang()
    if rel is None:
        return [Check("sheet.present", WARN, "doctor.sheet.none", {"project": name},
                      "doctor.sheet.fix_init", {"project": name})]
    try:
        sheet = brandsheet.resolve(name)
    except GvigError as exc:
        message = exc.message(lang).replace("\n", " ")
        if exc.code == "brandsheet.missing":
            return [Check("sheet.present", FAIL, "doctor.sheet.missing", {"path": rel},
                          "doctor.sheet.fix_init", {"project": name})]
        if exc.code in ("brandsheet.extends_missing", "brandsheet.extends_broken", "brandsheet.extends_cycle"):
            return [Check("sheet.present", OK, "doctor.sheet.present", {"path": rel}),
                    Check("sheet.extends", FAIL, "doctor.sheet.extends_bad", {"message": message},
                          "doctor.sheet.fix_extends")]
        return [Check("sheet.present", OK, "doctor.sheet.present", {"path": rel}),
                Check("sheet.valid", FAIL, "doctor.sheet.invalid", {"message": message}, "doctor.sheet.fix_edit",
                      {"path": rel})]
    out = [Check("sheet.present", OK, "doctor.sheet.present", {"path": rel}),
           Check("sheet.valid", OK, "doctor.sheet.valid", {"version": sheet["version"]})]
    if len(sheet["chain"]) > 1:
        out.append(Check("sheet.extends", OK, "doctor.sheet.extends_ok", {"chain": " <- ".join(sheet["chain"])}))
    paper = sheet["palette"]["paper"]["$value"]
    low = []
    ink = sheet["palette"]["ink"]["$value"]
    ratio = brandsheet.contrast(ink, paper)
    if ratio < brandsheet.TONE_THRESHOLD:
        low.append("ink %s (%.1f:1)" % (ink, ratio))
    # the accent is the vivid one by design: what must read as text is its computed deep tone (accent_tones)
    accent = sheet["palette"]["accent"]["$value"]
    try:
        brandsheet.accent_tones(accent, paper)
    except GvigError as exc:
        if exc.code != "brandsheet.no_tone":
            raise
        low.append("accent %s (%.1f:1)" % (accent, brandsheet.contrast(accent, paper)))
    if low:
        out.append(Check("sheet.contrast", WARN, "doctor.sheet.contrast_low",
                         {"roles": ", ".join(low), "min": brandsheet.TONE_THRESHOLD, "paper": paper},
                         "doctor.sheet.fix_edit", {"path": rel}))
    else:
        out.append(Check("sheet.contrast", OK, "doctor.sheet.contrast_ok", {"min": brandsheet.TONE_THRESHOLD}))
    out += _sheet_markdown(project, name, rel)
    return out


def _sheet_markdown(project: dict, name: str, declared_rel: str) -> list:
    """`sheet.markdown`: the generated block of the declared `brand.sheetMarkdown` equals `brandsheet.markdown` (es or en)."""
    md_rel = project["config"].get("brand", {}).get("sheetMarkdown")
    if md_rel is None:
        return []
    try:
        md_abs = paths.inside(project["root"], md_rel)  # `brand md --write` resolves against the current directory
    except GvigError as exc:
        return [Check("sheet.markdown", FAIL, "doctor.sheet.md_unreadable",
                      {"path": md_rel, "reason": exc.message(i18n.default_lang()).replace("\n", " ")},
                      "doctor.sheet.fix_md_edit", {"path": md_rel})]
    fix = ("doctor.sheet.fix_md", {"project": name, "path": shlex.quote(str(md_abs))})
    try:
        text = md_abs.read_text(encoding="utf-8")
        block = brandsheet.extract_block(text, md_rel)
    except GvigError as exc:
        reason = exc.message(i18n.default_lang()).replace("\n", " ")
        if exc.code == "brandsheet.markdown_markers":  # `--write` would fail the same way: edit the markers by hand
            return [Check("sheet.markdown", FAIL, "doctor.sheet.md_markers", {"path": md_rel, "reason": reason},
                          "doctor.sheet.fix_md_edit", {"path": md_rel})]
        return [Check("sheet.markdown", FAIL, "doctor.sheet.md_unreadable", {"path": md_rel, "reason": reason}, *fix)]
    except (OSError, UnicodeDecodeError) as exc:
        return [Check("sheet.markdown", FAIL, "doctor.sheet.md_unreadable", {"path": md_rel, "reason": str(exc)}, *fix)]
    if block is None:
        return [Check("sheet.markdown", FAIL, "doctor.sheet.md_nomarkers", {"path": md_rel}, *fix)]
    try:
        generated = [brandsheet.markdown(name, lang) for lang in ("es", "en")]
    except GvigError as exc:
        return [Check("sheet.markdown", FAIL, "doctor.sheet.md_cannot_generate",
                      {"path": md_rel, "reason": exc.message(i18n.default_lang()).replace("\n", " ")},
                      "doctor.sheet.fix_edit", {"path": declared_rel})]
    if block in generated:
        return [Check("sheet.markdown", OK, "doctor.sheet.md_ok", {"path": md_rel})]
    return [Check("sheet.markdown", FAIL, "doctor.sheet.md_differs", {"path": md_rel}, *fix)]


def run_project(name: str) -> list:
    """The checks that concern one registered project (F4d, ``GET /api/projects/{p}/check``): its fonts, its template
    and logo files and their editable elements. The same functions as `run`, limited to `name`."""
    return _fonts(name) + _template_files(name) + _sheet(name)


def run(verify: bool = False, ollama_url: Optional[str] = None) -> list:
    """All the checks, in display order. `verify` sums the sha256 of every installed model file (slow: GBs)."""
    checks = [_python(), _launcher(), _installation()]
    config_checks, real = _config()
    bad = FAIL if real else WARN
    machine, machine_check = _machine()
    checks += config_checks + [machine_check]
    checks += _binary(machine, bad)
    checks += _models(machine, verify, bad)
    checks += _memory(machine)
    checks += _vram(machine)
    checks += _tools()
    checks += _fonts()
    checks += _template_files()
    checks += _folders()
    checks.append(_ollama(machine, bad, ollama_url))
    checks += _grun(bad)
    return checks

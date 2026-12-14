"""Install, update and remove the app itself (0.12.0 step 1).

Layout: ``<data>/app/<version>/`` (the release tar.gz without its top folder), ``<data>/app/current`` (a link to the
active version, switched atomically), ``<data>/install.json`` (the manifest), plus the launcher ``~/.local/bin/gimg``,
a ``.desktop`` entry and an icon in the user folders. The user folders do not come from ``gimg.paths``: every
function takes ``home`` so tests never touch the real one. The network is injectable (``fetch(url) -> bytes``)."""
from __future__ import annotations

import datetime
import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import tarfile
import urllib.error
import urllib.request
from pathlib import Path

from . import fsutil, paths
from .errors import GimgError

REPO_SLUG = "Zeldris/galivelop-image-generator"
API_LATEST = "https://api.github.com/repos/%s/releases/latest" % REPO_SLUG
API_TAG = "https://api.github.com/repos/%s/releases/tags/v%%s" % REPO_SLUG
PREFIX = "galivelop-image-generator"
SUMS_NAME = "SHA256SUMS"
APP_ID = "galivelop-image-generator"
TIMEOUT = 30
MAX_DOWNLOAD = 1 << 30
_VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.]+)?$")
LAUNCHER_MARK = "# gimg-app-install"
DESKTOP_MARK = "X-Gimg-App-Install=true"


def fetch_url(url: str) -> bytes:
    """Default network: urllib with a timeout and a generic User-Agent. Raises GimgError app.no_network."""
    request = urllib.request.Request(url, headers={"User-Agent": "gimg"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            data = response.read(MAX_DOWNLOAD + 1)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise GimgError("app.no_network", url=url, reason=str(exc))
    if len(data) > MAX_DOWNLOAD:
        raise GimgError("app.no_network", url=url, reason="too large")
    return data


# ---- folders ---------------------------------------------------------------------------------------------------

def _home(home) -> Path:
    return Path(home) if home is not None else Path.home()


def _user_data(home) -> Path:
    if home is None:
        base = os.environ.get("XDG_DATA_HOME")
        if base and os.path.isabs(base):
            return Path(base)
    return _home(home) / ".local" / "share"


def app_dir() -> Path:
    return paths.data_dir() / "app"


def manifest_path() -> Path:
    return paths.data_dir() / "install.json"


def launcher_path(home=None) -> Path:
    return _home(home) / ".local" / "bin" / "gimg"


def desktop_path(home=None) -> Path:
    return _user_data(home) / "applications" / (APP_ID + ".desktop")


def icon_path(home=None) -> Path:
    return _user_data(home) / "icons" / "hicolor" / "scalable" / "apps" / (APP_ID + ".svg")


def _check_version(version) -> str:
    if not isinstance(version, str) or not _VERSION.match(version):
        raise GimgError("app.bad_version", version=str(version))
    return version


# ---- texts we write --------------------------------------------------------------------------------------------

def launcher_text(current: Path) -> str:
    quoted = str(current).replace("'", "'\\''")
    return ("#!/bin/sh\n%s: escrito por `gimg app install`. Written by `gimg app install`.\n"
            "PYTHONPATH='%s'\"${PYTHONPATH:+:$PYTHONPATH}\" exec python3 -m gimg \"$@\"\n") % (LAUNCHER_MARK, quoted)


def _exec_quote(path: str) -> str:
    if any(c in path for c in ' \t"\'\\$`'):
        return '"%s"' % re.sub(r'(["`$\\])', r"\\\1", path)
    return path


def desktop_text(launcher: Path, with_icon: bool) -> str:
    lines = ["[Desktop Entry]", "Type=Application", "Name=Galivelop Image Generator",
             "Comment=Local image generator", "Exec=%s ui" % _exec_quote(str(launcher))]
    if with_icon:
        lines.append("Icon=" + APP_ID)
    lines += ["Terminal=false", "Categories=Graphics;", DESKTOP_MARK]
    return "\n".join(lines) + "\n"


def _read_text(path: Path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None


def _launcher_is_ours(path: Path, current: Path) -> bool:
    text = _read_text(path)
    return text is not None and LAUNCHER_MARK in text and str(current).replace("'", "'\\''") in text


def _desktop_is_ours(path: Path) -> bool:
    text = _read_text(path)
    return text is not None and DESKTOP_MARK in text


# ---- release and download --------------------------------------------------------------------------------------

def release_info(version=None, fetch=None) -> dict:
    """The published release (`version` None = latest): ``{"version", "tag", "assets": {name: url}}``."""
    fetch = fetch or fetch_url
    url = API_LATEST if version is None else API_TAG % _check_version(version)
    raw = fetch(url)
    try:
        doc = json.loads(raw.decode("utf-8"))
        tag = doc["tag_name"]
        assets = {a["name"]: a["browser_download_url"] for a in doc.get("assets", [])}
        if not isinstance(tag, str):
            raise TypeError(tag)
    except (ValueError, KeyError, TypeError, AttributeError):
        raise GimgError("app.bad_release", url=url)
    ver = tag[1:] if tag.startswith("v") else tag
    if not _VERSION.match(ver):
        raise GimgError("app.bad_release", url=url)
    return {"version": ver, "tag": tag, "assets": assets}


def parse_sums(text: str) -> dict:
    sums = {}
    for line in text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            sums[parts[1].lstrip("*").strip()] = parts[0].lower()
    return sums


def download_release(info: dict, fetch=None) -> bytes:
    """The tar.gz of `info`, checked against SHA256SUMS before anyone opens it."""
    fetch = fetch or fetch_url
    name = "%s-%s.tar.gz" % (PREFIX, info["tag"])
    for needed in (name, SUMS_NAME):
        if needed not in info["assets"]:
            raise GimgError("app.asset_missing", name=needed, version=info["version"])
    sums = parse_sums(fetch(info["assets"][SUMS_NAME]).decode("utf-8", "replace"))
    if name not in sums:
        raise GimgError("app.sha_missing", name=name)
    data = fetch(info["assets"][name])
    if hashlib.sha256(data).hexdigest() != sums[name]:
        raise GimgError("app.sha_mismatch", name=name)
    return data


# ---- safe extraction -------------------------------------------------------------------------------------------

def extract(data: bytes, dest: Path) -> None:
    """Extract the release tar.gz into `dest` without its top folder. Only files, folders and links that stay inside;
    any other member (absolute path, ``..``, hard link, device...) rejects the whole archive."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            for member in tar:
                _extract_member(tar, member, root)
    except (tarfile.TarError, EOFError, OSError) as exc:
        raise GimgError("app.bad_archive", reason=str(exc))


def _unsafe(member) -> GimgError:
    return GimgError("app.unsafe_archive", member=member.name[:120])


def _extract_member(tar, member, root: Path) -> None:
    name = member.name
    if "\x00" in name or "\\" in name or name.startswith("/") or ".." in name.split("/"):
        raise _unsafe(member)
    parts = [p for p in name.split("/") if p not in ("", ".")]
    if not parts:
        return
    if len(parts) == 1:
        if not member.isdir():
            raise _unsafe(member)  # a loose file beside the top folder
        return
    rel = "/".join(parts[1:])
    parent_rel, base = posixpath.split(rel)
    try:
        parent = paths.inside(root, parent_rel) if parent_rel else root
    except GimgError:
        raise _unsafe(member)
    target = parent / base
    if member.isdir():
        try:
            paths.inside(root, rel).mkdir(parents=True, exist_ok=True)
        except GimgError:
            raise _unsafe(member)
        return
    parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(target) and not target.is_dir():
        os.unlink(target)
    if member.isreg():
        src = tar.extractfile(member)
        with open(target, "wb") as out:
            shutil.copyfileobj(src, out)
        os.chmod(target, 0o755 if member.mode & 0o111 else 0o644)
    elif member.issym():
        link = member.linkname
        if not link or link.startswith("/") or "\x00" in link or "\\" in link:
            raise _unsafe(member)
        resolved = posixpath.normpath(posixpath.join(parent_rel, link))
        if resolved == ".." or resolved.startswith("../") or resolved.startswith("/"):
            raise _unsafe(member)
        os.symlink(link, target)
    else:
        raise _unsafe(member)


# ---- manifest and status ---------------------------------------------------------------------------------------

def read_manifest():
    """The manifest dict, or None if there is none (or it is unreadable)."""
    try:
        doc = fsutil.read_json(manifest_path(), None)
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) and isinstance(doc.get("version"), str) else None


def status(fetch=None) -> dict:
    """``{installed, version, installedAt, published, upToDate}``; without network `published` and `upToDate` are None."""
    manifest = read_manifest()
    installed_version = manifest["version"] if manifest else None
    published = None
    try:
        published = release_info(None, fetch)["version"]
    except GimgError as exc:
        if exc.code not in ("app.no_network", "app.bad_release"):
            raise
    return {"installed": manifest is not None, "version": installed_version,
            "installedAt": manifest.get("installedAt") if manifest else None, "published": published,
            "upToDate": (installed_version == published) if (manifest and published) else None}


# ---- install / update / uninstall -----------------------------------------------------------------------------

def _switch_current(app: Path, version: str) -> None:
    """Point ``current`` at `version` atomically (temporary link + os.replace)."""
    tmp = app / (".current.%d.tmp" % os.getpid())
    if os.path.lexists(tmp):
        os.unlink(tmp)
    os.symlink(version, tmp)
    try:
        os.replace(tmp, app / "current")
    except BaseException:
        if os.path.lexists(tmp):
            os.unlink(tmp)
        raise


def _current_version(app: Path):
    try:
        return os.readlink(app / "current")
    except OSError:
        return None


def _write_executable(path: Path, text: str) -> None:
    fsutil.write_bytes_atomic(path, text.encode("utf-8"))
    os.chmod(path, 0o755)


def install(version=None, fetch=None, home=None) -> dict:
    """Download, verify and extract a release (latest by default), then make it current and write the launcher,
    the ``.desktop`` entry, the icon and the manifest. Nothing changes if any step before the switch fails.
    Returns the manifest (plus ``launcherSkipped`` when a launcher that is not ours was in the way)."""
    info = release_info(version, fetch)
    data = download_release(info, fetch)
    ver = info["version"]
    app = app_dir()
    app.mkdir(parents=True, exist_ok=True)
    with fsutil.lock(manifest_path()):
        stage = app / (".stage.%s.%d" % (ver, os.getpid()))
        shutil.rmtree(stage, ignore_errors=True)
        try:
            extract(data, stage)
            if not (stage / "gimg" / "__main__.py").is_file():
                raise GimgError("app.bad_archive", reason="gimg/__main__.py")
            previous = _current_version(app)
            final = app / ver
            if final.exists() or final.is_symlink():
                if previous == ver:
                    # reinstalling the active version: keep the live folder until the new one is ready
                    old = app / (".old.%s.%d" % (ver, os.getpid()))
                    os.rename(final, old)
                    os.rename(stage, final)
                    shutil.rmtree(old, ignore_errors=True)
                else:
                    shutil.rmtree(final)
                    os.rename(stage, final)
            else:
                os.rename(stage, final)
        finally:
            shutil.rmtree(stage, ignore_errors=True)
        _switch_current(app, ver)
        manifest = _write_user_files(app, ver, home)
        _prune(app, keep={ver, previous})
    return manifest


def _write_user_files(app: Path, ver: str, home) -> dict:
    current = app / "current"
    launcher, desktop, icon = launcher_path(home), desktop_path(home), icon_path(home)
    skipped = False
    if launcher.exists() and not _launcher_is_ours(launcher, current):
        skipped = True
    else:
        _write_executable(launcher, launcher_text(current))
    svg = app / ver / "docs" / "icono.svg"
    has_icon = svg.is_file()
    if has_icon:
        fsutil.write_bytes_atomic(icon, svg.read_bytes())
    if desktop.exists() and not _desktop_is_ours(desktop):
        desktop_written = False
    else:
        fsutil.write_bytes_atomic(desktop, desktop_text(launcher, has_icon).encode("utf-8"))
        desktop_written = True
    manifest = {"version": ver, "installedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "app": str(app), "launcher": None if skipped else str(launcher),
                "desktop": str(desktop) if desktop_written else None, "icon": str(icon) if has_icon else None}
    fsutil.write_json(manifest_path(), manifest)
    if skipped:
        manifest = dict(manifest, launcherSkipped=True)
    return manifest


def _prune(app: Path, keep: set) -> None:
    """Keep the active version and the one before it; drop every other version folder and stale temp ones."""
    for entry in app.iterdir():
        if entry.name == "current" or entry.name in keep:
            continue
        if entry.name.startswith("."):
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry, ignore_errors=True)
            continue
        if entry.is_dir() and not entry.is_symlink() and _VERSION.match(entry.name):
            shutil.rmtree(entry, ignore_errors=True)


def update(fetch=None, home=None) -> dict:
    """Install the published release unless it is already the installed one.
    Returns ``{"updated": bool, "version": ..., "previous": ...}``."""
    manifest = read_manifest()
    info = release_info(None, fetch)
    if manifest and manifest["version"] == info["version"]:
        return {"updated": False, "version": info["version"], "previous": None}
    result = install(info["version"], fetch, home)
    return {"updated": True, "version": result["version"], "previous": manifest["version"] if manifest else None}


def _safe_rmtree(path: Path, home) -> None:
    resolved = path.resolve()
    if resolved == Path(resolved.anchor) or resolved == _home(home).resolve():
        raise GimgError("app.unsafe_purge", path=str(path))
    shutil.rmtree(path, ignore_errors=False)


def uninstall(purge=False, confirm=False, home=None) -> dict:
    """Remove the app, launcher, ``.desktop``, icon and manifest. Data, projects, configuration and models stay
    unless ``purge=True`` and ``confirm=True``. A launcher or ``.desktop`` that gimg did not write is left alone.
    Returns ``{"removed": [...], "kept": [...]}``."""
    if purge and not confirm:
        raise GimgError("app.purge_unconfirmed")
    removed, kept = [], []
    app = app_dir()
    manifest = read_manifest() or {}
    launcher, desktop, icon = launcher_path(home), desktop_path(home), icon_path(home)
    if launcher.exists() or launcher.is_symlink():
        if _launcher_is_ours(launcher, app / "current"):
            launcher.unlink()
            removed.append(str(launcher))
        else:
            kept.append(str(launcher))
    if desktop.exists() or desktop.is_symlink():
        if _desktop_is_ours(desktop):
            desktop.unlink()
            removed.append(str(desktop))
        else:
            kept.append(str(desktop))
    if manifest.get("icon") == str(icon) and (icon.exists() or icon.is_symlink()):
        icon.unlink()
        removed.append(str(icon))
    if app.exists() or app.is_symlink():
        shutil.rmtree(app)
        removed.append(str(app))
    if manifest_path().exists():
        manifest_path().unlink()
        removed.append(str(manifest_path()))
    lock_file = manifest_path().with_name("install.json.lock")
    if lock_file.exists():
        lock_file.unlink()
    if purge:
        for folder in (paths.models_dir(), paths.data_dir(), paths.config_dir()):
            if folder.exists():
                _safe_rmtree(folder, home)
                removed.append(str(folder))
    return {"removed": removed, "kept": kept}

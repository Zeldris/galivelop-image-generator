"""Install, update and remove the app itself (0.12.0 step 1).

Layout: ``<data>/app/<version>/`` (the release tar.gz without its top folder), ``<data>/app/current`` (a link to the
active version, switched atomically), ``<data>/install.json`` (the manifest), plus the launcher ``~/.local/bin/gvig``,
the alias ``~/.local/bin/gimg`` (until 1.0.0: it runs the bridge package ``gimg``, which warns and runs ``gvig``),
a ``.desktop`` entry and an icon in the user folders. The user folders do not come from ``gvig.paths``: every
function takes ``home`` so tests never touch the real one. The network is injectable: ``fetch(url)`` returns the bytes,
``fetch(url, out)`` writes them into the binary file `out` (the release archive goes to a temporary file, not memory).

A reinstall of the active version never moves the live folder: it goes to ``<version>~<n>`` and ``current`` switches to
it; old folders are pruned only after the switch, and never one a running service may use."""
from __future__ import annotations

import contextlib
import datetime
import gzip
import hashlib
import http.client
import io
import json
import os
import posixpath
import re
import shutil
import stat
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

from . import fsutil, paths
from .errors import GvigError

REPO_SLUG = "Zeldris/galivelop-image-generator"
API_LATEST = "https://api.github.com/repos/%s/releases/latest" % REPO_SLUG
API_TAG = "https://api.github.com/repos/%s/releases/tags/v%%s" % REPO_SLUG
PREFIX = "galivelop-image-generator"
SUMS_NAME = "SHA256SUMS"
APP_ID = "galivelop-image-generator"
TIMEOUT = 30  # seconds per network operation
DEADLINE = 900  # seconds for a whole download
MAX_SMALL = 4 << 20  # the API answer and SHA256SUMS, read into memory
MAX_DOWNLOAD = 512 << 20  # the release archive, written to a temporary file
MAX_EXTRACTED = 512 << 20  # sum of the archive members' sizes
MAX_MEMBERS = 20000
_HOSTS = ("github.com", "api.github.com")
_HOST_SUFFIX = ".githubusercontent.com"
_VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.]+)?$")
LAUNCHER_MARK = "# gvig-app-install"
INSTALAR_MARK = "Escrito por instalar.sh (gvig)"
DESKTOP_MARK = "X-Gvig-App-Install=true"
# The marks before 0.15.0, when the tool was `gimg`: what they marked is still ours (until 1.0.0).
OLD_LAUNCHER_MARK = "# gimg-app-install"
OLD_INSTALAR_MARK = "Escrito por instalar.sh (gimg)"
OLD_DESKTOP_MARK = "X-Gimg-App-Install=true"
# `python3 -c BOOT gvig ARGS` runs `python3 -m gvig ARGS` without the current folder in sys.path (`-m` puts it first,
# so a `gvig/` or `json.py` there would run). It also resolves the links in sys.path and in PYTHONPATH (inherited by
# the worker a server starts): `<data>/app/current` is a link, and after `gvig app update` switches it a running
# process must keep importing its lazy modules from the folder it started from, not from the new version.
# `k,=dict(PYTHONPATH=0)` names the variable without quotes. No quotes, `$`, `\\` or `%`: the same text is safe in sh
# and in Exec=.
BOOT = ("import sys,os;r=os.path.realpath;sys.path[:]=[r(p) for p in sys.path if p and p!=os.curdir];"
        "e=os.environ;k,=dict(PYTHONPATH=0);"
        "k in e and e.update({k:os.pathsep.join(r(p) for p in e[k].split(os.pathsep) if p)});"
        "import runpy;runpy.run_module(sys.argv.pop(1),run_name=__name__,alter_sys=True)")
CONFIG_MARKS = ("config.json", "projects.json")


def check_url(url) -> str:
    """`url` if it is https on GitHub (the API, github.com or *.githubusercontent.com); else ``app.bad_url``."""
    try:
        parts = urllib.parse.urlsplit(url) if isinstance(url, str) else None
        host = (parts.hostname or "").lower() if parts else ""
        port = parts.port if parts else None
    except ValueError:
        parts, host, port = None, "", None
    if (parts is None or parts.scheme != "https" or port not in (None, 443) or parts.username or parts.password
            or not (host in _HOSTS or host.endswith(_HOST_SUFFIX))):
        raise GvigError("app.bad_url", url=str(url)[:200])
    return url


class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Follows a redirect only to another allowed URL (`check_url`)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _open(request):
    return urllib.request.build_opener(_CheckedRedirect).open(request, timeout=TIMEOUT)


def fetch_url(url: str, out=None):
    """Default network: urllib with a timeout per operation, a deadline for the whole download, a size cap and a
    generic User-Agent; only `check_url` URLs, redirects included. Returns the bytes, or with `out` writes them there
    and returns how many. Raises GvigError app.bad_url, app.too_large or app.no_network."""
    check_url(url)
    limit = MAX_SMALL if out is None else MAX_DOWNLOAD
    deadline = time.monotonic() + DEADLINE
    request = urllib.request.Request(url, headers={"User-Agent": "gvig"})
    chunks, total = [], 0
    try:
        with _open(request) as response:
            read = getattr(response, "read1", response.read)
            while True:
                if time.monotonic() > deadline:
                    raise GvigError("app.no_network", url=url, reason="took longer than %d s" % DEADLINE)
                chunk = read(1 << 16)
                if not chunk:
                    break
                total += len(chunk)
                if total > limit:
                    raise GvigError("app.too_large", url=url, limit=limit >> 20)
                if out is None:
                    chunks.append(chunk)
                else:
                    out.write(chunk)
    except urllib.error.HTTPError as exc:
        if urllib.parse.urlsplit(url).hostname == "api.github.com":  # only the release query: an asset 404/403 is a plain failure
            if exc.code == 404:
                raise GvigError("app.release_not_found", url=url)
            if exc.code in (403, 429):  # GitHub answers a spent rate limit with either
                raise GvigError("app.rate_limited", url=url)
        raise GvigError("app.no_network", url=url, reason=str(exc))
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:
        raise GvigError("app.no_network", url=url, reason=str(exc))
    return b"".join(chunks) if out is None else total


class _CappedWriter:
    """Writes into `out` and raises ``app.too_large`` past `limit` bytes, whatever `fetch` does."""

    def __init__(self, out, limit: int, url: str):
        self.out, self.limit, self.url, self.size = out, limit, url, 0

    def write(self, data) -> int:
        self.size += len(data)
        if self.size > self.limit:
            raise GvigError("app.too_large", url=self.url, limit=self.limit >> 20)
        return self.out.write(data)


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
    return _home(home) / ".local" / "bin" / "gvig"


def alias_launcher_path(home=None) -> Path:
    """The old name, written while the release brings the bridge package (0.15.0 until 1.0.0)."""
    return _home(home) / ".local" / "bin" / "gimg"


def desktop_path(home=None) -> Path:
    return _user_data(home) / "applications" / (APP_ID + ".desktop")


def icon_path(home=None) -> Path:
    return _user_data(home) / "icons" / "hicolor" / "scalable" / "apps" / (APP_ID + ".svg")


def _check_version(version) -> str:
    if not isinstance(version, str) or not _VERSION.match(version):
        raise GvigError("app.bad_version", version=str(version))
    return version


# ---- texts we write --------------------------------------------------------------------------------------------

def launcher_text(current: Path, module: str = "gvig") -> str:
    """The launcher running `module` (``gvig``; ``gimg`` for the alias, or a release from before 0.15.0) on `current`."""
    quoted = str(current).replace("'", "'\\''")
    if module == "gvig":  # after `install.sh --version 0.14.0` the link points to a tree without `gvig/`: run `gimg`
        pick = "m=gvig; [ -f '%s/gvig/__main__.py' ] || m=gimg\n" % quoted
        name = '"$m"'
    else:
        pick, name = "", module
    return ("#!/bin/sh\n%s: escrito por `gvig app install`. Written by `gvig app install`.\n%s"
            "PYTHONPATH='%s'\"${PYTHONPATH:+:$PYTHONPATH}\" exec python3 -c '%s' %s \"$@\"\n") % (LAUNCHER_MARK, pick, quoted, BOOT, name)


def _exec_quote(path: str) -> str:
    """One Exec= argument as the Desktop Entry specification wants: ``%`` doubled, reserved characters inside double
    quotes, ``"`` `` ` `` ``$`` and ``\\`` escaped, and every backslash doubled again by the string level."""
    if "\n" in path:
        raise GvigError("app.bad_path", path=path[:120])
    path = path.replace("%", "%%")
    if any(c in path for c in ' \t"\'\\$`;&|<>~*?#()'):
        return '"%s"' % re.sub(r'(["`$\\])', r"\\\1", path).replace("\\", "\\\\")
    return path


def desktop_exec(launcher: Path, current=None, module: str = "gvig") -> str:
    """The Exec= value: the launcher, or (`current` given: the launcher is not ours) Python on `current` directly."""
    if current is None:
        return "%s ui" % _exec_quote(str(launcher))
    return "env %s python3 -c %s %s ui" % (_exec_quote("PYTHONPATH=" + str(current)), _exec_quote(BOOT), module)


def desktop_text(launcher: Path, with_icon: bool, current=None, module: str = "gvig") -> str:
    lines = ["[Desktop Entry]", "Type=Application", "Name=Galivelop Image Generator",
             "Comment=Local image generator", "Exec=" + desktop_exec(launcher, current, module)]
    if with_icon:
        lines.append("Icon=" + APP_ID)
    lines += ["Terminal=false", "Categories=Graphics;", DESKTOP_MARK]
    return "\n".join(lines) + "\n"


def _read_text(path: Path):
    try:
        if not stat.S_ISREG(os.stat(path).st_mode):  # a FIFO would block the read for ever
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, ValueError):
        return None


_LAUNCHER_PATH = re.compile(r"PYTHONPATH='((?:[^']|'\\'')*)'")


def _names_current(text: str, current: Path) -> bool:
    """Does the launcher `text` run `current`? Also when it names it through a folder that has since become a link
    to the data folder (0.15.0 moves ``share/gimg`` to ``share/gvig`` and leaves a link)."""
    if str(current).replace("'", "'\\''") in text:
        return True
    match = _LAUNCHER_PATH.search(text)
    if not match:
        return False
    named = match.group(1).replace("'\\''", "'")
    return (os.path.basename(named) == current.name
            and os.path.realpath(os.path.dirname(named)) == os.path.realpath(current.parent))


def _launcher_is_ours(path: Path, current: Path, adopt_clone: bool = True) -> bool:
    """`adopt_clone`: a launcher written by instalar.sh counts as ours (an explicit install replaces it, so `gvig` runs
    the app); the implicit refresh passes False and leaves it alone."""
    text = _read_text(path)
    if text is None:
        return False
    if adopt_clone and (INSTALAR_MARK in text or OLD_INSTALAR_MARK in text):
        return True
    return (LAUNCHER_MARK in text or OLD_LAUNCHER_MARK in text) and _names_current(text, current)


def _desktop_is_ours(path: Path) -> bool:
    text = _read_text(path)
    return text is not None and (DESKTOP_MARK in text or OLD_DESKTOP_MARK in text)


def _tree_module(root: Path):
    """The package a release tree runs: ``gvig``, or ``gimg`` for a release from before 0.15.0; None if neither."""
    for module in ("gvig", "gimg"):
        if (root / module / "__main__.py").is_file():
            return module
    return None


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
        raise GvigError("app.bad_release", url=url)
    for asset_url in assets.values():
        check_url(asset_url)
    ver = tag[1:] if tag.startswith("v") else tag
    if not _VERSION.match(ver):
        raise GvigError("app.bad_release", url=url)
    if version is not None and ver != version:
        raise GvigError("app.bad_release", url=url)
    return {"version": ver, "tag": tag, "assets": assets}


def parse_sums(text: str) -> dict:
    sums = {}
    for line in text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            sums[parts[1].lstrip("*").strip()] = parts[0].lower()
    return sums


def download_release(info: dict, out, fetch=None) -> None:
    """Write the tar.gz of `info` into the binary file `out` (at most MAX_DOWNLOAD bytes), checked against SHA256SUMS
    before anyone opens it; `out` is left at its start."""
    fetch = fetch or fetch_url
    name = "%s-%s.tar.gz" % (PREFIX, info["tag"])
    for needed in (name, SUMS_NAME):
        if needed not in info["assets"]:
            raise GvigError("app.asset_missing", name=needed, version=info["version"])
    sums = parse_sums(fetch(check_url(info["assets"][SUMS_NAME])).decode("utf-8", "replace"))
    if name not in sums:
        raise GvigError("app.sha_missing", name=name)
    url = check_url(info["assets"][name])
    fetch(url, _CappedWriter(out, MAX_DOWNLOAD, url))
    out.flush()
    out.seek(0)
    digest = hashlib.sha256()
    for chunk in iter(lambda: out.read(1 << 20), b""):
        digest.update(chunk)
    if digest.hexdigest() != sums[name]:
        raise GvigError("app.sha_mismatch", name=name)
    out.seek(0)


# ---- safe extraction -------------------------------------------------------------------------------------------

def extract(source, dest: Path) -> None:
    """Extract the release tar.gz (`source`: a binary file or bytes) into `dest` without its top folder. Only regular
    files and folders: any other member (absolute path, ``..``, a link, a device...) rejects the whole archive, and so
    do more than MAX_MEMBERS members or more than MAX_EXTRACTED bytes, checked before anything is written."""
    if isinstance(source, (bytes, bytearray)):
        source = io.BytesIO(source)
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    root = dest.resolve()
    try:
        with tarfile.open(fileobj=source, mode="r:gz") as tar:
            members, total = [], 0
            for member in tar:
                members.append(member)
                total += max(member.size, 0)
                if len(members) > MAX_MEMBERS or total > MAX_EXTRACTED:
                    raise GvigError("app.archive_too_large", limit=MAX_EXTRACTED >> 20, members=MAX_MEMBERS)
            for member in members:
                _extract_member(tar, member, root)
    except (tarfile.TarError, EOFError, gzip.BadGzipFile, zlib.error) as exc:
        raise GvigError("app.bad_archive", reason=str(exc))
    except OSError as exc:  # a full disk or a permission is not a corrupt archive
        raise GvigError("app.write_failed", path=str(exc.filename or dest), reason=exc.strerror or str(exc))


def _unsafe(member) -> GvigError:
    return GvigError("app.unsafe_archive", member=member.name[:120])


def _extract_member(tar, member, root: Path) -> None:
    name = member.name
    if "\x00" in name or "\\" in name or name.startswith("/") or ".." in name.split("/"):
        raise _unsafe(member)
    if not (member.isdir() or member.isreg()):
        raise _unsafe(member)  # links included: the app is pure Python and a chain of them can point anywhere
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
    except GvigError:
        raise _unsafe(member)
    target = parent / base
    if member.isdir():
        try:
            paths.inside(root, rel).mkdir(parents=True, exist_ok=True)
        except GvigError:
            raise _unsafe(member)
        return
    parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(target) and not target.is_dir():
        os.unlink(target)
    src = tar.extractfile(member)
    with open(target, "wb") as out:
        shutil.copyfileobj(src, out)
    os.chmod(target, 0o755 if member.mode & 0o111 else 0o644)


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
    except GvigError as exc:
        if exc.code not in ("app.no_network", "app.bad_release", "app.release_not_found", "app.rate_limited"):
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


def _current_folder(app: Path):
    """The folder name ``current`` points to, or None."""
    try:
        return os.readlink(app / "current")
    except OSError:
        return None


def _folder_version(name):
    """The version of a version folder name (``<version>`` or ``<version>~<n>``), or None for any other name."""
    if not isinstance(name, str):
        return None
    base, sep, n = name.partition("~")
    if not _VERSION.match(base) or (sep and not n.isdigit()):
        return None
    return base


def _free_folder(app: Path, ver: str) -> str:
    """``<ver>``, or ``<ver>~<n>`` when that name is taken (the live folder of a reinstall is never moved)."""
    name, n = ver, 0
    while os.path.lexists(app / name):
        n += 1
        name = "%s~%d" % (ver, n)
    return name


def versions_in_use():
    """Versions a running ``gvig serve`` may be using: a set (empty: nothing runs), or None when a worker is (or may
    be) alive or the service does not say its version, so any version may be in use."""
    from . import queue, service
    # `held` and `read_state` turn an unreadable lock or state into "unknown"; the uninstall wants the cause, so probe first
    # same open as `held` (read-write, never blocking); a FIFO or a directory must not hang or pass the probe
    try:
        fd = os.open(str(queue.worker_lock_path()), os.O_RDWR | os.O_NONBLOCK)
    except FileNotFoundError:
        pass
    else:
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise OSError("%s is not a regular file" % queue.worker_lock_path())
        finally:
            os.close(fd)
    try:
        if not stat.S_ISREG(os.stat(service.state_path()).st_mode):  # a FIFO would block the read for ever
            raise OSError("%s is not a regular file" % service.state_path())
    except FileNotFoundError:
        pass
    try:
        fsutil.read_json(service.state_path(), None)
    except ValueError:
        pass
    if queue.worker_alive() is not False:
        return None
    state = service.status()
    if state is None:
        return set()
    version = state.get("version")
    return {version} if isinstance(version, str) else None


def _write_executable(path: Path, text: str) -> None:
    fsutil.write_bytes_atomic(path, text.encode("utf-8"))
    os.chmod(path, 0o755)


def install(version=None, fetch=None, home=None, in_use=()) -> dict:
    """Download, verify and extract a release (latest by default), then make it current and write the launcher,
    the ``.desktop`` entry, the icon and the manifest. Nothing changes if any step before the switch fails.
    `in_use`: names of version folders (``<version>`` or ``<version>~<n>``) the caller runs from, never pruned
    whatever `versions_in_use` says (a server updating itself: its own state file may be missing or stale).
    Returns the manifest, plus ``launcherSkipped`` (a launcher that is not ours was in the way), ``desktopDirect``
    (so the ``.desktop`` runs Python itself) and ``restartService`` (a service or worker runs older code)."""
    info = release_info(version, fetch)
    ver = info["version"]
    app = app_dir()
    app.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryFile(dir=str(app), prefix=".download.") as archive:
        download_release(info, archive, fetch)
        with fsutil.lock(manifest_path()):
            stage = Path(tempfile.mkdtemp(dir=str(app), prefix=".stage.%s." % ver))
            try:
                os.chmod(stage, 0o755)
                extract(archive, stage)
                if _tree_module(stage) is None:
                    raise GvigError("app.bad_archive", reason="gvig/__main__.py")
                previous = _current_folder(app)
                folder = _free_folder(app, ver)
                os.rename(stage, app / folder)
            finally:
                shutil.rmtree(stage, ignore_errors=True)
            _switch_current(app, folder)
            try:
                manifest = _write_user_files(app, folder, ver, home)
            except BaseException:  # the manifest still names the old version: `current` goes back to it
                if previous:
                    _switch_current(app, previous)
                else:
                    with contextlib.suppress(OSError):
                        os.unlink(app / "current")
                raise
            try:
                probed = versions_in_use()
            except OSError:  # the new version is already in place: an unreadable lock only means "any may be in use"
                probed = None
            keep = {folder} | {name for name in in_use if isinstance(name, str)}
            if previous and _folder_version(previous) != ver:
                keep.add(previous)
            _prune(app, keep, probed)
    if probed is None or probed:
        manifest = dict(manifest, restartService=True)
    return manifest


def _icon_source(app: Path, folder: str):
    """``docs/icono.svg`` of the version folder if it is a file that resolves inside that folder, else None."""
    root = (app / folder).resolve()
    try:
        svg = (app / folder / "docs" / "icono.svg").resolve()
    except (OSError, RuntimeError):
        return None
    return svg if svg.is_file() and root in svg.parents else None


def refresh_user_files(home=None):
    """Rewrite the launcher, its alias, the ``.desktop`` entry and the manifest for the installed version, under the
    install lock and without any download (after a folder move, so a launcher written by an older version gets the
    current text). A launcher written by instalar.sh (the clone's) is left alone, unlike in `install`. Returns the
    manifest as `install` does, or None when there is no release install (a clone)."""
    if not manifest_path().is_file():
        return None
    with fsutil.lock(manifest_path()):
        manifest = read_manifest()
        app = app_dir()
        folder = _current_folder(app)
        if manifest is None or folder is None or not (app / folder).is_dir():
            return None
        return _write_user_files(app, folder, manifest["version"], home, manifest.get("installedAt"), False)


def launcher_stale(home=None) -> bool:
    """Is there a release install whose `gvig` launcher is missing, or is ours and not the current text? (after a 0.14
    `gimg app update`, which writes only the `gimg` launcher). A launcher that is not ours, or the clone's, is not stale."""
    app = app_dir()
    folder = _current_folder(app)
    if read_manifest() is None or folder is None or not (app / folder).is_dir():
        return False
    launcher = launcher_path(home)
    if not os.path.lexists(launcher):
        return True
    if not _launcher_is_ours(launcher, app / "current", False):
        return False
    return _read_text(launcher) != launcher_text(app / "current", _tree_module(app / folder) or "gvig")


def _write_user_files(app: Path, folder: str, ver: str, home, installed_at=None, adopt_clone: bool = True) -> dict:
    """Writes the launcher, its alias, icon, ``.desktop`` and manifest; on failure removes the files and the (empty)
    folders it created new and puts back the ones it overwrote or removed (bytes and mode, or a symlink's target)."""
    created, saved, dirs = [], [], []
    try:
        return _write_user_files_inner(app, folder, ver, home, created, saved, dirs, installed_at, adopt_clone)
    except BaseException:
        for path in created:
            with contextlib.suppress(OSError):
                os.unlink(path)
        for path, link, data, mode in saved:  # a file that was already there comes back as it was
            with contextlib.suppress(OSError):
                if link is not None:
                    tmp = "%s.%d.restore" % (path, os.getpid())  # never unlink first: a failed symlink would lose the link
                    with contextlib.suppress(FileNotFoundError):
                        os.unlink(tmp)
                    os.symlink(link, tmp)
                    try:
                        os.replace(tmp, path)
                    except OSError:
                        with contextlib.suppress(OSError):
                            os.unlink(tmp)
                        raise
                else:
                    fsutil.write_bytes_atomic(path, data)
                    os.chmod(path, mode)
        for path in dirs:  # deepest first; a folder something else wrote into stays
            with contextlib.suppress(OSError):
                os.rmdir(path)
        raise


def _new_dirs(path: Path, dirs: list) -> None:
    """Notes the missing folders above `path` (deepest first) so a rollback can remove them."""
    missing, parent = [], path.parent
    while not os.path.lexists(parent) and parent != parent.parent:
        missing.append(parent)
        parent = parent.parent
    dirs[:0] = [d for d in missing if d not in dirs]


def _remember(path: Path, saved: list) -> None:
    """Keeps what a file about to be overwritten was, so a rollback can put it back: a symlink's target, or the
    bytes and mode of a file. A file that cannot be read raises before anything is overwritten."""
    if path.is_symlink():
        saved.append((path, os.readlink(path), None, None))
    elif os.path.lexists(path) and stat.S_ISREG(os.lstat(path).st_mode):  # anything else has nothing to keep
        saved.append((path, None, path.read_bytes(), os.stat(path).st_mode & 0o7777))


def _put_launcher(path: Path, text: str, current: Path, created: list, saved: list, adopt_clone: bool = True) -> bool:
    """Writes a launcher unless one that is not ours is in the way (then False)."""
    if os.path.lexists(path) and not _launcher_is_ours(path, current, adopt_clone):
        return False
    if not os.path.lexists(path):
        created.append(path)
    else:
        _remember(path, saved)
    _write_executable(path, text)
    return True


def _write_user_files_inner(app: Path, folder: str, ver: str, home, created: list, saved: list, dirs: list,
                            installed_at=None, adopt_clone: bool = True) -> dict:
    current = app / "current"
    launcher, alias, desktop, icon = launcher_path(home), alias_launcher_path(home), desktop_path(home), icon_path(home)
    for path in (launcher, alias, desktop, icon):
        _new_dirs(path, dirs)
    module = _tree_module(app / folder) or "gvig"
    skipped = not _put_launcher(launcher, launcher_text(current, module), current, created, saved, adopt_clone)
    if (app / folder / "gimg" / "__main__.py").is_file():  # the bridge (0.15.0 to 1.0.0) or a release before 0.15.0
        alias_written = _put_launcher(alias, launcher_text(current, "gimg"), current, created, saved, adopt_clone)
    else:  # a release without the bridge (1.0.0): the old name goes
        alias_written = False
        if os.path.lexists(alias) and _launcher_is_ours(alias, current, adopt_clone):
            _remember(alias, saved)
            alias.unlink()
    svg = _icon_source(app, folder)
    has_icon = svg is not None
    if has_icon and os.path.lexists(icon) and not icon.is_symlink() and not stat.S_ISREG(os.lstat(icon).st_mode):
        has_icon = False  # a FIFO, socket or folder is not ours to replace (a rollback could not bring it back)
    if has_icon:
        if not os.path.lexists(icon):
            created.append(icon)
        else:
            _remember(icon, saved)
        fsutil.write_bytes_atomic(icon, svg.read_bytes())
    if os.path.lexists(desktop) and not _desktop_is_ours(desktop):
        desktop_written = False
    else:
        # with a foreign launcher the entry must not run it: it runs Python on `current` itself
        if not os.path.lexists(desktop):
            created.append(desktop)
        else:
            _remember(desktop, saved)
        text = desktop_text(launcher, has_icon, current if skipped else None, module)
        fsutil.write_bytes_atomic(desktop, text.encode("utf-8"))
        desktop_written = True
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest = {"version": ver, "installedAt": installed_at if isinstance(installed_at, str) else now,
                "app": str(app), "launcher": None if skipped else str(launcher),
                "aliasLauncher": str(alias) if alias_written else None,
                "desktop": str(desktop) if desktop_written else None, "icon": str(icon) if has_icon else None}
    fsutil.write_json(manifest_path(), manifest)
    if skipped:
        manifest = dict(manifest, launcherSkipped=True)
        if desktop_written:
            manifest["desktopDirect"] = True
    return manifest


def _prune(app: Path, keep: set, in_use) -> None:
    """Drop stale temporary folders and every version folder not in `keep`, except the versions in `in_use`
    (None: any version may be in use, so no version folder is dropped)."""
    for entry in app.iterdir():
        if entry.name == "current" or entry.name in keep:
            continue
        if entry.name.startswith(".current.") and entry.name.endswith(".tmp"):
            with contextlib.suppress(OSError):
                entry.unlink()
            continue
        if entry.name.startswith("."):
            if entry.is_dir() and not entry.is_symlink():
                shutil.rmtree(entry, ignore_errors=True)
            continue
        ver = _folder_version(entry.name)
        if ver is None or not entry.is_dir() or entry.is_symlink() or in_use is None or ver in in_use:
            continue
        shutil.rmtree(entry, ignore_errors=True)


_FLAGS = ("launcherSkipped", "desktopDirect", "restartService")


def _version_key(version):
    """Order of versions (semver): numbers first, a prerelease before its release, its numeric parts as integers
    (``rc2`` < ``rc10``). An unreadable version sorts before every readable one."""
    try:
        base, _, pre = version.partition("-")
        parts = base.split(".")
        if not all(n.isascii() and n.isdigit() for n in parts):  # int() also takes Unicode digits and ``1_0``
            raise ValueError(version)
        nums = tuple(int(n) for n in parts)
    except (AttributeError, ValueError):
        return (0, (), ())
    ids = tuple((0, int(m), "") if m.isascii() and m.isdigit() else (1, 0, m) for m in re.findall(r"\d+|\D+", pre)) if pre else ()
    return (1, nums, (0, ids) if pre else (1, ()))


def update(fetch=None, home=None, in_use=()) -> dict:
    """Install the published release unless it is already the installed one (`in_use`: as in `install`).
    Returns ``{"updated": bool, "version": ..., "previous": ...}`` plus the warnings of `install`."""
    manifest = read_manifest()
    info = release_info(None, fetch)
    if manifest and _version_key(manifest["version"]) >= _version_key(info["version"]):
        return {"updated": False, "version": info["version"], "previous": None}
    result = install(info["version"], fetch, home, in_use)
    out = {"updated": True, "version": result["version"], "previous": manifest["version"] if manifest else None}
    out.update((k, result[k]) for k in _FLAGS if k in result)
    return out


# ---- purge ------------------------------------------------------------------------------------------------------

def _holds(folder: Path, other: Path) -> bool:
    """Is `other` the folder itself or inside it (both resolved)?"""
    return other == folder or folder in other.parents


def _user_bases(home) -> list:
    """The user's own folders a purge must never take with it (resolved)."""
    h = _home(home)
    bases = [h / ".config", h / ".local", h / ".local" / "share", h / ".local" / "state", h / ".local" / "bin",
             h / ".cache", launcher_path(home).parent, desktop_path(home).parent, icon_path(home).parent]
    if home is None:
        for var in ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME"):
            value = os.environ.get(var)
            if value and os.path.isabs(value):
                bases.append(Path(value))
    return [b.resolve() for b in bases]


def _purge_plan(home) -> dict:
    """What a purge deletes, checked before anything changes: ``{"trees": [(path, resolved)], "files": [...]}``.
    The data and configuration folders go whole only if they are gvig's (named ``gvig``, or with its mark:
    ``install.json``; ``config.json`` or ``projects.json``) and hold neither the home folder, the current folder, the
    other gvig folders, the user's own folders nor a mount point. A models folder outside ``<data>/models`` (an SD
    card...) is never deleted: only the catalog's files in it. Raises ``app.unsafe_purge``."""
    from . import models as models_mod
    h = _home(home).resolve()
    try:
        cwd = Path(os.getcwd()).resolve()
    except OSError:
        cwd = None
    raw = {"data": paths.data_dir(), "config": paths.config_dir(), "models": paths.models_dir()}
    real = {k: v.resolve() for k, v in raw.items()}
    external = real["models"] != real["data"] / "models"
    guarded = [h] + ([cwd] if cwd is not None else []) + _user_bases(home)
    others = {"data": [real["config"]] + ([real["models"]] if external else []),
              "config": [real["data"], real["models"]]}
    marked = {"data": real["data"].name in ("gimg", "gvig") or (real["data"] / "install.json").is_file(),
              "config": real["config"].name in ("gimg", "gvig") or any((real["config"] / m).is_file() for m in CONFIG_MARKS)}
    plan = {"trees": [], "files": []}
    for key in ("data", "config"):
        folder = real[key]
        if not folder.is_dir():
            continue
        if (not marked[key] or os.path.ismount(folder) or any(_holds(folder, o) for o in guarded + others[key])):
            raise GvigError("app.unsafe_purge", path=str(raw[key]))
        plan["trees"].append((raw[key], folder))
    if external and real["models"].is_dir():
        catalog = models_mod.load_catalog()
        names = sorted({(kind, f["name"]) for m in catalog["models"].values() for kind, f in m["files"].items()})
        plan["files"] = [raw["models"] / kind / name for kind, name in names]
    return plan


def _purge(plan: dict, removed: list) -> None:
    for path in plan["files"]:
        if path.is_symlink() or path.is_file():
            path.unlink()
            removed.append(str(path))
    for path, real in plan["trees"]:
        if real.exists():
            shutil.rmtree(real)
        if path.is_symlink():
            path.unlink()
        removed.append(str(path))


def uninstall(purge=False, confirm=False, home=None) -> dict:
    """Remove the app, launcher and its alias, ``.desktop``, icon and manifest under the install lock (its lock file stays). Data,
    projects, configuration and models stay unless ``purge=True`` and ``confirm=True`` (see `_purge_plan`: an unsafe
    folder refuses the whole uninstall before anything changes). A launcher or ``.desktop`` that gvig did not write
    is left alone. Returns ``{"removed": [...], "kept": [...]}``, plus ``serviceRunning`` when a service or worker may
    run from the removed app or, with a purge, from anywhere (its data goes), and ``serviceProbeError`` (the cause) when
    the probe itself failed. Raises ``app.remove_failed`` on a file error."""
    if purge and not confirm:
        raise GvigError("app.purge_unconfirmed")
    plan = _purge_plan(home) if purge else None
    probe_error = None
    held = fsutil.lock(manifest_path()) if paths.data_dir().is_dir() else contextlib.nullcontext()
    try:
        with held:
            try:  # an error probing the service is not a removal error: any version may be in use
                in_use = versions_in_use() if app_dir().is_dir() or plan is not None else set()
            except OSError as exc:
                in_use, probe_error = None, str(exc)
            installed = {_folder_version(e.name) for e in app_dir().iterdir()} if app_dir().is_dir() else set()
            result = _remove_app(home)
            if plan is not None:
                _purge(plan, result["removed"])
    except OSError as exc:
        raise GvigError("app.remove_failed", path=str(exc.filename or "?"), reason=exc.strerror or str(exc))
    # a service running from a repository is not ours to warn about, unless its data is purged under it
    if in_use is None or in_use & installed or (plan is not None and in_use):
        result["serviceRunning"] = True
        if probe_error:
            result["serviceProbeError"] = probe_error
    return result


def _remove_app(home) -> dict:
    removed, kept = [], []
    app = app_dir()
    manifest = read_manifest() or {}
    desktop, icon = desktop_path(home), icon_path(home)
    for launcher in (launcher_path(home), alias_launcher_path(home)):
        if os.path.lexists(launcher):
            if _launcher_is_ours(launcher, app / "current"):
                launcher.unlink()
                removed.append(str(launcher))
            else:
                kept.append(str(launcher))
    if os.path.lexists(desktop):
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
    return {"removed": removed, "kept": kept}

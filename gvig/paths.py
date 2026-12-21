"""Data and config folders, and the D25 path guard."""
from __future__ import annotations

import os
import re
from pathlib import Path

from .errors import GvigError, PathError
from .envvars import env

MAX_KEY = 200
MAX_SEGMENT = 100


NAME = "gvig"
OLD_NAME = "gimg"  # the folders before 0.15.0: used until `migrate` moves them, and a link to the new ones until 1.0.0


def default_dirs(own: str, xdg: str, fallback: tuple):
    """``(new, old)`` default folders for `own` (``"CONFIG_HOME"`` or ``"DATA_HOME"``), or None when the folder is
    set explicitly (``GVIG_*``/``GIMG_*``: never redirected nor migrated)."""
    if env(own):
        return None
    base = os.environ.get(xdg)
    if base and os.path.isabs(base):  # the XDG spec says to ignore relative values
        parent = Path(base)
    else:
        parent = Path.home().joinpath(*fallback)
    return parent / NAME, parent / OLD_NAME


CONFIG = ("CONFIG_HOME", "XDG_CONFIG_HOME", (".config",))
DATA = ("DATA_HOME", "XDG_DATA_HOME", (".local", "share"))


def choose(new: Path, old: Path) -> Path:
    """The folder in use of a ``(new, old)`` pair: the old one until migrated, so a read-only command or a pending
    migration never sees an empty queue. An old name that exists only as a link to nothing (an unmounted SD card) is
    kept too, so gvig fails on it as 0.14 did instead of creating and filling an empty new folder."""
    if not os.path.lexists(new) and os.path.lexists(old):
        return old
    return new


def _home_dir(kind: tuple) -> Path:
    pair = default_dirs(*kind)
    if pair is None:
        return Path(env(kind[0]))
    return choose(*pair)


def config_dir() -> Path:
    return _home_dir(CONFIG)


def data_dir() -> Path:
    return _home_dir(DATA)


def models_dir() -> Path:
    """Model files folder: ``$GVIG_MODELS_HOME`` (e.g. an SD card), else ``<data>/models``."""
    explicit = env("MODELS_HOME")
    if explicit:
        return Path(explicit)
    return data_dir() / "models"


def check_relative(rel) -> str:
    """Reject anything that is not a plain relative path; return it unchanged."""
    if not isinstance(rel, str):
        raise PathError("path.type")
    if rel == "":
        raise PathError("path.empty")
    if "\x00" in rel:
        raise PathError("path.nul")
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in rel):
        raise PathError("path.control")
    if "\\" in rel:
        raise PathError("path.backslash")
    if rel.startswith("/"):
        raise PathError("path.absolute")
    if rel.startswith("~"):
        raise PathError("path.tilde")
    if ".." in rel.split("/"):
        raise PathError("path.dotdot")
    return rel


def inside(root, rel) -> Path:
    """Resolve `rel` under `root` (following links) and require it stays inside.

    The target may not exist yet. Returns the resolved path."""
    check_relative(rel)
    try:
        real_root = Path(root).resolve()
        target = (real_root / rel).resolve()
    except (OSError, RuntimeError):
        raise PathError("path.unresolvable", path=rel)
    if target != real_root and real_root not in target.parents:
        raise PathError("path.outside", path=rel)
    return target


_PROJECT_NAME = None


def project_data_dir(name, code: str = "project.bad_name") -> Path:
    """``<data>/projects/<name>``; `name` must match the project-name pattern of the project config schema
    (so ``.``, ``..``, ``a/b`` cannot reach another folder). Raises GvigError `code` otherwise."""
    global _PROJECT_NAME
    if _PROJECT_NAME is None:
        from . import schema
        _PROJECT_NAME = re.compile(schema.load_schema("project-config")["$defs"]["name"]["pattern"])
    if not isinstance(name, str) or not _PROJECT_NAME.search(name) or "\n" in name:
        raise GvigError(code, project=str(name))
    return inside(data_dir(), "projects/" + name)


def check_key(key: str) -> str:
    """Length limits of an order key (shape is the order schema's job)."""
    if len(key) > MAX_KEY:
        raise GvigError("key.too_long", limit=MAX_KEY)
    for segment in key.split("/"):
        if len(segment) > MAX_SEGMENT:
            raise GvigError("key.segment_too_long", limit=MAX_SEGMENT, segment=segment[:20])
    return key

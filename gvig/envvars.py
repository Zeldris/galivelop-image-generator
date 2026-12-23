"""Environment variables: the one place that reads ``GVIG_*``, falling back to the old ``GIMG_*`` name."""
from __future__ import annotations

import os


def env(name: str, default=None):
    """``GVIG_<name>`` if set, else ``GIMG_<name>`` (the pre-0.15 name), else `default`."""
    new = "GVIG_" + name
    if new in os.environ:
        return os.environ[new]
    return os.environ.get("GIMG_" + name, default)

"""Check primitives (FC.1): measurements on a reduced grid, with evidence data, never a verdict."""
from .grid import Grid, MAX_WIDTH, load
from .prims import color_share, free_zone, horizon, object_box, safe_crop

__all__ = ["Grid", "MAX_WIDTH", "load", "free_zone", "object_box", "horizon", "safe_crop", "color_share"]

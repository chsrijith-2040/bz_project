"""Plugs the three methods into the benchmark.

Contract with Person 1 (agree on this in the group chat):
    class GridIndex:
        def __init__(self, points, cell_size)   # points = [(id, lat, lng), ...], cell_size in degrees
        def knn(self, lat, lng, k)               # returns k points, nearest first
If Person 1's class matches, it is picked up automatically. Otherwise reference_grid.py is used.
To force a specific module, set TEAM_GRID_MODULE below, e.g. "backend.grid_index".
"""
import importlib
import os
import sys

from naive_knn import naive_knn
from h3_index import H3Index

TEAM_GRID_MODULE = None
_CANDIDATES = ["backend.grid_index", "backend.grid", "grid_index", "grid"]

# Let Python see the repo root (parent of this folder) so "backend.xxx" can be imported.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def load_grid_class():
    """Returns (GridIndex class, label)."""
    for name in ([TEAM_GRID_MODULE] if TEAM_GRID_MODULE else _CANDIDATES):
        try:
            cls = getattr(importlib.import_module(name), "GridIndex")
            return cls, f"team grid ({name})"
        except (ImportError, AttributeError):
            continue
    from reference_grid import GridIndex
    return GridIndex, "reference grid (fallback)"


def build_methods(points, grid_cell_deg, h3_res):
    """Build the indexes (timing each build). Returns (methods, build_ms, grid_label)."""
    import time
    GridIndex, label = load_grid_class()
    t = time.perf_counter()
    grid = GridIndex(points, grid_cell_deg)
    grid_build = (time.perf_counter() - t) * 1000
    t = time.perf_counter()
    h3idx = H3Index(points, h3_res)
    h3_build = (time.perf_counter() - t) * 1000
    methods = {
        "naive": lambda lat, lng, k: naive_knn(points, lat, lng, k),
        "grid": grid.knn,
        "h3": h3idx.knn,
    }
    return methods, {"grid": grid_build, "h3": h3_build}, label

"""Reference SQUARE grid index (fallback so the benchmark runs before Person 1 pushes).

Idea: cell = (floor(lat/size), floor(lng/size)). A query checks its own cell, then rings of
cells around it. Stop rule: after ring r, any unseen point is at least r * (smallest cell
width in metres) away, so once our k-th best is closer than that, nothing unseen can win.
"""
import heapq
import math
from collections import defaultdict
from geo import haversine_m, M_PER_DEG_LAT


class GridIndex:
    def __init__(self, points, cell_size):
        """cell_size is in DEGREES (0.005 deg ~ 550 m)."""
        self.cs = cell_size
        self.cells = defaultdict(list)
        for p in points:
            self.cells[(math.floor(p[1] / cell_size), math.floor(p[2] / cell_size))].append(p)
        keys = list(self.cells)
        self.min_i = min(k[0] for k in keys)
        self.max_i = max(k[0] for k in keys)
        self.min_j = min(k[1] for k in keys)
        self.max_j = max(k[1] for k in keys)
        self.max_abs_lat = max(abs(p[1]) for p in points)

    def _ring(self, ci, cj, r):
        if r == 0:
            yield (ci, cj)
            return
        for d in range(-r, r + 1):          # top and bottom rows
            yield (ci - r, cj + d)
            yield (ci + r, cj + d)
        for d in range(-r + 1, r):          # left and right columns (corners already done)
            yield (ci + d, cj - r)
            yield (ci + d, cj + r)

    def knn(self, lat, lng, k):
        ci, cj = math.floor(lat / self.cs), math.floor(lng / self.cs)
        # Smallest cell side in metres (longitude shrinks with latitude); 0.98 = safety margin
        worst_lat = max(self.max_abs_lat, abs(lat))
        cell_m = 0.98 * self.cs * M_PER_DEG_LAT * math.cos(math.radians(worst_lat))
        max_r = max(abs(ci - self.min_i), abs(ci - self.max_i),
                    abs(cj - self.min_j), abs(cj - self.max_j))
        cands = []  # (distance, id, point)
        for r in range(max_r + 1):
            for cell in self._ring(ci, cj, r):
                for p in self.cells.get(cell, ()):
                    cands.append((haversine_m(lat, lng, p[1], p[2]), p[0], p))
            if len(cands) >= k:
                kth = heapq.nsmallest(k, cands)[-1][0]
                if kth <= r * cell_m:       # nothing unseen can be closer -> safe to stop
                    break
        return [c[2] for c in heapq.nsmallest(k, cands)]

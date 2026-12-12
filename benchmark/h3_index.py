"""H3 index: Uber's HEXAGONAL grid. Same idea as the square grid, different cell shape.

h3.latlng_to_cell(lat, lng, res) -> cell id for a location
h3.grid_ring(cell, r)            -> the cells exactly r steps away (ring r)
Resolution 8 hexagons have ~0.46 km edges, resolution 9 ~0.17 km.
"""
import heapq
import math
from collections import defaultdict

import h3
from geo import haversine_m
from data_gen import LAT_MIN, LAT_MAX, LNG_MIN, LNG_MAX  # only used for the search-range bound

SAFETY = 0.8  # hexagon sizes vary slightly across the map; stay conservative


class H3Index:
    def __init__(self, points, resolution=8):
        self.res = resolution
        self.cells = defaultdict(list)
        for p in points:
            self.cells[h3.latlng_to_cell(p[1], p[2], resolution)].append(p)
        edge_m = h3.average_hexagon_edge_length(resolution, unit="m")
        # Neighbouring hexagon centres are sqrt(3)*edge apart. A point outside ring r is at
        # least r * (that spacing) from any point in the query cell (conservative).
        self.ring_m = SAFETY * math.sqrt(3) * edge_m
        lats = [p[1] for p in points]
        lngs = [p[2] for p in points]
        self.corners = [(min(lats), min(lngs)), (min(lats), max(lngs)),
                        (max(lats), min(lngs)), (max(lats), max(lngs))]

    def knn(self, lat, lng, k):
        center = h3.latlng_to_cell(lat, lng, self.res)
        far = max(haversine_m(lat, lng, c[0], c[1]) for c in self.corners)
        max_r = int(far / self.ring_m) + 2   # rings beyond this cannot hold any point
        cands = []  # (distance, id, point)
        for r in range(max_r + 1):
            ring = [center] if r == 0 else h3.grid_ring(center, r)
            for cell in ring:
                for p in self.cells.get(cell, ()):
                    cands.append((haversine_m(lat, lng, p[1], p[2]), p[0], p))
            if len(cands) >= k:
                kth = heapq.nsmallest(k, cands)[-1][0]
                if kth <= r * self.ring_m:   # nothing unseen can be closer -> safe to stop
                    break
        return [c[2] for c in heapq.nsmallest(k, cands)]

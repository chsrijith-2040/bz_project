"""Test-data generator. A point is a tuple (id, lat, lng).

Simulated area: a box over Hyderabad. Fixed seeds -> the same data on every run.
Run `python data_gen.py` to save sample CSVs into results/.
"""
import csv
import os
import random

# Bounding box (roughly Hyderabad): lat 17.30-17.55, lng 78.30-78.60
LAT_MIN, LAT_MAX = 17.30, 17.55
LNG_MIN, LNG_MAX = 78.30, 78.60


def make_points(n, seed=42, clustered=False):
    """n random points. clustered=True bunches them around 5 hotspots (like busy areas)."""
    rng = random.Random(seed)
    centers = [(rng.uniform(LAT_MIN, LAT_MAX), rng.uniform(LNG_MIN, LNG_MAX)) for _ in range(5)]
    pts = []
    for i in range(n):
        if clustered:
            clat, clng = rng.choice(centers)
            lat = min(max(rng.gauss(clat, 0.01), LAT_MIN), LAT_MAX)  # ~1 km spread
            lng = min(max(rng.gauss(clng, 0.01), LNG_MIN), LNG_MAX)
        else:
            lat = rng.uniform(LAT_MIN, LAT_MAX)
            lng = rng.uniform(LNG_MIN, LNG_MAX)
        pts.append((i, lat, lng))
    return pts


def make_queries(m, seed=7):
    """m random query locations (lat, lng) inside the same box."""
    rng = random.Random(seed)
    return [(rng.uniform(LAT_MIN, LAT_MAX), rng.uniform(LNG_MIN, LNG_MAX)) for _ in range(m)]


def save_points_csv(points, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "lat", "lng"])
        w.writerows(points)


if __name__ == "__main__":
    save_points_csv(make_points(1000), "results/sample_points_uniform.csv")
    save_points_csv(make_points(1000, clustered=True), "results/sample_points_clustered.csv")
    print("Saved results/sample_points_uniform.csv and results/sample_points_clustered.csv")

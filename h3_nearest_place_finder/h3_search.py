import math
import h3
from distance import calculate_distance

SAFETY = 0.8  # hexagon sizes vary slightly across the map; stay conservative


def h3_search(index, user_lat, user_lng, category, k, resolution=9):
    """Exact k-nearest search that stops as soon as no unseen cell can hold a closer place."""
    if k <= 0 or not index:
        return []
    if not (-90 <= user_lat <= 90 and -180 <= user_lng <= 180):
        raise ValueError("Invalid latitude or longitude.")

    category = category.strip().lower()
    origin = h3.latlng_to_cell(user_lat, user_lng, resolution)
    # Any place outside ring r is at least r * ring_km away from the query point
    ring_km = SAFETY * math.sqrt(3) * h3.average_hexagon_edge_length(resolution, unit="km")
    total_cells = len(index)
    seen_cells = 0
    results = []
    ring = 0

    while True:
        cells = [origin] if ring == 0 else h3.grid_ring(origin, ring)  # only ring r, not the whole disk
        for cell in cells:
            places = index.get(cell)
            if not places:
                continue
            seen_cells += 1
            for place in places:
                if place["category"].strip().lower() == category:
                    d = calculate_distance(user_lat, user_lng, place["lat"], place["lng"])
                    results.append({"place": place, "distance_km": d})

        if seen_cells == total_cells:          # every occupied cell visited: nothing left
            break
        if len(results) >= k:
            results.sort(key=lambda x: (x["distance_km"], str(x["place"]["id"])))
            if results[k - 1]["distance_km"] <= ring * ring_km:   # k-th best beats anything unseen
                break
        ring += 1
        if ring > 10000:
            raise RuntimeError("Search exceeded 10,000 H3 rings. Use a geographically bounded dataset.")

    results.sort(key=lambda x: (x["distance_km"], str(x["place"]["id"])))
    return results[:k]

import h3
from distance import calculate_distance

def h3_search(index, user_lat, user_lng, category, k, resolution=9):
    """
    Exact search over all occupied H3 cells in the index.
    Expands disks until every occupied cell has been visited.
    """
    if k <= 0 or not index:
        return []
    if not (-90 <= user_lat <= 90 and -180 <= user_lng <= 180):
        raise ValueError("Invalid latitude or longitude.")

    category = category.strip().lower()
    origin = h3.latlng_to_cell(user_lat, user_lng, resolution)
    occupied = set(index.keys())
    visited = set()
    results = []
    ring = 0

    while not occupied.issubset(visited):
        disk = set(h3.grid_disk(origin, ring))
        new_cells = disk - visited
        visited.update(new_cells)

        for cell in new_cells:
            for place in index.get(cell, []):
                if place["category"].strip().lower() == category:
                    d = calculate_distance(
                        user_lat, user_lng, place["lat"], place["lng"]
                    )
                    results.append({"place": place, "distance_km": d})

        if occupied.issubset(visited):
            break
        ring += 1
        if ring > 10000:
            raise RuntimeError(
                "Search exceeded 10,000 H3 rings. Use a geographically bounded dataset."
            )

    results.sort(key=lambda x: (x["distance_km"], str(x["place"]["id"])))
    return results[:k]

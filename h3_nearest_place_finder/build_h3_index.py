import h3

def build_h3_index(places, resolution=9):
    if not 0 <= resolution <= 15:
        raise ValueError("H3 resolution must be between 0 and 15.")
    index = {}
    for place in places:
        try:
            lat, lng = float(place["lat"]), float(place["lng"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            continue
        cell = h3.latlng_to_cell(lat, lng, resolution)
        index.setdefault(cell, []).append(place)
    return index

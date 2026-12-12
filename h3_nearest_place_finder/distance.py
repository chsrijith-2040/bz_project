import h3

def calculate_distance(lat1, lng1, lat2, lng2):
    """Great-circle distance in kilometres."""
    return h3.great_circle_distance((lat1, lng1), (lat2, lng2), unit="km")

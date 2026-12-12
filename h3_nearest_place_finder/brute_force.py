from distance import calculate_distance

def brute_force_search(places, user_lat, user_lng, category, k):
    if k <= 0:
        return []
    category = category.strip().lower()
    results = []
    for place in places:
        if place["category"].strip().lower() == category:
            d = calculate_distance(user_lat, user_lng, place["lat"], place["lng"])
            results.append({"place": place, "distance_km": d})
    results.sort(key=lambda x: (x["distance_km"], str(x["place"]["id"])))
    return results[:k]

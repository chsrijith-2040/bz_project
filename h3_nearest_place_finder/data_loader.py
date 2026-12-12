import csv

def load_places_from_csv(file_path):
    places = []
    with open(file_path, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"id", "name", "category", "lat", "lng"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV needs columns: id,name,category,lat,lng")
        for row in reader:
            try:
                lat, lng = float(row["lat"]), float(row["lng"])
                if not (-90 <= lat <= 90 and -180 <= lng <= 180):
                    continue
                places.append({
                    "id": row["id"], "name": row["name"].strip(),
                    "category": row["category"].strip().lower(),
                    "lat": lat, "lng": lng,
                    "address": row.get("address", "").strip()
                })
            except (TypeError, ValueError):
                continue
    return places

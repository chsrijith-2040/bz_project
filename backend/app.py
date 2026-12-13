"""NearestPlaceFinder API: connects the React UI to Person 1's H3 search and brute force.

Run (from this folder):  uvicorn app:app --reload --port 8000
Docs:                    http://localhost:8000/docs

Person 1's code is imported as-is. Person 2's data generator makes the simulated places.
UI convention: x = longitude, y = latitude. Distances are in kilometres.
"""
import os
import random
import sys
import threading
import time
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for folder in ("h3_nearest_place_finder", "benchmark"):
    sys.path.append(os.path.join(ROOT, folder))

import brute_force as brute_mod            # Person 1
import h3_search as h3_mod                 # Person 1
from build_h3_index import build_h3_index  # Person 1
from distance import calculate_distance as _real_distance  # Person 1
from data_gen import make_points           # Person 2 (benchmark/)

N_POINTS = int(os.environ.get("N_POINTS", "20000"))
H3_RES = int(os.environ.get("H3_RES", "8"))
CATEGORY = "place"

# Count distance calculations without editing Person 1's files: wrap their distance function.
_calls = 0
_lock = threading.Lock()


def _counting_distance(*args):
    global _calls
    _calls += 1
    return _real_distance(*args)


h3_mod.calculate_distance = _counting_distance
brute_mod.calculate_distance = _counting_distance

# Simulated dataset, built once at startup
PLACES = [
    {"id": str(i), "name": f"Place {i}", "category": CATEGORY, "lat": lat, "lng": lng}
    for i, lat, lng in make_points(N_POINTS)
]
_t = time.perf_counter()
INDEX = build_h3_index(PLACES, H3_RES)
INDEX_BUILD_MS = (time.perf_counter() - _t) * 1000
SAMPLE = random.Random(1).sample(PLACES, min(200, len(PLACES)))  # background dots for the plot

app = FastAPI(title="NearestPlaceFinder API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Query(BaseModel):
    x: float  # longitude
    y: float  # latitude


class SearchRequest(BaseModel):
    query: Query
    k: int = Field(5, ge=1, le=100)
    method: Literal["grid", "bruteForce"] = "grid"


@app.exception_handler(RequestValidationError)
async def bad_input(_: Request, exc: RequestValidationError):
    return JSONResponse(status_code=400, content={"message": "Invalid input: k must be 1-100 and coordinates must be numbers."})


@app.get("/api/health")
def health():
    return {"status": "ok", "locations": len(PLACES), "h3Resolution": H3_RES}


def _point(place):
    return {"id": place["id"], "name": place["name"], "x": place["lng"], "y": place["lat"]}


@app.post("/api/nearest")
def nearest(req: SearchRequest):
    global _calls
    lat, lng = req.query.y, req.query.x
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return JSONResponse(status_code=400, content={
            "message": "Latitude (Y) must be between -90 and 90, and longitude (X) between -180 and 180."})

    with _lock:  # the distance counter is shared, so one search at a time
        _calls = 0
        t = time.perf_counter()
        if req.method == "grid":
            found = h3_mod.h3_search(INDEX, lat, lng, CATEGORY, req.k, H3_RES)
        else:
            found = brute_mod.brute_force_search(PLACES, lat, lng, CATEGORY, req.k)
        elapsed_ms = (time.perf_counter() - t) * 1000
        calls = _calls

    results = [{**_point(r["place"]), "distance": round(r["distance_km"], 4)} for r in found]
    result_ids = {r["id"] for r in results}
    background = [_point(p) for p in SAMPLE if p["id"] not in result_ids]
    return {
        "success": True,
        "method": req.method,
        "results": results,
        "allLocations": results + background,
        "totalLocations": len(PLACES),
        "executionTimeMs": round(elapsed_ms, 3),
        "distanceCalculations": calls,
        "indexBuildTimeMs": round(INDEX_BUILD_MS, 2) if req.method == "grid" else 0,
        "unit": "km",
    }

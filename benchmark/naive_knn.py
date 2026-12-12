"""Naive baseline: measure the distance to EVERY point (linear scan). O(n) distance checks."""
import heapq
from geo import haversine_m


def naive_knn(points, lat, lng, k):
    """Return the k nearest points to (lat, lng), nearest first. Ties broken by id."""
    return heapq.nsmallest(
        k, points, key=lambda p: (haversine_m(lat, lng, p[1], p[2]), p[0])
    )

"""Run with:  pytest -q   (from inside the benchmark/ folder)"""
import pytest

from adapters import load_grid_class
from data_gen import make_points, make_queries
from geo import haversine_m
from h3_index import H3Index
from naive_knn import naive_knn

GridIndex, _ = load_grid_class()


def ids(res):
    return [p[0] for p in res]


def test_haversine_one_degree_latitude():
    assert haversine_m(17.0, 78.0, 18.0, 78.0) == pytest.approx(111_195, rel=0.001)


@pytest.mark.parametrize("clustered", [False, True])
@pytest.mark.parametrize("cell", [0.001, 0.005, 0.05])
def test_grid_matches_naive(clustered, cell):
    pts = make_points(1500, clustered=clustered)
    grid = GridIndex(pts, cell)
    for lat, lng in make_queries(40):
        assert ids(grid.knn(lat, lng, 5)) == ids(naive_knn(pts, lat, lng, 5))


@pytest.mark.parametrize("clustered", [False, True])
@pytest.mark.parametrize("res", [6, 8, 10])
def test_h3_matches_naive(clustered, res):
    pts = make_points(1500, clustered=clustered)
    idx = H3Index(pts, res)
    for lat, lng in make_queries(40):
        assert ids(idx.knn(lat, lng, 5)) == ids(naive_knn(pts, lat, lng, 5))


def test_k_larger_than_n():
    pts = make_points(3)
    assert len(GridIndex(pts, 0.01).knn(17.4, 78.4, 10)) == 3
    assert len(H3Index(pts, 8).knn(17.4, 78.4, 10)) == 3


def test_query_outside_data_area():
    pts = make_points(500)
    for lat, lng in [(17.9, 78.9), (16.5, 77.5)]:
        want = ids(naive_knn(pts, lat, lng, 3))
        assert ids(GridIndex(pts, 0.01).knn(lat, lng, 3)) == want
        assert ids(H3Index(pts, 8).knn(lat, lng, 3)) == want


def test_nearest_neighbour_is_not_always_in_query_cell():
    # Query sits right at a cell edge; the closest point is in the NEXT cell, not the same one.
    pts = [(0, 17.4000, 78.3999), (1, 17.4001, 78.4090), (2, 17.4002, 78.3000)]
    q = (17.4001, 78.4001)  # point 0 is in the cell just left of the query cell
    assert ids(GridIndex(pts, 0.01).knn(*q, 1)) == ids(naive_knn(pts, *q, 1)) == [0]

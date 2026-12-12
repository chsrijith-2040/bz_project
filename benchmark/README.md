# Benchmark (Person 2)

Compares three ways to find the k nearest locations on the same data and queries:

1. **Naive**: measure the distance to every point (linear scan).
2. **Square grid index**: cells of fixed size, check nearby cells in rings.
3. **H3 index**: Uber's hexagonal grid, same idea with hexagon cells.

Points are `(id, lat, lng)` simulated over a box covering Hyderabad. Distance is haversine (metres) for every method, so all three must return identical results. The benchmark asserts this before timing.

## How to run
```bash
cd benchmark
pip install -r requirements.txt
pytest -q                       # correctness tests
python benchmark_runner.py      # full benchmark -> results/
python benchmark_runner.py --quick
python data_gen.py              # saves sample point CSVs to results/
```

## Files
| File | Purpose |
|---|---|
| `data_gen.py` | Seeded test data (uniform and clustered), CSV export |
| `geo.py` | Haversine distance shared by all methods |
| `naive_knn.py` | Brute-force baseline |
| `reference_grid.py` | Fallback square grid (used until the team grid is found) |
| `h3_index.py` | H3 hexagon index with ring expansion |
| `adapters.py` | Picks Person 1's `GridIndex` automatically if it matches the contract |
| `benchmark_runner.py` | Experiments, CSVs and charts |
| `test_knn.py` | Correctness tests |

## Contract with Person 1
```python
class GridIndex:
    def __init__(self, points, cell_size): ...   # points = [(id, lat, lng)], cell_size in degrees
    def knn(self, lat, lng, k): ...              # k points, nearest first
```

## Results
Fill in from your own run (timings differ per laptop).

| n | naive (ms) | grid (ms) | H3 (ms) | grid speedup | H3 speedup |
|---|---|---|---|---|---|
| 1,000 | | | | | |
| 5,000 | | | | | |
| 20,000 | | | | | |

Charts: `results/speedup.png`, `results/cell_size.png`, `results/clustering.png`.

## What the experiments show
- **Dataset size:** naive cost grows with n, while grid and H3 only look at nearby cells, so the speedup grows with n.
- **Cell size / resolution:** too large means many points per cell, too small means many empty rings. A middle value is fastest.
- **Clustered data:** hotspot cells hold many points, so both indexes slow down. Possible fix: quadtree or k-d tree.

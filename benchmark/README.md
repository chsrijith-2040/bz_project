# Benchmark

Compares ways to find the k nearest locations on the same data and queries:

1. **Naive:** measure the distance to every point (linear scan).
2. **Square grid index** (`reference_grid.py`): square cells, checked in rings.
3. **H3 index** (`h3_index.py`): hexagonal cells, checked in rings.
4. **Team H3 search** (`../h3_nearest_place_finder`): the team's H3 implementation, wrapped read-only by `adapters.py` and timed as written.

Points are `(id, lat, lng)` simulated over a box covering the Hyderabad area. Distance is haversine for the naive, grid and benchmark H3 methods, and every timed run first checks that each method returns the same ids as the naive scan.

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
| `geo.py` | Haversine distance |
| `naive_knn.py` | Brute-force baseline |
| `reference_grid.py` | Square grid index used as an extra comparison |
| `h3_index.py` | H3 index with ring expansion and a safe stopping rule |
| `adapters.py` | Builds all methods and wraps the team's `h3_nearest_place_finder` code without editing it |
| `benchmark_runner.py` | Experiments, CSVs and charts |
| `test_knn.py` | Correctness tests |

## Results
k = 5, 100 queries per measurement, uniform data. These come from `results/results_size.csv`, a run on a laptop. Timings vary between runs, so treat them as an order of magnitude.

| n | naive (ms) | square grid (ms) | H3 (ms) | team H3 (ms) | grid speedup | H3 speedup | team H3 speedup |
|---|---|---|---|---|---|---|---|
| 1,000 | 0.692 | 0.024 | 0.036 | 0.026 | 28.7x | 19.1x | 26.4x |
| 5,000 | 3.508 | 0.039 | 0.045 | 0.039 | 89.6x | 78.7x | 90.6x |
| 20,000 | 45.306 | 0.047 | 0.085 | 0.112 | 972.8x | 532.4x | 405.1x |

Charts: `results/speedup.png`, `results/cell_size.png`, `results/clustering.png`.

## What the experiments show
- **Dataset size:** the naive cost grows with n, while the indexes only look at nearby cells, so the speedup grows with n.
- **Cell size and resolution:** larger cells were clearly slower, because each cell holds many points (square grid: 0.025 ms to 12 ms as the cell grew from 0.001 to 0.1 degrees; H3: 2.9 ms at resolution 6 down to 0.04 ms at resolution 10). In the range we tested, finer cells were faster. We did not reach a size where very fine cells became slower.
- **Clustered data:** hotspot cells hold many points, so the speedup drops (team H3: about 125x on evenly spread data against about 21x on clustered data in the same run). A quadtree or k-d tree would handle this better.
- **Run-to-run noise:** the naive timing for 20,000 points varied between about 16 ms and 45 ms across our runs, so single numbers should not be over-interpreted.

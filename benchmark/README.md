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
k = 5, 100 queries per measurement, uniform data. The table is the last of three full runs (`results/results_size.csv`). Timings vary between runs, so treat them as an order of magnitude.

| n | naive (ms) | square grid (ms) | H3 (ms) | team H3 (ms) | grid speedup | H3 speedup | team H3 speedup |
|---|---|---|---|---|---|---|---|
| 1,000 | 0.576 | 0.023 | 0.034 | 0.025 | 24.8x | 16.7x | 23.2x |
| 5,000 | 2.891 | 0.026 | 0.030 | 0.030 | 111.5x | 95.6x | 96.1x |
| 20,000 | 11.068 | 0.045 | 0.081 | 0.103 | 247.9x | 137.0x | 107.0x |

Across the three runs at 20,000 points: team H3 107x to 116x, square grid 248x to 271x, benchmark H3 137x to 141x.

Charts: `results/speedup.png`, `results/cell_size.png`, `results/clustering.png`.

## What the experiments show
- **Dataset size:** the naive cost grows with n, while the indexes only look at nearby cells, so the speedup grows with n.
- **Cell size and resolution:** larger cells were clearly slower, because each cell holds many points (square grid: 0.027 ms at 0.001 degrees to 7.4 ms at 0.1 degrees; H3: 2.65 ms at resolution 6 down to about 0.03 ms at resolutions 9 and 10). The gain flattens at the finest resolutions: resolution 10 (0.035 ms) was not faster than resolution 9 (0.031 ms), a difference within run-to-run noise.
- **Clustered data:** hotspot cells hold many points, so the speedup drops (team H3: 108x on evenly spread data against 21x on clustered data; square grid 226x against 34x). A quadtree or k-d tree would handle this better.
- **Run-to-run noise:** across our runs the naive timing for 20,000 points ranged from about 11 ms to 45 ms (the 45 ms run was made while other programs were running), so single numbers should not be over-interpreted. Repeated runs gave consistent ratios.

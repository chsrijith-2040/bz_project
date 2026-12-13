# NearestPlaceFinder

Find the **k nearest locations** to a query point (for example the closest drivers for a ride request) **without checking every location**. We use Uber's **H3 hexagonal grid** as a spatial index and compare it with a brute-force linear scan.

- **Live app:** https://deluxe-jelly-2c5a34.netlify.app
- **Backend API:** https://bz-project.onrender.com (health check: `/api/health`, interactive docs: `/docs`)
- **Team 9**, SNIST Y24 Phase 2 project

> The free-tier backend sleeps when idle, so the first search after a pause can take up to a minute.

![NearestPlaceFinder screenshot](docs/screenshot.png)

## The problem
Ride-hailing, delivery and "places near me" features all need the closest few of thousands of locations, fast. The naive way measures the distance to every location for every query, so the work grows with the number of locations (O(n)). Most of those distances are wasted, because most locations are far away.

## Our approach: H3 grid index
H3 divides the map into hexagonal cells, each with an ID. We store every location in the cell it falls in. A query then:

1. Finds the cell containing the query point and checks the places in it (ring 0).
2. Checks the cells around it, ring by ring (ring 1, ring 2, ...), using `h3.grid_ring`.
3. **Stops only when it is safe:** once it has k candidates and the k-th best distance is smaller than the closest any unseen ring could be. Any place outside ring r is at least `r * 0.8 * sqrt(3) * (average hexagon edge length)` away, so nothing unseen can beat the current k-th best. The result is exact, not approximate.
4. Sorts the candidates by true distance and returns the k nearest.

**Why a hexagonal grid:** all six neighbours of a hexagon are the same distance from its centre, so rings expand evenly, unlike square cells where diagonal neighbours are farther. H3 also provides the cell lookup and neighbour functions, and it is used in production at Uber.

### Complexity
| | Time per query | Space |
|---|---|---|
| Brute force | O(n) distance calculations (O(n log k) with a heap) | O(n) |
| H3 index | Build: O(n). Query: proportional to the cells visited plus the places inside them. This is roughly independent of n when locations are evenly spread, and O(n) in the worst case (very sparse or very clustered data). | O(n), each location stored once in a hash map keyed by cell |

## Project structure
| Folder | What it contains |
|---|---|
| `h3_nearest_place_finder/` | H3 index build and H3 search, brute-force search, distance function, CSV loader (the core algorithm) |
| `backend/` | FastAPI server that exposes both searches to the UI and reports timing and distance-calculation counts |
| `frontend/` | React + Vite UI |
| `benchmark/` | Data generator, correctness tests, benchmark script, charts and result CSVs |

## API
`POST /api/nearest`
```json
{ "query": { "x": 78.45, "y": 17.40 }, "k": 5, "method": "grid" }
```
`x` is longitude, `y` is latitude, and `method` is `"grid"` (H3 search) or `"bruteForce"`. The response contains `results` (id, x, y, distance in km), `executionTimeMs`, `distanceCalculations`, `indexBuildTimeMs`, `totalLocations` and a sample of other locations for the plot.
`GET /api/health` returns the server status and dataset size.

## Setup
**Backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --port 8000
```
**Frontend**
```bash
cd frontend
npm install
copy .env.example .env.local    # on Mac/Linux: cp .env.example .env.local
npm run dev
```
**Benchmark and tests**
```bash
cd benchmark
pip install -r requirements.txt
pytest -q
python benchmark_runner.py
```
The dataset is simulated: 20,000 random points in a box covering the Hyderabad area (latitude 17.30 to 17.55, longitude 78.30 to 78.60), generated with fixed seeds so runs are reproducible.

## Benchmark results
Setup: k = 5, 100 queries per measurement (plus one warm-up call), the same points and queries for every method. Before timing, the runner checks that each method returns the same results as the naive scan.

**Per-query time and speedup versus the naive scan (uniform data)**

| Locations | Naive (ms) | Team H3 search (ms) | Team H3 speedup | Square grid speedup | H3 (benchmark implementation) speedup |
|---|---|---|---|---|---|
| 1,000 | 0.576 | 0.025 | 23x | 25x | 17x |
| 5,000 | 2.891 | 0.030 | 96x | 112x | 96x |
| 20,000 | 11.068 | 0.103 | 107x | 248x | 137x |

![Query time vs dataset size](benchmark/results/speedup.png)

- **The speedup grows with dataset size.** The naive cost grows with n, while the indexed searches only touch nearby cells.
- **Run-to-run variation.** We ran the full benchmark three times at 20,000 points. The team H3 search was 107x to 116x faster than the naive scan (naive 11 to 23 ms per query, team H3 about 0.10 to 0.20 ms), the square grid 248x to 271x, and the benchmark's own H3 implementation 137x to 141x. An earlier run, made while other programs were running on the laptop, had a slower naive scan (45 ms) and gave larger ratios, so we report the repeated runs. The table above shows the last of the three.
- **Distance calculations (deployed app, one query, 20,000 locations):** H3 used 128, brute force used 20,000. This is a single query on a free-tier server, so the timings are only indicative.

**Effect of cell size** (20,000 points, naive 11.1 ms)

| Square grid cell (degrees) | 0.001 | 0.005 | 0.01 | 0.025 | 0.05 | 0.1 |
|---|---|---|---|---|---|---|
| Grid query time (ms) | 0.027 | 0.047 | 0.142 | 0.757 | 2.615 | 7.430 |

| H3 resolution | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|
| Query time (ms) | 2.652 | 0.446 | 0.082 | 0.031 | 0.035 |

**Larger cells are clearly slower**, because each cell holds many points that all have to be checked: with the largest square cells the grid was only about 1.5x faster than the naive scan. Going finer helps less and less. For H3 the gain flattened between resolutions 9 and 10 (0.031 ms against 0.035 ms, a difference within run-to-run noise), which is where very fine cells start to cost more in empty-ring checks and memory. The two tables above come from the square grid and the benchmark's own H3 implementation (`benchmark/h3_index.py`).

![Cell size experiment](benchmark/results/cell_size.png)

**Effect of clustered data** (20,000 points concentrated around 5 hotspots)

| Data | Square grid | Benchmark H3 | Team H3 search |
|---|---|---|---|
| Evenly spread | 226x | 131x | 108x |
| Clustered | 34x | 32x | 21x |

![Uniform vs clustered](benchmark/results/clustering.png)

When points pile up in a few cells, each query has many more candidates to check, so the advantage shrinks.

## Trade-offs and limitations
- **Resolution choice:** too coarse and each cell holds too many points; too fine and the index needs more cells and more empty-ring checks. We use H3 resolution 8 (cell edge about 0.46 km) for 20,000 points over a city-sized area; finer resolutions were faster in our tests (see above), at the cost of more cells in the index.
- **Clustered data** weakens a fixed-size grid. Adaptive structures such as a quadtree or k-d tree handle dense areas better.
- **Stopping rule:** the distance bound uses a safety factor (0.8) because hexagon sizes vary slightly across the map. It was checked against brute force in our tests, but it is not a formal proof for every location, and we do not handle H3 pentagon cells or locations near the poles.
- **Simulated data and a free-tier server:** timings in the deployed app are indicative only.
- **Concurrency:** the API handles one search at a time so that the distance-calculation counter stays accurate.

## Answers to the common questions
- **How is the cell size chosen?** By measurement: we vary the resolution and compare query time (see above). Too large means many points per cell, too small means many empty cells to walk through.
- **What if the query cell has fewer than k places?** We expand to the next ring and repeat. We stop when we have k candidates and the k-th best distance is below the minimum distance of any unvisited ring, or when every occupied cell has been visited.
- **What if all locations are clustered?** Query time rises because the occupied cells hold many places. The fix is an adaptive index (quadtree or k-d tree) or a finer resolution in dense areas.

## Team
- **Shalini Balla:** benchmarking and analysis, backend API, deployment, integration
- **Ch Srijith:** H3 index and H3 search algorithm
- **Mohd Salman:** frontend UI

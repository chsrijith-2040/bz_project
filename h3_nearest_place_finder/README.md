# H3 Nearest Place Finder

## Install
```bash
python -m venv venv
```
Windows:
```bash
venv\Scripts\activate
```
macOS/Linux:
```bash
source venv/bin/activate
```
Then:
```bash
pip install -r requirements.txt
streamlit run main.py
```

## Modules
- `main.py`: Streamlit interface and benchmark.
- `data_loader.py`: Loads and validates CSV places.
- `build_h3_index.py`: Maps each place to an H3 cell.
- `h3_search.py`: Expands H3 disks and searches matching categories.
- `distance.py`: Great-circle distance in kilometres.
- `brute_force.py`: Baseline nearest-place search.
- `sample_data.csv`: Synthetic testing records.

## Search correctness
The H3 search expands disks until every occupied H3 cell in the index has been visited.
Therefore, it can return the exact nearest K places from the complete indexed dataset.
A fixed number of rings would only guarantee results within that searched area.

## Complexity
Index building is O(N) average time and O(N) storage.
Brute force sorts matching records: O(N log N) worst case.
H3 query time depends on cells expanded and candidates examined; sorting C matches costs O(C log C).
Exact H3 search can still inspect all N places in the worst case. H3 does not guarantee a speedup.

The sample CSV is synthetic. Connect a trusted source such as OpenStreetMap/Overpass for
real-world places and follow its usage policies and rate limits.

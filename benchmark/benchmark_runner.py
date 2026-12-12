"""Benchmark: naive linear scan vs square grid vs H3 hexagon index.

Run:  python benchmark_runner.py            (full, ~1-2 min)
      python benchmark_runner.py --quick    (small smoke test)
Results (CSV + PNG charts) are written to results/.
"""
import argparse
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from adapters import build_methods
from data_gen import make_points, make_queries

K = 5
DEFAULT_CELL_DEG = 0.005   # ~550 m square cells
DEFAULT_H3_RES = 8         # ~0.46 km hexagon edge
OUT = "results"


def avg_ms(fn, queries, k):
    """Average milliseconds per query (1 untimed warm-up call first)."""
    fn(queries[0][0], queries[0][1], k)
    t = time.perf_counter()
    for lat, lng in queries:
        fn(lat, lng, k)
    return (time.perf_counter() - t) / len(queries) * 1000


def verify(methods, queries, k):
    """Correctness first: every index must return exactly the same ids as naive."""
    for lat, lng in queries:
        want = [p[0] for p in methods["naive"](lat, lng, k)]
        for name in ("grid", "h3", "team_h3"):
            if name in methods:
                got = [p[0] for p in methods[name](lat, lng, k)]
                assert got == want, f"{name} disagrees with naive at {(lat, lng)}"


TEAM_QUERIES = 20  # Person 1's search can be slow, so time it on fewer queries


def run_case(n, cell_deg, h3_res, clustered, m, naive_ms=None, team=False):
    pts = make_points(n, clustered=clustered)
    queries = make_queries(m)
    methods, builds, label = build_methods(pts, cell_deg, h3_res, with_team_h3=team)
    verify(methods, queries[:20], K)
    if naive_ms is None:
        naive_ms = avg_ms(methods["naive"], queries, K)
    grid_ms = avg_ms(methods["grid"], queries, K)
    h3_ms = avg_ms(methods["h3"], queries, K)
    row = {
        "n": n, "clustered": clustered, "cell_deg": cell_deg, "h3_res": h3_res,
        "naive_ms": naive_ms, "grid_ms": grid_ms, "h3_ms": h3_ms,
        "grid_speedup": naive_ms / grid_ms, "h3_speedup": naive_ms / h3_ms,
        "grid_build_ms": builds["grid"], "h3_build_ms": builds["h3"], "grid_impl": label,
    }
    if "team_h3" in methods:  # Person 1's H3 search, timed as-is
        row["team_h3_ms"] = avg_ms(methods["team_h3"], queries[:TEAM_QUERIES], K)
        row["team_h3_speedup"] = naive_ms / row["team_h3_ms"]
    return row


def save(df, name):
    os.makedirs(OUT, exist_ok=True)
    df.to_csv(f"{OUT}/results_{name}.csv", index=False)
    print(f"\n== {name} ==")
    cols = [c for c in df.columns if c != "grid_impl"]
    print(df[cols].round(3).to_string(index=False))


def main(quick):
    sizes = (1000, 3000) if quick else (1000, 5000, 20000)
    big = sizes[-1]
    m = 30 if quick else 100
    cells = (0.002, 0.005, 0.02) if quick else (0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.1)
    resolutions = (7, 8, 9) if quick else (6, 7, 8, 9, 10)

    # Experiment 1: dataset size (the headline result)
    e1 = pd.DataFrame([run_case(n, DEFAULT_CELL_DEG, DEFAULT_H3_RES, False, m, team=True) for n in sizes])
    save(e1, "size")

    # Experiment 2: cell size / H3 resolution (reuse the naive time: same data, same queries)
    naive_big = e1.loc[e1.n == big, "naive_ms"].iloc[0]
    e2a = pd.DataFrame([run_case(big, c, DEFAULT_H3_RES, False, m, naive_big) for c in cells])
    e2b = pd.DataFrame([run_case(big, DEFAULT_CELL_DEG, r, False, m, naive_big) for r in resolutions])
    save(e2a[["n", "cell_deg", "naive_ms", "grid_ms", "grid_speedup", "grid_build_ms"]], "cell_size")
    save(e2b[["n", "h3_res", "naive_ms", "h3_ms", "h3_speedup", "h3_build_ms"]], "h3_resolution")

    # Experiment 3: evenly spread vs clustered points
    e3 = pd.DataFrame([run_case(big, DEFAULT_CELL_DEG, DEFAULT_H3_RES, c, m, team=True) for c in (False, True)])
    save(e3, "clustering")

    # Charts
    lines = ["naive_ms", "grid_ms", "h3_ms"] + (["team_h3_ms"] if "team_h3_ms" in e1 else [])
    ax = e1.plot(x="n", y=lines, marker="o", logy=True,
                 title=f"Query time vs dataset size (k={K})")
    ax.set_ylabel("ms per query (log scale)"); plt.tight_layout()
    plt.savefig(f"{OUT}/speedup.png", dpi=150); plt.close()

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    e2a.plot(x="cell_deg", y="grid_ms", marker="o", logx=True, ax=axes[0], title="Square grid: cell size (deg)")
    e2b.plot(x="h3_res", y="h3_ms", marker="o", ax=axes[1], title="H3: resolution")
    for a in axes: a.set_ylabel("ms per query")
    plt.tight_layout(); plt.savefig(f"{OUT}/cell_size.png", dpi=150); plt.close()

    bars = ["grid_ms", "h3_ms"] + (["team_h3_ms"] if "team_h3_ms" in e3 else [])
    ax = e3.assign(data=["uniform", "clustered"]).plot.bar(
        x="data", y=bars, rot=0, title=f"Uniform vs clustered (n={big})")
    ax.set_ylabel("ms per query"); plt.tight_layout()
    plt.savefig(f"{OUT}/clustering.png", dpi=150); plt.close()

    last = e1.iloc[-1]
    print(f"\nHEADLINE ({last.grid_impl}): at n={int(last.n)}, grid is {last.grid_speedup:.1f}x "
          f"and H3 is {last.h3_speedup:.1f}x faster than the naive scan.")
    if "team_h3_speedup" in last:
        print(f"Team H3 search (Person 1, as written): {last.team_h3_speedup:.2f}x vs naive.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    main(ap.parse_args().quick)

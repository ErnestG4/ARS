"""T08 (PATTERNS.md A7): the null exceedance rate implied by a site's draw count, SD convention and threshold.

x and N null draws iid N(0,1); z = (x - mean(null)) / std(null, ddof). 10^6 replicates per configuration,
drawn in chunks (memory-bounded), seed 20261019 mixed with the configuration. RED if the rate > 0.05.
Witnesses (must split, or the run is void):
  W1  simulation within 5 SE of the exact Student-t rate at N=12, ddof 0, c=2, one-sided;
  W2  N=4, ddof 0, c=2, one-sided must be RED;  W3  N=1000, ddof 0, c=2, one-sided must be GREEN.
Exact rate: with s1 the ddof-1 sd, (x - m)/s1 * sqrt(N/(N+1)) ~ t_{N-1}, and s_ddof = s1*sqrt((N-1)/(N-ddof)).
Usage: t08_exceedance.py --witness | t08_exceedance.py <configs.json>  (list of {id, n_draws, ddof, threshold, sided})
"""
import json
import sys
import zlib

import numpy as np
from scipy import stats

SEED, REPS, BAR = 20261019, 1_000_000, 0.05
CHUNK_ELEMS = 20_000_000


def exact(n, ddof, c, sided):
    c1 = c * np.sqrt((n - 1) / (n - ddof))
    p = stats.t.sf(c1 * np.sqrt(n / (n + 1)), n - 1)
    return float(2 * p if sided == "two" else p)


def simulate(n, ddof, c, sided, reps=REPS):
    g = np.random.default_rng([SEED, n, ddof, zlib.crc32(f"{c}|{sided}".encode())])
    per = max(1, CHUNK_ELEMS // (n + 1))
    hits, done = 0, 0
    while done < reps:
        m = min(per, reps - done)
        null = g.standard_normal((m, n))
        x = g.standard_normal(m)
        z = (x - null.mean(axis=1)) / null.std(axis=1, ddof=ddof)
        hits += int(np.count_nonzero(np.abs(z) > c if sided == "two" else z > c))
        done += m
    rate = hits / reps
    return rate, float(np.sqrt(rate * (1 - rate) / reps))


def run(cfg):
    rate, se = simulate(cfg["n_draws"], cfg["ddof"], cfg["threshold"], cfg["sided"])
    ex = exact(cfg["n_draws"], cfg["ddof"], cfg["threshold"], cfg["sided"])
    return {**cfg, "rate": rate, "se": se, "exact": ex, "outcome": "RED" if rate > BAR else "GREEN"}


def witness():
    w1 = run({"id": "W1", "n_draws": 12, "ddof": 0, "threshold": 2.0, "sided": "one"})
    w1_ok = abs(w1["rate"] - w1["exact"]) <= 5 * w1["se"]
    w2 = run({"id": "W2", "n_draws": 4, "ddof": 0, "threshold": 2.0, "sided": "one"})
    w3 = run({"id": "W3", "n_draws": 1000, "ddof": 0, "threshold": 2.0, "sided": "one"})
    ok = w1_ok and w2["outcome"] == "RED" and w3["outcome"] == "GREEN"
    return {"W1": w1, "W1_agrees_exact": w1_ok, "W2": w2, "W3": w3, "witnesses_hold": ok}


if __name__ == "__main__":
    if sys.argv[1] == "--witness":
        r = witness()
        print(json.dumps(r, indent=1))
        sys.exit(0 if r["witnesses_hold"] else 1)
    w = witness()
    if not w["witnesses_hold"]:
        sys.exit("VOID: T08 witnesses did not split")
    cfgs = json.load(open(sys.argv[1]))
    print(json.dumps({"witness": w, "sites": [run(c) for c in cfgs]}, indent=1))

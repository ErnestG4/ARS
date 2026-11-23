# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sizing for the zoo rerun of pvc S-psth on d_GUE and B (Will 2026-11-23, pvc item (b)). Committed before the rerun.

Will: "Rerun the zoo with enough exact draws and cells for the exactness check to reach its bar. Size it from a power
simulation that uses independent exact draws. Commit the power simulation and sizing before running. The rule is
unchanged." TOOLKIT 9.G addition: independent draws of the true process, never surrogate draws.

EXACT DRAWS USED. The first zoo run's pvc RATE pool: per cell, the oracle draws O_1..O_20, independent draws of that
cell's known rate-only process (gates/results/zoo_rate_surrogate/pvc_RATE.jsonl; 1,000 cells). No surrogate draw and
no S-vs-O comparison enters.

MODEL. A simulated dataset of N cells: cells resampled from the 1,000 with replacement (OSI kept with its cell). Each
cell gets 2M fresh Gaussian draws around its true mean, with its own within-cell sd (the sd of its 20 oracle draws).
The true mean is the 20-draw mean shrunk toward the grand mean by c = sqrt(var_between_true / var(means)), where
var_between_true = var(means) - mean(sd^2) / 20. That removes the 20-draw noise from the between-cell spread; rank
order with OSI is kept.

STATISTIC SIMULATED. Exactly the gate's EXACT arm (gates/zoo_rate_surrogate.criterion, the rule unchanged): K = 100
random M/M splits of the 2M draws, the fraction EQUIVALENT, and the arm passes if the fraction >= 0.95. Simulated
bootstraps use B = 300 (the gate uses 500 per split).
REQUIREMENT. P(EXACT arm passes) >= 0.95 for BOTH log d_GUE and B, over R = 40 simulated datasets per configuration.
VALIDATION FIRST. At the first run's size (N = 1000, M = 10) the simulation must give a mean split-fraction within 0.08
of the measured in-gate values (0.72 for log d_GUE, 0.69 for B). If it does not, the sizing is not used.
CHOICE. The cheapest passing configuration by reads, N (4M + 1) for the RATE pool (oracle 2M + 1, S M, W M) plus the
STRUCT witness at 500 (1 + M).

  python gates/zoo_rate_surrogate_sizing.py [WORKERS]   -> gates/results/zoo_rate_surrogate_b/SIZING.json
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "gates"))
OUT = R / "gates/results/zoo_rate_surrogate_b"
CONFIGS = [(1000, 10), (2000, 10), (3000, 10), (4000, 10), (2000, 15), (3000, 15), (1500, 20), (2000, 20)]
STATS = {"log_d_GUE": 0, "B": 1}
MEASURED = {"log_d_GUE": 0.72, "B": 0.69}
R_DATASETS, K_SPLITS, B_SIM = 40, 100, 300


def load():
    recs = [json.loads(l) for l in (R / "gates/results/zoo_rate_surrogate/pvc_RATE.jsonl").read_text().splitlines()
            if l.strip()]
    osi = np.array([r["osi"] for r in recs], float)
    O = np.array([r["O"] for r in recs], float)[:, 1:21, :]
    return osi, O


def one(args):
    stat, N, M, rep = args
    import zoo_rate_surrogate as Z
    osi, O = load()
    X = O[:, :, STATS[stat]]
    ok = np.isfinite(X).all(1)
    X, osi = X[ok], osi[ok]
    mu, sd = X.mean(1), X.std(1, ddof=1)
    vb = max(mu.var(ddof=1) - np.mean(sd ** 2) / X.shape[1], 0.0)
    c = np.sqrt(vb / mu.var(ddof=1))
    mu_t = mu.mean() + c * (mu - mu.mean())
    g = np.random.default_rng([20261123, stat == "B", N, M, rep])
    i = g.integers(0, len(mu), N)
    D = mu_t[i, None] + sd[i, None] * g.standard_normal((N, 2 * M))
    eq = []
    for _ in range(K_SPLITS):
        p = g.permutation(2 * M)
        eq.append(Z.criterion(D[:, p[:M]], D[:, p[M:]], osi[i], g, B=B_SIM)["equivalent"] is True)
    return stat, N, M, float(np.mean(eq)), float(c)


def main():
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    jobs = [(s, N, M, r) for s in STATS for N, M in CONFIGS for r in range(R_DATASETS)]
    with ProcessPoolExecutor(w) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    res = {}
    for s in STATS:
        for N, M in CONFIGS:
            f = np.array([r[3] for r in rows if r[0] == s and r[1] == N and r[2] == M])
            res.setdefault(f"N{N}_M{M}", {})[s] = dict(mean_fraction=float(f.mean()),
                                                       P_arm_passes=float(np.mean(f >= 0.95)), datasets=len(f))
    val = {s: abs(res["N1000_M10"][s]["mean_fraction"] - MEASURED[s]) <= 0.08 for s in STATS}
    cost = {k: int(N * (4 * M + 1) + 500 * (1 + M)) for k, (N, M) in zip(res, CONFIGS)}
    passing = [k for k in res if all(res[k][s]["P_arm_passes"] >= 0.95 for s in STATS)]
    choice = min(passing, key=lambda k: cost[k]) if passing and all(val.values()) else None
    out = dict(what=__doc__.split("\n")[0], requirement="P(EXACT arm passes) >= 0.95 for log d_GUE and B",
               validation=dict(measured=MEASURED, simulated={s: res["N1000_M10"][s]["mean_fraction"] for s in STATS},
                               within_0_08=val),
               configs=res, reads=cost, passing=passing, choice=choice, R_datasets=R_DATASETS, K_splits=K_SPLITS,
               B_sim=B_SIM)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "SIZING.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(dict(validation=out["validation"], passing=passing, choice=choice,
                          table={k: {s: v[s]["P_arm_passes"] for s in STATS} for k, v in res.items()}), indent=1))


if __name__ == "__main__":
    main()

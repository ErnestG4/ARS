"""Reconcile G2-class D16 (Hawkes 0.5 read Poisson 191/1000) with the diagnostic hawkes_power (29/200 = 14.5% at
N = 2000). Committed before it runs. Differences tested one at a time on the same trains:
  gen   g2_class.hawkes vs negatives.hawkes on identical seeds (identical trains expected)
  calA  the gate's calibration: G3-D16 per-bin variances and Poisson radius (500 replicates)
  calB  the diagnostic's own Poisson calibration (300 replicates, stream diag.hawkes_power.P)
  trA   the gate's 1000 validation trains (stream G2.class.hawkes0.5, validation seeds)
  trB   the diagnostic's 200 trains (stream diag.hawkes_power.H)
Reported: acceptance (Poisson label / d_Poisson <= radius) for every (trains, calibration) pair, with Wilson 95%
intervals, and trA's first 200."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import g2_class as G1  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import unfold, verdict  # noqa: E402


def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 4), round(c + h, 4)]


def binned(t):
    u = unfold.local_unfold(t, sigma_u=50)
    return verdict.binned_S_d16(u.x, u.f_min)


same = all(np.array_equal(G1.hawkes(0.5, C.rng("rec", r)), Ng.hawkes(2000, C.rng("rec", r), 0.5)) for r in range(20))
g3 = json.loads((C.RESULTS / "G3.regression" / "result.json").read_text())
calA = dict(v=np.array(g3["v2"]["radii"]["Poisson"]["v"]), radius=g3["v2"]["radii"]["Poisson"]["d_accept"])
P = [binned(Ng.poisson(2000, C.rng("diag.hawkes_power.P", 2000, r))) for r in range(300)]
calB = verdict.calibrate_d16(np.array([b for _, b in P]), P[0][0], "Poisson")
trA = [binned(G1.hawkes(0.5, C.rng("G2.class.hawkes0.5", r, validation=True))) for r in range(1000)]
trB = [binned(Ng.hawkes(2000, C.rng("diag.hawkes_power.H", 2000, r), 0.5)) for r in range(200)]


def acc(trains, cal):
    k = sum(verdict.distances_d16(b, s, {"Poisson": cal})["Poisson"] <= cal["radius"] for b, s in trains)
    return dict(k=int(k), n=len(trains), rate=round(k / len(trains), 4), wilson95=wilson(k, len(trains)))


out = dict(generators_identical=bool(same), radius_calA=calA["radius"], radius_calB=calB["radius"],
           trA_calA=acc(trA, calA), trA_calB=acc(trA, calB), trB_calA=acc(trB, calA), trB_calB=acc(trB, calB),
           trA200_calA=acc(trA[:200], calA))
(C.RESULTS / "diagnostics" / "reconcile_hawkes.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))

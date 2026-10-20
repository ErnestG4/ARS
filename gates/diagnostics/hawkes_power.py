"""Diagnostic (not a gate; reported only): does the Poisson acceptance of Hawkes(branching 0.5, decay 5) fall with N
under the D16 readout? Poisson D16 calibration at each N from 300 Poisson replicates; 200 Hawkes replicates read.
Seeds: diagnostic stream 'diag.hawkes_power' (disjoint from every gate)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import unfold, verdict  # noqa: E402


def binned(t):
    u = unfold.local_unfold(t, sigma_u=50)
    return verdict.binned_S_d16(u.x, u.f_min)


out = {}
for n in (2000, 4000, 8000):
    P = [binned(Ng.poisson(n, C.rng("diag.hawkes_power.P", n, r))) for r in range(300)]
    bins = P[0][0]
    cal = verdict.calibrate_d16(np.array([b for _, b in P]), bins, "Poisson")
    acc = 0
    for r in range(200):
        b2, Sb = binned(Ng.hawkes(n, C.rng("diag.hawkes_power.H", n, r), 0.5))
        d = verdict.distances_d16(b2, Sb, {"Poisson": cal})["Poisson"]
        acc += d <= cal["radius"]
    out[n] = dict(poisson_accepts_hawkes=acc / 200, radius=cal["radius"])
    print(n, out[n], flush=True)
(C.RESULTS / "diagnostics").mkdir(parents=True, exist_ok=True)
(C.RESULTS / "diagnostics" / "hawkes_power.json").write_text(json.dumps(out, indent=1) + "\n")

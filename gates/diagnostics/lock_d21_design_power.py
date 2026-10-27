"""Reported only (no rule). G2.lock.D21 FAIL attribution: how often can the D21 gate PASS when it is exactly right?
Null of exchangeability: every calibrator and validation family is drawn from ONE continuous distribution (uniform
ranks), so every threshold is exactly calibrated in expectation. Gate structure as committed: per calibration set,
c* = max over 3 families of the q99 of 1,000; 2,000 validation draws per family; a row passes iff k/n <= 0.015 and
Wilson 99% upper <= 0.02; PASS iff all 6 rows (3 families x 2 sets) pass. Also: the same at 1-set (D20-like, 2
families) and per row. 20,000 simulated gates, seed [20261027, 7]. Also the banked q99 spread across the D21 sets."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


n_val = 2000
kmax = max(k for k in range(0, 100) if k / n_val <= 0.015 and wilson_hi(k, n_val) <= 0.02)
g = np.random.default_rng([20261027, 7])
S = 20000
row_pass = gate6 = gate_d20 = 0
for _ in range(S):
    passes = []
    for s in range(2):
        cs = max(np.quantile(g.uniform(size=1000), 0.99) for _ in range(3))
        passes.append([np.sum(g.uniform(size=n_val) > cs) <= kmax for _ in range(3)])
    row_pass += passes[0][0]
    gate6 += all(all(p) for p in passes)
    cs = max(np.quantile(g.uniform(size=1000), 0.99) for _ in range(2))
    gate_d20 += all(np.sum(g.uniform(size=n_val) > cs) <= kmax for _ in range(3))
out = dict(k_max_at_2000=kmax, p_row_pass=row_pass / S, p_gate_D21_pass=gate6 / S, p_gate_D20_like_pass=gate_d20 / S,
           simulated_gates=S)
r = json.loads((C.RESULTS / "G2.lock.D21" / "result.json").read_text())
out["banked_q99_by_set"] = {w: v["q99"] for w, v in r["calibrations"].items()}
(C.RESULTS / "diagnostics" / "lock_d21_design_power.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))


def grid():
    """Successor designs (reported only): P(PASS | exact) for the D21 structure (2 sets x 3 families, max-of-3
    threshold) over calibration size and threshold quantile; order statistics drawn as Beta, exceedances Binomial."""
    gg = np.random.default_rng([20261027, 8])
    res = {}
    for n_cal in (1000, 2000, 5000):
        for qq in (0.99, 0.995, 0.999):
            kq = int(np.ceil(qq * n_cal))
            S2 = 20000
            u = gg.beta(kq, n_cal + 1 - kq, size=(S2, 2, 3)).max(axis=2)        # threshold quantile per set
            k = gg.binomial(n_val, 1 - u[:, :, None], size=(S2, 2, 3))
            res[f"n_cal={n_cal} q={qq}"] = dict(p_pass=float(np.mean(np.all(k <= kmax, axis=(1, 2)))),
                                                 mean_val_rate=float(np.mean(k) / n_val))
    return res


if __name__ == "__main__":
    out["successor_grid"] = grid()
    (C.RESULTS / "diagnostics" / "lock_d21_design_power.json").write_text(json.dumps(out, indent=1) + "\n")
    for k_, v in out["successor_grid"].items():
        print(k_, v)

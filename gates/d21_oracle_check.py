"""D21 diagnostic, known-answer checks of its new code paths (synthetic only). Committed before it runs.

KA1  sf.structure_factor_rate_fn with a constant rate lam = (N - 1)/T (integral = lam H_j(f)) reproduces
     sf.structure_factor's DC subtraction: max relative difference < 1e-9 (Poisson train, N = 2000, 300 frequencies).
KA2  negatives.sched_rate_integral (closed form) against a trapezoid sum of sched_rate on a fine grid (dt = 1/4096 s,
     plus both sides of every presentation edge): the first 40 presentations of session 754312389, the record from
     the first start to the 40th stop, 200 frequencies in [0.01, 2] Hz, K = 5, pref = 37 deg. Required: max |difference|
     <= 1e-4 x max |closed form|.
KA3  negatives.tile_schedule(sc, k), k = 2, 4: every (orientation, TF) condition has exactly k x its presentations, the
     copies do not overlap, and lam_loo_grid runs on a train from the tiled schedule.
Pass iff all three hold. Seeds: base 20261027, words "D21.check.*".
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import sf  # noqa: E402

GATE = "D21.oracle.check"
BASE = 20261027


def main():
    out = {"gate": GATE, "seed_base": BASE}
    g = C.rng("D21.check.ka1", 0, base=BASE)
    x = Ng.poisson(2000, g)
    f = np.linspace(0.003, 0.5, 300)
    x0, T = float(x[0]), float(x[-1] - x[0])
    lam = (x.size - 1) / T
    S1 = sf.structure_factor(x, f, K=5)
    S2 = sf.structure_factor_rate_fn(x, f, lambda ff, a, b, k: lam * sf.taper_transforms(ff, a, b, k), K=5)
    ka1 = float(np.max(np.abs(S1 - S2) / S1))
    out["KA1_max_rel_diff"] = ka1

    sc = Ng.schedule("session_754312389")
    sub = {k: (v[:40] if isinstance(v, np.ndarray) else v) for k, v in sc.items()}
    x0, T = float(sub["start"][0]), float(sub["stop"][39] - sub["start"][0])
    grid = np.concatenate([np.arange(x0, x0 + T, 1 / 4096), [x0 + T], sub["start"], sub["start"] - 1e-9,
                           sub["stop"], sub["stop"] - 1e-9])
    grid = np.unique(grid[(grid >= x0) & (grid <= x0 + T)])
    lamg = Ng.sched_rate(sub, 37.0, grid)
    f = np.linspace(0.01, 2.0, 200)
    hg = sf.taper_values(grid, x0, T, 5)
    d = np.diff(grid)
    w = np.empty(grid.size)
    w[0], w[-1] = d[0] / 2, d[-1] / 2
    w[1:-1] = (d[:-1] + d[1:]) / 2
    trap = np.empty((5, f.size), complex)
    for i in range(0, f.size, 20):
        pg = np.exp(-2j * np.pi * sf.frac_phase(f[i:i + 20], grid))
        trap[:, i:i + 20] = (hg * (lamg * w)[None, :]) @ pg.T
    closed = Ng.sched_rate_integral(sub, 37.0)(f, x0, T, 5)
    ka2 = float(np.max(np.abs(closed - trap)) / np.max(np.abs(closed)))
    out["KA2_max_diff_over_max"] = ka2

    ka3 = True
    base_n = Counter(zip(np.nan_to_num(sc["ori"], nan=-1), np.nan_to_num(sc["tf"], nan=-1)))
    for k in (2, 4):
        tk = Ng.tile_schedule(sc, k)
        n = Counter(zip(np.nan_to_num(tk["ori"], nan=-1), np.nan_to_num(tk["tf"], nan=-1)))
        ka3 &= all(n[c] == k * m for c, m in base_n.items()) and len(n) == len(base_n)
        o = np.argsort(tk["start"])
        ka3 &= bool(np.all(tk["start"][o][1:] >= tk["stop"][o][:-1]))
        t, _ = Ng.sched_train(tk, C.rng("D21.check.ka3", k, base=BASE))
        gr, lm = Ng.lam_loo_grid(tk, t, 2.0)
        ka3 &= bool(np.all(np.isfinite(lm)) and gr[0] <= t[0] and gr[-1] >= t[-1])
    out["KA3"] = bool(ka3)
    ok = ka1 < 1e-9 and ka2 <= 1e-4 and ka3
    out.update(passed=bool(ok), outcome="PASS" if ok else "FAIL")
    print(out["outcome"], ka1, ka2, ka3, C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

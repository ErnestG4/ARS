# SPDX-License-Identifier: AGPL-3.0-or-later
"""L13 β 0.60 candidate (Will, 2026-11-05; recorded only, no test): K/k* for every L13 slice cell. Desk arithmetic; no
angle data.

L13's slices (`L13_REPORT.md`, "Slices"): nine consecutive disjoint slices j = 0..8 of n = 227,524,967 rows (RQ1's 10¹⁰
matched n), K = round((2n)^β) at β 0.40 / 0.45 / 0.55 / 0.60. Slice j holds a field's split primes number j·n+1 …
(j+1)·n, an annulus of norms [X_j, X_{j+1}).
- Boundaries: split primes are half of all primes asymptotically, so X_j = li⁻¹(c·2jn) with c fixed so that X_1 = 10¹⁰
  exactly (n is ℤ[√2]'s count below 10¹⁰). Approximate, about 0.1% in X (0.05% in k*). The median norm of slice j is
  li⁻¹(c·2(j + ½)n).
- k*(X) = 4π√X/(w√|D|): ℤ[i] (w 4, |D| 4) and ℤ[ω] (w 6, |D| 3), derived (FN1_L18C_DESK.md (b)). ℤ[√2] by ANALOGY
  only: k* = 2π·k_sat = 2R√X/√8, R = log(1 + √2) (the angle lives in a hyperbolic region; not derived).
- For an annulus the threshold K grows with radius, so K/k* is given at the inner, median and outer norm (slice 0's
  inner norm is 0, so its inner value is undefined).
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python rq1_l13_kstar.py OUT_REL
"""
import json, math, os, sys

from scipy.special import expi
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import safeio
safeio.enforce()

n = 227_524_967
BETAS = [0.40, 0.45, 0.55, 0.60]
R2 = math.log(1 + math.sqrt(2))
KS = {"zs2 (analogy)": lambda X: 2 * R2 * math.sqrt(X) / math.sqrt(8),
      "zi": lambda X: 4 * math.pi * math.sqrt(X) / (4 * 2),
      "zw": lambda X: 4 * math.pi * math.sqrt(X) / (6 * math.sqrt(3))}


def li(x):
    return float(expi(math.log(x)))


def li_inv(y):
    return brentq(lambda x: li(x) - y, 10.0, 1e14, xtol=1e-3, rtol=1e-15)


def main(out):
    c = li(1e10) / (2 * n)
    Xb = [0.0] + [li_inv(c * 2 * j * n) for j in range(1, 10)]
    Xm = [li_inv(c * 2 * (j + 0.5) * n) for j in range(9)]
    res = dict(label="L13 slice cells: K/k* (desk; zs2 by analogy)", n=n, boundaries=Xb, medians=Xm, cells={})
    for b in BETAS:
        K = int(round((2 * n) ** b))
        for fl, ks in KS.items():
            rows = []
            for j in range(9):
                rows.append(dict(slice=j, X_in=Xb[j], X_mid=Xm[j], X_out=Xb[j + 1],
                                 K_over_kstar_in=(K / ks(Xb[j])) if Xb[j] > 0 else None,
                                 K_over_kstar_mid=K / ks(Xm[j]), K_over_kstar_out=K / ks(Xb[j + 1])))
            res["cells"][f"{b:.2f} {fl}"] = dict(K=K, slices=rows)
            mids = [r["K_over_kstar_mid"] for r in rows]
            outs = [r["K_over_kstar_out"] for r in rows]
            print(f"beta {b:.2f} K {K:7d} {fl:14s} K/k* (median norm) slice0 {mids[0]:.3f} slice8 {mids[-1]:.3f}; "
                  f"outer slice0 {outs[0]:.3f} slice8 {outs[-1]:.3f}")
    print("boundaries X_1 %.4g X_9 %.4g" % (Xb[1], Xb[9]))
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

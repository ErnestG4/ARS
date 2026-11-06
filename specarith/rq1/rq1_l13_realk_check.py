# SPDX-License-Identifier: AGPL-3.0-or-later
"""Desk check for the ℤ[√2] lattice-resolution scale (Will, 2026-11-05 evening; desk only, no archive data).

Derived scale (L13_REALQ_KSTAR_DESK.md): k*_ℝ = 2 log ε · √X · √(1/|D|) = log(1 + √2)·√(X/2) ≈ 0.6232√X for ℤ[√2]
(D = 8), in the archive's angle θ = log|α/α′|/(2 log ε) mod 1. This script computes |S_k|²/n for ALL lattice points
(not primes) of norm 0 < |N α| ≤ X, one per unit class, and for ℤ[i]'s lattice points with k* = (π/2)√X (derived,
FN1_L18C_DESK.md (b)) as the known case, and prints the median of |S_k|²/n in bins of k/k*. Two X (10⁶, 4·10⁶)
test the √X scaling. Reads no prime data.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python rq1_l13_realk_check.py OUT_REL
"""
import json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import safeio
safeio.enforce()

EPS = 1 + math.sqrt(2)
LE = math.log(EPS)
EDGES = [0.3, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.35, 1.5, 2.0]


def theta_zs2(X):
    out = []
    B = int(math.sqrt(X) * EPS * 2) + 5
    a = np.arange(-3 * B, 3 * B + 1, dtype=np.float64)
    for b in range(-B, B + 1):
        al = a + b * math.sqrt(2); ap = a - b * math.sqrt(2)
        n = np.abs(al * ap)
        m = (n > 0) & (n <= X) & (al > 0)
        r = np.abs(al[m] / ap[m])
        m2 = (r >= 1) & (r < EPS ** 2)               # one fundamental domain of the unit action
        out.append(np.log(r[m2]) / (2 * LE))
    return np.concatenate(out)


def theta_zi(X):
    R = int(math.sqrt(X)) + 1
    a, b = np.meshgrid(np.arange(1, R + 1), np.arange(0, R + 1))
    a = a.ravel(); b = b.ravel()
    m = a * a + b * b <= X
    return 4 * np.arctan2(b[m], a[m]) / (2 * math.pi)


def table(th, ks):
    kk = np.unique(np.geomspace(1, 2.2 * ks, 600).astype(int))
    s = np.array([abs(np.exp(2j * math.pi * k * th).sum()) ** 2 / len(th) for k in kk])
    rows = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        sel = (kk / ks >= lo) & (kk / ks < hi)
        rows.append(dict(lo=lo, hi=hi, n_k=int(sel.sum()), median=float(np.median(s[sel])) if sel.any() else None))
    return rows


def main(out):
    res = dict(label="lattice-point |S_k|^2/n vs k/k* (desk; all lattice points, no primes)", edges=EDGES, runs={})
    for X in (1e6, 4e6):
        for name, th, ks in (("zs2", theta_zs2(X), LE * math.sqrt(X / 2)), ("zi", theta_zi(X), math.pi / 2 * math.sqrt(X))):
            res["runs"][f"{name} X={X:.0e}"] = dict(n=int(len(th)), k_star=ks, bins=table(th, ks))
            print(name, f"X={X:.0e}", "n", len(th), "k* %.1f" % ks)
            for r in res["runs"][f"{name} X={X:.0e}"]["bins"]:
                print("   k/k* [%.2f, %.2f)  median |S|^2/n %.3g" % (r["lo"], r["hi"], r["median"]))
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

# SPDX-License-Identifier: AGPL-3.0-or-later
"""CS08 errata packet, support S3 (internal consistency), as committed in ERRATA_CS08_DESIGN.md.

E1 (A*'s local factor). The paper's own definition of the local factor (eqs. Azeta, Aptheta), Z_p(B⁻, A⁻; A, B)·∫₀¹𝒜_{p,θ}dθ,
tends to 1 as p → ∞ (every z-factor does, uniformly in θ); a closed form of it must do the same (the paper does not
state convergence; ERRATA_CS08_DESIGN.md, correction). For each of 32 relabelings of the shifts (16 sign patterns of (a₁, a₂, b₁, b₂),
with and without swapping A and B) and three points, the printed factor p^{−Σ}·pref·(1 + T₁ + T₂) and the corrected
p^{−Σ}·pref·(1 − T₁ − T₂) are evaluated on 2000 primes above 10⁶ and 2000 above 10⁹. Holds iff, for every relabeling and
point, the printed median |f_p − 1| > 0.1 at p > 10⁹ while the corrected max |f_p − 1| < 1e-6 there. The printed
factor's limit 2p^{−Σ} − 1 is checked beside it.

E2 (J₁₃'s prime-sum sign). Positivity: a 4-point density must be ≥ 0 (CS08's Σ over distinct zeros of f ≥ 0 equals
∫ R f + O(T^{1/2+ε})). Printed and corrected ρ₄(0, y, a, b) on a near-coincidence grid at ℓ = 8, 12, 16, 20, 30
(cs4fast.FastZeta, p ≤ 10⁵). The evaluator floor is the largest |fast − cs4ref| (50 digits, both at p ≤ 10⁴) at the
10 grid nodes with the smallest |ρ₄ corrected| at each ℓ. Holds iff the printed minimum < −10·floor at every
ℓ ∈ {12, 16, 20, 30} and the corrected minimum ≥ −floor at ℓ ∈ {16, 20, 30}.

  python s3_internal.py e1 OUT.json
  python s3_internal.py e2one ELL PART.json        (one ℓ; Amendment 1)
  python s3_internal.py e2merge OUT.json PART…      (the pass rule)
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cs4"))
sys.path.insert(0, os.path.join(HERE, "..", "ph2"))
sys.path.insert(0, os.path.join(HERE, "..", "ph2r2"))
sys.path.insert(0, HERE)


def primes_above(lo, count):
    """The first `count` primes > lo (segmented sieve, numpy)."""
    out, start, width = [], int(lo) + 1, 50 * count
    while len(out) < count:
        seg = np.ones(width, bool)
        lim = math.isqrt(start + width) + 1
        small = np.ones(lim + 1, bool)
        small[:2] = False
        for i in range(2, math.isqrt(lim) + 1):
            if small[i]:
                small[i * i::i] = False
        for q in np.flatnonzero(small):
            first = max(q * q, ((start + q - 1) // q) * q)
            seg[first - start::q] = False
        out.extend((np.flatnonzero(seg) + start).tolist())
        start += width
    return np.array(out[:count], dtype=float)


def local_factors(p, a1, a2, b1, b2):
    """(printed, corrected, printed's limit) local factors of A* at the primes p (complex shifts)."""
    lp = np.log(p)
    P = lambda e: np.exp(complex(e) * lp)
    zp = lambda e: 1 / (1 - P(-e))
    Zp = lambda X, Y: np.prod([1 / zp(1 + u + v) for u in X for v in Y], axis=0)
    A_, B_ = (a1, a2), (b1, b2)
    mA, mB = (-a1, -a2), (-b1, -b2)
    pref = Zp(A_, B_) * Zp(mA, mB) / (Zp(A_, mA) * Zp(B_, mB))
    T1 = zp(1 - a1 - b1) * zp(1 - a2 - b1) * zp(b2 - b1) / (zp(1) * zp(-a1 - b1) * zp(-a2 - b1) * zp(1 + b2 - b1))
    T2 = zp(1 - a1 - b2) * zp(1 - a2 - b2) * zp(b1 - b2) / (zp(1) * zp(-a1 - b2) * zp(-a2 - b2) * zp(1 + b1 - b2))
    w = pref * P(-(a1 + a2 + b1 + b2))
    return w * (1 + T1 + T2), w * (1 - T1 - T2), 2 * P(-(a1 + a2 + b1 + b2)) - 1


POINTS_E1 = [(0.13j, -0.21j, 0.31j, -0.17j), (0.40j, 0.05j, -0.25j, 0.33j),
             (0.05 + 0.13j, 0.04 - 0.21j, 0.06 + 0.31j, 0.03 - 0.17j)]


def run_e1(out):
    ps = {"1e6": primes_above(1e6, 2000), "1e9": primes_above(1e9, 2000)}
    rows, ok = [], True
    for k, pt in enumerate(POINTS_E1):
        for swap in (False, True):
            for s in range(16):
                sg = [1 - 2 * ((s >> i) & 1) for i in range(4)]
                v = [sg[i] * pt[i] for i in range(4)]
                if swap:
                    v = [v[2], v[3], v[0], v[1]]
                row = dict(point=k, swap=swap, signs=sg)
                for name, p in ps.items():
                    pr, co, lim = local_factors(p, *v)
                    row[name] = dict(printed_median_dev=float(np.median(np.abs(pr - 1))),
                                     printed_minus_limit_max=float(np.max(np.abs(pr - lim))),
                                     corrected_max_dev=float(np.max(np.abs(co - 1))))
                hold = row["1e9"]["printed_median_dev"] > 0.1 and row["1e9"]["corrected_max_dev"] < 1e-6
                row["holds"] = hold
                ok &= hold
                rows.append(row)
    summ = dict(n=len(rows), holds_all=ok,
                printed_median_dev_min_1e9=min(r["1e9"]["printed_median_dev"] for r in rows),
                corrected_max_dev_max_1e9=max(r["1e9"]["corrected_max_dev"] for r in rows),
                printed_minus_limit_max_1e9=max(r["1e9"]["printed_minus_limit_max"] for r in rows))
    json.dump(dict(support="S3-E1", summary=summ, rows=rows), open(out, "w"), indent=1)
    print(json.dumps(summ, indent=1))
    return 0


YS = [0.005, 0.01, 0.02, 0.05, 0.1, 0.15, 0.2]
ELLS = [8.0, 12.0, 16.0, 20.0, 30.0]


def grid():
    pts = []
    for y in YS:
        for a in np.arange(0.2, 2.01, 0.1):
            for b in np.arange(a + 0.1, 3.01, 0.1):
                pts.append((0.0, y, round(float(a), 2), round(float(b), 2)))
    return np.array(pts)


def run_e2_one(ell, out, nref=10, ntrunc=50):
    """One ℓ (Amendment 1): corrected ρ₄ by the full model at p ≤ 10⁴; printed = corrected + Δρ₄ (deltalib, same p);
    floor = max(evaluator error vs cs4ref at the nref smallest-|ρ| nodes, truncation change p ≤ 10⁵ vs 10⁴ at ntrunc
    seeded nodes)."""
    import mpmath as mp
    import cs4fast as F
    import cs4ref as RF
    import route_a_zeta as RZ
    import deltalib as D
    G = grid()
    ds = [G[:, k].copy() for k in range(4)]
    t0 = time.time()
    t = 2 * math.pi * math.exp(ell)
    Z = F.FastZeta(t, 10_000)
    rc = RZ.rho(Z, ds).real
    rp = rc + D.delta_rho4(Z, ds).real
    idx = np.argsort(np.abs(rc))[:nref]
    ref = RF.ZetaRef(mp.mpf(t), pmax=10_000)
    L = float(Z.ell)
    ev = []
    for i in idx:
        refv = float(mp.re(ref.R([mp.mpf(2 * math.pi * float(G[i, k]) / L) for k in range(4)]))) / L ** 4
        ev.append(abs(rc[i] - refv))
    sel = np.random.default_rng(int(ell * 10)).choice(len(G), ntrunc, replace=False)
    Z5 = F.FastZeta(t, 100_000)
    r5 = RZ.rho(Z5, [G[sel, k].copy() for k in range(4)]).real
    tr = np.abs(r5 - rc[sel])
    floor = float(max(max(ev), tr.max()))
    r = dict(ell=ell, floor=floor, eval_err=float(max(ev)), trunc=float(tr.max()), printed_min=float(rp.min()),
             corrected_min=float(rc.min()), printed_argmin=G[int(np.argmin(rp))].tolist(),
             corrected_argmin=G[int(np.argmin(rc))].tolist(), printed_neg_frac=float(np.mean(rp < -10 * floor)),
             corrected_neg_frac=float(np.mean(rc < -floor)), n=len(G), seconds=round(time.time() - t0, 1))
    json.dump(r, open(out, "w"), indent=1)
    return 0


def merge_e2(out, parts):
    res = sorted((json.load(open(f)) for f in parts), key=lambda r: r["ell"])
    assert [r["ell"] for r in res] == ELLS
    hold = (all(r["printed_min"] < -10 * r["floor"] for r in res if r["ell"] in (12.0, 16.0, 20.0, 30.0))
            and all(r["corrected_min"] >= -r["floor"] for r in res if r["ell"] in (16.0, 20.0, 30.0)))
    json.dump(dict(support="S3-E2", holds=hold, rows=res, grid=dict(ys=YS, a="0.2:2.0:0.1", b="a+0.1:3.0:0.1")),
              open(out, "w"), indent=1)
    print("S3-E2 merged:", len(res), "rows")
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "e1":
        sys.exit(run_e1(sys.argv[2]))
    if sys.argv[1] == "e2one":
        sys.exit(run_e2_one(float(sys.argv[2]), sys.argv[3]))
    sys.exit(merge_e2(sys.argv[2], sys.argv[3:]))

# SPDX-License-Identifier: AGPL-3.0-or-later
"""CS08 errata packet, S2 power gate for E2 (ERRATA_CS08_DESIGN.md with Amendment 1). Model and CUE only: no zero is
read anywhere in this file.

Data that the gate is for (not read here): Odlyzko zeros6, γ ∈ [10⁴, 1 132 490.66], unfolded to unit density.
Bands: 8 equal-count bands from the smooth count N(t) = (t/2π)·log(t/2πe) + 7/8; the model is evaluated at each band's
zero-weighted t (route_a_zeta.zero_weighted_t).

Statistics (counts of ordered quadruples of distinct points, base point x₁, offsets relative to it):
- R-coinc(δ, region): x₂ − x₁ ∈ (0, δ]; x₃ − x₁ ∈ box_i, x₄ − x₁ ∈ box_j, boxes of side 0.2 tiling [0.4, 3.0]
  (13 boxes), i < j, or i = j with x₃ < x₄. Region R⁻(δ) / R⁺(δ) = the cells whose ΔE < 0 / > 0 in every band.
- R-match: offsets 0 < y₁ < y₂ < y₃ < 4 in cells of side 0.1 with strictly increasing indices; weight sign(ΣΔE_cell).
Expectations: E = Σ_band N_band ∫_cell ρ₄; ΔE uses Δρ₄ (deltalib, exact, p ≤ 10⁵); the SE uses the sine-kernel ρ₄ as a
proxy for E_c: SE = max(1, √(κ·E_sine)), κ = var/mean of the same statistic over CUE_500 × 4000 seeded matrices.
Gate: the candidate with the largest |ΣΔE|/SE is chosen; data may be read only if it is ≥ 3.

  python s2_power.py model OUT.json [PROCS]
  python s2_power.py cue MODEL.json OUT.json [PROCS]
  python s2_power.py gate MODEL.json CUE.json OUT.json
"""
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("cs4", "ph2", "ph2r2"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
sys.path.insert(0, HERE)

T0, T1 = 1.0e4, 1132490.658714411
NBANDS = 8
DELTAS = [0.05, 0.1, 0.2, 0.3]
BOX_LO, BOX_W, NBOX = 0.4, 0.2, 13
W_MATCH, C_MATCH = 4.0, 0.1
PMAX = 100_000
N_CUE, M_CUE, SEED = 500, 4000, 20261109


def nsmooth(t):
    return t / (2 * math.pi) * math.log(t / (2 * math.pi * math.e)) + 7 / 8


def bands():
    n0, n1 = nsmooth(T0), nsmooth(T1)
    edges = [T0]
    for k in range(1, NBANDS):
        target = n0 + k * (n1 - n0) / NBANDS
        lo, hi = T0, T1
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if nsmooth(mid) < target else (lo, mid)
        edges.append(0.5 * (lo + hi))
    edges.append(T1)
    import route_a_zeta as RZ
    return [dict(t0=edges[k], t1=edges[k + 1], n=nsmooth(edges[k + 1]) - nsmooth(edges[k]),
                 t=RZ.zero_weighted_t(edges[k], edges[k + 1])) for k in range(NBANDS)]


def gl(m, a, b):
    x, w = np.polynomial.legendre.leggauss(m)
    return 0.5 * (b - a) * (x + 1) + a, 0.5 * (b - a) * w


def coinc_nodes(delta):
    """Nodes (y, u, v), weights and cell ids for every R-coinc cell at this δ (6³ GL; diagonal cells halved)."""
    ys, wy = gl(6, 0.0, delta)
    Y, U, V, Wt, cell = [], [], [], [], []
    cid = 0
    cells = []
    for i in range(NBOX):
        for j in range(i, NBOX):
            ui, wu = gl(6, BOX_LO + i * BOX_W, BOX_LO + (i + 1) * BOX_W)
            vj, wv = gl(6, BOX_LO + j * BOX_W, BOX_LO + (j + 1) * BOX_W)
            g = np.meshgrid(ys, ui, vj, indexing="ij")
            w = np.einsum("a,b,c->abc", wy, wu, wv) * (0.5 if i == j else 1.0)
            Y.append(g[0].ravel()); U.append(g[1].ravel()); V.append(g[2].ravel()); Wt.append(w.ravel())
            cell.append(np.full(w.size, cid)); cells.append((i, j)); cid += 1
    return (np.concatenate(Y), np.concatenate(U), np.concatenate(V), np.concatenate(Wt), np.concatenate(cell), cells)


def match_nodes():
    n = int(round(W_MATCH / C_MATCH))
    x, w = np.polynomial.legendre.leggauss(2)
    Y1, Y2, Y3, Wt, cell, cells = [], [], [], [], [], []
    cid = 0
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                c = [(0.5 * C_MATCH * (x + 1) + C_MATCH * q) for q in (i, j, k)]
                g = np.meshgrid(*c, indexing="ij")
                ww = np.einsum("a,b,c->abc", w, w, w) * (0.5 * C_MATCH) ** 3
                Y1.append(g[0].ravel()); Y2.append(g[1].ravel()); Y3.append(g[2].ravel()); Wt.append(ww.ravel())
                cell.append(np.full(ww.size, cid)); cells.append((i, j, k)); cid += 1
    return (np.concatenate(Y1), np.concatenate(Y2), np.concatenate(Y3), np.concatenate(Wt), np.concatenate(cell), cells)


def _band_job(args):
    kind, delta, band = args
    import cs4fast as F
    import route_a_zeta as RZ
    import deltalib as D
    Z = F.FastZeta(band["t"], PMAX)
    if kind == "coinc":
        Y, U, V, Wt, cell, cells = coinc_nodes(delta)
        pts = [np.zeros_like(Y), Y, U, V]
    else:
        Y, U, V, Wt, cell, cells = match_nodes()
        pts = [np.zeros_like(Y), Y, U, V]
    d = np.empty(len(Y))
    s = np.empty(len(Y))
    for a in range(0, len(Y), 20000):
        sl = slice(a, a + 20000)
        d[sl] = D.delta_rho4(Z, [p[sl] for p in pts]).real
        s[sl] = RZ.sine_rho([p[sl] for p in pts]).real
    nc = len(cells)
    dE = band["n"] * np.bincount(cell, weights=Wt * d, minlength=nc)
    sE = band["n"] * np.bincount(cell, weights=Wt * s, minlength=nc)
    return kind, delta, band["t"], dE.tolist(), sE.tolist()


def run_model(out, procs=8):
    t0 = time.time()
    B = bands()
    jobs = [("coinc", dl, b) for dl in DELTAS for b in B] + [("match", None, b) for b in B]
    with Pool(procs) as pool:
        res = pool.map(_band_job, jobs)
    model = dict(bands=B, pmax=PMAX, coinc={}, match=None)
    for dl in DELTAS:
        rows = [r for r in res if r[0] == "coinc" and r[1] == dl]
        model["coinc"][str(dl)] = dict(cells=coinc_nodes(dl)[5], dE=[r[3] for r in rows], sE=[r[4] for r in rows])
    rows = [r for r in res if r[0] == "match"]
    model["match"] = dict(cells=match_nodes()[5], dE=[r[3] for r in rows], sE=[r[4] for r in rows])
    model["seconds"] = round(time.time() - t0, 1)
    json.dump(model, open(out, "w"))
    print("model: %d jobs, %.0f s" % (len(jobs), time.time() - t0))
    return 0


def candidates(model):
    """{name: (cell-weight dict per statistic)}: R⁻(δ), R⁺(δ) as 0/1 weights; R-match as ±1."""
    out = {}
    for dl, m in model["coinc"].items():
        dE = np.array(m["dE"])
        out["coinc_neg_%s" % dl] = ("coinc", float(dl), (dE < 0).all(axis=0).astype(float))
        out["coinc_pos_%s" % dl] = ("coinc", float(dl), (dE > 0).all(axis=0).astype(float))
    dE = np.array(model["match"]["dE"]).sum(axis=0)
    out["match"] = ("match", None, np.sign(dE))
    return out


def cue_angles(rng):
    z = (rng.standard_normal((N_CUE, N_CUE)) + 1j * rng.standard_normal((N_CUE, N_CUE))) / math.sqrt(2)
    q, r = np.linalg.qr(z)
    q = q * (np.diag(r) / np.abs(np.diag(r)))
    th = np.sort(np.angle(np.linalg.eigvals(q)) % (2 * math.pi))
    return th * N_CUE / (2 * math.pi)


def count_stats(x, cands, K=14):
    """Counts of every candidate statistic on one unfolded periodic spectrum x (length N, sorted)."""
    N = len(x)
    off = np.stack([(np.roll(x, -a) - x) % N for a in range(1, K + 1)], axis=1)   # offsets to the next K points
    res = {}
    for name, (kind, dl, wts) in cands.items():
        tot = 0.0
        if kind == "coinc":
            box = np.where((off >= BOX_LO) & (off < BOX_LO + NBOX * BOX_W),
                           ((off - BOX_LO) // BOX_W).astype(int), -1)
            close = (off > 0) & (off <= dl)
            cellid = np.full((NBOX, NBOX), -1, int)
            cid = 0
            for i in range(NBOX):
                for j in range(i, NBOX):
                    cellid[i, j] = cid
                    cid += 1
            for a in range(K):
                ca = close[:, a]
                if not ca.any():
                    continue
                for b in range(K):
                    for c in range(b + 1, K):
                        if b == a or c == a:
                            continue
                        bi, bj = box[:, b], box[:, c]
                        ok = ca & (bi >= 0) & (bj >= 0)
                        if not ok.any():
                            continue
                        i_, j_ = bi[ok], bj[ok]           # off[b] < off[c] since b < c, so i_ ≤ j_
                        ids = cellid[i_, j_]
                        tot += float(wts[ids].sum())
        else:
            n = int(round(W_MATCH / C_MATCH))
            idx = np.where(off < W_MATCH, (off // C_MATCH).astype(int), -1)
            cmap = np.full((n, n, n), -1, int)
            cid = 0
            for i in range(n):
                for j in range(i + 1, n):
                    for k in range(j + 1, n):
                        cmap[i, j, k] = cid
                        cid += 1
            for a in range(K):
                for b in range(a + 1, K):
                    for c in range(b + 1, K):
                        ia, ib, ic = idx[:, a], idx[:, b], idx[:, c]
                        ok = (ia >= 0) & (ic >= 0) & (ia < ib) & (ib < ic)
                        if not ok.any():
                            continue
                        ids = cmap[ia[ok], ib[ok], ic[ok]]
                        tot += float(wts[ids].sum())
        res[name] = tot
    return res


def _cue_job(args):
    seed, nmat, cands = args
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(nmat):
        rows.append(count_stats(cue_angles(rng), cands))
    return rows


def run_cue(model_path, out, procs=8):
    t0 = time.time()
    model = json.load(open(model_path))
    cands = candidates(model)
    per = M_CUE // procs
    with Pool(procs) as pool:
        parts = pool.map(_cue_job, [(SEED + k, per, cands) for k in range(procs)])
    rows = [r for p in parts for r in p]
    res = {}
    for name in cands:
        v = np.array([r[name] for r in rows])
        res[name] = dict(mean=float(v.mean()), var=float(v.var(ddof=1)), n=len(v))
    json.dump(dict(N=N_CUE, matrices=len(rows), seed=SEED, stats=res, seconds=round(time.time() - t0, 1)),
              open(out, "w"), indent=1)
    print("cue: %d matrices, %.0f s" % (len(rows), time.time() - t0))
    return 0


def run_gate(model_path, cue_path, out):
    model, cue = json.load(open(model_path)), json.load(open(cue_path))
    cands = candidates(model)
    rows = {}
    for name, (kind, dl, wts) in cands.items():
        m = model["coinc"][str(dl)] if kind == "coinc" else model["match"]
        dE = float((np.array(m["dE"]).sum(axis=0) * wts).sum())
        sE = float((np.array(m["sE"]).sum(axis=0) * np.abs(wts)).sum())
        c = cue["stats"][name]
        kappa = c["var"] / c["mean"] if c["mean"] > 0 else float("nan")
        se = max(1.0, math.sqrt(kappa * sE)) if sE > 0 and kappa == kappa else float("nan")
        rows[name] = dict(n_cells=int(np.count_nonzero(wts)), dE=dE, E_sine=sE, kappa=kappa, SE=se,
                          separation=abs(dE) / se if se == se else float("nan"))
    best = max((r for r in rows.items() if r[1]["separation"] == r[1]["separation"]), key=lambda r: r[1]["separation"])
    res = dict(rows=rows, best=best[0], best_separation=best[1]["separation"],
               gate="OPEN DATA" if best[1]["separation"] >= 3 else "FAILED (underpowered)")
    json.dump(res, open(out, "w"), indent=1)
    print("gate:", res["gate"], "best", res["best"])
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "model":
        sys.exit(run_model(sys.argv[2], *(int(v) for v in sys.argv[3:4])))
    if cmd == "cue":
        sys.exit(run_cue(sys.argv[2], sys.argv[3], *(int(v) for v in sys.argv[4:5])))
    sys.exit(run_gate(sys.argv[2], sys.argv[3], sys.argv[4]))

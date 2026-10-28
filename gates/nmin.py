"""N_min for class labels (ENGINE_V2_SPEC D18; Will 2026-10-20). Committed before it runs. Usage: nmin.py [workers]

Grid N in {2000, 3000, 4000, 6000, 8000, 12000}. Seeds: base FRESH_DERIVE (20261020), disjoint from every earlier run.
Per N:
  templates  Poisson, GOE, GUE single trains of N events (GUE/GOE: beta-Hermite tridiagonal, central 80% by index),
             local unfold sigma_u = 50, D16 binned S; 500 calibration replicates -> calibrate_d16.
  negatives  1,000 replicates each, read with the D16 decision at that N's calibration:
             gamma2, gamma4 (dead time 0.1)  misclassified = GUE or GOE
             hawkes0.5, hawkes0.8 (decay 5)  misclassified = Poisson, GUE or GOE
             rate (8 orientations, OSI-like tuning 4..40 Hz, onset transient, 2 s trials; trials per orientation
               n_tr = max(5, round(20 N / 3600)), so that qualifying events ~ N; PSTH leave-one-trial-out unfold;
               segment-averaged S, f_lo = 5 / median segment span; segment-matched D16 calibration, 500 replicates
               per template)                 misclassified = GUE or GOE
Calibration replication (the 2026-10-20 reconciliation: calibration noise moved Hawkes 0.5's acceptance 19.1% vs
14.5% on the same trains): two independent calibrations per N (sets 0 and 1, disjoint seed words), each 500 replicates
per template (single and segmented). The negatives' binned S is stored and decided under each calibration.
Sealed rate: misclassified <= 0.01 with Wilson 99% upper <= 0.02, under BOTH calibrations.
N_min = the smallest grid N at which every negative meets the rate, and every larger grid N does too. If none, N_min
is reported as > 12000.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import refs, sf, unfold, verdict  # noqa: E402

GATE = "Nmin"
GRID = (2000, 3000, 4000, 6000, 8000, 12000)
N_CAL, N_NEG, CH = 500, 1000, 25
NEG = {"gamma2": {"GUE", "GOE"}, "gamma4": {"GUE", "GOE"}, "hawkes0.5": {"Poisson", "GUE", "GOE"},
       "hawkes0.8": {"Poisson", "GUE", "GOE"}, "rate": {"GUE", "GOE"}}
B = C.FRESH_DERIVE


def tmpl_train(kind, n, g):
    if kind == "Poisson":
        return Ng.poisson(n, g)
    ev, _ = refs.beta_hermite(int(n / 0.8) + 2, 2 if kind == "GUE" else 1, g)
    ev = np.sort(ev)
    lo = int(round(0.1 * ev.size))
    return ev[lo:lo + n]


def single_binned(t):
    u = unfold.local_unfold(t, sigma_u=50)
    return verdict.binned_S_d16(u.x, u.f_min)


def rate_trials(n, g, n_tr=None):
    """n_tr None: trials per orientation scaled to about n qualifying events (the N_min derivation); D21's G2 rate row
    passes n_tr explicitly."""
    n_tr = max(5, round(20 * n / 3600)) if n_tr is None else n_tr
    ori = np.arange(8) * np.pi / 8
    pref = g.uniform(0, np.pi)
    peak = 4 + 36 * np.exp(2.0 * (np.cos(2 * (ori - pref)) - 1))
    trials, conds = [], []
    for ci, r0 in enumerate(peak):
        for _ in range(n_tr):
            lam_max = r0 * 1.5
            m = g.poisson(lam_max * 2.0)
            c = np.sort(g.uniform(0, 2.0, m))
            ev = Ng.dedup(c[g.uniform(0, 1, m) < (r0 * (1 + 0.5 * np.exp(-c / 0.1))) / lam_max]) if m else c
            trials.append((ev, 2.0))
            conds.append(ci)
    segs, _ = unfold.psth_unfold(trials, conds)
    return [s.x for s in segs if s.x.size >= 30]


def seg_binned(segs, f_lo):
    grid = np.arange(f_lo, 2.0, 0.01)
    bins = verdict.band_bins_d16(f_lo)
    S = np.mean([sf.structure_factor(x, grid, K=5) for x in segs], axis=0)
    return bins, np.array([S[(grid >= a) & (grid < b)].mean() for a, b in bins])


def seg_template(kind, counts, g):
    if kind == "Poisson":
        return [np.cumsum(g.exponential(1.0, c)) for c in counts]
    ev, R = refs.beta_hermite(int(sum(counts) / 0.8) + 10, 2 if kind == "GUE" else 1, g)
    x = unfold.semicircle_unfold(ev, R).x
    out, i = [], 0
    for c in counts:
        out.append(x[i:i + c] - x[i])
        i += c
    return out


def seg_spec(n):
    """f_lo and segment counts fixed from derivation replicate 0 of the rate negative at this N."""
    segs = rate_trials(n, C.rng(GATE + ".rate.spec", n, base=B))
    return float(5.0 / np.median([x[-1] - x[0] for x in segs])), [x.size for x in segs]


def path(n, what, c):
    return C.RESULTS / GATE / "chunks" / f"N{n}_{what}" / f"chunk_{c:04d}.npy"


def save(p, arr):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, arr)
    os.replace(tmp, p)


def task_cal(args):
    n, kind, cs, c = args
    C.cap_memory(4.0)
    p = path(n, f"cal{cs}_{kind}", c)
    if not p.exists():
        save(p, np.array([single_binned(tmpl_train(kind, n, C.rng(GATE + ".cal." + kind, n, cs, r, base=B)))[1]
                          for r in range(c * CH, (c + 1) * CH)]))
    return str(p)


def task_segcal(args):
    n, kind, cs, c, f_lo, counts = args
    C.cap_memory(4.0)
    p = path(n, f"segcal{cs}_{kind}", c)
    if not p.exists():
        save(p, np.array([seg_binned(seg_template(kind, counts, C.rng(GATE + ".segcal." + kind, n, cs, r, base=B)), f_lo)[1]
                          for r in range(c * CH, (c + 1) * CH)]))
    return str(p)


def task_neg(args):
    """Stores [lattice flag, binned S ...] per replicate; decisions are made in main under each calibration."""
    n, name, c, f_lo = args
    C.cap_memory(4.0)
    p = path(n, f"neg_{name}", c)
    if p.exists():
        return str(p)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + "." + name, n, r, base=B)
        if name == "rate":
            segs = rate_trials(n, g)          # D28 (A6): the lattice detector is computed, never a literal 0.0
            rows.append(np.concatenate([[float(verdict.lattice_fires_segments(segs)[0])], seg_binned(segs, f_lo)[1]]))
            continue
        u = unfold.local_unfold(Ng.STATIONARY[name](n, g), sigma_u=50)
        bins, Sb = verdict.binned_S_d16(u.x, u.f_min)
        lat, _ = verdict.lattice_fires(u.x)
        rows.append(np.concatenate([[float(lat)], Sb]))
    save(p, np.array(rows))
    return str(p)


def load(n, what, k):
    return np.concatenate([np.load(path(n, what, c)) for c in range(k // CH)])


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else max(1, min(12, int(C.mem_available_gb() / 4.5)))
    specs = {n: seg_spec(n) for n in GRID}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        jobs = [(n, k, cs, c) for n in GRID for k in ("Poisson", "GOE", "GUE") for cs in (0, 1) for c in range(N_CAL // CH)]
        list(ex.map(task_cal, jobs, chunksize=1))
        print("template calibration done", flush=True)
        jobs = [(n, k, cs, c, specs[n][0], specs[n][1]) for n in GRID for k in ("Poisson", "GOE", "GUE") for cs in (0, 1)
                for c in range(N_CAL // CH)]
        list(ex.map(task_segcal, jobs, chunksize=1))
        print("segment calibration done", flush=True)
        jobs = [(n, name, c, specs[n][0]) for n in GRID for name in NEG for c in range(N_NEG // CH)]
        list(ex.map(task_neg, jobs, chunksize=1))
    out = {"gate": GATE, "grid": GRID, "seed_base": B, "per_N": {}}
    meets = {}
    for n in GRID:
        bins = single_binned(tmpl_train("Poisson", n, C.rng(GATE + ".bins", n, base=B)))[0]
        sb = verdict.band_bins_d16(specs[n][0])
        rows, ok = {}, True
        for cs in (0, 1):
            cal = {k: verdict.calibrate_d16(load(n, f"cal{cs}_{k}", N_CAL), bins, k) for k in ("Poisson", "GOE", "GUE")}
            segc = {k: verdict.calibrate_d16(load(n, f"segcal{cs}_{k}", N_CAL), sb, k) for k in ("Poisson", "GOE", "GUE")}
            for name, forb in NEG.items():
                A = load(n, f"neg_{name}", N_NEG)
                cc, bb = (segc, sb) if name == "rate" else (cal, bins)
                rad = {k: v["radius"] for k, v in cc.items()}
                labs = [verdict.decide(verdict.distances_d16(bb, row[1:], cc), rad, bool(row[0]))[0] for row in A]
                k = sum(l in forb for l in labs)
                hi = float(wilson_hi(k, len(labs)))
                pas = k / len(labs) <= 0.01 and hi <= 0.02
                rows[f"{name}|cal{cs}"] = dict(misclassified=k, n=len(labs), rate=k / len(labs), wilson99_hi=hi,
                                               meets=bool(pas), counts={l: labs.count(l) for l in set(labs)})
                ok &= pas
            rows[f"radii|cal{cs}"] = {k: v["radius"] for k, v in cal.items()}
        out["per_N"][n] = dict(rows=rows, all_meet=bool(ok), f_lo_segments=specs[n][0], n_segments=len(specs[n][1]))
        meets[n] = ok
        print(n, ok, {k: (v["misclassified"]) for k, v in rows.items() if "|cal" in k and "radii" not in k}, flush=True)
    nmin = next((n for i, n in enumerate(GRID) if all(meets[m] for m in GRID[i:])), None)
    out["N_min"] = nmin if nmin is not None else "> 12000"
    print("N_min", out["N_min"], C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

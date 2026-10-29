"""A2 per-segment template construction: the equivalence check (Will 2026-10-29). It is committed BEFORE it runs, and
before any A2 read. Synthetic only: it reads no data.

CRITERIA (verbatim; first version as fixed by the caller's instruction of 2026-10-29, then the REVISION of the same day,
which replaces (a), (b) and (c) and adds (d) before anything but --selftest had run):
   - Structures: (S1) 600 segments x 35 events; (S2) 300 segments x 60 events; f_lo = 5 / median segment span (as gates/nmin.py); D16 bins via verdict.band_bins_d16(f_lo); segment-averaged binned S via the same seg_binned.
   - For each template (GOE, GUE) and structure: R = 400 replicates from the EXACT construction (gates/nmin.py seg_template, one long spectrum sliced) and R = 400 from the per-segment construction, disjoint seeds, base 20261052.
   - PASS for a (template, structure) cell iff (a) per D16 bin, z_b = (mean_exact - mean_perseg)/sqrt(se_exact^2 + se_perseg^2) satisfies max_b |z_b| <= z* [REVISED:] (a) z* = Phi^-1(1 - 0.005 / (n_bins x 4)) — Bonferroni-simultaneous 99% over bins AND the 4 cells; AND (b) the D16 distance of each replicate to the template's exact-construction mean [REVISED:] has a two-sample KS p >= 0.001 (per cell) between constructions; AND (c) [REVISED:] q99 radii agree within 3 x the bootstrap SE of their difference (B = 1000 over replicates); [ADDED:] (d) per-bin variances for the distances in (b) and (c) come from a THIRD, independent set of R = 400 exact-construction replicates (its own seed words) used for BOTH constructions' distances — no construction is scored against variances estimated on its own replicates. The check PASSES iff all 4 cells pass.
   - WITNESS (must FAIL, else the check is void): a deliberately wrong per-segment construction — segments taken from the EDGE of small matrices (the first c unfolded eigenvalues of an N_s = c + 2 matrix) — must fail criterion (a) or (b) in at least one cell.
   - D23-style note: report the check's power to detect a 2% shift in binned S at R = 400 (analytic from the per-bin SE).
   - Also time one replicate of each construction at S1 and report projected A2 cost per readable unit at 6,000 x 3 templates with the per-segment construction.
   - [ADDED with the revision:] P(PASS | exactly equivalent) must be >= 0.95 (D23), shown by --null-surrogate before the run.
   First version, superseded (kept for the record): (a) z* = Phi^-1(1 - 0.005/n_bins); (b) KS p >= 0.01, with the
   variances from calibrate_d16 on the exact replicates themselves; (c) within 2 x the bootstrap SE.

NOTE 2026-10-29 (why the criteria were revised). On a Gaussian surrogate (--null-surrogate, 400 simulations), the first
version FAILED an exactly equivalent construction in 6.9% of cells: (a) 1.75%, (b) 2.0%, (c) 3.5%. That gives
P(PASS | equivalent) of about 0.93^4, roughly 0.75, below D23's 0.95. The causes were three. (c) at 2 SE is about a 5%
test on its own. (b) and (c) scored in-sample exact distances against out-of-sample per-segment ones. (a) was not
simultaneous over the 4 cells. The revision above was made before any run beyond --selftest; its own surrogate number is
recorded in reread/h1/BUILD_NOTES.md.

HOW THIS CODE READS THE CRITERIA (stated before the run; the caller reviews them at commit):
  R1 f_lo: one exact-construction GUE draw per structure on its own seed words [20261052, crc32('spec|<S>')], as
     gates/nmin.seg_spec fixes f_lo from one derivation replicate. f_lo = 5 / median segment span (x[-1] - x[0]).
  R2 seeds: replicate r of (construction, template, structure) uses [20261052, crc32('<construction>|<template>|<S>'), r].
     The constructions are 'exact', 'perseg' and 'witness', and 'exactvar' is the THIRD exact set of (d). The bootstrap
     uses [20261052, crc32('boot|<cell>')].
  R3 (a) is on the binned S itself (not ln S); se = sample sd (ddof 1) / sqrt(R); z* = Phi^-1(1 - 0.005 / (4 n_bins)).
  R4 (b)/(c): the distance A2 actually uses, verdict.distances_d16(bins, row, {T: calibrate_d16(V, bins, T)})[T]. That
     is d = max_b (ln S_b - ln T_b)^2 / v_b, with v_b the variance of ln S_b over the third set V (d). It is applied to
     every replicate of both constructions, so neither construction is in-sample. A variant centred on the mean of V is
     reported descriptively, not graded.
  R5 (c): q99 = np.quantile(d, 0.99) per construction; SE = sd over B = 1000 bootstrap resamples (each construction's
     replicates resampled independently) of q99_exact - q99_other; pass iff |q99_exact - q99_other| <= 3 SE.
  R6 the witness: the same criteria, witness against exact, with the same V. It FIRES iff (a) or (b) fails in at least
     one of the 4 cells. Outcome: VOID if it does not fire; else PASS iff all 4 per-segment cells pass; else FAIL.
  R7 power: per bin, the shift delta_b = 0.02 x mean_b (exact) against se_diff_b = sqrt(se_exact_b^2 + se_perseg_b^2)
     gives power_b = Phi(delta/se - z*) + Phi(-delta/se - z*). Reported: min / median / max over bins, and
     1 - prod_b (1 - power_b) for a uniform 2% shift across all bins (bins treated as independent). Also reported: the
     relative shift detectable at 80% power in a single bin, and as a uniform shift across all bins.
  R8 per-segment refusals are redrawn and counted (reread/h1/perseg.py); the counts are in the result.

Usage:
  a2_equivalence.py --selftest            tiny sizes only, written to a temporary directory (mechanics, not a verdict)
  a2_equivalence.py --time                one replicate of each construction at S1, and the projected A2 cost
  a2_equivalence.py --null-surrogate      P(PASS | exactly equivalent) per criterion and overall (Gaussian surrogate)
  a2_equivalence.py --power-pilot N       the power note from N per-segment pilot replicates (own seeds)
  a2_equivalence.py [--workers W]         THE CHECK: writes reread/results/H1/a2_equivalence/ (chunked, resumable)
"""
import argparse
import json
import os
import sys
import tempfile
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import stats

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import config as CF  # noqa: E402
from reread.h1 import perseg  # noqa: E402
from engine import verdict  # noqa: E402
import nmin  # noqa: E402

BASE = 20261052
STRUCTURES = {"S1": (600, 35), "S2": (300, 60)}
TEMPLATES = ("GOE", "GUE")
R_REP = 400
B_BOOT = 1000
Q = 0.99
CHUNK = 20
OUT = CF.RESULTS / "a2_equivalence"
GEN = {"exact": lambda k, c, g, rec: nmin.seg_template(k, c, g),
       "exactvar": lambda k, c, g, rec: nmin.seg_template(k, c, g),
       "perseg": perseg.seg_template_perseg, "witness": perseg.seg_template_edge_witness}


def counts_of(structure, structures):
    n, c = structures[structure]
    return [c] * n


def rng(*words):
    return np.random.default_rng([BASE] + [zlib.crc32(w.encode()) if isinstance(w, str) else int(w) for w in words])


def f_lo_of(structure, structures):
    segs = nmin.seg_template("GUE", counts_of(structure, structures), rng(f"spec|{structure}"))
    return float(5.0 / np.median([x[-1] - x[0] for x in segs]))


def _chunk(args):
    construction, kind, structure, c0, c1, f_lo, structures, out = args
    from gates import common as C
    C.cap_memory(CF.WORKER_GB)
    p = Path(out) / "chunks" / f"{construction}_{kind}_{structure}" / f"chunk_{c0:05d}.npy"
    if p.exists():
        return str(p)
    rows = []
    for r in range(c0, c1):
        rec = {}
        segs = GEN[construction](kind, counts_of(structure, structures), rng(f"{construction}|{kind}|{structure}", r), rec)
        rows.append(np.concatenate([nmin.seg_binned(segs, f_lo)[1], [rec.get("redraws", 0)]]))
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def load(construction, kind, structure, R, out):
    d = Path(out) / "chunks" / f"{construction}_{kind}_{structure}"
    A = np.concatenate([np.load(d / f"chunk_{c0:05d}.npy") for c0 in range(0, R, CHUNK)])
    return A[:, :-1], int(A[:, -1].sum())


# ----------------------------------------------------------------------------------------------------- criteria
N_CELLS = 4
KS_P_MIN = 0.001
SE_MULT = 3.0


def z_star(n_bins, n_cells=N_CELLS):
    """Bonferroni-simultaneous 99% over the bins and the 4 cells (revised criterion (a))."""
    return float(stats.norm.ppf(1 - 0.005 / (n_bins * n_cells)))


def criterion_a(E, P):
    se = np.sqrt(E.var(axis=0, ddof=1) / len(E) + P.var(axis=0, ddof=1) / len(P))
    z = (E.mean(axis=0) - P.mean(axis=0)) / se
    zs = z_star(E.shape[1])
    return dict(max_abs_z=float(np.max(np.abs(z))), z_star=zs, argmax_bin=int(np.argmax(np.abs(z))),
                passed=bool(np.max(np.abs(z)) <= zs)), z


def distances(rows, bins, cal, kind):
    return np.array([verdict.distances_d16(bins, r, {kind: cal})[kind] for r in rows])


def criterion_bc(E, P, V, bins, kind, cell, B=B_BOOT):
    """(b) and (c), with the per-bin variances from the THIRD exact set V (revised criterion (d))."""
    cal = verdict.calibrate_d16(V, bins, kind)
    dE, dP = distances(E, bins, cal, kind), distances(P, bins, cal, kind)
    ks = stats.ks_2samp(dE, dP)
    qE, qP = float(np.quantile(dE, Q)), float(np.quantile(dP, Q))
    g = rng(f"boot|{cell}")
    diffs = np.array([np.quantile(dE[g.integers(0, dE.size, dE.size)], Q) - np.quantile(dP[g.integers(0, dP.size, dP.size)], Q)
                      for _ in range(B)])
    se = float(diffs.std(ddof=1))
    lE, lP, lV = np.log(E), np.log(P), np.log(V)        # descriptive: centred on V's mean (not graded)
    m, v = lV.mean(axis=0), lV.var(axis=0, ddof=1)
    cE, cP = np.max((lE - m) ** 2 / v, axis=1), np.max((lP - m) ** 2 / v, axis=1)
    return (dict(ks_D=float(ks.statistic), ks_p=float(ks.pvalue), p_min=KS_P_MIN, passed=bool(ks.pvalue >= KS_P_MIN)),
            dict(q99_exact=qE, q99_other=qP, diff=qE - qP, boot_se=se, B=B, se_mult=SE_MULT,
                 passed=bool(abs(qE - qP) <= SE_MULT * se)),
            dict(mean_centred_ks_p=float(stats.ks_2samp(cE, cP).pvalue), q99_exact=float(np.quantile(cE, Q)),
                 q99_other=float(np.quantile(cP, Q))))


def detectable_shift(rel_se, zs, power=0.8):
    """Relative shift detectable at `power`: per bin (one bin shifted), and uniform across all bins (any bin fires),
    for per-bin relative SE of the difference rel_se (bins independent)."""
    single = (zs + stats.norm.ppf(power)) * np.asarray(rel_se)
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        pw = stats.norm.cdf(mid / rel_se - zs) + stats.norm.cdf(-mid / rel_se - zs)
        lo, hi = (lo, mid) if 1 - np.prod(1 - pw) >= power else (mid, hi)
    return dict(single_bin_median=float(np.median(single)), single_bin_worst=float(np.max(single)),
                single_bin_best=float(np.min(single)), uniform_all_bins=float(hi))


def power_2pct(E, P):
    se = np.sqrt(E.var(axis=0, ddof=1) / len(E) + P.var(axis=0, ddof=1) / len(P))
    delta = 0.02 * E.mean(axis=0)
    zs = z_star(E.shape[1])
    pw = stats.norm.cdf(delta / se - zs) + stats.norm.cdf(-delta / se - zs)
    return dict(per_bin_min=float(pw.min()), per_bin_median=float(np.median(pw)), per_bin_max=float(pw.max()),
                uniform_shift_any_bin=float(1 - np.prod(1 - pw)), z_star=zs, n_bins=int(E.shape[1]),
                detectable_at_80pct=detectable_shift(se / E.mean(axis=0), zs))


def cell(E, P, V, bins, kind, name, B=B_BOOT):
    a, _ = criterion_a(E, P)
    b, c, desc = criterion_bc(E, P, V, bins, kind, name, B)
    return dict(a=a, b=b, c=c, descriptive=desc, passed=bool(a["passed"] and b["passed"] and c["passed"]),
                a_or_b_failed=bool(not a["passed"] or not b["passed"]), power_2pct=power_2pct(E, P))


# --------------------------------------------------------------------------------------------------------- run
def run(out=OUT, R=R_REP, B=B_BOOT, structures=STRUCTURES, workers=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    from gates import common as C
    workers = workers or max(1, min((os.cpu_count() or 2) - 1, int(C.mem_available_gb() / (CF.WORKER_GB + 0.5))))
    f_lo = {s: f_lo_of(s, structures) for s in structures}
    jobs = [(con, k, s, c0, min(R, c0 + CHUNK), f_lo[s], structures, str(out))
            for con in ("exact", "exactvar", "perseg", "witness") for k in TEMPLATES for s in structures
            for c0 in range(0, R, CHUNK)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(_chunk, jobs, chunksize=1))
    res = dict(criteria=__doc__, base=BASE, R=R, B=B, structures={s: list(v) for s, v in structures.items()},
               f_lo=f_lo, cells={}, witness={}, redraws={})
    for s in structures:
        bins = verdict.band_bins_d16(f_lo[s])
        for k in TEMPLATES:
            E, rE = load("exact", k, s, R, out)
            P, rP = load("perseg", k, s, R, out)
            W, rW = load("witness", k, s, R, out)
            V, _ = load("exactvar", k, s, R, out)
            name = f"{k}|{s}"
            res["cells"][name] = cell(E, P, V, bins, k, name, B)
            res["witness"][name] = cell(E, W, V, bins, k, "witness|" + name, B)
            res["redraws"][name] = dict(exact=rE, perseg=rP, witness=rW)
    fired = any(v["a_or_b_failed"] for v in res["witness"].values())
    res["witness_fired"] = bool(fired)
    res["outcome"] = "VOID" if not fired else ("PASS" if all(v["passed"] for v in res["cells"].values()) else "FAIL")
    res["environment"] = C.environment()
    (out / "result.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(dict(outcome=res["outcome"], witness_fired=fired,
                          cells={k: v["passed"] for k, v in res["cells"].items()},
                          power={k: v["power_2pct"]["uniform_shift_any_bin"] for k, v in res["cells"].items()}), indent=1))
    print(f"({time.time() - t0:.0f} s wall)", file=sys.stderr)
    return res


# ----------------------------------------------------------------------------------------- timing, surrogate
def timing(structure="S1", reps=2):
    counts = counts_of(structure, STRUCTURES)
    f_lo = f_lo_of(structure, STRUCTURES)
    out = {}
    for con in ("exact", "perseg"):
        for k in ("Poisson",) + TEMPLATES:
            ts_gen, ts_bin = [], []
            for r in range(reps):
                g = rng(f"time|{con}|{k}", r)
                t0 = time.process_time()
                segs = GEN[con](k, counts, g, {})
                t1 = time.process_time()
                nmin.seg_binned(segs, f_lo)
                ts_gen.append(t1 - t0)
                ts_bin.append(time.process_time() - t1)
            out[f"{con}|{k}"] = dict(generate_cpu_s=float(np.mean(ts_gen)), seg_binned_cpu_s=float(np.mean(ts_bin)),
                                     total_cpu_s=float(np.mean(ts_gen) + np.mean(ts_bin)))
    n_rep = CF.N_CAL_A2 + CF.N_VAL_A2
    for con in ("exact", "perseg"):
        tot = sum(out[f"{con}|{k}"]["total_cpu_s"] for k in ("Poisson",) + TEMPLATES)
        out[f"projected_cpu_hours_per_readable_unit|{con}"] = tot * n_rep / 3600
    out["structure"] = dict(segments=len(counts), events=counts[0], f_lo=f_lo, replicates_per_template=n_rep)
    return out


def null_surrogate(n_bins=37, R=R_REP, sims=400, B=B_BOOT, seed=(BASE, 77)):
    """The check's own pass probability under EXACT equivalence (a D23 number for the check itself), on a Gaussian
    surrogate: ln S rows with independent bins, template ln T = 0, and E (exact), P (other) and V (the third set) all
    drawn from one law. The revised criteria (a)-(d) are applied as graded. Returns the per-criterion false-fail rates,
    P(cell passes), and P(all 4 cells pass) assuming independent cells. (a) is also simulated jointly over 4 cells,
    because its Bonferroni level is set over the cells."""
    g = np.random.default_rng(list(seed))
    fa = fb = fc = fcell = 0
    for _ in range(sims):
        E, P, V = (g.normal(0, 0.1, (R, n_bins)) for _ in range(3))
        a_ok = criterion_a(np.exp(E), np.exp(P))[0]["passed"]
        v = V.var(axis=0, ddof=1)
        dE, dP = np.max(E ** 2 / v, axis=1), np.max(P ** 2 / v, axis=1)
        b_ok = stats.ks_2samp(dE, dP).pvalue >= KS_P_MIN
        iE, iP = g.integers(0, R, (B, R)), g.integers(0, R, (B, R))
        diffs = np.quantile(dE[iE], Q, axis=1) - np.quantile(dP[iP], Q, axis=1)
        c_ok = abs(np.quantile(dE, Q) - np.quantile(dP, Q)) <= SE_MULT * np.std(diffs, ddof=1)
        fa, fb, fc = fa + (not a_ok), fb + (not b_ok), fc + (not c_ok)
        fcell += not (a_ok and b_ok and c_ok)
    p_cell = 1 - fcell / sims
    return dict(n_bins=n_bins, R=R, sims=sims, B=B, z_star=z_star(n_bins), ks_p_min=KS_P_MIN, se_mult=SE_MULT,
                false_fail_a=fa / sims, false_fail_b=fb / sims, false_fail_c=fc / sims, false_fail_cell=fcell / sims,
                p_cell_pass=p_cell, p_check_pass_4_cells=p_cell ** 4,
                p_pass_by_criterion_4_cells=dict(a=(1 - fa / sims) ** 4, b=(1 - fb / sims) ** 4, c=(1 - fc / sims) ** 4))


def power_pilot(n=40, workers=8):
    """The power note before the run: per-bin SE from n per-segment replicates per (template, structure) on their own
    seed words [20261052, crc32('pilot|<template>|<S>'), r] (never used by the check), scaled to R = 400 per
    construction with equal SE assumed for both constructions."""
    out = {}
    for s in STRUCTURES:
        f_lo = f_lo_of(s, STRUCTURES)
        for k in TEMPLATES:
            with ProcessPoolExecutor(max_workers=workers) as ex:
                rows = list(ex.map(_pilot_row, [(k, s, r, f_lo) for r in range(n)]))
            E = np.array(rows)
            se = np.sqrt(2 * E.var(axis=0, ddof=1) / R_REP)
            zs = z_star(E.shape[1])
            delta = 0.02 * E.mean(axis=0)
            pw = stats.norm.cdf(delta / se - zs) + stats.norm.cdf(-delta / se - zs)
            out[f"{k}|{s}"] = dict(n_pilot=n, n_bins=int(E.shape[1]), z_star=zs,
                                   rel_sd_per_bin_median=float(np.median(E.std(axis=0, ddof=1) / E.mean(axis=0))),
                                   shift_over_se_median=float(np.median(delta / se)), per_bin_min=float(pw.min()),
                                   per_bin_median=float(np.median(pw)), uniform_shift_any_bin=float(1 - np.prod(1 - pw)),
                                   detectable_at_80pct=detectable_shift(se / E.mean(axis=0), zs))
    return out


def _pilot_row(args):
    k, s, r, f_lo = args
    segs = perseg.seg_template_perseg(k, counts_of(s, STRUCTURES), rng(f"pilot|{k}|{s}", r))
    return nmin.seg_binned(segs, f_lo)[1]


def selftest():
    """Mechanics only, at tiny sizes, in a temporary directory: the generators' shapes, (a) on identical inputs, the
    end-to-end run. Not a verdict on the construction."""
    g = np.random.default_rng(0)
    for k in ("Poisson",) + TEMPLATES:
        for gen in (perseg.seg_template_perseg, perseg.seg_template_edge_witness):
            segs = gen(k, [35, 60, 31], g)
            assert [s.size for s in segs] == [35, 60, 31], (k, gen)
            if k != "Poisson":
                assert all(s[0] == 0.0 for s in segs)
    sp = np.concatenate([np.diff(s) for s in perseg.seg_template_perseg("GUE", [35] * 200, g)])
    assert abs(sp.mean() - 1) < 0.02, sp.mean()
    E = g.lognormal(0, 0.1, (50, 10))
    assert criterion_a(E, E.copy())[0]["max_abs_z"] == 0.0
    tiny = {"S1": (20, 35), "S2": (10, 60)}
    with tempfile.TemporaryDirectory() as d:
        r = run(out=d, R=40, B=100, structures=tiny, workers=4)
    assert r["outcome"] in ("PASS", "FAIL", "VOID") and set(r["cells"]) == {f"{k}|{s}" for s in tiny for k in TEMPLATES}
    return dict(ok=True, tiny_outcome=r["outcome"], tiny_witness_fired=r["witness_fired"],
                tiny_cells={k: dict(a=v["a"]["passed"], b=v["b"]["passed"], c=v["c"]["passed"]) for k, v in r["cells"].items()},
                tiny_witness={k: dict(a=v["a"]["passed"], b=v["b"]["passed"]) for k, v in r["witness"].items()},
                redraws=r["redraws"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--time", action="store_true")
    ap.add_argument("--null-surrogate", action="store_true")
    ap.add_argument("--power-pilot", type=int, metavar="N")
    ap.add_argument("--workers", type=int)
    a = ap.parse_args()
    if a.selftest:
        print(json.dumps(selftest(), indent=1))
    elif a.time:
        print(json.dumps(timing(), indent=1))
    elif a.power_pilot:
        print(json.dumps(power_pilot(a.power_pilot), indent=1))
    elif a.null_surrogate:
        print(json.dumps(null_surrogate(), indent=1))
    else:
        run(workers=a.workers)


if __name__ == "__main__":
    main()

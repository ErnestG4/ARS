"""Task 0b — witness pairs for the tier-A red-path tests (PATTERNS.md, amendments A1-A5).

Each family's test is run first on a KNOWN-DEFECTIVE legacy site (must come out RED) and on a correct
reference written in common.py (must come out GREEN). A test whose pair does not split is VOID and is not
applied to any site. Results are written per family to witnesses/<family>.json as each finishes
(checkpointed: a family already written is skipped on rerun), then summarised in witnesses/SUMMARY.json.

Usage: /home/combust/fmexplorer/bin/python3 sweep/redpath/witnesses.py [FAMILY ...]
"""
import inspect
import json
import platform
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy
from scipy import signal, special, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

OUT = Path(__file__).resolve().parent / "witnesses"
OUT.mkdir(exist_ok=True)


def verdict(red_ok, green_ok):
    return {"defective_site": "RED" if red_ok else "GREEN", "reference": "GREEN" if green_ok else "RED",
            "split": bool(red_ok and green_ok)}


def ks2_crit(n1, n2, c=1.628):
    return c * np.sqrt((n1 + n2) / (n1 * n2))


# ------------------------------------------------------------------------------------------------------ F01
def f01():
    C.legacy_on_path()
    import arithmetic_toolkit as at
    clipped, ref = [], []
    for s in C.SEEDS:
        t = C.gamma_renewal(C.N_EVENTS, 0.3, s)
        x = (t - t[0]) / np.mean(np.diff(t))
        clipped.append(float(at.pair_correlation_full(x, r_max=1.0, n_bins=20)["repulsion_integral"]))
        ref.append(C.repulsion_integral_ref(x))
    at_bound = lambda v: sum(1 for a in v if a == 0.0)
    return dict(site="arithmetic_toolkit.pair_correlation_full['repulsion_integral']",
                input="gamma renewal shape 0.3, n=1e4, 20 seeds", clipped=clipped, reference_values=ref,
                clipped_at_bound=at_bound(clipped), reference_at_bound=at_bound(ref),
                **verdict(at_bound(clipped) >= 19, at_bound(ref) < 19))


# ------------------------------------------------------------------------------------------------------ F02
def f02():
    C.legacy_on_path()
    from phase22a.ars_classify import unfold_unit_mean
    red_ks, red_n, green_ks = [], [], []
    for s in C.SEEDS:
        t = C.inhom_poisson(C.N_EVENTS, s)
        sp = np.diff(unfold_unit_mean(t))
        red_ks.append(C.ks_exp(sp)); red_n.append(int(sp.size))
        green_ks.append(C.ks_exp(C.local_unfold_spacings(t, k=50)))
    # KS critical value at the sample size actually returned (unfold_unit_mean decimates to ~1500 spacings)
    red_pass = sum(1 for k, n in zip(red_ks, red_n) if k <= 1.628 / np.sqrt(n))
    green_n = C.N_EVENTS - 1 - 50
    green_pass = sum(1 for k in green_ks if k <= 1.628 / np.sqrt(green_n))
    # (ii) calibration of the reference: semicircle-unfolded GUE Sigma2(10) within 20% of the GUE formula
    s2 = [C.sigma2(C.bulk(C.semicircle_unfold(C.gue_eigs(2000, s))), 10.0, seed=s) for s in C.SEEDS]
    return dict(site="phase22a.ars_classify.unfold_unit_mean", input="inhomogeneous Poisson 1+0.9 sin, n=1e4",
                red_ks=red_ks, red_n=red_n, red_seeds_pass=red_pass, green_ks=green_ks, green_seeds_pass=green_pass,
                ref_calibration_sigma2_L10=dict(mean=float(np.mean(s2)), sd=float(np.std(s2, ddof=1)),
                                                formula=float(C.sigma2_gue(10.0)),
                                                within_20pct=bool(abs(np.mean(s2) / C.sigma2_gue(10.0) - 1) <= 0.2)),
                **verdict(red_pass < 18, green_pass >= 18))


# ------------------------------------------------------------------------------------------------------ F03
def f03():
    C.legacy_on_path()
    import arithmetic_toolkit as at
    real = at._classify

    def capture(train):
        got = {}

        def spy(sp):
            got[int(inspect.currentframe().f_back.f_locals["q"])] = np.array(sp, copy=True)
            return real(sp)
        at._classify = spy
        try:
            at.joint_q_profile(train, q_max=30)
        finally:
            at._classify = real
        return got

    seeds = C.SEEDS[:5]   # 2 calls x ~14 s per seed; 5 seeds recorded as the run's size
    rows = []
    for s in seeds:
        t = C.poisson(C.N_EVENTS, s, "f03")
        t[::7] = 7.0 * np.round(t[::7] / 7.0)
        t = np.sort(t)
        sp = np.diff(t)
        shuf = t[0] + np.concatenate([[0.0], np.cumsum(C.rng(s, "f03shuf").permutation(sp))])
        inj, mat = capture(t), capture(shuf)
        qs = sorted(q for q in inj if inj[q].size >= 300 and q in mat)
        across = max(stats.ks_2samp(inj[q], inj[qs[0]]).statistic / ks2_crit(inj[q].size, inj[qs[0]].size)
                     for q in qs[1:])
        separate = max(stats.ks_2samp(inj[q], mat[q]).statistic / ks2_crit(inj[q].size, mat[q].size) for q in qs)
        z = lambda x: x.size * abs(np.mean(np.exp(2j * np.pi * np.mod(x / 7.0, 1.0)))) ** 2
        rows.append(dict(seed=s, bands=len(qs), max_across_band_ks_over_crit=float(across),
                         max_inj_vs_matched_ks_over_crit=float(separate), z_mod1_inj=float(z(t)),
                         z_mod1_matched=float(z(shuf))))
    band_red = all(r["max_across_band_ks_over_crit"] <= 1 and r["max_inj_vs_matched_ks_over_crit"] <= 1 for r in rows)
    ref_green = (np.median([r["z_mod1_inj"] for r in rows]) > 4.6
                 and np.mean([r["z_mod1_matched"] > 4.6 for r in rows]) <= 0.1)
    return dict(site="arithmetic_toolkit.joint_q_profile (q_max=30), bands captured via _classify",
                input="Poisson n=1e4, every 7th event moved to the 7-lattice; matched = spacing shuffle",
                seeds=list(seeds), rows=rows, **verdict(band_red, ref_green))


# ------------------------------------------------------------------------------------------------------ F04
def _leaves(d, pre=""):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from _leaves(v, f"{pre}{k}.")
        elif isinstance(v, (int, float, np.floating, np.integer)) and not isinstance(v, bool):
            yield f"{pre}{k}", float(v)


def f04():
    C.legacy_on_path()
    import arithmetic_toolkit as at
    t = np.cumsum(C.rng(0, "f04").exponential(0.05, 2000))   # seconds
    a, b = dict(_leaves(at.padic_amplitude_v4(t))), dict(_leaves(at.padic_amplitude_v4(1000.0 * t)))
    exempt = {"rf_n_bins"}   # declares its own unit (bin count), transforms by construction
    changed = {k: (a[k], b[k]) for k in a if k not in exempt and not np.isclose(a[k], b[k], rtol=1e-9, atol=0)}
    ks_s = C.ks_exp(np.diff(t)); ks_ms = C.ks_exp(np.diff(1000.0 * t))
    return dict(site="arithmetic_toolkit.padic_amplitude_v4", input="Poisson n=2000, mean spacing 0.05 s vs ms",
                changed_outputs=len(changed), compared_outputs=len(a) - len(exempt & a.keys()),
                examples=dict(list(changed.items())[:6]), reference_ks_s=ks_s, reference_ks_ms=ks_ms,
                **verdict(len(changed) > 0, abs(ks_s - ks_ms) <= 1e-9 * max(ks_s, 1e-300)))


# ------------------------------------------------------------------------------------------------------ F05
def _deg2_count(T, cond):
    return (T / np.pi) * (np.log(T / (2 * np.pi)) - 1.0) + (T / (2 * np.pi)) * np.log(cond)


def f05():
    fn, blob = C.load_def("run_second_order.py", "unfolded_spacings_lfunction")
    cond = 11.0
    grid = np.linspace(10.0, 500.0, 200_000)
    red_mean, green_mean = [], []
    for s in C.SEEDS:
        lo, hi = _deg2_count(grid[0], cond), _deg2_count(grid[-1], cond)
        u = lo + np.cumsum(C.rng(s, "f05").exponential(1.0, int(hi - lo) + 50))
        u = u[u < hi]
        z = np.interp(u, _deg2_count(grid, cond), grid)
        x = fn(z, cond)
        red_mean.append(float((x[-1] - x[0]) / (x.size - 1)))
        y = _deg2_count(z, cond)
        green_mean.append(float((y[-1] - y[0]) / (y.size - 1)))
    return dict(site="run_second_order.py:unfolded_spacings_lfunction (verbatim def, blob sha256 " + blob[:16] + ")",
                input="synthetic degree-2 heights, conductor 11, T in [10, 500]",
                red_mean_spacing=float(np.mean(red_mean)), green_mean_spacing=float(np.mean(green_mean)),
                **verdict(abs(np.mean(red_mean) - 1) > 0.02, abs(np.mean(green_mean) - 1) <= 0.02))


# ------------------------------------------------------------------------------------------------------ F06
def _ref_classify(sp):
    sp = sp / sp.mean()
    cdfs = {"Poisson": lambda s: 1 - np.exp(-s), "GOE": lambda s: 1 - np.exp(-np.pi * s * s / 4),
            "GUE": lambda s: special.erf(2 * s / np.sqrt(np.pi)) - (4 * s / np.pi) * np.exp(-4 * s * s / np.pi)}
    ks = {k: float(stats.kstest(sp, f).statistic) for k, f in cdfs.items()}
    best = min(ks, key=ks.get)
    return best if ks[best] <= 1.628 / np.sqrt(sp.size) else "reject"


def f06():
    C.legacy_on_path()
    import arithmetic_toolkit as at
    clock = np.ones(C.N_EVENTS)
    jit = np.diff(np.arange(C.N_EVENTS + 1) + C.rng(0, "f06").normal(0, 0.05, C.N_EVENTS + 1))
    legacy = {k: at._classify(v) for k, v in (("clock", clock), ("jittered", jit))}
    ref = {k: _ref_classify(v) for k, v in (("clock", clock), ("jittered", jit))}
    classes = {"Poisson", "GOE", "GUE"}
    return dict(site="arithmetic_toolkit._classify", input="perfect clock; jittered clock sigma 0.05",
                legacy_best={k: v["best"] for k, v in legacy.items()},
                legacy_fit_rejected={k: v.get("fit_rejected") for k, v in legacy.items()},
                reference_labels=ref,
                note="legacy marks fit_rejected but 'best' still names a class; a consumer reading 'best' "
                     "reads the clock as that class",
                **verdict(any(v["best"] in classes for v in legacy.values()),
                          all(v not in classes for v in ref.values())))


# ------------------------------------------------------------------------------------------------------ F10
def f10():
    C.legacy_on_path()
    import arithmetic_toolkit as at
    K, n, qmax = 10, 1000, 50
    pooled, per_obj = np.zeros(qmax), np.zeros(qmax)
    for s in C.SEEDS:
        objs = [C.bulk(C.semicircle_unfold(C.gue_eigs(n, 1000 * s + k))) for k in range(K)]
        pooled += np.abs(at.ramanujan_fourier(np.sort(np.concatenate(objs)), q_max=qmax, normalize=True)["amplitudes"])
        per_obj += np.mean([np.abs(at.ramanujan_fourier(o, q_max=qmax, normalize=True)["amplitudes"]) for o in objs], axis=0)
    pooled /= len(C.SEEDS); per_obj /= len(C.SEEDS)
    others = lambda a: np.delete(a[1:], K - 2)          # q = 2..qmax without q = K
    spike = lambda a: bool(a[K - 1] > np.percentile(others(a), 99))
    return dict(site="ramanujan_fourier(normalize=True) on K concatenated unfolded objects",
                input="K=10 GUE(1000) bulks, semicircle-unfolded, merged; 20 seeds averaged",
                pooled_aK=float(pooled[K - 1]), pooled_p99_others=float(np.percentile(others(pooled), 99)),
                per_object_aK=float(per_obj[K - 1]), per_object_p99_others=float(np.percentile(others(per_obj), 99)),
                **verdict(spike(pooled), not spike(per_obj)))


# ------------------------------------------------------------------------------------------------------ F11
def f11():
    red, green = [], []
    for s in C.SEEDS:
        x = C.ar1(100_000, 0.9, s)
        pk, _ = signal.find_peaks(x, prominence=1.0)
        red.append(C.mass_below(np.diff(pk).astype(float)))
        keep = np.flatnonzero(C.rng(s, "f11").random(x.size) < pk.size / x.size)
        green.append(C.mass_below(np.diff(keep).astype(float)))
    return dict(site="scipy.signal.find_peaks(prominence=1.0) on AR(1) phi=0.9 noise",
                input="1e5 samples, no events", red_mass03=float(np.mean(red)), green_mass03=float(np.mean(green)),
                **verdict(np.mean(red) < 0.13, np.mean(green) >= 0.13))


# ------------------------------------------------------------------------------------------------------ F12
def f12():
    full, dec, win = [], [], []
    for s in C.SEEDS:
        sp = np.diff(C.bulk(C.semicircle_unfold(C.gue_eigs(2000, s))))
        full.append(C.rtilde(sp)); dec.append(C.rtilde(sp[::2])); win.append(C.rtilde(C.bulk(sp)))
    f, d, w = (float(np.mean(v)) for v in (full, dec, win))
    return dict(site="stride-2 decimation of GUE bulk spacings", input="GUE N=2000 bulk, 20 seeds",
                rtilde_full=f, rtilde_decimated=d, rtilde_contiguous_window=w,
                **verdict(abs(d - f) > 0.02, abs(w - f) <= 0.02))


# ------------------------------------------------------------------------------------------------------ F14
def f14():
    def phase_err(x_int, frac):
        exact = 2 * np.pi * float(Fraction(frac))                 # phase of x mod 1, exactly
        naive = np.angle(np.exp(2j * np.pi * (float(x_int) + frac)))
        return float(abs((naive - exact + np.pi) % (2 * np.pi) - np.pi))
    small, large = phase_err(10 ** 5, 0.123456789), phase_err(10 ** 10, 0.123456789)
    return dict(site="float64 np.exp(2j*pi*x) at |x| = 1e10 vs 1e5", phase_err_1e5=small, phase_err_1e10=large,
                threshold_rad=1e-6, **verdict(large > 1e-6, small <= 1e-6))


# ------------------------------------------------------------------------------------------------------ F19
def f19():
    beta, N, reps = 2.0, 400, 200
    g = C.rng(0, "f19")
    k = np.arange(N - 1, 0, -1)
    def ratio(diag_scale):
        a = diag_scale * g.standard_normal((reps, N))
        b = np.sqrt(g.chisquare(beta * k, size=(reps, N - 1)))
        return float(a.var() / np.mean(b ** 2 / k))
    red, green = ratio(1.0), ratio(np.sqrt(2.0))   # off-diagonals chi_{beta k} unscaled: diag must be N(0, 2)
    return dict(site="beta-Hermite tridiagonal, off-diagonal chi_{beta k} unscaled",
                invariant="Var(diag) / (E[b_k^2]/k) = 2/beta for Dumitriu-Edelman, either scaling",
                red_ratio=red, green_ratio=green, target=2 / beta,
                **verdict(abs(red - 2 / beta) > 0.05, abs(green - 2 / beta) <= 0.05))


# ------------------------------------------------------------------------------------------------------ F20
def _turing_windows(g, w=50):
    nsm = (g / (2 * np.pi)) * np.log(g / (2 * np.pi)) - g / (2 * np.pi) + 7.0 / 8.0
    d = np.arange(1, g.size + 1) - nsm
    return [float(d[i:i + w].mean()) for i in range(0, g.size - w + 1, w)]


def f20():
    import mpmath
    mpmath.mp.dps = 20
    g = np.array([float(mpmath.zetazero(n).imag) for n in range(1, 201)])
    full, cut = _turing_windows(g), _turing_windows(np.delete(g, 99))
    ok = lambda ws: all(0.0 <= v <= 1.0 for v in ws)
    return dict(site="Turing-style completeness check on the first 200 zeta zeros", windows_complete=full,
                windows_zero100_removed=cut, **verdict(not ok(cut), ok(full)))


FAMS = {"F01": f01, "F02": f02, "F03": f03, "F04": f04, "F05": f05, "F06": f06, "F10": f10, "F11": f11,
        "F12": f12, "F14": f14, "F19": f19, "F20": f20}


def main():
    want = sys.argv[1:] or list(FAMS)
    env = dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
               legacy_pin=C.PIN)
    for fam in want:
        out = OUT / f"{fam}.json"
        if out.exists():
            print(fam, "checkpointed, skipped")
            continue
        t0 = time.time()
        res = FAMS[fam]()
        res.update(family=fam, seconds=round(time.time() - t0, 1), env=env)
        out.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(fam, "split" if res["split"] else "NOT SPLIT", res["defective_site"], res["reference"],
              f"{res['seconds']}s", flush=True)
    summary = {}
    for f in sorted(OUT.glob("F*.json")):
        r = json.loads(f.read_text())
        summary[r["family"]] = dict(split=r["split"], defective_site=r["defective_site"], reference=r["reference"])
    (OUT / "SUMMARY.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()

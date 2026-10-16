"""Task 0b item 1 — sealed red-path tests at every importable SHAPE site (PATTERNS.md A6). Committed before
its first run.

Every (callable, tree) pair in dispositions.jsonl with disposition SHAPE and a callable gets exactly one entry
in SPEC (keyed by callable). The runner refuses if any pair has no spec. A spec is a kind (one per family test,
see A6) plus call parameters, or UNTESTABLE with a reason, or UNTESTED for F10.

Trees: writable `git archive` copies under the session scratchpad, one per rev ('main' = fe91766,
'tip' = cf-convergence-bridge 0d17e0dc6f61...). Each tree runs in its own subprocess, so imports and their
side effects stay isolated; results are checkpointed per entry in redpath/sites/<id>.json.

Usage: /home/combust/fmexplorer/bin/python3 sweep/redpath/sites.py            (all trees)
       /home/combust/fmexplorer/bin/python3 sweep/redpath/sites.py --worker <tree> <json entries>
"""
import contextlib
import importlib
import inspect
import io
import json
import os
import subprocess
import sys
import time
import traceback
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.integrate import quad
from scipy.special import sici

HERE = Path(__file__).resolve().parent
SWEEP = HERE.parent
OUT = HERE / "sites"
LEGACY = "/home/combust/fmexplorer/criticality_tool"
SCRATCH = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
               "scratchpad/legacy_run")
REVS = {"main": "fe9176617e13f422d28e849532be0a61dc8a918b", "tip": "cf-convergence-bridge"}
PY = "/home/combust/fmexplorer/bin/python3"
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

SEEDS = C.SEEDS
U = "UNTESTABLE"

# ------------------------------------------------------------------------------------------------- the spec
SPEC = {
    # F01
    "arithmetic_toolkit:pair_correlation_full": dict(kind="F01_rail", key="repulsion_integral",
                                                     kw=dict(r_max=1.0, n_bins=20)),
    # F02 positions out
    "phase22a.ars_classify:unfold_unit_mean": dict(kind="F02_or_F12_unfold"),
    "run_phase20_calibrators:unfold_unit_mean": dict(kind="F02_positions"),
    "run_phase20_classification:unfold_unit_mean": dict(kind="F02_positions"),
    "run_phase20_falsification:unfold_unit_mean": dict(kind="F02_or_F12_unfold", kw=dict(cap=5000)),
    "run_phase21_calibrators:unfold_unit_mean": dict(kind="F02_or_F12_unfold", kw=dict(cap=5000)),
    "verify.tier3_chirp_and_cap:unfold_unit_mean": dict(kind="F02_positions", kw=dict(cap=1500)),
    "arsrh.solar_surrogate_port:normspacing_pool": dict(kind="F02_positions"),
    "extractors:extract_pll_passage": dict(kind="F02_positions", kw=dict(fc_ref=1.0)),
    # F02 scalar out (F04 G1 as well where the family says so)
    "arithmetic_toolkit:_direct_nns": dict(kind="F02_scalar"),
    "run_fungal_nns:direct_nns": dict(kind="F02_scalar"),
    "cross_substrate.allen_hpf:_burst_stats": dict(kind="F02F04_scalar"),
    "cross_substrate.dual_region_port:_burst_stats": dict(kind="F02F04_scalar"),
    "cross_substrate.hc3_port:_burst_stats": dict(kind="F02F04_scalar"),
    "cross_substrate.ret1_port:_burst_stats": dict(kind="F02F04_scalar"),
    "cross_substrate.allen_v1_burst:_burst": dict(kind="F02F04_scalar"),
    "overnight_2026_07_12.run_drport:irep": dict(kind="F02_scalar", arg="isi"),
    "overnight_2026_07_12.run_overnight:axes_of": dict(kind="F02F04_scalar", arg="spk_rng"),
    "phase33a.pilot_direct_stats:stats_for": dict(kind="F02_scalar"),
    "phase33b.pilot_mass_spectrum:stats_for": dict(kind="F02_scalar"),
    "cross_substrate.calibration_anchors:_fingerprint": dict(kind="F02_scalar"),
    "cross_substrate.allen_depth:_task": dict(kind=U, why="needs a per-unit metadata record from the Allen driver"),
    "cross_substrate.allen_depth_fam2:_task_f2": dict(kind=U, why="needs a per-unit metadata record from the Allen driver"),
    "verify.tier1_lfunction_guard:analytical_nns": dict(kind=U, why="needs the driver's PLL parameter set (dur_s, "
                                                                     "transient_s, lock_confirm_s, tongue_prefac, sr)"),
    # F03
    "arithmetic_toolkit:joint_q_profile": dict(kind="F03_bands", kw=dict(q_max=30)),
    "cross_substrate.quadrant_marginal_test:assess": dict(kind="F03_bands", arg="name_t_rng"),
    "run_fungal_nns:analytical_nns": dict(kind=U, why="pools every band into one array; no per-band output to test"),
    # F04
    "arithmetic_toolkit:ramanujan_fourier": dict(kind="F04_g1", kw=dict(q_max=200, normalize=False)),
    "extractors:extract_modular_bin_events": dict(kind="F04_g1"),
    "phase31b.sensitivity:rf_per_q_sensitivity": dict(kind="F04_g1", kw=dict(M=20, n_workers=1),
                                                       exempt=("drf_dt", "t_k")),
    "cross_substrate.longrange_audit:_row": dict(kind=U, why="input is already unfolded; the recorded defect is a "
                                                             "fixed L across substrates, not a unit dependence"),
    # F05
    "cross_substrate.longrange_discriminator:unfold_empirical": dict(kind="F05_flat", kw=dict(deg=6)),
    "cross_substrate.population_fingerprint:_poly_unfold": dict(kind="F05_flat", kw=dict(deg=10)),
    "cross_substrate.sturmian_hamiltonian_run:poly_unfold": dict(kind="F05_flat", kw=dict(deg=12)),
    "fullseq.transitions_1d:t2_unfold": dict(kind="F05_flat", arg="pts_meta", kw=dict(deg=6)),
    "holonomy.transitions:unfold_poly": dict(kind="F05_flat", kw=dict(deg=5)),
    "phase35a.q3_halt_extraction:unfold_ids_ref": dict(kind="F05_flat", arg="eigs_ref"),
    "phase35a.regated_instrument:unfold_ids_ref": dict(kind="F05_flat", arg="eigs_ref"),
    "phase35a.unfolding_invariance_campaign:unfold_ids_ref": dict(kind="F05_flat", arg="eigs_ref"),
    "sessionK.nns_stats:unfold_poly": dict(kind="F05_flat", kw=dict(deg=12, frac=0.7), trimmed=True),
    "run_phase15_cross_signal:_unfold_lfunc": dict(kind="F05_deg2"),
    "holonomy.p1_residual_scaling:predict": dict(kind=U, why="continuum prediction on a built-in trend map; no "
                                                             "event input"),
    "holonomy.predict_p1:predict": dict(kind=U, why="continuum prediction on a built-in trend map; no event input"),
    # F06
    "arithmetic_toolkit:_classify": dict(kind="F06_label", arg="spacings", get="best"),
    "run_fungal_nns:classify": dict(kind="F06_label", arg="spacings", get="best"),
    "verify.tier1_lfunction_guard:classify": dict(kind="F06_label", arg="spacings", get="best"),
    "sessionK.nns_stats:classify_nns": dict(kind="F06_label", arg="positions", get="verdict"),
    "universality:compute_nns": dict(kind="F06_label", arg="positions", get=".best_fit"),
    # F10
    "phase31b.loo_influence:loo_aggregate_influence": dict(kind="UNTESTED", why="F10 test defective (witness pair "
                                                                                "did not split)"),
    # F11
    "cross_substrate.population_fingerprint:_avalanche_onsets": dict(kind="F11_events", arg="pooled_dt"),
    "llm_cascade:get_event_times": dict(kind="F11_events", arg="cascade_surprisal"),
    "llm_extractors:extract_residual_norm_peaks": dict(kind="F11_events", arg="cascade_hidden"),
    "phase22a.population_events:extract_events_envelope": dict(kind="F11_events", arg="count_matrix"),
    "run_fungal_nns:detect_spikes": dict(kind="F11_events", arg="voltage", kw=dict(threshold_std=2.0)),
    "surrogates:phase_randomized_events": dict(kind="F11_events", arg="events_rng"),
    "transition_calibrators_dynamical:mackey_glass_extract_local_maxima": dict(kind="F11_events", arg="trace"),
    # F12
    "phase34c.survey_engine:cap_events": dict(kind="F12_rtilde", kw=dict(cap=5000)),
    "run_phase17_real_signal_recovery:_subsample": dict(kind="F12_rtilde", kw=dict(n=1000)),
    "phase35a.unfold_rotnum:spacings": dict(kind="F12_rtilde", returns="spacings"),
    "run_phase16_invariance:_primes": dict(kind=U, why="no event input: builds and decimates primes internally"),
    "cross_substrate.axes:V1_lyapunov": dict(kind=U, why="output is a Lyapunov exponent, not a spacing sequence "
                                                         "the adjacency test reads"),
    "cross_substrate.instrument_confound:grb_ledger_pass": dict(kind=U, why="writes a ledger file and runs the "
                                                                            "ledger pass; not callable on an "
                                                                            "event array alone"),
    # F14
    "universality:spectral_form_factor": dict(kind="F14_phase", kw=dict(t_max=2.0, n_t=120)),
    # F19
    "universality:number_variance": dict(kind="F19_sigma2_ref"),
    # F20
    "lcap.validity:main": dict(kind="F20_file", file="zeros_2000.npy"),
    "sessionK.calibrator_zoo:run": dict(kind="F20_file", file="zeros_2000.npy"),
    "specarith.ph6.chi4_zeros:chunk": dict(kind=U, why="no known-answer list for the chi_4 zeros at hand; "
                                                       "REPORTED and fixed in cbf2b16c"),
}


# ------------------------------------------------------------------------------------------------- inputs
def inhom_pair(n, seed, amp=0.9, period=2000.0):
    u = np.cumsum(C.rng(seed, "inhom").exponential(1.0, n))
    grid = np.linspace(0.0, u[-1] + period, int(20 * (u[-1] + period)))
    lam = grid + amp * period / (2 * np.pi) * (1 - np.cos(2 * np.pi * grid / period))
    return np.interp(u, lam, grid), u            # (inhomogeneous t, oracle-unfolded homogeneous twin)


def gue_tridiag(N, seed):
    """beta = 2 scaled Dumitriu-Edelman: diag N(0,1), off chi_{2k}/sqrt(2); radius 2 sqrt(N)."""
    from scipy.linalg import eigh_tridiagonal
    g = C.rng(seed, f"tri{N}")
    k = np.arange(N - 1, 0, -1)
    ev = eigh_tridiagonal(g.standard_normal(N), np.sqrt(g.chisquare(2 * k) / 2), eigvals_only=True)
    return np.sort(ev) / np.sqrt(N)              # semicircle on [-2, 2]


def gue_bulk_positions(N, seed):
    ev = C.gue_eigs(N, seed) if N <= 3000 else gue_tridiag(N, seed)
    return C.bulk(C.semicircle_unfold(ev))


# ------------------------------------------------------------------------------------------------- helpers
def numeric_leaves(x, pre=""):
    import pandas as pd
    if isinstance(x, dict):
        for k, v in x.items():
            yield from numeric_leaves(v, f"{pre}{k}.")
    elif isinstance(x, (list, tuple)) and len(x) <= 64 and not all(isinstance(v, (int, float)) for v in x):
        for i, v in enumerate(x):
            yield from numeric_leaves(v, f"{pre}{i}.")
    elif isinstance(x, pd.DataFrame):
        for c in x.columns:
            if np.issubdtype(x[c].dtype, np.number):
                yield f"{pre}{c}", np.asarray(x[c], float)
    elif isinstance(x, np.ndarray) and np.issubdtype(x.dtype, np.number):
        yield pre.rstrip("."), x.astype(float).ravel()
    elif isinstance(x, (list, tuple)):
        a = np.asarray(x, float)
        yield pre.rstrip("."), a.ravel()
    elif isinstance(x, (bool, np.bool_)) or x is None or isinstance(x, str):
        return
    elif isinstance(x, (int, float, np.floating, np.integer)):
        yield pre.rstrip(".") or "value", np.asarray([float(x)])
    elif hasattr(x, "_asdict"):
        yield from numeric_leaves(x._asdict(), pre)


def mean_of(out):
    return {k: float(np.nanmean(v)) for k, v in numeric_leaves(out) if v.size and np.isfinite(v).any()}


def flat_p(x, bins=20):
    x = np.sort(np.asarray(x, float))
    c, _ = np.histogram(x, np.linspace(x[0], x[-1], bins + 1))
    return float(stats.chisquare(c).pvalue)


def sigma2_exact(L, beta):
    s = np.sinc
    if beta == 2:
        Y = lambda r: s(r) ** 2
    else:
        ds = lambda r: (np.cos(np.pi * r) * np.pi * r - np.sin(np.pi * r)) / (np.pi * r * r) if r > 1e-8 else 0.0
        Y = lambda r: s(r) ** 2 + ds(r) * (0.5 - sici(np.pi * r)[0] / np.pi)
    return L - 2 * quad(lambda r: (L - r) * Y(r), 0, L, limit=400)[0]


# ------------------------------------------------------------------------------------------------- tests
def call_with(f, sp, x, extra_rng_seed=0):
    kw = dict(sp.get("kw", {}))
    a = sp.get("arg")
    if a == "isi":
        return f(np.diff(x), **kw)
    if a == "spk_rng":
        return f(x, np.random.default_rng(extra_rng_seed), **kw)
    if a == "name_t_rng":
        return f("x", x, np.random.default_rng(extra_rng_seed), **kw)
    if a == "pts_meta":
        return f(x, {"applied": []}, **kw)[0]
    if a == "eigs_ref":
        return f(x, C.gue_eigs(1000, 900 + extra_rng_seed), **kw)
    return f(x, **kw)


def t_F01_rail(f, sp):
    vals = []
    for s in SEEDS:
        t = C.gamma_renewal(C.N_EVENTS, 0.3, s)
        vals.append(float(f((t - t[0]) / np.mean(np.diff(t)), **sp.get("kw", {}))[sp["key"]]))
    at = sum(1 for v in vals if v == 0.0)
    return dict(result="RED" if at >= 19 else "GREEN", at_bound=at, values=vals[:5])


def t_F02_positions(f, sp):
    ok, ks_l, n_l = 0, [], []
    for s in SEEDS:
        t, _ = inhom_pair(C.N_EVENTS, s)
        sp_ = np.diff(np.asarray(call_with(f, sp, t), float))
        sp_ = sp_[sp_ > 0]
        k = C.ks_exp(sp_)
        ks_l.append(k); n_l.append(int(sp_.size))
        ok += k <= 1.628 / np.sqrt(sp_.size)
    return dict(result="RED" if ok < 18 else "GREEN", seeds_pass=ok, ks_mean=float(np.mean(ks_l)),
                n_spacings=int(np.median(n_l)))


def t_F02_scalar(f, sp, scale=0.1):
    a, b = [], []
    for s in SEEDS:
        t, u = inhom_pair(2000, s)
        a.append(mean_of(call_with(f, sp, scale * t, s)))
        b.append(mean_of(call_with(f, sp, scale * u, s)))
    keys = sorted(set.intersection(*(set(d) for d in a + b)))
    moved = {}
    for k in keys:
        d = np.array([x[k] - y[k] for x, y in zip(a, b)])
        base = np.mean([y[k] for y in b])
        se = d.std(ddof=1) / np.sqrt(d.size) if d.size > 1 else 0.0
        if abs(d.mean()) > max(3 * se, 0.05 * abs(base)) and np.isfinite(d.mean()):
            moved[k] = dict(inhom=float(np.mean([x[k] for x in a])), oracle=float(base), se=float(se))
    return dict(result="RED" if moved else "GREEN", keys_compared=len(keys), moved=dict(list(moved.items())[:8]))


def t_F04_g1(f, sp):
    t = np.cumsum(C.rng(0, "f04").exponential(0.05, 2000))
    x = dict(numeric_leaves(call_with(f, sp, t)))
    y = dict(numeric_leaves(call_with(f, sp, 1000.0 * t)))
    exempt = set(sp.get("exempt", ()))
    changed = {}
    for k in x:
        if k in y and not any(e in k for e in exempt):
            if x[k].shape != y[k].shape or not np.allclose(x[k], y[k], rtol=1e-9, atol=0, equal_nan=True):
                changed[k] = (x[k][:3].tolist(), y[k][:3].tolist()) if x[k].shape == y[k].shape else "shape changed"
    return dict(result="RED" if changed else "GREEN", compared=len(x), changed=dict(list(changed.items())[:6]))


def t_F03_bands(f, sp, mod_toolkit):
    real = mod_toolkit._classify

    def capture(train, seed):
        got = {}

        def spy(spc):
            q = inspect.currentframe().f_back.f_locals.get("q")
            if q is not None:
                got[int(q)] = np.array(spc, copy=True)
            return real(spc)
        mod_toolkit._classify = spy
        try:
            call_with(f, sp, train, seed)
        finally:
            mod_toolkit._classify = real
        return got

    rows = []
    for s in SEEDS[:5]:
        t = C.poisson(C.N_EVENTS, s, "f03")
        t[::7] = 7.0 * np.round(t[::7] / 7.0)
        t = np.sort(t)
        shuf = t[0] + np.concatenate([[0.0], np.cumsum(C.rng(s, "f03shuf").permutation(np.diff(t)))])
        inj, mat = capture(t, s), capture(shuf, s)
        qs = sorted(q for q in inj if inj[q].size >= 300 and q in mat)
        if len(qs) < 2:
            return dict(result=U, why="no per-band samples reached arithmetic_toolkit._classify")
        crit = lambda a, b: 1.628 * np.sqrt((a.size + b.size) / (a.size * b.size))
        across = max(stats.ks_2samp(inj[q], inj[qs[0]]).statistic / crit(inj[q], inj[qs[0]]) for q in qs[1:])
        sep = max(stats.ks_2samp(inj[q], mat[q]).statistic / crit(inj[q], mat[q]) for q in qs)
        rows.append(dict(seed=s, bands=len(qs), across=float(across), separate=float(sep)))
    red = all(r["across"] <= 1 and r["separate"] <= 1 for r in rows)
    return dict(result="RED" if red else "GREEN", rows=rows)


def t_F05_flat(f, sp):
    ps, means = [], []
    for s in SEEDS:
        ev = C.gue_eigs(2000, s)
        y = np.sort(np.asarray(call_with(f, sp, ev, s), float))
        y = y if sp.get("trimmed") else C.bulk(y)
        ps.append(flat_p(y)); means.append(float(np.mean(np.diff(y))))
    ok = sum(p >= 0.01 for p in ps)
    return dict(result="RED" if ok < 18 else "GREEN", seeds_pass=ok, p_median=float(np.median(ps)),
                mean_spacing=float(np.mean(means)))


def t_F05_deg2(f, sp):
    cond, grid = 11.0, np.linspace(10.0, 500.0, 200_000)
    N2 = lambda T: (T / np.pi) * (np.log(T / (2 * np.pi)) - 1.0) + (T / (2 * np.pi)) * np.log(cond)
    means = []
    for s in SEEDS:
        lo, hi = N2(grid[0]), N2(grid[-1])
        u = lo + np.cumsum(C.rng(s, "f05").exponential(1.0, int(hi - lo) + 50))
        z = np.interp(u[u < hi], N2(grid), grid)
        x = np.asarray(f(z, cond), float)
        means.append(float((x[-1] - x[0]) / (x.size - 1)))
    m = float(np.mean(means))
    return dict(result="RED" if abs(m - 1) > 0.02 else "GREEN", mean_spacing=m)


def t_F06_label(f, sp):
    clock = np.ones(C.N_EVENTS)
    jit = np.diff(np.arange(C.N_EVENTS + 1) + C.rng(0, "f06").normal(0, 0.05, C.N_EVENTS + 1))
    labels = {}
    for name, spc in (("clock", clock), ("jittered", jit)):
        arg = spc if sp["arg"] == "spacings" else np.concatenate([[0.0], np.cumsum(spc)])
        out = f(arg)
        g = sp["get"]
        labels[name] = str(getattr(out, g[1:]) if g.startswith(".") else out[g])
    red = any(v.strip().upper() in ("POISSON", "GOE", "GUE", "GSE") for v in labels.values())   # case-insensitive
    return dict(result="RED" if red else "GREEN", labels=labels)


def t_F11_events(f, sp):
    m = []
    for s in SEEDS:
        a = sp["arg"]
        if a in ("trace", "voltage", "cascade_surprisal", "cascade_hidden"):
            x = C.ar1(100_000, 0.9, s)
            if a == "trace":
                ev = f(x, **sp.get("kw", {}))
            elif a == "voltage":
                ev = f(np.arange(x.size, dtype=float), x, **sp.get("kw", {}))
            elif a == "cascade_surprisal":
                ev = f({"surprisal": x, "hidden_norms": np.vstack([np.zeros_like(x), x])})
            else:
                ev = f({"hidden_norms": np.concatenate([[0.0], x])[None, :]})
        elif a == "count_matrix":
            ev = f(C.rng(s, "cm").poisson(0.2, (50, 20000)).astype(float))
        elif a == "pooled_dt":
            t = C.poisson(20_000, s, "pooled")
            ev = f(t, float(np.mean(np.diff(t))))
        elif a == "events_rng":
            ev = f(C.poisson(C.N_EVENTS, s, "prs"), rng=np.random.default_rng(s))
        ev = np.sort(np.asarray(ev if ev is not None else [], float))
        if ev.size < 50:
            return dict(result=U, why=f"extractor returned {ev.size} events on the no-structure input")
        sp_ = np.diff(ev)
        m.append(C.mass_below(sp_[sp_ > 0]))
    mm = float(np.mean(m))
    return dict(result="RED" if mm < 0.13 else "GREEN", mass03=mm)


def t_F12_rtilde(f, sp):
    full, after = [], []
    for s in SEEDS[:10]:
        x = gue_bulk_positions(16_000, s)
        out = np.asarray(call_with(f, sp, x, s), float)
        spc = out if sp.get("returns") == "spacings" else np.diff(out)
        full.append(C.rtilde(np.diff(x))); after.append(C.rtilde(spc[spc > 0]))
    d = float(np.mean(after) - np.mean(full))
    return dict(result="RED" if abs(d) > 0.02 else "GREEN", rtilde_full=float(np.mean(full)),
                rtilde_after=float(np.mean(after)))


def t_F02_or_F12_unfold(f, sp):
    a, b = t_F02_positions(f, sp), t_F12_rtilde(f, sp)
    return dict(F02=a, F12=b, result="RED" if "RED" in (a["result"], b["result"]) else "GREEN")


def t_F14_phase(f, sp):
    e0 = 1_700_000_000
    d = np.cumsum(C.rng(0, "f14").exponential(1.0, 2000))
    e = e0 + d
    out = f(e, **sp["kw"])
    t = np.asarray(out["t"], float)
    k_exact = []
    for tt in t:                               # phase of t*e mod 1, exact in the integer part
        frac = (Fraction(tt) * e0) % 1
        ph = 2 * np.pi * (float(frac) + tt * d)
        k_exact.append(abs(np.exp(1j * ph).sum()) ** 2 / e.size)
    dk = float(np.max(np.abs(np.asarray(out["K"], float) - np.array(k_exact))))
    max_arg = float(2 * np.pi * t.max() * e.max())
    return dict(result="RED" if max_arg >= 1e9 else "GREEN", max_phase_rad=max_arg, max_abs_dK_vs_exact=dk)


def t_F19_sigma2_ref(f, sp):
    x = gue_bulk_positions(2000, 0)
    out = f(x)
    L = np.asarray(out["L"], float)
    bad, rep = [], {}
    for name, beta in (("gue", 2), ("goe", 1)):
        for Lq in (1.0, 5.0, 10.0):
            v = float(np.interp(Lq, L, np.asarray(out[name], float)))
            ex = sigma2_exact(Lq, beta)
            rep[f"{name}@{Lq:g}"] = dict(site=v, exact=ex, rel=v / ex - 1)
            if Lq in (5.0, 10.0) and abs(v / ex - 1) > 0.01:
                bad.append(f"{name}@{Lq:g}")
    return dict(result="RED" if bad else "GREEN", failing=bad, values=rep)


def t_F20_file(sp):
    import hashlib
    p = Path(LEGACY) / sp["file"]
    g = np.sort(np.load(p, allow_pickle=False).astype(float))
    nsm = (g / (2 * np.pi)) * np.log(g / (2 * np.pi)) - g / (2 * np.pi) + 7.0 / 8.0
    d = np.arange(1, g.size + 1) - nsm
    w = [float(d[i:i + 50].mean()) for i in range(0, g.size - 49, 50)]
    bad = [i for i, v in enumerate(w) if not 0.0 <= v <= 1.0]
    return dict(result="RED" if bad else "GREEN", n=int(g.size), windows_out_of_band=bad[:10],
                sha256=hashlib.sha256(p.read_bytes()).hexdigest(), path=str(p))


KINDS = {"F01_rail": t_F01_rail, "F02_positions": t_F02_positions, "F02_scalar": t_F02_scalar,
         "F04_g1": t_F04_g1, "F05_flat": t_F05_flat, "F05_deg2": t_F05_deg2, "F06_label": t_F06_label,
         "F11_events": t_F11_events, "F12_rtilde": t_F12_rtilde, "F02_or_F12_unfold": t_F02_or_F12_unfold,
         "F14_phase": t_F14_phase, "F19_sigma2_ref": t_F19_sigma2_ref}


# ------------------------------------------------------------------------------------------------- worker
def worker(tree, entries):
    root = SCRATCH / tree
    want = subprocess.run(["git", "-C", LEGACY, "rev-parse", REVS[tree]], capture_output=True, text=True,
                          check=True).stdout.strip()
    if (root / ".ARCHIVED_REV").read_text().strip() != want:
        raise SystemExit(f"REFUSED: {root} is not {want}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    os.chdir(root)
    import matplotlib
    matplotlib.use("Agg")
    for e in entries:
        out = OUT / f"{e['id']}.json"
        if out.exists():
            continue
        sp = SPEC[e["callable"]]
        t0 = time.time()
        try:
            if sp["kind"] == "F20_file":
                res = t_F20_file(sp)
            else:
                mod, fn = e["callable"].split(":")
                via = "import"
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        m = importlib.import_module(mod)
                    f = getattr(m, fn)
                except ModuleNotFoundError:
                    # PATTERNS.md A5: the module's import chain needs a package that is not in the tree; extract
                    # the one self-contained definition verbatim from the archived file and run it alone.
                    import ast
                    src = (root / (mod.replace(".", "/") + ".py")).read_text()
                    node = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == fn][0]
                    ns = {"np": np}
                    exec(compile(ast.get_source_segment(src, node), f"{mod}:{fn}", "exec"), ns)
                    f, via = ns[fn], "A5_verbatim_def"
                if sp["kind"] == "F02F04_scalar":
                    res = dict(F02=t_F02_scalar(f, sp), F04=t_F04_g1(f, sp))
                    res["result"] = "RED" if "RED" in (res["F02"]["result"], res["F04"]["result"]) else "GREEN"
                elif sp["kind"] == "F03_bands":
                    with contextlib.redirect_stdout(io.StringIO()):
                        tk = importlib.import_module("arithmetic_toolkit")
                    res = t_F03_bands(f, sp, tk)
                else:
                    with contextlib.redirect_stdout(io.StringIO()):
                        res = KINDS[sp["kind"]](f, sp)
        except Exception as ex:
            res = dict(result="ERROR", error=f"{type(ex).__name__}: {str(ex)[:300]}",
                       trace=traceback.format_exc()[-1500:])
        res.update(via=locals().get("via", "n/a"), id=e["id"], callable=e["callable"], tree=tree, rev=want, kind=sp["kind"],
                   sites=e["sites"], seconds=round(time.time() - t0, 1))
        out.write_text(json.dumps(res, indent=1, default=float) + "\n")
        print(e["id"], res["result"], f"{res['seconds']}s", flush=True)


def selftest():
    """Refuse unless the 16,000-level tridiagonal GUE matches the dense GUE: radius and <r~>."""
    ev = gue_tridiag(16_000, 0)
    r_tri = np.mean([C.rtilde(np.diff(gue_bulk_positions(16_000, s))) for s in range(3)])
    r_dense = np.mean([C.rtilde(np.diff(C.bulk(C.semicircle_unfold(C.gue_eigs(2000, s))))) for s in range(3)])
    flat = flat_p(gue_bulk_positions(16_000, 1))
    res = dict(edge=float(np.abs(ev).max()), rtilde_tridiag=float(r_tri), rtilde_dense=float(r_dense), flat_p=flat)
    (OUT / "_selftest.json").write_text(json.dumps(res, indent=1) + "\n")
    if not (abs(res["edge"] - 2) < 0.02 and abs(r_tri - r_dense) < 0.01 and flat >= 0.01):
        raise SystemExit(f"REFUSED: self-test {res}")
    print("selftest", res)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        return worker(sys.argv[2], json.loads(Path(sys.argv[3]).read_text()))
    OUT.mkdir(exist_ok=True)
    selftest()
    rows = [json.loads(l) for l in open(SWEEP / "dispositions.jsonl")]
    pairs = {}
    for r in rows:
        if r["disposition"] == "SHAPE" and r.get("callable"):
            tree = "main" if r["on_main"] else "tip"
            pairs.setdefault((tree, r["callable"]), []).append(f"{r['family']}:{r['path']}:{r['blob']}")
    missing = sorted({c for _, c in pairs} - SPEC.keys())
    if missing:
        raise SystemExit(f"REFUSED: no spec for {missing}")
    recs, by_tree = [], {}
    for (tree, c), sites in sorted(pairs.items()):
        sp = SPEC[c]
        eid = f"{tree}__{c.replace(':', '__').replace('.', '_')}"
        if sp["kind"] in (U, "UNTESTED"):
            (OUT / f"{eid}.json").write_text(json.dumps(dict(id=eid, callable=c, tree=tree, kind=sp["kind"],
                                                             result=sp["kind"], why=sp["why"], sites=sites),
                                                        indent=1) + "\n")
            continue
        by_tree.setdefault(tree, []).append(dict(id=eid, callable=c, sites=sites))
    for tree, rev in REVS.items():
        root = SCRATCH / tree
        full = subprocess.run(["git", "-C", LEGACY, "rev-parse", rev], capture_output=True, text=True,
                              check=True).stdout.strip()
        if not (root / ".ARCHIVED_REV").exists():
            root.mkdir(parents=True, exist_ok=True)
            subprocess.run(f"git -C {LEGACY} archive {full} | tar -x -C {root}", shell=True, check=True)
            (root / ".ARCHIVED_REV").write_text(full + "\n")
    for tree, entries in by_tree.items():
        spec_file = OUT / f"_entries_{tree}.json"
        spec_file.write_text(json.dumps(entries, indent=1))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="4")
        subprocess.run([PY, __file__, "--worker", tree, str(spec_file)], env=env, check=False)
    summary = {}
    for p in sorted(OUT.glob("*.json")):
        if p.name.startswith("_"):
            continue
        r = json.loads(p.read_text())
        summary[r["id"]] = dict(callable=r["callable"], tree=r["tree"], result=r["result"], n_sites=len(r["sites"]))
    (OUT / "_SUMMARY.json").write_text(json.dumps(summary, indent=1) + "\n")
    import collections
    print(dict(collections.Counter(v["result"] for v in summary.values())))


if __name__ == "__main__":
    main()

"""T22 -- the F22 origin-shift red path (PATTERNS.md A9, A9.2). Committed before its first site run.

For every SHAPE site at the pinned blob with a callable (dispositions_F22.jsonl, `test` = a SPEC key), the site is
run on three inputs (G realistic GUE, P Poisson control, J jittered lattice; 20 seeds, n = 1,600 each) at grid
offsets u = 0, 1/8, ..., 7/8 under the origin transforms (T-abs translation, T-first sentinel; T-index for an
index anchor). Score per input: D = median over seeds of max_u |stat(u) - stat(0)| / SE, SE = sd over seeds of
stat(0) (ddof 1). Per numeric leaf (A9.3; D of a leaf = max over the transforms):
  a leaf with D_P > 1 is VOID (the shift alone resamples it beyond its SE on the stationary control);
  RED        some non-void leaf has D_G > 1
  WITHIN_SE  every non-void leaf has D_G <= 1
  VOID       no non-void leaf
The witness pair at L = 10 (A9.3; reference anchored count variance must read D_J > 1 and D_P <= 1; the 64-phase
average must read D_J <= 1) runs first; if it does not split, every site result is void and the runner stops.

Legacy code runs from a writable `git archive` of the pin (A6), in one subprocess per site, with an import audit
(T17-self rule): a module whose file resolves outside the archive, the stdlib or the venv makes the entry
UNTESTABLE. A5 sites are extracted verbatim from the pinned blob (redpath/common.load_def).

A9.4 (Will, round 57; committed before the re-grade). (1) Frozen imports: every legacy module a site imports is
served from the blobs of the pin by a meta-path finder (FrozenFinder), whatever directory the site puts on
sys.path (the live tree, the archive or the frozen worktree are all read AS the pin's tree); the frozen audit
requires every loaded module outside the stdlib / venv / sweep/ to be one the finder served, at the archive path
of its pin blob, with the file's git blob sha equal to the pin's. (2) Recalibrated rule: per realization and leaf,
the maximum shift m = max over transforms and offsets of |stat(u) - stat(0)|; the site's statistic T = median of
that maximum over the 20 G seeds; the threshold = max(q99 Poisson, q99 CUE) of the same maximum over R = 400 null
realizations each (n = 1,600, the site's own call and window lengths). Arm A reads m in the statistic's own
units (the literal reading); arm N reads m / SE_input (SE = sd of stat(0) over that input's own realizations).
Arm A grades if its witness splits; otherwise arm N grades if its witness splits; otherwise the re-grade is VOID.
Both arms are reported for every site. See PATTERNS.md A9.4.

Usage: /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py            (witness, then every site)
       /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py --witness  (witness only)
       /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py --worker <spec key>
       /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py --probe <module>     (frozen import audit only)
"""
import contextlib
import hashlib
import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import io
import json
import math
import os
import subprocess
import sys
import sysconfig
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SWEEP = HERE.parent
OUT = HERE / "t22"
SCR = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/"
           "a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/arsv2_r57")    # A9.4 run (A9.3 ran from arsv2_anchor)
ARCH = SCR / "legacy_main"
PY = "/home/combust/fmexplorer/bin/python3"
sys.path.insert(0, str(SWEEP / "redpath"))
import common as C  # noqa: E402

PIN = C.PIN
SEEDS = tuple(range(20))
N = 1600
U = np.arange(8) / 8.0
LIVE = "/home/combust/fmexplorer/criticality_tool"     # the live legacy tree: read AS the pin's tree, never as files
R_NULL = 400                                           # A9.4: null realizations per null
B_BOOT = 1000                                          # A9.4: bootstrap draws for the threshold's interval
Q = 99.0


# --------------------------------------------------------------------------------------------------- inputs
def make_inputs():
    """G: GUE N = 2,000 semicircle-unfolded, central 80% (1,600). P: Poisson n = 1,600. J: k + 0.3 N(0,1)."""
    p = SCR / "t22_inputs.npz"
    if p.exists():
        d = np.load(p)
        return {k: d[k] for k in "GPJ"}
    G = np.array([np.sort(C.bulk(C.semicircle_unfold(C.gue_eigs(2000, s)))) for s in SEEDS])
    P = np.array([C.poisson(N, s, "t22P") for s in SEEDS])
    J = np.array([np.sort(np.arange(N, dtype=float) + 0.3 * C.rng(s, "t22J").standard_normal(N)) for s in SEEDS])
    assert G.shape == P.shape == J.shape == (len(SEEDS), N)
    np.savez(p, G=G, P=P, J=J)
    return dict(G=G, P=P, J=J)


def make_nulls():
    """A9.4 null pools, R_NULL realizations each at n = N, unit density. P0: Poisson (tag t22nullP).
    C0: CUE(N) eigenphases (engine/refs.cue, Haar via QR with the phase fix), rotated by a uniform random angle per
    realization, unfolded x = N * phase / 2pi on [0, N)."""
    p = SCR / "t22_nulls.npz"
    if p.exists():
        d = np.load(p)
        return dict(P0=d["P0"], C0=d["C0"])
    sys.path.insert(0, str(SWEEP.parent))
    from engine import refs
    P0 = np.array([C.poisson(N, r, "t22nullP") for r in range(R_NULL)])
    C0 = np.empty((R_NULL, N))
    for r in range(R_NULL):
        th, _ = refs.cue(N, C.rng(r, "t22nullCUE"))
        phi = C.rng(r, "t22nullCUErot").uniform(0.0, 2 * np.pi)
        C0[r] = np.sort(np.mod(th + phi, 2 * np.pi) * N / (2 * np.pi))
    np.savez(p, P0=P0, C0=C0)
    return dict(P0=P0, C0=C0)


def t_abs(x, u, b=1.0):
    return x + u * b


def t_first(x, u, b=1.0):
    return np.concatenate([[np.round(x[0]) - b - u * b], x])


def t_index(x, j):
    return x[int(j):]


# ---------------------------------------------------------------------------------------------- references
def ref_anchored_zero(x, L):
    k = np.floor(x / L).astype(np.int64)
    k -= k.min()
    return float(np.bincount(k)[1:-1].var())


def ref_anchored_first(x, L):
    k = np.floor((x - x[0]) / L).astype(np.int64)
    return float(np.bincount(k)[:-1].var())


def ref_phase_avg64(x, L):
    return float(np.mean([ref_anchored_zero(x + L * j / 64.0, L) for j in range(64)]))


def readouts(pos):
    """Origin-free readouts of a positions-out site: <r~>, spacing CV, event-anchored count variance at L = 10."""
    if pos is None:
        return dict(rtilde=np.nan, cv=np.nan, s2ev10=np.nan)
    x = np.sort(np.asarray(pos, float))
    x = x[np.isfinite(x)]
    s = np.diff(x)
    s = s[s > 0]
    if s.size < 20:
        return dict(rtilde=np.nan, cv=np.nan, s2ev10=np.nan)
    k = np.arange(x.size)
    end = np.searchsorted(x, x + 10.0 * s.mean(), side="left")
    ok = x + 10.0 * s.mean() <= x[-1]
    return dict(rtilde=C.rtilde(s), cv=float(s.std() / s.mean()), s2ev10=float((end[ok] - k[ok]).var()))


# ------------------------------------------------------------------------------------------------ the spec
# kind: 'import' module:function from the archive, or 'A5' relpath:function verbatim from the pinned blob.
# call(f, x) -> output (any nested numeric structure). exempt: leaf-name substrings not scored, with the reason.
L2 = (10.0,)          # A9.3: L = 3 dropped after the A9 witness VOID (Poisson floor > 1 SE at L = 3)
DESCR = "input descriptor that follows the record span by construction"


def _per_L(fn):
    return lambda f, x: {f"L{L:g}": fn(f, x, L) for L in L2}


def _samples(x, M=20):
    ev = np.floor(np.asarray(x) * M).astype(np.int64)
    ev = ev[ev >= 0]
    return ev, int(np.ceil(np.max(x) * M)) + 1


SPEC = {
    "universality:number_variance": dict(kind="import", call=lambda f, x: f(x)),
    "bridge.observer_b:sigma2_direct_1d": dict(kind="import", call=lambda f, x: f(x, list(L2))),
    "holonomy.transitions:sigma2_at": dict(kind="import", call=lambda f, x: f(x, list(L2))),
    "fullseq.transitions_1d:sigma2": dict(kind="import", call=_per_L(lambda f, x, L: f(x, L))),
    "cross_substrate.axes:II1_sigma2_at_L": dict(kind="import", call=_per_L(lambda f, x, L: f(x, L))),
    "cross_substrate.axes:II2_delta3_at_L": dict(kind="import", call=_per_L(lambda f, x, L: f(x, L))),
    "rigidgate.gate_probe:sigma2": dict(kind="import", call=_per_L(lambda f, x, L: f(x, L, deg=6))),
    "lcap.policy_rederive:sigma2_curves": dict(kind="import", call=lambda f, x: f(lambda n, rng: x, x.size, 1, 0)),
    "lcap.policy_rederive60:sigma2_curves": dict(kind="import", call=lambda f, x: f(lambda n, rng: x, x.size, 1, 0)),
    "sessionK.nns_stats:number_variance": dict(kind="import", call=lambda f, x: f(x, list(L2))),
    "sessionK.nns_stats:delta3": dict(kind="import", call=lambda f, x: f(x, list(L2))),
    "arithmetic_toolkit:fano_curve": dict(kind="import", call=lambda f, x: f(x),
                                          exempt={"T": DESCR, "T_in_mean_sp": DESCR, "mean_sp": DESCR,
                                                  "duration": DESCR,
                                                  "F": "evaluated on a T grid that follows the record duration; the "
                                                       "fixed-T readouts F_at_1/5/20 are scored"}),
    "intermittency:fano_factor": dict(kind="import",
                                      call=lambda f, x: f(*_samples(x), np.array([20, 60, 200])),
                                      exempt={"T_samples": "the window sizes passed in"}),
    "derivflow.track0_harness:sigma2": dict(kind="import", call=_per_L(lambda f, x, L: f(x, L))),
    "A5:arsrh/phase3_sigma2.py:sigma2": dict(kind="A5", call=lambda f, x: f(x, list(L2))),
    "A5:arsrh/phase3b_curvature.py:sigma2": dict(kind="A5", call=lambda f, x: f(x, list(L2))),
    "A5:arsrh/phase5c_followups.py:counts": dict(kind="A5", call=_per_L(lambda f, x, L: f(x, L))),
    "A5:arsrh/phase5d_maass_gate.py:sigma2": dict(kind="A5", call=lambda f, x: f(x, list(L2))),
    "A5:arsrh/scout_zeta_longrange_window.py:sigma2": dict(kind="A5", call=lambda f, x: f(x, list(L2))),
    "A5:arsrh/taskB_falpha.py:sigma2": dict(kind="A5", call=lambda f, x: f(x, list(L2))),
    # exact_N (the Riemann-von Mangoldt counting function) is injected as the identity: the inputs are already
    # unfolded, so u = x - x[0] is what the site computes on unfolded zeros.
    "A5:arsrh/phase6_r040_run.py:measure": dict(kind="A5", extra="exactN", call=lambda f, x: f(x)),
    "A5:arsrh/phase7_exact_moments.py:sampled_var": dict(kind="A5", extra="exactN", call=lambda f, x: f(x)),
    # varS returns (Var S, lnln of the block's central height); the second is a declared height coordinate and is
    # not scored
    "A5:arsrh/scout8_intercept_collision.py:varS": dict(kind="A5", extra="exactN",
                                                        call=lambda f, x: {"varS": f(x, 8)[0]}),
    "A5:arsrh/scout9_audit_the_prediction.py:varS": dict(kind="A5", extra="exactN",
                                                         call=lambda f, x: {"varS": f(x)[0]}),
    "A5:run_primes_scaling.py:fano_scaling_row": dict(kind="A5", extra="fano_curve", call=lambda f, x: f(x, "t22"),
                                                      exempt={"mean_sp": DESCR, "duration": DESCR, "n": DESCR}),
    "approximability.panel_A_gate:box_dim_from_eigs": dict(kind="import", call=lambda f, x: f(x)),
    "approximability.panel_B_cleanroom:sigma2_curve": dict(kind="import", call=lambda f, x: f(x)),
    "approximability.panel_B_farey:window_gate": dict(kind="import", call=lambda f, x: f(x)[2]),
    "cross_substrate.dimension_theory_check:box_counts": dict(kind="import", call=lambda f, x: f(x)[1]),
    "cross_substrate.sturmian_hamiltonian_run:box_dim": dict(kind="import", call=lambda f, x: f(x)),
    "cross_substrate.sturmian_hamiltonian_run:box_counts": dict(kind="import", call=lambda f, x: f(x)[1]),
    "cross_substrate.longrange_discriminator:rate_aware_unfold": dict(kind="import", call=lambda f, x: readouts(f(x))),
    "cross_substrate.population_fingerprint:_avalanche_onsets": dict(kind="import",
                                                                     call=lambda f, x: readouts(f(x, 1.0))),
    "cross_substrate.allen_avalanche:_avalanches": dict(kind="import",
                                                        call=lambda f, x: dict(zip(("sizes", "durations"), f(x, 1.0)))),
    "extractors:extract_modular_bin_events": dict(kind="import", call=lambda f, x: readouts(f(x))),
    "phase22a.ars_classify:unfold_unit_mean_windowed": dict(kind="import", transforms=("index",),
                                                            call=lambda f, x: readouts(f(x))),
    # A9.4, declared before the frozen-import rerun: the module's top level puts $HOME/fmexplorer/riemann_explorer
    # on sys.path, and its import chain loaded scanner.py from there (A9 audit: 'scanner:
    # /home/combust/fmexplorer/riemann_explorer/scanner.py'). That directory is not in the pinned commit (not a git
    # repo), so no frozen version of it exists. The def is self-contained (numpy only), so it is extracted verbatim
    # from the pinned blob (A5), as for _density_cv below. The frozen import probe of the module is recorded in
    # t22/_frozen_probe.json.
    "rf_lenses.threadA_wiener_khinchin:rate_variability": dict(kind="A5", rel="rf_lenses/threadA_wiener_khinchin.py",
                                                               call=lambda f, x: f(x)),
    # import needs sessionK/ on sys.path (ModuleNotFoundError: nns_stats, first run); the def is self-contained,
    # so it is extracted verbatim (A5), as redpath/sites.py does on ModuleNotFoundError
    "sessionK.partC_refusal_zoo:_density_cv": dict(kind="A5", rel="sessionK/partC_refusal_zoo.py",
                                                   call=lambda f, x: f(x)),
    # t_start / t_end are explicit: the grid is fixed at [0, 1600) for every offset, so T-abs moves the data across it
    "phase32b.per_cell_decomposition:per_cell_per_window_p7": dict(kind="import",
                                                                   call=lambda f, x: f(x, 0.0, float(N)),
                                                                   exempt={"per_window_n": "event counts per window "
                                                                                           "(a descriptor)",
                                                                           "total_events": DESCR,
                                                                           "n_windows_used": DESCR}),
}


# --------------------------------------------------------------------------------------------------- scoring
def leaves(out):
    """Numeric leaves of an output as {name: 1-D float array} (redpath/sites.numeric_leaves, one implementation)."""
    import sites as S
    if isinstance(out, (int, float, np.floating, np.integer)) and not isinstance(out, bool):
        return {"value": np.asarray([float(out)])}
    if out is None:
        return {"value": np.asarray([np.nan])}
    return {k or "value": np.asarray(v, float).ravel() for k, v in S.numeric_leaves(out)}


def evaluate(call, X, transform, exempt=()):
    """stats[s][u] -> leaves, for one input array X (seeds x n) and one transform."""
    rows = []
    for s in range(X.shape[0]):
        x = X[s]
        r = []
        for k, u in enumerate(U):
            xx = t_index(x, k) if transform == "index" else (t_abs if transform == "abs" else t_first)(x, u)
            with contextlib.redirect_stdout(io.StringIO()):
                r.append({k_: v for k_, v in leaves(call(xx)).items() if not any(e == k_ or k_.startswith(e + ".")
                                                                                  for e in exempt)})
        rows.append(r)
    return rows


def score(rows):
    """D per scalar leaf. Leaf arrays whose length is not fixed across calls are summarised as mean and var."""
    names = set().union(*(set(d) for r in rows for d in r))
    scal = {}
    for nm in sorted(names):
        arrs = [[d.get(nm, np.asarray([np.nan])) for d in r] for r in rows]
        lens = {a.size for r in arrs for a in r}
        if len(lens) == 1:
            n = lens.pop()
            for i in range(n):
                scal[f"{nm}[{i}]" if n > 1 else nm] = np.array([[a[i] for a in r] for r in arrs], float)
        else:
            for tag, fn in (("mean", np.nanmean), ("var", np.nanvar)):
                with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
                    __import__("warnings").simplefilter("ignore")
                    scal[f"{nm}.{tag}"] = np.array([[fn(a) if a.size else np.nan for a in r] for r in arrs], float)
    res = {}
    for nm, st in scal.items():                                  # st: seeds x offsets
        ok = np.isfinite(st[:, 0])
        if ok.sum() < 10:
            res[nm] = dict(D=None, note=f"stat(0) finite in {int(ok.sum())} seeds; leaf dropped")
            continue
        s0 = st[ok, 0]
        se = float(np.std(s0, ddof=1))
        d = st[ok] - s0[:, None]
        flips = int(np.sum(~np.isfinite(d)))
        dev = np.where(np.isfinite(d), np.abs(d), np.inf).max(axis=1)
        med = float(np.median(dev))
        if se == 0.0:
            D = 0.0 if med == 0.0 else math.inf
        else:
            D = med / se
        res[nm] = dict(D=D, se=se, median_maxdev=med, mean0=float(np.mean(s0)), nan_flips=flips)
    return res


def summarise(per_tr):
    """per_tr: {transform: {leaf: dict}} -> (D, leaf, transform)."""
    best = (0.0, None, None)
    for tr, lv in per_tr.items():
        for nm, r in lv.items():
            if r.get("D") is not None and r["D"] > best[0]:
                best = (r["D"], nm, tr)
    return best


def leaf_table(out):
    """{leaf: {inp: max over transforms of D}} (None where the leaf was dropped or absent for that input)."""
    tab = {}
    for inp, o in out.items():
        for tr, lv in o["leaves"].items():
            for nm, r in lv.items():
                cur = tab.setdefault(nm, {}).get(inp)
                d = r.get("D")
                if d is not None and (cur is None or d > cur):
                    tab[nm][inp] = d
    return tab


def run_site(call, X, transforms, exempt=(), rows=None):
    """A9.3 rule (kept unchanged; rows may be passed precomputed as rows[inp][transform])."""
    out = {}
    for inp in "GPJ":
        per_tr = {tr: score(rows[inp][tr] if rows else evaluate(call, X[inp], tr, exempt)) for tr in transforms}
        D, leaf, tr = summarise(per_tr)
        out[inp] = dict(D=D, leaf=leaf, transform=tr, leaves=per_tr)
    tab = leaf_table(out)
    live = {nm: t for nm, t in tab.items() if t.get("P") is not None and t["P"] <= 1 and t.get("G") is not None}
    void = sorted(set(tab) - set(live))
    if not live:
        outcome = "VOID"
    else:
        outcome = "RED" if any(t["G"] > 1 for t in live.values()) else "WITHIN_SE"
    worst = max(live.items(), key=lambda kv: kv[1]["G"]) if live else (None, {})
    out["_leaves"] = dict(table=tab, void=void, n_live=len(live), worst_live_leaf=worst[0],
                          worst_live=dict(worst[1]))
    return outcome, out


# ------------------------------------------------------------------------------------- A9.4 recalibrated rule
def mats_all(rows_by_input):
    """{inp: rows} -> {inp: {leaf: realizations x offsets}}, one leaf naming for all inputs (a leaf whose length
    is not the same in every call of every input is summarised as mean and var, as score() does)."""
    import warnings
    names = set().union(*(set(d) for rows in rows_by_input.values() for r in rows for d in r))
    out = {inp: {} for inp in rows_by_input}
    for nm in sorted(names):
        arrs = {inp: [[d.get(nm, np.asarray([np.nan])) for d in r] for r in rows] for inp, rows in rows_by_input.items()}
        lens = {a.size for A in arrs.values() for r in A for a in r}
        for inp, A in arrs.items():
            if len(lens) == 1:
                n = next(iter(lens))
                for i in range(n):
                    out[inp][f"{nm}[{i}]" if n > 1 else nm] = np.array([[a[i] for a in r] for r in A], float)
            else:
                for tag, fn in (("mean", np.nanmean), ("var", np.nanvar)):
                    with np.errstate(all="ignore"), warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        out[inp][f"{nm}.{tag}"] = np.array([[fn(a) if a.size else np.nan for a in r] for r in A], float)
    return out


def per_real(st):
    """realizations x offsets -> (stat(0), m): m = max_u |stat(u) - stat(0)|; inf on a finite -> non-finite flip;
    NaN where stat(0) is not finite."""
    s0 = st[:, 0]
    with np.errstate(all="ignore"):
        d = st - s0[:, None]
    m = np.where(np.isfinite(d), np.abs(d), np.inf).max(axis=1)
    m[~np.isfinite(s0)] = np.nan
    return s0, m


def sd1(s0):
    s0 = s0[np.isfinite(s0)]
    return float(np.std(s0, ddof=1)) if s0.size > 1 else np.nan


def normed(m, se):
    if se == 0.0:
        return np.where(np.isnan(m), np.nan, np.where(m == 0.0, 0.0, np.inf))
    return m / se


def q99(v):
    """99th percentile (linear interpolation between order statistics), NaN excluded, inf kept (an inf order
    statistic at the interpolation point makes the threshold inf)."""
    v = np.sort(v[~np.isnan(v)])
    if v.size == 0:
        return np.nan
    pos = Q / 100.0 * (v.size - 1)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    if not np.isfinite(v[hi]):
        return math.inf
    return float(v[lo] + (pos - lo) * (v[hi] - v[lo]))


def realization_values(per_tr, arm, idx=None):
    """per_tr: {tr: (s0, m)} for one input -> per-realization max over transforms (arm A: m; arm N: m / SE, SE =
    sd of stat(0) over this input's realizations, or over the resample idx)."""
    vals = []
    for s0, m in per_tr.values():
        if idx is not None:
            s0, m = s0[idx], m[idx]
        vals.append(m if arm == "A" else normed(m, sd1(s0)))
    V = np.vstack(vals)
    with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
        __import__("warnings").simplefilter("ignore")
        return np.where(np.all(np.isnan(V), axis=0), np.nan, np.nanmax(np.where(np.isnan(V), -np.inf, V), axis=0))


def score_leaf_a94(G, nulls, leaf):
    """G, nulls[name]: {tr: realizations x offsets} for one leaf. Returns {arm: result} (A9.4)."""
    trs = [tr for tr in G if np.isfinite(G[tr][:, 0]).sum() >= 10
           and all(np.isfinite(nl[tr][:, 0]).mean() >= 0.5 for nl in nulls.values())]
    if not trs:
        return {arm: dict(live=False, note="stat(0) finite in < 10 G seeds or < 50% of a null's realizations")
                for arm in "AN"}
    pr = {inp: {tr: per_real(X[tr]) for tr in trs} for inp, X in dict(G=G, **nulls).items()}
    out = {}
    for arm in "AN":
        g = realization_values(pr["G"], arm)
        gg = g[~np.isnan(g)]
        T = float(np.median(gg)) if gg.size >= 10 else np.nan
        th = {nm: q99(realization_values(pr[nm], arm)) for nm in nulls}
        theta = max(th.values())
        r = dict(T=T, theta=theta, **{f"q99_{nm}": v for nm, v in th.items()}, transforms=trs,
                 n_null={nm: int(np.sum(~np.isnan(realization_values(pr[nm], arm)))) for nm in nulls})
        if not np.isfinite(T) or not np.isfinite(theta):
            out[arm] = dict(r, live=False, note="T undefined or a null threshold infinite (the leaf cannot fire)")
            continue
        rng = C.rng(0, f"t22boot:{arm}:{leaf}")
        boot = np.empty(B_BOOT)
        for b in range(B_BOOT):
            boot[b] = max(q99(realization_values(pr[nm], arm, rng.integers(0, len(nulls[nm][trs[0]]),
                                                                            len(nulls[nm][trs[0]]))))
                          for nm in nulls)
        lo, hi = (float(x) for x in np.percentile(boot[np.isfinite(boot)], [2.5, 97.5])) \
            if np.isfinite(boot).any() else (math.inf, math.inf)
        out[arm] = dict(r, live=True, red=bool(T > theta), theta_ci95=[lo, hi], margin=bool(lo <= T <= hi),
                        ratio=T / theta if theta > 0 else (math.inf if T > 0 else 0.0),
                        frac_G_above=float(np.mean(gg > theta)))
    return out


def run_site_a94(rows, transforms, real="G"):
    """rows[inp][tr] for inp in (real, P0, C0) -> {arm: site result} (A9.4). real = G for sites, J for the witness."""
    by_tr = {tr: mats_all({inp: rows[inp][tr] for inp in (real, "P0", "C0")}) for tr in transforms}
    leaves_ = sorted(set().union(*(set(by_tr[tr][real]) for tr in transforms)))
    per_leaf = {}
    for lf in leaves_:
        G = {tr: by_tr[tr][real][lf] for tr in transforms if lf in by_tr[tr][real]}
        nulls = {nm: {tr: by_tr[tr][nm][lf] for tr in G if lf in by_tr[tr][nm]} for nm in ("P0", "C0")}
        G = {tr: v for tr, v in G.items() if all(tr in nulls[nm] for nm in nulls)}
        if not G:
            per_leaf[lf] = {arm: dict(live=False, note="leaf absent on a null input") for arm in "AN"}
            continue
        per_leaf[lf] = score_leaf_a94(G, nulls, lf)
    res = {}
    for arm in "AN":
        live = {lf: r[arm] for lf, r in per_leaf.items() if r[arm].get("live")}
        if not live:
            outcome = "VOID"
        else:
            outcome = "RED" if any(r["red"] for r in live.values()) else "WITHIN_NULL"
        worst = max(live.items(), key=lambda kv: kv[1]["ratio"]) if live else (None, {})
        res[arm] = dict(result=outcome, n_live_leaves=len(live), n_red_leaves=sum(r["red"] for r in live.values()),
                        red_leaves=sorted(lf for lf, r in live.items() if r["red"]),
                        void_leaves=sorted(set(per_leaf) - set(live)), worst_leaf=worst[0],
                        worst={k: worst[1].get(k) for k in ("T", "theta", "q99_P0", "q99_C0", "theta_ci95", "margin",
                                                             "ratio", "frac_G_above")},
                        margin=any(r["margin"] for r in live.values()))
    return res, per_leaf


def all_rows(call, X, inputs, transforms, exempt=()):
    return {inp: {tr: evaluate(call, X[inp], tr, exempt) for tr in transforms} for inp in inputs}


# --------------------------------------------------------------------------------------------------- witness
def witness(X):
    res, ok = {}, True
    for name, fn, tr in (("anchored_zero", ref_anchored_zero, "abs"), ("anchored_first", ref_anchored_first, "first"),
                         ("phase_avg64", ref_phase_avg64, "abs")):
        for L in L2:
            r = {}
            for inp in "JPG":
                lv = score(evaluate(lambda x: fn(x, L), X[inp], tr))["value"]
                r[inp] = lv
            res[f"{name}@L{L:g}"] = r
    for L in L2:                                                       # A9.3: L = 10
        for name in ("anchored_zero", "anchored_first"):
            r = res[f"{name}@L{L:g}"]
            ok &= r["J"]["D"] > 1 and r["P"]["D"] <= 1
        ok &= res[f"phase_avg64@L{L:g}"]["J"]["D"] <= 1
    return ok, res


def witness_a94(X):
    """A9.4 witness: the anchored references (zero, first event) on J must read RED and the 64-phase average must
    not, per arm, against the Poisson / CUE nulls at L = 10. Returns ({arm: split}, detail)."""
    res = {}
    for name, fn, tr in (("anchored_zero", ref_anchored_zero, "abs"), ("anchored_first", ref_anchored_first, "first"),
                         ("phase_avg64", ref_phase_avg64, "abs")):
        for L in L2:
            rows = all_rows(lambda x: fn(x, L), X, ("J", "P0", "C0"), (tr,))
            res[f"{name}@L{L:g}"] = run_site_a94(rows, (tr,), real="J")[0]
    split = {}
    for arm in "AN":
        ok = True
        for L in L2:
            for name in ("anchored_zero", "anchored_first"):
                ok &= res[f"{name}@L{L:g}"][arm]["result"] == "RED"
            ok &= res[f"phase_avg64@L{L:g}"][arm]["result"] == "WITHIN_NULL"
        split[arm] = bool(ok)
    return split, res


def grading_arm(split):
    """Sealed order (A9.4): arm A if its witness splits, else arm N if its witness splits, else None (VOID)."""
    return "A" if split["A"] else ("N" if split["N"] else None)


# ------------------------------------------------------------------------------------------- frozen imports
class FrozenFinder(importlib.abc.MetaPathFinder):
    """Serve legacy modules from the blobs of the pin. A sys.path entry inside the live tree, the archive or the
    frozen worktree is read AS the pin's tree at the same relative directory (a file the pin does not have there
    does not exist); any other entry is searched as usual. Modules are executed from the blob bytes with
    __file__ at the archive copy of that blob."""

    def __init__(self):
        out = subprocess.run(["git", "-C", C.LEGACY, "ls-tree", "-r", "-z", PIN], capture_output=True,
                             check=True).stdout
        self.tree = {}
        for rec in out.split(b"\0"):
            if rec:
                meta, path = rec.split(b"\t", 1)
                _, typ, sha = meta.split()
                if typ == b"blob":
                    self.tree[path.decode()] = sha.decode()
        self.dirs = {"/".join(p.split("/")[:i]) for p in self.tree for i in range(1, p.count("/") + 1)}
        self.roots = sorted({os.path.realpath(r) for r in (LIVE, str(ARCH), C.LEGACY)}, key=len, reverse=True)
        self.served = {}

    def rel(self, entry):
        e = os.path.realpath(entry or os.getcwd())
        for r in self.roots:
            if e == r:
                return ""
            if e.startswith(r + os.sep):
                return os.path.relpath(e, r)
        return None

    def blob(self, rel):
        return subprocess.run(["git", "-C", C.LEGACY, "cat-file", "blob", self.tree[rel]], capture_output=True,
                              check=True).stdout

    def find_spec(self, fullname, path=None, target=None):
        name = fullname.rpartition(".")[2]
        ns = []
        for e in (list(path) if path is not None else list(sys.path)):
            if not isinstance(e, str):
                continue
            rel = self.rel(e)
            if rel is None:
                spec = importlib.machinery.PathFinder.find_spec(fullname, [e])
                if spec is not None and spec.loader is not None:
                    return spec
                if spec is not None and spec.submodule_search_locations:
                    ns.extend(spec.submodule_search_locations)
                continue
            base = os.path.normpath(f"{rel}/{name}" if rel else name)
            for cand, pkg in ((base + "/__init__.py", True), (base + ".py", False)):
                if cand in self.tree:
                    origin = str(ARCH / cand)
                    spec = importlib.util.spec_from_loader(fullname, BlobLoader(self, cand), origin=origin,
                                                           is_package=pkg)
                    spec.has_location = True
                    if pkg:
                        spec.submodule_search_locations = [os.path.dirname(origin)]
                    return spec
            if base in self.dirs:
                ns.append(str(ARCH / base))
        if ns:
            spec = importlib.machinery.ModuleSpec(fullname, None, is_package=True)
            spec.submodule_search_locations = ns
            return spec
        return None


class BlobLoader(importlib.abc.Loader):
    def __init__(self, finder, rel):
        self.f, self.rel = finder, rel

    def create_module(self, spec):
        return None

    def get_filename(self, fullname=None):
        return str(ARCH / self.rel)

    def get_source(self, fullname=None):
        return self.f.blob(self.rel).decode("utf-8")

    def exec_module(self, module):
        src = self.f.blob(self.rel)
        self.f.served[module.__name__] = (self.rel, self.f.tree[self.rel])
        exec(compile(src, str(ARCH / self.rel), "exec", dont_inherit=True), module.__dict__)


def git_blob_sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def frozen_audit(finder):
    """Every loaded module with a file is stdlib / venv / sweep/, or one the finder served from the pin: its file
    is the archive copy of the served blob and the file's git blob sha equals the pin's. Returns (bad, loaded)."""
    paths = sysconfig.get_paths()
    ok_roots = sorted({f(r) + os.sep for r in (paths["stdlib"], paths["platstdlib"], paths["purelib"],
                                               paths["platlib"], str(SWEEP)) for f in (os.path.realpath, os.path.abspath)})
    arch = os.path.realpath(ARCH) + os.sep
    bad, loaded = [], []
    for name, m in sorted(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        ab = os.path.realpath(f)
        if ab.startswith(arch):
            rel = os.path.relpath(ab, arch[:-1])
            sv = finder.served.get(name)
            sha = git_blob_sha(ab)
            if sv is None or sv[0] != rel or sv[1] != finder.tree.get(rel) or sha != sv[1]:
                bad.append(f"{name}: {ab} (served {sv}, pin {finder.tree.get(rel)}, file {sha})")
            else:
                loaded.append(dict(module=name, path=rel, blob=sha))
        elif not any(ab.startswith(r) or os.path.abspath(f).startswith(r) for r in ok_roots):
            bad.append(f"{name}: {ab}")
    for name, (rel, sha) in finder.served.items():
        m = sys.modules.get(name)
        if m is not None and os.path.realpath(getattr(m, "__file__", "") or "") != os.path.realpath(ARCH / rel):
            bad.append(f"{name}: served {rel} but __file__ is {getattr(m, '__file__', None)}")
    return bad, loaded


# ---------------------------------------------------------------------------------------------------- worker
# A9.3 audit (live-tree imports made the entry UNTESTABLE); superseded in the worker by frozen_audit (A9.4)
def allowed_roots():
    paths = sysconfig.get_paths()
    return [str(ARCH), paths["stdlib"], paths["platstdlib"], paths["purelib"], paths["platlib"], str(SWEEP)]


def import_audit():
    roots = [os.path.realpath(r) for r in allowed_roots()] + allowed_roots()
    bad = []
    for name, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and not any(os.path.abspath(f).startswith(r) or os.path.realpath(f).startswith(r) for r in roots):
            bad.append(f"{name}: {f}")
    return bad


def load_callable(key, sp):
    if sp["kind"] == "A5":
        rel, fn = (sp["rel"], key.split(":")[1]) if "rel" in sp else key.split(":")[1:]
        extra = {"math": math}
        if sp.get("extra") == "exactN":
            from scipy.stats import kurtosis, skew
            extra.update(exact_N=lambda g: np.asarray(g, float), skew=skew, kurtosis=kurtosis)
        if sp.get("extra") == "fano_curve":
            with contextlib.redirect_stdout(io.StringIO()):
                extra["fano_curve"] = importlib.import_module("arithmetic_toolkit").fano_curve
        f, blob_sha = C.load_def(rel, fn, extra)
        return f, f"A5 verbatim def from {PIN[:12]}:{rel} (file sha256 {blob_sha[:16]})"
    mod, fn = key.split(":")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        m = importlib.import_module(mod)
    return getattr(m, fn), f"import {mod} from the archive of {PIN[:12]}"


def cap_memory(gb):
    """RLIMIT_AS cap for this process (the gates/common.py guard)."""
    import resource
    b = int(gb * 2 ** 30)
    resource.setrlimit(resource.RLIMIT_AS, (b, b))


def mem_available_gb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) / 2 ** 20
    raise RuntimeError("MemAvailable not found")


def entry_path(key):
    return OUT / (key.replace(":", "__").replace("/", "_").replace(".", "_") + ".json")


def frozen_env():
    rev = (ARCH / ".ARCHIVED_REV").read_text().strip()
    if rev != PIN:
        raise SystemExit(f"REFUSED: {ARCH} is not {PIN}")
    sys.dont_write_bytecode = True
    finder = FrozenFinder()
    sys.meta_path.insert(0, finder)
    sys.path.insert(0, str(ARCH))
    os.chdir(ARCH)
    import matplotlib
    matplotlib.use("Agg")
    return finder


def probe(mod):
    """Import one legacy module under the frozen finder and report the audit (no statistic is computed)."""
    finder = frozen_env()
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            importlib.import_module(mod)
        err = None
    except Exception as ex:
        err = f"{type(ex).__name__}: {str(ex)[:300]}"
    bad, loaded = frozen_audit(finder)
    print(json.dumps(dict(module=mod, import_error=err, frozen_audit=bad or "clean", modules_from_pin=loaded)))


def worker(key):
    finder = frozen_env()
    cap_memory(float(os.environ.get("T22_MEM_GB", "8")))
    sp = SPEC[key]
    X = make_inputs()
    if not (SCR / "t22_nulls.npz").exists():
        raise SystemExit("REFUSED: null pools not built (run the main entry first)")
    X.update(make_nulls())
    wit = json.loads((OUT / "_witness.json").read_text())["A9_4"]
    arm = wit["grading_arm"]
    t0 = time.time()
    try:
        f, via = load_callable(key, sp)
        trs = sp.get("transforms", ("abs", "first"))
        ex = tuple(sp.get("exempt", {}))
        rows = all_rows(lambda x: sp["call"](f, x), X, ("G", "P", "J", "P0", "C0"), trs, ex)
        outcome, detail = run_site(None, X, trs, ex, rows=rows)                  # A9.3 rule, unchanged
        a94, per_leaf = run_site_a94(rows, trs)                                  # A9.4
        bad, loaded = frozen_audit(finder)
        wl = detail["_leaves"]["worst_live"]
        old = dict(result=outcome, worst_live_leaf=detail["_leaves"]["worst_live_leaf"], D_G=wl.get("G"),
                   D_P=wl.get("P"), D_J=wl.get("J"), n_live_leaves=detail["_leaves"]["n_live"],
                   void_leaves=detail["_leaves"]["void"], max_D_any_leaf={i: detail[i]["D"] for i in "GPJ"},
                   detail=detail)
        res = dict(result=a94[arm]["result"] if arm else "VOID", rule=f"A9.4-{arm}" if arm else "A9.4-VOID",
                   grading_arm=arm, via=via, A9_4=a94, A9_4_leaves=per_leaf, A9_3=old,
                   exempt=sp.get("exempt", {}), import_audit=bad or "clean", frozen_audit=True,
                   modules_from_pin=loaded)
        if bad:
            res.update(result="UNTESTABLE", result_before_audit=res["result"],
                       why="frozen import audit: a loaded module is not the pin's blob (A9.4)")
    except Exception as ex:
        res = dict(result="ERROR", rule="A9.4", error=f"{type(ex).__name__}: {str(ex)[:300]}",
                   trace=traceback.format_exc()[-1500:])
    res.update(key=key, rev=PIN, seconds=round(time.time() - t0, 1))
    entry_path(key).write_text(json.dumps(res, indent=1, default=float) + "\n")
    a = res.get("A9_4", {})
    print(key, res["result"], {k: (v["result"], v["worst"].get("ratio")) for k, v in a.items()},
          "A9.3:", res.get("A9_3", {}).get("result"), f"{res['seconds']}s", flush=True)


def ensure_archive():
    if (ARCH / ".ARCHIVED_REV").exists():
        return
    ARCH.mkdir(parents=True, exist_ok=True)
    subprocess.run(f"git -C {C.LEGACY} archive {PIN} | tar -x -C {ARCH}", shell=True, check=True)
    (ARCH / ".ARCHIVED_REV").write_text(PIN + "\n")


PROBE_MODULES = ("rigidgate.gate_probe", "lcap.policy_rederive", "lcap.policy_rederive60", "holonomy.transitions",
                 "rf_lenses.threadA_wiener_khinchin")


def env_for_workers():
    return dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="4",
                OPENBLAS_NUM_THREADS="4", MKL_NUM_THREADS="4")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--worker":
        return worker(sys.argv[2])
    if len(sys.argv) > 2 and sys.argv[1] == "--probe-one":
        return probe(sys.argv[2])
    OUT.mkdir(exist_ok=True)
    ensure_archive()
    if len(sys.argv) > 1 and sys.argv[1] == "--probe":
        out = []
        for m in PROBE_MODULES:
            p = subprocess.run([PY, __file__, "--probe-one", m], env=env_for_workers(), capture_output=True, text=True)
            out.append(json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else
                       dict(module=m, probe_error=p.stderr[-800:]))
            print(m, out[-1].get("import_error"), out[-1].get("frozen_audit", out[-1].get("probe_error")), flush=True)
        (OUT / "_frozen_probe.json").write_text(json.dumps(out, indent=1) + "\n")
        return
    X = make_inputs()
    X.update(make_nulls())
    ok, wres = witness(X)                                                         # A9.3 witness, unchanged
    split, w94 = witness_a94(X)                                                   # A9.4 witness
    arm = grading_arm(split)
    (OUT / "_witness.json").write_text(json.dumps(dict(
        A9_3=dict(split=ok, refs=wres),
        A9_4=dict(split=split, grading_arm=arm, refs=w94, R_null=R_NULL, B_boot=B_BOOT, q=Q)),
        indent=1, default=float) + "\n")
    for k, r in wres.items():
        print("witness A9.3", k, {i: round(r[i]["D"], 3) for i in "JPG"}, flush=True)
    for k, r in w94.items():
        print("witness A9.4", k, {a: (r[a]["result"], r[a]["worst"]) for a in "AN"}, flush=True)
    print("A9.4 witness split:", split, "grading arm:", arm, flush=True)
    if not ok:
        raise SystemExit("VOID: the A9.3 witness pair did not split; no site is run")
    if len(sys.argv) > 1 and sys.argv[1] == "--witness":
        return
    rows = [json.loads(l) for l in open(HERE / "dispositions_F22.jsonl")]
    keys = sorted({r["test"] for r in rows if r["disposition"] == "SHAPE" and r["on_main"] and r["test"]
                   and not r["test"].startswith("UNTESTABLE")})
    missing = sorted(set(keys) - SPEC.keys())
    if missing:
        raise SystemExit(f"REFUSED: no T22 spec for {missing}")
    only = os.environ.get("T22_ONLY")
    todo = [k for k in keys if (not only or k in only.split(","))
            and not (entry_path(k).exists() and "A9_4" in json.loads(entry_path(k).read_text()))]
    jobs = int(os.environ.get("T22_JOBS", "1"))
    running = []
    for k in todo:
        while len(running) >= jobs or (running and mem_available_gb() < 10):
            running = [p for p in running if p.poll() is None]
            if len(running) >= jobs or (running and mem_available_gb() < 10):
                time.sleep(2)
        running.append(subprocess.Popen([PY, __file__, "--worker", k], env=env_for_workers()))
    for p in running:
        p.wait()


if __name__ == "__main__":
    main()

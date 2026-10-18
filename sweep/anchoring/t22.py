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

Usage: /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py            (witness, then every site)
       /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py --witness  (witness only)
       /home/combust/fmexplorer/bin/python3 sweep/anchoring/t22.py --worker <spec key>
"""
import contextlib
import importlib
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
           "a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/arsv2_anchor")
ARCH = SCR / "legacy_main"
PY = "/home/combust/fmexplorer/bin/python3"
sys.path.insert(0, str(SWEEP / "redpath"))
import common as C  # noqa: E402

PIN = C.PIN
SEEDS = tuple(range(20))
N = 1600
U = np.arange(8) / 8.0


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
    "rf_lenses.threadA_wiener_khinchin:rate_variability": dict(kind="import", call=lambda f, x: f(x)),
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


def run_site(call, X, transforms, exempt=()):
    out = {}
    for inp in "GPJ":
        per_tr = {tr: score(evaluate(call, X[inp], tr, exempt)) for tr in transforms}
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


# ---------------------------------------------------------------------------------------------------- worker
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


def worker(key):
    rev = (ARCH / ".ARCHIVED_REV").read_text().strip()
    if rev != PIN:
        raise SystemExit(f"REFUSED: {ARCH} is not {PIN}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ARCH))
    os.chdir(ARCH)
    import matplotlib
    matplotlib.use("Agg")
    sp = SPEC[key]
    X = make_inputs()
    t0 = time.time()
    try:
        f, via = load_callable(key, sp)
        outcome, detail = run_site(lambda x: sp["call"](f, x), X, sp.get("transforms", ("abs", "first")),
                                   tuple(sp.get("exempt", {})))
        bad = import_audit()
        wl = detail["_leaves"]["worst_live"]
        res = dict(result=outcome, via=via, worst_live_leaf=detail["_leaves"]["worst_live_leaf"],
                   D_G=wl.get("G"), D_P=wl.get("P"), D_J=wl.get("J"), n_live_leaves=detail["_leaves"]["n_live"],
                   void_leaves=detail["_leaves"]["void"], max_D_any_leaf={i: detail[i]["D"] for i in "GPJ"},
                   detail=detail, exempt=sp.get("exempt", {}), import_audit=bad or "clean")
        if bad:
            res.update(result="UNTESTABLE", result_before_audit=outcome,
                       why="import audit: modules resolved outside the archive / stdlib / venv (T17-self rule)")
    except Exception as ex:
        res = dict(result="ERROR", error=f"{type(ex).__name__}: {str(ex)[:300]}", trace=traceback.format_exc()[-1500:])
    res.update(key=key, rev=PIN, seconds=round(time.time() - t0, 1))
    (OUT / (key.replace(":", "__").replace("/", "_").replace(".", "_") + ".json")).write_text(
        json.dumps(res, indent=1, default=float) + "\n")
    print(key, res["result"], {k: res.get(k) for k in ("D_G", "D_P", "D_J")}, f"{res['seconds']}s", flush=True)


def ensure_archive():
    if (ARCH / ".ARCHIVED_REV").exists():
        return
    ARCH.mkdir(parents=True, exist_ok=True)
    subprocess.run(f"git -C {C.LEGACY} archive {PIN} | tar -x -C {ARCH}", shell=True, check=True)
    (ARCH / ".ARCHIVED_REV").write_text(PIN + "\n")


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--worker":
        return worker(sys.argv[2])
    OUT.mkdir(exist_ok=True)
    X = make_inputs()
    ok, wres = witness(X)
    (OUT / "_witness.json").write_text(json.dumps(dict(split=ok, refs=wres), indent=1, default=float) + "\n")
    for k, r in wres.items():
        print("witness", k, {i: round(r[i]["D"], 3) for i in "JPG"}, flush=True)
    if not ok:
        raise SystemExit("VOID: the witness pair did not split; no site is run")
    if len(sys.argv) > 1 and sys.argv[1] == "--witness":
        return
    ensure_archive()
    rows = [json.loads(l) for l in open(HERE / "dispositions_F22.jsonl")]
    keys = sorted({r["test"] for r in rows if r["disposition"] == "SHAPE" and r["on_main"] and r["test"]
                   and not r["test"].startswith("UNTESTABLE")})
    missing = sorted(set(keys) - SPEC.keys())
    if missing:
        raise SystemExit(f"REFUSED: no T22 spec for {missing}")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="4",
               OPENBLAS_NUM_THREADS="4", MKL_NUM_THREADS="4")
    only = os.environ.get("T22_ONLY")
    for k in keys:
        if only and k != only:
            continue
        if (OUT / (k.replace(":", "__").replace("/", "_").replace(".", "_") + ".json")).exists():
            continue
        subprocess.run([PY, __file__, "--worker", k], env=env, check=False)


if __name__ == "__main__":
    main()

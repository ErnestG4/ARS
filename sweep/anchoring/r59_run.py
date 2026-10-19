"""Round 59, step 4 (PATTERNS.md A9.5): the zeta positive control, its witnesses, the null pools at each n, and the
site reruns of the plan (sweep/anchoring/r59/plan.jsonl). Rule: A9.4 arm N with A9.5's changes.

Per cell and leaf: m = max over transforms and offsets u in {1/8..7/8} of |stat(u) - stat(0)| / SE (SE = sd of
stat(0) over that input's own realizations); T = median of m over the realistic realizations; theta = max(q99
Poisson, q99 CUE) with a 1,000-draw bootstrap 95% interval (MARGIN); RED iff T > theta; a leaf is live if stat(0) is
finite in >= max(5, ceil(S/2)) realistic realizations and in >= half of each null's, and theta is finite.

Nulls at n (unit density): Poisson; CUE exact (engine/refs.cue, uniform rotation, x = n phase / 2pi) for n <= 2,048,
else concatenated blocks of exact rotated CUE(2,048) placed at k N0, the whole shifted by -v, v ~ U[0, N0), first n
events at or after 0 (ceil(n/N0) + 2 blocks per realization; the blocks come from a shared pool of independent
draws, each realization of a given n using its own disjoint set, each use with its own rotation). n = 1,600 reuses
the A9.4 pools (t22_nulls.npz). R = 400 unless the pilot lowers it (A9.5).

Positive control: count variance of integer windows of length L anchored at the first unfolded zero
(t22.ref_anchored_first, transform T-first) on disjoint consecutive stretches of n zeros (up to 20, >= 5 or VOID),
unfolded by the smooth Riemann-von Mangoldt N-bar(t). Reported, not grading: k3 of the same counts; count variance
anchored at 0 (T-abs). Witnesses at the same (n, L): (i) jittered lattice k + 0.3 N(0,1), 20 seeds, anchored-first
count variance must read RED; (ii) the 64-phase average of the anchored-first count variance on the zeta stretches
must read WITHIN_NULL. Powered at (n, L) iff control RED and (i) and (ii) hold.

Run with `python -I` (zero files are read as data). Usage:
  python -I sweep/anchoring/r59_run.py pool <i0> <i1>          build CUE(2048) pool blocks i0..i1-1
  python -I sweep/anchoring/r59_run.py nulls <n>               build the Poisson / CUE pools at n
  python -I sweep/anchoring/r59_run.py control <n> <L,L,...>   positive control + witnesses at (n, each L)
  python -I sweep/anchoring/r59_run.py zcell <cell,cell,...>  ZETA_FILE plan cells (A9.5a)
  python -I sweep/anchoring/r59_run.py redpath-audit           frozen-import audit red path (tamper, probe, restore)
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))
import numpy as np  # noqa: E402

import t22 as T  # noqa: E402

C = T.C
OUT = HERE / "r59"
SCR = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/"
           "a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/arsv2_r59")
ZEROS6 = "/home/combust/fmexplorer/criticality_tool/data/odlyzko_zeros6.txt"
SHA6 = "2ef7b752c2f17405222e670a61098250c8e4e09047f823f41e2b41a7b378e7c6"
N0 = 2048                 # block size and the exact / block switch point (A9.5)
R_NULL = 400
S_MAX, S_MIN = 20, 5
B_BOOT = 1000


# ------------------------------------------------------------------------------------------------ zeta zeros
def nbar(t):
    t = np.asarray(t, float)
    return t / (2 * np.pi) * np.log(t / (2 * np.pi * np.e)) + 7.0 / 8.0 + 1.0 / (48 * np.pi * t)


def load_zeros(path, sha):
    """Heights from a text file of one zero per line, after a sha256 check (fails closed); cached as .npy."""
    SCR.mkdir(parents=True, exist_ok=True)
    cache = SCR / (Path(path).name + ".npy")
    if cache.exists():
        return np.load(cache)
    h = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if h != sha:
        raise SystemExit(f"REFUSED: {path} sha256 {h} != pinned {sha}")
    z = np.loadtxt(path, dtype=np.float64)
    assert np.all(np.diff(z) > 0)
    np.save(cache, z)
    return z


def zeta_stretches(n, path=ZEROS6, sha=SHA6, start=0):
    """Disjoint consecutive stretches of n zeros from index `start`, unfolded by N-bar; up to S_MAX."""
    z = load_zeros(path, sha)
    S = min(S_MAX, (z.size - start) // n)
    return np.array([nbar(z[start + j * n: start + (j + 1) * n]) for j in range(S)]) if S else np.empty((0, n))


# ---------------------------------------------------------------------------------------------------- nulls
def pool_block(i):
    """Raw eigenphases of an exact CUE(N0) draw (engine/refs.cue), pool index i; cached on disk."""
    d = SCR / "cue2048"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"b{i:06d}.npy"
    for attempt in range(6):
        if not p.exists():
            break
        try:
            return np.load(p)
        except (ValueError, OSError, EOFError):        # a block another worker is still writing
            time.sleep(5)
    from engine import refs
    th, _ = refs.cue(N0, C.rng(i, "r59blk"))
    tmp = p.with_suffix(f".tmp{os.getpid()}.npy")
    np.save(tmp, th)
    os.replace(tmp, p)
    return th


def cue_null(n, r, k_n):
    """One CUE null realization at n (A9.5)."""
    if n <= N0:
        from engine import refs
        th, _ = refs.cue(n, C.rng(r, f"r59CUE:{n}"))
        phi = C.rng(r, f"r59CUErot:{n}").uniform(0.0, 2 * np.pi)
        return np.sort(np.mod(th + phi, 2 * np.pi) * n / (2 * np.pi))
    parts = []
    for k in range(k_n):
        th = pool_block(r * k_n + k)
        phi = C.rng(r, f"r59blkrot:{n}:{k}").uniform(0.0, 2 * np.pi)
        parts.append(k * N0 + np.sort(np.mod(th + phi, 2 * np.pi) * N0 / (2 * np.pi)))
    x = np.concatenate(parts) - C.rng(r, f"r59blkshift:{n}").uniform(0.0, N0)
    x = x[x >= 0.0]
    assert x.size >= n, (n, x.size)
    return x[:n]


def blocks_per(n):
    return math.ceil(n / N0) + 2


def nulls(n, R=R_NULL):
    """{'P0': R x n, 'C0': R x n}; n = 1,600 reuses the A9.4 pools (A9.5)."""
    if n == T.N and R == R_NULL:
        return T.make_nulls()
    p = SCR / f"nulls_n{n}_R{R}.npz"
    if p.exists():
        d = np.load(p)
        return dict(P0=d["P0"], C0=d["C0"])
    P0 = np.array([C.poisson(n, r, f"r59P:{n}") for r in range(R)])
    C0 = np.array([cue_null(n, r, blocks_per(n)) for r in range(R)])
    np.savez(p, P0=P0, C0=C0)
    return dict(P0=P0, C0=C0)


# ---------------------------------------------------------------------------------------------- the rule
def score_leaf(G, nl, leaf, S):
    """G, nl[name]: {tr: realizations x offsets} for one leaf (arm N, A9.5 live rule). Returns a result dict."""
    need = max(S_MIN, math.ceil(S / 2))
    trs = [tr for tr in G if np.isfinite(G[tr][:, 0]).sum() >= need
           and all(np.isfinite(v[tr][:, 0]).mean() >= 0.5 for v in nl.values())]
    if not trs:
        return dict(live=False, note=f"stat(0) finite in < {need} realistic realizations or < 50% of a null's")
    pr = {inp: {tr: T.per_real(X[tr]) for tr in trs} for inp, X in dict(G=G, **nl).items()}
    g = T.realization_values(pr["G"], "N")
    gg = g[~np.isnan(g)]
    Tm = float(np.median(gg)) if gg.size >= need else np.nan
    th = {nm: T.q99(T.realization_values(pr[nm], "N")) for nm in nl}
    theta = max(th.values())
    r = dict(T=Tm, theta=theta, **{f"q99_{nm}": v for nm, v in th.items()}, transforms=trs, S=int(gg.size),
             n_null={nm: int(np.sum(~np.isnan(T.realization_values(pr[nm], "N")))) for nm in nl},
             m_realistic=[float(v) for v in g])
    if not np.isfinite(Tm) or not np.isfinite(theta):
        return dict(r, live=False, note="T undefined or a null threshold infinite (the leaf cannot fire)")
    rng = C.rng(0, f"r59boot:{leaf}")
    boot = np.empty(B_BOOT)
    for b in range(B_BOOT):
        boot[b] = max(T.q99(T.realization_values(pr[nm], "N", rng.integers(0, len(nl[nm][trs[0]]),
                                                                              len(nl[nm][trs[0]])))) for nm in nl)
    fin = boot[np.isfinite(boot)]
    lo, hi = (float(x) for x in np.percentile(fin, [2.5, 97.5])) if fin.size else (math.inf, math.inf)
    return dict(r, live=True, red=bool(Tm > theta), theta_ci95=[lo, hi], margin=bool(lo <= Tm <= hi),
                ratio=Tm / theta if theta > 0 else (math.inf if Tm > 0 else 0.0),
                frac_realistic_above=float(np.mean(gg > theta)))


def run_rule(call, X, transforms, exempt=(), real="Z"):
    """X: {real: S x n, 'P0': R x n, 'C0': R x n} -> (site result, per-leaf results)."""
    rows = {inp: {tr: T.evaluate(call, X[inp], tr, exempt) for tr in transforms} for inp in (real, "P0", "C0")}
    by_tr = {tr: T.mats_all({inp: rows[inp][tr] for inp in (real, "P0", "C0")}) for tr in transforms}
    S = X[real].shape[0]
    per_leaf = {}
    for lf in sorted(set().union(*(set(by_tr[tr][real]) for tr in transforms))):
        G = {tr: by_tr[tr][real][lf] for tr in transforms if lf in by_tr[tr][real]}
        nl = {nm: {tr: by_tr[tr][nm][lf] for tr in G if lf in by_tr[tr][nm]} for nm in ("P0", "C0")}
        G = {tr: v for tr, v in G.items() if all(tr in nl[nm] for nm in nl)}
        per_leaf[lf] = score_leaf(G, nl, lf, S) if G else dict(live=False, note="leaf absent on a null input")
    live = {lf: r for lf, r in per_leaf.items() if r.get("live")}
    res = "VOID" if not live else ("RED" if any(r["red"] for r in live.values()) else "WITHIN_NULL")
    worst = max(live.items(), key=lambda kv: kv[1]["ratio"]) if live else (None, {})
    return dict(result=res, n_live_leaves=len(live), red_leaves=sorted(lf for lf, r in live.items() if r["red"]),
                worst_leaf=worst[0], **{k: worst[1].get(k) for k in ("T", "theta", "q99_P0", "q99_C0", "theta_ci95",
                                                                     "margin", "ratio", "S")}), per_leaf


# ------------------------------------------------------------------------------------------ the control
def _f(v):
    return "-" if v is None else f"{v:.3g}"


def counts_first(x, L):
    k = np.floor((x - x[0]) / L).astype(np.int64)
    return np.bincount(k)[:-1]


def k3_first(x, L):
    from scipy.stats import kstat
    c = counts_first(x, L)
    return float(kstat(c.astype(float), 3)) if c.size > 3 else np.nan


def phase_avg_first(x, L, J=64):
    """Anchored-first count variance averaged over 64 grid origins x0 + jL/64 (events before the origin dropped)."""
    v = []
    for j in range(J):
        o = x[0] + L * j / J
        y = x[x >= o]
        k = np.floor((y - o) / L).astype(np.int64)
        v.append(np.bincount(k)[:-1].var())
    return float(np.mean(v))


def jittered(n, seeds=range(20)):
    return np.array([np.sort(np.arange(n, dtype=float) + 0.3 * C.rng(s, f"r59J:{n}").standard_normal(n))
                     for s in seeds])


def control(n, Ls, R=R_NULL):
    """Positive control + witnesses at n for each L -> r59/control/n{n}_L{L}.json."""
    d = OUT / "control"
    d.mkdir(parents=True, exist_ok=True)
    Z = zeta_stretches(n)
    S = Z.shape[0]
    t0 = time.time()
    for L in Ls:
        p = d / f"n{n}_L{L:g}.json"
        if p.exists():
            continue
        if S < S_MIN:
            out = dict(n=n, L=L, S=S, powered=False, control=dict(result="VOID"),
                       why=f"{S} disjoint stretches of {n} zeros in odlyzko_zeros6 (< {S_MIN})")
            p.write_text(json.dumps(out, indent=1) + "\n")
            continue
        X = dict(Z=Z, **nulls(n, R))
        ctl, ctl_leaf = run_rule(lambda x: T.ref_anchored_first(x, L), X, ("first",))
        k3, k3_leaf = run_rule(lambda x: k3_first(x, L), X, ("first",))
        zer, zer_leaf = run_rule(lambda x: T.ref_anchored_zero(x, L), X, ("abs",))
        Xj = dict(Z=jittered(n), P0=X["P0"], C0=X["C0"])
        wj, wj_leaf = run_rule(lambda x: T.ref_anchored_first(x, L), Xj, ("first",))
        wa, wa_leaf = run_rule(lambda x: phase_avg_first(x, L), X, ("first",))
        w_ok = wj["result"] == "RED" and wa["result"] == "WITHIN_NULL"
        out = dict(n=n, L=L, S=S, R=int(X["P0"].shape[0]), source=f"{ZEROS6} (sha256 {SHA6[:16]}), stretches "
                   f"[j*n, (j+1)*n) for j < {S}, N-bar unfolded", seconds=round(time.time() - t0, 1),
                   powered=bool(ctl["result"] == "RED" and w_ok), witnesses_hold=bool(w_ok),
                   control=ctl, witness_lattice=wj, witness_phase_avg=wa,
                   reported_k3=k3, reported_zero_anchor=zer,
                   leaves=dict(control=ctl_leaf, k3=k3_leaf, zero=zer_leaf, lattice=wj_leaf, phase_avg=wa_leaf))
        p.write_text(json.dumps(out, indent=1, default=float) + "\n")
        g = lambda r: f"{r['result']} ({_f(r.get('T'))}/{_f(r.get('theta'))})"
        print(f"control n={n} L={L:g} S={S}: control {g(ctl)}; lattice {g(wj)}; phase-avg {g(wa)}; k3 {k3['result']}; "
              f"zero-anchor {zer['result']} -> powered={out['powered']}", flush=True)


# ------------------------------------------------------------------------------------- audit red path
def redpath_audit():
    """A9.5: append one line to the archive copy of bridge/observer_b.py, run the frozen probe (must report a sha
    mismatch), restore the file byte for byte, rerun the probe (must be clean)."""
    f = T.ARCH / "bridge/observer_b.py"
    orig = f.read_bytes()
    res = {}
    try:
        f.write_bytes(orig + b"\n# r59 tamper\n")
        p = subprocess.run([T.PY, str(HERE / "t22.py"), "--probe-one", "bridge.observer_b"], capture_output=True,
                           text=True, env=T.env_for_workers())
        res["tampered"] = json.loads(p.stdout.strip().splitlines()[-1])
    finally:
        f.write_bytes(orig)
    p = subprocess.run([T.PY, str(HERE / "t22.py"), "--probe-one", "bridge.observer_b"], capture_output=True,
                       text=True, env=T.env_for_workers())
    res["restored"] = json.loads(p.stdout.strip().splitlines()[-1])
    res["fails_closed_on_tamper"] = res["tampered"]["frozen_audit"] != "clean"
    res["clean_after_restore"] = res["restored"]["frozen_audit"] == "clean"
    OUT.mkdir(exist_ok=True)
    (OUT / "audit_redpath.json").write_text(json.dumps(res, indent=1) + "\n")
    print("tampered:", res["tampered"]["frozen_audit"], "| restored:", res["restored"]["frozen_audit"])


# ------------------------------------------------------------------------------------------ ZETA_FILE cells
P18 = "run_phase18_finding_validation.py"


class _NpShim:
    """numpy with loadtxt / load returning a given array (to run a pinned loader verbatim on one stretch)."""
    def __init__(self, z):
        self._z = z

    def __getattr__(self, k):
        return getattr(np, k)

    def loadtxt(self, *a, **k):
        return self._z.copy()

    def load(self, *a, **k):
        return self._z.copy()


def unfolders():
    """Verbatim pinned defs (A5 extraction from the pin; A9.5a): rvm = run_phase18_finding_validation.
    _unfold_zeta_zeros, the formula run_gate.zeta_unfolded, lcap/run_lcap and run_phase9.load_zeta_unfolded also
    use; high = run_phase18_finding_validation.load_zeta_high (global mean-spacing unfold)."""
    rvm, sha = C.load_def(P18, "_unfold_zeta_zeros")

    def high(z):
        f, _ = C.load_def(P18, "load_zeta_high", dict(np=_NpShim(z), os=os, DATA="", _unfold_zeta_zeros=rvm))
        return f(z.size)
    from importlib import import_module
    p34c = import_module("phase34c.unfolding").zeta_unfold          # frozen import (numpy only)
    return dict(rvm=rvm, high=high, p34c=p34c), sha


def zcell_spec(c):
    """Plan cell -> run spec, or (None, reason). A9.5a: ZETA_FILE cells only."""
    pre = (c.get("preprocessing") or "") + " " + (c.get("source") or "")
    if c["R_site"] is None:
        return None, f"UNRUN (cost): n = {c['n_site']} needs more than the pool of 4,800 CUE(2,048) blocks at R = 100"
    if "order A" in pre or "central 1000" in pre or "unfold_zeta(gam)" in pre:
        return None, "NOT_RUN: the claim's own ordering / windowing pipeline is not reproduced in this pass"
    if "zeta_unfolded" in pre and "unfold_zeta(gam)" not in pre:
        unf = "rvm"
    elif "theta(gamma)" in pre or "zeta_unfold:" in pre:
        unf = "p34c"
    elif "load_zeta_high" in pre or "positive spacings / their mean" in pre:
        unf = "high"
    elif "log(max" in pre or "log(max(" in pre or "RvM" in pre or "Riemann-von Mangoldt" in pre or "rvm" in pre:
        unf = "rvm"
    else:
        return None, "NOT_RUN: unfolding not identified"
    e = c["entry"]
    sweep = "3, 6, 10, 15" in pre or "3/10/15" in pre or "{6, 3, 6, 10, 15}" in pre
    degs = (3, 6, 10, 15) if (sweep or e == "rigidgate.gate_probe:sigma2") else (6,)   # gate cells: every lens
    lens = e.startswith("cross_substrate.axes") and any(k in pre for k in ("unfold_empirical", "deg-6", "deg=6",
                                                                          "deg 6", "longrange_stats"))
    return dict(entry=e, unfold=unf, n=c["n_site"], Ls=c["windows"], degs=degs, lens_before_site=lens), None


def run_key(sp):
    return hashlib.sha1(json.dumps(sp, sort_keys=True).encode()).hexdigest()[:10]


def zcell(cell_ids):
    """Run ZETA_FILE plan cells under the frozen finder. A cell is split into runs (one per lens degree when the
    claim feeds the site a deg-d unfolded input for several d); runs are deduplicated by spec (run_<key>.json).
    Cell result: RED if any run is RED; WITHIN_NULL only if every run is; else the first non-WITHIN_NULL result."""
    finder = T.frozen_env()
    T.cap_memory(float(os.environ.get("R59_MEM_GB", "6")))
    plan = {c["cell"]: c for c in map(json.loads, open(OUT / "plan.jsonl"))}
    unf, unf_sha = unfolders()
    d = OUT / "cells"
    d.mkdir(parents=True, exist_ok=True)
    for cid in cell_ids:
        c = plan[cid]
        sp, why = zcell_spec(c)
        if sp is None:
            (d / f"{cid}.json").write_text(json.dumps(dict(cell=cid, result=why.split(":")[0], why=why,
                                                           claims=c["claims"]), indent=1) + "\n")
            continue
        subs = [dict(sp, degs=(dg,)) for dg in sp["degs"]] if sp["lens_before_site"] else [sp]
        results = []
        for ss in subs:
            rk = run_key(ss)
            rp = d / f"run_{rk}.json"
            if not rp.exists():
                rp.write_text(json.dumps(one_run(ss, rk, c["R_site"], finder, unf, unf_sha), indent=1,
                                         default=float) + "\n")
            results.append((rk, json.loads(rp.read_text())["result"]))
        rs = [r for _, r in results]
        res = "RED" if "RED" in rs else ("WITHIN_NULL" if all(r == "WITHIN_NULL" for r in rs)
                                         else next(r for r in rs if r != "WITHIN_NULL"))
        (d / f"{cid}.json").write_text(json.dumps(dict(cell=cid, result=res, runs=dict(results), claims=c["claims"],
                                                       entry=c["entry"], n=sp["n"], Ls=sp["Ls"],
                                                       degs=list(sp["degs"])), indent=1) + "\n")
        print(f"cell {cid} {c['entry']} n={sp['n']} L={sp['Ls']}: {res} {dict(results)}", flush=True)


def one_run(sp, rk, R, finder, unf, unf_sha):
    t0 = time.time()
    key = sp["entry"]
    f, via = T.load_callable(key, T.SPEC[key])
    z = load_zeros(ZEROS6, SHA6)
    n = sp["n"]
    S = min(S_MAX, z.size // n)
    X = np.array([np.sort(unf[sp["unfold"]](z[j * n:(j + 1) * n])) for j in range(S)])
    pn = SCR / f"nulls_n{n}_R{R}.npz"
    if n != T.N and not pn.exists():
        raise SystemExit(f"REFUSED: null pools at n = {n} not built (run `nulls {n}` first)")
    Xn = nulls(n, R)
    ex = tuple(T.SPEC[key].get("exempt", {}))
    lens = None
    if key == "rigidgate.gate_probe:sigma2":
        call = lambda x: {f"L{L:g}_deg{dg}": f(x, L, deg=dg) for L in sp["Ls"] for dg in sp["degs"]}
    elif sp["lens_before_site"]:
        from importlib import import_module
        ue = import_module("cross_substrate.longrange_discriminator").unfold_empirical
        lens = sp["degs"][0]
        X = np.array([np.sort(ue(x, lens)) for x in X])           # the site's input, as the claim made it
        call = lambda x: {f"L{L:g}": f(x, L) for L in sp["Ls"]}
    elif key.startswith("cross_substrate.axes"):
        call = lambda x: {f"L{L:g}": f(x, L) for L in sp["Ls"]}
    elif key == "arithmetic_toolkit:fano_curve":
        call = lambda x: f(x)
    else:
        raise SystemExit(f"REFUSED: no call for {key}")
    res, leaf = run_rule(call, dict(Z=X, P0=Xn["P0"], C0=Xn["C0"]), ("abs", "first"), ex)
    bad, loaded = T.frozen_audit(finder)
    src = {"rvm": f"{P18}:_unfold_zeta_zeros (verbatim from the pin; file sha256 {unf_sha[:16]})",
           "high": f"{P18}:load_zeta_high (verbatim from the pin, its loadtxt fed the stretch)",
           "p34c": "phase34c.unfolding.zeta_unfold (frozen import)"}[sp["unfold"]]
    out = dict(run=rk, spec=sp, via=via, unfold=src, S=S, R=int(Xn["P0"].shape[0]),
               stretches=f"odlyzko_zeros6 [j*n, (j+1)*n), j < {S} (j = 0 is the claim's own stretch)",
               result=res["result"] if not bad else "UNTESTABLE", site=res, leaves=leaf,
               frozen_audit=bad or "clean", modules_from_pin=loaded, seconds=round(time.time() - t0, 1))
    if lens is not None:
        out["lens"] = (f"site input = unfold_empirical(deg {lens}) of the stretch, as in the claim; the nulls (unit "
                       "density, translation-invariant) enter the site directly")
    print(f"run {rk} {key} n={n} L={sp['Ls']} unfold={sp['unfold']} degs={sp['degs']}: {out['result']} "
          f"T={_f(res['T'])} theta={_f(res['theta'])} ({out['seconds']}s)", flush=True)
    return out


def controls_all(only=None):
    """Every planned control point (r59/controls.json) whose R is defined, small n first; for n > N0 it waits until
    the pool holds the blocks the nulls need (pool workers fill it), then builds the nulls and runs the control."""
    ctl = json.load(open(OUT / "controls.json"))
    for ns in sorted(ctl, key=int):
        n, v = int(ns), ctl[ns]
        if v["R"] is None or (only and n not in only):
            continue
        if n > N0:
            need = v["R"] * blocks_per(n)
            while not all((SCR / "cue2048" / f"b{i:06d}.npy").exists() for i in range(need)):
                time.sleep(60)
        elif n != T.N:
            while not (SCR / f"nulls_n{n}_R{v['R']}.npz").exists():
                time.sleep(60)
        if n != T.N:
            nulls(n, v["R"])
        control(n, v["L"], v["R"])


def main():
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    cmd = sys.argv[1]
    if cmd == "pool":
        i0, i1 = int(sys.argv[2]), int(sys.argv[3])
        T.cap_memory(float(os.environ.get("R59_MEM_GB", "6")))
        for i in range(i0, i1):
            pool_block(i)
    elif cmd == "nulls":
        T.cap_memory(float(os.environ.get("R59_MEM_GB", "6")))
        n = int(sys.argv[2])
        nulls(n, int(sys.argv[3]) if len(sys.argv) > 3 else R_NULL)
    elif cmd == "control":
        T.cap_memory(float(os.environ.get("R59_MEM_GB", "6")))
        control(int(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")])
    elif cmd == "controls-all":
        T.cap_memory(float(os.environ.get("R59_MEM_GB", "6")))
        controls_all([int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
    elif cmd == "zcell":
        zcell(sys.argv[2].split(","))
    elif cmd == "redpath-audit":
        redpath_audit()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

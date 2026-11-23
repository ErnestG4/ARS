# SPDX-License-Identifier: AGPL-3.0-or-later
"""Zoo item: rate-only surrogate known-answer test (Will 2026-11-11, scope 2026-11-14; H1 reopen condition (a)).

QUESTION. Does the k_p = 20 PSTH rate-only surrogate of a synthetic rate-only cell reproduce that cell's statistic
under the same unfold? Tested for the S-psth surrogate and for the S-psth-refr variant (Will 2026-11-14: "with the
refractory variant"), on two routes:
  pvc   pvc-11-like trials (12 directions x 200 trials x 1.28 s), U-cond (PSTH-LOO) unfold, engine-v2 statistics
        log d_GUE, B, P on the shared S6 calibration of the pvc-11 power check (reread/results/pvc11_power/run/
        calibration.json "Ucond", committed) -- reread/pvc11/power_check.py's unfold_cond / read_stats / surrogate.
  allen Allen-like trials (8 directions x 5 TFs x 15 trials x 2 s), A1's route: reread/h1/arms.arm_a1 (KS to the GUE
        surmise of within-presentation spacings under the PSTH-LOO unfold): KS_A1 and KS_A1r. S-psth here is the exact
        function the H1 Allen post-hoc used (runs/h1_allen_rate_surrogates_2026-11-09.py surrogate).
SYNTHETIC ONLY. No real data is read.

THE KNOWN ANSWER. Every cell is drawn from a known rate-only process. Its exact null is more draws of that same process
(the ORACLE). Per cell: O_0 = "the cell" (its surrogates are built from O_0's trials), O_1..O_20 independent oracle draws.

CELL MODELS (declared)
  rate r(c, t) = R0 x g_c x h(t) [x (1 + m sin(2 pi TF t)) for allen], h = onset transient 1 + 2 exp(-t / 0.1 s) normalised
  to mean 1 over the trial; g_c = von Mises orientation tuning exp(kappa cos 2(theta - pref)), mean 1 over directions,
  kappa ~ U[0, 4]; pvc R0 = 30 Hz; allen R0 ~ U[4, 20] Hz, m ~ U[0, 0.8], TF in (1, 2, 4, 8, 15) Hz.
  Pools per route:
    RATE    Poisson (rate-only).                                                     N = 1000 cells
    REFR    Poisson with a true dead time d ~ U[1, 3] ms (generated at lambda / (1 - lambda d), spikes within d of the
            previous one removed: the refr surrogate's own mechanism, at the TRUE rate and d).  N = 1000
    STRUCT  witness: tuning removed (g = 1), gamma renewal k = 1 / (1 + L / Lmax) in operational time, L = I1/I0(kappa)
            the assigned label (W-struct-CLUSTER-1 of the power check). NOT rate-only.            N = 500
  Every train has the power check's declared 1 us resolution (power_check.resolve).

SURROGATE SETS (M = 10 draws each, from O_0's trials)
  RATE:  S  = S-psth                        W = WRONG surrogate (witness): S-psth-refr with the dead time forced to 3 ms
  REFR:  S  = S-psth-refr (dead time estimated: power_check.refractory)
  STRUCT: S = S-psth

CRITERION for "X reproduces Y" over the cells of a pool, per statistic (equivalence; two one-sided tests at 0.05 each,
i.e. 90% bootstrap intervals over cells, B = 2000):
  d_i = (mean X_i - mean Y_i) / s_i, s_i = sqrt((var X_i + var Y_i) / 2) (within-cell draw sd; s_i = sd X_i when Y is
  one value); L = mean_i d_i.   drho = Spearman(OSI, mean X) - Spearman(OSI, mean Y) (no covariates).
  EQUIVALENT iff the L interval lies inside (-TAU_L, TAU_L) and the drho interval inside (-TAU_RHO, TAU_RHO).
  TAU_L = 0.15 (within-cell sd units), TAU_RHO = 0.12. A cell counts if >= 8 of its 10 X draws and >= 8 of the 10 Y
  draws (or Y itself) are finite; if fewer than 90% of a pool's cells count, the comparison is INAPPLICABLE.
  Tolerances set by `--precommit` (simulated exact null; Will 2026-11-11 reopen condition (c)), recorded in
  gates/results/zoo_rate_surrogate/precommit.json before any pool runs.

COMPARISONS
  VALID-psth   RATE:   S vs O_1..O_10            (does S-psth reproduce the rate-only cell?)
  VALID-refr   REFR:   S vs O_1..O_10            (does S-psth-refr reproduce the dead-time rate-only cell?)
  EXACT        RATE and REFR: O_a vs O_b over 100 random 10/10 splits of O_1..O_20 -> fraction EQUIVALENT
               (in-gate estimate of P(PASS | exact); B = 500 per split)
  WITNESS-wrong   RATE:   W vs O_1..O_10         must NOT be equivalent
  WITNESS-struct  STRUCT: S vs O_0 (the cell)    must NOT be equivalent
  Descriptive: the PIT of O_0 within S (RATE, REFR).

VERDICT per (route, surrogate, statistic):
  UNDERPOWERED   the EXACT fraction for that pool is < 0.95
  INAPPLICABLE   a witness of that route reads EQUIVALENT for that statistic (the gate could not have failed), or the
                 comparison is INAPPLICABLE
  VALIDATED      VALID is EQUIVALENT
  NOT VALIDATED  otherwise (L, drho and their intervals reported)

RUN. Per-cell json lines per (route, pool), resumable; a STOP file in the output directory stops it cleanly at a cell
boundary (relaunch with another worker count resumes). Modes:
  --precommit                     tolerance simulation (from the power check's W-rate surrogate draws) -> precommit.json
  --pool ROUTE POOL DIR [W] [LO:HI]
  --evaluate DIR
  --pilot DIR                     2 cells per pool, prints states and timings only (never read for the verdict)
"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from pathlib import Path

import numpy as np
from scipy.special import i0, i1

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R), str(R / "gates"), str(R / "reread/pvc11")]
import power_check as PC  # noqa: E402

OUT_DEFAULT = R / "gates/results/zoo_rate_surrogate"
BASE = 20261121
M = 10
N_O = 21
POOL_N = {"RATE": 1000, "REFR": 1000, "STRUCT": 500}
TAU_L, TAU_RHO = 0.15, 0.12
B_BOOT, B_SPLIT_BOOT, N_SPLITS, EXACT_MIN, COUNT_MIN = 2000, 500, 100, 0.95, 0.90
WRONG_DEAD = 0.003
KAPPA_MAX = 4.0
LMAX = float(i1(KAPPA_MAX) / i0(KAPPA_MAX))
ROUTES = {
    "pvc": dict(n_dir=12, tfs=(None,), n_trials=200, dur=1.28, stats=("log_d_GUE", "B", "P")),
    "allen": dict(n_dir=8, tfs=(1.0, 2.0, 4.0, 8.0, 15.0), n_trials=15, dur=2.0, stats=("KS_A1", "KS_A1r")),
}
ORDER = [("allen", "RATE"), ("pvc", "RATE"), ("allen", "REFR"), ("pvc", "REFR"), ("allen", "STRUCT"), ("pvc", "STRUCT")]
# Sizes only (the rule is unchanged): a rerun sets them from a committed size file, ZOO_SIZE=<path>
# {"BASE": int, "M": int, "POOL_N": {pool: N}, "ORDER": [[route, pool], ...]}. Without it, the first run's sizes above.
import os  # noqa: E402
if os.environ.get("ZOO_SIZE"):
    _SZ = json.loads(Path(os.environ["ZOO_SIZE"]).read_text())
    BASE, M = int(_SZ["BASE"]), int(_SZ["M"])
    N_O = 2 * M + 1
    POOL_N = {**POOL_N, **{k: int(v) for k, v in _SZ["POOL_N"].items()}}
    ORDER = [tuple(x) for x in _SZ["ORDER"]]
NG = 4096


def rng(*w):
    return PC.rng(BASE, *w)


# ------------------------------------------------------------------------------------------------- cell model
def cell_spec(route, pool, idx):
    rt = ROUTES[route]
    g = rng(route, pool, "spec", idx)
    kappa = float(g.uniform(0.0, KAPPA_MAX))
    theta = np.arange(rt["n_dir"]) * (np.pi * 2 / rt["n_dir"])
    pref = float(g.choice(theta))
    label = float(i1(kappa) / i0(kappa))
    R0 = 30.0 if route == "pvc" else float(g.uniform(4.0, 20.0))
    m = 0.0 if route == "pvc" else float(g.uniform(0.0, 0.8))
    dead = float(g.uniform(0.001, 0.003)) if pool == "REFR" else 0.0
    k = 1.0 / (1.0 + label / LMAX) if pool == "STRUCT" else 1.0
    gc = np.ones(rt["n_dir"]) if pool == "STRUCT" else np.exp(kappa * np.cos(2 * (theta - pref)))
    gc = gc / gc.mean()
    return dict(kappa=kappa, pref=pref, label=label, R0=R0, m=m, dead=dead, k=k, gc=gc.tolist(), theta=theta.tolist())


def conditions(route, spec):
    rt = ROUTES[route]
    G = np.linspace(0.0, rt["dur"], NG + 1)
    h = 1 + 2.0 * np.exp(-G / 0.1)
    h = h / np.trapezoid(h, G) * rt["dur"]
    out = []
    for c in range(rt["n_dir"]):
        for tf in rt["tfs"]:
            lam = spec["R0"] * spec["gc"][c] * h * (1.0 if tf is None else 1 + spec["m"] * np.sin(2 * np.pi * tf * G))
            out.append((f"d{c}" + ("" if tf is None else f"tf{tf:g}"), c, lam))
    return G, out


def gen_trial(G, lam, k, dead, g):
    """One trial of the known process: gamma(k) renewal in operational time (k = 1: Poisson; burn-in for k != 1),
    with a dead time generated as the refr mechanism at the true rate. Then the 1 us resolution."""
    lam_b = lam / np.clip(1.0 - lam * dead, 0.05, None) if dead > 0 else lam
    Lc = np.concatenate([[0.0], np.cumsum(0.5 * (lam_b[1:] + lam_b[:-1]) * np.diff(G))])
    U = Lc[-1]
    if U <= 0:
        return np.zeros(0)
    if k == 1.0:
        u = np.sort(g.uniform(0.0, U, g.poisson(U)))
    else:
        burn = 200.0
        n = int(U + burn + 10 * np.sqrt(U + burn) / min(k, 1.0) + 50)
        u = np.cumsum(g.gamma(k, 1.0 / k, n)) - burn
        while u[-1] < U:
            u = np.concatenate([u, u[-1] + np.cumsum(g.gamma(k, 1.0 / k, n))])
        u = u[(u >= 0) & (u < U)]
    t = np.interp(u, Lc, G)
    if dead > 0 and t.size > 1:
        keep, last = [], -np.inf
        for s in t:
            if s - last >= dead:
                keep.append(s)
                last = s
        t = np.asarray(keep)
    return PC.resolve(t)


def draw_cell(route, G, conds, spec, g):
    rt = ROUTES[route]
    trials, labels, dirs = [], [], []
    for lab, c, lam in conds:
        for _ in range(rt["n_trials"]):
            trials.append((gen_trial(G, lam, spec["k"], spec["dead"], g), rt["dur"]))
            labels.append(lab)
            dirs.append(c)
    return trials, labels, np.asarray(dirs)


def measured_osi(trials, dirs, theta):
    cnt = np.bincount(dirs, weights=[e.size for e, _ in trials], minlength=len(theta))
    return float(abs(np.sum(cnt * np.exp(2j * np.asarray(theta)))) / cnt.sum()) if cnt.sum() else float("nan")


# ------------------------------------------------------------------------------------------------------ reads
_CAL = None
_RS = None


def read(route, trials, labels):
    """The route's statistics (nan where the engine refuses or the read is not READ)."""
    global _CAL, _RS
    if route == "pvc":
        if _CAL is None:
            _CAL = json.loads((R / "reread/results/pvc11_power/run/calibration.json").read_text())["Ucond"]
        s = PC.read_stats(PC.unfold_cond(trials, labels)[0], _CAL)
        if s["state"] != "READ":
            return [np.nan] * 3, s["state"]
        return [float(np.log(s["d_GUE"])), s["B"], s["P"]], "READ"
    from reread.h1 import arms
    try:
        a1, a1r = arms.arm_a1(trials, labels)
        v = [float(a1["ks_gue"]), float(a1r["ks_gue"])]
    except Exception as e:                          # recorded, never silently dropped
        return [np.nan, np.nan], f"REFUSED:{type(e).__name__}"
    return v, "READ" if all(np.isfinite(v)) else "NAN"


def allen_psth_surrogate(trials, labels, g):
    global _RS
    if _RS is None:
        import importlib.util
        sp = importlib.util.spec_from_file_location("rs", str(R / "runs/h1_allen_rate_surrogates_2026-11-09.py"))
        _RS = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(_RS)
    return _RS.surrogate(trials, labels, g)


def cell_task(args):
    route, pool, idx = args
    from gates import common as C
    C.cap_memory(4.0)
    t0 = time.time()
    spec = cell_spec(route, pool, idx)
    G, conds = conditions(route, spec)
    rec = dict(route=route, pool=pool, cell=idx, **{k: v for k, v in spec.items() if k not in ("gc", "theta")})
    states = {}

    def note(st):
        states[st] = states.get(st, 0) + 1

    O = []
    for d in range(N_O if pool != "STRUCT" else 1):
        tr, labels, dirs = draw_cell(route, G, conds, spec, rng(route, pool, "O", idx, d))
        if d == 0:
            cell_tr, cell_dirs = tr, dirs
            rec["osi"] = spec["label"] if pool == "STRUCT" else measured_osi(tr, dirs, spec["theta"])
        v, st = read(route, tr, labels)
        O.append(v)
        note(st)
    rec["O"] = O
    rates = PC.cond_psth(cell_tr, labels)
    S, W = [], []
    for d in range(M):
        gS = rng(route, pool, "S", idx, d)
        if pool == "REFR":
            s = PC.surrogate(cell_tr, labels, gS, dead=PC.refractory(cell_tr), rates=rates)
        elif route == "allen":
            s = allen_psth_surrogate(cell_tr, labels, gS)
        else:
            s = PC.surrogate(cell_tr, labels, gS, rates=rates)
        v, st = read(route, s, labels)
        S.append(v)
        note(st)
        if pool == "RATE":
            w = PC.surrogate(cell_tr, labels, rng(route, pool, "W", idx, d), dead=WRONG_DEAD, rates=rates)
            v, st = read(route, w, labels)
            W.append(v)
            note(st)
    rec["S"] = S
    if W:
        rec["W"] = W
    rec["refractory_est_s"] = PC.refractory(cell_tr)
    rec["states"] = states
    rec["seconds"] = round(time.time() - t0, 1)
    return rec


def run_pool(route, pool, directory, workers, lo=0, hi=None):
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    out = d / f"{route}_{pool}.jsonl"
    hi = POOL_N[pool] if hi is None else hi
    done = {json.loads(l)["cell"] for l in out.read_text().splitlines() if l.strip()} if out.exists() else set()
    todo = [i for i in range(lo, hi) if i not in done]
    stop = d / "STOP"
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as fh:
        pending = set()
        while todo or pending:
            while todo and len(pending) < 2 * workers and not stop.exists():
                pending.add(ex.submit(cell_task, (route, pool, todo.pop(0))))
            if not pending:
                break
            fin, pending = wait(pending, return_when=FIRST_COMPLETED)
            for f in fin:
                fh.write(json.dumps(f.result(), default=float) + "\n")
                fh.flush()
    left = len([i for i in range(lo, hi)
                if i not in {json.loads(l)["cell"] for l in out.read_text().splitlines() if l.strip()}])
    return dict(route=route, pool=pool, remaining=left, stopped=stop.exists())


# --------------------------------------------------------------------------------------------------- criterion
def _spearman(x, y):
    from scipy.stats import rankdata
    rx, ry = rankdata(x), rankdata(y)
    rx, ry = rx - rx.mean(), ry - ry.mean()
    den = np.sqrt((rx @ rx) * (ry @ ry))
    return float(rx @ ry / den) if den > 0 else np.nan


def criterion(X, Y, osi, g, B=B_BOOT):
    """X: (n, mx) draws; Y: (n, my) draws or (n,) single values. Returns the equivalence record."""
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    single = Y.ndim == 1
    okx = np.isfinite(X).sum(1) >= int(np.ceil(0.8 * X.shape[1]))           # 8 of 10 at M = 10
    oky = np.isfinite(Y) if single else np.isfinite(Y).sum(1) >= int(np.ceil(0.8 * Y.shape[1]))
    ok = okx & oky & np.isfinite(osi)
    n_all, n = len(ok), int(ok.sum())
    rec = dict(cells=n_all, cells_counted=n)
    if n < COUNT_MIN * n_all or n < 20:
        rec.update(state="INAPPLICABLE", equivalent=None)
        return rec
    X, Y, o = X[ok], Y[ok], np.asarray(osi, float)[ok]
    xm = np.nanmean(X, 1)
    ym = Y if single else np.nanmean(Y, 1)
    s = np.nanstd(X, 1, ddof=1) if single else np.sqrt((np.nanvar(X, 1, ddof=1) + np.nanvar(Y, 1, ddof=1)) / 2)
    s = np.where(s > 0, s, np.nan)
    d = (xm - ym) / s
    Ls, Ds = np.empty(B), np.empty(B)
    for b in range(B):
        i = g.integers(0, n, n)
        Ls[b] = np.nanmean(d[i])
        Ds[b] = _spearman(o[i], xm[i]) - _spearman(o[i], ym[i])
    lci, dci = np.nanquantile(Ls, [0.05, 0.95]), np.nanquantile(Ds, [0.05, 0.95])
    eq = bool(-TAU_L < lci[0] and lci[1] < TAU_L and -TAU_RHO < dci[0] and dci[1] < TAU_RHO)
    rec.update(state="COMPUTED", equivalent=eq, L=float(np.nanmean(d)), L_ci90=lci.tolist(),
               drho=float(_spearman(o, xm) - _spearman(o, ym)), drho_ci90=dci.tolist())
    return rec


def precommit(out_dir=OUT_DEFAULT, n_cells=1000, reps=200):
    """P(PASS | exact) of the criterion at the declared N, M and tolerances, on exchangeable draws built from the power
    check's W-rate pool: per cell, the mean and sd of its 6 S-refr draws (mutually exchangeable); Gaussian draws around
    them; cells resampled to n_cells. No cell-vs-surrogate comparison is used."""
    recs = [json.loads(l) for l in (R / "reread/results/pvc11_power/run/pool_W-rate.jsonl").read_text().splitlines()]
    osi0 = np.array([r["osi"] for r in recs])
    g = rng("precommit")
    res = {}
    for st, tr in (("d_GUE", np.log), ("B", None), ("P", None)):
        X6 = np.array([[x[st] for x in r["S_refr_Ucond"]] for r in recs], float)
        X6 = tr(X6) if tr else X6
        mu, sd = X6.mean(1), X6.std(1, ddof=1)
        passes = []
        for rep in range(reps):
            i = g.integers(0, len(mu), n_cells)
            X = mu[i, None] + sd[i, None] * g.standard_normal((n_cells, M))
            Y = mu[i, None] + sd[i, None] * g.standard_normal((n_cells, M))
            passes.append(criterion(X, Y, osi0[i], g, B=500)["equivalent"])
        res[st] = dict(P_PASS_exact=float(np.mean(passes)), reps=reps)
    out = dict(what="P(PASS | exact) of the zoo criterion at the declared size (power-check W-rate pool as the exchangeable "
                    "stand-in for the pvc route; the allen route is checked in-gate by EXACT)",
               n_cells=n_cells, M=M, TAU_L=TAU_L, TAU_RHO=TAU_RHO, B=500, result=res)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / "precommit.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


# --------------------------------------------------------------------------------------------------- evaluate
def _load(d, route, pool):
    f = Path(d) / f"{route}_{pool}.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def evaluate(directory):
    g = rng("evaluate")
    out = dict(TAU_L=TAU_L, TAU_RHO=TAU_RHO, M=M, N_O=N_O, routes={})
    for route, rt in ROUTES.items():
        pools = {p: _load(directory, route, p) for p in POOL_N}
        r_out = dict(n_cells={p: len(v) for p, v in pools.items()}, states={}, comparisons={}, verdict={})
        for p, recs in pools.items():
            st = {}
            for r in recs:
                for k, v in r["states"].items():
                    st[k] = st.get(k, 0) + v
            r_out["states"][p] = st
        arr = {p: dict(osi=np.array([r["osi"] for r in v], float), O=np.array([r["O"] for r in v], float),
                       S=np.array([r["S"] for r in v], float),
                       W=np.array([r["W"] for r in v], float) if v and "W" in v[0] else None)
               for p, v in pools.items() if v}
        for si, stat in enumerate(rt["stats"]):
            comp = {}
            for p in ("RATE", "REFR"):
                if p not in arr:
                    continue
                A = arr[p]
                comp[f"VALID-{'psth' if p == 'RATE' else 'refr'}"] = criterion(A["S"][:, :, si], A["O"][:, 1:M + 1, si],
                                                                              A["osi"], g)
                eqs = []
                for _ in range(N_SPLITS):
                    perm = g.permutation(np.arange(1, N_O))
                    eqs.append(criterion(A["O"][:, perm[:M], si], A["O"][:, perm[M:2 * M], si], A["osi"], g,
                                         B=B_SPLIT_BOOT)["equivalent"])
                comp[f"EXACT-{p}"] = dict(fraction_equivalent=float(np.mean([e is True for e in eqs])),
                                          splits=N_SPLITS)
                # descriptive: PIT of the cell (O_0) within its own surrogate draws
                S, o0 = A["S"][:, :, si], A["O"][:, 0, si]
                pit = (np.sum(S < o0[:, None], 1) + 0.5 * np.sum(S == o0[:, None], 1)) / np.isfinite(S).sum(1)
                comp[f"PIT-{p}"] = dict(mean=float(np.nanmean(pit)), sd=float(np.nanstd(pit)))
            if "RATE" in arr and arr["RATE"]["W"] is not None:
                A = arr["RATE"]
                comp["WITNESS-wrong"] = criterion(A["W"][:, :, si], A["O"][:, 1:M + 1, si], A["osi"], g)
            if "STRUCT" in arr:
                A = arr["STRUCT"]
                comp["WITNESS-struct"] = criterion(A["S"][:, :, si], A["O"][:, 0, si], A["osi"], g)
            r_out["comparisons"][stat] = comp
            wit = [comp.get("WITNESS-wrong"), comp.get("WITNESS-struct")]
            witness_ok = all(w is not None and w.get("state") == "COMPUTED" and w["equivalent"] is False for w in wit)
            for sur, p in (("S-psth", "RATE"), ("S-psth-refr", "REFR")):
                v = comp.get(f"VALID-{'psth' if p == 'RATE' else 'refr'}")
                ex = comp.get(f"EXACT-{p}")
                if v is None or ex is None:
                    lab = "NOT RUN"
                elif ex["fraction_equivalent"] < EXACT_MIN:
                    lab = "UNDERPOWERED"
                elif not witness_ok or v["state"] != "COMPUTED":
                    lab = "INAPPLICABLE"
                else:
                    lab = "VALIDATED" if v["equivalent"] else "NOT VALIDATED"
                r_out["verdict"][f"{sur} / {stat}"] = lab
        out["routes"][route] = r_out
    (Path(directory) / "evaluation.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def main():
    a = sys.argv[1:]
    if a[0] == "--precommit":
        print(json.dumps(precommit(), indent=1))
    elif a[0] == "--pool":
        route, pool, d = a[1], a[2], a[3]
        w = int(a[4]) if len(a) > 4 else 4
        lo, hi = (map(int, a[5].split(":")) if len(a) > 5 else (0, None))
        t0 = time.time()
        r = run_pool(route, pool, d, w, lo, hi)
        r["seconds"] = round(time.time() - t0)
        print(json.dumps(r))
    elif a[0] == "--evaluate":
        r = evaluate(a[1])
        print(json.dumps({rt: v["verdict"] for rt, v in r["routes"].items()}, indent=1))
    elif a[0] == "--pilot":
        d = Path(a[1])
        t = {}
        for route, pool in ORDER:
            t0 = time.time()
            run_pool(route, pool, d, 4, 0, 2)
            t[f"{route}_{pool}"] = round(time.time() - t0, 1)
        states = {f.stem: [json.loads(l)["states"] for l in f.read_text().splitlines()] for f in sorted(d.glob("*.jsonl"))}
        print(json.dumps(dict(seconds=t, states=states), indent=1))       # no statistic values
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

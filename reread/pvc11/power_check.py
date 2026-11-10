# SPDX-License-Identifier: AGPL-3.0-or-later
"""pvc-11 synthetic power check for brief C (Will 2026-11-09). SYNTHETIC ONLY: no pvc-11 spike is read.

Will: "build a synthetic power check from trial structure and readme metadata only. No spike reads. Plant both
witnesses from brief C; report power for d_GUE, B and P under within-trial unfolding. If none reaches the registered
power, the 10-20 ruling stands and pvc-11 work stops there." Everything below is fixed in this file, committed before
the first run. A pilot is a smoke test (different seed base), never read for the decision.

INPUTS (metadata only)
- Trial structure from the EVENTS array dims (inputs/stimulus/pvc11/trial_structure.json; header-only reader):
  monkeys 1, 2, 3 = 106, 88, 112 units x 12 gratings x 200 trials.
- Readme and dataset script: 12 directions (0..330 deg, step 30), each shown for 1.28 s; EVENTS aligned to onset
  (t = 0). Nothing else is known (no TF, no blank interval, no rates): those enter as declared model parameters.

ENGINE PIECES (imported, not copied)
- Segments: one per trial with >= 30 events (H1 rule / spec 3.2, CF.N_SEG_MIN); N_min = CF.read_nmin() qualifying
  events, else the cell is UNDERPOWERED (dropped from the correlation).
- Binned S: gates/nmin.seg_binned (segment-averaged S on D16 bins [f_lo, 2]).
- d_GUE = engine.verdict.distances_d16 against the GUE template (per-segment construction, reread/h1/perseg).
- B, P = reread/h1/mech/stats.f1_stat / f2_stat on z_b = (ln S_b - m_b) / s_b, Poisson template moments.
- U-cond = the within-trial PSTH leave-one-out unfold per condition (engine.unfold.psth_unfold, k_p = 20), computed by
  its exact closed form: the engine integrates its Gaussian-kernel rate by a trapezoid sum on a grid of bw/20; the
  closed form sums normal CDFs. `--verify-unfold` checks the two agree (max |dx| reported) before any pool runs.
- U-global = one rate per cell: x = t x (the cell's mean in-trial rate), same segments.

CELL MODEL (declared; synthetic)
- Rate in trial: r(c, t) = R0 x g_c x h(t), R0 = 30 Hz mean in-trial rate (the representative level; readability at
  other rates is reported by `--readability`), h(t) = onset transient (1 + 2 exp(-t / 0.1 s)) normalised to mean 1
  over the 1.28 s, g_c = von Mises orientation tuning exp(kappa cos 2(theta_c - theta_pref)) normalised to mean 1
  over the 12 directions; kappa ~ U[0, 4] (OSI up to ~0.86), theta_pref ~ U over the 12 directions.
- Spiking: a renewal process of gamma shape k in operational time (time rescaling through r), stationary start
  (burn-in of 200 operational units). k = 1 is Poisson.
- OSI used in the correlation: measured from the cell's simulated counts, |sum r e^{2i theta}| / sum r; for the
  brief's tuning-removed witness it is the assigned label (below).
- Covariates (from the cell's simulated spikes): mean rate, across-condition rate variance, across-trial Fano factor
  (mean over conditions of var / mean of trial counts), spike count. Isolation quality is not modelled (declared).

WITNESSES (brief C), pools of POOL_N cells each
- W-rate (must read EXPLAINED BY RATE): Poisson (k = 1) with real tuning (kappa ~ U[0, 4]).
- W-struct (must read SURVIVES): tuning removed (g_c = 1), an assigned label L = I1(kappa)/I0(kappa) with kappa ~
  U[0, 4] (the same OSI marginal), and spacing structure tied to L: Lnorm = L / Lmax,
    CLUSTER: k = 1 / (1 + delta Lnorm)   (selective = burstier; the legacy sign, farther from GUE)
    REGULAR: k = 1 + delta Lnorm         (selective = more regular; the opposite sign)
  delta in {0.5, 1}; REGISTERED delta = 1.
- W-real (reported, not the registered criterion): real tuning AND structure tied to the measured OSI (CLUSTER and
  REGULAR at delta = 1). It shows what partialling the tuning covariates does when OSI and tuning are the same thing.
- Shuffled labels: W-rate and W-struct datasets with OSI permuted within recording: no correlation.

SURROGATES (brief C), per cell, S_DRAWS draws each
- S-psth: inhomogeneous Poisson at the cell's own per-condition PSTH (Gaussian kernel, width = time of k_p = 20 pooled
  events, the unfold's rule), within trials. Read under U-global (EXPLAINED's "S-psth reproduces it").
- S-psth-refr: the same with the cell's estimated refractory period d = clip(0.5th percentile of its within-trial
  ISIs, 0, 3 ms) (generated at lambda / (1 - lambda d), then spikes within d of the previous one removed). Read under
  U-cond (SURVIVES's "exceeds the S-psth-refr surrogate distribution").

CALIBRATION (A2's shared calibration, strata.py S6), one per unfolding (U-cond, U-global), shared by every cell of
every pool: a floors pass computes each read's qualifying events and floor 5 / median span (no statistic); f_lo = the
MAX of the floors over all N_min-qualified reads of that unfolding (real and surrogate, all pools), so no read is
VOID. Template counts = the U-cond segment counts of one untuned Poisson cell at R0; R_CAL Poisson and GUE replicates
on those counts at each f_lo -> (m_b, s_b), v_GUE; j = f2_offset(that cell's median span). With one calibration per
unfolding, d_GUE, B and P are each one fixed function of the cell's binned S.

DESIGN OF THE HELD-OUT READ (Will 2026-11-09): split by recording; the calibration recording chosen by a no-spike rule:
THE RECORDING WITH THE FEWEST UNITS (monkey 2, 88 units) is the calibration half, so the held-out half (monkeys 1 and
3, 106 + 112 units) is as large as possible. Held-out reported per monkey with a same-sign requirement.

OUTCOMES per simulated held-out dataset and statistic (one-sided alpha = 0.05, Fisher-z fixed-effect meta over the two
held-out recordings of the per-recording partial Spearman rho(stat, OSI | covariates); surrogate distributions from
N_SUR_REPS surrogate datasets, each taking one random draw per cell):
- SURVIVES (planted sign): rho_Ucond significant in that sign, beyond the S-psth-refr surrogate 95th (or 5th)
  percentile in that sign, and the same sign in each held-out monkey.
- OPPOSITE: the same in the other sign (its own outcome).
- EXPLAINED BY RATE: rho_Uglobal significant (either sign), inside the S-psth surrogate 2.5-97.5% band, and rho_Ucond
  not beyond the S-psth-refr surrogate in either sign.
- otherwise NOT DECIDED.
Covariate sets: BRIEF = {mean rate, rate variance, Fano, count}; RATE = {mean rate, count} (reported beside).

REGISTERED POWER (fixed here): a statistic reaches it iff, with the BRIEF covariates and delta = 1,
  P(SURVIVES | W-struct CLUSTER) >= 0.90 AND P(SURVIVES | W-struct REGULAR) >= 0.90 (each in its planted sign),
  P(EXPLAINED BY RATE | W-rate) >= 0.90, and P(SURVIVES or OPPOSITE | shuffled labels) <= 0.05 for both pools.
Both directions are required because a statistic blind to one could not report the brief's opposite-sign outcome.
Candidates: d_GUE and P, one statistic each. B is reported but is not a candidate (Will 2026-11-09: "excluding B
alone"). If both candidates reach it, the one with the higher minimum over the four registered probabilities is
favoured (P(SURVIVES) in each direction, P(EXPLAINED), 1 - the larger shuffled false rate).

Modes:
  --verify-unfold            closed-form unfold vs engine.unfold.psth_unfold on 3 synthetic cells
  --readability              qualifying events and readable fraction vs rate (no statistic)
  --floors NAME OUT [W] [LO:HI]  floors pass of one pool (qualifying events and floor per read; no statistic)
  --calibrate DIR [W]        the two shared calibrations from DIR/floors_*.jsonl -> DIR/calibration.json
  --pool NAME OUT [W] [LO:HI]  statistics pass of one pool (per-cell json lines; DIR/calibration.json)
  --evaluate DIR             outcome rates from the pools
  --pilot DIR [N]            smoke test (seed base PILOT_BASE, N = 4 cells per pool, R_CAL = 4), never read for the
                             decision; prints read states and timings only

PILOT FIXES (2026-11-09, before any decision run; the first pilot, bb8a465, ran to its evaluate step and crashed).
The pilot is synthetic on its own seed base and is never read for the decision; one pilot record's values were
printed while debugging (disclosed here). Fixed:
  1. Calibration: the first version took f_lo from ONE representative cell per kappa group and VOIDed any read whose
     own floor lay above it. That is a knife edge: about half the reads voided by chance, and every tuned U-global
     read voided (U-global spans are 1.28 s x mean rate for every trial, the U-cond spans of a tuned cell's readable
     trials are longer). The kappa groups were also an oracle on the true tuning, which tracks OSI. Replaced by A2's
     S6 rule with one shared calibration per unfolding (above), which needs the floors pass.
  2. Speed: the surrogate PSTH summed every pooled event at every grid point (O(n^2): ~40 min per tuned cell). It and
     the closed-form unfold now sum only the events within 8 bandwidths (omitted terms < 1e-14 relative).
  3. Partial correlation: the precision-matrix form failed (SVD did not converge) on a constant column, and is not
     the partial correlation when the covariates are collinear (mean rate and count are, by construction: every cell
     has 2,400 trials of 1.28 s). Now residual regression on [1, Z] by minimum-norm least squares; constant -> nan.
  4. (first full run, 2026-11-09, pools stage) Ties: a W-struct-CLUSTER-1 cell (gamma k = 1/2) produced two equal
     float spike times and the engine refused it ("1 tied events"). Every generated train (cells and surrogates) now
     has a declared time resolution of 1 us (resolve()). The whole run (floors, calibration, pools) is redone; the
     first run's files are kept aside, unread.
     An engine refusal of a read is now recorded as state REFUSED and counted (read_states in the evaluation).
"""
import json
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.special import i0, i1, ndtr

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "gates"))
from reread.h1 import config as CF  # noqa: E402

TS = json.loads((R / "inputs/stimulus/pvc11/trial_structure.json").read_text())
MONKEYS = {m: TS[f"spikes_gratings/data_monkey{m}_gratings.mat"]["first_field_dims"][0] for m in (1, 2, 3)}
N_DIR, N_TRIALS = TS["spikes_gratings/data_monkey1_gratings.mat"]["first_field_dims"][1:]
DUR = 1.28
THETA = np.deg2rad(np.arange(N_DIR) * 30.0)
CALIBRATION_MONKEY = min(MONKEYS, key=lambda m: (MONKEYS[m], m))       # the no-spike rule: fewest units
HELD = tuple(m for m in sorted(MONKEYS) if m != CALIBRATION_MONKEY)

R0 = 30.0
ONSET_A, ONSET_TAU = 2.0, 0.1
KAPPA_MAX = 4.0
LMAX = float(i1(KAPPA_MAX) / i0(KAPPA_MAX))
BURN = 200.0
K_P = CF.K_P
N_SEG_MIN = CF.N_SEG_MIN
N_MIN = 4000                       # CF.read_nmin() at the seal (gates result); asserted in main
REFR_Q, REFR_CAP = 0.005, 0.003
POOL_N = 500
S_DRAWS = 6
R_CAL = 100
N_DATASETS = 1000
N_SUR_REPS = 100
ALPHA = 0.05
POWER = 0.90
FALSE_MAX = 0.05
DELTAS = (0.5, 1.0)
REGISTERED_DELTA = 1.0
BASE = 20261110
PILOT_BASE = 20261199
STATS = ("d_GUE", "B", "P")
POOLS = {"W-rate": dict(tuned=True, mode=None, delta=0.0)}
for _d in DELTAS:
    POOLS[f"W-struct-CLUSTER-{_d:g}"] = dict(tuned=False, mode="CLUSTER", delta=_d)
    POOLS[f"W-struct-REGULAR-{_d:g}"] = dict(tuned=False, mode="REGULAR", delta=_d)
POOLS["W-real-CLUSTER-1"] = dict(tuned=True, mode="CLUSTER", delta=1.0)
POOLS["W-real-REGULAR-1"] = dict(tuned=True, mode="REGULAR", delta=1.0)


def rng(base, *words):
    return np.random.default_rng([base] + [zlib.crc32(w.encode()) if isinstance(w, str) else int(w) for w in words])


# ----------------------------------------------------------------------------------------------- cell model
_TG = np.linspace(0.0, DUR, 4097)
_H = (1 + ONSET_A * np.exp(-_TG / ONSET_TAU))
_HN = _H / np.trapezoid(_H, _TG) * DUR                          # mean 1 over the trial
_HCUM = np.concatenate([[0.0], np.cumsum(0.5 * (_HN[1:] + _HN[:-1]) * np.diff(_TG))])


def tuning(kappa, pref):
    g = np.exp(kappa * np.cos(2 * (THETA - pref)))
    return g / g.mean()


def renewal_trial(rate_scale, k, g):
    """One trial: gamma(k) renewal in operational time u (unit mean interval), mapped to t through
    U(t) = rate_scale x integral h; stationary start by a burn-in."""
    U_end = rate_scale * _HCUM[-1]
    if U_end <= 0:
        return np.zeros(0)
    n = int(U_end + BURN + 10 * np.sqrt(U_end + BURN) / min(k, 1.0) + 50)
    u = np.cumsum(g.gamma(k, 1.0 / k, n)) - BURN
    while u[-1] < U_end:
        u = np.concatenate([u, u[-1] + np.cumsum(g.gamma(k, 1.0 / k, n))])
    u = u[(u >= 0) & (u < U_end)]
    return resolve(np.interp(u, rate_scale * _HCUM, _TG))


T_RES = 1e-6


def resolve(t):
    """Time resolution T_RES = 1 us (declared; far below any recording's sampling interval): a spike within T_RES of
    the preceding spike is dropped. Without it gamma k = 1/2 trains give float ties, which the engine refuses, and
    near-ties that the unfold's ~1e-12 summation error can reorder."""
    t = np.asarray(t, float)
    return t[np.concatenate([[True], np.diff(t) >= T_RES])] if t.size > 1 else t


def make_cell(pool, idx, base):
    spec = POOLS[pool]
    g = rng(base, pool, "cell", idx)
    kappa = float(g.uniform(0.0, KAPPA_MAX))
    pref = float(g.choice(THETA))
    label = float(i1(kappa) / i0(kappa))
    gc = tuning(kappa, pref) if spec["tuned"] else np.ones(N_DIR)
    trials, labels = [], []
    # the spacing structure is tied to the label (W-struct) or to the tuning's OSI (W-real); k fixed per cell
    if spec["mode"] is None:
        k = 1.0
    else:
        ln = label / LMAX
        k = 1.0 / (1.0 + spec["delta"] * ln) if spec["mode"] == "CLUSTER" else 1.0 + spec["delta"] * ln
    for c in range(N_DIR):
        for tr in range(N_TRIALS):
            trials.append((renewal_trial(R0 * gc[c], k, g), DUR))
            labels.append(f"dir{c}")
    return dict(kappa=kappa, pref=pref, label=label, k=k, gc=gc.tolist()), trials, labels


def measured_osi(trials, labels):
    cnt = np.zeros(N_DIR)
    for (ev, _), lab in zip(trials, labels):
        cnt[int(lab[3:])] += ev.size
    if cnt.sum() == 0:
        return float("nan")
    return float(abs(np.sum(cnt * np.exp(2j * THETA))) / cnt.sum())


def covariates(trials, labels):
    cnt = np.array([ev.size for ev, _ in trials], float).reshape(N_DIR, N_TRIALS)
    rates = cnt.mean(axis=1) / DUR
    with np.errstate(invalid="ignore", divide="ignore"):
        fano = np.nanmean(np.where(cnt.mean(axis=1) > 0, cnt.var(axis=1, ddof=1) / cnt.mean(axis=1), np.nan))
    return dict(mean_rate=float(cnt.sum() / (DUR * cnt.size)), rate_var=float(rates.var(ddof=1)), fano=float(fano),
                count=float(cnt.sum()))


# ---------------------------------------------------------------------------------------------------- unfolds
def _win_sum(q, p_sorted, bw, fn, chunk=2048):
    """sum over the p within 8 bw of each q of fn((q - p) / bw) (vectorised; p sorted). Also returns the count of p
    below q - 8 bw."""
    W = 8.0 * bw
    lo = np.searchsorted(p_sorted, q - W)
    hi = np.searchsorted(p_sorted, q + W)
    out = np.zeros(q.size)
    for a in range(0, q.size, chunk):
        width = int((hi[a:a + chunk] - lo[a:a + chunk]).max())
        if width:
            idx = lo[a:a + chunk, None] + np.arange(width)[None, :]
            v = fn((q[a:a + chunk, None] - p_sorted[np.minimum(idx, p_sorted.size - 1)]) / bw)
            out[a:a + chunk] = np.where(idx < hi[a:a + chunk, None], v, 0.0).sum(axis=1)
    return out, lo


def _cdf_sum(e, p_sorted, bw):
    """sum over p of [Phi((e - p)/bw) - Phi(-p/bw)], truncated at 8 bw (each omitted term < 1e-15)."""
    W = 8.0 * bw
    s, lo = _win_sum(e, p_sorted, bw, ndtr)
    near0 = p_sorted[p_sorted < W]
    return lo + s - (ndtr(-near0 / bw).sum() if near0.size else 0.0)


_PHI = lambda z: np.exp(-0.5 * z * z)  # noqa: E731


def unfold_cond(trials, labels, n_seg_min=N_SEG_MIN, k_p=K_P):
    """engine.unfold.psth_unfold in closed form (same pool, same bandwidth, same drops and refusals). Returns
    (segments, n_conditions_refused)."""
    labs = np.asarray(labels)
    segs, refused = [], 0
    for lab in sorted(set(labels)):
        idx = np.nonzero(labs == lab)[0]
        allev = np.sort(np.concatenate([np.asarray(trials[i][0], float) for i in idx]))
        n_other = len(idx) - 1
        out = []
        for i in idx:
            ev, dur = trials[i]
            ev = np.asarray(ev, float)
            if ev.size < n_seg_min:
                continue
            P = allev.size - ev.size
            if n_other == 0 or P <= 0:
                out = None
                break
            bw = k_p * dur / P                      # = k_p / (rate_pool x n_other), rate_pool = P / (dur n_other)
            x = (_cdf_sum(ev, allev, bw) - _cdf_sum(ev, np.sort(ev), bw)) / n_other
            out.append(x)
        if out is None:
            refused += 1
            continue
        segs.extend(out)
    return segs, refused


def unfold_global(trials, n_seg_min=N_SEG_MIN):
    rbar = sum(ev.size for ev, _ in trials) / sum(d for _, d in trials)
    return [np.asarray(ev, float) * rbar for ev, _ in trials if len(ev) >= n_seg_min]


# ------------------------------------------------------------------------------------------------ surrogates
def psth(trials, k_p=K_P):
    dur = trials[0][1]
    pool = np.sort(np.concatenate([np.asarray(e, float) for e, _ in trials]))
    if pool.size == 0:
        return np.array([0.0, dur]), np.zeros(2)
    bw = k_p * dur / pool.size
    grid = np.linspace(0.0, dur, int(np.ceil(dur / bw * 20)) + 1)
    lam = _win_sum(grid, pool, bw, _PHI)[0]                     # truncated at 8 bw (omitted terms < 1e-14)
    return grid, lam / (np.sqrt(2 * np.pi) * bw * len(trials))


def refractory(trials):
    isi = np.concatenate([np.diff(ev) for ev, _ in trials if len(ev) >= 2] or [np.zeros(0)])
    return float(np.clip(np.quantile(isi, REFR_Q), 0.0, REFR_CAP)) if isi.size else 0.0


def cond_psth(trials, labels):
    """{condition: (grid, lambda)}: the real trials' per-condition PSTH, computed once per cell and shared by all its
    surrogate draws (it depends on the real trials only)."""
    labs = np.asarray(labels)
    return {lab: psth([trials[i] for i in np.nonzero(labs == lab)[0]]) for lab in sorted(set(labels))}


def surrogate(trials, labels, g, dead=0.0, rates=None):
    out = [None] * len(trials)
    labs = np.asarray(labels)
    rates = rates or cond_psth(trials, labels)
    for lab in sorted(set(labels)):
        idx = np.nonzero(labs == lab)[0]
        grid, lam = rates[lab]
        lam_gen = lam / np.clip(1.0 - lam * dead, 0.05, None) if dead > 0 else lam
        lmax = float(lam_gen.max())
        for i in idx:
            dur = trials[i][1]
            if lmax <= 0:
                out[i] = (np.zeros(0), dur)
                continue
            n = g.poisson(lmax * dur)
            t = np.sort(g.uniform(0.0, dur, n))
            t = t[g.uniform(0.0, lmax, n) < np.interp(t, grid, lam_gen)]
            if dead > 0 and t.size > 1:
                keep, last = [], -np.inf
                for s in t:
                    if s - last >= dead:
                        keep.append(s)
                        last = s
                t = np.asarray(keep)
            out[i] = (resolve(t), dur)
    return out


# ------------------------------------------------------------------------------------------------ statistics
def floor_of(segs):
    return float(5.0 / np.median([x[-1] - x[0] for x in segs])) if segs else float("nan")


def read_stats(segs, cal):
    """(d_GUE, B, P) on the unfolding's shared bins, or nan (UNDERPOWERED; VOID if the read's own floor lies above the
    shared f_lo, which the S6 rule excludes for every read of the floors pass)."""
    from engine import verdict
    import nmin
    from reread.h1.mech import stats as ST
    nq = int(sum(x.size for x in segs))
    if nq < N_MIN or not segs:
        return dict(d_GUE=np.nan, B=np.nan, P=np.nan, n_q=nq, n_segments=len(segs), state="UNDERPOWERED")
    if floor_of(segs) > cal["f_lo"]:
        return dict(d_GUE=np.nan, B=np.nan, P=np.nan, n_q=nq, n_segments=len(segs), state="VOID")
    from engine.sf import EngineRefusal
    try:
        bins, Sb = nmin.seg_binned(segs, cal["f_lo"])
    except EngineRefusal as e:                  # recorded and counted in the evaluation, never silently dropped
        return dict(d_GUE=np.nan, B=np.nan, P=np.nan, n_q=nq, n_segments=len(segs), state="REFUSED", why=str(e))
    d = verdict.distances_d16(bins, Sb, {"GUE": dict(v=np.asarray(cal["v_GUE"]))})["GUE"]
    z = (np.log(Sb) - np.asarray(cal["m"])) / np.asarray(cal["s"])
    B = float(ST.f1_stat(z[None, :])[0][0])
    Pv, _ = ST.f2_stat(z[None, :], cal["j"])
    return dict(d_GUE=float(d), B=B, P=float(Pv[0]) if Pv is not None else np.nan, n_q=nq, n_segments=len(segs),
                state="READ")


# ------------------------------------------------------------------------------------------- the reads of a cell
READS = ("Ucond", "Uglobal") + tuple(f"S_psth_Uglobal:{d}" for d in range(S_DRAWS)) + \
    tuple(f"S_refr_Ucond:{d}" for d in range(S_DRAWS))


def unfolding_of(read):
    return "Uglobal" if read.split(":")[0].endswith("Uglobal") else "Ucond"


def cell_reads(pool, idx, base):
    """(record, {read: segments}) for one cell: its two real reads and 2 x S_DRAWS surrogate reads. Deterministic in
    (pool, idx, base), so the floors pass and the statistics pass see the same segments."""
    spec, trials, labels = make_cell(pool, idx, base)
    osi = spec["label"] if not POOLS[pool]["tuned"] else measured_osi(trials, labels)
    rec = dict(pool=pool, cell=idx, osi=osi, **spec, cov=covariates(trials, labels))
    segs = {"Ucond": unfold_cond(trials, labels)[0], "Uglobal": unfold_global(trials)}
    dead = refractory(trials)
    rec["refractory_s"] = dead
    rates = cond_psth(trials, labels)
    for d in range(S_DRAWS):
        segs[f"S_psth_Uglobal:{d}"] = unfold_global(surrogate(trials, labels, rng(base, pool, "spsth", idx, d),
                                                              rates=rates))
        s2 = surrogate(trials, labels, rng(base, pool, "srefr", idx, d), dead=dead, rates=rates)
        segs[f"S_refr_Ucond:{d}"] = unfold_cond(s2, labels)[0]
    return rec, segs


def floor_task(args):
    pool, idx, base = args
    from gates import common as C
    C.cap_memory(4.0)
    _, segs = cell_reads(pool, idx, base)
    return dict(pool=pool, cell=idx, reads={r: [int(sum(x.size for x in segs[r])), floor_of(segs[r])] for r in READS})


# ----------------------------------------------------------------------------------------------- calibration
def calibrate(directory, base=BASE, workers=6, r_cal=None):
    """One shared calibration per unfolding (A2's shared calibration; strata.py S6): f_lo = the MAX over every
    N_min-qualified read of every pool's floors file (real and surrogate reads of that unfolding) of 5 / median span.
    Template counts: the U-cond segment counts of one untuned Poisson cell at R0 (the 'calibration cell'); R_CAL
    Poisson and GUE replicates on those counts at each f_lo -> (m_b, s_b), v_GUE; j = f2_offset(median span)."""
    r_cal = r_cal or R_CAL
    fl = {"Ucond": [], "Uglobal": []}
    for f in sorted(Path(directory).glob("floors_*.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                for r, (nq, flo) in json.loads(line)["reads"].items():
                    if nq >= N_MIN:
                        fl[unfolding_of(r)].append(flo)
    g = rng(base, "cal", "cell")
    trials = [(renewal_trial(R0, 1.0, g), DUR) for _ in range(N_DIR) for _ in range(N_TRIALS)]
    labels = [f"dir{c}" for c in range(N_DIR) for _ in range(N_TRIALS)]
    segs = {"Ucond": unfold_cond(trials, labels)[0], "Uglobal": unfold_global(trials)}
    counts = [x.size for x in segs["Ucond"]]
    keys = [(u, kind, r) for u in fl for kind in ("Poisson", "GUE") for r in range(r_cal)]
    with ProcessPoolExecutor(workers) as ex:
        rows = dict(zip(keys, ex.map(_cal_row, [(u, float(np.max(fl[u])), counts, kind, r, base)
                                                for u, kind, r in keys], chunksize=4)))
    from engine import verdict
    from reread.h1.mech import stats as ST
    cal = {}
    for u in fl:
        f_lo = float(np.max(fl[u]))
        P = np.log(np.asarray([rows[(u, "Poisson", r)] for r in range(r_cal)]))
        G = [rows[(u, "GUE", r)] for r in range(r_cal)]
        bins = verdict.band_bins_d16(f_lo)
        span = float(np.median([x[-1] - x[0] for x in segs[u]]))
        cal[u] = dict(f_lo=f_lo, n_reads_qualified=len(fl[u]), floor_median=float(np.median(fl[u])),
                      n_bins=len(bins), median_count=float(np.median(counts)), n_segments=len(counts),
                      median_span=span, m=P.mean(axis=0).tolist(), s=P.std(axis=0, ddof=1).tolist(),
                      v_GUE=np.asarray(verdict.calibrate_d16(G, bins, "GUE")["v"]).tolist(),
                      j=int(ST.f2_offset(span)), r_cal=r_cal)
    (Path(directory) / "calibration.json").write_text(json.dumps(cal, indent=1) + "\n")
    return cal


def _cal_row(args):
    u, f_lo, counts, kind, r, base = args
    import nmin
    from reread.h1 import perseg
    tpl = perseg.seg_template_perseg(kind, counts, rng(base, "cal", u, kind, r))
    return nmin.seg_binned(tpl, f_lo)[1]


# --------------------------------------------------------------------------------------------------- one cell
def cell_task(args):
    pool, idx, cal, base = args
    from gates import common as C
    C.cap_memory(4.0)
    rec, segs = cell_reads(pool, idx, base)
    rec["Ucond"] = read_stats(segs["Ucond"], cal["Ucond"])
    rec["Uglobal"] = read_stats(segs["Uglobal"], cal["Uglobal"])
    rec["S_psth_Uglobal"] = [read_stats(segs[f"S_psth_Uglobal:{d}"], cal["Uglobal"]) for d in range(S_DRAWS)]
    rec["S_refr_Ucond"] = [read_stats(segs[f"S_refr_Ucond:{d}"], cal["Ucond"]) for d in range(S_DRAWS)]
    return rec


def run_tasks(fn, jobs, out, workers):
    done = set()
    p = Path(out)
    if p.exists():
        done = {json.loads(l)["cell"] for l in p.read_text().splitlines() if l.strip()}
    jobs = [j for j in jobs if j[1] not in done]
    with ProcessPoolExecutor(workers) as ex, open(p, "a") as fh:
        for rec in ex.map(fn, jobs, chunksize=1):
            fh.write(json.dumps(rec, default=float) + "\n")
            fh.flush()


def run_floors(pool, out, workers, lo, hi, base=BASE):
    run_tasks(floor_task, [(pool, i, base) for i in range(lo, hi)], out, workers)


def run_pool(pool, out, cal, workers, lo, hi, base=BASE):
    run_tasks(cell_task, [(pool, i, cal, base) for i in range(lo, hi)], out, workers)


# --------------------------------------------------------------------------------------------------- evaluate
def _partial(x, y, Zr):
    """Spearman partial rho(x, y | Z) with Z already ranked; rows with a nan dropped. Residuals of the ranks of x and y
    on [1, Z] by least squares (minimum-norm, so collinear covariates, e.g. mean rate and count, are allowed); a
    constant x or y, or a zero residual, gives nan. (rho, n)."""
    from scipy.stats import rankdata
    ok = np.isfinite(x) & np.isfinite(y) & np.all(np.isfinite(Zr), axis=1)
    n = int(ok.sum())
    if n < 10:
        return np.nan, n
    X = np.column_stack([np.ones(n), Zr[ok]])
    rx, ry = rankdata(x[ok]), rankdata(y[ok])
    ex = rx - X @ np.linalg.lstsq(X, rx, rcond=None)[0]
    ey = ry - X @ np.linalg.lstsq(X, ry, rcond=None)[0]
    den = np.sqrt((ex @ ex) * (ey @ ey))
    if not den > 1e-9 * n ** 2:
        return np.nan, n
    return float(ex @ ey / den), n


def _meta(rr, nn, k):
    """Fisher-z fixed-effect meta of per-recording partials (weights n - 3 - k): (rho, z statistic)."""
    if not np.all(np.isfinite(rr)):
        return np.nan, np.nan
    z = np.arctanh(np.clip(np.asarray(rr, float), -0.999999, 0.999999))
    w = np.array([max(n - 3 - k, 1) for n in nn], float)
    zf = float((w * z).sum() / w.sum())
    return float(np.tanh(zf)), zf * np.sqrt(w.sum())


def _arrays(recs):
    from scipy.stats import rankdata  # noqa: F401
    A = dict(osi=np.array([r["osi"] for r in recs], float))
    for f in ("Ucond", "Uglobal"):
        A[f] = np.array([[r[f][s] for s in STATS] for r in recs], float)
    for f in ("S_refr_Ucond", "S_psth_Uglobal"):
        A[f] = np.array([[[d[s] for s in STATS] for d in r[f]] for r in recs], float)
    st = {}
    for r in recs:
        for x in [r["Ucond"], r["Uglobal"]] + r["S_psth_Uglobal"] + r["S_refr_Ucond"]:
            st[x["state"]] = st.get(x["state"], 0) + 1
    A["states"] = st
    A["cov"] = {v: np.array([r["cov"][v] for r in recs], float) for v in ("mean_rate", "rate_var", "fano", "count")}
    return A


COVSETS = {"BRIEF": ("mean_rate", "rate_var", "fano", "count"), "RATE": ("mean_rate", "count")}


def _eval_key(args):
    """Outcome rates for one pool (or its shuffled-OSI version). Its own seed words, so the result does not depend on
    the order or the worker it runs in."""
    from scipy.stats import norm, rankdata
    key, A, shuffled, n_datasets, n_sur, base = args
    z1, z2 = norm.ppf(1 - ALPHA), norm.ppf(1 - ALPHA / 2)
    N = A["osi"].size
    g = rng(base, "eval", key)
    acc = {cs: {s: dict(up=0, down=0, explained=0, rc=[], rg=[], sc=[], sg=[]) for s in STATS} for cs in COVSETS}
    for ds in range(n_datasets):
        pick = {m: g.integers(0, N, MONKEYS[m]) for m in HELD}
        osi = {m: A["osi"][pick[m]] for m in HELD}
        if shuffled:
            osi = {m: g.permutation(osi[m]) for m in HELD}
        dsel = {m: g.integers(0, S_DRAWS, (n_sur, MONKEYS[m])) for m in HELD}
        for cs, cov in COVSETS.items():
            Zr = {m: np.column_stack([rankdata(A["cov"][v][pick[m]]) for v in cov]) for m in HELD}
            for si, st in enumerate(STATS):
                def meta_of(vals):
                    rr, nn, sg = [], [], []
                    for m in HELD:
                        r_, n_ = _partial(vals[m], osi[m], Zr[m])
                        rr.append(r_); nn.append(n_); sg.append(np.sign(r_))
                    rho, zs = _meta(rr, nn, len(cov))
                    return rho, zs, sg
                rc, zc_, sgc = meta_of({m: A["Ucond"][pick[m], si] for m in HELD})
                rg, zg_, _ = meta_of({m: A["Uglobal"][pick[m], si] for m in HELD})
                sur_c = np.array([meta_of({m: A["S_refr_Ucond"][pick[m], dsel[m][s], si] for m in HELD})[0]
                                  for s in range(n_sur)])
                sur_g = np.array([meta_of({m: A["S_psth_Uglobal"][pick[m], dsel[m][s], si] for m in HELD})[0]
                                  for s in range(n_sur)])
                hi_c, lo_c = np.nanquantile(sur_c, 0.95), np.nanquantile(sur_c, 0.05)
                lo_g, hi_g = np.nanquantile(sur_g, 0.025), np.nanquantile(sur_g, 0.975)
                a = acc[cs][st]
                fin = np.isfinite(rc)
                a["up"] += bool(fin and zc_ > z1 and rc > hi_c and all(x > 0 for x in sgc))
                a["down"] += bool(fin and zc_ < -z1 and rc < lo_c and all(x < 0 for x in sgc))
                a["explained"] += bool(np.isfinite(rg) and abs(zg_) > z2 and lo_g <= rg <= hi_g
                                       and fin and lo_c <= rc <= hi_c)
                a["rc"].append(rc); a["rg"].append(rg)
                a["sc"].append(float(np.nanmedian(sur_c))); a["sg"].append(float(np.nanmedian(sur_g)))
    res = {cs: {st: dict(P_SURVIVES_up=a["up"] / n_datasets, P_SURVIVES_down=a["down"] / n_datasets,
                              P_EXPLAINED=a["explained"] / n_datasets,
                              rho_Ucond_median=float(np.nanmedian(a["rc"])),
                              rho_Uglobal_median=float(np.nanmedian(a["rg"])),
                              sur_refr_Ucond_median=float(np.nanmedian(a["sc"])),
                              sur_psth_Uglobal_median=float(np.nanmedian(a["sg"])))
                     for st, a in acc[cs].items()} for cs in COVSETS}
    res["n_pool_cells"] = int(N)
    res["readable_fraction_Ucond"] = float(np.mean(np.isfinite(A["Ucond"][:, 0])))
    res["read_states"] = A["states"]
    return key, res


def evaluate(directory, out=None, n_datasets=N_DATASETS, n_sur=N_SUR_REPS, base=BASE, workers=10):
    pools = {}
    for f in sorted(Path(directory).glob("pool_*.jsonl")):
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        pools[recs[0]["pool"]] = _arrays(recs)
    shuffle_keys = ("W-rate", f"W-struct-CLUSTER-{REGISTERED_DELTA:g}", f"W-struct-REGULAR-{REGISTERED_DELTA:g}")
    jobs = [(pname + (" [shuffled OSI]" if sh else ""), A, sh, n_datasets, n_sur, base)
            for pname, A in pools.items() for sh in ((False, True) if pname in shuffle_keys else (False,))]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(ex.map(_eval_key, jobs))
    out_d = dict(n_datasets=n_datasets, n_sur=n_sur, held_out=list(HELD), calibration_recording=CALIBRATION_MONKEY,
                 res=res, verdict=registered_verdict(res))
    if out:
        Path(out).write_text(json.dumps(out_d, indent=1) + "\n")
    return out_d


def registered_verdict(res):
    """REGISTERED POWER per statistic (BRIEF covariates, delta = 1). Each W-struct direction's planted sign is the
    sign in which its SURVIVES fires more often; it passes if that rate >= POWER and the other sign's <= FALSE_MAX."""
    d = f"{REGISTERED_DELTA:g}"
    out = {}
    for st in STATS:
        r, ok, mins = {}, True, []
        for mode in ("CLUSTER", "REGULAR"):
            x = res.get(f"W-struct-{mode}-{d}", {}).get("BRIEF", {}).get(st)
            if x is None:
                r[mode], ok = None, False
                continue
            up, dn = x["P_SURVIVES_up"], x["P_SURVIVES_down"]
            r[mode] = dict(power=max(up, dn), sign="up" if up >= dn else "down", opposite=min(up, dn))
            ok &= max(up, dn) >= POWER and min(up, dn) <= FALSE_MAX
            mins.append(max(up, dn))
        wr = res.get("W-rate", {}).get("BRIEF", {}).get(st)
        r["W-rate_EXPLAINED"] = None if wr is None else wr["P_EXPLAINED"]
        ok &= wr is not None and wr["P_EXPLAINED"] >= POWER
        mins.append(wr["P_EXPLAINED"] if wr else 0.0)
        fs = []
        for key in ("W-rate", f"W-struct-CLUSTER-{d}", f"W-struct-REGULAR-{d}"):
            x = res.get(key + " [shuffled OSI]", {}).get("BRIEF", {}).get(st)
            fs.append(None if x is None else x["P_SURVIVES_up"] + x["P_SURVIVES_down"])
        r["shuffled_false_SURVIVES"] = fs
        ok &= all(v is not None and v <= FALSE_MAX for v in fs)
        mins.append(1.0 - max([v for v in fs if v is not None] or [1.0]))
        out[st] = dict(reaches_registered_power=bool(ok), candidate=st != "B", min_registered_probability=min(mins),
                       detail=r)
    cands = [s for s in STATS if out[s]["candidate"] and out[s]["reaches_registered_power"]]
    out["favoured"] = max(cands, key=lambda s: out[s]["min_registered_probability"]) if cands else None
    return out


# ------------------------------------------------------------------------------------------------ readability
def readability(base=BASE):
    """Qualifying events (trials with >= 30 events) and the readable fraction vs mean in-trial rate: Poisson,
    untuned and tuned (kappa 2, 4). Counts only, no statistic."""
    out = {}
    for r0 in (5, 10, 15, 20, 25, 30, 40, 60):
        for kappa in (0.0, 2.0, 4.0):
            g = rng(base, "readability", r0, int(kappa * 10))
            qs = []
            for c in range(20):
                gc = tuning(kappa, float(g.choice(THETA)))
                n = g.poisson(np.repeat(r0 * gc * DUR, N_TRIALS))
                q = n[n >= N_SEG_MIN].sum()
                qs.append(q)
            qs = np.array(qs)
            out[f"r0={r0} kappa={kappa:g}"] = dict(qualifying_median=float(np.median(qs)),
                                                   readable_fraction=float(np.mean(qs >= N_MIN)))
    return out


# ----------------------------------------------------------------------------------------------- verify unfold
def verify_unfold(base=BASE):
    from engine import unfold
    out = []
    for pool, idx in (("W-rate", 0), ("W-struct-CLUSTER-1", 1), ("W-real-REGULAR-1", 2)):
        spec, trials, labels = make_cell(pool, idx, base + 7)
        a, _ = unfold_cond(trials, labels)
        b = []
        for lab in sorted(set(labels)):
            ii = [i for i, l in enumerate(labels) if l == lab]
            o, _ = unfold.psth_unfold([trials[i] for i in ii], [lab] * len(ii), k_p=K_P, n_seg_min=N_SEG_MIN)
            b.extend(u.x for u in o)
        diffs = [float(np.max(np.abs(x - y))) for x, y in zip(a, b)]
        out.append(dict(pool=pool, n_segments=(len(a), len(b)), max_abs_dx=max(diffs) if diffs else None,
                        median_abs_dx=float(np.median(diffs)) if diffs else None))
    return out


def main():
    a = sys.argv[1:]
    assert CF.read_nmin() == N_MIN, "N_min differs from the sealed value"
    if a[0] == "--verify-unfold":
        print(json.dumps(verify_unfold(), indent=1))
    elif a[0] == "--readability":
        print(json.dumps(readability(), indent=1))
    elif a[0] in ("--floors", "--pool"):
        pool, out = a[1], Path(a[2])
        workers = int(a[3]) if len(a) > 3 else 6
        lo, hi = (map(int, a[4].split(":")) if len(a) > 4 else (0, POOL_N))
        t0 = time.time()
        if a[0] == "--floors":
            run_floors(pool, out, workers, lo, hi)
        else:
            run_pool(pool, out, json.loads((out.parent / "calibration.json").read_text()), workers, lo, hi)
        print(json.dumps(dict(mode=a[0], pool=pool, seconds=round(time.time() - t0))))
    elif a[0] == "--calibrate":
        cal = calibrate(a[1], workers=int(a[2]) if len(a) > 2 else 6)
        print(json.dumps({u: {k: v[k] for k in ("f_lo", "n_reads_qualified", "floor_median", "n_bins", "median_count",
                                                "median_span", "j")} for u, v in cal.items()}, indent=1))
    elif a[0] == "--evaluate":
        r = evaluate(a[1], out=Path(a[1]) / "evaluation.json")
        print(json.dumps(r["verdict"], indent=1))
    elif a[0] == "--pilot":
        d = Path(a[1])
        d.mkdir(parents=True, exist_ok=True)
        n = int(a[2]) if len(a) > 2 else 4
        t0 = time.time()
        for pool in POOLS:
            run_floors(pool, d / f"floors_{pool}.jsonl", 4, 0, n, base=PILOT_BASE)
        t1 = time.time()
        cal = calibrate(d, base=PILOT_BASE, workers=6, r_cal=4)
        t2 = time.time()
        for pool in POOLS:
            run_pool(pool, d / f"pool_{pool}.jsonl", cal, 4, 0, n, base=PILOT_BASE)
        t3 = time.time()
        evaluate(d, out=d / "evaluation.json", n_datasets=3, n_sur=5, base=PILOT_BASE)
        # smoke test: states and timings only, no statistic values printed
        states = {}
        for f in sorted(d.glob("pool_*.jsonl")):
            recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
            c = {}
            for r in recs:
                for x in [r["Ucond"], r["Uglobal"]] + r["S_psth_Uglobal"] + r["S_refr_Ucond"]:
                    c[x["state"]] = c.get(x["state"], 0) + 1
            states[f.stem] = c
        print(json.dumps(dict(states=states, seconds=dict(floors=round(t1 - t0), calibrate=round(t2 - t1),
                                                          pools=round(t3 - t2), evaluate=round(time.time() - t3))),
                         indent=1))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

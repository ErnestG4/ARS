"""Statistics of the mechanistic report (reread/H1_MECH_RULE.md §1-§3). Pure functions: no clock, no file IO.

F1  z_b = (ln S̄_b − m_b) / s_b (m_b, s_b: the stratum's Poisson CALIBRATION mean and SD, ddof 1); B = mean of z over
    the lowest 6 bins; fires iff B > c_B and z_b > 0 in >= 5 of those 6.
F2  j = round(2W / 0.05), W = 6 / T_seg; p_b = min(z_b − z_{b−j}, z_b − z_{b+j}) over the testable bins (b ± j inside
    the band); P = max p_b, reported with its argmax bin; fires iff P > c_P. No testable bin: unreadable, never absent.
F3  C(f) = ln S(f) − median ln S(controls) at each named line, physical mode, λ̂_LOO Jarvis–Mitra subtraction (display).
F4  contrast_profile(physical, f_base, f_max 2, rate λ̂_LOO, protocol lines) then lock_readout (fundamental UNVALIDATED).
F5  segment-averaged physical S(f), one segment per presentation, K = 5, per-presentation λ̂_LOO (display, uncalibrated).
Gates: threshold = q99.5 of the calibration values; a validation row passes iff k/n <= 1.5% and Wilson 99% upper
<= 0.02 (gates/power.wilson_hi).
"""
from decimal import Decimal
from fractions import Fraction
from math import floor

import numpy as np

from engine import contrast, farey, sf, unfold
from engine.sf import EngineRefusal
from reread.h1.mech import config as CF
import negatives as Ng  # noqa: E402
import power  # noqa: E402  (gates/power.py)


# ------------------------------------------------------------------------------------------------- intervals
def wilson(k, n, z):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (float(c - h), float(c + h))


def gate_row(k, n):
    """The D22/D25 validation rule on k exceedances in n."""
    hi = float(power.wilson_hi(k, n)) if n else float("nan")
    ok = bool(n > 0 and k / n <= CF.RATE_MAX and hi <= CF.WILSON99_MAX)
    return dict(exceed=int(k), n=int(n), rate=(k / n if n else float("nan")), wilson99_hi=hi, passed=ok,
                outcome="PASS" if ok else "FAIL")


def threshold(values):
    """q99.5 of the calibration values (numpy's default linear quantile, as gates/g2_lock_d22)."""
    v = np.asarray(values, float)
    if v.size == 0 or np.isnan(v).any():
        raise ValueError("no calibration values, or a NaN (refused) among them")
    if np.all(np.isfinite(v)):
        return float(np.quantile(v, CF.Q))
    # F4: max_Ch = -inf for a read with nothing testable. numpy interpolates -inf - -inf = nan there; take the order
    # statistic instead (the upper of the two the linear rule interpolates between; BUILD_NOTES I14). Finite inputs
    # never reach this line, so every finite threshold is numpy's, as in gates/g2_lock_d22.
    s = np.sort(v)
    pos = CF.Q * (s.size - 1)
    lo, hi = int(np.floor(pos)), int(np.ceil(pos))
    if np.isfinite(s[lo]) and np.isfinite(s[hi]):
        return float(s[lo] + (s[hi] - s[lo]) * (pos - lo))
    return float(s[hi])


def proportion(k, n):
    lo, hi = wilson(k, n, CF.Z95)
    return dict(k=int(k), n=int(n), p=(k / n if n else float("nan")), wilson95=[lo, hi])


# --------------------------------------------------------------------------------------------------- F1 / F2
def calibration_moments(cal_rows):
    L = np.log(np.asarray(cal_rows, float))
    return L.mean(axis=0), L.std(axis=0, ddof=1)


def zscores(rows, m, s):
    return (np.log(np.asarray(rows, float)) - m) / s


def f1_stat(z):
    """B and the positive-bin count over the low band, per row. Fewer than 6 bins: unreadable (ValueError)."""
    z = np.atleast_2d(np.asarray(z, float))
    if z.shape[1] < CF.LOW_BAND_BINS:
        raise ValueError(f"{z.shape[1]} bins < the low band's {CF.LOW_BAND_BINS}: F1 unreadable")
    lb = z[:, :CF.LOW_BAND_BINS]
    return lb.mean(axis=1), (lb > 0).sum(axis=1)


def f1_fires(B, npos, c_B):
    return (np.asarray(B) > c_B) & (np.asarray(npos) >= CF.LOW_BAND_MIN_POS)


def f2_offset(T_seg):
    """j = round(2W / 0.05) with W = 6 / T_seg, rounded half up (no stratum sits on a half; BUILD_NOTES I5)."""
    W = CF.W_NUM / float(T_seg)
    return int(floor(2 * W / CF.BIN + 0.5))


def f2_testable(n_bins, j):
    return list(range(j, n_bins - j)) if j >= 1 else []


def f2_stat(z, j):
    """(P, argmax bin index) per row; (None, None) when no bin is testable (unreadable, not absent)."""
    z = np.atleast_2d(np.asarray(z, float))
    tb = f2_testable(z.shape[1], j)
    if not tb:
        return None, None
    b = np.array(tb)
    p = np.minimum(z[:, b] - z[:, b - j], z[:, b] - z[:, b + j])
    a = np.argmax(p, axis=1)
    return p[np.arange(p.shape[0]), a], b[a]


def f2_fires(P, c_P):
    return np.asarray(P) > c_P


def bin_centres(bins):
    return [0.5 * (float(a) + float(b)) for a, b in bins]


def nearest_testable(bins, testable, target):
    """The testable bin whose centre is nearest `target`; an exact tie goes to the LOWER centre (BUILD_NOTES Q4:
    every target 0.8, 1.1, 1.4 sits exactly on a bin edge, so this rule decides f_p)."""
    if not testable:
        return None
    cen = bin_centres(bins)
    t = Decimal(repr(float(target)))
    key = lambda b: (abs(Decimal(repr(round(cen[b], 10))) - t), cen[b])  # noqa: E731
    return min(testable, key=key)


def size90(sizes, rates):
    for s, r in sorted(zip(sizes, rates)):
        if r >= CF.POWER_LEVEL:
            return s
    return None


# ------------------------------------------------------------------------------------------------------- F4
def lam_loo_grid_m2(sc, t, f_max, k_p=20):
    """gates/negatives.lam_loo_grid with one change (H1_MECH_RULE Correction M2): where the other presentations of a
    presentation's condition hold no event, the sealed function refuses (its kernel width divides by the pool size);
    here the leave-one-out rate inside that presentation is 0, the PSTH of an empty pool. Every other operation is the
    sealed function's, in its order, so the output is byte-identical whenever no pool is empty
    (tests/test_m2.py pins it). Returns (grid, rate, n_empty_pool_presentations)."""
    dt = 1.0 / (8.5 * f_max)
    grid = np.arange(sc["t0"], sc["t1"] + dt, dt)
    inside = np.zeros(grid.size, bool)
    lam = np.empty(grid.size)
    key = [("blank",) if np.isnan(o) else (o, f) for o, f in zip(sc["ori"], sc["tf"])]
    rel = [t[(t >= s) & (t < e)] - s for s, e in zip(sc["start"], sc["stop"])]
    dur = float(np.median(sc["stop"] - sc["start"]))
    n_empty = 0
    for i, (s, e) in enumerate(zip(sc["start"], sc["stop"])):
        others = [rel[j] for j in range(len(rel)) if j != i and key[j] == key[i]]
        m = (grid >= s) & (grid < e)
        inside |= m
        pool = np.concatenate(others) if others else np.zeros(0)
        if not others:
            raise ValueError(f"presentation {i}: no other presentation of its condition")
        if pool.size == 0:
            lam[m] = 0.0
            n_empty += 1
            continue
        bw = k_p * dur / pool.size
        u = grid[m] - s
        z = (u[:, None] - pool[None, :]) / bw
        lam[m] = np.exp(-0.5 * z * z).sum(axis=1) / (np.sqrt(2 * np.pi) * bw * len(others))
    out_ev = t.size - sum(r.size for r in rel)
    out_time = (sc["t1"] - sc["t0"]) - float(np.sum(sc["stop"] - sc["start"]))
    lam[~inside] = out_ev / out_time
    return grid, lam, n_empty


def lam_loo_grid_m4(sc, t, f_max, gm, k_p=20, trunc=CF.M4_KERNEL_TRUNC, excise_movies=False):
    """Correction M4 (H1_MECH_RULE, Will 2026-10-31): lambda_LOO with the gap model of reread/h1/mech/gaps.py.

    Inside presentations: lam_loo_grid_m2 exactly (so the sealed function's bytes wherever no pool is empty).
    Outside presentations, instead of ONE pooled constant rate:
      dg_isi  one constant rate per drifting-grating block = events / seconds over that block's inter-presentation gaps
      const   each spontaneous piece (or sliver) at its own constant rate = its events / its seconds
      movie   leave-one-repeat-out PSTH over the other repeats of the same movie in the epoch: the sealed kernel
              (Gaussian, width = k_p x median repeat duration / pool size, normalised by the number of other repeats),
              summed over pool events within `trunc` widths (the omitted terms are < exp(-trunc^2 / 2) each);
              an empty pool gives 0 (M2's convention)
    excise_movies (M4b, the pre-authorised fallback): the rate is 0 on every movie repeat; the caller removes the
    events there (m4_read_inputs), so movie time contributes nothing to the read.
    gm None: lam_loo_grid_m2's output, unchanged (tests/test_m4.py pins byte identity with the sealed function).
    Grid points outside every presentation and every segment (only the grid's last point past t1) keep the pooled
    constant, as the sealed function sets them. Returns (grid, rate, n_empty_pool_presentations, record)."""
    grid, lam, n_empty = lam_loo_grid_m2(sc, t, f_max, k_p)
    if gm is None:
        return grid, lam, n_empty, dict(gap_model=None)
    from reread.h1.mech import gaps as GP
    t = np.sort(np.asarray(t, float))
    seg_of = GP.segment_index(gm, grid)
    cnt = GP.counts(gm, t)
    rate = {k: (n / s if s > 0 else 0.0) for k, (n, s) in cnt.items()}
    n_movie_empty = 0
    movies = {}
    for k, s in enumerate(gm.segments):
        if s["kind"] == "movie":
            movies.setdefault(s["movie"], []).append(k)
    for k, s in enumerate(gm.segments):
        if s["kind"] != "movie":
            lam[seg_of == k] = rate[GP.rate_key(s, k)]
    for name, ks in movies.items():
        if excise_movies:
            for k in ks:
                lam[seg_of == k] = 0.0
            continue
        segs = [gm.segments[k] for k in ks]
        rel = [t[(t >= s["a"]) & (t < s["b"])] - s["rel0"] for s in segs]
        dur = float(np.median([s["b"] - s["rel0"] for s in segs]))
        for i, (k, s) in enumerate(zip(ks, segs)):
            m = seg_of == k
            if not m.any():
                continue
            n_o = len(segs) - 1
            pool = np.sort(np.concatenate([rel[j] for j in range(len(segs)) if j != i])) if n_o else np.zeros(0)
            if n_o == 0:
                raise ValueError(f"{name}: one repeat in the epoch, no leave-one-out pool")
            if pool.size == 0:
                lam[m] = 0.0
                n_movie_empty += 1
                continue
            bw = k_p * dur / pool.size
            u = grid[m] - s["rel0"]
            out = np.empty(u.size)
            for b0 in range(0, u.size, 256):
                ub = u[b0:b0 + 256]
                lo = np.searchsorted(pool, ub[0] - trunc * bw, side="left")
                hi = np.searchsorted(pool, ub[-1] + trunc * bw, side="right")
                z = (ub[:, None] - pool[None, lo:hi]) / bw
                out[b0:b0 + 256] = np.exp(-0.5 * z * z).sum(axis=1)
            lam[m] = out / (np.sqrt(2 * np.pi) * bw * n_o)
    rec = dict(gap_model=gm.session_id, n_grid_outside_segments=int(((seg_of < 0) & ~_inside(sc, grid)).sum()),
               movie_empty_pool_repeats=n_movie_empty, n_rate_units=len(rate))
    return grid, lam, n_empty, rec


def _inside(sc, grid):
    i = np.searchsorted(sc["start"], grid, side="right") - 1
    return (i >= 0) & (grid < sc["stop"][np.clip(i, 0, None)])


def gap_model_of(tab):
    """The M4 gap model of a table (None for a table built without one, e.g. a test's stand-in)."""
    from reread.h1.mech import gaps as GP
    return GP.gap_model(tab.session_id, tab.first_n)


def excise(tab, t):
    """M4b: the events outside every movie repeat of the table's gap model."""
    from reread.h1.mech import gaps as GP
    gm = gap_model_of(tab)
    t = np.asarray(t, float)
    seg = GP.segment_index(gm, t)
    mv = np.array([s["kind"] == "movie" for s in gm.segments] + [False])     # index -1 -> the appended False
    return t[~mv[seg]]


def m4_read_inputs(tab, t, model=None):
    """(train used, (grid, rate), n_empty_pool_presentations, record) for model 'm4' (Correction M4), 'm4b' (M4b:
    movie repeats excised) or 'm2' (pre-M4, the witness only). Default: CF.M4_MODEL."""
    model = model or CF.M4_MODEL
    if model == "m2":
        g_, l_, n_e = lam_loo_grid_m2(tab.sc, t, CF.F_MAX)
        return t, (g_, l_), n_e, dict(model="m2")
    if model not in ("m4", "m4b"):
        raise ValueError(model)
    tt = excise(tab, t) if model == "m4b" else t
    g_, l_, n_e, rec = lam_loo_grid_m4(tab.sc, tt, CF.F_MAX, gap_model_of(tab), excise_movies=(model == "m4b"))
    return tt, (g_, l_), n_e, dict(rec, model=model, events_excised=int(len(t) - len(tt)))


def lam_loo(tab, t):
    """Every F3 / F4 lambda_LOO since Correction M4 (CF.M4_MODEL; under 'm4b' pass a train already excised)."""
    _, rate, _, _ = m4_read_inputs(tab, t)
    return rate


def profile_loo(t, tab, model=None):
    """Arm (ii), as gates/g2_lock_d22.task reads its 'loo' family, with lambda_LOO from m4_read_inputs (default
    CF.M4_MODEL for every production read; 'm2' / 'm4' / 'm4b' named explicitly by the M4 witness)."""
    sc = tab.sc
    tt, rate, _, _ = m4_read_inputs(tab, t, model)
    return contrast.contrast_profile(tt, "physical", f_base=sc["f_base"], f_max=CF.F_MAX, rate=rate,
                                     protocol_lines=tab.lines)


def profile_const(t, tab):
    """D22's Poisson / gamma(4) families: constant-rate read (gates/g2_lock_d22.task, the non-loo branch)."""
    sc = tab.sc
    return contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=CF.F_MAX, protocol_lines=tab.lines)


def f4_row(cp, f0=None):
    """[max_Ch, n_testable, m_lock, m_f0, f0_testable]. max_Ch (−inf if none) is what the D22 threshold is calibrated
    and validated on; locked at threshold c iff m_lock > c (lock_readout: some row with C_h > c and all harmonics
    positive); detected at c iff m_f0 > c (some family holds a member of {n f0}; gates/g4_sched_d22's consistency)."""
    mx = cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf
    pos = [r["C_h"] for r in cp["rows"] if r["all_harmonics_positive"]]
    m_lock = max(pos) if pos else -np.inf
    if f0 is None:
        return [mx, float(cp["n_testable"]), m_lock, np.nan, np.nan]
    f0 = Fraction(*f0)
    mf = [r["C_h"] for r in cp["rows"] if (Fraction(r["frac"]) / f0).denominator == 1 and r["all_harmonics_positive"]]
    return [mx, float(cp["n_testable"]), m_lock, max(mf) if mf else -np.inf,
            float(f"{f0.numerator}/{f0.denominator}" in cp["testable"])]


def f4_read(t, tab, threshold_):
    cp = profile_loo(t, tab)
    lr = contrast.lock_readout(cp, threshold_)
    return cp, lr


def families_detect(lr, f0):
    f0 = Fraction(*f0)
    return any((Fraction(m) / f0).denominator == 1 for fam in lr["families"] for m in fam["members"])


# ------------------------------------------------------------------------------------------------------- F3
def f3_contrasts(t, tab, rate=None):
    """C(f) at each named line <= 2 Hz with the engine's controls (farey.controls on the read's own Farey set, as
    contrast_profile builds them; BUILD_NOTES I8). Display only."""
    sc = tab.sc
    rate = lam_loo(tab, t) if rate is None else rate
    T = float(t[-1] - t[0])
    K = 5
    W = farey.resolution_width(T, K)
    fb = float(sc["f_base"])
    lo = max(0.0, 5.0 / T)
    pts = farey.farey(farey.q_max(T * fb, K), lo / fb, CF.F_MAX / fb)
    rows, need = [], []
    for L in [float(x) for x in tab.lines]:
        if L < lo or L > CF.F_MAX:
            rows.append(dict(f=L, status="outside [5/T, f_max]"))
            continue
        ctrl = farey.controls(L / fb, pts, W / fb, lo / fb, CF.F_MAX / fb, 1) * fb
        if ctrl.size < contrast.M_MIN:
            rows.append(dict(f=L, status="fewer than M_MIN controls", n_controls=int(ctrl.size)))
            continue
        rows.append(dict(f=L, status="read", n_controls=int(ctrl.size)))
        need.append((len(rows) - 1, L, ctrl))
    if need:
        freqs = np.concatenate([[L for _, L, _ in need]] + [c for _, _, c in need])
        S = sf.structure_factor_rate(t, freqs, rate[0], rate[1], K=K)
        pos = len(need)
        for k, (i, L, c) in enumerate(need):
            lc = float(np.median(np.log(S[pos:pos + c.size])))
            pos += c.size
            rows[i].update(S=float(S[k]), C=float(np.log(S[k]) - lc))
    above = [dict(d, note=CF.F3_ABOVE_NOTE, read=False) for d in tab.tf_lines_above()]
    declared = set(float(x) for x in Ng.named_lines(sc, CF.F_MAX))
    for r in rows:
        r["declared_D17"] = r["f"] in declared
    return dict(lines=rows, above_2Hz=above, W=W, T=T, f_base=fb, mode="physical", rate="lambda_LOO (arm ii)")


# ------------------------------------------------------------------------------------------------------- F5
def f5_spectrum(trials, labels, freqs=CF.F5_FREQS, K=CF.F5_K):
    """Per presentation with >= 30 events (A2's segments), per condition as psth_by_condition (a refused condition
    costs only itself): S(f) under that presentation's λ̂_LOO (engine.unfold.psth_loo_rates), on the record
    [0, duration]. λ̂ is linearly interpolated from its own grid onto a grid with >= 8.5 points per period at the
    highest f (BUILD_NOTES I10; the accessor's grid alone is refused above about 18 Hz). Returns the mean S."""
    freqs = np.asarray(freqs, float)
    dt = 1.0 / (8.5 * float(freqs.max()))
    labels = list(labels)
    acc, n, refused = np.zeros(freqs.size), 0, {}
    for lab in sorted(set(labels)):
        idx = [i for i, l in enumerate(labels) if l == lab]
        sub = [trials[i] for i in idx]
        try:
            rates = unfold.psth_loo_rates(sub, [lab] * len(sub), k_p=CF.K_P, n_seg_min=CF.N_SEG_MIN)
        except EngineRefusal as e:
            refused[lab] = str(e)
            continue
        for r in rates:
            ev, dur = sub[r["trial"]]
            gf = np.linspace(0.0, dur, int(np.ceil(dur / dt)) + 1)
            lf = np.interp(gf, r["grid"], r["lam"])
            acc += sf.structure_factor_rate(np.asarray(ev, float), freqs, gf, lf, K=K, record=(0.0, dur))
            n += 1
    return dict(f=freqs.tolist(), S=(acc / n).tolist() if n else None, n_segments=n, conditions_refused=refused,
                K=K, label=CF.F5_LABEL)

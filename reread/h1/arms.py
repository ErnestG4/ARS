"""Arms A0b, A1 and A2 of the H1 rule (reread/H1_RULE.md, "Arms"), per unit, plus the secondary controls (CV2,
across-condition rate variance). Input for one unit: its presentation trials [(events relative to start, duration)]
and the (orientation, TF) condition label of each presentation (data.presentation_trials).

  A0b  within-presentation spacings only (no stitch spacing), all of them (no stride); global mean per unit;
       KS(spacings, GUE surmise).
  A1   within-presentation spacings under the PSTH leave-one-presentation-out unfold per condition
       (engine.unfold.psth_unfold, section 3.2); KS(PSTH-unfolded spacings, GUE surmise).
  A2   per-presentation segments (>= 30 events) under the same unfold; segment-averaged S binned as D16
       (gates/nmin.seg_binned); distances_d16 against a calibration on the unit's own segment structure
       (gates/nmin.seg_template + verdict.calibrate_d16); the scalar d_GUE; the D18 label via verdict.decide_n with
       N_min and verdict.lattice_fires_segments (D28), descriptive only.

The engine functions are imported, never copied (spec section 7, F09).
"""

import warnings
import zlib

import numpy as np
from scipy.special import erf

from reread.h1 import config as CF
from engine import unfold, verdict
from engine.sf import EngineRefusal
import nmin  # noqa: E402  (gates/nmin.py: seg_binned, seg_template)


# -------------------------------------------------------------------------------------------- the GUE surmise
def gue_surmise_cdf(s):
    """Exact CDF of the beta = 2 Wigner surmise p(s) = (32/pi^2) s^2 exp(-4 s^2/pi) (unit mean):
    F(s) = erf(2 s / sqrt(pi)) - (4 s / pi) exp(-4 s^2 / pi). (d/ds of the right side is p(s); F(0)=0, F(inf)=1.)"""
    s = np.asarray(s, dtype=np.float64)
    return erf(2 * s / np.sqrt(np.pi)) - (4 * s / np.pi) * np.exp(-4 * s * s / np.pi)


def poisson_cdf(s):
    return 1.0 - np.exp(-np.asarray(s, dtype=np.float64))


def ks(x, cdf=gue_surmise_cdf):
    """Two-sided one-sample Kolmogorov-Smirnov statistic D_n = max(D+, D-)."""
    s = np.sort(np.asarray(x, dtype=np.float64))
    n = s.size
    if n == 0:
        return float("nan")
    F = cdf(s)
    i = np.arange(1, n + 1)
    return float(max(np.max(i / n - F), np.max(F - (i - 1) / n)))


def ks_legacy_form(x, cdf=gue_surmise_cdf):
    """The legacy _classify form max |i/n - F(s_i)| (one side of the step only), reported as a diagnostic."""
    s = np.sort(np.asarray(x, dtype=np.float64))
    n = s.size
    if n == 0:
        return float("nan")
    return float(np.max(np.abs(np.arange(1, n + 1) / n - cdf(s))))


# ------------------------------------------------------------------------------------------------------- A0b
def within_spacings(trials):
    """Spacings inside each presentation; never across two presentations."""
    return [np.diff(np.asarray(ev, float)) for ev, _ in trials if len(ev) >= 2]


def arm_a0b(trials):
    sp = within_spacings(trials)
    s = np.concatenate(sp) if sp else np.zeros(0)
    if s.size == 0:
        return dict(ks_gue=float("nan"), ks_gue_legacy_form=float("nan"), n_spacings=0, refused="no spacings")
    m = float(s.mean())
    u = s / m
    return dict(ks_gue=ks(u), ks_gue_legacy_form=ks_legacy_form(u), n_spacings=int(s.size), mean_spacing_s=m,
                n_presentations_with_spacings=len(sp))


# ------------------------------------------------------------------------------------------------- PSTH unfold
def psth_by_condition(trials, labels, n_seg_min):
    """engine.unfold.psth_unfold run per condition (the leave-one-out rate only uses the trial's own condition, so
    this equals one call on all trials) so that a refusal costs only its condition, which is counted, never
    substituted. Returns (segments [x arrays], record)."""
    labels = list(labels)
    segs, refused, dropped, n_in = [], {}, 0, 0
    for lab in sorted(set(labels)):
        idx = [i for i, l in enumerate(labels) if l == lab]
        try:
            out, d = unfold.psth_unfold([trials[i] for i in idx], [lab] * len(idx), k_p=CF.K_P, n_seg_min=n_seg_min)
        except EngineRefusal as e:
            refused[lab] = dict(n_trials=len(idx), reason=str(e))
            continue
        dropped += d["trials_dropped_short"]
        n_in += d["trials_in"]
        segs.extend(u.x for u in out)
    return segs, dict(conditions=len(set(labels)), conditions_refused=refused, trials_in=n_in,
                      trials_dropped_short=dropped, segments=len(segs))


def arm_a1(trials, labels):
    segs, rec = psth_by_condition(trials, labels, CF.A1_N_SEG_MIN)
    sp = [np.diff(x) for x in segs if x.size >= 2]
    s = np.concatenate(sp) if sp else np.zeros(0)
    if s.size == 0:
        return dict(ks_gue=float("nan"), n_spacings=0, refused="no spacings", unfold=rec)
    return dict(ks_gue=ks(s), ks_gue_legacy_form=ks_legacy_form(s), n_spacings=int(s.size),
                mean_unfolded_spacing=float(s.mean()), unfold=rec)


# --------------------------------------------------------------------------------------------------------- A2
def cal_rng(session_id, unit_id, kind, r):
    """Calibration seed words (INTERPRETATION, BUILD_NOTES): [SEED, crc32('H1.A2.cal.<kind>'), session, unit, r]."""
    return np.random.default_rng([CF.SEED, zlib.crc32(f"H1.A2.cal.{kind}".encode()), int(session_id), int(unit_id),
                                  int(r)])


def calibrate(counts, f_lo, session_id, unit_id, n_cal=CF.N_CAL_A2):
    bins = verdict.band_bins_d16(f_lo)
    cal = {}
    for kind in CF.CAL_TEMPLATES:
        rows = [nmin.seg_binned(nmin.seg_template(kind, counts, cal_rng(session_id, unit_id, kind, r)), f_lo)[1]
                for r in range(n_cal)]
        cal[kind] = verdict.calibrate_d16(rows, bins, kind)
    return bins, cal


def arm_a2(trials, labels, session_id, unit_id, n_min, d30_fallback, n_cal=CF.N_CAL_A2, calibrate_fn=calibrate):
    segs, rec = psth_by_condition(trials, labels, CF.N_SEG_MIN)
    segs = [x for x in segs if x.size >= CF.N_SEG_MIN]
    n_q = int(sum(x.size for x in segs))
    out = dict(n_segments=len(segs), n_qualifying=n_q, n_min=int(n_min), readable=n_q >= n_min, unfold=rec,
               d_GUE=float("nan"))
    if not segs:
        out["label"] = verdict.decide_n(None, None, False, n_q, n_min)[0]
        return out
    counts = [int(x.size) for x in segs]
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in segs]))       # as gates/nmin.seg_spec
    bins, Sb = nmin.seg_binned(segs, f_lo)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)          # recorded below, not hidden
        lat, lat_rec = verdict.lattice_fires_segments(segs)
    # D28's detector needs grid points >= 3 W_res from the integers, W_res = (K+1)/T: with a median segment span
    # T <= 36 (K = 5) there are none, its median is nan and it can never fire. Recorded per unit (BUILD_NOTES).
    t_med = float(np.median([x[-1] - x[0] for x in segs]))
    out.update(f_lo=f_lo, counts=counts, bins=[[float(a), float(b)] for a, b in bins], S_binned=Sb.tolist(),
               lattice=bool(lat), lattice_detail=lat_rec, median_segment_span=t_med,
               lattice_inert=not np.isfinite(lat_rec.get("median", np.nan)))
    if n_q < n_min:
        out["label"] = verdict.decide_n(None, None, lat, n_q, n_min)[0]       # UNDERPOWERED
        return out
    cbins, cal = calibrate_fn(counts, f_lo, session_id, unit_id, n_cal)
    if [tuple(b) for b in cbins] != [tuple(b) for b in bins]:
        raise RuntimeError("calibration bins differ from the read's bins")
    dist = verdict.distances_d16(bins, Sb, cal)
    radii = {k: v["radius"] for k, v in cal.items()}
    label, acc = verdict.decide_n(dist, radii, lat, n_q, n_min)
    if label == "LATTICE" and d30_fallback:
        label = CF.LATTICE_UNCERTIFIED
    out.update(d_GUE=float(dist["GUE"]), distances=dist, radii=radii, n_cal=int(n_cal), label=label, accepted=acc)
    return out


# ------------------------------------------------------------------------------------------------- secondary
def cv2(trials):
    """Holt et al. 1996 CV2 = mean 2|s_{i+1} - s_i| / (s_{i+1} + s_i) over consecutive within-presentation pairs."""
    v = []
    for s in within_spacings(trials):
        if s.size >= 2:
            a, b = s[:-1], s[1:]
            v.append(2 * np.abs(b - a) / (a + b))
    return float(np.concatenate(v).mean()) if v else float("nan")


def rate_var(trials, labels):
    """Variance (ddof 0) across conditions (blank included) of the condition mean rate = spikes / time."""
    acc = {}
    for (ev, dur), lab in zip(trials, labels):
        n, t = acc.get(lab, (0, 0.0))
        acc[lab] = (n + len(ev), t + dur)
    r = np.array([n / t for n, t in acc.values()])
    return float(r.var()) if r.size else float("nan")


def unit_record(session_id, unit_id, trials, labels, n_min, d30_fallback, load_rec=None, n_cal=CF.N_CAL_A2,
                calibrate_fn=calibrate):
    rec = dict(session_id=int(session_id), unit_id=int(unit_id), load=load_rec or {})
    rec["A0b"] = arm_a0b(trials)
    rec["A1"] = arm_a1(trials, labels)
    try:
        rec["A2"] = arm_a2(trials, labels, session_id, unit_id, n_min, d30_fallback, n_cal, calibrate_fn)
    except EngineRefusal as e:                      # counted, never substituted
        rec["A2"] = dict(refused=str(e), readable=False, d_GUE=float("nan"), label="REFUSED")
    rec["secondary"] = dict(cv2=cv2(trials), rate_var=rate_var(trials, labels))
    return rec


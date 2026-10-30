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
    """A1 (literal, primary) and A1r (the same PSTH-unfolded within-presentation spacings divided by their mean per
    unit: a DECLARED DIAGNOSTIC, never primary; H1 Amendment 1). Returns (A1, A1r)."""
    segs, rec = psth_by_condition(trials, labels, CF.A1_N_SEG_MIN)
    sp = [np.diff(x) for x in segs if x.size >= 2]
    s = np.concatenate(sp) if sp else np.zeros(0)
    if s.size == 0:
        nil = dict(ks_gue=float("nan"), n_spacings=0, refused="no spacings")
        return dict(nil, unfold=rec), dict(nil, diagnostic=True)
    m = float(s.mean())
    a1 = dict(ks_gue=ks(s), ks_gue_legacy_form=ks_legacy_form(s), n_spacings=int(s.size), mean_unfolded_spacing=m,
              unfold=rec)
    a1r = dict(ks_gue=ks(s / m), ks_gue_legacy_form=ks_legacy_form(s / m), n_spacings=int(s.size),
               renormalised_by=m, diagnostic=True)
    return a1, a1r


# --------------------------------------------------------------------------------------------------------- A2
def a2_rng(session_id, unit_id, kind, r, part):
    """Seed words (Amendment 1): [20261049, crc32('H1.A2.<part>.<kind>'), session, unit, r], part in {cal, val}."""
    return np.random.default_rng([CF.A2_SEED, zlib.crc32(f"H1.A2.{part}.{kind}".encode()), int(session_id),
                                  int(unit_id), int(r)])


def wilson_lo(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def d23_check(n_cal=None, n_val=None):
    """D23 (Amendment 1): P(PASS | instrument exactly right) of the A2 calibrate-then-validate rule, cubed over the
    three templates, from gates/power.py; must be >= CF.D23_MIN before any A2 compute. Raises otherwise."""
    import power
    n_cal = CF.N_CAL_A2 if n_cal is None else n_cal
    n_val = CF.N_VAL_A2 if n_val is None else n_val
    p = power.p_acceptance_gate(n_cal, CF.CAL_Q, n_val, CF.VAL_MIN_RATE, CF.VAL_WILSON_LO)
    out = dict(p_one_template=p, p_three_templates=p ** len(CF.CAL_TEMPLATES), n_cal=n_cal, q=CF.CAL_Q, n_val=n_val,
               min_rate=CF.VAL_MIN_RATE, wilson_lo_min=CF.VAL_WILSON_LO, required=CF.D23_MIN)
    out["pass"] = bool(out["p_three_templates"] >= CF.D23_MIN)
    if not out["pass"]:
        raise RuntimeError(f"D23: A2 pass probability {out['p_three_templates']:.4f} < {CF.D23_MIN}")
    return out


def calibrate(counts, f_lo, session_id, unit_id, n_cal=None, n_val=None):
    """Per template: n_cal calibration replicates on the unit's segment structure -> calibrate_d16 (radius = the
    0.99 quantile); then n_val validation replicates on disjoint seeds, acceptance d_T <= radius_T. Validation passes
    iff acceptance >= 0.98 and its Wilson 99% lower bound >= 0.975. Returns (bins, cal, validation)."""
    n_cal = CF.N_CAL_A2 if n_cal is None else n_cal
    n_val = CF.N_VAL_A2 if n_val is None else n_val
    bins = verdict.band_bins_d16(f_lo)
    cal, val = {}, {}
    for kind in CF.CAL_TEMPLATES:
        rows = [nmin.seg_binned(nmin.seg_template(kind, counts, a2_rng(session_id, unit_id, kind, r, "cal")), f_lo)[1]
                for r in range(n_cal)]
        cal[kind] = verdict.calibrate_d16(rows, bins, kind, q=CF.CAL_Q)
    for kind in CF.CAL_TEMPLATES:
        k = 0
        for r in range(n_val):
            Sb = nmin.seg_binned(nmin.seg_template(kind, counts, a2_rng(session_id, unit_id, kind, r, "val")), f_lo)[1]
            k += verdict.distances_d16(bins, Sb, {kind: cal[kind]})[kind] <= cal[kind]["radius"]
        lo = float(wilson_lo(k, n_val))
        val[kind] = dict(accepted=int(k), n=int(n_val), rate=k / n_val, wilson99_lo=lo,
                         passed=bool(k / n_val >= CF.VAL_MIN_RATE and lo >= CF.VAL_WILSON_LO))
    return bins, cal, val


def arm_a2(trials, labels, session_id, unit_id, n_min, d30_fallback, n_cal=None, n_val=None, calibrate_fn=calibrate,
           f_lo_cal=None, verdict_cal=None):
    """f_lo_cal (Amendment 3, a shared or stratum-f_lo calibration): read the unit on the calibration's f_lo, which
    must not lie below the unit's own floor 5 / median span (strata.py S6); a lower one makes the read VOID.
    verdict_cal ({v, radius} for GUE on the same bins; after the verdict check): the verdict statistic d_GUE is read
    under it (per-unit, verdict only) while the labels keep the calibration from calibrate_fn."""
    segs, rec = psth_by_condition(trials, labels, CF.N_SEG_MIN)
    segs = [x for x in segs if x.size >= CF.N_SEG_MIN]
    n_q = int(sum(x.size for x in segs))
    out = dict(n_segments=len(segs), n_qualifying=n_q, n_min=int(n_min), readable=n_q >= n_min, unfold=rec,
               d_GUE=float("nan"), valid=None)
    if not segs:
        out.update(label=verdict.decide_n(None, None, False, n_q, n_min)[0], lattice="NOT_EVALUATED",
                   lattice_fired=None)
        return out
    counts = [int(x.size) for x in segs]
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in segs]))       # as gates/nmin.seg_spec
    if f_lo_cal is not None:
        out["f_lo_unit"] = f_lo
        if f_lo_cal < f_lo and n_q >= n_min:
            out.update(valid=False, label="VOID", void_reason=f"calibration f_lo {f_lo_cal} below the unit's floor {f_lo}",
                       lattice="NOT_EVALUATED", lattice_fired=None)
            return out
        f_lo = max(float(f_lo_cal), f_lo)
        # Amendment 4: the DESCRIPTIVE spectrum goes down to the unit's own floor; bins below the stratum f_lo are
        # labelled, and nothing gated (distances, d_GUE, label, lattice) reads them.
        dbins, dSb = nmin.seg_binned(segs, out["f_lo_unit"])
        out["descriptive_spectrum"] = dict(
            f_lo_unit=out["f_lo_unit"], f_lo_stratum=float(f_lo_cal),
            bins=[[float(a), float(b)] for a, b in dbins], S_binned=dSb.tolist(),
            band=["uncalibrated below the stratum f_lo" if a < f_lo_cal else "calibrated" for a, b in dbins],
            band_loss_ratio=float(f_lo_cal) / out["f_lo_unit"])
    bins, Sb = nmin.seg_binned(segs, f_lo)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)          # the inert case is recorded below, not hidden
        lat, lat_rec = verdict.lattice_fires_segments(segs)
    # D28's detector needs grid points >= 3 W_res from the integers, W_res = (K+1)/T: with a median segment span
    # T <= 36 (K = 5) there are none, its median is nan and it cannot fire. Amendment 1 / D28: that state is
    # NOT_EVALUATED, never a silent detector; the template decision is kept and read beside it.
    t_med = float(np.median([x[-1] - x[0] for x in segs]))
    inert = not np.isfinite(lat_rec.get("median", np.nan))
    lat_dec = False if inert else bool(lat)
    out.update(f_lo=f_lo, counts=counts, bins=[[float(a), float(b)] for a, b in bins], S_binned=Sb.tolist(),
               lattice="NOT_EVALUATED" if inert else "computed", lattice_fired=None if inert else bool(lat),
               lattice_detail=lat_rec, median_segment_span=t_med, lattice_inert=inert)
    if n_q < n_min:
        out["label"] = verdict.decide_n(None, None, lat_dec, n_q, n_min)[0]       # UNDERPOWERED
        return out
    cbins, cal, val = calibrate_fn(counts, f_lo, session_id, unit_id, n_cal, n_val)
    if [tuple(b) for b in cbins] != [tuple(b) for b in bins]:
        raise RuntimeError("calibration bins differ from the read's bins")
    dist = verdict.distances_d16(bins, Sb, cal)
    radii = {k: v["radius"] for k, v in cal.items()}
    valid = all(v["passed"] for v in val.values())
    out.update(distances=dist, radii=radii, n_cal={k: v["n"] for k, v in cal.items()}, validation=val, valid=valid)
    if not valid:                                      # Amendment 1: the unit's A2 read is VOID
        out.update(label="VOID", d_GUE=float("nan"), d_GUE_unvalidated=float(dist["GUE"]))
        return out
    label, acc = verdict.decide_n(dist, radii, lat_dec, n_q, n_min)
    if label == "LATTICE" and d30_fallback:
        label = CF.LATTICE_UNCERTIFIED
    d_gue, vrec = float(dist["GUE"]), dict(verdict_calibration="labels calibration")
    if verdict_cal is not None:
        if len(verdict_cal["v"]) != len(bins):
            raise RuntimeError("the verdict calibration is not on the read's bins")
        d_gue = float(verdict.distances_d16(bins, Sb, {"GUE": dict(v=np.asarray(verdict_cal["v"]))})["GUE"])
        vrec = dict(verdict_calibration="own (verdict per-unit)", d_GUE_labels_calibration=float(dist["GUE"]),
                    verdict_source=verdict_cal.get("source_job"))
    out.update(d_GUE=d_gue, label=label, accepted=acc, **vrec)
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


def unit_record(session_id, unit_id, trials, labels, load_rec=None):
    """The cheap per-unit arms: A0b, A1, A1r and the secondary controls (A2 is a separate record: Amendment 1 holds it
    until Will confirms its cost)."""
    rec = dict(session_id=int(session_id), unit_id=int(unit_id), load=load_rec or {})
    rec["A0b"] = arm_a0b(trials)
    rec["A1"], rec["A1r"] = arm_a1(trials, labels)
    rec["secondary"] = dict(cv2=cv2(trials), rate_var=rate_var(trials, labels))
    return rec


def unit_record_a2(session_id, unit_id, trials, labels, n_min, d30_fallback, n_cal=None, n_val=None,
                   calibrate_fn=calibrate, f_lo_cal=None, verdict_cal=None):
    try:
        return arm_a2(trials, labels, session_id, unit_id, n_min, d30_fallback, n_cal, n_val, calibrate_fn, f_lo_cal,
                      verdict_cal)
    except EngineRefusal as e:                      # counted, never substituted
        return dict(refused=str(e), readable=False, valid=None, d_GUE=float("nan"), label="REFUSED",
                    lattice="NOT_EVALUATED", lattice_fired=None)

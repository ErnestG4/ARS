"""A2 shared calibration (reread/H1_RULE.md Amendment 3): unit structures, the 4 strata per session, medoids and the
validation subset. Deterministic. The pipeline reads no data itself: `unit_structure` is fed the trials that
data.presentation_trials produced.

Amendment 3 says: "per session, event-count halves x modulation-depth halves, so 4 strata. The halves split at the
session median of qualifying events and at the median modulation depth (the unit's across-condition rate CV, as
Amendment 2) among the session's N_min-qualified units." Each stratum is calibrated once, on its medoid unit's segment
structure in the session's actual stimulus order. The validation subset is max(2, ceil(0.1 n_s)) qualified units per
session, drawn from the sorted unit ids with seed base 20261051.

Readings (BUILD_NOTES, "A2 shared calibration"):
  S1 the halves: high iff value > the session median (numpy median over the qualified units); low otherwise.
  S2 modulation depth = SD (ddof 0) / mean of the unit's per-(orientation, TF) condition mean rates (spikes / time).
     The blank is not an (orientation, TF) condition and is excluded.
  S3 medoid: the unit whose qualifying-event count is closest to the stratum median; ties go to the lowest unit id.
  S4 subset: rng([20261051, session]).choice(sorted qualified ids, k, replace=False), returned sorted. k is capped
     at n_s.
  S5 qualifying segments are in the session's stimulus order: presentations with >= 30 events, in presentation order,
     excluding conditions the PSTH unfold refused (the same trials A2 reads).
  S6 the calibration f_lo of a (sub)stratum is the MAX over its units of 5 / median segment span. Every unit of the
     stratum, and every per-unit calibration of a unit in it, is read and calibrated on the D16 bins of that f_lo,
     never below a unit's own floor and on bins common to the shared and per-unit radii.
"""
import math

import numpy as np

from reread.h1 import arms, config as CF


def unit_structure(session_id, unit_id, trials, labels):
    """The unit's A2 structure from its presentation trials. Returns a JSON-able dict."""
    segs, rec = arms.psth_by_condition(trials, labels, CF.N_SEG_MIN)
    refused = set(rec["conditions_refused"])
    counts = [int(len(ev)) for (ev, _), lab in zip(trials, labels) if len(ev) >= CF.N_SEG_MIN and lab not in refused]
    segs = [x for x in segs if x.size >= CF.N_SEG_MIN]
    if sorted(counts) != sorted(int(x.size) for x in segs):
        raise RuntimeError(f"unit {unit_id}: stimulus-order counts disagree with the unfold's segments")
    acc = {}
    for (ev, dur), lab in zip(trials, labels):
        if lab == "blank":
            continue
        n, t = acc.get(lab, (0, 0.0))
        acc[lab] = (n + len(ev), t + dur)
    rates = {k: n / t for k, (n, t) in sorted(acc.items())}
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in segs])) if segs else None
    return dict(session_id=int(session_id), unit_id=int(unit_id), n_qualifying=int(sum(counts)), counts=counts,
                cond_rates=rates, f_lo_unit=f_lo, conditions_refused=sorted(refused))


def modulation_depth(cond_rates):
    r = np.array(list(cond_rates.values()), float)
    return float(r.std() / r.mean()) if r.size and r.mean() > 0 else float("nan")


def qualified(units, n_min):
    return [u for u in units if u["n_qualifying"] >= n_min]


def medoid(members):
    med = float(np.median([u["n_qualifying"] for u in members]))
    return min(members, key=lambda u: (abs(u["n_qualifying"] - med), u["unit_id"]))


def stratum_f_lo(members):
    return float(max(u["f_lo_unit"] for u in members))


def assign(units, n_min):
    """{session: {stratum label: dict(members=[unit ids], medoid=unit id, f_lo=...)}} for the N_min-qualified units.
    Labels E{0,1}M{0,1}: E1 = qualifying events above the session median, M1 = modulation depth above the median."""
    out = {}
    q = qualified(units, n_min)
    for sid in sorted({u["session_id"] for u in q}):
        su = sorted([u for u in q if u["session_id"] == sid], key=lambda u: u["unit_id"])
        e_med = float(np.median([u["n_qualifying"] for u in su]))
        m = {u["unit_id"]: modulation_depth(u["cond_rates"]) for u in su}
        m_med = float(np.median(list(m.values())))
        strata = {}
        for u in su:
            lab = f"E{int(u['n_qualifying'] > e_med)}M{int(m[u['unit_id']] > m_med)}"
            strata.setdefault(lab, []).append(u)
        out[sid] = {lab: dict(members=[u["unit_id"] for u in mem], medoid=medoid(mem)["unit_id"], f_lo=stratum_f_lo(mem),
                              e_median=e_med, m_median=m_med)
                    for lab, mem in sorted(strata.items())}
    return out


def split_once(units_by_id, members):
    """Event-count halves of one stratum (at the stratum's median qualifying events; ties as S1). Returns
    {'lo': [...], 'hi': [...]} (a half may be empty)."""
    mem = [units_by_id[u] for u in members]
    med = float(np.median([u["n_qualifying"] for u in mem]))
    out = {"lo": [], "hi": []}
    for u in sorted(mem, key=lambda u: u["unit_id"]):
        out["hi" if u["n_qualifying"] > med else "lo"].append(u["unit_id"])
    return out


def subset_size(n_s):
    return min(n_s, max(2, math.ceil(0.1 * n_s)))


def draw_subset(unit_ids, session_id):
    ids = sorted(int(u) for u in unit_ids)
    k = subset_size(len(ids))
    g = np.random.default_rng([CF.SUBSET_SEED, int(session_id)])
    return sorted(int(x) for x in g.choice(ids, size=k, replace=False))


def subsets(units, n_min):
    q = qualified(units, n_min)
    return {sid: draw_subset([u["unit_id"] for u in q if u["session_id"] == sid], sid)
            for sid in sorted({u["session_id"] for u in q})}


# ------------------------------------------------------------------------------------- Amendment 4: band loss
BAND_LOSS_MAX = 2.0            # a unit "loses more than a factor of 2" when stratum f_lo / unit f_lo > 2
BAND_LOSS_FRACTION = 0.25      # split by floor once if MORE than a quarter of the units do


def band_loss(units, st):
    """Per unit: stratum f_lo / unit f_lo (the band lost to the shared calibration), per stratum, and the fraction of
    units with a ratio above 2."""
    by = {(u["session_id"], u["unit_id"]): u for u in units}
    per_unit, per_stratum = {}, {}
    for sid, ss in st.items():
        for lab, d in ss.items():
            r = [d["f_lo"] / by[(sid, u)]["f_lo_unit"] for u in d["members"]]
            for u, x in zip(d["members"], r):
                per_unit[f"{sid}:{u}"] = dict(stratum=lab, f_lo_unit=by[(sid, u)]["f_lo_unit"], f_lo_stratum=d["f_lo"],
                                              ratio=x)
            per_stratum[f"{sid}:{lab}"] = dict(f_lo=d["f_lo"], n=len(r), ratio_max=max(r), ratio_median=float(np.median(r)),
                                               n_ratio_gt2=int(sum(x > BAND_LOSS_MAX for x in r)))
    n = len(per_unit)
    k = sum(v["ratio"] > BAND_LOSS_MAX for v in per_unit.values())
    return dict(per_unit=per_unit, per_stratum=per_stratum, n_units=n, n_ratio_gt2=k, fraction_ratio_gt2=k / max(n, 1))


def split_by_floor(units, st):
    """Amendment 4: split once, by floor, every stratum holding a unit with ratio > 2, at the stratum median of unit
    floors (f0 = floor <= median, f1 = above). New medoids and f_lo per sub-stratum; empty halves dropped."""
    by = {(u["session_id"], u["unit_id"]): u for u in units}
    out = {}
    for sid, ss in st.items():
        out[sid] = {}
        for lab, d in ss.items():
            mem = [by[(sid, u)] for u in d["members"]]
            if not any(d["f_lo"] / u["f_lo_unit"] > BAND_LOSS_MAX for u in mem):
                out[sid][lab] = d
                continue
            med = float(np.median([u["f_lo_unit"] for u in mem]))
            for h, sel in (("f0", [u for u in mem if u["f_lo_unit"] <= med]), ("f1", [u for u in mem if u["f_lo_unit"] > med])):
                if sel:
                    out[sid][f"{lab}.{h}"] = dict(members=[u["unit_id"] for u in sel], medoid=medoid(sel)["unit_id"],
                                                  f_lo=stratum_f_lo(sel), e_median=d["e_median"], m_median=d["m_median"],
                                                  split_from=lab, floor_median=med)
    return out

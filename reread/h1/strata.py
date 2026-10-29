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

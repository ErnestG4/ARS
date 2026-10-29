"""A0b / A1 / A2 on synthetic trains with a synthetic presentation table (no real data)."""
import numpy as np
import pytest
from scipy import integrate, stats

import synth
from reread.h1 import arms, config as CF, data


@pytest.fixture(scope="module")
def pres():
    return synth.presentation_table()


def _trials(pres, sp):
    return data.presentation_trials(sp, pres)


# ------------------------------------------------------------------------------------------------ the surmise
def test_gue_surmise_cdf_is_the_integral_of_the_surmise():
    p = lambda s: 32 / np.pi ** 2 * s * s * np.exp(-4 * s * s / np.pi)  # noqa: E731
    for s in (0.1, 0.5, 1.0, 2.0, 3.5):
        assert arms.gue_surmise_cdf(s) == pytest.approx(integrate.quad(p, 0, s, epsabs=1e-14)[0], abs=1e-12)
    assert arms.gue_surmise_cdf(0.0) == 0.0 and arms.gue_surmise_cdf(20.0) == pytest.approx(1.0, abs=1e-15)
    mean = integrate.quad(lambda s: 1 - arms.gue_surmise_cdf(s), 0, np.inf)[0]
    assert mean == pytest.approx(1.0, abs=1e-10)


def test_ks_is_the_two_sided_statistic():
    x = np.random.default_rng(1).exponential(1.0, 500)
    assert arms.ks(x, arms.poisson_cdf) == pytest.approx(stats.kstest(x, "expon").statistic, abs=1e-14)
    assert arms.ks_legacy_form(x, arms.poisson_cdf) <= arms.ks(x, arms.poisson_cdf) + 1e-15


# --------------------------------------------------------------------------------------------- A0b and A1
def test_a0b_never_uses_a_stitch_spacing(pres):
    sp = synth.poisson_unit(pres, np.random.default_rng(5))
    tr, _, _ = _trials(pres, sp)
    n_sp = sum(max(0, len(ev) - 1) for ev, _ in tr)
    assert arms.arm_a0b(tr)["n_spacings"] == n_sp            # all of them (no stride), none across presentations


def test_a1_removes_a_planted_rate_modulation_that_a0b_does_not(pres):
    def ks_pair(sp):
        tr, lab, _ = _trials(pres, sp)
        s0 = np.concatenate(arms.within_spacings(tr))
        segs, _ = arms.psth_by_condition(tr, lab, CF.A1_N_SEG_MIN)
        s1 = np.concatenate([np.diff(x) for x in segs])
        return arms.ks(s0 / s0.mean(), arms.poisson_cdf), arms.ks(s1, arms.poisson_cdf), arms.arm_a0b(tr), \
            arms.arm_a1(tr, lab)[0]

    h0, h1, ha0b, ha1 = ks_pair(synth.poisson_unit(pres, np.random.default_rng(3), modulated=False))
    m0, m1, ma0b, ma1 = ks_pair(synth.poisson_unit(pres, np.random.default_rng(3), modulated=True))
    assert m0 - h0 > 0.15                     # A0b: the modulation reads as non-Poisson spacing shape
    assert abs(m1 - h1) < 0.03                # A1: removed by the leave-one-out PSTH unfold
    assert ma0b["ks_gue"] - ha0b["ks_gue"] > 0.1
    assert abs(ma1["ks_gue"] - ha1["ks_gue"]) < 0.04


def test_gue_like_train_reads_close_to_the_surmise_in_a0b_and_a1(pres):
    tr, lab, _ = _trials(pres, synth.gue_unit(pres, np.random.default_rng(3)))
    trp, labp, _ = _trials(pres, synth.poisson_unit(pres, np.random.default_rng(3)))
    assert arms.arm_a0b(tr)["ks_gue"] < 0.03 < 0.2 < arms.arm_a0b(trp)["ks_gue"]
    assert arms.arm_a1(tr, lab)[0]["ks_gue"] < 0.08 < 0.2 < arms.arm_a1(trp, labp)[0]["ks_gue"]


def test_a1r_is_the_literal_spacings_renormalised_to_unit_mean(pres):
    tr, lab, _ = _trials(pres, synth.gue_unit(pres, np.random.default_rng(3)))
    a1, a1r = arms.arm_a1(tr, lab)
    segs, _ = arms.psth_by_condition(tr, lab, CF.A1_N_SEG_MIN)
    s = np.concatenate([np.diff(x) for x in segs])
    assert a1["ks_gue"] == arms.ks(s) and a1r["ks_gue"] == arms.ks(s / s.mean()) and a1r["diagnostic"]
    assert a1r["renormalised_by"] == a1["mean_unfolded_spacing"] < 0.99
    assert a1r["ks_gue"] < a1["ks_gue"]                                  # the scale term removed


def test_psth_refusal_costs_only_its_condition(pres):
    sp = synth.poisson_unit(pres, np.random.default_rng(2))
    tr, lab, _ = _trials(pres, sp)
    victim = next(l for l in lab if l != "blank")
    idx = [i for i, l in enumerate(lab) if l == victim]
    tr = list(tr)
    for i in idx[1:]:
        tr[i] = (np.zeros(0), tr[i][1])        # empty leave-one-out pool for the one remaining trial
    _, rec = arms.psth_by_condition(tr, lab, CF.A1_N_SEG_MIN)
    assert list(rec["conditions_refused"]) == [victim]


def test_tie_policy_counts_duplicates(pres):
    sp = synth.poisson_unit(pres, np.random.default_rng(4))
    sp2 = np.sort(np.concatenate([sp, sp[100:110]]))
    _, _, rec = _trials(pres, sp2)
    assert rec["ties_dropped"] == 10


# ------------------------------------------------------------------------------------------------------- A2
def _passing_cal(counts, f_lo, s, u, n_cal, n_val):
    bins = arms.verdict.band_bins_d16(f_lo)
    cal = {k: dict(v=np.ones(len(bins)), radius=1e9, n=1) for k in CF.CAL_TEMPLATES}
    return bins, cal, {k: dict(passed=True, n=1) for k in CF.CAL_TEMPLATES}


def test_a2_underpowered_below_nmin(pres):
    sp = synth.poisson_unit(pres, np.random.default_rng(6), base=10.0)      # ~20 spikes per presentation
    tr, lab, _ = _trials(pres, sp)
    a2 = arms.arm_a2(tr, lab, 1, 1, n_min=4000, d30_fallback=False)
    assert a2["n_qualifying"] < 4000 and a2["label"] == "UNDERPOWERED"
    assert not a2["readable"] and np.isnan(a2["d_GUE"])
    assert a2["unfold"]["trials_dropped_short"] > 0                         # < 30 events dropped and counted
    assert a2["median_segment_span"] < 36 and a2["lattice"] == "NOT_EVALUATED" and a2["lattice_fired"] is None


@pytest.fixture(scope="module")
def long_unit():
    p = synth.presentation_table(n_rep=3, n_blank=4)
    return data.presentation_trials(synth.gue_unit(p, np.random.default_rng(3), per_pres=60), p)[:2]


def test_a2_validation_fails_closed_to_void(long_unit):
    tr, lab = long_unit
    a2 = arms.arm_a2(tr, lab, 7, 9, n_min=1000, d30_fallback=False, n_cal=6, n_val=10)
    # 10 validation replicates cannot reach a Wilson 99% lower bound of 0.975: the read is VOID, never a value
    assert a2["valid"] is False and a2["label"] == "VOID" and np.isnan(a2["d_GUE"])
    assert np.isfinite(a2["d_GUE_unvalidated"]) and all(not v["passed"] for v in a2["validation"].values())


def test_a2_reads_d_gue_when_powered_and_validated(long_unit, monkeypatch):
    tr, lab = long_unit
    monkeypatch.setattr(CF, "VAL_MIN_RATE", 0.0)
    monkeypatch.setattr(CF, "VAL_WILSON_LO", 0.0)
    a2 = arms.arm_a2(tr, lab, 7, 9, n_min=1000, d30_fallback=False, n_cal=6, n_val=4)
    assert a2["valid"] and a2["readable"] and np.isfinite(a2["d_GUE"]) and a2["n_qualifying"] >= 1000
    assert a2["d_GUE"] == a2["distances"]["GUE"] and a2["n_cal"] == {k: 6 for k in CF.CAL_TEMPLATES}
    assert a2["median_segment_span"] > 36 and a2["lattice"] == "computed" and a2["lattice_fired"] is False
    again = arms.arm_a2(tr, lab, 7, 9, n_min=1000, d30_fallback=False, n_cal=6, n_val=4)
    assert again["d_GUE"] == a2["d_GUE"]                                    # seeded calibration: deterministic
    other = arms.arm_a2(tr, lab, 7, 10, n_min=1000, d30_fallback=False, n_cal=6, n_val=4)
    assert other["radii"] != a2["radii"]                                    # per-unit seed words


def test_a2_inert_lattice_reads_not_evaluated_and_keeps_the_template_decision(long_unit, monkeypatch):
    tr, lab = long_unit
    monkeypatch.setattr(arms.verdict, "lattice_fires_segments", lambda segs, **k: (True, {"median": float("nan")}))
    a = arms.arm_a2(tr, lab, 1, 1, n_min=1000, d30_fallback=False, calibrate_fn=_passing_cal)
    assert a["lattice"] == "NOT_EVALUATED" and a["lattice_fired"] is None
    assert a["label"] == "AMBIGUOUS"            # the D16 template decision (every radius accepts), not LATTICE
    monkeypatch.setattr(arms.verdict, "lattice_fires_segments", lambda segs, **k: (True, {"median": 1.0}))
    b = arms.arm_a2(tr, lab, 1, 1, n_min=1000, d30_fallback=False, calibrate_fn=_passing_cal)
    assert b["lattice"] == "computed" and b["lattice_fired"] is True and b["label"] == "LATTICE"
    c = arms.arm_a2(tr, lab, 1, 1, n_min=1000, d30_fallback=True, calibrate_fn=_passing_cal)
    assert c["label"] == CF.LATTICE_UNCERTIFIED


def test_d23_check_for_the_a2_calibration():
    d = arms.d23_check()
    assert d["n_cal"] == 2000 and d["n_val"] == 4000 and d["pass"]
    assert d["p_three_templates"] == pytest.approx(d["p_one_template"] ** 3) and d["p_three_templates"] >= 0.95
    with pytest.raises(RuntimeError, match="D23"):
        arms.d23_check(n_cal=2000, n_val=200)                 # an underpowered validation set cannot pass


# ------------------------------------------------------------------------------------------------- secondary
def test_cv2_and_rate_var():
    reg = [(np.arange(20) * 0.1, 2.0)] * 3
    assert arms.cv2(reg) == pytest.approx(0.0, abs=1e-12)
    g = np.random.default_rng(0)
    poi = [(np.cumsum(g.exponential(0.01, 150)), 2.0) for _ in range(20)]
    assert arms.cv2(poi) == pytest.approx(1.0, abs=0.05)
    tr = [(np.zeros(4), 2.0), (np.zeros(8), 2.0), (np.zeros(2), 1.0)]
    assert arms.rate_var(tr, ["a", "a", "b"]) == pytest.approx(np.var([12 / 4.0, 2 / 1.0]))

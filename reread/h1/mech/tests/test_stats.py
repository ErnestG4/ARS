"""Statistic tests: F1/F2 on hand-built z vectors (edge cases included), gate rows, thresholds, f_p selection, the F4
read path against gates/g2_lock_d22.py's arm (ii), and lock_readout's UNVALIDATED fundamental."""
import inspect

import numpy as np
import pytest

from engine import contrast
from reread.h1.mech import config as CF, gen, stats as ST, tables as TB
import negatives as Ng
import power


# --------------------------------------------------------------------------------------------------------- F1
def test_f1_fires_needs_both_clauses():
    z = np.zeros((4, 30))
    z[0, :6] = [2, 2, 2, 2, 2, -1]           # B = 1.5, 5 positive -> fires at c = 1
    z[1, :6] = [4, 4, 2, -1, -1, 1]          # B = 1.5, 4 positive -> not broad
    z[2, :6] = [0.5] * 6                     # B = 0.5 < c
    z[3, :6] = [1.2] * 6                     # B = 1.2, 6 positive
    B, npos = ST.f1_stat(z)
    assert np.allclose(B, [1.5, 1.5, 0.5, 1.2]) and list(npos) == [5, 4, 6, 6]
    assert list(ST.f1_fires(B, npos, 1.0)) == [True, False, False, True]
    z[0, 6:] = 100                           # bins outside the low band are not read by F1
    assert ST.f1_stat(z)[0][0] == 1.5


def test_f1_unreadable_below_six_bins():
    with pytest.raises(ValueError, match="unreadable"):
        ST.f1_stat(np.zeros((1, 5)))


# --------------------------------------------------------------------------------------------------------- F2
def test_f2_offset_and_testable_range():
    assert ST.f2_offset(36) == 7 and ST.f2_offset(48) == 5 and ST.f2_offset(41.5) == 6
    assert ST.f2_offset(32) == 8                                   # 7.5 rounds half up
    assert ST.f2_testable(34, 7) == list(range(7, 27))
    assert ST.f2_testable(14, 7) == [] and ST.f2_testable(10, 7) == []


def test_f2_peak_statistic():
    z = np.zeros(30)
    z[15] = 3.0
    z[10] = 1.0                       # b - j for j = 5
    P, arg = ST.f2_stat(z, 5)
    assert arg[0] == 15 and P[0] == pytest.approx(2.0)            # min(3 - 1, 3 - 0)
    z2 = np.zeros(30)
    z2[2] = 9.0                       # a peak outside the testable range is not read
    P2, arg2 = ST.f2_stat(z2, 5)
    assert arg2[0] != 2 and P2[0] <= 0


def test_f2_empty_testable_is_unreadable_not_absent():
    assert ST.f2_stat(np.ones((3, 9)), 5) == (None, None)


def test_nearest_testable_tie_goes_lower():
    bins = [(round(0.2 + 0.05 * i, 10), round(0.25 + 0.05 * i, 10)) for i in range(36)]
    tb = list(range(6, 30))
    for t, want in ((0.8, 0.775), (1.1, 1.075), (1.4, 1.375)):
        b = ST.nearest_testable(bins, tb, t)
        assert ST.bin_centres(bins)[b] == pytest.approx(want)
    assert ST.nearest_testable(bins, [], 0.8) is None


# ------------------------------------------------------------------------------------------------------- gates
def test_gate_rule_is_k_le_57_of_4000():
    assert power.k_max(4000) == CF.K_MAX_4000 == 57
    assert ST.gate_row(57, 4000)["passed"] and not ST.gate_row(58, 4000)["passed"]
    assert ST.gate_row(0, 3)["outcome"] == "FAIL"                  # too few to bound the Wilson upper


def test_threshold_is_numpys_q995_and_handles_neg_inf():
    v = np.random.default_rng(1).normal(size=2000)
    assert ST.threshold(v) == float(np.quantile(v, 0.995))
    w = np.full(2000, -np.inf)
    assert ST.threshold(w) == -np.inf
    w[-30:] = np.arange(30.0)
    t = ST.threshold(w)
    assert np.isfinite(t)
    with pytest.raises(ValueError):
        ST.threshold([1.0, np.nan])


def test_size90():
    assert ST.size90([0.1, 0.2, 0.4, 0.8], [0.1, 0.5, 0.95, 1.0]) == 0.4
    assert ST.size90([0.1, 0.2], [0.1, 0.5]) is None


# ---------------------------------------------------------------------------------------------------------- F4
@pytest.fixture(scope="module")
def train_tab():
    tab = TB.load_table(754312389)
    cond = {lab: 3.0 + 2.0 * np.cos(np.deg2rad(o)) for lab, o in zip(tab.labels, tab.sc["ori"]) if lab != "blank"}
    t = gen.sched_train(tab, dict(cond_rates=cond, blank_rate=2.0, between_rate=1.5, gap_rates=gen.uniform_gap_rates(tab, 1.5)), np.random.default_rng([3, 1]))
    return t, tab


def test_f4_read_is_byte_identical_to_g2_lock_d22_arm_ii(train_tab):
    t, tab = train_tab
    import g2_lock_d22 as G
    src = inspect.getsource(G.task)
    assert ('contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=FMAX, rate=Ng.lam_loo_grid(sc, t, FMAX),'
            in src) and "protocol_lines=lines" in src and G.FMAX == CF.F_MAX
    sc = tab.sc
    lines = Ng.named_lines_d20(sc, G.FMAX)                         # G.ctx's lines, on this session
    ref = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=G.FMAX, rate=Ng.lam_loo_grid(sc, t, G.FMAX),
                                    protocol_lines=lines)
    got = ST.profile_loo(t, tab, model="m2")          # pre-M4 lambda: byte-identical to the sealed arm (ii)
    assert np.asarray(tab.lines).tobytes() == np.asarray(lines).tobytes()
    assert repr(ref) == repr(got)
    assert repr(ST.profile_loo(t, tab)) != repr(ref)  # Correction M4 changes the gap part of lambda (the red path)
    assert ref["n_testable"] > 0
    assert np.array([r["C_h"] for r in ref["rows"]]).tobytes() == np.array([r["C_h"] for r in got["rows"]]).tobytes()
    row = ST.f4_row(got)
    assert row[0] == ref["max_Ch"] and row[1] == ref["n_testable"]


def test_lock_readout_passthrough_fundamental_unvalidated():
    cp = dict(rows=[dict(frac="1/2", C_h=3.0, all_harmonics_positive=True),
                    dict(frac="1/1", C_h=2.5, all_harmonics_positive=True),
                    dict(frac="1/3", C_h=4.0, all_harmonics_positive=False),
                    dict(frac="2/5", C_h=0.1, all_harmonics_positive=True)], testable=["1/2", "1/1", "1/3", "2/5"],
              unreadable=[("3/7", "fewer than M_MIN controls")], max_Ch=4.0, n_testable=4)
    lr = contrast.lock_readout(cp, 1.0)
    assert lr["fundamental_status"].startswith("UNVALIDATED")
    assert lr["families"] == [dict(fundamental="1/2", members=["1/2", "1/1"])]
    assert lr["unreadable"] == cp["unreadable"]
    row = ST.f4_row(dict(cp, rows=cp["rows"]), (1, 2))
    assert row[2] == 3.0 and row[3] == 3.0 and row[4] == 1.0       # m_lock, m_f0, f0 testable
    assert (row[2] > 1.0) == lr["locked"] and (row[3] > 1.0) == ST.families_detect(lr, (1, 2))
    assert ST.f4_row(cp, (1, 3))[3] == 2.5          # 1/3's own row has a negative harmonic; 1/1 = 3 x 1/3 counts
    assert ST.f4_row(cp, (3, 7))[3] == -np.inf and ST.f4_row(cp, (3, 7))[4] == 0.0

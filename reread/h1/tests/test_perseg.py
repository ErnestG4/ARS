"""Per-segment template construction (reread/h1/perseg.py) and the equivalence check's criteria, synthetic only."""
import numpy as np
import pytest

import nmin
from engine.sf import EngineRefusal
from reread.h1 import a2_equivalence as EQ, perseg


@pytest.mark.parametrize("kind", ["Poisson", "GOE", "GUE"])
def test_same_interface_as_nmin_seg_template(kind):
    counts = [35, 31, 60, 44]
    a = perseg.seg_template_perseg(kind, counts, np.random.default_rng(1))
    b = nmin.seg_template(kind, counts, np.random.default_rng(1))
    assert [x.size for x in a] == [x.size for x in b] == counts
    if kind == "Poisson":                                   # Poisson segments are exactly nmin's
        assert all(x.tobytes() == y.tobytes() for x, y in zip(a, b))
    else:
        assert all(x[0] == 0.0 and np.all(np.diff(x) > 0) for x in a)
    again = perseg.seg_template_perseg(kind, counts, np.random.default_rng(1))
    assert all(x.tobytes() == y.tobytes() for x, y in zip(a, again))


def test_bulk_segments_have_unit_mean_spacing_and_gue_repulsion():
    segs = perseg.seg_template_perseg("GUE", [35] * 400, np.random.default_rng(2))
    s = np.concatenate([np.diff(x) for x in segs])
    assert s.mean() == pytest.approx(1.0, abs=0.01)
    from reread.h1.arms import gue_surmise_cdf, ks
    assert ks(s / s.mean(), gue_surmise_cdf) < 0.03
    assert perseg.matrix_size(35) == 210 and perseg.matrix_size(20) == 200


def test_refusals_are_redrawn_and_counted(monkeypatch):
    real = perseg.unfold.semicircle_unfold
    calls = {"n": 0}

    def flaky(ev, radius, bulk=0.8):
        calls["n"] += 1
        if calls["n"] % 3 == 1:
            raise EngineRefusal("planted")
        return real(ev, radius, bulk)

    monkeypatch.setattr(perseg.unfold, "semicircle_unfold", flaky)
    rec = {}
    segs = perseg.seg_template_perseg("GOE", [35] * 5, np.random.default_rng(3), rec)
    assert len(segs) == 5 and rec["redraws"] == 3            # calls 1, 4, 7 refused
    monkeypatch.setattr(perseg.unfold, "semicircle_unfold", lambda *a, **k: (_ for _ in ()).throw(EngineRefusal("x")))
    with pytest.raises(EngineRefusal, match="consecutive"):
        perseg.seg_template_perseg("GUE", [35], np.random.default_rng(3))


def test_edge_witness_is_built_from_the_edge_of_small_matrices():
    segs = perseg.seg_template_edge_witness("GUE", [35] * 3, np.random.default_rng(4))
    assert [x.size for x in segs] == [35] * 3 and all(x[0] == 0.0 for x in segs)


def test_criterion_a_detects_a_planted_shift_and_not_identity():
    g = np.random.default_rng(5)
    E = g.lognormal(0, 0.016, (400, 37))
    P = g.lognormal(0, 0.016, (400, 37))
    assert EQ.criterion_a(E, P)[0]["passed"]
    P2 = P.copy()
    P2[:, 10] *= 1.02                                       # a 2% shift in one bin
    assert not EQ.criterion_a(E, P2)[0]["passed"]
    assert EQ.z_star(37) == pytest.approx(3.9847, abs=1e-4)                # 99% over 37 bins x 4 cells
    assert EQ.z_star(37, n_cells=1) == pytest.approx(3.6422, abs=1e-4)


def test_criteria_bc_on_identical_and_on_shifted_distance_laws():
    g = np.random.default_rng(6)
    bins = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(10)]
    from engine import verdict
    T = verdict.template_bins(bins)["GUE"]
    E, P, V = (T * g.lognormal(0, 0.02, (300, 10)) for _ in range(3))
    b, c, _ = EQ.criterion_bc(E, P, V, bins, "GUE", "t", B=200)
    assert b["passed"] and c["passed"] and b["p_min"] == 0.001 and c["se_mult"] == 3.0
    b, c, _ = EQ.criterion_bc(E, T * g.lognormal(0, 0.04, (300, 10)), V, bins, "GUE", "t", B=200)
    assert not b["passed"]                    # (c) is weak at 3 SE: the q99 of 300 heavy-tailed distances is noisy
    b, c, _ = EQ.criterion_bc(E, T * g.lognormal(0, 0.10, (300, 10)), V, bins, "GUE", "t", B=200)
    assert not b["passed"] and not c["passed"]


def test_variances_come_from_the_third_set():
    g = np.random.default_rng(7)
    bins = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(6)]
    from engine import verdict
    T = verdict.template_bins(bins)["GUE"]
    E, P = (T * g.lognormal(0, 0.02, (200, 6)) for _ in range(2))
    V1, V2 = T * g.lognormal(0, 0.02, (200, 6)), T * g.lognormal(0, 0.05, (200, 6))
    q1 = EQ.criterion_bc(E, P, V1, bins, "GUE", "t", B=50)[1]["q99_exact"]
    q2 = EQ.criterion_bc(E, P, V2, bins, "GUE", "t", B=50)[1]["q99_exact"]
    assert q2 < q1                                          # larger V variances -> smaller standardized distances


def test_detectable_shift():
    d = EQ.detectable_shift(np.full(37, 0.001), EQ.z_star(37))
    assert d["single_bin_median"] == pytest.approx((EQ.z_star(37) + 0.8416) * 0.001, rel=1e-3)
    assert d["uniform_all_bins"] < d["single_bin_median"]

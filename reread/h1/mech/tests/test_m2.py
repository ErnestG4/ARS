"""Correction M2 (H1_MECH_RULE): the empty-pool lambda_LOO variant equals the sealed gates/negatives.lam_loo_grid byte
for byte whenever no condition pool is empty, and gives a zero rate (instead of refusing) where one is."""
import numpy as np
import pytest

from reread.h1.mech import gen, stats as ST, tables as TB
import negatives as Ng  # noqa: E402


@pytest.fixture(scope="module")
def tab():
    return TB.load_table(754312389)


def test_m2_equals_sealed_when_no_pool_is_empty(tab):
    cond = {lab: 3.0 + 2.0 * np.cos(np.deg2rad(o)) for lab, o in zip(tab.labels, tab.sc["ori"]) if lab != "blank"}
    t = gen.sched_train(tab, dict(cond_rates=cond, blank_rate=2.0, between_rate=1.5, gap_rates=gen.uniform_gap_rates(tab, 1.5)), np.random.default_rng([3, 1]))
    g0, l0 = Ng.lam_loo_grid(tab.sc, t, 2.0)
    g1, l1, n_empty = ST.lam_loo_grid_m2(tab.sc, t, 2.0)
    assert n_empty == 0
    assert g0.tobytes() == g1.tobytes() and l0.tobytes() == l1.tobytes()


def test_m2_zero_rate_where_the_sealed_function_refuses(tab):
    labs = sorted({lab for lab in tab.labels if lab != "blank"})
    dead = labs[0]
    cond = {lab: (0.0 if lab == dead else 6.0) for lab in labs}
    t = gen.sched_train(tab, dict(cond_rates=cond, blank_rate=0.0, between_rate=1.5, gap_rates=gen.uniform_gap_rates(tab, 1.5)), np.random.default_rng([3, 2]))
    with pytest.raises(ValueError, match="no other presentation"):
        Ng.lam_loo_grid(tab.sc, t, 2.0)                             # the red path: the sealed function refuses
    g, lam, n_empty = ST.lam_loo_grid_m2(tab.sc, t, 2.0)
    zero_pres = [i for i, lab in enumerate(tab.labels) if lab in (dead, "blank")]
    assert n_empty == len(zero_pres) > 0
    for i in zero_pres:
        m = (g >= tab.sc["start"][i]) & (g < tab.sc["stop"][i])
        assert np.all(lam[m] == 0.0)
    live = [i for i, lab in enumerate(tab.labels) if lab not in (dead, "blank")]
    m = (g >= tab.sc["start"][live[0]]) & (g < tab.sc["stop"][live[0]])
    assert np.all(lam[m] > 0.0)
    cp = ST.profile_loo(t, tab)                                     # the F4 read now completes on this train
    assert cp["n_testable"] > 0

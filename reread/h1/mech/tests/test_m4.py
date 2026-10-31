"""Correction M4 (H1_MECH_RULE): the gap model, lambda_LOO under it, its generator, and F1/F2's gap immunity."""
import numpy as np
import pytest

from reread.h1.mech import blocks as BK, gaps as GP, gen, stats as ST, tables as TB
import negatives as Ng  # noqa: E402

SID = 754312389


@pytest.fixture(scope="module")
def tab():
    return TB.load_table(SID)


@pytest.fixture(scope="module")
def gm():
    return GP.gap_model(SID)


def cond_of(tab):
    return {lab: 3.0 + 2.0 * np.cos(np.deg2rad(o)) for lab, o in zip(tab.labels, tab.sc["ori"]) if lab != "blank"}


def rates_of(gm, base, mult=None):
    keys = sorted({GP.rate_key(s, k) for k, s in enumerate(gm.segments)})
    return {k: base * (mult(k) if mult else 1.0) for k in keys}


def test_partition_covers_the_gaps_exactly(tab, gm):
    assert abs(sum(b - a for a, b in tab.gaps) - sum(s["b"] - s["a"] for s in gm.segments)) < 1e-6
    assert gm.dg_blocks() == ["2.0", "5.0", "7.0"]
    assert {m: n for m, n in gm.record()["movies"].items()} == {"natural_movie_one": 10, "natural_movie_three": 10}
    assert all(gm.t0 <= s["a"] < s["b"] <= gm.t1 for s in gm.segments)     # nothing outside the epoch


def test_m4_without_a_gap_model_is_the_sealed_function(tab):
    t = gen.sched_train(tab, dict(cond_rates=cond_of(tab), blank_rate=2.0,
                                  gap_rates=rates_of(GP.gap_model(SID), 1.5)), np.random.default_rng([4, 1]))
    g0, l0 = Ng.lam_loo_grid(tab.sc, t, 2.0)
    g1, l1, n_empty, rec = ST.lam_loo_grid_m4(tab.sc, t, 2.0, None)
    assert n_empty == 0 and rec["gap_model"] is None
    assert g0.tobytes() == g1.tobytes() and l0.tobytes() == l1.tobytes()


def test_m4_inside_presentations_is_sealed_and_outside_follows_the_segments(tab, gm):
    mult = lambda k: {"dg_isi:2.0": 1.0, "dg_isi:5.0": 0.5, "dg_isi:7.0": 2.0}.get(k, 2.0 if k.startswith("const") else 0.5)  # noqa: E731
    t = gen.table_train_m4(tab, cond_of(tab), 2.0, rates_of(gm, 4.0, mult), 0.5, np.random.default_rng([4, 2]))
    g0, l0 = Ng.lam_loo_grid(tab.sc, t, 2.0)
    g1, l1, _, rec = ST.lam_loo_grid_m4(tab.sc, t, 2.0, gm)
    ins = ST._inside(tab.sc, g1)
    assert g0.tobytes() == g1.tobytes()
    assert l0[ins].tobytes() == l1[ins].tobytes()
    seg = GP.segment_index(gm, g1)
    cnt = GP.counts(gm, t)
    for k, s in enumerate(gm.segments):
        if s["kind"] == "movie":
            continue
        n, sec = cnt[GP.rate_key(s, k)]
        assert np.all(l1[seg == k] == n / sec)
    assert rec["n_grid_outside_segments"] <= 2


def test_movie_psth_tracks_a_movie_locked_profile(tab, gm):
    from reread.h1.mech import witness_m4 as W
    rng = np.random.default_rng([4, 3])
    prof = {}
    for name, (w, dt, d) in W.profiles(gm).items():                 # the witness's profile, smoothed to 0.5 s
        k = np.exp(-0.5 * (np.arange(-300, 301) * dt / 0.5) ** 2)
        x = np.convolve(np.pad(w, 300, mode="wrap"), k / k.sum(), "valid")
        prof[name] = (x / np.abs(x).max(), dt, d)
    t = gen.table_train_m4(tab, cond_of(tab), 2.0, rates_of(gm, 20.0), 0.5, rng, movie_profile=prof)
    g1, l1, _, _ = ST.lam_loo_grid_m4(tab.sc, t, 2.0, gm)
    seg = GP.segment_index(gm, g1)
    for k, s in enumerate(gm.segments):
        if s["kind"] == "movie" and s["movie"] == "natural_movie_three" and s["repeat"] == 2:
            m = seg == k
            w, dt_, _ = prof[s["movie"]]
            truth = 20.0 * (1 + w[np.clip(((g1[m] - s["rel0"]) / dt_).astype(int), 0, w.size - 1)])
            assert np.corrcoef(truth, l1[m])[0, 1] > 0.8


def test_m4b_excises_movie_repeats(tab, gm):
    t = gen.table_train_m4(tab, cond_of(tab), 2.0, rates_of(gm, 5.0), 0.5, np.random.default_rng([4, 5]))
    tt, (g1, l1), _, rec = ST.m4_read_inputs(tab, t, "m4b")
    seg_t = GP.segment_index(gm, tt)
    assert not any(gm.segments[i]["kind"] == "movie" for i in seg_t if i >= 0)
    assert rec["events_excised"] > 0
    seg_g = GP.segment_index(gm, g1)
    mv = np.array([gm.segments[i]["kind"] == "movie" if i >= 0 else False for i in seg_g])
    assert np.all(l1[mv] == 0.0) and np.all(l1[~mv & (seg_g >= 0)] > 0)


def test_m4_generator_draws_presentations_as_table_train(tab, gm):
    gr = rates_of(gm, 1.5)
    a = gen.table_train(tab, cond_of(tab), 2.0, 1.5, 0.5, np.random.default_rng([4, 4]))
    b = gen.table_train_m4(tab, cond_of(tab), 2.0, gr, 0.5, np.random.default_rng([4, 4]))
    ins_a = a[ST._inside(tab.sc, a)]
    ins_b = b[ST._inside(tab.sc, b)]
    assert ins_a.tobytes() == ins_b.tobytes()


def test_f4_trains_refuse_rates_without_gap_rates(tab):
    with pytest.raises(ValueError, match="gap_rates"):
        gen.sched_train(tab, dict(cond_rates=cond_of(tab), blank_rate=2.0, between_rate=1.5), np.random.default_rng(1))


@pytest.mark.parametrize("k", ["U", "G"])
def test_f12_reads_are_gap_independent(tab, k):
    """F1/F2 read only in-presentation spikes: changing the gap rate leaves every F1/F2 replicate's bytes unchanged.
    The red path: the presentation rate does change them."""
    from reread.h1.mech import structures as SS
    a2 = SS.load_a2()
    s = [x for x in SS.f12_structures(a2) if x["session_id"] == SID][0]
    base = dict(feature="F12", counts=s["counts"], f_lo=s["f_lo"], n_bins=s["n_bins"], gen=k, m=0.5, session_id=SID,
                idx=0, tag="H1.MECH.TEST", base=1, job_id="t", first_n=None)
    rt = dict(cond_rates=cond_of(tab), blank_rate=2.0, between_rate=1.5)
    r0 = BK.f12_rep(dict(base, rates=rt), 0)
    r1 = BK.f12_rep(dict(base, rates=dict(rt, between_rate=6.0)), 0)
    assert r0[0].tobytes() == r1[0].tobytes() and r0[1].tobytes() == r1[1].tobytes()
    r2 = BK.f12_rep(dict(base, rates=dict(rt, cond_rates={c: 2 * v for c, v in rt["cond_rates"].items()})), 0)
    assert r0[1].tobytes() != r2[1].tobytes()

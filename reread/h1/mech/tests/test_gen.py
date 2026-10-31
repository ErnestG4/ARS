"""Known-answer tests for every generator (reread/H1_MECH_RULE.md §1-§3). Synthetic only; the session tables are
timing data (inputs/stimulus/allen/...), never spikes."""
import numpy as np
import pytest

from engine import sf
from reread.h1.mech import config as CF, gen, tables as TB
import nmin

SID = 754312389


def rng(*w):
    return np.random.default_rng([20261099, *w])


@pytest.fixture(scope="module")
def tab():
    return TB.load_table(SID)


# ---------------------------------------------------------------------------------------------- unfolded
def test_poisson_segments_are_nmin_and_counts_exact():
    counts = [30, 41, 57, 33]
    a = gen.poisson_segments(counts, rng(1))
    b = nmin.seg_template("Poisson", counts, rng(1))
    assert [x.size for x in a] == counts
    assert all(x.tobytes() == y.tobytes() for x, y in zip(a, b))


def test_thinning_restores_counts_exactly():
    g = rng(2)
    for c in (30, 47, 120):
        for eps in CF.F1_EPS:
            x = gen.cluster_segment(c, g, eps)
            assert x.size == c and np.all(np.diff(x) > 0)
        for d in CF.F2_DEPTHS:
            x = gen.sinusoid_segment(c, g, d, 1.1)
            assert x.size == c and np.all(np.diff(x) > 0) and x.min() >= 0 and x.max() < c
    x = np.sort(g.uniform(0, 10, 50))
    assert gen.thin_to(x, 20, g).size == 20
    with pytest.raises(ValueError):
        gen.thin_to(x, 51, g)


def _mean_binned(segs_fn, n_rep, f_lo=0.2):
    rows = [nmin.seg_binned(segs_fn(r), f_lo)[1] for r in range(n_rep)]
    return np.mean(rows, axis=0)


def test_planted_clustering_raises_low_f_S():
    counts = [60] * 40
    S0 = _mean_binned(lambda r: gen.poisson_segments(counts, rng(3, r)), 12)
    S1 = _mean_binned(lambda r: gen.cluster_segments(counts, rng(4, r), 0.4), 12)
    low = slice(0, CF.LOW_BAND_BINS)
    assert S1[low].mean() > 1.3 * S0[low].mean()
    assert abs(S0[low].mean() - 1.0) < 0.1                 # Poisson's S is flat at 1


def test_planted_sinusoid_peaks_at_f_p():
    counts = [80] * 40
    f_lo, f_p = 0.2, 1.125
    bins = [0.5 * (a + b) for a, b in nmin.seg_binned(gen.poisson_segments(counts, rng(5)), f_lo)[0]]
    S = _mean_binned(lambda r: gen.sinusoid_segments(counts, rng(6, r), 0.8, f_p), 10, f_lo)
    b = int(np.argmin(np.abs(np.array(bins) - f_p)))
    assert int(np.argmax(S)) in (b - 1, b, b + 1)
    assert S[b] > 3 * np.median(S)


def test_gamma_renewal_low_f_S_trends_to_cv2():
    """Gamma(k) renewal with dead time d (gates/negatives.gamma_renewal): CV² = (1 − d)² / k, and S(f → 0) = CV²."""
    f = np.linspace(0.01, 0.04, 7)
    got = {}
    for k in CF.R_SHAPES:
        x = gen.renewal_segments([20000], rng(7, k), k)[0]
        got[k] = float(np.mean(sf.structure_factor(x, f, K=5)))
        assert abs(got[k] - (1 - CF.DEAD_TIME) ** 2 / k) < 0.3 * (1 - CF.DEAD_TIME) ** 2 / k
    assert got[4] < got[2] < 1.0


# ---------------------------------------------------------------------------------------------- physical
def _rates(tab, base=12.0, a=0.6):
    cond = {lab: base * (1 + a * np.cos(np.deg2rad(o))) for lab, o in zip(tab.labels, tab.sc["ori"]) if lab != "blank"}
    return dict(cond_rates=cond, blank_rate=4.0, between_rate=3.0, span_rate=5.0, gap_rates=gen.uniform_gap_rates(tab, 3.0))


def _counts(tab, t):
    sc = tab.sc
    pres = np.array([np.sum((t >= s) & (t < e)) for s, e in zip(sc["start"], sc["stop"])])
    gaps = np.array([np.sum((t >= a) & (t < b)) for a, b in tab.gaps])
    return pres, gaps


def test_schedule_locked_train_matches_rate_integral(tab):
    rt = _rates(tab)
    exp_p, exp_g = gen.table_rate_integral(tab, rt["cond_rates"], rt["blank_rate"], rt["between_rate"], CF.SCHED_DEPTH)
    R = 12
    P = np.zeros_like(exp_p)
    Gc = np.zeros_like(exp_g)
    for r in range(R):
        t = gen.sched_train(tab, rt, rng(8, r))
        assert t[0] >= tab.sc["t0"] and t[-1] <= tab.sc["t1"]
        p, gg = _counts(tab, t)
        P += p
        Gc += gg
    P /= R
    Gc /= R
    # totals within 4 SE (Poisson: var = mean)
    for got, exp in ((P.sum(), exp_p.sum()), (Gc.sum(), exp_g.sum())):
        assert abs(got - exp) < 4 * np.sqrt(exp / R)
    # per condition (pooled over its presentations), within 4 SE
    labs = np.array(tab.labels)
    for lab in sorted(set(tab.labels))[:12]:
        m = labs == lab
        assert abs(P[m].sum() - exp_p[m].sum()) < 4 * np.sqrt(exp_p[m].sum() / R) + 1e-9
    # the TF modulation: in-presentation phase histogram of TF = 1 Hz presentations follows 1 + 0.5 cos
    t = np.concatenate([gen.sched_train(tab, rt, rng(9, r)) for r in range(6)])
    ph = []
    for s, e, tf, lab in zip(tab.sc["start"], tab.sc["stop"], tab.sc["tf"], tab.labels):
        if lab != "blank" and tf == 1.0:
            u = t[(t >= s) & (t < e)] - s
            ph.append(((u * tf) % 1.0)[u < 2.0])
    ph = np.concatenate(ph)
    c = np.mean(np.cos(2 * np.pi * ph))
    assert abs(c - 0.25) < 0.05                           # E cos = (m/2) / 1 for density 1 + m cos


def test_gains_mean_one_cv_03():
    x = gen.gains(200000, rng(10))
    assert abs(x.mean() - 1) < 0.005 and abs(x.std() / x.mean() - CF.G_CV) < 0.005


def test_span_families_and_plant(tab):
    g = rng(11)
    t = gen.span_poisson(tab, 5.0, g)
    assert t.size == int(round(5.0 * tab.span)) and t[0] >= tab.sc["t0"]
    t2 = gen.span_gamma(tab, 5.0, g, 4)
    assert t2.size == t.size
    s = np.diff(t2)
    assert abs(s.std() ** 2 / s.mean() ** 2 - 0.81 / 4) < 0.02
    t3 = gen.plant_lock(gen.sched_train(tab, _rates(tab), g), tab, g, (1, 2), 0.2)
    assert np.all(np.diff(t3) > 0)

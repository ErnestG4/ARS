"""Synthetic inputs for the H1 tests: a presentation table shaped like Allen drifting gratings (8 orientations x TFs
plus blanks, 2 s windows, 1 s gaps) and unit spike trains. Nothing here touches real data."""
import numpy as np
import pandas as pd

from engine import refs, unfold


def presentation_table(n_rep=10, tfs=(2.0, 8.0), n_blank=10, dur=2.0, gap=1.0, seed=0):
    g = np.random.default_rng([seed, 1])
    conds = [(o, tf) for o in np.arange(8) * 45.0 for tf in tfs] * n_rep + [(np.nan, np.nan)] * n_blank
    order = g.permutation(len(conds))
    rows, t = [], 10.0
    for i in order:
        o, tf = conds[i]
        rows.append(dict(start_time=t, stop_time=t + dur, orientation=o, temporal_frequency=tf))
        t += dur + gap
    df = pd.DataFrame(rows)
    from reread.h1.data import condition_labels
    df["condition"] = condition_labels(df)
    return df


def _thin(g, t0, t1, rate_fn, lam_max):
    m = g.poisson(lam_max * (t1 - t0))
    c = np.sort(g.uniform(t0, t1, m))
    return c[g.uniform(0, 1, m) < rate_fn(c) / lam_max]


def poisson_unit(pres, g, base=20.0, modulated=False, pref=0.0, background=2.0):
    """Inhomogeneous Poisson spikes. modulated=True plants a rate modulation: orientation tuning (2..base*3 Hz) and
    an onset transient (x 4 decaying over 0.15 s) inside every presentation; False: constant `base` in windows."""
    spikes = [_thin(g, 0.0, float(pres["stop_time"].max()) + 5, lambda t: np.full(t.shape, background), background)]
    for s0, s1, o in zip(pres["start_time"], pres["stop_time"], pres["orientation"]):
        if modulated:
            r0 = 2.0 if np.isnan(o) else 2.0 + 3 * base * np.exp(2.0 * (np.cos(2 * np.deg2rad(o - pref)) - 1))
            fn = (lambda r0, s0: lambda t: r0 * (1 + 3.0 * np.exp(-(t - s0) / 0.15)))(r0, s0)
            ev = _thin(g, s0, s1, fn, r0 * 4.0)
        else:
            ev = _thin(g, s0, s1, lambda t: np.full(t.shape, base), base)
        spikes.append(ev)
    sp = np.sort(np.concatenate(spikes))
    return sp


def gue_unit(pres, g, per_pres=40):
    """GUE-like: each presentation holds `per_pres` consecutive semicircle-unfolded GUE levels (one large matrix, as
    gates/nmin.seg_template cuts its GUE segments), mapped onto [start, stop) at constant density."""
    n = len(pres) * (per_pres + 1)
    ev, R = refs.beta_hermite(int(n / 0.8) + 20, 2, g)
    x = unfold.semicircle_unfold(np.sort(ev), R).x
    out = []
    for i, (s0, s1) in enumerate(zip(pres["start_time"], pres["stop_time"])):
        blk = x[i * (per_pres + 1):(i + 1) * (per_pres + 1)]
        u = (blk[1:] - blk[0]) / (blk[-1] - blk[0] + 1.0)
        out.append(s0 + u * (s1 - s0) * 0.999)
    return np.sort(np.concatenate(out))

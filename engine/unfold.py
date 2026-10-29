"""Unfolding (ENGINE_V2_SPEC.md §3). Every result carries its Unfolding tag and its drop counts.

Local unfold: Gaussian kernel in EVENT-INDEX units (sigma_u events) over the spacings; x_k = sum_{j<k} s_j / m_j.
It is a high-pass: nothing below f_min = sqrt(ln 200 / (2 pi^2)) / sigma_u is read.
PSTH unfold: leave-one-trial-out external rate, kernel width = the time containing k_p pooled events; the
coordinate is built within each trial and never across trials.
"""
from dataclasses import dataclass, field

import numpy as np

from .sf import EngineRefusal, _check_events


@dataclass(frozen=True)
class Unfolding:
    method: str
    params: tuple
    estimator: str

    def key(self):
        return (self.method, self.params, self.estimator)


@dataclass
class Unfolded:
    x: np.ndarray                 # unfolded positions (mean-spacing units)
    tag: Unfolding
    f_min: float                  # read floor (cycles per mean spacing)
    drops: dict = field(default_factory=dict)


def f_min_local(sigma_u):
    return float(np.sqrt(np.log(200.0) / (2 * np.pi ** 2)) / sigma_u)


def local_unfold(t, sigma_u=50):
    """Gaussian-kernel (index units) local unfold. The first and last 2*sigma_u spacings are dropped and counted."""
    t = _check_events(t)
    s = np.diff(t)
    n = s.size
    edge = int(np.ceil(2 * sigma_u))
    if n <= 2 * edge + 10:
        raise EngineRefusal(f"{n} spacings is too short for sigma_u={sigma_u} (needs > {2 * edge + 10})")
    half = int(np.ceil(5 * sigma_u))
    k = np.arange(-half, half + 1)
    g = np.exp(-0.5 * (k / sigma_u) ** 2)
    num = np.convolve(s, g, mode="same")
    den = np.convolve(np.ones(n), g, mode="same")         # truncated and renormalised at the ends
    m = num / den
    keep = slice(edge, n - edge)
    u = s[keep] / m[keep]
    x = np.concatenate([[0.0], np.cumsum(u)])
    tag = Unfolding("local_gaussian_index", (("sigma_u", float(sigma_u)),), "kernel mean of spacings")
    return Unfolded(x=x, tag=tag, f_min=f_min_local(sigma_u),
                    drops={"edge_spacings": 2 * edge, "spacings_in": n})


def semicircle_unfold(ev, radius, bulk=0.8):
    """Semicircle-CDF unfold of a GUE/GOE spectrum with known radius; keep the central `bulk` fraction by index."""
    ev = np.sort(np.asarray(ev, dtype=np.float64))
    if np.any(np.abs(ev) > radius * 1.05):
        raise EngineRefusal("eigenvalue beyond 1.05 x the stated semicircle radius: generator normalisation is wrong")
    xx = np.clip(ev / radius, -1, 1)
    cdf = 0.5 + (xx * np.sqrt(1 - xx * xx) + np.arcsin(xx)) / np.pi
    u = cdf * ev.size
    n = ev.size
    lo, hi = int(round((1 - bulk) / 2 * n)), int(round((1 + bulk) / 2 * n))
    tag = Unfolding("semicircle", (("radius", float(radius)), ("bulk", bulk)), "exact semicircle CDF")
    return Unfolded(x=u[lo:hi] - u[lo], tag=tag, f_min=0.0, drops={"edge_levels": n - (hi - lo)})


def psth_unfold(trials, conditions, k_p=20, n_seg_min=30):
    """External-rate unfold per trial. trials: list of sorted event arrays, each relative to its trial start, with
    a common trial duration per condition given as (events, duration) tuples. conditions: label per trial.
    Returns a list of Unfolded segments (one per kept trial); drops are counted.
    """
    labels = np.asarray(conditions)
    out, dropped = [], 0
    for i, (ev, dur) in enumerate(trials):
        ev = np.asarray(ev, dtype=np.float64)
        if ev.size < n_seg_min:
            dropped += 1
            continue
        others = [np.asarray(trials[j][0], float) for j in range(len(trials)) if j != i and labels[j] == labels[i]]
        if not others:
            raise EngineRefusal(f"trial {i}: no other trial of condition {labels[i]} for the leave-one-out rate")
        pool = np.sort(np.concatenate(others))
        n_other = len(others)
        # kernel width: time containing k_p pooled events, from the pooled mean rate (event-count bandwidth)
        rate_pool = pool.size / (dur * n_other)
        if rate_pool <= 0:
            raise EngineRefusal(f"trial {i}: empty leave-one-out pool")
        bw = k_p / (rate_pool * n_other)
        grid = np.linspace(0.0, dur, int(np.ceil(dur / bw * 20)) + 1)
        z = (grid[:, None] - pool[None, :]) / bw
        lam = np.exp(-0.5 * z * z).sum(axis=1) / (np.sqrt(2 * np.pi) * bw * n_other)
        Lam = np.concatenate([[0.0], np.cumsum(0.5 * (lam[1:] + lam[:-1]) * np.diff(grid))])
        x = np.interp(ev, grid, Lam)
        tag = Unfolding("psth_loo", (("k_p", k_p),), "Gaussian kernel, width = time of k_p pooled events")
        out.append(Unfolded(x=x, tag=tag, f_min=0.0, drops={}))
    return out, {"trials_in": len(trials), "trials_dropped_short": dropped}


def psth_loo_rates(trials, conditions, k_p=20, n_seg_min=30):
    """Read-only accessor (H1 Amendment 1, post-seal): the leave-one-trial-out rate psth_unfold uses, per kept trial,
    as {trial, grid, lam, Lam}. psth_unfold itself is unchanged (source-identical to the seal); these lines repeat its
    rate construction operation for operation, and reread/h1/tests/test_engine_accessor.py pins them to it byte for
    byte (np.interp(ev, grid, Lam) == psth_unfold's x). Refuses exactly where psth_unfold refuses."""
    labels = np.asarray(conditions)
    rates = []
    for i, (ev, dur) in enumerate(trials):
        ev = np.asarray(ev, dtype=np.float64)
        if ev.size < n_seg_min:
            continue
        others = [np.asarray(trials[j][0], float) for j in range(len(trials)) if j != i and labels[j] == labels[i]]
        if not others:
            raise EngineRefusal(f"trial {i}: no other trial of condition {labels[i]} for the leave-one-out rate")
        pool = np.sort(np.concatenate(others))
        n_other = len(others)
        rate_pool = pool.size / (dur * n_other)
        if rate_pool <= 0:
            raise EngineRefusal(f"trial {i}: empty leave-one-out pool")
        bw = k_p / (rate_pool * n_other)
        grid = np.linspace(0.0, dur, int(np.ceil(dur / bw * 20)) + 1)
        z = (grid[:, None] - pool[None, :]) / bw
        lam = np.exp(-0.5 * z * z).sum(axis=1) / (np.sqrt(2 * np.pi) * bw * n_other)
        Lam = np.concatenate([[0.0], np.cumsum(0.5 * (lam[1:] + lam[:-1]) * np.diff(grid))])
        rates.append({"trial": i, "grid": grid, "lam": lam, "Lam": Lam, "bandwidth": bw})
    return rates

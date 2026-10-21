"""Shared generators for the G2 locking half and G4 (ENGINE_V2_SPEC D15). Rate 1 unless stated; times in units of
the mean spacing for the stationary battery, seconds for the schedule. (g2_class.py keeps its own committed copies:
its run predates this module.)"""
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SCHED_CSV = ROOT / "inputs/stimulus/allen/session_732592105/drifting_gratings_presentations.csv"


def dedup(t):
    t = np.sort(t)
    if t.size == 0:                       # an empty trial (thinning kept nothing) is returned as is
        return t
    return t[np.concatenate([[True], np.diff(t) > 0])]


def poisson(n, g, rate=1.0, t0=0.0):
    return t0 + np.cumsum(g.exponential(1.0 / rate, n))


def gamma_renewal(n, g, shape, d=0.1, rate=1.0, t0=0.0):
    m = 1.0 / rate
    return t0 + np.cumsum(d * m + g.gamma(shape, (1 - d) * m / shape, n))


def hawkes(n, g, branch, decay=5.0):
    span = n * 1.3
    gen = np.sort(g.uniform(0, span, g.poisson((1.0 - branch) * span)))
    allev = [gen]
    while gen.size:
        nk = g.poisson(branch, gen.size)
        gen = np.repeat(gen, nk) + g.exponential(decay, nk.sum())
        gen = gen[gen < span]
        allev.append(gen)
    return dedup(np.concatenate(allev))[:n]


STATIONARY = {
    "poisson": lambda n, g: poisson(n, g),
    "gamma2": lambda n, g: gamma_renewal(n, g, 2),
    "gamma4": lambda n, g: gamma_renewal(n, g, 4),
    "hawkes0.5": lambda n, g: hawkes(n, g, 0.5),
    "hawkes0.8": lambda n, g: hawkes(n, g, 0.8),
}


def plant(t, g, eps, f0, kappa):
    """Replace a fraction eps of events by events phase-locked to f0 (von Mises kappa), same span and count."""
    if eps == 0:
        return t
    n = t.size
    k = int(round(eps * n))
    keep = np.sort(g.choice(n, n - k, replace=False))
    per = 1.0 / f0
    cyc = g.integers(0, int((t[-1] - t[0]) / per), k)
    locked = t[0] + cyc * per + g.vonmises(0, kappa, k) / (2 * np.pi) * per
    locked = locked[(locked >= t[0]) & (locked <= t[-1])]      # stay inside the record (the span is unchanged)
    return dedup(np.concatenate([t[keep], locked]))


# ------------------------------------------------------------------------------------------------- schedule
def schedule(session=None):
    """session None = session_732592105 (the D15 instance); D18's fresh instance passes session_754312389."""
    src = SCHED_CSV if session is None else ROOT / f"inputs/stimulus/allen/{session}/drifting_gratings_presentations.csv"
    rows = list(csv.DictReader(open(src)))
    st = np.array([float(r["start_time"]) for r in rows])
    sp = np.array([float(r["stop_time"]) for r in rows])
    ori = np.array([float(r["orientation"]) if r["orientation"] != "nan" else np.nan for r in rows])
    tf = np.array([float(r["temporal_frequency"]) if r["temporal_frequency"] != "nan" else np.nan for r in rows])
    return dict(start=st, stop=sp, ori=ori, tf=tf, f_base=1.0 / float(np.median(np.diff(st))),
                t0=float(st[0]), t1=float(sp[-1]))


def sched_rate(sc, pref, t):
    """True rate (Hz) at times t: 5 Hz outside presentations; r(theta)(1 + 0.5 cos 2pi TF (t - start)) inside."""
    lam = np.full(t.shape, 5.0)
    for s, e, o, f in zip(sc["start"], sc["stop"], sc["ori"], sc["tf"]):
        if np.isnan(o):
            continue
        m = (t >= s) & (t < e)
        r = 4 + 36 * np.exp(2.0 * (np.cos(2 * np.deg2rad(o - pref)) - 1))
        lam[m] = r * (1 + 0.5 * np.cos(2 * np.pi * f * (t[m] - s)))
    return lam


def sched_train(sc, g, pref=None):
    pref = g.uniform(0, 180) if pref is None else pref
    lam_max = 60.0
    n = g.poisson(lam_max * (sc["t1"] - sc["t0"]))
    c = np.sort(g.uniform(sc["t0"], sc["t1"], n))
    keep = g.uniform(0, lam_max, n) < sched_rate(sc, pref, c)
    return dedup(c[keep]), pref


def lam_loo_grid(sc, t, f_max, k_p=20):
    """Jarvis-Mitra external rate from the data, leave-one-presentation-out: for each presentation, the Gaussian-
    smoothed PSTH (width = time of k_p pooled events) of the other presentations of the same (orientation, TF);
    outside presentations, the mean gap rate. Returns (grid, rate) with >= 8 points per period at f_max."""
    dt = 1.0 / (8.5 * f_max)
    grid = np.arange(sc["t0"], sc["t1"] + dt, dt)
    inside = np.zeros(grid.size, bool)
    lam = np.empty(grid.size)
    key = [("blank",) if np.isnan(o) else (o, f) for o, f in zip(sc["ori"], sc["tf"])]
    rel = [t[(t >= s) & (t < e)] - s for s, e in zip(sc["start"], sc["stop"])]
    dur = float(np.median(sc["stop"] - sc["start"]))
    for i, (s, e) in enumerate(zip(sc["start"], sc["stop"])):
        others = [rel[j] for j in range(len(rel)) if j != i and key[j] == key[i]]
        m = (grid >= s) & (grid < e)
        inside |= m
        pool = np.concatenate(others) if others else np.zeros(0)
        if pool.size == 0:
            raise ValueError(f"presentation {i}: no other presentation of its condition")
        bw = k_p * dur / pool.size
        u = grid[m] - s
        z = (u[:, None] - pool[None, :]) / bw
        lam[m] = np.exp(-0.5 * z * z).sum(axis=1) / (np.sqrt(2 * np.pi) * bw * len(others))
    out_ev = t.size - sum(r.size for r in rel)
    out_time = (sc["t1"] - sc["t0"]) - float(np.sum(sc["stop"] - sc["start"]))
    lam[~inside] = out_ev / out_time
    return grid, lam


def named_lines(sc, f_max):
    lines = list(np.arange(1, int(f_max / sc["f_base"]) + 1) * sc["f_base"])
    for f in np.unique(sc["tf"][~np.isnan(sc["tf"])]):
        lines += list(np.arange(1, int(f_max / f) + 1) * f)
    return np.array(sorted(lines))


def named_lines_d20(sc, f_max, full=False):
    """D20: the timing table's own lines (engine.protocol.timing_lines) united with D17's declared k f_base, m TF."""
    from engine import protocol
    r = protocol.timing_lines(sc["start"], sc["stop"], {"orientation": sc["ori"], "temporal_frequency": sc["tf"]},
                              f_max, declared=named_lines(sc, f_max))
    return r if full else r["lines"]

"""One replicate of one job (pure: seed words in, row out; no clock, no file IO). The job dict is built by jobs.py.

F12 jobs (F1/F2 objects): row = the segment-averaged binned S on the structure's D16 bins (gates/nmin.seg_binned, A2's
  object); aux = [n_segments, n_qualifying, n_conditions_refused, refused (0/1)]. A refused replicate (EngineRefusal)
  has a NaN row and refused = 1; it is counted, never substituted.
F4 jobs: row = stats.f4_row = [max_Ch, n_testable, m_lock, m_f0, f0_testable]; aux = [n_events, 0, 0, refused].

gen kinds
  F12  poisson | cluster(eps) | sinusoid(d, f_p) | renewal(shape) | U(m) | G       (U, G: table train ->
       data.presentation_trials -> arms.psth_by_condition (k_p 20) -> segments >= 30, A2's path)
  F4   poisson | gamma(shape) (D22's stationary families, constant-rate read) | sched (schedule-locked, λ̂_LOO read)
       | U(m) | G | R(shape) (λ̂_LOO read; BUILD_NOTES Q6) | plant(frac, eps) (G4's planting on sched, λ̂_LOO)
"""
import zlib

import numpy as np

from engine.sf import EngineRefusal
from reread.h1 import arms, data as D
from reread.h1.mech import config as CF, gen, stats as ST, tables as TB
import nmin  # noqa: E402

N_AUX = 4
N_F4 = 5


def seed_words(job, r):
    """[base, crc32(block tag), session, stratum or group index, replicate] (rule §5)."""
    return [int(job["base"]), zlib.crc32(job["tag"].encode()), int(job["session_id"]), int(job["idx"]), int(r)]


def rng(job, r):
    return np.random.default_rng(seed_words(job, r))


def table_of(job):
    return TB.load_table(job["session_id"], job.get("first_n"))


def _f12_segments(job, g):
    k = job["gen"]
    c = job["counts"]
    if k == "poisson":
        return gen.poisson_segments(c, g), 0
    if k == "cluster":
        return gen.cluster_segments(c, g, job["eps"]), 0
    if k == "sinusoid":
        return gen.sinusoid_segments(c, g, job["d"], job["f_p"]), 0
    if k == "renewal":
        return gen.renewal_segments(c, g, job["shape"]), 0
    if k in ("U", "G"):
        tab = table_of(job)
        rt = job["rates"]
        gn = gen.gains(len(tab.labels), g) if k == "G" else None
        t = gen.table_train(tab, rt["cond_rates"], rt["blank_rate"], rt["between_rate"], job.get("m", 0.0), g, gn)
        trials, labels, _ = D.presentation_trials(t, tab.pres)
        segs, rec = arms.psth_by_condition(trials, labels, CF.N_SEG_MIN)
        return [x for x in segs if x.size >= CF.N_SEG_MIN], len(rec["conditions_refused"])
    raise ValueError(f"unknown F12 generator {k!r}")


def f12_rep(job, r):
    g = rng(job, r)
    nb = int(job["n_bins"])
    try:
        segs, n_ref = _f12_segments(job, g)
        if not segs:
            return np.full(nb, np.nan), np.array([0, 0, n_ref, 1], float)
        bins, Sb = nmin.seg_binned(segs, job["f_lo"])
    except EngineRefusal:
        return np.full(nb, np.nan), np.array([np.nan, np.nan, np.nan, 1], float)
    if len(bins) != nb:
        raise RuntimeError(f"{job['job_id']}: {len(bins)} bins, the manifest says {nb}")
    return Sb, np.array([len(segs), sum(x.size for x in segs), n_ref, 0], float)


def f4_train(job, g, tab):
    k = job["gen"]
    rt = job["rates"]
    if k == "poisson":
        return gen.span_poisson(tab, rt["span_rate"], g), "const"
    if k == "gamma":
        return gen.span_gamma(tab, rt["span_rate"], g, job["shape"]), ("loo" if job.get("read") == "loo" else "const")
    if k == "sched":
        return gen.sched_train(tab, rt, g), "loo"
    if k == "U":
        return gen.table_train(tab, rt["cond_rates"], rt["blank_rate"], rt["between_rate"], job["m"], g), "loo"
    if k == "G":
        gn = gen.gains(len(tab.labels), g)
        return gen.table_train(tab, rt["cond_rates"], rt["blank_rate"], rt["between_rate"], 0.0, g, gn), "loo"
    if k == "plant":
        t = gen.sched_train(tab, rt, g)
        return gen.plant_lock(t, tab, g, tuple(job["frac"]), job["eps"]), "loo"
    raise ValueError(f"unknown F4 generator {k!r}")


def f4_rep(job, r):
    g = rng(job, r)
    tab = table_of(job)
    try:
        t, how = f4_train(job, g, tab)
        cp = ST.profile_loo(t, tab) if how == "loo" else ST.profile_const(t, tab)
    except EngineRefusal:
        return np.full(N_F4, np.nan), np.array([np.nan, 0, 0, 1], float)
    return np.array(ST.f4_row(cp, tuple(job["frac"]) if job.get("frac") else None), float), \
        np.array([t.size, 0, 0, 0], float)


def compute_rep(job, r):
    return f12_rep(job, r) if job["feature"] == "F12" else f4_rep(job, r)


def row_width(job):
    return int(job["n_bins"]) if job["feature"] == "F12" else N_F4

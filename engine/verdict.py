"""Verdicts (ENGINE_V2_SPEC.md §6): template distances with acceptance radii, a lattice detector, and a decision
lattice with REJECT and AMBIGUOUS. A class label needs exactly one accepted template and a silent lattice detector.
Acceptance radii are calibrated on a template's own replicates (calibrate_radius) and validated on disjoint seeds.
"""
import numpy as np

from . import farey, refs, sf

BIN = 0.05
TEMPLATES = {"Poisson": lambda tau: np.ones_like(tau), "GOE": refs.K_goe, "GUE": refs.K_gue}


def band_bins(f_lo, hi=2.0):
    lo = max(f_lo, 0.05)
    e = np.round(np.arange(np.ceil(lo / BIN) * BIN, hi + 1e-12, BIN), 10)
    return list(zip(e[:-1], e[1:]))


def binned_S(x, f_lo, K=5, seed=0):
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    bins = band_bins(f_lo)
    f = np.arange(bins[0][0], bins[-1][1], W / 2)
    S = sf.structure_factor(x, f, K=K, seed=seed)
    return bins, np.array([S[(f >= a) & (f < b)].mean() for a, b in bins])


def distances(bins, Sb):
    out = {}
    for name, fn in TEMPLATES.items():
        tb = np.array([fn(np.linspace(a, b, 101)).mean() for a, b in bins])
        out[name] = float(np.mean((np.log(Sb) - np.log(tb)) ** 2))
    return out


def lattice_fires(x, K=5, seed=0):
    """S at m = 1, 2 above 10x the median of S at grid points >= 3 W_res from the integers (§6.1)."""
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    f = np.arange(0.5, 2.0, W / 2)
    f = f[np.abs(f - np.round(f)) >= 3 * W]
    med = np.median(sf.structure_factor(x, f, K=K, seed=seed))
    Sm = sf.structure_factor(x, [1.0, 2.0], K=K, seed=seed)
    return bool(np.any(Sm > 10 * med)), dict(S_int=Sm.tolist(), median=float(med))


def lattice_fires_segments(segs, K=5, seed=0):
    """D28 (A6; Will 2026-10-28): the lattice detector on a segmented read (PSTH-unfolded segments, unit mean spacing),
    the same construction as lattice_fires on the segment-averaged S: S at m = 1, 2 above 10x the median of S at grid
    points >= 3 W_res from the integers, W_res from the median segment span. Replaces the literal False/0.0 that every
    segmented read passed to decide() before D28."""
    segs = [np.asarray(x, float) for x in segs if len(x) >= 2]
    T = float(np.median([x[-1] - x[0] for x in segs]))
    W = farey.resolution_width(T, K)
    f = np.arange(0.5, 2.0, W / 2)
    f = f[np.abs(f - np.round(f)) >= 3 * W]
    S = np.mean([sf.structure_factor(x, f, K=K, seed=seed) for x in segs], axis=0)
    med = float(np.median(S))
    Sm = np.mean([sf.structure_factor(x, [1.0, 2.0], K=K, seed=seed) for x in segs], axis=0)
    return bool(np.any(Sm > 10 * med)), dict(S_int=Sm.tolist(), median=med)


def calibrate_radius(d_values, q=0.99):
    """d_accept = the q-quantile of a template's own distances (§6.1); returned with n for the record."""
    d = np.sort(np.asarray(d_values, float))
    return float(np.quantile(d, q)), int(d.size)


def decide(dist, radii, lattice):
    """Decision lattice (§6.2). radii: {template: d_accept}. Returns (label, accepted list)."""
    if lattice:
        return "LATTICE", []
    acc = [t for t in TEMPLATES if dist[t] <= radii[t]]
    if len(acc) == 1:
        return acc[0], acc
    if len(acc) > 1:
        return "AMBIGUOUS", acc
    return "REJECT", []


# ------------------------------------------------------------------------------------------------ D16 (successor)
def band_bins_d16(f_lo, hi=2.0):
    """[f_lo, 0.05) then 0.05-wide bins to hi (ENGINE_V2_SPEC D16 (a))."""
    if f_lo < 0.05:
        return [(float(f_lo), 0.05)] + band_bins(0.05, hi)
    return band_bins(f_lo, hi)                 # never a bin below the read floor


def binned_S_d16(x, f_lo, K=5, seed=0):
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    bins = band_bins_d16(f_lo)
    f = np.arange(bins[0][0], bins[-1][1], W / 2)
    S = sf.structure_factor(x, f, K=K, seed=seed)
    return bins, np.array([S[(f >= a) & (f < b)].mean() for a, b in bins])


def template_bins(bins):
    return {name: np.array([fn(np.linspace(a, b, 101)).mean() for a, b in bins]) for name, fn in TEMPLATES.items()}


def calibrate_d16(Sb_reps, bins, template, q=0.99):
    """From a template's own calibration replicates (rows of binned S): per-bin variance of ln S_bin about the
    template, and the acceptance radius = q-quantile of the max standardized squared departure."""
    tb = template_bins(bins)[template]
    L = np.log(np.asarray(Sb_reps, float)) - np.log(tb)[None, :]
    v = L.var(axis=0, ddof=1)
    dmax = np.max(L ** 2 / v[None, :], axis=1)
    return dict(v=v, radius=float(np.quantile(dmax, q)), n=int(L.shape[0]))


def distances_d16(bins, Sb, cal):
    """cal: {template: calibrate_d16 output}. d_T = max_bin (ln S - ln T)^2 / v_T,bin."""
    tb = template_bins(bins)
    return {t: float(np.max((np.log(Sb) - np.log(tb[t])) ** 2 / cal[t]["v"])) for t in cal}


def decide_n(dist, radii, lattice, n_events, n_min):
    """D18: a class read on fewer than n_min events (qualifying events for segmented reads) is UNDERPOWERED -- never
    a class, never REJECT. Otherwise the D16 decision lattice."""
    if n_events < n_min:
        return "UNDERPOWERED", []
    return decide(dist, radii, lattice)

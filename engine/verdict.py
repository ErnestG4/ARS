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

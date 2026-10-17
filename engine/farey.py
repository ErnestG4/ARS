"""Arithmetic axis (ENGINE_V2_SPEC.md §4): Farey points, resolution, Q_max, controls."""
from fractions import Fraction
from math import floor, gcd, sqrt

import numpy as np


def resolution_width(T, K):
    """W_res = (K + 1) / T for K sine tapers; the flat taper (K=0) uses 2 / T."""
    return (max(K, 1) + 1) / T


def q_max(T, K):
    return int(floor(sqrt(T / (max(K, 1) + 1))))


def farey(Q, lo, hi):
    """Reduced fractions a/q with q <= Q in [lo, hi], sorted."""
    out = set()
    for q in range(1, Q + 1):
        for a in range(int(np.ceil(lo * q)), int(floor(hi * q)) + 1):
            if a > 0 and gcd(a, q) == 1:
                out.add(Fraction(a, q))
    return sorted(out)


def controls(frac, points, W, f_lo, f_max, n_h):
    """Control frequencies for frac: in the two Farey gaps adjacent to frac, >= W from every Farey point and from
    every harmonic image n*frac (n <= n_h) in the band, spaced W apart (ENGINE_V2_SPEC §4.3)."""
    pts = np.array([float(p) for p in points])
    v = float(frac)
    i = int(np.searchsorted(pts, v))
    left = pts[i - 1] if i > 0 else f_lo
    right = pts[i + 1] if i + 1 < pts.size else f_max
    forbidden = np.concatenate([pts, [n * v for n in range(1, n_h + 1) if n * v <= f_max]])
    cand = np.concatenate([np.arange(left + W, v - W + 1e-15, W), np.arange(v + W, right - W + 1e-15, W)])
    cand = cand[(cand >= f_lo) & (cand <= f_max)]
    ok = np.array([np.min(np.abs(forbidden - c)) >= W - 1e-12 for c in cand], dtype=bool) if cand.size else cand
    return cand[ok] if cand.size else cand


def n_harmonics(frac, f_max, cap=4):
    return int(min(cap, floor(f_max / float(frac))))

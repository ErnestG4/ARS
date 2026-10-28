"""Thinning rule (specarith round 86; ledger/F34D_IMPORT.md): a known-answer test on CUE eigenphases.

Rule. Thinning a point process with retention p maps a count-variance ratio r = sigma^2(K)/(N/K) to
    p r + (1-p)(1-1/K) N/(N-1),
about (r+1)/2 at p = 1/2. The exact hypergeometric expectation has one more term, -(1-p) r/(N-1), which is about 1e-4
here and well inside the tolerance. So a mean over random point subsamples is a different statistic, pulled toward the
Poisson value (1 - 1/K for a fixed total), not an estimate of r. An error bar for r has to resample whole
independent units, here whole matrices.

Fixture: R = 400 independent Haar CUE(200) matrices (engine/refs.cue), K = 10 equal arcs of [0, 2 pi). For each
matrix, r_i = (1/K) sum_k (n_k - N/K)^2 / (N/K); the mean count N/K is exact because sum_k n_k = N.
  RED (the 34d construction): the mean over H = 50 random half-samples per matrix, rng.choice(N, N/2,
      replace=False), reads about 0.47 against a full-sample 0.033. It matches the mapping at p = 1/2 within 4 SE and
      0.01, and p = 0.8 (the 20 x 80% seed construction) is checked the same way.
  GREEN (valid error bar): a bootstrap over whole matrices has mean equal to the full-sample estimate within its SE,
      and its SD matches the across-matrix SE.
Single process, one BLAS thread, fixed seeds, about 15 s.
"""
import os
import sys
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")         # takes effect only if numpy is not yet imported (true under plain pytest)

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from engine import refs  # noqa: E402

N, K, R, H = 200, 10, 400, 50
TOL_ABS = 0.01        # stated tolerance on |subsample mean - mapping|; the 4-SE bound is also required
# CUE number variance at mean count L = N/K = 20: Sigma^2(L) ~ (log(2 pi L) + gamma + 1)/pi^2 = 0.649, so r ~ 0.032
R_CUE = (np.log(2 * np.pi * N / K) + np.euler_gamma + 1) / np.pi ** 2 / (N / K)


def ratio(theta, n):
    """sigma^2(K)/(n/K) of the arc counts of n phases in [0, 2 pi), with the exact mean n/K."""
    c = np.stack([np.bincount(row, minlength=K) for row in
                  np.minimum((np.atleast_2d(theta) * K / (2 * np.pi)).astype(int), K - 1)])
    return ((c - n / K) ** 2).mean(axis=1) / (n / K)


def mapping(r, p, n=N, k=K):
    return p * r + (1 - p) * (1 - 1 / k) * n / (n - 1)


@pytest.fixture(scope="module")
def phases():
    g = np.random.default_rng(20261028)
    return np.stack([refs.cue(N, g)[0] for _ in range(R)])


@pytest.fixture(scope="module")
def full(phases):
    return np.concatenate([ratio(t, N) for t in phases])


def subsample_means(phases, p, seed):
    """Per matrix: the mean ratio over H random subsamples of round(p N) points without replacement."""
    g = np.random.default_rng(seed)
    m = int(round(p * N))
    out = np.empty(len(phases))
    for i, t in enumerate(phases):
        idx = g.random((H, N)).argsort(axis=1)[:, :m]       # H draws of choice(N, m, replace=False)
        out[i] = ratio(t[idx], m).mean()
    return out


def test_full_sample_is_rigid(full):
    rbar, se = full.mean(), full.std(ddof=1) / np.sqrt(R)
    assert rbar < 0.06, rbar                                  # far below 1 (Poisson with a fixed total: 0.9)
    assert abs(rbar - R_CUE) < max(4 * se, 0.005), (rbar, R_CUE, se)


@pytest.mark.parametrize("p,seed,lo,hi", [(0.5, 1, 0.44, 0.50), (0.8, 2, 0.17, 0.23)])
def test_subsample_mean_is_the_mapping_not_r(phases, full, p, seed, lo, hi):
    h = subsample_means(phases, p, seed)
    pred = mapping(full, p)
    d = h - pred
    se = d.std(ddof=1) / np.sqrt(R)
    assert lo < h.mean() < hi, h.mean()                       # ~0.47 at p = 1/2, ~0.21 at p = 0.8
    assert abs(d.mean()) < 4 * se, (d.mean(), se)            # matches the mapping within 4 SE ...
    assert abs(d.mean()) < TOL_ABS, d.mean()                  # ... and within the stated 0.01
    # the subsample mean is not the full-sample statistic: it sits many full-sample SEs away from r
    se_full = full.std(ddof=1) / np.sqrt(R)
    assert h.mean() - full.mean() > 50 * se_full, (h.mean(), full.mean(), se_full)


def test_green_bootstrap_over_whole_matrices(full):
    g = np.random.default_rng(3)
    B = 4000
    boot = full[g.integers(0, R, (B, R))].mean(axis=1)        # resample whole independent units (matrices)
    rbar, se = full.mean(), full.std(ddof=1) / np.sqrt(R)
    assert abs(boot.mean() - rbar) < se, (boot.mean(), rbar, se)
    assert 0.85 < boot.std(ddof=1) / se < 1.15, (boot.std(ddof=1), se)
    # and the valid interval does not move toward Poisson: it still excludes the half-sample reading
    assert np.quantile(boot, 0.999) < 0.1

"""D23 (Will 2026-10-28): P(PASS | instrument exactly right) for a calibrate-then-validate gate. Shared by every
calibrated gate; a gate is not committed until this is >= 0.95 (>= 0.99 where its own rule says so, e.g. D22).

Structure: n_sets independent calibration sets; per set the threshold is the max over n_fam families of the
q-quantile of n_cal calibration values; one validation set of n_val per family is judged against EVERY set's
threshold; a row (family x set) passes iff k / n_val <= rate_max and Wilson 99% upper <= wilson_max; the gate
passes iff every row passes.
"Exactly right" = every value is drawn from the family's own continuous distribution, so only ranks matter and
uniforms are exact. Two scenarios bracket how the families relate:
  exchangeable  all families share one distribution (the max-of-families raises the threshold for everyone);
  dominant      one family's quantile sets every threshold and the other families sit far below it (only the
                dominant family's rows can fail) -- the realistic case after D21's INTRINSIC finding.
"""
import numpy as np


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def k_max(n_val, rate_max=0.015, wilson_max=0.02):
    return max(k for k in range(0, n_val + 1) if k / n_val <= rate_max and wilson_hi(k, n_val) <= wilson_max)


def p_pass_exact(n_cal, q, n_fam, n_sets, n_val, scenario, sims=20000, seed=(20261028, 1), rate_max=0.015,
                 wilson_max=0.02):
    g = np.random.default_rng(list(seed))
    km = k_max(n_val, rate_max, wilson_max)
    kq = int(np.ceil(q * n_cal))
    fams = n_fam if scenario == "exchangeable" else 1
    passed = 0
    for s0 in range(0, sims, 500):
        m = min(500, sims - s0)
        thr = g.beta(kq, n_cal + 1 - kq, size=(m, n_sets, fams)).max(axis=2)          # (m, n_sets)
        ok = np.ones(m, bool)
        for _ in range(fams):
            val = g.uniform(size=(m, n_val))
            k = (val[:, None, :] > thr[:, :, None]).sum(axis=2)                       # (m, n_sets), shared val
            ok &= np.all(k <= km, axis=1)
        passed += int(ok.sum())
    return passed / sims


def report(n_cal, q, n_fam, n_sets, n_val, sims=20000, seed=(20261028, 1)):
    r = {sc: p_pass_exact(n_cal, q, n_fam, n_sets, n_val, sc, sims, seed) for sc in ("exchangeable", "dominant")}
    return dict(n_cal=n_cal, q=q, n_fam=n_fam, n_sets=n_sets, n_val=n_val, k_max=k_max(n_val), sims=sims, **r,
                min=min(r.values()))


def p_fp_gate(n, p_true, rate_max, wilson_max):
    """A false-positive-rate gate (k events in n trials judged by k/n <= rate_max and Wilson 99% upper <= wilson_max)
    when the true per-trial rate is p_true: P(PASS) = P(Binomial(n, p_true) <= k_max)."""
    from scipy.stats import binom
    km = k_max(n, rate_max, wilson_max)
    return float(binom.cdf(km, n, p_true)), km


def p_acceptance_gate(n_cal, q, n_val, min_rate, wilson_lo_min, sims=20000, seed=(20261028, 2)):
    """A correct-label gate whose acceptance radius is the q-quantile of n_cal calibration distances: with the instrument
    exactly right the validation acceptance is Binomial(n_val, u), u ~ Beta order statistic. PASS iff k/n_val >= min_rate
    and the Wilson 99% lower bound >= wilson_lo_min."""
    g = np.random.default_rng(list(seed))
    kq = int(np.ceil(q * n_cal))
    u = g.beta(kq, n_cal + 1 - kq, size=sims)
    k = g.binomial(n_val, u)
    z = 2.5758
    p = k / n_val
    lo = (p + z * z / (2 * n_val) - z * np.sqrt(p * (1 - p) / n_val + z * z / (4 * n_val * n_val))) / (1 + z * z / n_val)
    return float(np.mean((p >= min_rate) & (lo >= wilson_lo_min)))

"""Structure factor S(f) of a point set (ENGINE_V2_SPEC.md §2).

S_j(f) = |sum_k h_j(x_k) e^{-2 pi i f x_k} - lam * H_j(f)|^2 / sum_k h_j(x_k)^2,   S = mean_j S_j

Tapers are sine tapers on a declared record [x0, x0 + T] (or one flat taper, `K=0`, for untapered estimates).
Their transforms H_j are closed-form, so the DC-leakage subtraction is exact. Phases f*x are reduced mod 1 in
long double, with an mpmath self-check on every call (F14 construction rule).
"""
import zlib

import mpmath
import numpy as np

PHASE_TOL_CYCLES = 1e-9


class EngineRefusal(ValueError):
    """The engine refuses an input it cannot read honestly. Never caught inside the engine."""


def _check_events(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1 or x.size < 2:
        raise EngineRefusal("need a 1-D array of at least 2 events")
    if not np.all(np.isfinite(x)):
        raise EngineRefusal("non-finite event")
    d = np.diff(x)
    if np.any(d < 0):
        raise EngineRefusal("events are not sorted")
    if np.any(d == 0):
        raise EngineRefusal(f"{int(np.sum(d == 0))} tied events; declare a tie policy upstream")
    return x


def frac_phase(f, x):
    """{f * x} for every pair (outer product), in long double. Returns float64 array of shape (len(f), len(x))."""
    fl = np.asarray(f, dtype=np.longdouble)[:, None]
    xl = np.asarray(x, dtype=np.longdouble)[None, :]
    p = fl * xl
    return (p - np.floor(p)).astype(np.float64)


def _phase_selfcheck(f, x, seed):
    """64 random (f, x) pairs against mpmath at 30 digits; raise if any phase error exceeds the tolerance."""
    if len(f) == 0:
        return
    g = np.random.default_rng([seed, 64])
    fi = g.integers(0, len(f), 64)
    xi = g.integers(0, len(x), 64)
    mpmath.mp.dps = 30
    got = frac_phase(np.asarray(f)[fi], np.asarray(x)[xi]).diagonal()
    for a, b, v in zip(np.asarray(f)[fi], np.asarray(x)[xi], got):
        ex = mpmath.mpf(float(a)) * mpmath.mpf(float(b))
        ex = float(ex - mpmath.floor(ex))
        err = abs(v - ex)
        err = min(err, 1 - err)
        if err > PHASE_TOL_CYCLES:
            raise EngineRefusal(f"phase reduction error {err:.2e} cycles at f={a}, x={b}")


def taper_values(x, x0, T, K):
    """h_j(x_k), shape (K', N); K=0 means one flat taper 1/sqrt(T)."""
    u = (x - x0) / T
    if K == 0:
        return np.full((1, x.size), 1.0 / np.sqrt(T))
    j = np.arange(1, K + 1)[:, None]
    return np.sqrt(2.0 / T) * np.sin(np.pi * j * u[None, :])


def taper_transforms(f, x0, T, K):
    """H_j(f) = int_{x0}^{x0+T} h_j(x) e^{-2 pi i f x} dx, closed form; shape (K', len(f))."""
    f = np.asarray(f, dtype=np.float64)
    b = 2 * np.pi * f                                     # angular frequency
    shift = np.exp(-1j * b * x0)
    if K == 0:
        # int_0^T T^-1/2 e^{-i b u} du
        with np.errstate(invalid="ignore", divide="ignore"):
            v = np.where(np.abs(b * T) > 1e-8, (1 - np.exp(-1j * b * T)) / (1j * b), T + 0j)
        return (v / np.sqrt(T) * shift)[None, :]
    out = np.empty((K, f.size), dtype=np.complex128)
    for jj in range(1, K + 1):
        a = np.pi * jj / T
        # int_0^T sin(a u) e^{-i b u} du = (1/2i)[ I(a-b) - I(-(a+b)) ],  I(c) = int_0^T e^{i c u} du
        def I(c):
            with np.errstate(invalid="ignore", divide="ignore"):
                e = np.where(np.abs(c * T) > 1e-8, (np.exp(1j * c * T) - 1) / (1j * c), T + 0j)
            return e
        v = (I(a - b) - I(-(a + b))) / 2j
        out[jj - 1] = np.sqrt(2.0 / T) * v * shift
    return out


def structure_factor(x, f, K=5, record=None, lam=None, chunk=256, seed=0, return_tapers=False):
    """S(f) per ENGINE_V2_SPEC §2.1. x: sorted unfolded positions; f: frequencies (cycles per unit of x).

    record = (x0, T): the record interval; default (x[0], x[-1] - x[0]).
    lam: rate used in the DC subtraction; default (N - 1) / T for the default record, N / T for a declared one.
    Returns S (len(f),), and optionally the per-taper S_j (K', len(f)).
    """
    x = _check_events(x)
    f = np.asarray(f, dtype=np.float64)
    if record is None:
        x0, T = float(x[0]), float(x[-1] - x[0])
        lam = (x.size - 1) / T if lam is None else lam
    else:
        x0, T = map(float, record)
        if x[0] < x0 or x[-1] > x0 + T:
            raise EngineRefusal("events outside the declared record")
        lam = x.size / T if lam is None else lam
    _phase_selfcheck(f, x, seed)
    h = taper_values(x, x0, T, K)                         # (K', N)
    norm = np.sum(h * h, axis=1)                          # (K',)
    H = taper_transforms(f, x0, T, K)                     # (K', M)
    Sj = np.empty((h.shape[0], f.size))
    for i in range(0, f.size, chunk):
        fc = f[i:i + chunk]
        ph = np.exp(-2j * np.pi * frac_phase(fc, x))      # (m, N)
        J = h @ ph.T - lam * H[:, i:i + chunk]            # (K', m)
        Sj[:, i:i + chunk] = (J.real ** 2 + J.imag ** 2) / norm[:, None]
    S = Sj.mean(axis=0)
    return (S, Sj) if return_tapers else S


def structure_factor_rate_fn(t, f, integral, K=5, record=None, chunk=256, seed=0):
    """As structure_factor_rate, with the expected-rate term given in closed form: integral(f, x0, T, K) returns
    int_{x0}^{x0+T} h_j(t) lam(t) e^{-2 pi i f t} dt, shape (K', len(f)). For a known generating rate (the D21
    diagnostic's oracle); a constant rate lam reproduces structure_factor's DC subtraction exactly."""
    t = _check_events(t)
    f = np.asarray(f, dtype=np.float64)
    x0, T = (float(t[0]), float(t[-1] - t[0])) if record is None else map(float, record)
    _phase_selfcheck(f, t, seed)
    h = taper_values(t, x0, T, K)
    norm = np.sum(h * h, axis=1)
    Sj = np.empty((h.shape[0], f.size))
    for i in range(0, f.size, chunk):
        fc = f[i:i + chunk]
        ph = np.exp(-2j * np.pi * frac_phase(fc, t))
        J = h @ ph.T - integral(fc, x0, T, K)
        Sj[:, i:i + chunk] = (J.real ** 2 + J.imag ** 2) / norm[:, None]
    return Sj.mean(axis=0)


def raw_structure_factor(x, f, w, chunk=256):
    """|sum_k w_k e^{2 pi i f x_k}|^2 / sum_k w_k^2 (no DC subtraction): the S_raw of the phase identity."""
    x = _check_events(x)
    f = np.asarray(f, dtype=np.float64)
    out = np.empty(f.size)
    for i in range(0, f.size, chunk):
        z = np.exp(2j * np.pi * frac_phase(f[i:i + chunk], x)) @ w
        out[i:i + chunk] = (z.real ** 2 + z.imag ** 2) / np.sum(w * w)
    return out


def phase_moments(x, f, w, n_max):
    """m_n = sum_k w_k e^{2 pi i n phi_k} / sum_k w_k, phi_k = {f x_k}; n = 1..n_max."""
    x = _check_events(x)
    phi = frac_phase(np.array([f]), x)[0]
    n = np.arange(1, n_max + 1)[:, None]
    return (np.exp(2j * np.pi * n * phi[None, :]) @ w) / np.sum(w)


def seed_for(*parts):
    """Seed words [20261017, crc32(tag), ...] (ENGINE_V2_SPEC §8)."""
    out = [20261017]
    for p in parts:
        out.append(zlib.crc32(p.encode()) if isinstance(p, str) else int(p))
    return out


def structure_factor_rate(t, f, rate_t, rate_lam, K=5, record=None, chunk=256, seed=0):
    """Physical-mode S with the Jarvis & Mitra subtraction of an EXTERNAL expected rate (ENGINE_V2_SPEC §2.1, D14):
    J_j(f) = sum_k h_j(t_k) e^{-2 pi i f t_k} - int h_j(t) lam(t) e^{-2 pi i f t} dt, S = mean_j |J_j|^2 / sum h_j(t_k)^2.
    The rate is given on a time grid (rate_t, rate_lam) covering the record; the integral is a trapezoid sum on that
    grid, which must resolve the highest frequency (>= 8 grid points per period; refused otherwise)."""
    t = _check_events(t)
    f = np.asarray(f, dtype=np.float64)
    rt, rl = np.asarray(rate_t, float), np.asarray(rate_lam, float)
    x0, T = (float(t[0]), float(t[-1] - t[0])) if record is None else map(float, record)
    if rt[0] > x0 or rt[-1] < x0 + T:
        raise EngineRefusal("rate grid does not cover the record")
    if np.max(np.diff(rt)) * f.max() > 1 / 8:
        raise EngineRefusal("rate grid too coarse for the highest frequency (< 8 points per period)")
    if np.any(rl < 0) or not np.all(np.isfinite(rl)):
        raise EngineRefusal("expected rate must be finite and non-negative")
    _phase_selfcheck(f, t, seed)
    sel = (rt >= x0) & (rt <= x0 + T)
    gt, gl = rt[sel], rl[sel]
    h = taper_values(t, x0, T, K)
    hg = taper_values(gt, x0, T, K)
    norm = np.sum(h * h, axis=1)
    wtrap = np.empty(gt.size)
    d = np.diff(gt)
    wtrap[0], wtrap[-1] = d[0] / 2, d[-1] / 2
    wtrap[1:-1] = (d[:-1] + d[1:]) / 2
    Sj = np.empty((h.shape[0], f.size))
    for i in range(0, f.size, chunk):
        fc = f[i:i + chunk]
        ph = np.exp(-2j * np.pi * frac_phase(fc, t))
        pg = np.exp(-2j * np.pi * frac_phase(fc, gt))
        J = h @ ph.T - (hg * (gl * wtrap)[None, :]) @ pg.T
        Sj[:, i:i + chunk] = (J.real ** 2 + J.imag ** 2) / norm[:, None]
    return Sj.mean(axis=0)

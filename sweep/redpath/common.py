"""Shared generators, reference statistics and legacy access for the Task 0b red-path tests.

Every generator is textbook and seeded; every reference statistic is written here, not imported from the
legacy tree, so a witness pair compares legacy code against code that does not share its lineage.
"""
import ast
import functools
import hashlib
import os
import subprocess
import sys
import zlib

import numpy as np
from scipy import stats

LEGACY = "/home/combust/fmexplorer/ARS_legacy_main"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
N_EVENTS = 10_000
SEEDS = tuple(range(20))
KS_CRIT = 1.628 / np.sqrt(N_EVENTS)      # alpha = 0.01, n = 1e4


def legacy_on_path():
    """Fail closed unless the read-only legacy worktree is at the pin; then make it importable."""
    head = subprocess.run(["git", "-C", LEGACY, "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    if head != PIN:
        raise SystemExit(f"REFUSED: legacy worktree at {head}, pinned {PIN}")
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    if LEGACY not in sys.path:
        sys.path.insert(0, LEGACY)


def load_def(relpath, name, extra_ns=None):
    """Extract one self-contained function definition verbatim from the pinned blob and exec it alone.

    Used for drivers with no __main__ guard (importing them would run them). Returns (fn, blob_sha256).
    """
    legacy_on_path()
    src = subprocess.run(["git", "-C", LEGACY, "show", f"{PIN}:{relpath}"], capture_output=True, text=True,
                         check=True).stdout
    tree = ast.parse(src)
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(nodes) != 1:
        raise SystemExit(f"REFUSED: {relpath}:{name} found {len(nodes)} times")
    code = ast.get_source_segment(src, nodes[0])
    ns = {"np": np, **(extra_ns or {})}
    exec(compile(code, f"{relpath}:{name}", "exec"), ns)
    return ns[name], hashlib.sha256(src.encode()).hexdigest()


def rng(seed, tag):
    return np.random.default_rng([seed, zlib.crc32(tag.encode())])


# ---------------------------------------------------------------------------------------------- generators
def poisson(n, seed, tag="poisson"):
    return np.cumsum(rng(seed, tag).exponential(1.0, n))


def gamma_renewal(n, shape, seed, tag="gamma"):
    return np.cumsum(rng(seed, tag).gamma(shape, 1.0 / shape, n))


def inhom_poisson(n, seed, amp=0.9, period=2000.0):
    """Rate 1 + amp*sin(2*pi*t/period), by time-rescaling: Lambda(t) = t + amp*P/(2pi)*(1 - cos(2pi t/P))."""
    u = np.cumsum(rng(seed, "inhom").exponential(1.0, n))
    grid = np.linspace(0.0, u[-1] + period, int(20 * (u[-1] + period)))
    lam = grid + amp * period / (2 * np.pi) * (1 - np.cos(2 * np.pi * grid / period))
    return np.interp(u, lam, grid)


@functools.lru_cache(maxsize=64)
def gue_eigs(N, seed):
    """Dense GUE: A = X + iY, H = (A + A^H)/2, eigenvalues / sqrt(N) -> semicircle on [-2, 2]."""
    g = rng(seed, f"gue{N}")
    a = g.standard_normal((N, N)) + 1j * g.standard_normal((N, N))
    return np.linalg.eigvalsh((a + a.conj().T) / 2) / np.sqrt(N)


def semicircle_unfold(ev):
    u = np.clip(ev / 2.0, -1.0, 1.0)
    return ev.size * (0.5 + (u * np.sqrt(1 - u * u) + np.arcsin(u)) / np.pi)


def bulk(x, frac=0.8):
    k = int(round(x.size * (1 - frac) / 2))
    return x[k:x.size - k]


def ar1(n, phi, seed):
    e = rng(seed, "ar1").standard_normal(n)
    x = np.empty(n)
    x[0] = e[0] / np.sqrt(1 - phi * phi)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + e[i]
    return x


# ------------------------------------------------------------------------------------ reference statistics
def ks_exp(s):
    return float(stats.kstest(s / s.mean(), "expon").statistic)


def sigma2(x, L, n_win=4000, seed=0):
    a = rng(seed, "sigma2").uniform(x[0], x[-1] - L, n_win)
    c = np.searchsorted(x, a + L) - np.searchsorted(x, a)
    return float(c.var())


def sigma2_gue(L):
    """Large-L GUE number variance, (1/pi^2)(ln(2 pi L) + gamma + 1) (Mehta, Random Matrices, 3rd ed.)."""
    return (np.log(2 * np.pi * L) + np.euler_gamma + 1) / np.pi ** 2


def rtilde(s):
    r = s[1:] / s[:-1]
    return float(np.minimum(r, 1 / r).mean())


def mass_below(s, x=0.3):
    s = s / s.mean()
    return float(np.mean(s < x))


def local_unfold_spacings(t, k=50):
    """Spacing i divided by the mean of its k neighbouring spacings (itself excluded): bandwidth in events."""
    s = np.diff(t)
    h = k // 2
    c = np.concatenate([[0.0], np.cumsum(s)])
    i = np.arange(h, s.size - h)
    win = (c[i + h + 1] - c[i - h]) - s[i]
    return s[i] / (win / (2 * h))


def repulsion_integral_ref(x, r_max=1.0, n_bins=20):
    """I = int_0^1 (1 - R2(r)) dr from pair counts on a unit-mean sequence; unclipped (can be negative)."""
    x = np.sort(x)
    x = (x - x[0]) / np.mean(np.diff(x))
    edges = np.linspace(0, r_max, n_bins + 1)
    counts = np.zeros(n_bins)
    for lag in range(1, 5000):
        d = x[lag:] - x[:-lag]
        if d.min() > r_max:
            break
        counts += np.histogram(d, edges)[0]
    dr = edges[1] - edges[0]
    r2 = counts / (x.size * dr)
    return float(np.sum((1 - r2) * dr))

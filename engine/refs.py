"""Reference answers for the gates (ENGINE_V2_SPEC.md §9). One module, each formula with its [SRC n] tag; the
status of each source is read from inputs/sources/SOURCES.md by the gate harness, never assumed here."""
import numpy as np

SRC = {
    "cue_moment": 1,      # E|Tr U^n|^2 = min(n, N)
    "coe_moment": 2,      # exact finite-N COE
    "gue_form": 3,
    "goe_form": 3,
    "jitter": 7,
    "fibonacci": 6,
}


def cue_S(n, N):
    """E S(n/N) for CUE(N), untapered: E|Tr U^n|^2 / N = min(n, N) / N  [SRC 1]."""
    n = np.asarray(n, dtype=np.float64)
    return np.minimum(n, N) / N


def K_gue(tau):
    """Large-N GUE form factor: tau for tau < 1, else 1  [SRC 3]."""
    tau = np.abs(np.asarray(tau, dtype=np.float64))
    return np.minimum(tau, 1.0)


def K_goe(tau):
    """Large-N GOE form factor  [SRC 3]:
    2 tau - tau ln(1 + 2 tau) for tau <= 1;  2 - tau ln((2 tau + 1)/(2 tau - 1)) for tau > 1."""
    tau = np.abs(np.asarray(tau, dtype=np.float64))
    lo = 2 * tau - tau * np.log1p(2 * tau)
    with np.errstate(divide="ignore", invalid="ignore"):
        hi = 2 - tau * np.log((2 * tau + 1) / (2 * tau - 1))
    return np.where(tau <= 1, lo, hi)


def jitter_diffuse(f, sigma):
    """Diffuse part of S for a unit lattice with i.i.d. N(0, sigma^2) displacements: 1 - exp(-(2 pi sigma f)^2)
    [SRC 7]; the Bragg weights are exp(-(2 pi sigma m)^2)."""
    f = np.asarray(f, dtype=np.float64)
    return 1 - np.exp(-(2 * np.pi * sigma * f) ** 2)


def bragg_weight(m, sigma):
    return np.exp(-(2 * np.pi * sigma * np.asarray(m, dtype=np.float64)) ** 2)


# -------------------------------------------------------------------------------------- generators (textbook)
def cue(N, rng):
    """Haar U(N) via QR of a complex Ginibre matrix with the phase correction; returns eigenphases in [0, 2pi)."""
    Z = (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))) / np.sqrt(2)
    Q, R = np.linalg.qr(Z)
    d = np.diag(R)
    U = Q * (d / np.abs(d))[None, :]
    return np.sort(np.mod(np.angle(np.linalg.eigvals(U)), 2 * np.pi)), U


def coe_from(U):
    """COE(N) as U^T U with U Haar."""
    W = U.T @ U
    return np.sort(np.mod(np.angle(np.linalg.eigvals(W)), 2 * np.pi))


def gue(N, rng):
    """GUE with E|H_ij|^2 = 1 off-diagonal, H_ii ~ N(0,1): semicircle radius 2 sqrt(N)."""
    A = (rng.standard_normal((N, N)) + 1j * rng.standard_normal((N, N))) / np.sqrt(2)
    return np.linalg.eigvalsh((A + A.conj().T) / np.sqrt(2)), 2 * np.sqrt(N)


def goe(N, rng):
    """GOE with E H_ij^2 = 1 off-diagonal, H_ii ~ N(0,2): semicircle radius 2 sqrt(N)."""
    G = rng.standard_normal((N, N))
    return np.linalg.eigvalsh((G + G.T) / np.sqrt(2)), 2 * np.sqrt(N)


def coe_S(n, N):
    """E S(n/N) for COE(N), untapered: mean |tr U^n|^2 / N, Haake et al. 1996 eq. (48) [SRC 2]. The source
    derives it for even N; odd N is refused rather than assumed."""
    if N % 2:
        raise ValueError("COE eq. (48) is derived for even N (SOURCES.md item 2); odd N refused")
    out = []
    for nn in np.atleast_1d(n):
        nn = int(nn)
        if nn <= N:
            v = 2 * nn - nn * sum(1.0 / (m + (N - 1) / 2) for m in range(1, nn + 1))
        else:
            v = 2 * N - nn * sum(1.0 / (m + nn - (N + 1) / 2) for m in range(1, N + 1))
        out.append(v / N)
    return np.array(out)


TAU = (1 + np.sqrt(5)) / 2


def fibonacci_points(X):
    """Fibonacci model set in [0, X): x = m + n tau with x* = m + n - n tau in W = (-1, tau - 1]
    (Baake & Grimm 2012 p. 10 [SRC 6]). Density (tau + 2)/5."""
    pts = []
    s5 = np.sqrt(5)
    n_lo, n_hi = int(np.floor(-2 / s5)) - 1, int(np.ceil((X + 2) / s5)) + 1
    for n in range(n_lo, n_hi + 1):
        # x* = x - n sqrt5 in (-1, tau-1]  <=>  x in (n sqrt5 - 1, n sqrt5 + tau - 1]
        lo, hi = n * s5 - 1, n * s5 + TAU - 1
        for m in range(int(np.floor(lo - n * TAU)) - 1, int(np.ceil(hi - n * TAU)) + 2):
            x = m + n * TAU
            xs = m + n - n * TAU
            if -1 < xs <= TAU - 1 and 0 <= x < X:
                pts.append(x)
    return np.sort(np.array(pts))


def fibonacci_peaks(kmax, amax=200):
    """Fourier module L/sqrt5 = {(a + b tau)/sqrt5} in (0, kmax] with I(k) = ((tau/sqrt5) sinc(pi tau k*))^2,
    k* = (a + b - b tau)/(-sqrt5) (star map sqrt5 -> -sqrt5) [SRC 6, Grimm & Baake 2014 eq. (11)]."""
    s5 = np.sqrt(5)
    out = []
    for b in range(-amax, amax + 1):
        for a in range(-3 * amax, 3 * amax + 1):
            k = (a + b * TAU) / s5
            if 0 < k <= kmax:
                ks = (a + b - b * TAU) / (-s5)
                arg = np.pi * TAU * ks
                sinc = 1.0 if arg == 0 else np.sin(arg) / arg
                out.append((k, (TAU / s5 * sinc) ** 2, a, b))
    return sorted(out, key=lambda r: -r[1])


def fibonacci_module(kmax, kstar_max):
    """D26: every Fourier module point k = (a + b tau)/sqrt5 in (0, kmax] with |k*| <= kstar_max, k* = (a + b - b tau)/(-sqrt5),
    enumerated exactly (b = k + k*, so |b| <= kmax + kstar_max; no amax truncation). Same intensity as fibonacci_peaks:
    I(k) = ((tau/sqrt5) sinc(pi tau k*))^2 [SRC 6]. Returns [(k, I, a, b)] sorted by I descending."""
    s5 = np.sqrt(5)
    out = []
    B = int(np.ceil(kmax + kstar_max)) + 1
    for b in range(-B, B + 1):
        lo = max(-b * TAU, -s5 * kstar_max - b * (1 - TAU))
        hi = min(s5 * kmax - b * TAU, s5 * kstar_max - b * (1 - TAU))
        for a in range(int(np.floor(lo)), int(np.ceil(hi)) + 1):
            k = (a + b * TAU) / s5
            ks = (a + b - b * TAU) / (-s5)
            if 0 < k <= kmax and abs(ks) <= kstar_max:
                arg = np.pi * TAU * ks
                sinc = 1.0 if arg == 0 else np.sin(arg) / arg
                out.append((k, (TAU / s5 * sinc) ** 2, a, b))
    return sorted(out, key=lambda r: -r[1])


def beta_hermite(N, beta, rng):
    """Scaled Dumitriu-Edelman beta-Hermite tridiagonal: diag N(0,1), off chi_{beta k}/sqrt(2), k = N-1..1.
    Semicircle radius sqrt(2 beta N) (the radius convention traced in 0b F19); returns (eigenvalues, radius)."""
    from scipy.linalg import eigvalsh_tridiagonal
    d = rng.standard_normal(N)
    e = np.sqrt(rng.chisquare(beta * np.arange(N - 1, 0, -1))) / np.sqrt(2)
    return eigvalsh_tridiagonal(d, e), float(np.sqrt(2 * beta * N))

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

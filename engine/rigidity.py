"""Rigidity criterion for unfolded-mode Farey/contrast (ENGINE_V2_SPEC.md D14).

D = max |N(t) - (a + rho t)| over the span after the least-squares linear fit, with N the counting function (both
sides of every jump are scored). Passes iff D * f_max <= C_RIG * (K + 1): the residual's frequency smear
D f_max / T is at most C_RIG resolution widths. For a non-rigid train D grows like sqrt(rho T) whatever kernel
an estimated unfold uses, which is why self-estimated unfolds are refused for the contrast.
"""
import numpy as np

from .sf import _check_events

C_RIG = 0.5


def counting_residual(x):
    x = _check_events(x)
    k = np.arange(x.size, dtype=np.float64)
    mid = k + 0.5                                         # N jumps from k to k+1 at x_k
    A = np.column_stack([np.ones_like(x), x - x[0]])
    (a, rho), *_ = np.linalg.lstsq(A, mid, rcond=None)
    fit = a + rho * (x - x[0])
    D = float(max(np.max(np.abs(k - fit)), np.max(np.abs(k + 1 - fit))))
    return D, float(rho), float(a)


def rigidity(x, f_max, K=5):
    """f_max in cycles per mean spacing. Returns dict(D, rho, smear_over_W, passes)."""
    D, rho, a = counting_residual(x)
    ratio = D * f_max / (C_RIG * (max(K, 1) + 1))
    return dict(D=D, rho=rho, a=a, f_max=f_max, K=K, c_rig=C_RIG, smear_over_allowed=ratio, passes=bool(ratio <= 1.0))

# SPDX-License-Identifier: AGPL-3.0-or-later
"""Δρ₄ = ρ₄(CS08 printed J₁₃ sign) − ρ₄(corrected), computed directly. In cs4fast.FastZeta.J13p the S13 piece carries
the zero phase vector, and R₄ takes the (1,3) and (3,1) index terms with prefactor ℓ⁰, so
Δρ₄ = −2·Σ_{(P,M): sizes (1,3),(3,1)} S13(singleton; triple) / ℓ⁴ (unit-spacing points, raw x = 2πd/ℓ)."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("cs4", "ph2", "ph2r2"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
import cs4fast as F  # noqa: E402
import cs4lib as C  # noqa: E402


def delta_rho4(Z, ds):
    L = float(Z.ell)
    xs = [2 * math.pi * np.asarray(d, float) / L for d in ds]
    tot = np.zeros(xs[0].shape, complex)
    for P, M in C.index_terms(4):
        if sorted((len(P), len(M))) != [1, 3]:
            continue
        A = [F.mk(+1, p, xs[p]) for p in P]
        B = [F.mk(-1, m, xs[m]) for m in M]
        if len(A) > len(B):
            A, B = B, A
        tot += Z.S13(A[0].v, *[b.v for b in B])
    return -2 * tot / L ** 4

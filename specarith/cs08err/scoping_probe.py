# SPDX-License-Identifier: AGPL-3.0-or-later
# CS08 errata design scoping (2026-11-09), model only, no zero data: printed-vs-corrected rho4 at a few points.
# Run from specarith/cs4: python ../cs08err/scoping_probe.py
# design scoping, model only (no zero data): size of printed-vs-corrected differences in rho4
import sys, os, math, time
sys.path.insert(0, os.getcwd())
import numpy as np
import cs4fast as F
import route_a_zeta as RZ
from cs4fast import pexp

class S13P(F.FastZeta):
    def S13(self, *a): return -F.FastZeta.S13(self, *a)

class AstarP(F.FastZeta):
    def Astar(self, a1, a2, b1, b2):
        def f(P, p, lp, a1, a2, b1, b2):
            zp = lambda x: 1 / (1 - P(-x))
            Zp = lambda X, Y: np.prod([1 / zp(1 + x + y) for x in X for y in Y], axis=0)
            A_, B_ = (a1, a2), (b1, b2); mA, mB = tuple(-x for x in A_), tuple(-x for x in B_)
            pref = Zp(A_, B_) * Zp(mA, mB) / (Zp(A_, mA) * Zp(B_, mB))
            T1 = zp(1 - a1 - b1) * zp(1 - a2 - b1) * zp(b2 - b1) / (zp(1) * zp(-a1 - b1) * zp(-a2 - b1) * zp(1 + b2 - b1))
            T2 = zp(1 - a1 - b2) * zp(1 - a2 - b2) * zp(b1 - b2) / (zp(1) * zp(-a1 - b2) * zp(-a2 - b2) * zp(1 + b1 - b2))
            return pref * P(-(a1 + a2 + b1 + b2)) * (1 + T1 + T2)
        return self.psum(f, a1, a2, b1, b2, prod=True)

for t in (2*math.pi*math.exp(9.0), 2*math.pi*math.exp(11.5)):
    for pmax in (10_000, 100_000):
        Zc, Zs, Za = F.FastZeta(t, pmax), S13P(t, pmax), AstarP(t, pmax)
        for (y, a, b) in ((0.02, 0.45, 0.9), (0.1, 0.45, 0.9), (0.3, 1.0, 2.0), (0.5, 1.3, 2.1)):
            ds = [np.array([0.0]), np.array([y]), np.array([a]), np.array([b])]
            rc = RZ.rho(Zc, ds)[0].real; rs = RZ.rho(Zs, ds)[0].real; ra = RZ.rho(Za, ds)[0]
            print(f"ell {math.log(t/2/math.pi):.1f} pmax {pmax:>6} (y,a,b)=({y},{a},{b}) rho4_c {rc:+.4e}  dS13 {rs-rc:+.3e}  dA* {complex(ra-rc):.3e}")

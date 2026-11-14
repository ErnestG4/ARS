#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check of the bracket in A* (Conrey–Snaith 2008, eqs. (5.40)/(5.45); arXiv:0803.2795v1 (206)/(211)).

Standalone (Python 3 + numpy), a few seconds. With S = {a1, a2} and T = {b1, b2}, the paper's definition
(eqs. (Azeta), (Aptheta)) gives the Euler factor of A* = A_zeta(T-, S-; S, T) as

    F_p = Z_p(T-, S-; S, T) * Integral_0^1 A_{p,theta}(T-, S-; S, T) d theta.

The script computes the theta-integral by the trapezoidal rule (the integrand is analytic and periodic, so it converges
geometrically) and compares F_p with

    printed:   Z_p(T-, S-; S, T) * p^-sigma * (1 + Y1 + Y2)
    corrected: Z_p(T-, S-; S, T) * p^-sigma * (1 - Y1 - Y2),     sigma = a1 + a2 + b1 + b2,

with Y1 = z_p(1-a1-b1) z_p(1-a2-b1) z_p(b2-b1) / [z_p(1) z_p(-a1-b1) z_p(-a2-b1) z_p(1+b2-b1)] and Y2 = Y1(b1 <-> b2).
It also prints |F_p - 1| at large p: the definition's factor tends to 1, the printed one to 2p^-sigma - 1.

Exit 0 iff, at every case, the corrected form matches the definition to 1e-12 (relative) and the printed form differs
by more than 1e-2.
  cs08_e1_check.py [--json OUT]
"""
import json
import sys

import numpy as np

NODES = 4096


def zp(p, x):
    return 1.0 / (1.0 - p ** (-x))


def zpt(p, x, e):
    return 1.0 / (1.0 - e * p ** (-x))


def Zp(p, A, B):
    out = 1.0 + 0j
    for a in A:
        for b in B:
            out /= zp(p, 1 + a + b)
    return out


def Zratio(p, A, B, C, D):
    return Zp(p, A, B) * Zp(p, C, D) / (Zp(p, A, D) * Zp(p, B, C))


def theta_integral(p, A, B, C, D, n=NODES):
    e = np.exp(2j * np.pi * np.arange(n) / n)
    f = np.ones(n, complex)
    for a in A:
        f *= zpt(p, 0.5 + a, 1 / e)
    for b in B:
        f *= zpt(p, 0.5 + b, e)
    for c in C:
        f /= zpt(p, 0.5 + c, 1 / e)
    for d in D:
        f /= zpt(p, 0.5 + d, e)
    return f.mean()


def factors(p, a1, a2, b1, b2):
    S, T = (a1, a2), (b1, b2)
    Tm, Sm = (-b1, -b2), (-a1, -a2)
    zr = Zratio(p, Tm, Sm, S, T)
    F_def = zr * theta_integral(p, Tm, Sm, S, T)
    sig = a1 + a2 + b1 + b2

    def Y(b, c):
        return (zp(p, 1 - a1 - b) * zp(p, 1 - a2 - b) * zp(p, c - b)
                / (zp(p, 1) * zp(p, -a1 - b) * zp(p, -a2 - b) * zp(p, 1 + c - b)))

    Y1, Y2 = Y(b1, b2), Y(b2, b1)
    pre = zr * p ** (-sig)
    return F_def, pre * (1 - Y1 - Y2), pre * (1 + Y1 + Y2), 2 * p ** (-sig) - 1


CASES = [  # (a1, a2, b1, b2): imaginary shifts as in the correlation functions, and two with small real parts
    (0.31j, -0.17j, 0.23j, -0.41j),
    (0.9j, 0.4j, -0.6j, 0.25j),
    (0.05 + 0.2j, -0.03 - 0.5j, 0.04 + 0.33j, -0.06 + 0.11j),
    (0.1 - 0.3j, 0.07 + 0.6j, -0.08 - 0.2j, 0.02 + 0.45j),
]
PRIMES = [2, 3, 5, 7, 101, 1009]
LARGE_P = [10007, 1000003]


def main(argv):
    rows, ok = [], True
    for i, c in enumerate(CASES):
        for p in PRIMES:
            F, Fc, Fp, _ = factors(p, *c)
            rc, rp = abs(Fc - F) / abs(F), abs(Fp - F) / abs(F)
            ok &= rc < 1e-12 and rp > 1e-2
            rows.append(dict(case=i, p=p, rel_corrected=rc, rel_printed=rp))
        for p in LARGE_P:
            F, Fc, Fp, lim = factors(p, *c)
            rows.append(dict(case=i, p=p, def_minus_1=abs(F - 1), printed_minus_1=abs(Fp - 1),
                             printed_minus_limit=abs(Fp - lim)))
    rc_max = max(r["rel_corrected"] for r in rows if "rel_corrected" in r)
    rp_min = min(r["rel_printed"] for r in rows if "rel_printed" in r)
    print("definition vs corrected bracket: max relative difference %.1e (%d cases x %d primes)" % (
        rc_max, len(CASES), len(PRIMES)))
    print("definition vs printed bracket:   min relative difference %.3f" % rp_min)
    for r in rows:
        if "def_minus_1" in r:
            print("case %d, p = %d: |F_def - 1| = %.1e   |F_printed - 1| = %.3f   |F_printed - (2p^-sigma - 1)| = %.1e"
                  % (r["case"], r["p"], r["def_minus_1"], r["printed_minus_1"], r["printed_minus_limit"]))
    print("RESULT:", "corrected bracket matches the definition; printed does not" if ok else "CHECK FAILED")
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
        with open(out, "w") as fh:
            json.dump(dict(holds=bool(ok), max_rel_corrected=rc_max, min_rel_printed=rp_min, nodes=NODES,
                           rows=rows), fh, indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

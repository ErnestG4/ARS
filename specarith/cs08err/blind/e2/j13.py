"""J_{zeta,t}({a};{b1,b2,b3}) : closed form vs two independent numerical evaluations.

(1) closed form derived in REPORT.md
(2) finite differences of the ratios-conjecture expression R_{zeta,t}(A,B;C,D)
    (Conjecture ratiozeta, X_t -> exp(-l * sum), A_zeta truncated to p<=7, the
    theta-integral done by trapezoid quadrature, not in closed form), then
    d/da d/db1 d/db2 d/db3 at C=A, D=B
(3) direct evaluation of Theorem Jzeta's J* with c_{S,T} by theta-quadrature
"""
import itertools
import mpmath as mp

mp.mp.dps = 90
PR = [2, 3, 5, 7]
t = mp.mpf(16190000)
ell = mp.log(t / (2 * mp.pi))
NTH = 700  # trapezoid nodes for theta integrals

PTS = {
    "Q1": (mp.mpc(0.05, 0.13), mp.mpc(0.04, -0.21), mp.mpc(0.06, 0.31), mp.mpc(0.03, -0.47)),
    "Q2": (mp.mpc(0.03, 0.40), mp.mpc(0.07, 0.05), mp.mpc(0.05, -0.25), mp.mpc(0.04, 0.53)),
    "Q3": (mp.mpc(0.06, -0.11), mp.mpc(0.05, 0.27), mp.mpc(0.03, 0.19), mp.mpc(0.07, -0.42)),
}
# make the decimal inputs exact decimals (avoid binary float of 0.05 etc.)
def _exact(z):
    return mp.mpc(mp.mpf(mp.nstr(z.real, 15)), mp.mpf(mp.nstr(z.imag, 15)))
PTS = {k: tuple(_exact(z) for z in v) for k, v in PTS.items()}

zeta = mp.zeta
def lzeta(s):  # zeta'/zeta(s)
    return mp.zeta(s, derivative=1) / mp.zeta(s)

# ---------------------------------------------------------------- closed form
def A_fac(x):
    r = mp.mpf(1)
    for p in PR:
        r *= 1 - ((1 - mp.power(p, -x)) / (p - 1)) ** 2
    return r

def closed_form(a, b):
    lp = {p: mp.log(p) for p in PR}
    # S=T=empty: single prime sum
    P0 = mp.fsum(lp[p] ** 4 * mp.fprod(1 / (mp.power(p, 1 + a + bj) - 1) for bj in b) for p in PR)
    terms = []
    for k in range(3):
        i, j = [m for m in range(3) if m != k]
        x = a + b[k]
        Q = mp.exp(-ell * x) * zeta(1 + x) * zeta(1 - x)
        Af = A_fac(x)
        def g(p, m):
            return 1 / (mp.power(p, 1 + b[m] - b[k]) - 1)
        def h(p, m):
            return 1 / (mp.power(p, 1 + a + b[m]) - 1)
        def lam(p):
            return (mp.power(p, -x) - mp.mpf(1) / p) / (1 - mp.mpf(2) / p + mp.power(p, -1 - x))
        def Psing(m):
            return mp.fsum(lp[p] * (lam(p) * g(p, m) - h(p, m)) for p in PR)
        def H1(m):
            return lzeta(1 + b[m] - b[k]) - lzeta(1 + a + b[m]) + Psing(m)
        Ppair = mp.fsum(lp[p] ** 2 * lam(p) * (1 - lam(p)) * g(p, i) * g(p, j) for p in PR)
        Dk = Q * Af * (H1(i) * H1(j) + Ppair)
        terms.append(dict(k=k + 1, Q=Q, A=Af, Psing_i=Psing(i), Psing_j=Psing(j), Ppair=Ppair,
                          H_i=H1(i), H_j=H1(j), D=Dk))
    J = P0 + mp.fsum(d["D"] for d in terms)
    return J, P0, terms

# ------------------------------------------- (2) ratios conjecture R, quadrature
def zpth(th, x):  # z_{p,theta}(x) = (1 - e(theta) p^-x)^-1, p bound outside
    raise NotImplementedError

def Ap_theta(p, th, A, B, C, D):
    e = mp.expj(2 * mp.pi * th)
    ei = 1 / e
    num = mp.mpf(1)
    for al in A:
        num /= (1 - ei * mp.power(p, -(mp.mpf(1) / 2 + al)))
    for be in B:
        num /= (1 - e * mp.power(p, -(mp.mpf(1) / 2 + be)))
    for ga in C:
        num *= (1 - ei * mp.power(p, -(mp.mpf(1) / 2 + ga)))
    for de in D:
        num *= (1 - e * mp.power(p, -(mp.mpf(1) / 2 + de)))
    return num

def theta_int(p, A, B, C, D):
    return mp.fsum(Ap_theta(p, mp.mpf(n) / NTH, A, B, C, D) for n in range(NTH)) / NTH

def Zz(X, Y):
    return mp.fprod(zeta(1 + x + y) for x in X for y in Y)

def Zp(p, X, Y):
    return mp.fprod((1 - mp.power(p, -(1 + x + y))) for x in X for y in Y)  # z_p^{-1}

def Acal(A, B, C, D):
    r = mp.mpf(1)
    for p in PR:
        r *= Zp(p, A, B) * Zp(p, C, D) / (Zp(p, A, D) * Zp(p, B, C)) * theta_int(p, A, B, C, D)
    return r

def R(A, B, C, D):
    tot = mp.mpf(0)
    for r in range(0, min(len(A), len(B)) + 1):
        for S in itertools.combinations(range(len(A)), r):
            for T in itertools.combinations(range(len(B)), r):
                Sv = [A[i] for i in S]; Tv = [B[i] for i in T]
                Sb = [A[i] for i in range(len(A)) if i not in S]
                Tb = [B[i] for i in range(len(B)) if i not in T]
                AA = Sb + [-x for x in Tv]
                BB = Tb + [-x for x in Sv]
                X = mp.exp(-ell * (mp.fsum(Sv) + mp.fsum(Tv)))
                Zr = Zz(AA, BB) * Zz(C, D) / (Zz(AA, D) * Zz(BB, C))
                tot += X * Zr * Acal(AA, BB, C, D)
    return tot

def fd_J(a, b, h):
    """central 4-variable mixed difference, C={a}, D={b} held fixed"""
    C = [a]; D = list(b)
    tot = mp.mpf(0)
    for sg in itertools.product((1, -1), repeat=4):
        A = [a + sg[0] * h]
        B = [b[m] + sg[m + 1] * h for m in range(3)]
        tot += mp.fprod(sg) * R(A, B, C, D)
    return tot / (2 * h) ** 4

# ------------------------------------- (3) Theorem Jzeta J*, cumulants by quadrature
def theorem_J(a, b):
    lp = {p: mp.log(p) for p in PR}
    ths = [mp.mpf(n) / NTH for n in range(NTH)]
    def Xa(p, th, y):  # z'_{p,-theta}/z_{p,-theta}(1/2+y)
        u = mp.expj(-2 * mp.pi * th) * mp.power(p, -(mp.mpf(1) / 2 + y))
        return -lp[p] * u / (1 - u)
    def Yb(p, th, y):  # z'_{p,theta}/z_{p,theta}(1/2+y)
        u = mp.expj(2 * mp.pi * th) * mp.power(p, -(mp.mpf(1) / 2 + y))
        return -lp[p] * u / (1 - u)
    # S=T=empty: weight 1; only partition with nonzero blocks -> but compute all
    # set partitions honestly with moments by quadrature.
    def cumulant(moment, W):
        # sum over set partitions of W of (-1)^{J-1}(J-1)! prod moment(block)
        tot = mp.mpf(0)
        for part in set_partitions(list(W)):
            J = len(part)
            tot += (-1) ** (J - 1) * mp.factorial(J - 1) * mp.fprod(moment(bl) for bl in part)
        return tot
    total = mp.mpf(0)
    # ---- S=T=empty
    vars0 = ["a", "b0", "b1", "b2"]
    Hz = {}
    def Hcal0(W):
        W = tuple(sorted(W))
        val = mp.mpf(0)
        if len(W) == 2 and "a" in W:
            m = int([w for w in W if w != "a"][0][1])
            val += mp.zeta(1 + a + b[m], derivative=2) / zeta(1 + a + b[m]) - lzeta(1 + a + b[m]) ** 2
            for p in PR:  # (z_p'/z_p)'(1+y) = log^2 p * p^y.. : d/dy[-log p/(p^y-1)] = log^2p p^y/(p^y-1)^2
                y = 1 + a + b[m]
                val -= lp[p] ** 2 * mp.power(p, y) / (mp.power(p, y) - 1) ** 2
        for p in PR:
            fac = {}
            for th in ths:
                pass
            def mom(bl):
                s = mp.mpf(0)
                for th in ths:
                    pr = mp.mpf(1)
                    for w in bl:
                        pr *= Xa(p, th, a) if w == "a" else Yb(p, th, b[int(w[1])])
                    s += pr
                return s / NTH
            val += cumulant(mom, W)
        return val
    s0 = mp.mpf(0)
    for part in set_partitions(vars0):
        s0 += mp.fprod(Hcal0(bl) for bl in part)
    total += s0
    out = {"S=T=0": s0}
    # ---- S={a}, T={b_k}
    for k in range(3):
        rest = [m for m in range(3) if m != k]
        x = a + b[k]
        Q = mp.exp(-ell * x) * zeta(1 + x) * zeta(1 - x)
        Sm = [-b[k]]; Tm = [-a]
        Aval = Acal(Sm, Tm, [a], [b[k]])  # A_zeta(T^-,S^-;S,T)
        def Hcal(W, k=k):
            val = mp.mpf(0)
            if len(W) == 1:
                m = W[0]
                val += lzeta(1 + b[m] - b[k]) - lzeta(1 + b[m] + a)
                for p in PR:
                    zp = lambda y: -lp[p] / (mp.power(p, y) - 1)
                    val -= zp(1 + b[m] - b[k]) - zp(1 + b[m] + a)
            for p in PR:
                ws = [Ap_theta(p, th, Sm, Tm, [a], [b[k]]) for th in ths]
                norm = mp.fsum(ws)
                def mom(bl):
                    return mp.fsum(ws[n] * mp.fprod(Yb(p, ths[n], b[m]) for m in bl) for n in range(NTH)) / norm
                val += cumulant(mom, W)
            return val
        sk = mp.mpf(0)
        for part in set_partitions(rest):
            sk += mp.fprod(Hcal(bl) for bl in part)
        total += Q * Aval * sk
        out["k=%d" % (k + 1)] = Q * Aval * sk
    return total, out

def set_partitions(lst):
    if not lst:
        yield []
        return
    first, rest = lst[0], lst[1:]
    for p in set_partitions(rest):
        yield [[first]] + p
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]

if __name__ == "__main__":
    import sys
    print("ell =", mp.nstr(ell, 20))
    for name, (a, b1, b2, b3) in PTS.items():
        b = [b1, b2, b3]
        J, P0, terms = closed_form(a, b)
        print("=" * 70)
        print(name, "closed form J =", mp.nstr(J.real, 15), mp.nstr(J.imag, 15))
        print("   P0 (S=T=empty prime sum) =", mp.nstr(P0.real, 15), mp.nstr(P0.imag, 15))
        for d in terms:
            print("   k=%d D_k =" % d["k"], mp.nstr(d["D"].real, 15), mp.nstr(d["D"].imag, 15))
            print("        Q_k=", mp.nstr(d["Q"], 12), " A(x)=", mp.nstr(d["A"], 12))
            print("        Psing_i=", mp.nstr(d["Psing_i"], 12), " Psing_j=", mp.nstr(d["Psing_j"], 12))
            print("        Ppair  =", mp.nstr(d["Ppair"], 12))
            print("        H_i=", mp.nstr(d["H_i"], 12), " H_j=", mp.nstr(d["H_j"], 12))
        sys.stdout.flush()
        if "--check" in sys.argv:
            Jt, out = theorem_J(a, b)
            print("   theorem J* (quadrature cumulants) =", mp.nstr(Jt, 15), " |diff|=", mp.nstr(abs(Jt - J), 3))
            print("      S=T=0 part:", mp.nstr(out["S=T=0"], 15), " vs P0 diff", mp.nstr(abs(out["S=T=0"] - P0), 3))
            for h in (mp.mpf("1e-7"), mp.mpf("5e-8")):
                Jf = fd_J(a, b, h)
                print("   finite-diff of R, h=%s:" % mp.nstr(h, 2), mp.nstr(Jf, 15), " |diff|=", mp.nstr(abs(Jf - J), 3))
            sys.stdout.flush()

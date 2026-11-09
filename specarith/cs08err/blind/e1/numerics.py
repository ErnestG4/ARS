import mpmath as mp
mp.mp.dps = 40
def e(t): return mp.exp(2j*mp.pi*t)
def zp(x,p): return 1/(1-mp.power(p,-x))
def zpt(x,p,th): return 1/(1-e(th)*mp.power(p,-x))
def Zp2(A,B,p):
    r = mp.mpf(1)
    for a in A:
        for b in B: r *= 1/zp(1+a+b,p)
    return r
def Zp4(A,B,C,D,p): return Zp2(A,B,p)*Zp2(C,D,p)/(Zp2(A,D,p)*Zp2(B,C,p))
def Apt(A,B,C,D,p,th):
    num = mp.mpf(1); den = mp.mpf(1)
    for a in A: num *= zpt(mp.mpf(1)/2+a,p,-th)
    for b in B: num *= zpt(mp.mpf(1)/2+b,p,th)
    for c in C: den *= zpt(mp.mpf(1)/2+c,p,-th)
    for d in D: den *= zpt(mp.mpf(1)/2+d,p,th)
    return num/den
def F_direct(a1,a2,b1,b2,p):
    A=[a1,a2]; B=[b1,b2]; Am=[-a for a in A]; Bm=[-b for b in B]
    pre = Zp4(Bm,Am,A,B,p)
    I = mp.quad(lambda th: Apt(Bm,Am,A,B,p,th), mp.linspace(0,1,9))
    return pre*I
def F_closed(a1,a2,b1,b2,p):
    p = mp.mpf(p); q = 1/p
    al = [mp.power(p,-a1), mp.power(p,-a2)]; be = [mp.power(p,-b1), mp.power(p,-b2)]
    Sm = sum(a*b for a in al for b in be)            # sum p^{-a_i-b_j}
    Sp = sum(1/(a*b) for a in al for b in be)        # sum p^{a_i+b_j}
    rho = 4 + al[0]/al[1] + al[1]/al[0] + be[0]/be[1] + be[1]/be[0]
    sig = al[0]*al[1]*be[0]*be[1]                    # p^{-(a1+a2+b1+b2)}
    Q = 1 + q*(Sm-rho) + q**2*(sig-1/sig-2*Sm+2*Sp+rho-2) + q**3*(rho-3*Sp) + q**4*(2/sig-1)
    num = mp.mpf(1)
    for a in al:
        for b in be: num *= (1-q*a*b)
    den = (1-q)**4*(1-q*al[1]/al[0])*(1-q*al[0]/al[1])*(1-q*be[1]/be[0])*(1-q*be[0]/be[1])
    return num*Q/den
pts = {'P1':(0.05+0.13j,0.04-0.21j,0.06+0.31j,0.03-0.17j),
       'P2':(0.03+0.40j,0.07+0.05j,0.05-0.25j,0.04+0.33j),
       'P3':(0.06-0.11j,0.05+0.27j,0.03+0.19j,0.07-0.42j)}
# exact decimal inputs
def mpc(z): return mp.mpc(mp.mpf(repr(z.real)), mp.mpf(repr(z.imag)))
rows=[]
for name,P in pts.items():
    P = [mpc(z) for z in P]
    for p in (2,3,5,7,101,1009):
        fc = F_closed(*P,p); fd = F_direct(*P,p)
        rel = abs(fc-fd)/abs(fc)
        rows.append((name,p,fc,fd,rel))
        print(name, p, mp.nstr(fc.real,15,strip_zeros=False), mp.nstr(fc.imag,15,strip_zeros=False), mp.nstr(fd.real,15,strip_zeros=False), mp.nstr(fd.imag,15,strip_zeros=False), mp.nstr(rel,3))
with open('/home/combust/tmp/claude/cs08blind/e1/table.md','w') as f:
    f.write("| point | p | closed Re | closed Im | quadrature Re | quadrature Im | rel. diff |\n|---|---|---|---|---|---|---|\n")
    for name,p,fc,fd,rel in rows:
        f.write(f"| {name} | {p} | {mp.nstr(fc.real,15,strip_zeros=False)} | {mp.nstr(fc.imag,15,strip_zeros=False)} | {mp.nstr(fd.real,15,strip_zeros=False)} | {mp.nstr(fd.imag,15,strip_zeros=False)} | {mp.nstr(rel,3)} |\n")
# large-p behaviour
P=[mpc(z) for z in pts['P1']]
for p in (10**3+9, 10**4+7, 10**5+3, 10**6+3):
    fc=F_closed(*P,p); print('p',p,'|F-1|*p^2 =', mp.nstr(abs(fc-1)*p**2,8))

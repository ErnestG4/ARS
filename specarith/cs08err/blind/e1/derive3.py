import sympy as sp, pickle
a1,a2,b1,b2,q = sp.symbols('alpha1 alpha2 beta1 beta2 q')
Q = pickle.load(open('/home/combust/tmp/claude/cs08blind/e1/Q.pkl','rb'))
Sm = (a1+a2)*(b1+b2); Sp = (1/a1+1/a2)*(1/b1+1/b2)
rho = (a1+a2)*(1/a1+1/a2) + (b1+b2)*(1/b1+1/b2)
sig = a1*a2*b1*b2
Qs = 1 + q*(Sm-rho) + q**2*(sig-1/sig-2*Sm+2*Sp+rho-2) + q**3*(rho-3*Sp) + q**4*(2/sig-1)
print("Q symmetric form check:", sp.simplify(Q-Qs))
F = sp.Mul(*[(1-q*a*b) for a in (a1,a2) for b in (b1,b2)])*Qs/((1-q)**4*(1-q*a2/a1)*(1-q*a1/a2)*(1-q*b2/b1)*(1-q*b1/b2))
ser = sp.series(F, q, 0, 3).removeO()
c = sp.collect(sp.expand(ser), q, evaluate=False)
for k in sorted(c, key=lambda k: sp.degree(k,q)):
    print(k, ":", sp.factor(sp.simplify(c[k])))
# also check direct q-expansion of I*pref against the original pickled F with X^2=q
Forig,_ = pickle.load(open('/home/combust/tmp/claude/cs08blind/e1/F.pkl','rb'))
X=sp.symbols('X')
print("closed form == residue form:", sp.simplify(Forig.subs(X, sp.sqrt(q)) - F))

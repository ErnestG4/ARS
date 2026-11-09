# Symbolic derivation of F_p via residues; X = p^{-1/2}, al_i = p^{-a_i}, be_j = p^{-b_j}
import sympy as sp
X, a1, a2, b1, b2, x = sp.symbols('X alpha1 alpha2 beta1 beta2 x')
al = [a1, a2]; be = [b1, b2]
u_a = [X*a for a in al]; v_a = [X/a for a in al]
u_b = [X*b for b in be]; v_b = [X/b for b in be]
# integrand N(x), x = e(theta)
N = sp.Mul(*[(1-u/x) for u in u_a])*sp.Mul(*[(1-x*u) for u in u_b]) / (
    sp.Mul(*[(1-v/x) for v in v_b])*sp.Mul(*[(1-x*v) for v in v_a]))
f = sp.together(N/x)
# poles inside unit circle: x=0, x=v_b1, x=v_b2
I = sp.residue(f, x, 0)
for vb in v_b:
    I += sp.limit((x-vb)*f, x, vb) if False else sp.simplify(sp.cancel((x-vb)*f).subs(x, vb))
I = sp.simplify(I)
pref = sp.Mul(*[(1-X**2/(a*b))*(1-X**2*a*b) for a in al for b in be]) / (
    sp.Mul(*[(1-X**2*bj/bi) for bi in be for bj in be]) * sp.Mul(*[(1-X**2*aj/ai) for ai in al for aj in al]))
F = sp.factor(sp.cancel(pref*I))
print("I =", sp.factor(I))
print("F =", F)
num, den = sp.fraction(F)
print("num expanded:", sp.expand(num))
print("den:", den)
import pickle
pickle.dump((F, I), open('/home/combust/tmp/claude/cs08blind/e1/F.pkl','wb'))

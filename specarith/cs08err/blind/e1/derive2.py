import sympy as sp, pickle
X, a1, a2, b1, b2 = sp.symbols('X alpha1 alpha2 beta1 beta2')
q = sp.symbols('q')
F, I = pickle.load(open('/home/combust/tmp/claude/cs08blind/e1/F.pkl','rb'))
al=[a1,a2]; be=[b1,b2]
Q = sp.factor(sp.cancel(I*sp.Mul(*[(1-X**2/(a*b)) for a in al for b in be])))
Q = sp.expand(Q).subs(X**2, q)
Q = sp.expand(Q)
print("Q collected in q:")
for k,c in sorted(sp.collect(Q, q, evaluate=False).items(), key=lambda kv: sp.degree(kv[0], q)):
    print(k, ":", sp.factor(c))
# check alternative representation: Q in terms of A-sym and B-sym
pickle.dump(Q, open('/home/combust/tmp/claude/cs08blind/e1/Q.pkl','wb'))

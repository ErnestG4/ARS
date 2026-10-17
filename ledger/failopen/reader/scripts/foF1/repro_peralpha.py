import stub, numpy as np
import brocot_perAlpha as P
from cross_substrate.axes import canonical_spacings, I8_brody_q
rng=np.random.default_rng(20260819)
for name, alpha, mu, maxq in P.CLASSES:
    for i in range(P.N_PER_CLASS):
        if i: P.prepend_cf(alpha,[int(v) for v in rng.integers(1,6,size=int(rng.integers(1,4)))])
for k in range(P.N_GENERIC):
    a=float(rng.random())
    sp=P.predict_partials([1.0,a],[P.DEPTH,P.DEPTH],f_carrier=P.F_CARRIER)
    if sp.freqs.size<20: print('q_of drop freqs',k,a,sp.freqs.size); continue
    cs=canonical_spacings(np.sort(sp.freqs)); s=cs[(cs>0)&(cs<10)]
    if s.size<50: print('I8 drop',k,a,sp.freqs.size,cs.size,s.size)

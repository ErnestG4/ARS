import json, sys
import numpy as np
from math import gcd
def farey(qm):
    sub=[(p,q) for q in range(1,qm+1) for p in range(1,q+1) if gcd(p,q)==1]
    sup=[(q,p) for (p,q) in sub if p!=q]
    return [(p,q) for (p,q) in sub+sup if 1/qm <= p/q <= qm]
def drops(z, minq):
    d=0; kept=0; npool=0
    for p,q in farey(8):
        f=p/q
        if f<=0.5: continue
        el=np.sort(z[(z>=1.5*f)&(z<=301*f)])
        thr=0.02*f/(0.05*(2/(p+q))**2)
        qu=el[el>=thr]
        if qu.size<minq: d+=1; continue
        kept+=1; npool+=qu.size-1
    return d,kept,npool
D='/home/combust/fmexplorer/criticality_tool/data/'
c=json.load(open(D+'dirichlet_zeros.json'))
tot=0; small=0; nd=0
for x in c:
    z=np.array(x['zeros']);
    if z.size and z[0]<1e-6: z=z[1:]
    d,k,n=drops(z,11); nd+=d; tot+=n; small+= (n<=50)
print('dirichlet chars',len(c),'band drops',nd,'pooled',tot,'chars pooled<=50',small)
l=json.load(open(D+'lmfdb_zeros.json.bak_h200'))
tot=0; small=0; nd=0; mx=0
for x in l:
    z=np.array(x['zeros']); mx=max(mx,z.max())
    d,k,n=drops(z,11); nd+=d; tot+=n; small+=(n<=50)
print('lmfdb curves',len(l),'band drops',nd,'pooled',tot,'pooled<=50',small,'maxzero',mx, 'minzeros',min(x['n_zeros'] for x in l))
tot=0; small=0; nd=0; ins=0
for x in l:
    z=np.array(x['zeros']); z=z[z<=200.0]
    d,k,n=drops(z,11); nd+=d; tot+=n; small+=(n<=50); ins+=(n<50)
print('lmfdb@200 band drops',nd,'pooled',tot,'pooled<=50',small,'insufficient(<50)',ins, 'min nz', min((np.array(x['zeros'])<=200).sum() for x in l))

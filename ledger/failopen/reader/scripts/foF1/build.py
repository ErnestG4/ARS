import json, glob
L=[json.loads(l) for l in open('/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/input_F1.jsonl')]
D={}
for f in sorted(glob.glob('d_*.tsv')):
    for ln in open(f):
        ln=ln.rstrip('\n')
        if not ln: continue
        ref,line,pat,disp,claims,reason=ln.split('\t')
        D[(ref,line,pat)]=(disp,claims,reason)
out=['ref\tline\tpattern\tdisposition\tclaims\treason']; miss=0
for d in L:
    for h in d['hits']:
        k=(d['ref'],str(h['line']),h['pattern'])
        if k in D: out.append('\t'.join(k+D[k]))
        else: miss+=1
open('/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/F1.tsv','w').write('\n'.join(out)+'\n')
print(len(out)-1,'written', miss,'missing')
from collections import Counter; print(Counter(v[0] for v in D.values()))

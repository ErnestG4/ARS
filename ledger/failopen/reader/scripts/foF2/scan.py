import glob, os, json, sys
ROOT=sys.argv[1]; KEYS=("ks_p","ks_o","ks_u")
ok=0; bad=[]
def walk(o,p):
    global ok
    if isinstance(o,dict):
        if all(k in o for k in KEYS) and "n" in o:
            try: int(o["n"]); [float(o[k]) for k in KEYS]; ok+=1
            except (TypeError,ValueError): bad.append((p,{k:o.get(k) for k in KEYS+("n",)}))
        for v in o.values(): walk(v,p)
    elif isinstance(o,list):
        for v in o: walk(v,p)
files=[f for pat in ("**/*.json","**/*.jsonl") for f in glob.glob(os.path.join(ROOT,pat),recursive=True) if "/.git/" not in f]
for f in files:
    txt=open(f,errors="replace").read()
    if not any(k in txt for k in KEYS): continue
    rel=os.path.relpath(f,ROOT)
    if f.endswith(".jsonl"):
        for l in txt.splitlines():
            if l.strip(): walk(json.loads(l),rel)
    else: walk(json.loads(txt),rel)
print("ok",ok,"bad",len(bad))
from collections import Counter
print(Counter(p for p,_ in bad).most_common(10)); print(bad[:3])

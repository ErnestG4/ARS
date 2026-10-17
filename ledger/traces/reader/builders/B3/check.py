import json, re, os
ROOT="/home/combust/fmexplorer/ARS_legacy_main"
d=json.load(open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B3.json"))
bad=[]
for c in d["claims"]:
    for k,ref,note,g in c["deps"]:
        if ":" in ref and ref.split(":")[0].endswith(".py") and not ref.startswith("$HOME"):
            path,name=ref.split(":",1)
            fp=os.path.join(ROOT,path)
            if not os.path.exists(fp): bad.append((c["id"],ref,"nofile")); continue
            src=open(fp).read()
            parts=name.split(".")
            if len(parts)==1:
                ok=re.search(rf"^(def|class) {re.escape(name)}\b",src,re.M) or re.search(rf"^{re.escape(name)}\s*=",src,re.M)
            else:
                ok=re.search(rf"^class {parts[0]}\b",src,re.M) and re.search(rf"^\s+def {parts[1]}\b",src,re.M)
            if not ok: bad.append((c["id"],ref,"noname"))
        elif ref.endswith((".py",".md",".json",".parquet",".sh")) and not ref.startswith(("$HOME","data/")):
            if not os.path.exists(os.path.join(ROOT,ref)): bad.append((c["id"],ref,"nofile"))
    for f,ev,g,eff in c["flags"]:
        p,ln=ev.rsplit(":",1)
        if not os.path.exists(os.path.join(ROOT,p)): bad.append((c["id"],ev,"flag nofile"))
        else:
            L=open(os.path.join(ROOT,p)).read().splitlines()
            if int(ln)>len(L): bad.append((c["id"],ev,"flag line oob"))
for b in bad: print(b)
print("checked")

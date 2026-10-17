import json, os, re
ROOT="/home/combust/fmexplorer/ARS_legacy_main"
LIVE="/home/combust/fmexplorer/criticality_tool"
d=json.load(open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B1.json"))
bad=[]
for c in d["claims"]:
    for k,ref,note,g in c["deps"]:
        if k=="data":
            if not (os.path.exists(os.path.join(ROOT,ref)) or os.path.exists(os.path.join(LIVE,ref))):
                bad.append((c["id"],"DATA-missing",ref))
            continue
        if k in ("engine","statistic") and ":" not in ref and not ref.endswith((".py",".R")):
            continue
        path,_,name=ref.partition(":")
        fp=os.path.join(ROOT,path)
        if not os.path.exists(fp):
            bad.append((c["id"],"PATH",ref)); continue
        if name:
            src=open(fp).read()
            parts=name.split(".")
            if len(parts)==2:
                ok=re.search(r"^class %s\b"%re.escape(parts[0]),src,re.M) and re.search(r"^\s+def %s\b"%re.escape(parts[1]),src,re.M)
            else:
                ok=re.search(r"^(def|class) %s\b"%re.escape(name),src,re.M) or re.search(r"^%s\s*=" % re.escape(name),src,re.M)
            if not ok: bad.append((c["id"],"NAME",ref))
    for f,ev,g,eff in c["flags"]:
        path,_,ln=ev.rpartition(":")
        fp=os.path.join(ROOT,path)
        if not os.path.exists(fp) or not ln.isdigit(): bad.append((c["id"],"FLAGEV",ev)); continue
        n=sum(1 for _ in open(fp))
        if int(ln)>n: bad.append((c["id"],"FLAGLINE",ev))
for b in bad: print(b)
print("checked", len(d["claims"]))

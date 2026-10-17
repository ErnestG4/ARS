"""H1 reader helper: dump each group's legacy blob to scratch and compute on_main (read-only git)."""
import json, subprocess, sys, os
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
SCR = sys.argv[1]
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H1.jsonl"
meta = []
for i, l in enumerate(open(INP)):
    d = json.loads(l)
    out = os.path.join(SCR, "blobs", f"{i:03d}_{d['blob']}.py")
    txt = subprocess.run(["git", "-C", REPO, "cat-file", "-p", d["blob"]], capture_output=True, check=True).stdout
    open(out, "wb").write(txt)
    r = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{d['path']}"], capture_output=True, text=True)
    om = r.returncode == 0 and r.stdout.strip().startswith(d["blob"])
    meta.append({"i": i, "path": d["path"], "blob": d["blob"], "on_main": om, "main_blob": r.stdout.strip()[:12] if r.returncode == 0 else None})
json.dump(meta, open(os.path.join(SCR, "meta.json"), "w"), indent=0)
print(sum(m["on_main"] for m in meta), "on main of", len(meta))

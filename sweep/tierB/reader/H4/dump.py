"""H4 helper: dump each input group's blob to scratch and record on_main (read-only git plumbing only)."""
import json, subprocess, sys, os
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H4.jsonl"
OUT = sys.argv[1]
meta = []
for i, l in enumerate(open(INP)):
    g = json.loads(l)
    txt = subprocess.run(["git", "-C", REPO, "cat-file", "-p", g["blob"]], capture_output=True, check=True).stdout
    open(os.path.join(OUT, "blobs", f"{i:03d}_{g['blob']}.txt"), "wb").write(txt)
    r = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{g['path']}"], capture_output=True, text=True)
    main = r.stdout.strip() if r.returncode == 0 else None
    meta.append({"i": i, "path": g["path"], "blob": g["blob"], "main_blob": main,
                 "on_main": bool(main and main.startswith(g["blob"]))})
json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=0)
print(sum(m["on_main"] for m in meta), "on main of", len(meta))

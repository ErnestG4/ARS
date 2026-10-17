"""Session aid: each drawn F08 row with the reader's extracted parameters and context at the hits and reading line."""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
REPO = "/home/combust/fmexplorer/criticality_tool"
S = [json.loads(l) for l in open(HERE / "sample.jsonl") if json.loads(l)["family"] == "F08"]
R = {i: json.loads(l) for i, l in enumerate(open(HERE / "H1.jsonl"))}
I = {i: json.loads(l) for i, l in enumerate(open(HERE / "input_H1.jsonl"))}
a, b, ctx = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
for n, s in enumerate(S[a:b], a):
    r, g = R[s["idx"]], I[s["idx"]]
    src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", g["blob"]], capture_output=True, text=True).stdout.splitlines()
    print(f"######## [{n}] H1:{s['idx']} {s['why']} {g['path']} {g['blob']} reader={r['disposition']} {r.get('detail')}")
    print("R:", r["reason"][:330])
    d = r.get("detail") or {}
    lines = sorted({h["line"] for h in g["hits"]} | ({d["reading_line"]} if d.get("reading_line") else set()))
    shown = set()
    for ln in lines[:4]:
        for j in range(max(1, ln - ctx), min(len(src), ln + ctx) + 1):
            if j not in shown:
                print(f"{j:5d}{'>' if j == ln else ' '} {src[j-1][:140]}"); shown.add(j)

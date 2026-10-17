"""Session aid: print each drawn F16 row with +-N lines of context around its hits and the reader's call."""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
REPO = "/home/combust/fmexplorer/criticality_tool"
S = [json.loads(l) for l in open(HERE / "sample.jsonl") if json.loads(l)["family"] == "F16"]
R = {}; I = {}
for h in ("H2", "H3"):
    for i, l in enumerate(open(HERE / f"{h}.jsonl")): R[f"{h}:{i}"] = json.loads(l)
    for i, l in enumerate(open(HERE / f"input_{h}.jsonl")): I[f"{h}:{i}"] = json.loads(l)
a, b, ctx = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 6
for s in S[a:b]:
    k = f"{s['reader']}:{s['idx']}"; r = R[k]; g = I[k]
    src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", g["blob"]], capture_output=True, text=True).stdout.splitlines()
    print(f"######## [{S.index(s)}] {k} {s['why']} {g['path']} {g['blob']} reader={r['disposition']} {r.get('detail')}")
    print("R:", r["reason"][:400])
    lines = sorted({h["line"] for h in g["hits"]} | set(r.get("shape_lines") or []))
    shown = set()
    for ln in lines[:4]:
        for j in range(max(1, ln - ctx), min(len(src), ln + ctx) + 1):
            if j not in shown:
                print(f"{j:5d}{'>' if j == ln else ' '} {src[j-1][:150]}"); shown.add(j)
        print("      ...")

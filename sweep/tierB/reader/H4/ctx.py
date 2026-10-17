"""H4 helper: print hit context and uses of any variable assigned on a hit line."""
import json, re, sys, os
S = sys.argv[1]; sel = set(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else None
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H4.jsonl"
for i, l in enumerate(open(INP)):
    if sel is not None and i not in sel: continue
    g = json.loads(l)
    L = open(os.path.join(S, "blobs", f"{i:03d}_{g['blob']}.txt"), errors="replace").read().split("\n")
    print(f"##### {i} {g['path']} {g['blob']} ({len(L)} lines)")
    shown = set()
    for h in g["hits"]:
        n = h["line"]
        for k in range(max(1, n - 2), min(len(L), n + 2) + 1):
            if k not in shown: print(f"{k:5d}: {L[k-1][:200]}"); shown.add(k)
        m = re.match(r"\s*([A-Za-z_][A-Za-z_0-9]*)\s*=", L[n-1])
        if m:
            v = m.group(1)
            for k, s in enumerate(L, 1):
                if k not in shown and re.search(r"\b%s\b" % re.escape(v), s):
                    print(f"  u{k:4d}: {s[:200]}"); shown.add(k)
    for k, s in enumerate(L, 1):
        if k not in shown and re.match(r"\s*(from \S+ import|import )", s) and not re.match(r"\s*(import|from) (os|sys|json|numpy|re|math|time|glob|pathlib|subprocess|hashlib|argparse|collections|itertools|functools|scipy|matplotlib|warnings|datetime|typing|dataclasses|__future__|mpmath|shutil|random|io|statistics|fractions|decimal|csv|struct|pickle|textwrap|traceback|signal|platform|copy|string|tempfile|multiprocessing|concurrent)\b", s):
            print(f"  i{k:4d}: {s[:160]}")

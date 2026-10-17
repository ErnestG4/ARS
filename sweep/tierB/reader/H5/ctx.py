"""H5 reader helper: print on_main + usage context of hit variables for each group (read-only git)."""
import json, re, subprocess, sys
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H5.jsonl"

def blob(b):
    return subprocess.run(["git", "-C", REPO, "cat-file", "-p", b], capture_output=True, text=True).stdout

def on_main(path, b):
    r = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip().startswith(b)

if __name__ == "__main__":
    L = [json.loads(l) for l in open(INP)]
    idx = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(len(L))
    pat = sys.argv[2] if len(sys.argv) > 2 else r"sys\.path|ROOT|PYTHONPATH|subprocess|expand"
    for i in idx:
        g = L[i]
        src = blob(g["blob"]).splitlines()
        print(f"=== [{i}] {g['path']} {g['blob']} on_main={on_main(g['path'], g['blob'])} nlines={len(src)}")
        for n, s in enumerate(src, 1):
            if re.search(pat, s):
                print(f"  {n}: {s[:170]}")

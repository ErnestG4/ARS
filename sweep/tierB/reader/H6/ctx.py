"""H6 reader helper: on_main per group and hit contexts (read-only git plumbing)."""
import json, subprocess, sys
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H6.jsonl"

def git(*a):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def on_main(path, blob):
    h = git("rev-parse", f"{PIN}:{path}")
    return bool(h) and h.strip().startswith(blob)

def blob_text(blob):
    return git("cat-file", "-p", blob)

if __name__ == "__main__":
    groups = [json.loads(l) for l in open(INP)]
    mode = sys.argv[1]
    if mode == "onmain":
        out = {i: on_main(g["path"], g["blob"]) for i, g in enumerate(groups)}
        json.dump(out, open(sys.argv[2], "w"))
        print(sum(out.values()), "on main")
    elif mode == "ctx":
        idx = [int(x) for x in sys.argv[2].split(",")]
        before = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        after = int(sys.argv[4]) if len(sys.argv) > 4 else 3
        for i in idx:
            g = groups[i]
            lines = blob_text(g["blob"]).split("\n")
            print(f"=== {i} {g['path']} {g['blob']} ({len(lines)} lines)")
            for h in g["hits"]:
                ln = h["line"]
                for k in range(max(1, ln - before), min(len(lines), ln + after) + 1):
                    print(f"{k:5d}{'>' if k == ln else ' '} {lines[k-1]}")
                print("   ---")
    elif mode == "grep":
        idx = [int(x) for x in sys.argv[2].split(",")]
        pat = sys.argv[3]
        import re
        for i in idx:
            g = groups[i]
            lines = blob_text(g["blob"]).split("\n")
            print(f"=== {i} {g['path']}")
            for k, l in enumerate(lines, 1):
                if re.search(pat, l):
                    print(f"{k:5d} {l}")

"""Count unparseable lines in committed JSONL files at a legacy rev (read via git show; no legacy code run)."""
import json, subprocess, sys
REPO = "/home/combust/fmexplorer/criticality_tool"
rev, pat = sys.argv[1], sys.argv[2]
files = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", rev, "--", pat],
                       capture_output=True, text=True).stdout.split()
tot = bad = 0
for f in files:
    if not f.endswith(".jsonl"): continue
    src = subprocess.run(["git", "-C", REPO, "show", f"{rev}:{f}"], capture_output=True, text=True, errors="replace").stdout
    nb = 0
    for line in src.splitlines():
        line = line.strip()
        if not line: continue
        tot += 1
        try: json.loads(line)
        except Exception: nb += 1
    if nb: print("BAD", f, nb)
    bad += nb
print(len(files), "files", tot, "lines", bad, "bad")

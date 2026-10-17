"""List .py blobs at a legacy rev that do not decode as UTF-8 (read via git cat-file; no legacy code run)."""
import subprocess, sys
REPO = "/home/combust/fmexplorer/criticality_tool"
rev = sys.argv[1]
ls = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", rev], capture_output=True, text=True).stdout.splitlines()
n = bad = 0
for l in ls:
    meta, path = l.split("\t", 1)
    if not path.endswith(".py"): continue
    blob = meta.split()[2]; n += 1
    data = subprocess.run(["git", "-C", REPO, "cat-file", "-p", blob], capture_output=True).stdout
    try: data.decode("utf-8")
    except UnicodeDecodeError: bad += 1; print("NONUTF8", path)
print(n, "py files,", bad, "non-utf8")

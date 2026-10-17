"""Session aid: print sampled reader dispositions with pinned code context (±N lines)."""
import csv, glob, json, subprocess, sys
TREE = "/home/combust/fmexplorer/ARS_legacy_main"; PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
R = {}
for p in sorted(glob.glob("/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/F*.tsv")):
    for r in csv.DictReader(open(p), delimiter="\t"):
        R[f"{r['ref']}#{r['line']}#{r['pattern']}"] = r
S = json.load(open("/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/SAMPLE.json"))
which, a, b, ctx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 3
keys = S["all_fail_open"] if which == "fo" else [k for k in S["sample"] if k not in set(S["all_fail_open"])]
cache = {}
for i, k in enumerate(keys[a:b], start=a):
    r = R[k]; path = r["ref"].split(":")[0]; ln = int(r["line"])
    if path not in cache:
        cache[path] = subprocess.run(["git", "-C", TREE, "show", f"{PIN}:{path}"], capture_output=True, text=True).stdout.splitlines()
    L = cache[path]
    print(f"[{i}] {r['ref']} :{ln} {r['pattern']} -> {r['disposition']} | {r['claims'][:60]}")
    print("    R:", r["reason"][:330])
    for j in range(max(1, ln - ctx), min(len(L), ln + ctx) + 1):
        print(f"    {j:5d}{'>' if j == ln else ' '} {L[j-1][:130]}")

"""H1 reader helper: print a group's hits with context, plus null/z/p lines in the blob."""
import json, sys, re, glob
SCR = sys.argv[1]; idx = [int(x) for x in sys.argv[2].split(",")]; ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 3
lines_inp = open("/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H1.jsonl").read().splitlines()
pat = re.compile(r"\.std\(|np\.std|ddof|null|surr|z_|_z\b|\bz\b|pval|p_emp|p_value|default_rng|seed\(|RandomState|> *2|>= *2|> *3|percentile|quantile|absolute_sigma|chi2", re.I)
for i in idx:
    d = json.loads(lines_inp[i])
    f = glob.glob(f"{SCR}/blobs/{i:03d}_*.py")[0]
    L = open(f, errors="replace").read().splitlines()
    print(f"######## [{i}] {d['family']} {d['path']} {d['blob']} ({len(L)} lines)")
    for h in d["hits"]:
        print(f"  HIT {h['sig']} L{h['line']}" + (f" prior={h['prior']}" if 'prior' in h else ""))
        for k in range(max(0, h['line']-1-ctx), min(len(L), h['line']+ctx)):
            print(f"    {k+1:5d}{'>' if k+1==h['line'] else ' '} {L[k]}")
    print("  -- relevant lines:")
    for k, s in enumerate(L):
        if pat.search(s):
            print(f"    {k+1:5d}  {s[:160]}")

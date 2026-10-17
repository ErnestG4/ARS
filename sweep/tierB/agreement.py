"""Tier-B session-check agreement (PATTERNS.md A7): reader vs session on FP/SHAPE per family, from the committed
draw (sample.jsonl) and the session files in check/. Sampled rows give the Wilson estimate (the "must" rows are a
census of reader SHAPE, scored separately). F13 and F09 constants are fully session-disposed and scored as a census.
Output: agreement.json."""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
def wilson(k, n, z=1.959964):
    if n == 0: return (None, None)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 3), round((c + h) / d, 3))
out = {}
for fam, fn in (("F08", "F08_session.jsonl"), ("F16", "F16_session.jsonl"), ("F17", "F17_session.jsonl")):
    rows = [json.loads(l) for l in open(HERE / "check" / fn)]
    for why in ("sample", "must"):
        rs = [r for r in rows if r["why_drawn"] == why]
        k = sum(r["agree_disposition"] for r in rs)
        out[f"{fam}/{why}"] = dict(n=len(rs), agree=k, wilson95=wilson(k, len(rs)))
    sev = [r for r in rows if r.get("agree_severity") is not None]
    if sev:
        out[f"{fam}/severity"] = dict(n=len(sev), agree=sum(r["agree_severity"] for r in sev))
f13 = [json.loads(l) for l in open(HERE / "F13_session.jsonl")]
H1 = [json.loads(l) for l in open(HERE / "H1.jsonl")]
rd = {(r["path"], r["blob"]): r["disposition"] for r in H1 if r["family"] == "F13"}
k = sum(rd[(r["path"], r["blob"])] == r["disposition"] for r in f13)
out["F13/census"] = dict(n=len(f13), agree=k, wilson95=wilson(k, len(f13)),
                         disagree=[r["path"] for r in f13 if rd[(r["path"], r["blob"])] != r["disposition"]])
c = [json.loads(l) for l in open(HERE / "check" / "F09c_session.jsonl")]
out["F09const/census"] = dict(n=len(c), agree=sum(r["agree_disposition"] for r in c), wilson95=wilson(sum(r["agree_disposition"] for r in c), len(c)))
samp = [v for k2, v in out.items() if k2.endswith("/sample")]
K, N = sum(v["agree"] for v in samp), sum(v["n"] for v in samp)
out["pooled_sample"] = dict(n=N, agree=K, wilson95=wilson(K, N))
(HERE / "agreement.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))

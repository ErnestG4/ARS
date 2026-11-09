# SPDX-License-Identifier: AGPL-3.0-or-later
"""S1 for E1: compare the blind agent's recorded values (blind/e1/REPORT.md table) with CS08's printed local factor
p^{−Σ}·pref·(1 + T₁ + T₂) and the corrected p^{−Σ}·pref·(1 − T₁ − T₂) (s3_internal.local_factors), same points and p.
Holds iff every value agrees with the corrected form to 1e-8 relative and differs from the printed form by more."""
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from s3_internal import local_factors
PTS = {"P1": (0.05+0.13j, 0.04-0.21j, 0.06+0.31j, 0.03-0.17j), "P2": (0.03+0.40j, 0.07+0.05j, 0.05-0.25j, 0.04+0.33j),
       "P3": (0.06-0.11j, 0.05+0.27j, 0.03+0.19j, 0.07-0.42j)}
rows = []
for line in open(os.path.join(HERE, "blind", "e1", "REPORT.md"), encoding="utf-8"):
    m = re.match(r"\| (P\d) \| (\d+) \| ([-\d.e]+) \| ([-\d.e]+) \|", line)
    if m:
        pt, p, re_, im = m.group(1), int(m.group(2)), float(m.group(3)), float(m.group(4))
        agent = complex(re_, im)
        pr, co, _ = local_factors(np.array([float(p)]), *PTS[pt])
        rows.append(dict(pt=pt, p=p, rel_corrected=abs(agent - co[0]) / abs(co[0]), rel_printed=abs(agent - pr[0]) / abs(pr[0])))
hold = len(rows) == 18 and all(r["rel_corrected"] < 1e-8 < r["rel_printed"] for r in rows)
out = dict(support="S1-E1", n=len(rows), holds=hold, max_rel_corrected=max(r["rel_corrected"] for r in rows),
           min_rel_printed=min(r["rel_printed"] for r in rows), rows=rows)
json.dump(out, open(os.path.join(HERE, "results", "s1_e1_compare.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
sys.exit(0 if hold else 1)

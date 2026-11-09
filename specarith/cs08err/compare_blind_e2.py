# SPDX-License-Identifier: AGPL-3.0-or-later
"""S1 for E2: compare the blind agent's recorded J({a},{b1,b2,b3}) and P0 (blind/e2/REPORT.md §3) with cs4lib's J13,
corrected (+S13) and printed (−S13), at the same points, p ≤ 7 in every prime sum/product, ζ exact, t = 16 190 000.
Holds iff J agrees with the corrected form to 1e-8 relative and differs from the printed form by more, and P0 = +S13."""
import json, os, re, sys
import mpmath as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cs4"))
import cs4lib as C
mp.mp.dps = 30
PTS = {"Q1": (0.05+0.13j, 0.04-0.21j, 0.06+0.31j, 0.03-0.47j), "Q2": (0.03+0.40j, 0.07+0.05j, 0.05-0.25j, 0.04+0.53j),
       "Q3": (0.06-0.11j, 0.05+0.27j, 0.03+0.19j, 0.07-0.42j)}
Z = C.Zeta(16_190_000.0, pmax=7)
assert [int(p) for p in Z.p] == [2, 3, 5, 7]
agent = {}
for line in open(os.path.join(HERE, "blind", "e2", "REPORT.md"), encoding="utf-8"):
    line = line.replace("\u2212", "-")   # the report uses U+2212 minus signs
    m = re.match(r"\| (Q\d) \| \(([-\d.e]+), ([-\d.e]+)\) \| \(([-\d.e]+), ([-\d.e]+)\) \|", line)
    if m:
        agent[m.group(1)] = (complex(float(m.group(2)), float(m.group(3))), complex(float(m.group(4)), float(m.group(5))))
rows = []
for k, (a, b1, b2, b3) in PTS.items():
    a, b1, b2, b3 = (mp.mpc(x) for x in (a, b1, b2, b3))
    s13 = complex(Z.S13(a, b1, b2, b3)); jc = complex(Z.J13(a, b1, b2, b3)); jp = jc - 2 * s13
    J, P0 = agent[k]
    rows.append(dict(pt=k, rel_corrected=abs(J - jc) / abs(jc), rel_printed=abs(J - jp) / abs(jp),
                     P0_vs_plusS13=abs(P0 - s13) / abs(s13), P0_vs_minusS13=abs(P0 + s13) / abs(s13)))
hold = len(rows) == 3 and all(r["rel_corrected"] < 1e-8 < r["rel_printed"] and r["P0_vs_plusS13"] < 1e-8 for r in rows)
out = dict(support="S1-E2", holds=hold, rows=rows)
json.dump(out, open(os.path.join(HERE, "results", "s1_e2_compare.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
sys.exit(0 if hold else 1)

# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L18 run record (results/l18/), independently of lead/fn1_l18_analyse.py. Decides nothing.
1. The run is DONE, the D′ = 5 anchor holds in all nine fields, and thin5's R equals the sealed READ1 χ′ control
   (read from the committed READ1.json here, not trusted from the flag).
2. For each D′ ∈ {13, 17} and β ∈ {0.45, 0.40}: k = #fields with R_thin − R_ref > max((★)_X, (★)_N), recomputed from
   the run record, the committed references and the committed predictions; the reading "EXCEEDS" iff k ≥ 8 matches
   the analysis record.
3. The report FN1_L18_REPORT.md carries the run sha256 and each cell's k.
Exit 0 iff all hold.
"""
import hashlib, json, os, sys

H = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(H, "results", "l18")
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


rp = os.path.join(L, "FN1_L18_RUN.json")
run = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(L, "FN1_L18_ANALYSIS.json")))
read = json.load(open(os.path.join(H, "results", "h2", "read", "READ1.json")))["chi5_control"]
refs = json.load(open(os.path.join(H, "results", "h2", "FN1H2_REFS.json")))["h1_refs"]
pred = json.load(open(os.path.join(H, "lead", "FN1_L18_PRED.json")))["pred"]
need(run["status"] == "DONE" and sorted(run["fields"]) == sorted(F), "run DONE over the nine fields")
need(all(run["fields"][f]["thin5"]["R"] == read[f]["R"] and run["fields"][f]["thin5"]["n"] == read[f]["n"] for f in F),
     "thin5 R and n equal the sealed READ1 χ′ control in every field")
need(an["inputs"]["run_sha256"] == s, f"analysis was made from this run record ({s[:8]})")
rep = open(os.path.join(H, "FN1_L18_REPORT.md"), encoding="utf-8").read()
need(s in rep, "report carries the run sha256")
for dp in ("13", "17"):
    for b in ("0.45", "0.4"):
        k = sum(run["fields"][f][f"thin{dp}"]["R"][b] - refs[f]["R"][b]
                > max(pred[dp][b][f]["dR_thin_runs_in_X"], pred[dp][b][f]["dR_thin_runs_in_N"]) for f in F)
        cell = an["cells"][f"D{dp}_b{b}"]
        need(cell["k_above_both"] == k and cell["reading"].startswith("EXCEEDS" if k >= 8 else "NOT SHOWN"),
             f"D′ {dp}, β {b}: k = {k} recomputed; reading {cell['reading'].split(' (')[0]}")
        need(f"| {dp} | {b} | {k} of 9" in rep, f"report row for D′ {dp}, β {b} carries k = {k}")
print("L18 RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

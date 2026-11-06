# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L18e run record (results/l18e/), independently of lead/fn1_l18e_analyse.py. Decides nothing.
1. Run DONE over nine fields; the D′ = 5 k/k* bins equal L18c's X* bins bit for bit in every field (recomputed here).
2. The crossing per field and D′ recomputed with the committed estimator (quarter-decade bins with ≥ 50 values; first bin
   at x ≥ 0.01 with z ≤ −3 after a bin with z ≥ +3); the per-D′ reading (UNTWISTED / BETWEEN-CONDUCTORS / NEITHER /
   UNDETERMINED on the median ratio to D′ = 5, ≥ 7 fields) matches the analysis record.
3. The report FN1_L18E_REPORT.md carries the run sha256 and both readings.
Exit 0 iff all hold.
"""
import hashlib, json, math, os, statistics, sys

H = os.path.dirname(os.path.abspath(__file__))
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


rp = os.path.join(H, "results", "l18e", "FN1_L18E_RUN.json")
run = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l18e", "FN1_L18E_ANALYSIS.json")))
l18c = json.load(open(os.path.join(H, "results", "l18c", "FN1_L18C_RUN.json")))["fields"]
need(run["status"] == "DONE" and sorted(run["fields"]) == sorted(F), "run DONE over the nine fields")
need(an["inputs"]["run_sha256"] == s, f"analysis made from this run record ({s[:8]})")
need(all(run["fields"][f]["D"]["5"]["bins_rel"] == l18c[f]["X"]["20000000000"]["bins_rel"] for f in F),
     "D' = 5 bins equal L18c's X* bins bit for bit")


def xc(bins):
    pos = False
    for b in bins:
        n, m, sd = b["count"], b["c"]["mean"], b["c"]["sd"]
        if n < 50 or m is None or not sd:
            continue
        z = m / (sd / math.sqrt(n))
        if b["lo"] >= 0.01 - 1e-12 and pos and z <= -3:
            return b["lo"]
        if z >= 3:
            pos = True
    return None


x = {dp: {f: xc(run["fields"][f]["D"][dp]["bins_q"]) for f in F} for dp in ("5", "13", "17")}
need(x == an["crossing_kstar_units"], "crossings recomputed equal the analysis record")
rep = open(os.path.join(H, "FN1_L18E_REPORT.md"), encoding="utf-8").read()
need(s in rep, "report carries the run sha256")
for dp in ("13", "17"):
    r = [x[dp][f] / x["5"][f] for f in F if x[dp][f] is not None and x["5"][f] is not None]
    if len(r) < 7:
        lab = "UNDETERMINED"
    else:
        med, b = statistics.median(r), 5 / int(dp)
        lab = "UNTWISTED" if 1 / 1.5 <= med <= 1.5 else ("BETWEEN-CONDUCTORS" if b / 1.5 <= med <= 1.5 * b else "NEITHER")
    need(an["reading"][dp].startswith(lab), f"D' {dp}: {lab} ({len(r)} fields with both crossings)")
    need(f"| {dp} | **{lab}" in rep, f"report row D' {dp} carries {lab}")
print("L18e RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

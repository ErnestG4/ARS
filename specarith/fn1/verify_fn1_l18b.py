# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L18b run record (results/l18b/), independently of lead/fn1_l18b_analyse.py. Decides nothing.
1. Run DONE over the nine fields; plus{D′} R and n equal L18's thin{D′} (results/l18/FN1_L18_RUN.json) in every field.
2. Mirror identity recomputed: max |(R_unm − ½R_mir − ½)·√K| over the 189 values ≤ 4.5, as the analysis reports.
3. For each D′ ∈ {5, 13, 17} and β ∈ {0.45, 0.40}: k⁺_exc, k⁻_exc, k⁻_def, k_diff recomputed from the run record, the
   committed references and the committed predictions; the cell label follows the committed rule; it matches the
   analysis record.
4. The report FN1_L18B_REPORT.md carries the run sha256 and each cell's label.
Exit 0 iff all hold.
"""
import hashlib, json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
KP = {"0.55": 57801, "0.45": 7873, "0.4": 2906}
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


rp = os.path.join(H, "results", "l18b", "FN1_L18B_RUN.json")
run = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l18b", "FN1_L18B_ANALYSIS.json")))
l18 = json.load(open(os.path.join(H, "results", "l18", "FN1_L18_RUN.json")))["fields"]
refs = json.load(open(os.path.join(H, "results", "h2", "FN1H2_REFS.json")))["h1_refs"]
p5 = json.load(open(os.path.join(H, "lead", "FN1H2_PRED.json")))["h1"]
p1317 = json.load(open(os.path.join(H, "lead", "FN1_L18_PRED.json")))["pred"]


def pred(dp, b, f):
    if dp == "5":
        return p5[b][f]["dR_runs_in_X"], p5[b][f]["dR_runs_in_N"]
    return p1317[dp][b][f]["dR_thin_runs_in_X"], p1317[dp][b][f]["dR_thin_runs_in_N"]


need(run["status"] == "DONE" and sorted(run["fields"]) == sorted(F), "run DONE over the nine fields")
need(all(run["fields"][f][f"plus{dp}"]["R"] == l18[f][f"thin{dp}"]["R"]
         and run["fields"][f][f"plus{dp}"]["n"] == l18[f][f"thin{dp}"]["n"] for f in F for dp in ("5", "13", "17")),
     "plus halves equal L18's thin R and n in every field and D'")
need(an["inputs"]["run_sha256"] == s, f"analysis made from this run record ({s[:8]})")
zs = []
for f in F:
    fr = run["fields"][f]
    for b, K in KP.items():
        zs.append((fr["ufull"]["R"][b] - 0.5 * refs[f]["R"][b] - 0.5) * math.sqrt(K))
        for dp in ("5", "13", "17"):
            for h in ("plus", "minus"):
                zs.append((fr[f"u{h}{dp}"]["R"][b] - 0.5 * fr[f"{h}{dp}"]["R"][b] - 0.5) * math.sqrt(K))
zm = max(abs(z) for z in zs)
need(len(zs) == 189 and zm <= 4.5 and abs(zm - an["mirror"]["max_abs_z"]) < 1e-9,
     f"mirror identity recomputed: max |z| {zm:.2f} over {len(zs)}")
rep = open(os.path.join(H, "FN1_L18B_REPORT.md"), encoding="utf-8").read()
need(s in rep, "report carries the run sha256")
for dp in ("5", "13", "17"):
    for b in ("0.45", "0.4"):
        ke = km = kd = kdf = 0
        for f in F:
            fr, ref = run["fields"][f], refs[f]["R"][b]
            X, N = pred(dp, b, f)
            hi, lo = max(X, N), min(X, N)
            a, m = fr[f"plus{dp}"]["R"][b] - ref, fr[f"minus{dp}"]["R"][b] - ref
            ke += a > hi; km += m > hi; kd += m < lo; kdf += a - m > 0
        tw, cr = ke >= 8 and km >= 8, kdf >= 8 and kd >= 8
        lab = "TWISTED-FAMILY" if tw and not cr else ("CROSS-TERM" if cr and not tw else ("MIXED" if tw else "NEITHER"))
        got = an["cells"][f"D{dp}_b{b}"]["reading"]
        need(got.startswith(lab), f"D' {dp}, beta {b}: {lab} (k+exc {ke}, k-exc {km}, k-def {kd}, k diff>0 {kdf})")
        need(f"| {dp} | {b} | **{lab}" in rep, f"report row D' {dp}, beta {b} carries {lab}")
print("L18b RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

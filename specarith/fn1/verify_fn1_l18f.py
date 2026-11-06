# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L18f run record (results/l18f/), independently of lead/fn1_l18f_analyse.py. Decides nothing.
1. Run DONE over nine fields; every field's D′ = 5 anchor flag set, and the D′ = 5 eighth-decade bins aggregated to
   quarter-decade counts equal L18e's D′ = 5 quarter-decade counts (an independent consistency check of the binning).
2. x_end per D′ recomputed with the committed estimator (pooled over fields; bins with pooled count ≥ 200; start at the
   first z ≥ +3; end at the first z ≤ −2 or the first of two consecutive z < +1; lower edge), and the readings
   (UNTWISTED r ∈ [0.5, 2], BETWEEN-CONDUCTORS r ∈ (5/D′)·[0.5, 2], else NEITHER; UNDETERMINED if undefined) match the
   analysis record.
3. The report FN1_L18F_REPORT.md carries the run sha256 and both readings.
Exit 0 iff all hold.
"""
import hashlib, json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


rp = os.path.join(H, "results", "l18f", "FN1_L18F_RUN.json")
run = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l18f", "FN1_L18F_ANALYSIS.json")))
l18e = json.load(open(os.path.join(H, "results", "l18e", "FN1_L18E_RUN.json")))["fields"]
need(run["status"] == "DONE" and sorted(run["fields"]) == sorted(F), "run DONE over the nine fields")
need(an["inputs"]["run_sha256"] == s, f"analysis made from this run record ({s[:8]})")
need(all(run["fields"][f]["D"]["5"]["anchor_l18e"] for f in F), "D' = 5 anchor flag set in every field")
agg = all([sum(b["count"] for b in run["fields"][f]["D"]["5"]["bins_e"][2 * j:2 * j + 2]) for j in range(16)] ==
          [b["count"] for b in l18e[f]["D"]["5"]["bins_q"]] for f in F)
need(agg, "D' = 5 eighth-decade counts aggregate to L18e's quarter-decade counts")


def pooled_z(dp):
    out = []
    for j in range(32):
        bs = [run["fields"][f]["D"][dp]["bins_e"][j] for f in F]
        bs = [b for b in bs if b["count"] and b["count"] > 1 and b["c"]["sd"] is not None]
        n = sum(b["count"] for b in bs)
        if n < 200:
            continue
        m = sum(b["count"] * b["c"]["mean"] for b in bs) / n
        se = math.sqrt(sum(b["count"] * b["c"]["sd"] ** 2 for b in bs)) / n
        out.append((run["fields"][F[0]]["D"][dp]["bins_e"][j]["lo"], m / se))
    return out


def end(zs):
    st = next((i for i, (_, z) in enumerate(zs) if z >= 3), None)
    if st is None:
        return None
    for i in range(st + 1, len(zs)):
        lo, z = zs[i]
        if z <= -2 or (z < 1 and (i + 1 == len(zs) or zs[i + 1][1] < 1)):
            return lo
    return None


x = {dp: end(pooled_z(dp)) for dp in ("5", "29", "41")}
need(x == an["x_end"], f"x_end recomputed equal the analysis record ({x})")
rep = open(os.path.join(H, "FN1_L18F_REPORT.md"), encoding="utf-8").read()
need(s in rep, "report carries the run sha256")
for dp in ("29", "41"):
    if x["5"] is None or x[dp] is None:
        lab = "UNDETERMINED"
    else:
        r, b = x[dp] / x["5"], 5 / int(dp)
        lab = "UNTWISTED" if 0.5 <= r <= 2 else ("BETWEEN-CONDUCTORS" if b / 2 <= r <= 2 * b else "NEITHER")
    need(an["reading"][dp].startswith(lab), f"D' {dp}: {lab}")
    need(f"| {dp} | **{lab}" in rep, f"report row D' {dp} carries {lab}")
print("L18f RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

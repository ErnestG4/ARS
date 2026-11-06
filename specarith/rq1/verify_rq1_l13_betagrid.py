# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L13 beta-grid record (results/l13_grid/), independently of rq1_l13_betagrid.analyse. Decides nothing.
1. Status DONE; Z[i] slice R at beta 0.55 and 0.60 equal results/l13/L13_SLICES.json bit for bit (recomputed here).
2. K = round((2 n_s)^beta) for the five beta; K/k* at slice 0's median norm recomputed from L13_KSTAR.json medians.
3. The reading recomputed from the stored classifications with the committed rule (LATTICE-SWITCH iff monotone
   consistent -> above and K/k*(slice 0) at the first "above" in [0.7, 1.5]) equals the analysis record.
4. L13_REPORT.md carries the record's sha256 and the reading.
Exit 0 iff all hold.
"""
import hashlib, json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


rp = os.path.join(H, "results", "l13_grid", "L13_BETAGRID.json")
r = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l13_grid", "L13_BETAGRID_ANALYSIS.json")))
prior = json.load(open(os.path.join(H, "results", "l13", "L13_SLICES.json")))["fields"]["zi"]
med = json.load(open(os.path.join(H, "results", "l13", "L13_KSTAR.json")))["medians"]
need(r["status"] == "DONE", "status DONE")
need(r["zi"]["0.55"]["R"] == prior["0.55"]["R"] and r["zi"]["0.6"]["R"] == prior["0.6"]["R"],
     "beta 0.55 / 0.60 slice R equal L13_SLICES bit for bit")
B = [0.55, 0.5625, 0.575, 0.5875, 0.60]
need([r["zi"][str(b)]["K"] for b in B] == [int(round(r["N"] ** b)) for b in B], "K = round(N^beta) on the grid")
ks0 = 4 * math.pi * math.sqrt(med[0]) / 8
cls = [r["zi"][str(b)]["classification"] for b in B]
on = next((i for i, c in enumerate(cls) if c == "above"), None)
if on is None:
    lab = "NONE"
else:
    kon = r["zi"][str(B[on])]["K"] / ks0
    mono = all(c == "consistent" for c in cls[:on]) and all(c == "above" for c in cls[on:])
    lab = "LATTICE-SWITCH" if mono and 0.7 <= kon <= 1.5 else "NOT-LATTICE"
need(an["reading"].startswith(lab), f"reading recomputed: {lab} (classifications {cls})")
rep = open(os.path.join(H, "L13_REPORT.md"), encoding="utf-8").read()
need(s in rep, "L13_REPORT carries the record sha256")
need(f"**{lab}**" in rep, f"L13_REPORT carries **{lab}**")
print("L13 GRID RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

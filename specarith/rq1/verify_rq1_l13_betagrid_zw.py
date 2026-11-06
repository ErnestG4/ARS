# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L13 ℤ[ω] beta-grid record (results/l13_grid_zw/), independently of rq1_l13_betagrid_zw.analyse. Decides
nothing.
1. Status DONE; ℤ[ω] slice R at beta 0.55 equal results/l13/L13_SLICES_ZW.json bit for bit (recomputed here).
2. K = round((2 n_s)^beta) on the seven-point grid; K/k*_omega at slice 0's median norm recomputed from L13_KSTAR.json.
3. The reading recomputed from the stored classifications with the committed rule (LATTICE iff monotone and
   beta_on in {0.55625, 0.5625}; SAME-BETA iff monotone and beta_on in {0.56875, 0.575}; else NEITHER) equals the
   analysis record.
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


rp = os.path.join(H, "results", "l13_grid_zw", "L13_BETAGRID_ZW.json")
r = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l13_grid_zw", "L13_BETAGRID_ZW_ANALYSIS.json")))
prior = json.load(open(os.path.join(H, "results", "l13", "L13_SLICES_ZW.json")))["fields"]["zw"]
med = json.load(open(os.path.join(H, "results", "l13", "L13_KSTAR.json")))["medians"]
B = [0.5375, 0.54375, 0.55, 0.55625, 0.5625, 0.56875, 0.575]
need(r["status"] == "DONE", "status DONE")
need(r["zw"]["0.55"]["R"] == prior["0.55"]["R"], "beta 0.55 slice R equal L13_SLICES_ZW bit for bit")
need([r["zw"][str(b)]["K"] for b in B] == [int(round(r["N"] ** b)) for b in B], "K = round(N^beta) on the grid")
ks0 = 4 * math.pi * math.sqrt(med[0]) / (6 * math.sqrt(3))
kk = [r["zw"][str(b)]["K"] / ks0 for b in B]
need(all(abs(a - x["K_over_kstar_slice0"]) < 1e-12 for a, x in zip(kk, an["rows"])), "K/k*_omega at slice 0 recomputed")
cls = [r["zw"][str(b)]["classification"] for b in B]
on = next((i for i, c in enumerate(cls) if c == "above"), None)
if on is None:
    lab = "NEITHER"
else:
    mono = all(c == "consistent" for c in cls[:on]) and all(c == "above" for c in cls[on:])
    lab = ("LATTICE" if mono and B[on] in (0.55625, 0.5625) else
           ("SAME-BETA" if mono and B[on] in (0.56875, 0.575) else "NEITHER"))
need(an["reading"].startswith(lab), f"reading recomputed: {lab} (classifications {cls})")
rep = open(os.path.join(H, "L13_REPORT.md"), encoding="utf-8").read()
need(s in rep, "L13_REPORT carries the record sha256")
need(f"**{lab}**" in rep, f"L13_REPORT carries **{lab}**")
print("L13 ZW GRID RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the L18c run record (results/l18c/), independently of lead/fn1_l18c_analyse.py. Decides nothing.
1. Run DONE over nine fields. At X*, R_full equals the committed D2 (b) references and R_plus / R_minus equal L18b's
   plus5 / minus5 at β 0.40 / 0.45 / 0.55, bit for bit (recomputed here, not trusted from the flags).
2. K at X* equals round(N₁^β); e_diff = (R_plus − R_minus)/2 in every cell.
3. Reconstruction: |e_diff_rec − e_diff| ≤ 0.003 + 0.05·|e_diff| in all 108 cells.
4. Arm (a) recomputed: Spearman ρ(e_diff, K/k*) and, among cells with K/k* < 0.05, the fractions with |e_diff| < 2 SE
   and e_diff > 2 SE (SE model R·√(2/(cK)), c = 0.627); the reading follows the committed rule and matches the analysis.
5. The report FN1_L18C_REPORT.md carries the run sha256 and the three committed readings.
Exit 0 iff all hold.
"""
import hashlib, json, math, os, sys

H = os.path.dirname(os.path.abspath(__file__))
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
N1, C_SE = 455_049_934, 0.6271633049515984
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
    for j, i in enumerate(o): r[i] = j
    return r


rp = os.path.join(H, "results", "l18c", "FN1_L18C_RUN.json")
run = json.load(open(rp))
s = hashlib.sha256(open(rp, "rb").read()).hexdigest()
an = json.load(open(os.path.join(H, "results", "l18c", "FN1_L18C_ANALYSIS.json")))
refs = json.load(open(os.path.join(H, "results", "h2", "FN1H2_REFS.json")))["h1_refs"]
l18b = json.load(open(os.path.join(H, "results", "l18b", "FN1_L18B_RUN.json")))["fields"]
need(run["status"] == "DONE" and sorted(run["fields"]) == sorted(F), "run DONE over the nine fields")
need(an["inputs"]["run_sha256"] == s, f"analysis made from this run record ({s[:8]})")
xs = "20000000000"
need(all(run["fields"][f]["X"][xs]["R_full"][b] == refs[f]["R"][b] for f in F for b in ("0.4", "0.45", "0.55")),
     "X* full-set R equals the committed references bit for bit")
need(all(run["fields"][f]["X"][xs]["R_plus"][b] == l18b[f]["plus5"]["R"][b]
         and run["fields"][f]["X"][xs]["R_minus"][b] == l18b[f]["minus5"]["R"][b] for f in F for b in ("0.4", "0.45", "0.55")),
     "X* halves equal L18b's plus5 / minus5 bit for bit")
need(all(run["fields"][f]["X"][xs]["K"][b] == int(round(N1 ** float(b))) for f in F for b in run["BETAS"]),
     "K at X* equals round(N1^beta)")
cells, recok, edok = [], True, True
for f in F:
    for X, o in run["fields"][f]["X"].items():
        for b in run["BETAS"]:
            e = (o["R_plus"][b] - o["R_minus"][b]) / 2
            edok &= abs(e - o["e_diff"][b]) < 1e-15
            recok &= abs(o["e_diff_rec"][b] - e) <= 0.003 + 0.05 * abs(e)
            K = o["K"][b]; sk = math.sqrt(2 / (C_SE * K))
            cells.append((e, K / o["k_star"], 0.5 * math.hypot(o["R_plus"][b] * sk, o["R_minus"][b] * sk)))
need(edok and len(cells) == 108, "e_diff = (R+ - R-)/2 in all 108 cells")
need(recok and an["reconstruction_ok"], "reconstruction within 0.003 + 5% in all 108 cells")
a, b_ = ranks([c[0] for c in cells]), ranks([c[1] for c in cells])
ma, mb = sum(a) / len(a), sum(b_) / len(b_)
rho = sum((p - ma) * (q - mb) for p, q in zip(a, b_)) / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b_))
sm = [c for c in cells if c[1] < 0.05]
f0 = sum(abs(c[0]) < 2 * c[2] for c in sm) / len(sm)
fp = sum(c[0] > 2 * c[2] for c in sm) / len(sm)
ra = "LATTICE" if rho > 0 and f0 >= 0.8 else ("ZERO-CORRELATION" if rho < 0 and fp >= 0.8 else "NEITHER")
need(abs(rho - an["a"]["rho_ediff_Kkstar"]) < 1e-12 and ra == an["a"]["reading"],
     f"arm (a) recomputed: rho {rho:.3f}, small-K/k* cells {len(sm)}, frac0 {f0:.2f}, frac+ {fp:.2f} -> {ra}")
rep = open(os.path.join(H, "FN1_L18C_REPORT.md"), encoding="utf-8").read()
need(s in rep, "report carries the run sha256")
for arm in ("a", "b", "c"):
    need(f"**({arm}) {an['reading'][arm]}**" in rep, f"report carries reading ({arm}) {an['reading'][arm]}")
print("L18c RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

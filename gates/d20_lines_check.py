"""D20 line derivation: known-answer check on synthetic timing tables (no session data). Committed before it runs.

Tables: 630 presentations on a 3.0025 s period (onsets jittered by N(0, 1e-4) s), 2.0 s duration, one block.
  (A) planted sub-harmonic. Orientation alternates between the sets {0, 45, 90, 135} (even presentations) and
      {180, 225, 270, 315} (odd), drawn uniformly within the set; TF i.i.d. from {1, 2, 4, 8, 15}. Each even-set
      orientation train is then a thinned 6.005 s lattice, so it carries the half-integer multiples of f_base.
      Required: a named timing line within W of every (2k + 1) f_base / 2 below f_max = 2 Hz (6 lines), in each of
      20 tables.
  (B) no sequence structure. Orientation i.i.d. uniform from the 8 values, 5% blanks, TF i.i.d.; 50 tables.
      Required: at most 5% of tables (<= 2 of 50) name a timing line farther than W from every k f_base.
Seeds: base 20261024, gate word "D20.lines.check" (disjoint from the D20 G2-lock seed words).
Pass iff (A) and (B) both hold. (A) is the witness that the rule can name a sub-harmonic; (B) is its specificity.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from engine import protocol  # noqa: E402

GATE = "D20.lines.check"
BASE = 20261024
P, DUR, NP, FMAX = 3.0025, 2.0, 630, 2.0
TFS = np.array([1.0, 2.0, 4.0, 8.0, 15.0])


def table(g, planted):
    st = np.arange(NP) * P + g.normal(0, 1e-4, NP)
    if planted:
        ori = np.where(np.arange(NP) % 2 == 0, g.choice([0, 45, 90, 135], NP), g.choice([180, 225, 270, 315], NP)).astype(float)
    else:
        ori = g.choice(np.arange(8) * 45.0, NP)
        ori[g.uniform(0, 1, NP) < 0.05] = np.nan
    tf = g.choice(TFS, NP)
    tf[np.isnan(ori)] = np.nan
    return st, st + DUR, ori, tf


def main():
    fb = 1 / P
    out = {"gate": GATE, "seed_base": BASE, "A": [], "B": []}
    okA = True
    for r in range(20):
        st, sp, ori, tf = table(C.rng(GATE + ".A", r, base=BASE), True)
        L = protocol.timing_lines(st, sp, {"orientation": ori, "temporal_frequency": tf}, FMAX)
        tl = np.array(L["timing_lines"])
        want = [(2 * k + 1) * fb / 2 for k in range(int(FMAX / fb * 2)) if (2 * k + 1) * fb / 2 < FMAX]
        hit = [bool(tl.size and np.min(np.abs(tl - w)) <= L["W"]) for w in want]
        out["A"].append(dict(found=int(sum(hit)), of=len(want), n_lines=int(tl.size)))
        okA &= all(hit)
    nB = 0
    for r in range(50):
        st, sp, ori, tf = table(C.rng(GATE + ".B", r, base=BASE), False)
        L = protocol.timing_lines(st, sp, {"orientation": ori, "temporal_frequency": tf}, FMAX)
        tl = np.array(L["timing_lines"])
        harm = np.arange(1, int(FMAX / fb) + 1) * fb
        off = [float(x) for x in tl if np.min(np.abs(harm - x)) > L["W"]]
        out["B"].append(dict(n_lines=int(tl.size), off_harmonic=off))
        nB += bool(off)
    okB = nB <= 2
    out.update(A_passed=bool(okA), B_tables_with_off_harmonic_line=nB, B_passed=bool(okB), threshold=L["threshold"],
               passed=bool(okA and okB), outcome="PASS" if okA and okB else "FAIL")
    print(out["outcome"], "A", [a["found"] for a in out["A"]], "B", nB, C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

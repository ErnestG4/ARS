# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18c sum-rule check (Will, 2026-11-05; from the existing c(k), no new compute): Σ_k c(k) with flat weights over all
k in the run's range (k = 1 … 4·10⁶), per field and X, from the committed run record results/l18c/FN1_L18C_RUN.json.

The record keeps c(k) binned (48 absolute-k bins covering k = 1 … 4·10⁶ exactly: count, mean, SD per bin), so
Σ_k c(k) = Σ_bins count·mean exactly, and SE = √(Σ_bins count·SD²), treating the c(k) as independent across k (each
bin's SD is the spread of its own c(k) values). Also reported: the part below 0.1·k* and the part above (split at the
bin edge nearest 0.1·k*), and the "excess-scale" comparison 2Σ_{k ≤ k*/10} c(k)/(K-equivalent) is not formed here.
Reading (Will): if Σ_k c(k) ≈ 0 within SE (|Σ| ≤ 2 SE) per field and X, record the negative lobe as forced by
R⁺ − R⁻ → 0 past saturation.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18c_sumrule.py OUT_REL
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

FN1 = os.path.join(HERE, "..")
F = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]


def main(out):
    run = safeio.read_json(os.path.join(FN1, "results", "l18c", "FN1_L18C_RUN.json"))
    res = dict(label="L18c sum rule: sum_k c(k), flat weights, k = 1..4e6 (from the binned record)", cells={})
    allz = []
    for f in F:
        for X, o in run["fields"][f]["X"].items():
            ks = o["k_star"]
            tot = sum(b["count"] * b["c"]["mean"] for b in o["bins_abs"] if b["count"])
            var = sum(b["count"] * b["c"]["sd"] ** 2 for b in o["bins_abs"] if b["count"] > 1)
            assert sum(b["count"] for b in o["bins_abs"]) == run["KMAX"]
            lo = sum(b["count"] * b["c"]["mean"] for b in o["bins_abs"] if b["count"] and b["hi"] <= 0.1 * ks)
            hi = tot - lo
            se = math.sqrt(var)
            z = tot / se
            allz.append(z)
            res["cells"][f"{f} {X}"] = dict(sum=tot, se=se, z=z, below_0p1kstar=lo, above_0p1kstar=hi,
                                             within_2se=abs(z) <= 2)
            print(f"{f:5s} X {int(X):.1e}  sum {tot:+9.1f}  SE {se:7.1f}  z {z:+6.2f}   below 0.1k* {lo:+9.1f}  above {hi:+9.1f}")
    res["n_within_2se"] = sum(abs(z) <= 2 for z in allz)
    res["n_cells"] = len(allz)
    res["max_abs_z"] = max(abs(z) for z in allz)
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print(f"within 2 SE: {res['n_within_2se']}/{res['n_cells']}; max |z| {res['max_abs_z']:.2f}")
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

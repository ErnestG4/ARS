# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18c desk items (Will, 2026-11-05): numbers for FN1_L18C_DESK.md. Desk arithmetic only; it reads the committed L18b
run record for the half counts (n⁺, n⁻, already reported) and no angle data.

(a) Magnitudes of the two named cross-term candidates against the measured e_diff (0.039–0.054):
    - Chebyshev diagonal: Σχ′(p)/N = (n⁺ − n⁻)/N, N = 2·n_full (mirrored), per field and D′ (L18b counts);
    - prime squares: π(√X)/N at X* (exact π by sieve), the size of E|Σ_{p ≤ √X} λ_{2k}(𝔭)|²/N for k ≠ 0.
(b) k*(X, D) = 4π√X / (w√|D|) for the nine h = 1 fields (derivation in the note), with k_sat = k*/(2π), the conductor
    scale where (★)'s min(1, ·) saturates.
(c) K = round(N₁^β), N₁ = 455,049,934 (FN1 stage 1's matched N): recomputed against K_P; K/k*, K/k_sat and K/N_set^½ for
    every L18 / L18b cell (field × β; D′ does not enter K).
(d) RQ1 and RQ1-c verdict cells: K = round(N^β) at each X's matched N; K/√X, K/N^½ and K/k* (ℤ[i], ℤ[ω]: derived;
    ℤ[√2]: by the conductor analogy k* = 2π·k_sat = 2R√X/√d, R = log(1 + √2), d = 8, NOT derived from the lattice).
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18c_desk.py OUT_REL
"""
import json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

FN1 = os.path.join(HERE, "..")
XSTAR = 2 * 10 ** 10
N1 = 455_049_934
KP = {"0.55": 57801, "0.45": 7873, "0.4": 2906}
FIELDS = {"-7": (7, 2), "-8": (8, 2), "-11": (11, 2), "zi": (4, 4), "-19": (19, 2), "zw": (3, 6), "-43": (43, 2),
          "-67": (67, 2), "-163": (163, 2)}


def kstar(X, D, w):
    return 4 * math.pi * math.sqrt(X) / (w * math.sqrt(D))


def primepi(n):
    s = np.ones(n + 1, bool); s[:2] = False
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = False
    return int(s.sum())


def main(out):
    run = safeio.read_json(os.path.join(FN1, "results", "l18b", "FN1_L18B_RUN.json"))["fields"]
    res = dict(label="L18c desk numbers (no angle data)")
    # (a)
    cheb = {}
    for f in FIELDS:
        N = 2 * run[f]["n_full"]
        cheb[f] = {dp: (run[f][f"plus{dp}"]["n"] - run[f][f"minus{dp}"]["n"]) / N for dp in ("5", "13", "17")}
    allc = [abs(v) for d in cheb.values() for v in d.values()]
    pi_s = primepi(int(math.isqrt(XSTAR)))
    Nfull = [2 * run[f]["n_full"] for f in FIELDS]
    res["a"] = dict(chebyshev_diag=cheb, chebyshev_max_abs=max(allc), chebyshev_mean_abs=sum(allc) / len(allc),
                    pi_sqrtX=pi_s, sqrtX=math.isqrt(XSTAR),
                    prime_squares_over_N=[pi_s / min(Nfull), pi_s / max(Nfull)],
                    measured_e_diff_range=[0.039, 0.054])
    # (b)
    res["b"] = {f: dict(k_star=kstar(XSTAR, D, w), k_sat=kstar(XSTAR, D, w) / (2 * math.pi),
                        k_star_2e9=kstar(2e9, D, w), k_star_6p3e9=kstar(6.3e9, D, w)) for f, (D, w) in FIELDS.items()}
    # (c)
    Kchk = {b: int(round(N1 ** float(b))) for b in KP}
    cells = {}
    for f, (D, w) in FIELDS.items():
        ks = kstar(XSTAR, D, w)
        Nf, Nh = 2 * run[f]["n_full"], 2 * run[f]["plus5"]["n"]
        cells[f] = {b: dict(K=K, K_over_kstar=K / ks, K_over_ksat=K * 2 * math.pi / ks, K_over_sqrtN_full=K / Nf ** 0.5,
                            K_over_sqrtN_half=K / Nh ** 0.5, N_over_K_full=Nf / K) for b, K in KP.items()}
    res["c"] = dict(N1=N1, K_recomputed=Kchk, K_P=KP, K_matches=Kchk == KP, cells=cells)
    # (d)
    NX = {1e10: 455_049_934, 1e11: 4_118_052_228, 1e12: 37_607_890_106}
    R2 = math.log(1 + math.sqrt(2))
    ks_f = {"zs2": lambda X: 2 * R2 * math.sqrt(X) / math.sqrt(8), "zi": lambda X: kstar(X, 4, 4),
            "zw": lambda X: kstar(X, 3, 6)}
    rq = []
    def add(cell, X, b, fields, scale=None):
        N = NX[X]; K = int(round(N ** b))
        row = dict(cell=cell, X=X, beta=b, N=N, K=K, K_over_sqrtX=K / math.sqrt(X), K_over_sqrtN=K / math.sqrt(N))
        for fl in fields:
            row[f"K_over_kstar_{fl}"] = K / ks_f[fl](X)
        if scale:
            row["zi_at_aK_over_kstar"] = scale * K / ks_f["zi"](X)
        rq.append(row)
    a = math.pi / (math.sqrt(2) * R2)
    for X in (1e10, 1e11):
        for b in (0.40, 0.45):
            add("RQ1 B2 (gated)", X, b, ("zs2", "zi"))
    for b in (0.40, 0.45):
        add("RQ1-c P1 (gated)", 1e12, b, ("zs2", "zi"))
    for b in [round(0.45 + 0.01 * i, 2) for i in range(21)]:
        add("RQ1-c P3 fine grid (gated)", 1e12, b, ("zs2", "zi"), scale=a)
    for X in (1e10, 1e11, 1e12):
        add("RQ1-c P4 (gated)", X, 0.55, ("zs2", "zw", "zi"))
    res["d"] = rq
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print("a: chebyshev max |Σχ′|/N %.2e mean %.2e; pi(sqrtX) %d; prime squares/N %.2e–%.2e" % (
        res["a"]["chebyshev_max_abs"], res["a"]["chebyshev_mean_abs"], pi_s, *res["a"]["prime_squares_over_N"]))
    for f in FIELDS:
        print("b", f, "k* %.0f k_sat %.0f" % (res["b"][f]["k_star"], res["b"][f]["k_sat"]),
              "c:", " ".join("%s K/k* %.4f K/√N_half %.2f" % (b, cells[f][b]["K_over_kstar"], cells[f][b]["K_over_sqrtN_half"])
                             for b in ("0.4", "0.45", "0.55")))
    print("c: K recomputed", Kchk, "matches", Kchk == KP)
    for r in rq:
        print("d", r["cell"], "%.0e" % r["X"], r["beta"], "K", r["K"], "K/√X %.3f K/√N %.2f" % (r["K_over_sqrtX"], r["K_over_sqrtN"]),
              " ".join("%s %.3f" % (k[13:], v) for k, v in r.items() if k.startswith("K_over_kstar")),
              ("zi@aK %.3f" % r["zi_at_aK_over_kstar"]) if "zi_at_aK_over_kstar" in r else "")
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

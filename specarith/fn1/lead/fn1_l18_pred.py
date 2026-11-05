# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18 (Will, 2026-11-04): (★)'s predictions for the fresh-character confirmatory run, committed BEFORE any compute.
Desk arithmetic; no data.

For each h = 1 field (C = C_F = log(|D|(w/2)²)), each fresh D′ ∈ {13, 17} and each β (K_P = 57,801 / 7,873 / 2,906):
- reference R★(C; log X*), X* = 2·10¹⁰;
- character-thinned set (keep p with (D′/p) = +1): ½[R★(C; L) + R★(C + 2 log D′; L)], with L = log X* ("runs in
  X") and L = log X_N, X_N = li⁻¹(li(X*)/2) ("runs in N"): exactly the sealed D5 construction (fn1h2_pred.py) with
  D′ in place of 5;
- ΔR_thin = thinned − reference under each;
- the cutoff-halving control (Will's (c)): the field's first n rows in prime order, n = the thinned count. Its cutoff
  is ≈ X_N, so (★) gives ΔR_prefix = R★(C; log X_N) − R★(C; log X*) under either reading (the analysis also
  evaluates it at the prefix's recorded largest prime);
- the character excess (★) predicts over cutoff halving: ΔR_thin − ΔR_prefix = ½[R★(C + 2 log D′; L) − R★(C; L)]
  at L = log X* (runs in X; plus the prefix's own shift) and L = log X_N (runs in N).
Also, as a reproduction check of this script, D′ = 5 must equal the committed FN1H2_PRED.json values exactly.

The sign test's power (disclosed before the run): P(k ≥ 8 of 9) for a per-field rate q of exceeding both predictions.
D′ = 5 gave 8 of 9 at β 0.45 and at β 0.40 (seen data; the origin of L18).

TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18_pred.py OUT_REL
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fn1h2_pred as P          # rstar, li, li_inv; calls safeio.enforce() on import
import safeio

DPRIMES = [13, 17]
H1D = {"-7": -7, "-8": -8, "-11": -11, "zi": -4, "-19": -19, "zw": -3, "-43": -43, "-67": -67, "-163": -163}
PRED_SHA = "7cf50f19"          # committed FN1H2_PRED.json (D5), prefix


def preds(dp, LX, LN):
    out = {}
    for b, K in P.KP.items():
        h1 = {}
        for f, C in P.H1.items():
            ref = P.rstar(C, LX, K)
            tx = 0.5 * (P.rstar(C, LX, K) + P.rstar(C + 2 * math.log(dp), LX, K))
            tn = 0.5 * (P.rstar(C, LN, K) + P.rstar(C + 2 * math.log(dp), LN, K))
            pre = P.rstar(C, LN, K) - ref
            h1[f] = dict(C=C, ref=ref, dR_thin_runs_in_X=tx - ref, dR_thin_runs_in_N=tn - ref,
                         dR_prefix_at_X_N=pre,
                         excess_thin_minus_prefix_runs_in_X=tx - ref - pre,
                         excess_thin_minus_prefix_runs_in_N=0.5 * (P.rstar(C + 2 * math.log(dp), LN, K)
                                                                    - P.rstar(C, LN, K)))
        out[b] = h1
    return out


def main(out):
    for dp in DPRIMES + [5]:
        assert dp % 4 == 1, dp
        assert all(math.gcd(dp, abs(D)) == 1 for D in H1D.values()), dp
    LX = math.log(P.XSTAR)
    XN = P.li_inv(P.li(P.XSTAR) / 2)
    LN = math.log(XN)
    pp = os.path.join(HERE, "FN1H2_PRED.json")
    assert safeio.sha256_file(pp).startswith(PRED_SHA), "D5 predictions file"
    d5 = safeio.read_json(pp)["h1"]
    chk = preds(5, LX, LN)
    for b in P.KP:
        for f in P.H1:
            assert chk[b][f]["dR_thin_runs_in_X"] == d5[b][f]["dR_runs_in_X"], (b, f)
            assert chk[b][f]["dR_thin_runs_in_N"] == d5[b][f]["dR_runs_in_N"], (b, f)
    res = dict(label="L18 (★) predictions for the fresh-character run (D′ = 13, 17), committed before computing; "
                     "desk, no data",
               X_star=P.XSTAR, log_X_star=LX, X_N_half=XN, log_X_N_half=LN, K_P=P.KP,
               D_primes=DPRIMES, D5_reproduces_committed=True,
               pred={str(dp): preds(dp, LX, LN) for dp in DPRIMES})
    res["sign_test_power"] = {f"{q:.3f}": q ** 9 + 9 * q ** 8 * (1 - q) for q in (0.70, 0.80, 0.85, 8 / 9, 0.95)}
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    for dp in DPRIMES:
        for b in ("0.45", "0.4"):
            r = res["pred"][str(dp)][b]
            print(dp, b, "mean dR thin X %.4f N %.4f; prefix %.4f; excess X %.4f N %.4f" % tuple(
                sum(v[k] for v in r.values()) / 9 for k in ("dR_thin_runs_in_X", "dR_thin_runs_in_N",
                                                            "dR_prefix_at_X_N", "excess_thin_minus_prefix_runs_in_X",
                                                            "excess_thin_minus_prefix_runs_in_N")))
    print("power", res["sign_test_power"])
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

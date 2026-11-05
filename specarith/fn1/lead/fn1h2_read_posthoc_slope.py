# SPDX-License-Identifier: AGPL-3.0-or-later
"""FN1-h2 read: POST-HOC slope difference between the X* and matched-N h = 1 reference lines (Will, 2026-11-04:
"Quantify the slope difference. Give its SE, allowing for the correlated field offsets: both references use the same
nine fields."). Arithmetic on the sealed record (results/h2/read/READ1.json) and desk (★) evaluations; no data read.

Δb = b_X − b_N at β 0.55. Since OLS is linear in y, Δb is exactly the OLS slope of the per-field difference
d_i = R_X,i − R_N,i on C_i. Field offsets common to both references cancel in d_i, so:
- SE_paired = residual SD of d about its line (7 df) / √Σ(C − C̄)²; t on 7 df, two-sided p;
- SE_jackknife: leave one field out (nine), the usual (n−1)/n scaling;
- SE_naive (for contrast; treats the two lines as independent): √(SE_bX² + SE_bN²), each from its own residuals.
(★) at K = 57,801: the OLS slope over the nine C of R★(C; log X*) and of R★(C; log X_N), X_N = li⁻¹(li(X*)/2), and the
(★) separation R★(C; log X_N) − R★(C; log X*) at the primary mean C, at the h = 1 mean C and averaged over the nine
h = 1 fields; beside the measured line separations.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1h2_read_posthoc_slope.py OUT_REL
"""
import json, math, os, sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fn1h2_pred as P          # rstar, li, li_inv; calls safeio.enforce() on import
import safeio

FN1 = os.path.join(HERE, "..")
H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    sxx = ((x - x.mean()) ** 2).sum()
    b = ((x - x.mean()) * (y - y.mean())).sum() / sxx
    a = y.mean() - b * x.mean()
    res = y - a - b * x
    se = math.sqrt((res ** 2).sum() / (len(x) - 2) / sxx)
    return a, b, se


def main(out):
    d = safeio.read_json(os.path.join(FN1, "results", "h2", "read", "READ1.json"))
    C = np.array([P.H1[f] for f in H1])
    RX = np.array([d["h1_refs"][f]["R"]["0.55"] for f in H1])
    RN = np.array([d["matched_N"]["refs"][f]["R"]["0.55"] for f in H1])
    aX, bX, seX = ols(C, RX)
    aN, bN, seN = ols(C, RN)
    assert abs(bX - d["tests"]["0.55"]["line"][1]) < 1e-12 and abs(bN - d["matched_N"]["line"][1]) < 1e-12
    dd = RX - RN
    ad, bd, sed = ols(C, dd)
    assert abs(bd - (bX - bN)) < 1e-12
    t = bd / sed
    p = 2 * stats.t.sf(abs(t), 7)
    jk = []
    for j in range(9):
        m = np.arange(9) != j
        jk.append(ols(C[m], dd[m])[1])
    jk = np.array(jk)
    se_jk = math.sqrt(8 / 9 * ((jk - jk.mean()) ** 2).sum())
    se_naive = math.sqrt(seX ** 2 + seN ** 2)
    # (★)
    K = P.KP["0.55"]
    LX = math.log(P.XSTAR); LN = math.log(P.li_inv(P.li(P.XSTAR) / 2))
    sX = np.array([P.rstar(c, LX, K) for c in C]); sN = np.array([P.rstar(c, LN, K) for c in C])
    _, bsX, _ = ols(C, sX); _, bsN, _ = ols(C, sN)
    C2 = [d["h2"][k]["C"] for k in d["h2"] if d["h2"][k]["primary"]]
    cp, c1 = float(np.mean(C2)), float(C.mean())
    sep = lambda c: P.rstar(c, LN, K) - P.rstar(c, LX, K)
    res = dict(label="FN1-h2 read: POST-HOC slope difference X* vs matched N (beta 0.55; no verdict)",
               b_X=bX, b_N=bN, delta_b=bd, rel_change=bN / bX - 1,
               se_paired=sed, t_paired=t, p_two_sided_t7=p, se_jackknife=se_jk, jackknife_slopes=dict(zip(H1, jk)),
               se_naive_independent=se_naive, se_bX=seX, se_bN=seN,
               d_i=dict(zip(H1, dd)), d_mean=float(dd.mean()), d_sd=float(dd.std(ddof=1)),
               corr_resid_X_N=float(np.corrcoef(RX - aX - bX * C, RN - aN - bN * C)[0, 1]),
               star=dict(slope_X=bsX, slope_N=bsN, rel_change=bsN / bsX - 1,
                         sep_at_primary_mean_C=sep(cp), sep_at_h1_mean_C=sep(c1),
                         sep_mean_over_h1_fields=float(np.mean([sep(c) for c in C]))),
               measured_sep=dict(at_primary_mean_C=(aN + bN * cp) - (aX + bX * cp),
                                 at_h1_mean_C=(aN + bN * c1) - (aX + bX * c1)),
               primary_mean_C=cp, h1_mean_C=c1)
    path = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print(json.dumps(res, indent=1))
    print("written", path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

# SPDX-License-Identifier: AGPL-3.0-or-later
"""FN1-h2 read: POST-HOC simulation rows for Will's addition (2026-11-04, after the verdict was viewed; they decide
nothing and change no sealed label).

Will: "s_X − s_N = +0.16, against +0.55 predicted by (★) … With the measured shift, L-value under 'runs in N' would
sit near −1.23 … Also give the scenario means and SDs behind '1.5 SD' and '3.8–6.3 SD', stating whether they use the
sealed (★) shift or the measured one."

- The measured shift δ = s_X − s_N from the sealed record (primary s against the X* line minus s against the
  matched-N line), and its split into the part at a common slope and the part from the slope change.
- Scenarios with the sealed model and code (`fn1h2_sim.simulate`, unchanged, imported), new seeds (20261105 + i):
  "runs in N" at the MEASURED shift: conductor s_true = +δ, L-value s_true = −log 4 + δ, each under the straight-line
  truth and under the curved truth, at σ_μ 0.0213. The sealed-shift rows (s_true +0.662 / −0.731, (★) evaluated
  exactly) are read from the pinned FN1H2_SIM.json, not rerun.
- For every row: median ŝ and robust SD as sealed, plus the mean and plain SD of ŝ (rerun rows only; the pinned file
  records the median and robust SD), and the observed s's distance in robust SDs.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1h2_read_posthoc_sim.py OUT_REL
"""
import json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fn1h2_sim as S          # calls safeio.enforce() on import
import safeio

FN1 = os.path.join(HERE, "..")
REFS_SHA = "f2d390cf"          # prefix check only; the full pin is in fn1h2_pins.json
SEED = 20261105


def sim_full(seed, s_true, sig_mu, Rbar, curve):
    """As S.simulate, also returning the mean and plain SD of ŝ (same draws: same seed and call order)."""
    rng = np.random.default_rng(seed)
    e_sd = math.sqrt(2 / (S.C_SE * S.KP)) * Rbar
    f1 = (lambda c: S.B055 * c) if curve is None else (lambda c: curve[0] + curve[1] * c + curve[2] * c * c)
    Y1 = f1(S.C1)[None, :] + rng.normal(0, sig_mu, (S.NSIM, 9)) + rng.normal(0, e_sd, (S.NSIM, 9))
    Y2 = f1(S.C2 + s_true)[None, :] + rng.normal(0, sig_mu, (S.NSIM, 9)) + rng.normal(0, e_sd, (S.NSIM, 9))
    a, b = S.ols_batch(S.C1, Y1)
    s = (Y2 - a[:, None] - b[:, None] * S.C2[None, :]).mean(1) / b
    cl = S.classify(s, b)
    ok = b > 0
    return dict(s_true=s_true, sig_mu=sig_mu, median_s=float(np.median(s[ok])),
                sd_s_robust=float(np.subtract(*np.percentile(s[ok], [75, 25])) / 1.349),
                mean_s=float(s[ok].mean()), sd_s=float(s[ok].std(ddof=1)),
                P_CONDUCTOR=float((cl == 0).mean()), P_LVALUE=float((cl == 1).mean()),
                P_INCONCLUSIVE=float((cl == 2).mean()), P_VOID=float((cl == 3).mean()))


def main(out):
    rp = os.path.join(FN1, "results", "h2", "FN1H2_REFS.json")
    assert safeio.sha256_file(rp).startswith(REFS_SHA), "refs file"
    refs = safeio.read_json(rp)["h1_refs"]
    d = safeio.read_json(os.path.join(FN1, "results", "h2", "read", "READ1.json"))
    sealed = safeio.read_json(os.path.join(FN1, "results", "h2", "FN1H2_SIM.json"))
    R1 = np.array([refs[f]["R"]["0.55"] for f in S.H1])
    Rbar = float(R1.mean())
    q = np.polyfit(S.C1, R1, 2)[::-1]

    s_X, s_N = d["primary"]["s"], d["matched_N"]["s"]
    aX, bX = d["tests"]["0.55"]["line"]
    aN, bN = d["matched_N"]["line"]
    C2 = [d["h2"][k]["C"] for k in d["h2"] if d["h2"][k]["primary"]]
    R2 = [d["h2"][k]["R"]["0.55"] for k in d["h2"] if d["h2"][k]["primary"]]
    oX = float(np.mean([r - aX - bX * c for r, c in zip(R2, C2)]))
    oN = float(np.mean([r - aN - bN * c for r, c in zip(R2, C2)]))
    Cbar1 = float(np.mean(S.C1)); Cbar2 = float(np.mean(C2))
    delta = s_X - s_N
    res = dict(label="FN1-h2 read: POST-HOC simulation rows for Will's addition (no verdict)")
    res["shift"] = dict(
        s_X=s_X, s_N=s_N, delta=delta,
        star_pred_linearised=0.55, star_pred_exact=sealed["scenarios"]["runs in N conductor"]["s_true"],
        ratio_to_linearised=delta / 0.55,
        ratio_to_exact=delta / sealed["scenarios"]["runs in N conductor"]["s_true"],
        slopes=dict(b_X=bX, b_N=bN),
        offsets_R=dict(primary_vs_X_line=oX, primary_vs_N_line=oN),
        delta_at_common_slope_bX=(oX - oN) / bX,
        delta_from_slope_change=delta - (oX - oN) / bX,
        line_gap_R_at_primary_mean_C=(aN + bN * Cbar2) - (aX + bX * Cbar2),
        line_gap_R_at_h1_mean_C=(aN + bN * Cbar1) - (aX + bX * Cbar1),
        line_gap_at_h1_mean_C_in_bX_units=((aN + bN * Cbar1) - (aX + bX * Cbar1)) / bX,
        primary_mean_C=Cbar2, h1_mean_C=Cbar1)

    L4 = math.log(4)
    sc = [("runs in N, MEASURED shift, straight-line truth: conductor", delta, None),
          ("runs in N, MEASURED shift, straight-line truth: L-value", -L4 + delta, None),
          ("runs in N, MEASURED shift, curved truth: conductor", delta, q),
          ("runs in N, MEASURED shift, curved truth: L-value", -L4 + delta, q),
          ("runs in X, straight-line truth: conductor (sealed model, rerun for mean/SD)", 0.0, None),
          ("runs in X, straight-line truth: L-value (sealed model, rerun for mean/SD)", -L4, None),
          ("runs in X, curved truth: conductor (sealed model, rerun for mean/SD)", 0.0, q),
          ("runs in X, curved truth: L-value (sealed model, rerun for mean/SD)", -L4, q),
          ("runs in N, SEALED shift, straight-line truth: conductor (rerun for mean/SD)",
           sealed["scenarios"]["runs in N conductor"]["s_true"], None),
          ("runs in N, SEALED shift, straight-line truth: L-value (rerun for mean/SD)",
           sealed["scenarios"]["runs in N L-value"]["s_true"], None),
          ("runs in N, SEALED shift, curved truth: conductor (rerun for mean/SD)",
           sealed["scenarios"]["runs in N conductor"]["s_true"], q),
          ("runs in N, SEALED shift, curved truth: L-value (rerun for mean/SD)",
           sealed["scenarios"]["runs in N L-value"]["s_true"], q)]
    s_obs = s_X
    rows = {}
    for i, (name, st, curve) in enumerate(sc):
        r = sim_full(SEED + i, st, S.SIG_MU, Rbar, curve)
        r["obs_in_robust_SD"] = (s_obs - r["median_s"]) / r["sd_s_robust"]
        r["obs_in_SD_from_mean"] = (s_obs - r["mean_s"]) / r["sd_s"]
        rows[name] = r
    res["scenarios_rerun"] = rows
    res["sealed_rows_used_for_1p5_and_3p8_6p3"] = {
        k: dict(sealed["scenarios"][k], obs_in_robust_SD=(s_obs - sealed["scenarios"][k]["median_s"])
                / sealed["scenarios"][k]["sd_s_robust"])
        for k in ("curved truth, sigma_mu 0.0213: conductor", "curved truth, sigma_mu 0.0213: L-value",
                  "curved truth, runs in N, sigma_mu 0.0213: conductor",
                  "curved truth, runs in N, sigma_mu 0.0213: L-value")}
    res["will_2p9"] = dict(distance=s_obs - (-L4 + delta), implied_SE=(s_obs - (-L4 + delta)) / 2.9)
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print(json.dumps(res, indent=1))
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

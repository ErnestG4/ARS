# SPDX-License-Identifier: AGPL-3.0-or-later
"""Dead-time estimator bias on zoo cells with a known dead time (Will 2026-11-23, pvc route item (c)). DESCRIPTIVE.

ESTIMATOR UNDER TEST. reread/pvc11/power_check.refractory: d_hat = clip(0.5th percentile of the cell's within-trial
ISIs, pooled over all its trials, 0, 3 ms). It sets the S-psth-refr surrogate's dead time, which the zoo test found
NOT VALIDATED for d_GUE and B (gates/results/zoo_rate_surrogate/RESULT.md).

DATA (already recorded by the zoo run, b833976; no new simulation). Per cell, `dead` = the true dead time d (REFR pools:
d ~ U[1, 3] ms; RATE pools: d = 0) and `refractory_est_s` = d_hat on the cell itself (its O_0 trials). Routes: pvc
(1,000 REFR + 1,000 RATE cells) and allen (the same). The cell parameters kappa, R0 and m are recorded beside them.

REPORTED, per route and pool (no thresholds, no verdict):
  - bias = d_hat - d (ms): mean, median, sd, 5th / 95th percentiles; relative bias (d_hat - d) / d (REFR only);
  - the fraction at the 3 ms clip, and the bias by tercile of true d (the clip censors the top);
  - the bias by tercile of kappa (tuning concentrates ISIs in the preferred conditions) and, for allen, of R0.
EXPECTED BEFORE RUNNING (stated, not fitted): for Poisson with dead time d, ISI = d + an exponential tail, so the 0.5th
percentile is about d + 0.005 / lambda_high. Pooled over conditions, the shortest ISIs come from the highest-rate
stretches, so the bias is small and positive (about 0.05-0.2 ms at the pvc rates), except near the 3 ms clip. On RATE
cells (d = 0) the estimate is the pure tail term.

  python gates/zoo_deadtime_estimator.py   -> gates/results/zoo_deadtime_estimator/result.json
"""
import json
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
SRC = R / "gates/results/zoo_rate_surrogate"
OUT = R / "gates/results/zoo_deadtime_estimator"


def summary(x):
    x = np.asarray(x, float)
    return dict(n=int(x.size), mean=float(x.mean()), median=float(np.median(x)), sd=float(x.std(ddof=1)),
                q05=float(np.quantile(x, 0.05)), q95=float(np.quantile(x, 0.95)))


def by_tercile(key, v, bias):
    v = np.asarray(v, float)
    e = np.quantile(v, [0, 1 / 3, 2 / 3, 1])
    out = []
    for i in range(3):
        m = (v >= e[i]) & (v <= e[i + 1]) if i == 2 else (v >= e[i]) & (v < e[i + 1])
        out.append(dict(**{key: [float(e[i]), float(e[i + 1])]}, bias_ms=summary(bias[m])))
    return out


def main():
    res = {}
    for route in ("pvc", "allen"):
        for pool in ("REFR", "RATE"):
            recs = [json.loads(l) for l in (SRC / f"{route}_{pool}.jsonl").read_text().splitlines() if l.strip()]
            d = np.array([r["dead"] for r in recs]) * 1e3
            dh = np.array([r["refractory_est_s"] for r in recs]) * 1e3
            b = dh - d
            r = dict(true_d_ms=summary(d), estimate_ms=summary(dh), bias_ms=summary(b),
                     at_clip_fraction=float(np.mean(dh >= 3.0 - 1e-9)),
                     by_kappa=by_tercile("kappa", [x["kappa"] for x in recs], b))
            if pool == "REFR":
                r["relative_bias"] = summary(b / d)
                r["by_true_d"] = by_tercile("true_d_ms", d, b)
            if route == "allen":
                r["by_R0"] = by_tercile("R0_Hz", [x["R0"] for x in recs], b)
            res[f"{route}_{pool}"] = r
    OUT.mkdir(parents=True, exist_ok=True)
    out = dict(what="dead-time estimator bias (power_check.refractory) on zoo cells with a known dead time; descriptive",
               source="gates/results/zoo_rate_surrogate/*_{REFR,RATE}.jsonl (b833976 run)", result=res)
    (OUT / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in res.items():
        line = f"{k:12s} bias {v['bias_ms']['mean']:+.3f} ms (median {v['bias_ms']['median']:+.3f}, sd {v['bias_ms']['sd']:.3f})"
        if "relative_bias" in v:
            line += f"  relative {v['relative_bias']['mean']:+.3f}"
        print(line + f"  at clip {v['at_clip_fraction']:.3f}")


if __name__ == "__main__":
    main()

"""Reported only (no rule). G2.lock.D20 attribution: exceedances of every schedule row at both runs' thresholds
(c*_sched = 1.3513 under D20, 1.3753 under D18), each row's q99, and a 500-draw bootstrap sd of the calibrators' q99.
Reads the banked chunks of G2.lock.D20 and G2.lock.fresh; generates nothing."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402


def load(d):
    return np.concatenate([np.load(f) for f in sorted(glob.glob(str(C.RESULTS / d / "chunk_*.npy")))])[:, 0]


thr = {"D20": json.loads((C.RESULTS / "G2.lock.D20/result.json").read_text())["c_star_sched"],
       "D18": json.loads((C.RESULTS / "G2.lock.fresh/result.json").read_text())["c_star_sched"]}
out = {"thresholds": thr, "rows": {}, "calibration_q99": {}}
for run, gate, suf in (("D20", "G2.lock.D20", "_D20"), ("D18", "G2.lock.fresh", "_D17")):
    for row in ("sched_loo_val", "sched_const_val", "schedcal_poisson_val", "schedcal_gamma4_val"):
        A = load(f"{gate}/chunks/{row}{suf}")
        out["rows"][f"{run} {row}"] = dict(n=int(A.size), q99=float(np.quantile(A, 0.99)),
                                           **{f"over_{k}": int(np.sum(A > v)) for k, v in thr.items()})
    for row in ("schedcal_poisson_cal", "schedcal_gamma4_cal"):
        A = load(f"{gate}/chunks/{row}{suf}")
        bs = [np.quantile(np.random.default_rng([20261026, i]).choice(A, A.size), 0.99) for i in range(500)]
        out["calibration_q99"][f"{run} {row}"] = dict(q99=float(np.quantile(A, 0.99)), bootstrap_sd=float(np.std(bs)))
(C.RESULTS / "diagnostics" / "lock_d20_threshold.json").write_text(json.dumps(out, indent=1) + "\n")
for k, v in out["rows"].items():
    print(k, v)
for k, v in out["calibration_q99"].items():
    print(k, v)

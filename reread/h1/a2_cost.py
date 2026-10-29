"""H1 Amendment 1: measure the A2 calibration cost (synthetic; no data). One segmented-template replicate is
gates/nmin.seg_template + gates/nmin.seg_binned on an Allen-like segment structure (default 600 segments of ~35 events,
counts Poisson(35) floored at 30). Times each template, then estimates CPU-hours per readable unit at
(N_CAL_A2 + N_VAL_A2) x 3 templates. Usage: a2_cost.py [n_segments] [mean_events] [reps]"""
import json
import sys
import time
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import config as CF  # noqa: E402
import nmin  # noqa: E402


def main():
    n_seg = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    mean_ev = float(sys.argv[2]) if len(sys.argv) > 2 else 35.0
    reps = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    g = np.random.default_rng([CF.A2_SEED, 999])
    counts = [int(max(30, c)) for c in g.poisson(mean_ev, n_seg)]
    f_lo = 5.0 / (np.median(counts) - 1)
    nmin.seg_binned(nmin.seg_template("Poisson", counts, g), f_lo)          # warm-up
    per = {}
    for kind in CF.CAL_TEMPLATES:
        ts = []
        for _ in range(reps):
            t0 = time.process_time()
            nmin.seg_binned(nmin.seg_template(kind, counts, g), f_lo)
            ts.append(time.process_time() - t0)
        per[kind] = dict(mean_cpu_s=float(np.mean(ts)), min_cpu_s=float(np.min(ts)), max_cpu_s=float(np.max(ts)))
    n_rep = CF.N_CAL_A2 + CF.N_VAL_A2
    unit_s = sum(v["mean_cpu_s"] for v in per.values()) * n_rep
    out = dict(n_segments=n_seg, mean_events=mean_ev, total_events=int(sum(counts)), f_lo=f_lo, reps=reps,
               per_template=per, replicates_per_template=n_rep, cpu_hours_per_readable_unit=unit_s / 3600,
               note="single-threaded process CPU time on this machine; validation distances add a negligible amount")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

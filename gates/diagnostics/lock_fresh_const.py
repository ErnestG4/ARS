"""Diagnostic (reported only; not a gate): which fractions make G2-lock-fresh arm (i) (constant rate, session
754312389) exceed c*_sched in 35/2000 validation replicates, and how session 754312389's schedule differs from
732592105's. Reads the committed chunks to find the exceeding replicates, then re-reads them (same seeds)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.argv = [sys.argv[0], "--fresh"]
import common as C  # noqa: E402
import g2_lock as G  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import contrast, farey  # noqa: E402

res = json.loads((C.RESULTS / "G2.lock.fresh" / "result.json").read_text())
cs = res["c_star_sched"]
A = G.load("sched", "const", "val", G.N_VAL)
idx = [int(i) for i in np.where(A[:, 0] > cs)[0]]
sc, lines, _ = G.sched_ctx()
rows = []
for r in idx[:12]:
    t, _ = Ng.sched_train(sc, G.RNG(G.GATE + ".sched.const", r, val=True))
    cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0, protocol_lines=lines)
    top = sorted(cp["rows"], key=lambda x: -x["C_h"])[:3]
    rows.append(dict(r=r, top=[(x["frac"], round(x["C_h"], 3), round(float(eval(x["frac"])) * sc["f_base"], 4)) for x in top]))
s0 = Ng.schedule(None)
out = dict(c_star_sched=cs, n_exceed=len(idx), replicates=rows,
           sched_754312389=dict(n=int(sc["start"].size), f_base=sc["f_base"], span=sc["t1"] - sc["t0"],
                                period_median=float(np.median(np.diff(sc["start"]))),
                                gaps_over_4s=int(np.sum(np.diff(sc["start"]) > 4)),
                                tfs=sorted(set(np.round(sc["tf"][~np.isnan(sc["tf"])], 3).tolist()))),
           sched_732592105=dict(n=int(s0["start"].size), f_base=s0["f_base"], span=s0["t1"] - s0["t0"],
                                gaps_over_4s=int(np.sum(np.diff(s0["start"]) > 4))))
(C.RESULTS / "diagnostics" / "lock_fresh_const.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))

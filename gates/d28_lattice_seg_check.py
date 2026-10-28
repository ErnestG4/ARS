"""D28 (A6) known-answer check of verdict.lattice_fires_segments (synthetic only). Committed before it runs.
Segment structures: 64 segments of 60 events (the H1/G2 segmented regime). Required: a perfect clock (np.arange) and a
jittered clock (sigma 0.05) FIRE in 20/20 replicates; Poisson (unit-rate exponential gaps) and GUE (semicircle-unfolded
beta-Hermite bulk, cut into the same segments) fire in 0/20. Seeds base 20261048."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import nmin as M  # noqa: E402
from engine import verdict  # noqa: E402

GATE, BASE, NS, NE, R = "D28.lattice_seg.check", 20261048, 64, 60, 20


def make(kind, g):
    if kind == "clock":
        return [np.arange(NE, dtype=float) for _ in range(NS)]
    if kind == "jitter":
        return [np.sort(np.arange(NE) + g.normal(0, 0.05, NE)) for _ in range(NS)]
    if kind == "Poisson":
        return M.seg_template("Poisson", [NE] * NS, g)
    return M.seg_template("GUE", [NE] * NS, g)


out = {"gate": GATE, "seed_base": BASE, "rows": {}}
want = {"clock": True, "jitter": True, "Poisson": False, "GUE": False}
ok = True
for kind, w in want.items():
    fired = [verdict.lattice_fires_segments(make(kind, C.rng(GATE + "." + kind, r, base=BASE)))[0] for r in range(R)]
    k = int(sum(fired))
    good = (k == R) if w else (k == 0)
    out["rows"][kind] = dict(fired=k, n=R, must_fire=w, passed=bool(good))
    ok &= good
out.update(passed=bool(ok), outcome="PASS" if ok else "FAIL")
print(out["outcome"], out["rows"], C.write_result(GATE, out))

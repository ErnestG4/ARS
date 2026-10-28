"""G2 class half, rate row only (ENGINE_V2_SPEC D21; Will 2026-10-26). Committed before it runs. Usage: g2_rate_row.py [workers]

The rate negative of G2 (8 orientations, OSI-like tuning 4..40 Hz, onset transient, 2 s trials; PSTH leave-one-trial-out
unfold; segment-averaged S, f_lo = 5 / median segment span) at n_tr = 28 trials per orientation, so that every replicate
clears N_min = 4000 (banked run at 22 trials: qualifying mean 3944, sd 98). Segment-matched D16 calibration at the new
structure (segment counts and f_lo from replicate 0 of the rate negative on the calibration base), 500 per template,
base 20261031. Negatives: 1,000, base 20261032. Decision: verdict.decide_n at N_min.
Pass iff no replicate is UNDERPOWERED and misclassified (GUE or GOE) <= 0.01 with Wilson 99% upper <= 0.02 at n = 1000.
Counts over all replicates are reported.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import nmin as M  # noqa: E402
from engine import verdict  # noqa: E402

GATE = C.x2_gate("G2.rate.row")
N_TR = 28 * C.SIZE                                      # D24: 2x = 2x trials
CAL, VAL = 20261031, 20261032
N_CAL, N_VAL, CH = 500, 1000, 25


def path(what, c):
    return C.RESULTS / GATE / "chunks" / what / f"chunk_{c:04d}.npy"


def save(p, a):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, a)
    os.replace(tmp, p)


def t_segcal(args):
    kind, c, f_lo, counts = args
    C.cap_memory(4.0)
    p = path(f"segcal_{kind}", c)
    if not p.exists():
        save(p, np.array([M.seg_binned(M.seg_template(kind, counts, C.rng(GATE + ".segcal." + kind, r, base=CAL)), f_lo)[1]
                          for r in range(c * CH, (c + 1) * CH)]))
    return str(p)


def t_neg(args):
    c, f_lo = args
    C.cap_memory(4.0)
    p = path("neg_rate", c)
    if not p.exists():
        rows = []
        for r in range(c * CH, (c + 1) * CH):
            segs = M.rate_trials(0, C.rng(GATE + ".rate", r, base=VAL), n_tr=N_TR)
            lat = float(verdict.lattice_fires_segments(segs)[0])      # D28 (A6): computed, never a literal 0.0
            rows.append(np.concatenate([[lat, sum(x.size for x in segs)], M.seg_binned(segs, f_lo)[1]]))
        save(p, np.array(rows))
    return str(p)


def load(what, k):
    return np.concatenate([np.load(path(what, c)) for c in range(k // CH)])


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    nm = json.loads((C.RESULTS / "Nmin" / "result.json").read_text())["N_min"]
    segs0 = M.rate_trials(0, C.rng(GATE + ".rate.spec", 0, base=CAL), n_tr=N_TR)
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in segs0]))
    counts = [x.size for x in segs0]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(t_segcal, [(k, c, f_lo, counts) for k in ("Poisson", "GOE", "GUE") for c in range(N_CAL // CH)], chunksize=1))
        print("segment calibration done", flush=True)
        list(ex.map(t_neg, [(c, f_lo) for c in range(N_VAL // CH)], chunksize=1))
    sb = verdict.band_bins_d16(f_lo)
    segc = {k: verdict.calibrate_d16(load(f"segcal_{k}", N_CAL), sb, k) for k in ("Poisson", "GOE", "GUE")}
    rad = {k: v["radius"] for k, v in segc.items()}
    A = load("neg_rate", N_VAL)
    labs = [verdict.decide_n(verdict.distances_d16(sb, row[2:], segc), rad, bool(row[0]), int(row[1]), nm)[0] for row in A]
    k = sum(l in ("GUE", "GOE") for l in labs)
    under = labs.count("UNDERPOWERED")
    hi = float(M.wilson_hi(k, len(labs)))
    ok = under == 0 and k / len(labs) <= 0.01 and hi <= 0.02
    q = A[:, 1]
    out = {"gate": GATE, "rule": "D21 (G2 rate row)", "N_min": nm, "n_tr": N_TR, "f_lo": f_lo, "n_segments_spec": len(counts),
           "qualifying_events": dict(mean=float(q.mean()), sd=float(q.std()), min=float(q.min()), max=float(q.max())),
           "counts": {l: labs.count(l) for l in sorted(set(labs))}, "misclassified": k, "underpowered": under,
           "n": len(labs), "wilson99_hi": hi, "passed": bool(ok), "outcome": "PASS" if ok else "FAIL"}
    print(json.dumps(out), C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

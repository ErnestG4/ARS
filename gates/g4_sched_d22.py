"""G4 schedule cells under D20 lines and the D22 threshold (ENGINE_V2_SPEC D22; Will 2026-10-28). Committed before it
runs; runs only after G2.lock.D22 PASSES. Usage: g4_sched_d22.py [workers] [--x2]
As the D21 version (below), with the threshold from G2.lock.D22 and seed base 20261044. Each replicate also stores
m_f0 = the largest C_h over above-threshold-eligible fractions in f0's harmonic set {n f0} with all harmonics positive,
so detection at ANY threshold is m_f0 > threshold. That gives the sensitivity cost on the same trains: detection at
the D22 (q99.5) threshold against detection at the q99 threshold of the same D22 calibration. A consistency check
requires the family-level detection to equal m_f0 > threshold in every replicate.
--x2 (D24): 2x replicates (400 per cell), threshold from G2.lock.D22.x2, gate G4.sched.D22.x2.
D21 docstring:

As g4_family.py's schedule background (session 754312389; a/q in {1/2, 1/3, 2/5}; kappa 1, 4; eps 0 .. 0.2; 200 per
cell; plant at (a/q) f_base; lambda_LOO; family-level detection; UNREADABLE when f0 is unreadable in more than half of a
cell's replicates), with the D20 named lines and threshold = G2.lock.D21's c*_sched. Seeds: base 20261033.
Pass: eps = 0 detection <= 0.015 with Wilson 99% upper <= 0.03. Reported against G4.family's schedule cells: detection
per cell, eps50, and the change (the sensitivity cost of the D21 threshold and the D20 lines).
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import contrast  # noqa: E402
from g4_family import EPS, FRACS, KAPPAS, CH, wilson  # noqa: E402

R = 200 * C.SIZE

GATE = C.x2_gate("G4.sched.D22")
SESSION = "session_754312389"
BASE = 20261044


def task(args):
    (a, q), kappa, eps, c, thr = args
    C.cap_memory(4.0)
    tag = f"schedule_{a}-{q}_k{kappa:g}_e{eps:g}"
    p = C.RESULTS / GATE / "chunks" / tag / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    sc = Ng.schedule(SESSION)
    lines = Ng.named_lines_d20(sc, 2.0)
    f0 = Fraction(a, q)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + "." + tag, r, base=BASE)
        t, _ = Ng.sched_train(sc, g)
        t = Ng.plant(t, g, eps, a / q * sc["f_base"], kappa)
        cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0, rate=Ng.lam_loo_grid(sc, t, 2.0),
                                       protocol_lines=lines)
        lr = contrast.lock_readout(cp, thr)
        det = any((Fraction(m) / f0).denominator == 1 for fam in lr["families"] for m in fam["members"])
        mf = [r_["C_h"] for r_ in cp["rows"] if (Fraction(r_["frac"]) / f0).denominator == 1 and r_["all_harmonics_positive"]]
        m_f0 = max(mf) if mf else -np.inf
        fund_ok = any(Fraction(fam["fundamental"]) == f0 for fam in lr["families"])
        rows.append([cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf, float(det), float(fund_ok),
                     float(f"{a}/{q}" in lr["testable"]), m_f0])
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def curve_of(d_root, tag_fn):
    curve = []
    for e in EPS:
        d = d_root / tag_fn(e)
        A = np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(R // CH)])
        if A[:, 3].mean() < 0.5:
            curve.append(dict(eps=e, status="UNREADABLE", testable_fraction=float(A[:, 3].mean())))
            continue
        k = int(A[:, 1].sum())
        lo, hi = wilson(k, A.shape[0], 1.959964)
        curve.append(dict(eps=e, detected=k, n=int(A.shape[0]), p=k / A.shape[0], wilson95=[lo, hi]))
    rd = [x for x in curve if "p" in x]
    e50 = None
    for i in range(1, len(rd)):
        if rd[i - 1]["p"] < 0.5 <= rd[i]["p"]:
            e50 = rd[i - 1]["eps"] + (0.5 - rd[i - 1]["p"]) / (rd[i]["p"] - rd[i - 1]["p"]) * (rd[i]["eps"] - rd[i - 1]["eps"])
            break
    return curve, e50


def main():
    g2 = json.loads((C.RESULTS / ("G2.lock.D22.x2" if C.X2 else "G2.lock.D22") / "result.json").read_text())
    if g2.get("outcome") != "PASS":
        raise RuntimeError("G2.lock.D22 has not passed")
    thr, thr99 = g2["c_star_sched"], g2["c_star_sched_at_q99"]
    nums = [x for x in sys.argv[1:] if x.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 4.5)))
    jobs = [(fr, k, e, c, thr) for fr in FRACS for k in KAPPAS for e in EPS for c in range(R // CH)]
    print(len(jobs), "chunks on", workers, "workers; threshold", thr, flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    old = json.loads((C.RESULTS / "G4.family" / "result.json").read_text())
    out = {"gate": GATE, "rule": "D22 (D20 lines, D22 threshold)" + ("; D24 2x replicates" if C.X2 else ""),
           "session": SESSION, "threshold": thr, "threshold_q99_same_calibration": thr99,
           "threshold_G4_family": old["c_star_sched"], "curves": {}, "sensitivity_q995_vs_q99": {}}
    consistent = True
    for (a, q) in FRACS:
        for kappa in KAPPAS:
            row = {}
            for e in EPS:
                d = C.RESULTS / GATE / "chunks" / f"schedule_{a}-{q}_k{kappa:g}_e{e:g}"
                A = np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(R // CH)])
                consistent &= bool(np.all((A[:, 4] > thr) == (A[:, 1] > 0.5)))
                row[f"{e:g}"] = dict(p_q995=float(np.mean(A[:, 4] > thr)), p_q99=float(np.mean(A[:, 4] > thr99)),
                                     testable_fraction=float(A[:, 3].mean()))
            out["sensitivity_q995_vs_q99"][f"schedule {a}/{q} kappa={kappa:g}"] = row
    out["m_f0_consistent_with_family_detection"] = bool(consistent)
    k0 = n0 = 0
    for (a, q) in FRACS:
        for kappa in KAPPAS:
            curve, e50 = curve_of(C.RESULTS / GATE / "chunks", lambda e: f"schedule_{a}-{q}_k{kappa:g}_e{e:g}")
            key = f"schedule {a}/{q} kappa={kappa:g}"
            prev = old["curves"].get(key, {})
            out["curves"][key] = dict(curve=curve, eps50=e50, eps50_G4_family=prev.get("eps50"),
                                      p_G4_family=[x.get("p", x.get("status")) for x in prev.get("curve", [])])
            c0 = curve[0]
            if "p" in c0:
                k0, n0 = k0 + c0["detected"], n0 + c0["n"]
    _, hi99 = wilson(k0, n0, 2.5758)
    ok = n0 > 0 and k0 / n0 <= 0.015 and hi99 <= 0.03 and consistent
    out["eps0"] = dict(detected=k0, n=n0, wilson99_hi=float(hi99), passed=bool(ok))
    out.update(passed=bool(ok), outcome="PASS" if ok else "FAIL")
    print(out["outcome"], C.write_result(GATE, out), flush=True)
    for k, v in out["curves"].items():
        print(k, "eps50", v["eps50"], "was", v["eps50_G4_family"])


if __name__ == "__main__":
    main()

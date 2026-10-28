"""G4 -- sensitivity of the locking readout (ENGINE_V2_SPEC.md D15; D17 for the schedule background).

A fraction eps of events is replaced by events locked at f0 = (a/q) f_base (von Mises kappa), for a/q in {1/2, 1/3,
2/5}, kappa in {1, 4}, eps in {0, 0.01, 0.02, 0.05, 0.1, 0.2}. Backgrounds:
  poisson, gamma4   N = 2e4, rate 1, f_base = 1, f_max = 1, constant rate; threshold c* from G2-lock (stationary)
  schedule          the tuned schedule train, f_base = 1/median period, f_max = 2 Hz, Jarvis-Mitra lambda_LOO,
                    protocol lines calibrated out (D17); threshold c*_sched from G2-lock (D17 run)
200 replicates per cell. Detected iff max C_h > threshold, argmax = the planted a/q, all its harmonics positive.
Reported: detection probability with Wilson 95% intervals; eps50 per (background, a/q, kappa) by linear
interpolation of the detection curve. Pass: at eps = 0, detection <= 0.015 with Wilson 99% upper <= 0.03 per
background (pooled over its eps = 0 cells). No power requirement.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import contrast  # noqa: E402

GATE = "G4.sensitivity"
FRACS = ((1, 2), (1, 3), (2, 5))
KAPPAS = (1.0, 4.0)
EPS = (0.0, 0.01, 0.02, 0.05, 0.1, 0.2)
BGS = ("poisson", "gamma4", "schedule")
R, CH = 200, 25


def wilson(k, n, z):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def thresholds():
    g2 = json.loads((C.RESULTS / "G2.lock" / "result.json").read_text())
    if "D17" not in g2.get("rule", ""):
        raise RuntimeError("G2-lock result is not the D17 run")
    return g2["c_star"], g2["c_star_sched"]


def task(args):
    bg, (a, q), kappa, eps, c = args
    C.cap_memory(3.0)
    tag = f"{bg}_{a}-{q}_k{kappa:g}_e{eps:g}"
    p = C.RESULTS / GATE / "chunks" / tag / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + "." + tag, r)
        if bg == "schedule":
            sc = Ng.schedule()
            t, _ = Ng.sched_train(sc, g)
            t = Ng.plant(t, g, eps, a / q * sc["f_base"], kappa)
            cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0,
                                           rate=Ng.lam_loo_grid(sc, t, 2.0), protocol_lines=Ng.named_lines(sc, 2.0))
        else:
            t = Ng.STATIONARY[bg](20_000, g)
            t = Ng.plant(t, g, eps, a / q, kappa)
            cp = contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)
        rows.append([cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf,
                     float(cp["argmax"] == f"{a}/{q}"), float(bool(cp["argmax_all_harmonics_positive"]))])
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else max(1, min(12, int(C.mem_available_gb() / 3.5)))
    bgs = sys.argv[2].split(",") if len(sys.argv) > 2 else BGS
    cstar, csched = thresholds()
    jobs = [(bg, fr, k, e, c) for bg in bgs for fr in FRACS for k in KAPPAS for e in EPS for c in range(R // CH)]
    print(f"{len(jobs)} chunks on {workers} workers; c* = {cstar}, c*_sched = {csched}", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "c_star": cstar, "c_star_sched": csched, "curves": {}, "eps0": {}}
    ok = True
    for bg in bgs:
        thr = csched if bg == "schedule" else cstar
        k0 = n0 = 0
        for (a, q) in FRACS:
            for kappa in KAPPAS:
                curve = []
                for e in EPS:
                    tag = f"{bg}_{a}-{q}_k{kappa:g}_e{e:g}"
                    d = C.RESULTS / GATE / "chunks" / tag
                    A = np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(R // CH)])
                    det = (A[:, 0] > thr) & (A[:, 1] == 1) & (A[:, 2] == 1)
                    k = int(det.sum())
                    lo, hi = wilson(k, A.shape[0], 1.959964)
                    curve.append(dict(eps=e, detected=k, n=int(A.shape[0]), p=k / A.shape[0], wilson95=[lo, hi]))
                    if e == 0:
                        k0, n0 = k0 + k, n0 + A.shape[0]
                ps = [c_["p"] for c_ in curve]
                e50 = None
                for i in range(1, len(EPS)):
                    if ps[i - 1] < 0.5 <= ps[i]:
                        e50 = EPS[i - 1] + (0.5 - ps[i - 1]) / (ps[i] - ps[i - 1]) * (EPS[i] - EPS[i - 1])
                        break
                out["curves"][f"{bg} {a}/{q} kappa={kappa:g}"] = dict(curve=curve, eps50=e50)
        _, hi99 = wilson(k0, n0, 2.5758)
        pas = k0 / n0 <= 0.015 and hi99 <= 0.03
        out["eps0"][bg] = dict(detected=k0, n=n0, rate=k0 / n0, wilson99_hi=float(hi99), passed=bool(pas))
        ok &= pas
    out.update(passed=bool(ok), witness_fails_as_required=None, witness="none run (D24 sweep A3: was a constant True)", convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok else "FAIL")
    if set(bgs) != set(BGS):   # D28 (B2): a partial background list never writes the canonical result or a PASS
        out.update(outcome=f"PARTIAL (backgrounds read: {sorted(bgs)})", passed=False)
        print(out["outcome"], C.write_result(GATE + ".partial", out), flush=True)
        return
    print(out["outcome"], C.write_result(GATE, out), flush=True)
    for k, v in out["curves"].items():
        print(k, "eps50", v["eps50"], [round(c_["p"], 2) for c_ in v["curve"]])


if __name__ == "__main__":
    main()

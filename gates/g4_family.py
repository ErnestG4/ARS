"""G4 under D18 (Will 2026-10-20): fresh seeds, the fresh schedule instance, detection at family level. Usage:
g4_family.py [workers]

Same cells as g4_sensitivity.py (a/q in {1/2, 1/3, 2/5}; kappa 1, 4; eps 0 .. 0.2; backgrounds Poisson, gamma(4) at
N = 2e4 and f_base = 1; the tuned train on session 754312389's schedule with lambda_LOO and protocol lines calibrated
out). Thresholds from the fresh G2-lock run (gates/results/G2.lock.fresh/result.json). Seeds: base FRESH_VAL.
Per replicate: lock_readout at the threshold. Detected iff some family contains a member of {n f0}. Also stored:
whether the named fundamental is f0, and whether f0 is testable in that read.
A cell is UNREADABLE when f0 is unreadable in more than half of its replicates; it is not a detection rate of 0.
Reported: detection with Wilson 95%, eps50, fundamental-correct rate, and whether each curve is monotone
non-decreasing in eps (counts; strict). Pass: eps = 0 detection <= 0.015 with Wilson 99% upper <= 0.03 per background.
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

# D25 (`--d25`; Will 2026-10-28): the stationary cells under the D25 battery's c*, base 20261047, with m_f0 stored so
# detection is read at the D25 (q99.5) and the same calibration's q99 threshold on the same trains.
D25 = "--d25" in sys.argv
GATE = C.x2_gate("G4.family.D25" if D25 else "G4.family")
BASE = 20261047 if D25 else C.FRESH_VAL
SESSION = "session_754312389"
FRACS = ((1, 2), (1, 3), (2, 5))
KAPPAS = (1.0, 4.0)
EPS = (0.0, 0.01, 0.02, 0.05, 0.1, 0.2)
BGS = ("poisson", "gamma4") if (C.X2 or D25) else ("poisson", "gamma4", "schedule")   # D24: 2x is stationary only
R, CH = 200, 25


def wilson(k, n, z):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def task(args):
    bg, (a, q), kappa, eps, c, thr = args
    C.cap_memory(3.0)
    tag = f"{bg}_{a}-{q}_k{kappa:g}_e{eps:g}"
    p = C.RESULTS / GATE / "chunks" / tag / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    f0 = Fraction(a, q)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + "." + tag, r, base=BASE)
        if bg == "schedule":
            sc = Ng.schedule(SESSION)
            t, _ = Ng.sched_train(sc, g)
            t = Ng.plant(t, g, eps, a / q * sc["f_base"], kappa)
            cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0,
                                           rate=Ng.lam_loo_grid(sc, t, 2.0), protocol_lines=Ng.named_lines(sc, 2.0))
        else:
            t = Ng.plant(Ng.STATIONARY[bg](20_000 * C.SIZE, g), g, eps, a / q, kappa)
            cp = contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)
        lr = contrast.lock_readout(cp, thr)
        harm = set()
        for fam in lr["families"]:
            for m in fam["members"]:
                if (Fraction(m) / f0).denominator == 1:
                    harm.add(fam["fundamental"])
        det = bool(harm)
        fund_ok = any(Fraction(fam["fundamental"]) == f0 for fam in lr["families"])
        testable = f"{a}/{q}" in lr["testable"]
        row = [cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf, float(det), float(fund_ok), float(testable)]
        if D25:
            mf = [r_["C_h"] for r_ in cp["rows"] if (Fraction(r_["frac"]) / f0).denominator == 1 and r_["all_harmonics_positive"]]
            row.append(max(mf) if mf else -np.inf)
        rows.append(row)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def main():
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 3.5)))
    if D25:
        g2 = json.loads((C.RESULTS / C.x2_gate("G2.lock.D25") / "result.json").read_text())
        if g2.get("outcome") != "PASS":
            raise RuntimeError("the D25 battery has not passed")
        cstar, csched, c99 = g2["c_star"], None, g2["c_star_at_q99"]
    elif C.X2:     # D24: thresholds at 2x come from the 2x battery; the schedule cells' 2x is under D22
        g2 = json.loads((C.RESULTS / "G2.lock.fresh.x2" / "result.json").read_text())
        cstar, csched = g2["c_star"], None
    else:
        g2 = json.loads((C.RESULTS / "G2.lock.fresh" / "result.json").read_text())
        if "D18" not in g2.get("rule", "") or g2.get("session") != SESSION:
            raise RuntimeError("G2-lock fresh result missing or not the D18 run on the fresh instance")
        cstar, csched = g2["c_star"], g2["c_star_sched"]
    jobs = [(bg, fr, k, e, c, csched if bg == "schedule" else cstar)
            for bg in BGS for fr in FRACS for k in KAPPAS for e in EPS for c in range(R // CH)]
    print(f"{len(jobs)} chunks on {workers} workers; c* = {cstar}, c*_sched = {csched}", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "rule": ("D25" if D25 else "D18") + ("; D24 2x" if C.X2 else ""), "session": SESSION,
           "c_star": cstar, "c_star_sched": csched, "curves": {}, "eps0": {}}
    if D25:
        out["c_star_at_q99_same_calibration"] = c99
        sens, consistent = {}, True
        for bg in BGS:
            for (a, q) in FRACS:
                for kappa in KAPPAS:
                    row = {}
                    for e in EPS:
                        d = C.RESULTS / GATE / "chunks" / f"{bg}_{a}-{q}_k{kappa:g}_e{e:g}"
                        A = np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(R // CH)])
                        consistent &= bool(np.all((A[:, 4] > cstar) == (A[:, 1] > 0.5)))
                        row[f"{e:g}"] = dict(p_q995=float(np.mean(A[:, 4] > cstar)), p_q99=float(np.mean(A[:, 4] > c99)))
                    sens[f"{bg} {a}/{q} kappa={kappa:g}"] = row
        out["sensitivity_q995_vs_q99"] = sens
        out["m_f0_consistent_with_family_detection"] = bool(consistent)
    ok = True
    for bg in BGS:
        k0 = n0 = 0
        for (a, q) in FRACS:
            for kappa in KAPPAS:
                curve = []
                for e in EPS:
                    tag = f"{bg}_{a}-{q}_k{kappa:g}_e{e:g}"
                    d = C.RESULTS / GATE / "chunks" / tag
                    A = np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(R // CH)])
                    n = A.shape[0]
                    if A[:, 3].mean() < 0.5:
                        curve.append(dict(eps=e, status="UNREADABLE", testable_fraction=float(A[:, 3].mean())))
                        continue
                    k = int(A[:, 1].sum())
                    lo, hi = wilson(k, n, 1.959964)
                    curve.append(dict(eps=e, detected=k, n=n, p=k / n, wilson95=[lo, hi],
                                      fundamental_is_f0=float(A[:, 2].mean()), testable_fraction=float(A[:, 3].mean())))
                    if e == 0:
                        k0, n0 = k0 + k, n0 + n
                rd = [c_ for c_ in curve if "p" in c_]
                ps = [c_["p"] for c_ in rd]
                mono = all(ps[i] <= ps[i + 1] for i in range(len(ps) - 1)) if len(ps) > 1 else None
                e50 = None
                for i in range(1, len(rd)):
                    if ps[i - 1] < 0.5 <= ps[i]:
                        e50 = rd[i - 1]["eps"] + (0.5 - ps[i - 1]) / (ps[i] - ps[i - 1]) * (rd[i]["eps"] - rd[i - 1]["eps"])
                        break
                out["curves"][f"{bg} {a}/{q} kappa={kappa:g}"] = dict(curve=curve, eps50=e50, monotone=mono)
        if n0:
            _, hi99 = wilson(k0, n0, 2.5758)
            pas = k0 / n0 <= 0.015 and hi99 <= 0.03
            out["eps0"][bg] = dict(detected=k0, n=n0, rate=k0 / n0, wilson99_hi=float(hi99), passed=bool(pas))
            ok &= pas
        else:
            out["eps0"][bg] = dict(status="UNREADABLE")
            ok = False         # D28 (A7): a background with no readable eps = 0 cell cannot pass (UNREADABLE is not 0)
    # witness_fails_as_required was a constant True here (D24 sweep): G4 has no witness run; recorded as such.
    ok = ok and out.get("m_f0_consistent_with_family_detection", True)
    out.update(passed=bool(ok), witness_fails_as_required=None, witness="none run (D24 sweep: was a constant True)",
               convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok else "FAIL")
    print(out["outcome"], C.write_result(GATE, out), flush=True)
    for k, v in out["curves"].items():
        print(k, "monotone", v["monotone"], "eps50", v["eps50"],
              [c_.get("p", c_.get("status")) if not isinstance(c_.get("p"), float) else round(c_["p"], 2) for c_ in v["curve"]])


if __name__ == "__main__":
    main()

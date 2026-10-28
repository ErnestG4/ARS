"""G2 locking half, schedule threshold under D22 (ENGINE_V2_SPEC D22; Will 2026-10-28): the D21 design at q99.5, sized
by the D22/D23 power check (gates/results/D22.power: P(PASS | exact) >= 0.99 in both scenarios). Committed before it
runs. Usage: g2_lock_d22.py [workers] [--x2]
Changes from D21: threshold quantile 0.995 (was 0.99); 2,000 calibration replicates per family per set (was 1,000);
4,000 validation per family (was 2,000); fresh seed bases 20261041 (set 0), 20261042 (set 1), 20261043 (validation).
Calibration trains use session 754312389's actual stimulus order (sched_train on the real table), as D21's did.
Also reported (descriptive, for G4's sensitivity comparison): each set's q99 threshold on the same calibration values.
--x2 (D24): 2x replicates at the fixed protocol (same order, same trials): 4,000 calibration and 8,000 validation, seed
bases shifted by C.X2_SEED_SHIFT, gate G2.lock.D22.x2. The legacy witness is not re-run at 2x (size-independent).
Original D21 docstring follows, for the parts unchanged.

Instance: session 754312389, f_max = 2 Hz, D20 lines. Calibrators on the protocol, 1,000 replicates each:
  Poisson and gamma(4) at the schedule's span and mean rate (20 pilot trains), constant-rate read;
  schedule-locked trains (sched_train, no lock) read through lambda_LOO.
c*_sched = max of the three 99th percentiles. Two independent calibrations: seed bases 20261028 (set 0), 20261029 (set 1).
Validation, base 20261030: 2,000 each of Poisson, gamma(4) and lambda_LOO schedule trains.
Pass: every validation row <= 1.5% with Wilson 99% upper <= 0.02 under BOTH calibrations' thresholds. The threshold
used downstream (G4) is the larger of the two. Stationary battery unchanged (c* from G2.lock.fresh). Arm (i) is not read.
Witness: legacy padic_amplitude_v4 on a constant-rate schedule train vs 5 uniform surrogates fires (some prime z > 2).
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import contrast  # noqa: E402

GATE = C.x2_gate("G2.lock.D22")
SESSION = "session_754312389"
BASES = {0: 20261041, 1: 20261042, "val": 20261043}
Q = 0.995
FMAX = 2.0
N_CAL, N_VAL, CH = 2000 * C.SIZE, 4000 * C.SIZE, 25
KINDS = ("poisson", "gamma4", "loo")


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


@lru_cache(maxsize=4)
def ctx(which):
    sc = Ng.schedule(SESSION)
    lines = Ng.named_lines_d20(sc, FMAX)
    rates = [Ng.sched_train(sc, C.rng(GATE + ".pilot", C.PILOT_OFFSET + i, base=BASES[which]))[0].size / (sc["t1"] - sc["t0"])
             for i in range(20)]
    return sc, lines, float(np.mean(rates))


def task(args):
    which, kind, c = args
    C.cap_memory(4.0)
    p = C.RESULTS / GATE / "chunks" / f"{which}_{kind}" / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    sc, lines, rate = ctx(which)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + f".{kind}", r, base=BASES[which])
        if kind == "loo":
            t, _ = Ng.sched_train(sc, g)
            cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=FMAX, rate=Ng.lam_loo_grid(sc, t, FMAX),
                                           protocol_lines=lines)
        else:
            n = int(round(rate * (sc["t1"] - sc["t0"])))
            t = (Ng.poisson(n, g, rate=rate, t0=sc["t0"]) if kind == "poisson"
                 else Ng.gamma_renewal(n, g, 4, rate=rate, t0=sc["t0"]))
            cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=FMAX, protocol_lines=lines)
        rows.append([cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf, cp["n_testable"]])
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def load(which, kind, n):
    d = C.RESULTS / GATE / "chunks" / f"{which}_{kind}"
    return np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(n // CH)])[:, 0]


def main():
    diag = json.loads((C.RESULTS / "D21.diag" / "result.json").read_text())
    pw = json.loads((C.RESULTS / "D22.power" / "result.json").read_text())
    if not (diag.get("adopt_D21") and pw.get("outcome") == "PASS"):
        raise RuntimeError("D22 needs the D21 diagnostic's adoption and a passing D22 power check")
    g2 = json.loads((C.RESULTS / "G2.lock.fresh" / "result.json").read_text())
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 4.5)))
    jobs = [(w, k, c) for w in (0, 1) for k in KINDS for c in range(N_CAL // CH)]
    jobs += [("val", k, c) for k in KINDS for c in range(N_VAL // CH)]
    print(len(jobs), "chunks on", workers, "workers", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "rule": "D22" + ("; D24 2x replicates" if C.X2 else ""), "session": SESSION, "quantile": Q,
           "n_cal": N_CAL, "n_val": N_VAL, "diag_branch": diag["branch"], "power_min": pw["D22"]["min"],
           "c_star": g2["c_star"], "calibrations": {}, "validation": {}}
    ok = True
    for w in (0, 1):
        qq = {k: float(np.quantile(load(w, k, N_CAL), Q)) for k in KINDS}
        q99 = {k: float(np.quantile(load(w, k, N_CAL), 0.99)) for k in KINDS}
        cs = max(qq.values())
        out["calibrations"][w] = dict(base=BASES[w], q995=qq, c_star_sched=cs, q99_descriptive=q99,
                                      c_star_sched_at_q99=max(q99.values()))
        for k in KINDS:
            v = load("val", k, N_VAL)
            n_ex = int(np.sum(v > cs))
            hi = float(wilson_hi(n_ex, v.size))
            pas = n_ex / v.size <= 0.015 and hi <= 0.02
            out["validation"][f"{k}|cal{w}"] = dict(forbidden=n_ex, n=int(v.size), rate=n_ex / v.size, wilson99_hi=hi, passed=bool(pas))
            ok &= pas
    out["c_star_sched"] = max(out["calibrations"][w]["c_star_sched"] for w in (0, 1))
    out["c_star_sched_at_q99"] = max(out["calibrations"][w]["c_star_sched_at_q99"] for w in (0, 1))
    if C.X2:
        out.update(passed=bool(ok), outcome="PASS" if ok else "FAIL", witness="not re-run (size-independent)")
        print(out["outcome"], C.write_result(GATE, out), json.dumps(out)[:2500], flush=True)
        return
    import legacy
    tk = legacy.load("arithmetic_toolkit")
    sc, _, _ = ctx("val")
    t, _ = Ng.sched_train(sc, C.rng(GATE + ".witness", 0, base=BASES["val"]))
    real = tk.padic_amplitude_v4(t, q_max=200)["per_prime"]
    sur = [tk.padic_amplitude_v4(np.sort(C.rng(GATE + ".witness.sur", s, base=BASES["val"]).uniform(t[0], t[-1], t.size)),
                                 q_max=200)["per_prime"] for s in range(5)]
    z = {}
    for p_ in real:
        sv = np.array([s[p_]["normalised"] for s in sur], float)
        z[int(p_)] = float((real[p_]["normalised"] - sv.mean()) / max(sv.std(), 1e-6))
    legacy.audit()
    fires = any(v > 2 for v in z.values())
    out["witness"] = dict(legacy_padic_z_per_prime=z, fires=bool(fires))
    # spec section 7 [S] convergence (sealed size and 2x) is not run by this script; recorded as open, never as agreeing
    out.update(passed=bool(ok), witness_fails_as_required=bool(fires), convergence_agrees=None,
               convergence="NOT RUN: section 7 2x-size check open (gates/RESULTS.md, 2026-10-26 audit)",
               outcome="PASS" if ok and fires else ("FAIL" if not ok else ("VOID (witness did not fire; v2 reads a lock)"
                   if Ng.v2_witness_lock(t, sc, out["c_star_sched"]) else "PASS (witness did not fire)")))
    print(out["outcome"], C.write_result(GATE, out), json.dumps({k: v for k, v in out.items() if k != "witness"})[:2500], flush=True)


if __name__ == "__main__":
    main()

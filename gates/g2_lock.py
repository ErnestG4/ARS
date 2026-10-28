"""G2, locking half (ENGINE_V2_SPEC.md D15; physical mode, D14). Usage: g2_lock.py [n_workers]

Stationary battery (N = 2e4, rate 1, f_base = 1, f_max = 1, constant external rate): poisson, gamma2, gamma4
(dead time 0.1), hawkes0.5, hawkes0.8 (decay 5). Per negative 1,000 calibration + 2,000 validation replicates.
  c* = max over negatives of q99(max C_h | calibration). Forbidden on validation: max C_h > c*.
Schedule (session 732592105, real times; tuned rate; f_base = 1/median period, f_max = 2 Hz):
  c*_sched from Poisson and gamma(4) trains at the schedule's span and mean rate (the mean over 20 pilot schedule
  trains, pilot seeds 1e6..), read on the same f_base and f_max, statistic = max C_h over testable fractions farther
  than W_res from every named protocol line; 1,000 calibration + 2,000 validation each.
  Arms on 2,000 validation schedule trains: (i) constant external rate, (ii) Jarvis-Mitra with lambda_LOO.
Pass (each stationary negative, each schedule arm, each schedule calibrator): forbidden rate <= 0.015 with Wilson
99% upper bound <= 0.02.
Witness: legacy padic_amplitude_v4 on an arm-(i) schedule train, z per prime against 5 uniform surrogates
(the phase31b construction); reported as firing if some prime has z > 2.
"""
import functools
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
from engine import contrast, farey  # noqa: E402

# D18 fresh mode (`--fresh`): a new gate name, the fresh schedule instance and the fresh seed bases. The default path is
# unchanged (it produced the committed D15/D17 result).
FRESH = "--fresh" in sys.argv
# D20 mode (`--d20`; Will 2026-10-21): the arms that carry protocol lines (schedule calibrators, arm (ii)) re-run on
# the fresh instance with the timing-derived line list (Ng.named_lines_d20), seed bases FRESH_D20_*. The stationary
# battery declares no lines and is not re-run: c* is carried from G2.lock.fresh. Arm (i) runs as a diagnostic,
# reported only and never graded (D19: not a permitted readout for trial data).
D20 = "--d20" in sys.argv
# D25 mode (`--d25`; Will 2026-10-28): the stationary battery at q99.5 with 2,000 calibration and 4,000 validation per
# negative (D23 power 0.9998, gates/results/D25.power), fresh bases 20261045 / 20261046; witness: 20 planted-lock trains
# (20% lock at 1/3, von Mises kappa 4) must all exceed c*. `--d25 --x2`: N = 4e4, bases + 1000.
D25 = "--d25" in sys.argv
GATE = C.x2_gate("G2.lock.D25" if D25 else ("G2.lock.D20" if D20 else ("G2.lock.fresh" if FRESH else "G2.lock")))
SESSION = "session_754312389" if (FRESH or D20) else None
SUFFIX = "_D20" if D20 else "_D17"


def RNG(tag, *w, val):
    if D25:
        return C.rng(tag, *w, base=20261046 if val else 20261045)
    if D20:
        return C.rng(tag, *w, base=C.FRESH_D20_VAL if val else C.FRESH_D20_CAL)
    if FRESH:
        return C.rng(tag, *w, base=C.FRESH_VAL if val else C.FRESH_CAL)
    return C.rng(tag, *w, validation=val)


N_ST = 20_000 * C.SIZE                  # D24: --x2 doubles the stationary train length (stationary battery only)
N_CAL, N_VAL, CH = (2000, 4000, 25) if D25 else (1000, 2000, 25)
PILOT = 20


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def forbidden_max(cp, f_base, lines, W):
    vals = [r["C_h"] for r in cp["rows"]
            if lines.size == 0 or np.min(np.abs(lines - float(Fraction(r["frac"])) * f_base)) > W]
    return max(vals) if vals else -np.inf


def line_max(cp, f_base, lines, W):
    vals = [r["C_h"] for r in cp["rows"] if lines.size and np.min(np.abs(lines - float(Fraction(r["frac"])) * f_base)) <= W]
    return max(vals) if vals else np.nan


@functools.lru_cache(maxsize=1)
def sched_ctx():
    sc = Ng.schedule(SESSION)
    lines = Ng.named_lines_d20(sc, 2.0) if D20 else Ng.named_lines(sc, 2.0)
    rates = [Ng.sched_train(sc, RNG(GATE + ".sched", C.PILOT_OFFSET + i, val=False))[0].size / (sc["t1"] - sc["t0"])
             for i in range(PILOT)]
    return sc, lines, float(np.mean(rates))


def task(args):
    kind, name, which, c = args
    C.cap_memory(3.0)
    tag = f"{kind}_{name}_{which}" + (SUFFIX if kind != "st" else "")
    p = C.RESULTS / GATE / "chunks" / tag / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    val = which == "val"
    rows = []
    if kind == "st":
        for r in range(c * CH, (c + 1) * CH):
            t = Ng.STATIONARY[name](N_ST, RNG(GATE + "." + name, r, val=val))
            cp = contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)
            rows.append([cp["max_Ch"], float(cp["argmax_all_harmonics_positive"])])
    else:
        sc, lines, rate = sched_ctx()
        span = sc["t1"] - sc["t0"]
        for r in range(c * CH, (c + 1) * CH):
            g = RNG(GATE + f".{kind}.{name}", r, val=val)
            if kind == "schedcal":
                n = int(round(rate * span))
                t = (Ng.poisson(n, g, rate=rate, t0=sc["t0"]) if name == "poisson"
                     else Ng.gamma_renewal(n, g, 4, rate=rate, t0=sc["t0"]))
                cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0, protocol_lines=lines)
            else:
                t, _ = Ng.sched_train(sc, g)
                rate_arg = None if name == "const" else Ng.lam_loo_grid(sc, t, 2.0)
                cp = contrast.contrast_profile(t, "physical", f_base=sc["f_base"], f_max=2.0, rate=rate_arg,
                                               protocol_lines=lines)
            W = farey.resolution_width(t[-1] - t[0], 5)
            row = [forbidden_max(cp, sc["f_base"], lines, W), line_max(cp, sc["f_base"], lines, W)]
            if D20:
                row += [cp["n_points"], cp["n_testable"], cp["excluded_by_protocol_lines"]]
            rows.append(row)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def load(kind, name, which, n):
    d = C.RESULTS / GATE / "chunks" / (f"{kind}_{name}_{which}" + (SUFFIX if kind != "st" else ""))
    return np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(n // CH)])


def main():
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 3.5)))
    if D25:
        return main_d25(workers)
    if D20:
        return main_d20(workers)
    if C.X2:
        return main_x2(workers)
    jobs = []
    for name in Ng.STATIONARY:
        jobs += [("st", name, "cal", c) for c in range(N_CAL // CH)] + [("st", name, "val", c) for c in range(N_VAL // CH)]
    for name in ("poisson", "gamma4"):
        jobs += [("schedcal", name, "cal", c) for c in range(N_CAL // CH)] + [("schedcal", name, "val", c) for c in range(N_VAL // CH)]
    for arm in ("const", "loo"):
        jobs += [("sched", arm, "val", c) for c in range(N_VAL // CH)]
    print(f"{len(jobs)} chunks on {workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "rule": "D15 stationary; D17 schedule" + ("; D18 fresh seeds and instance" if FRESH else ""),
           "session": SESSION or "session_732592105", "stationary": {}, "schedule": {}}
    q99 = {n: float(np.quantile(load("st", n, "cal", N_CAL)[:, 0], 0.99)) for n in Ng.STATIONARY}
    cstar = max(q99.values())
    ok = True
    for n in Ng.STATIONARY:
        v = load("st", n, "val", N_VAL)[:, 0]
        k = int(np.sum(v > cstar))
        hi = float(wilson_hi(k, v.size))
        pas = k / v.size <= 0.015 and hi <= 0.02
        out["stationary"][n] = dict(q99_cal=q99[n], forbidden=k, n=int(v.size), rate=k / v.size, wilson99_hi=hi, passed=bool(pas))
        ok &= pas
    out["c_star"] = cstar
    q99s = {n: float(np.quantile(load("schedcal", n, "cal", N_CAL)[:, 0], 0.99)) for n in ("poisson", "gamma4")}
    cs = max(q99s.values())
    out["c_star_sched"] = cs
    for n in ("poisson", "gamma4"):
        v = load("schedcal", n, "val", N_VAL)[:, 0]
        k = int(np.sum(v > cs))
        hi = float(wilson_hi(k, v.size))
        pas = k / v.size <= 0.015 and hi <= 0.02
        out["schedule"][f"calibrator_{n}"] = dict(q99_cal=q99s[n], forbidden=k, n=int(v.size), wilson99_hi=hi, passed=bool(pas))
        ok &= pas
    for arm in ("const", "loo"):
        A = load("sched", arm, "val", N_VAL)
        k = int(np.sum(A[:, 0] > cs))
        hi = float(wilson_hi(k, A.shape[0]))
        pas = k / A.shape[0] <= 0.015 and hi <= 0.02
        out["schedule"][f"arm_{arm}"] = dict(forbidden=k, n=int(A.shape[0]), wilson99_hi=hi, passed=bool(pas),
                                             named_line_Ch_median=float(np.nanmedian(A[:, 1])),
                                             named_line_Ch_q90=float(np.nanquantile(A[:, 1], 0.9)))
        ok &= pas
    # witness: legacy p-adic v4 on one arm-(i) schedule train vs 5 uniform surrogates (phase31b construction)
    import legacy
    tk = legacy.load("arithmetic_toolkit")
    sc, _, _ = sched_ctx()
    t, _ = Ng.sched_train(sc, RNG(GATE + ".witness", 0, val=False))
    real = tk.padic_amplitude_v4(t, q_max=200)["per_prime"]
    sur = [tk.padic_amplitude_v4(np.sort(RNG(GATE + ".witness.sur", s, val=False).uniform(t[0], t[-1], t.size)), q_max=200)["per_prime"]
           for s in range(5)]
    z = {}
    for p_ in real:
        sv = np.array([s[p_]["normalised"] for s in sur], float)
        z[int(p_)] = float((real[p_]["normalised"] - sv.mean()) / max(sv.std(), 1e-6))
    fires = any(v > 2 for v in z.values())
    out["witness"] = dict(legacy_padic_z_per_prime=z, fires=bool(fires))
    out.update(passed=bool(ok), witness_fails_as_required=bool(fires), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok and fires else ("FAIL" if not ok else ("VOID (witness did not fire; v2 reads a lock)"
                   if Ng.v2_witness_lock(t, sc, cs) else "PASS (witness did not fire)")))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), json.dumps({k: v for k, v in out.items() if k != "witness"})[:1500],
          flush=True)


def witness():
    """Legacy p-adic v4 on one constant-rate schedule train vs 5 uniform surrogates (the phase31b construction)."""
    import legacy
    tk = legacy.load("arithmetic_toolkit")
    sc, _, _ = sched_ctx()
    t, _ = Ng.sched_train(sc, RNG(GATE + ".witness", 0, val=False))
    real = tk.padic_amplitude_v4(t, q_max=200)["per_prime"]
    sur = [tk.padic_amplitude_v4(np.sort(RNG(GATE + ".witness.sur", s, val=False).uniform(t[0], t[-1], t.size)), q_max=200)["per_prime"]
           for s in range(5)]
    z = {}
    for p_ in real:
        sv = np.array([s[p_]["normalised"] for s in sur], float)
        z[int(p_)] = float((real[p_]["normalised"] - sv.mean()) / max(sv.std(), 1e-6))
    legacy.audit()
    return z, t, sc


def main_d20(workers):
    g2 = json.loads((C.RESULTS / "G2.lock.fresh" / "result.json").read_text())
    if "D18" not in g2.get("rule", "") or g2.get("session") != SESSION:
        raise RuntimeError("G2.lock.fresh (D18, fresh instance) result missing")
    jobs = []
    for name in ("poisson", "gamma4"):
        jobs += [("schedcal", name, "cal", c) for c in range(N_CAL // CH)] + [("schedcal", name, "val", c) for c in range(N_VAL // CH)]
    for arm in ("loo", "const"):
        jobs += [("sched", arm, "val", c) for c in range(N_VAL // CH)]
    print(f"{len(jobs)} chunks on {workers} workers", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    sc, lines, _ = sched_ctx()
    full = Ng.named_lines_d20(sc, 2.0, full=True)
    fb = sc["f_base"]
    out = {"gate": GATE, "rule": "D20 protocol lines (schedule calibrators, arm (ii)); D19 arm (i) diagnostic only",
           "session": SESSION, "c_star": g2["c_star"], "c_star_source": "G2.lock.fresh (stationary battery, not re-run)",
           "lines": dict(n_named=int(lines.size), n_timing=len(full["timing_lines"]), n_declared=len(full["declared"]),
                         threshold=full["threshold"], W=full["W"], timing_lines=full["timing_lines"],
                         covers_9_2=bool(np.min(np.abs(lines - 4.5 * fb)) <= full["W"]),
                         covers_11_2=bool(np.min(np.abs(lines - 5.5 * fb)) <= full["W"])),
           "schedule": {}}
    q99s = {n: float(np.quantile(load("schedcal", n, "cal", N_CAL)[:, 0], 0.99)) for n in ("poisson", "gamma4")}
    cs = max(q99s.values())
    out["c_star_sched"] = cs
    ok = True
    for n in ("poisson", "gamma4"):
        v = load("schedcal", n, "val", N_VAL)
        k = int(np.sum(v[:, 0] > cs))
        hi = float(wilson_hi(k, v.shape[0]))
        pas = k / v.shape[0] <= 0.015 and hi <= 0.02
        out["schedule"][f"calibrator_{n}"] = dict(q99_cal=q99s[n], forbidden=k, n=int(v.shape[0]), wilson99_hi=hi,
                                                  passed=bool(pas), testable_fraction_median=float(np.median(v[:, 3] / v[:, 2])))
        ok &= pas
    for arm in ("loo", "const"):
        A = load("sched", arm, "val", N_VAL)
        k = int(np.sum(A[:, 0] > cs))
        hi = float(wilson_hi(k, A.shape[0]))
        pas = k / A.shape[0] <= 0.015 and hi <= 0.02
        row = dict(forbidden=k, n=int(A.shape[0]), wilson99_hi=hi, meets_rate=bool(pas),
                   testable_fraction_median=float(np.median(A[:, 3] / A[:, 2])),
                   excluded_by_lines_median=float(np.median(A[:, 4])))
        if arm == "loo":
            row["passed"] = bool(pas)
            ok &= pas
        else:
            row["graded"] = False
            row["note"] = "D19: arm (i) is not a permitted readout for trial data; diagnostic for the D20 line list only"
        out["schedule"][f"arm_{arm}"] = row
    z, t, sc = witness()
    fires = any(v > 2 for v in z.values())
    out["witness"] = dict(legacy_padic_z_per_prime=z, fires=bool(fires))
    out.update(passed=bool(ok), witness_fails_as_required=bool(fires), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok and fires else ("FAIL" if not ok else ("VOID (witness did not fire; v2 reads a lock)"
                   if Ng.v2_witness_lock(t, sc, cs) else "PASS (witness did not fire)")))
    print(out["outcome"], C.write_result(GATE, out), json.dumps({k: v for k, v in out.items() if k != "witness"})[:2000],
          flush=True)


def main_d25(workers):
    pw = json.loads((C.RESULTS / "D25.power" / "result.json").read_text())
    if pw.get("outcome") != "PASS":
        raise RuntimeError("D25 needs a passing D25 power check (D23)")
    jobs = []
    for name in Ng.STATIONARY:
        jobs += [("st", name, "cal", c) for c in range(N_CAL // CH)] + [("st", name, "val", c) for c in range(N_VAL // CH)]
    print(f"{len(jobs)} chunks on {workers} workers (D25, N = {N_ST})", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "rule": "D25" + ("; D24 2x" if C.X2 else ""), "N": N_ST, "n_cal": N_CAL, "n_val": N_VAL,
           "quantile": 0.995, "power_min": pw["D25"]["min"], "stationary": {}}
    cal = {n: load("st", n, "cal", N_CAL)[:, 0] for n in Ng.STATIONARY}
    q995 = {n: float(np.quantile(v, 0.995)) for n, v in cal.items()}
    q99 = {n: float(np.quantile(v, 0.99)) for n, v in cal.items()}
    cstar = max(q995.values())
    ok = True
    for n in Ng.STATIONARY:
        v = load("st", n, "val", N_VAL)[:, 0]
        k = int(np.sum(v > cstar))
        hi = float(wilson_hi(k, v.size))
        pas = k / v.size <= 0.015 and hi <= 0.02
        out["stationary"][n] = dict(q995_cal=q995[n], q99_cal=q99[n], forbidden=k, n=int(v.size), rate=k / v.size,
                                    wilson99_hi=hi, passed=bool(pas))
        ok &= pas
    wit = []
    for r in range(20):
        g = RNG(GATE + ".witness", r, val=True)
        t = Ng.plant(Ng.STATIONARY["poisson"](N_ST, g), g, 0.2, 1 / 3, 4.0)
        wit.append(float(contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)["max_Ch"]))
    fires = all(w > cstar for w in wit)
    out.update(c_star=cstar, c_star_at_q99=max(q99.values()),
               witness=dict(construction="20 planted-lock trains (20% at 1/3, kappa 4) must all exceed c*",
                            max_Ch=wit, all_exceed=bool(fires)),
               passed=bool(ok), witness_fails_as_required=bool(fires),
               convergence_agrees=None, convergence="decided by gates/convergence.py (D24)",
               outcome="PASS" if ok and fires else ("FAIL" if not ok else "VOID (witness did not fire)"))
    print(out["outcome"], C.write_result(GATE, out), json.dumps({k: v for k, v in out.items() if k != "witness"})[:1500],
          flush=True)


def main_x2(workers):
    """D24: the stationary battery at 2x train length (N = 4e4), fresh seeds (bases shifted by C.X2_SEED_SHIFT), same
    replicate counts and pass rule as D15. The schedule half's 2x is 2x replicates under D22 (g2_lock_d22.py --x2).
    The legacy witness reads a fixed schedule train, independent of the battery's size, and is not re-run."""
    if not FRESH:
        raise RuntimeError("the 2x run is of the fresh (D18) battery: use --fresh --x2")
    jobs = []
    for name in Ng.STATIONARY:
        jobs += [("st", name, "cal", c) for c in range(N_CAL // CH)] + [("st", name, "val", c) for c in range(N_VAL // CH)]
    print(f"{len(jobs)} chunks on {workers} workers (2x, N = {N_ST})", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, jobs, chunksize=1)):
            if i % 50 == 0:
                print("chunks done", i, flush=True)
    out = {"gate": GATE, "rule": "D15 stationary battery; D24 2x", "N": N_ST, "stationary": {}}
    q99 = {n: float(np.quantile(load("st", n, "cal", N_CAL)[:, 0], 0.99)) for n in Ng.STATIONARY}
    cstar = max(q99.values())
    ok = True
    for n in Ng.STATIONARY:
        v = load("st", n, "val", N_VAL)[:, 0]
        k = int(np.sum(v > cstar))
        hi = float(wilson_hi(k, v.size))
        pas = k / v.size <= 0.015 and hi <= 0.02
        out["stationary"][n] = dict(q99_cal=q99[n], forbidden=k, n=int(v.size), rate=k / v.size, wilson99_hi=hi, passed=bool(pas))
        ok &= pas
    out.update(c_star=cstar, passed=bool(ok), outcome="PASS" if ok else "FAIL", witness="not re-run (size-independent)")
    print(out["outcome"], C.write_result(GATE, out), json.dumps(out)[:1500], flush=True)


if __name__ == "__main__":
    main()

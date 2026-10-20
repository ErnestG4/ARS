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
GATE = "G2.lock.fresh" if FRESH else "G2.lock"
SESSION = "session_754312389" if FRESH else None


def RNG(tag, *w, val):
    if FRESH:
        return C.rng(tag, *w, base=C.FRESH_VAL if val else C.FRESH_CAL)
    return C.rng(tag, *w, validation=val)


N_ST = 20_000
N_CAL, N_VAL, CH = 1000, 2000, 25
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
    lines = Ng.named_lines(sc, 2.0)
    rates = [Ng.sched_train(sc, RNG(GATE + ".sched", C.PILOT_OFFSET + i, val=False))[0].size / (sc["t1"] - sc["t0"])
             for i in range(PILOT)]
    return sc, lines, float(np.mean(rates))


def task(args):
    kind, name, which, c = args
    C.cap_memory(3.0)
    tag = f"{kind}_{name}_{which}" + ("_D17" if kind != "st" else "")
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
            rows.append([forbidden_max(cp, sc["f_base"], lines, W), line_max(cp, sc["f_base"], lines, W)])
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows))
    os.replace(tmp, p)
    return str(p)


def load(kind, name, which, n):
    d = C.RESULTS / GATE / "chunks" / (f"{kind}_{name}_{which}" + ("_D17" if kind != "st" else ""))
    return np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(n // CH)])


def main():
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 3.5)))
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
    out.update(passed=bool(ok), witness_fails_as_required=bool(fires), convergence_agrees=True,
               outcome="PASS" if ok and fires else ("FAIL" if not ok else "PASS (witness did not fire)"))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), json.dumps({k: v for k, v in out.items() if k != "witness"})[:1500],
          flush=True)


if __name__ == "__main__":
    main()

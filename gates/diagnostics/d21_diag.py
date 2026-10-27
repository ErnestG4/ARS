"""D21 diagnostic (Will 2026-10-26): reported only, synthetic, its own seeds (base 20261027). Committed with its
reading rule (ENGINE_V2_SPEC D21) before it runs. Usage: d21_diag.py [workers] [--char-part]

Instance: session 754312389 (timing only), f_max = 2 Hz, D20 lines of the table read (the tiled table for k > 1).
Part A/B (k = 1): R_A schedule-locked negatives (sched_train, no planted lock), each read three ways:
  (ii) lambda_LOO (the gate's arm);
  (a)  oracle: the true generating rate, integrated in closed form (negatives.sched_rate_integral);
  (a') oracle sampled on lambda_LOO's own grid (reported only; separates grid from estimation).
  Stored per train: max C_h for (ii), (a), (a'); for (ii), whether the argmax fraction is near a line and the share
  of the train's testable fractions that are near. Near = some harmonic the fraction's C_h uses lies within 2 W of a
  D20 named line (D17 already excludes harmonics within W, so this is the first resolution ring outside the
  exclusion). The D20 list contains the k f_base and m TF harmonics, so "line or harmonic" is the list itself.
Part C (trial scaling): k = 1, 2, 4 copies of the table (negatives.tile_schedule: copy 0 real, copies 1.. with labels
  permuted across their slots, fixed seed): R_C arm (ii) trains for k = 2, 4
  (k = 1 uses Part A's arm (ii)), and R_C Poisson and R_C gamma(4) calibrator trains at each k (the tiled span, the
  mean rate of 20 pilot trains), read as the gate's calibrators.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import contrast, farey  # noqa: E402

GATE = "D21.diag"
BASE = 20261027
SESSION = "session_754312389"
FMAX = 2.0
R_A, R_C, CH = 2000, 1000, 25
KS = (1, 2, 4)
C_REF = 1.3513089743941760     # G2.lock.D20 c*_sched (banked); exceedance threshold for (b)
OUT = C.RESULTS / GATE


@lru_cache(maxsize=4)
def ctx(k):
    sc = Ng.tile_schedule(Ng.schedule(SESSION), k)
    lines = Ng.named_lines_d20(sc, FMAX)
    rates = [Ng.sched_train(sc, C.rng(GATE + f".pilot.k{k}", C.PILOT_OFFSET + i, base=BASE))[0].size / (sc["t1"] - sc["t0"])
             for i in range(20)]
    return sc, lines, float(np.mean(rates))


def near_flags(cp, f_base, lines, W):
    """Per testable fraction: near iff some harmonic its C_h uses (not within W of a line) lies within 2 W of one."""
    out = {}
    for fr in cp["testable"]:
        q = Fraction(fr)
        d = [np.min(np.abs(lines - float(q * n) * f_base)) for n in range(1, farey.n_harmonics(q, FMAX / f_base) + 1)]
        used = [x for x in d if x > W]
        out[fr] = bool(used and min(used) <= 2 * W)
    return out


def task(args):
    part, name, k, c = args
    C.cap_memory({1: 4.0, 2: 6.0, 4: 9.0}[k])            # measured peak RSS 4.8 GB for a 4x lambda_LOO read
    p = OUT / "chunks" / f"{part}_{name}_k{k}" / f"chunk_{c:04d}.npy"
    if p.exists():
        return str(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    sc, lines, rate = ctx(k)
    fb = sc["f_base"]
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + f".{part}.{name}.k{k}", r, base=BASE)
        if name in ("poisson", "gamma4"):
            span = sc["t1"] - sc["t0"]
            n = int(round(rate * span))
            t = (Ng.poisson(n, g, rate=rate, t0=sc["t0"]) if name == "poisson"
                 else Ng.gamma_renewal(n, g, 4, rate=rate, t0=sc["t0"]))
            cp = contrast.contrast_profile(t, "physical", f_base=fb, f_max=FMAX, protocol_lines=lines)
            rows.append([cp["max_Ch"]])
            continue
        t, pref = Ng.sched_train(sc, g)
        grid = Ng.lam_loo_grid(sc, t, FMAX)
        cp = contrast.contrast_profile(t, "physical", f_base=fb, f_max=FMAX, rate=grid, protocol_lines=lines)
        W = farey.resolution_width(t[-1] - t[0], 5)
        nf = near_flags(cp, fb, lines, W)
        row = [cp["max_Ch"], float(nf.get(cp["argmax"], False)), float(np.mean(list(nf.values()))) if nf else np.nan]
        if part == "A":
            ca = contrast.contrast_profile(t, "physical", f_base=fb, f_max=FMAX, rate=Ng.sched_rate_integral(sc, pref),
                                           protocol_lines=lines)
            cg = contrast.contrast_profile(t, "physical", f_base=fb, f_max=FMAX,
                                           rate=(grid[0], Ng.sched_rate(sc, pref, grid[0])), protocol_lines=lines)
            row += [ca["max_Ch"], cg["max_Ch"]]
        rows.append(row)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, np.array(rows, float))
    os.replace(tmp, p)
    return str(p)


def jobs():
    j = [("A", "loo", 1, c) for c in range(R_A // CH)]
    for k in KS:
        j += [("C", nm, k, c) for nm in ("poisson", "gamma4") for c in range(R_C // CH)]
        if k > 1:
            j += [("C", "loo", k, c) for c in range(R_C // CH)]
    return j


def load(part, name, k, n):
    d = OUT / "chunks" / f"{part}_{name}_k{k}"
    return np.concatenate([np.load(d / f"chunk_{c:04d}.npy") for c in range(n // CH)])


def boot(fn, *arrs, B=2000, word=0):
    g = np.random.default_rng([BASE, 99, word])
    n = arrs[0].shape[0]
    v = []
    for _ in range(B):
        i = g.integers(0, n, n)
        v.append(fn(*[a[i] for a in arrs]))
    return np.quantile(v, [0.025, 0.975]).tolist()


def q(x, p):
    return float(np.quantile(x, p))


def main():
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 4.5)))
    J = jobs()
    if "--only" in sys.argv:            # run a subset of chunk families: --only A_loo_k1,C_loo_k4 (memory passes)
        keep = sys.argv[sys.argv.index("--only") + 1].split(",")
        J = [x for x in J if f"{x[0]}_{x[1]}_k{x[2]}" in keep]
    if "--except" in sys.argv:
        drop = sys.argv[sys.argv.index("--except") + 1].split(",")
        J = [x for x in J if f"{x[0]}_{x[1]}_k{x[2]}" not in drop]
    print(len(J), "chunks on", workers, "workers", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i, _ in enumerate(ex.map(task, J, chunksize=1)):
            if i % 20 == 0:
                print("chunks done", i, flush=True)
    if "--only" in sys.argv or "--except" in sys.argv:
        return
    A = load("A", "loo", 1, R_A)
    ii, a, a2 = A[:, 0], A[:, 3], A[:, 4]
    out = {"gate": GATE, "seed_base": BASE, "calibrator_band": [1.30, 1.36], "c_ref": C_REF}
    out["A"] = dict(q99_ii=q(ii, .99), q99_oracle=q(a, .99), q99_oracle_on_loo_grid=q(a2, .99),
                    q99_oracle_ci=boot(lambda x: np.quantile(x, .99), a, word=1),
                    q99_ii_ci=boot(lambda x: np.quantile(x, .99), ii, word=2),
                    diff_ii_minus_oracle_ci=boot(lambda x, y: np.quantile(x, .99) - np.quantile(y, .99), ii, a, word=3),
                    exceed_ref=dict(ii=int(np.sum(ii > C_REF)), oracle=int(np.sum(a > C_REF)),
                                    oracle_on_loo_grid=int(np.sum(a2 > C_REF)), n=int(ii.size)))
    ex_ = ii > C_REF
    obs, exp_ = float(A[ex_, 1].sum()), float(np.nansum(A[ex_, 2]))
    out["B"] = dict(exceedances=int(ex_.sum()), observed_near=obs, expected_near=exp_,
                    ratio=(obs / exp_) if exp_ > 0 else None,
                    all_trains=dict(observed_near=float(A[:, 1].sum()), expected_near=float(np.nansum(A[:, 2]))))
    cal = {k: (load("C", "poisson", k, R_C)[:, 0], load("C", "gamma4", k, R_C)[:, 0]) for k in KS}
    loo = {1: ii, **{k: load("C", "loo", k, R_C)[:, 0] for k in KS if k > 1}}
    out["C"] = {}
    for k in KS:
        P, G = cal[k]
        out["C"][k] = dict(q95_ii=q(loo[k], .95), q99_ii=q(loo[k], .99), q95_cal=max(q(P, .95), q(G, .95)),
                           q99_cal=max(q(P, .99), q(G, .99)))
        out["C"][k].update(g95=out["C"][k]["q95_ii"] - out["C"][k]["q95_cal"], g99=out["C"][k]["q99_ii"] - out["C"][k]["q99_cal"])

    def g95(L, P, G):
        return np.quantile(L, .95) - max(np.quantile(P, .95), np.quantile(G, .95))
    gen = np.random.default_rng([BASE, 98])
    d14 = []
    for _ in range(2000):
        s = [x[gen.integers(0, x.size, x.size)] for x in (loo[1], *cal[1], loo[4], *cal[4])]
        d14.append(g95(*s[:3]) - g95(*s[3:]))
    out["C"]["g95_1_minus_4_ci"] = np.quantile(d14, [0.025, 0.975]).tolist()

    # committed reading (ENGINE_V2_SPEC D21)
    Aa = out["A"]
    lo_diff = Aa["diff_ii_minus_oracle_ci"][0]
    if lo_diff <= 0:
        branch = "INTRINSIC"
    elif not (Aa["q99_oracle_ci"][0] <= 1.36 and Aa["q99_oracle_ci"][1] >= 1.30):
        branch = "NO_BRANCH (oracle lighter than arm (ii) but outside the calibrator band)"
    elif out["B"]["ratio"] is None or exp_ < 1:
        branch = "INAPPLICABLE (location: expected near count < 1)"
    elif out["B"]["ratio"] > 2:
        branch = "LEAKAGE"
    else:
        c = out["C"]
        shrinks = (c["g95_1_minus_4_ci"][0] > 0 and c[4]["g99"] < c[1]["g99"] and c[2]["g95"] <= c[1]["g95"])
        branch = "ESTIMATION_VARIANCE" if shrinks else "NO_BRANCH (uniform, but the tail does not shrink with trials)"
    out["branch"] = branch
    out["adopt_D21"] = branch in ("INTRINSIC", "ESTIMATION_VARIANCE")
    print(json.dumps(out, indent=1, default=float)[:4000], flush=True)
    print(C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

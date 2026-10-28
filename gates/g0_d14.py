"""G0 rows added by D14 (ENGINE_V2_SPEC.md D14). Usage: g0_d14.py lock | zeta | fibonacci

lock      G0.lock-phys + G0.lock-unfolded-refused: a 20% lock at f0 = 1/3 (von Mises kappa = 4) on a rate-1
          Poisson background, N = 2e4. Physical mode with declared f_base = 1: argmax C_h = 1/3, all harmonics
          positive, C_h above the 0.99 quantile of max C_h over 1,000 pure-Poisson replicates at the same N.
          Red path: the 80% background alone is not detected. Unfolded mode on the same train must be refused
          by the rigidity criterion; a refusal that does not fire voids the row.
zeta      G0.zeta-rigidity: first 2,000 zeta zeros (mpmath), A3 completeness check, unfolded by
          N_smooth(T) = (T/2pi) log(T/2pi) - T/2pi + 7/8; passes the rigidity criterion at f_max = 1. S reported.
fibonacci G0.Fibonacci-rigidity: the Fibonacci chain (mean-spacing units) passes at f_max = 2; witness: the
          planted-lock train fails.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from engine import contrast, refs, rigidity, sf  # noqa: E402

N_LOCK = 20_000 * C.SIZE


def lock_train(r, with_lock=True, validation=False):
    g = C.rng("G0.lock", r, validation=validation)
    n, per = N_LOCK, 3.0
    base = np.sort(g.uniform(0, n, int(0.8 * n)))
    k = g.integers(0, int(n / per), int(0.2 * n))
    lock = k * per + g.vonmises(0, 4, k.size) / (2 * np.pi) * per
    t = np.sort(np.concatenate([base, lock])) if with_lock else base
    return t[np.concatenate([[True], np.diff(t) > 0])]


def poisson(r):
    return np.cumsum(C.rng("G0.lock.null", r).exponential(1.0, N_LOCK))


def row_lock():
    gate = "G0.lock"
    null = C.Checkpoint(gate, "null").run(1000 // 25, lambda c: np.array(
        [[contrast.contrast_profile(poisson(r), "physical", f_base=1.0, f_max=1.0)["max_Ch"]]
         for r in range(c * 25, (c + 1) * 25)]))[:, 0]
    q99 = float(np.quantile(null, 0.99))
    t = lock_train(0)
    pos = contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)
    detected = pos["argmax"] == "1/3" and pos["argmax_all_harmonics_positive"] and pos["max_Ch"] > q99
    bg = contrast.contrast_profile(lock_train(0, with_lock=False), "physical", f_base=1.0, f_max=1.0)
    red_ok = bg["max_Ch"] <= q99
    try:
        contrast.contrast_profile(t, "unfolded")
        refused, why = False, None
    except sf.EngineRefusal as e:
        refused, why = True, str(e)
    out = dict(null_q99=q99, null_n=int(null.size), positive=dict(argmax=pos["argmax"], max_Ch=pos["max_Ch"],
               harmonics_positive=pos["argmax_all_harmonics_positive"], Q_max=pos["Q_max"], n_testable=pos["n_testable"],
               detected=bool(detected)),
               red_path_background_only=dict(max_Ch=bg["max_Ch"], argmax=bg["argmax"], not_detected=bool(red_ok)),
               unfolded=dict(refused=refused, reason=why, rigidity=rigidity.rigidity(t, 1.0)))
    ok = bool(detected)
    return gate, out, ok, bool(red_ok and refused), None


def row_lock_family():
    """D27 (Will 2026-10-28; post hoc, labelled): G0.lock re-graded at FAMILY level (the D18 rule). The same trains
    (lock_train(0), seeds as G0.lock) and the same committed null (G0.lock's checkpointed 1,000 Poisson reads, reused).
    Detected iff some above-threshold family (lock_readout at the null q99) contains a member that is a multiple of 1/3.
    Red path: the background alone has no such family. The unfolded refusal is unchanged. The argmax is recorded:
    G0.lock found it at 1/3 at 1x and on the harmonic 2/3 at 2x (evidence that fundamental naming is unstable)."""
    from fractions import Fraction
    gate = "G0.lock.D27"
    null = C.Checkpoint("G0.lock", "null").run(1000 // 25, lambda c: np.array(
        [[contrast.contrast_profile(poisson(r), "physical", f_base=1.0, f_max=1.0)["max_Ch"]]
         for r in range(c * 25, (c + 1) * 25)]))[:, 0]
    q99 = float(np.quantile(null, 0.99))
    f0 = Fraction(1, 3)

    def family_hit(cp):
        lr = contrast.lock_readout(cp, q99)
        return any((Fraction(m) / f0).denominator == 1 for fam in lr["families"] for m in fam["members"]), lr
    t = lock_train(0)
    pos = contrast.contrast_profile(t, "physical", f_base=1.0, f_max=1.0)
    det, lr = family_hit(pos)
    bg = contrast.contrast_profile(lock_train(0, with_lock=False), "physical", f_base=1.0, f_max=1.0)
    bg_hit, lrb = family_hit(bg)
    try:
        contrast.contrast_profile(t, "unfolded")
        refused = False
    except sf.EngineRefusal:
        refused = True
    out = dict(rule="D27 family level (D18), post hoc", null_q99=q99, null_n=int(null.size),
               positive=dict(detected_family_level=bool(det), argmax=pos["argmax"], max_Ch=pos["max_Ch"],
                             families=lr["families"], fundamental_status=lr["fundamental_status"]),
               red_path_background_only=dict(f0_family=bool(bg_hit), families=lrb["families"], not_detected=bool(not bg_hit)),
               unfolded=dict(refused=refused))
    return gate, out, bool(det), bool((not bg_hit) and refused), None


def zeta_zeros(n):
    d = C.RESULTS / "G0.zeta-rigidity"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"zeta_zeros_{n}.npy"
    if not p.exists():
        import mpmath
        mpmath.mp.dps = 25
        z = np.array([float(mpmath.zetazero(k).imag) for k in range(1, n + 1)])
        np.save(p, z)
    z = np.load(p)
    return z, hashlib.sha256(p.read_bytes()).hexdigest()


def n_smooth(T):
    return T / (2 * np.pi) * np.log(T / (2 * np.pi)) - T / (2 * np.pi) + 7.0 / 8.0


def row_zeta():
    gate = "G0.zeta-rigidity"
    z, h = zeta_zeros(2000 * C.SIZE)
    k = np.arange(1, z.size + 1)
    resid = k - n_smooth(z)                               # = S(gamma_k+) on a complete list; mean 1/2
    win = np.array([resid[i:i + 50].mean() for i in range(0, z.size - 49)])
    complete = bool(np.all((win >= 0) & (win <= 1)))
    x = n_smooth(z)
    rig = rigidity.rigidity(x, 1.0)
    T = x[-1] - x[0]
    f = np.arange(0.1, 2.0, (6 / T) / 2)
    S = sf.structure_factor(x, f, K=5)
    bins = [(a, a + 0.1) for a in np.round(np.arange(0.1, 2.0, 0.1), 3)]
    out = dict(zeros_sha256=h, n=int(z.size), completeness_A3=dict(passed=complete, window_mean_range=[float(win.min()), float(win.max())]),
               rigidity=rig, S_binned_reported=[(a, float(S[(f >= a) & (f < b)].mean())) for a, b in bins])
    # D25 (Will 2026-10-28): planted-effect witness. 2% of the zeros deleted at random (seeded) from the same list;
    # it must fail BOTH the rigidity criterion and the A3 completeness check.
    gw = C.rng(gate + ".witness", z.size)
    keep = np.sort(gw.choice(z.size, z.size - int(round(0.02 * z.size)), replace=False))
    zw = z[keep]
    kw = np.arange(1, zw.size + 1)
    rw = kw - n_smooth(zw)
    winw = np.array([rw[i:i + 50].mean() for i in range(0, zw.size - 49)])
    complete_w = bool(np.all((winw >= 0) & (winw <= 1)))
    rig_w = rigidity.rigidity(n_smooth(zw), 1.0)
    w_fail = bool((not rig_w["passes"]) and (not complete_w))
    out["witness"] = dict(construction="2% of the zeros deleted at random (seeded); must fail rigidity AND completeness",
                          n_deleted=int(z.size - zw.size), rigidity=rig_w, completeness_passed=complete_w,
                          window_mean_range=[float(winw.min()), float(winw.max())], all_fail=w_fail)
    return gate, out, bool(rig["passes"] and complete), w_fail, None


def row_fibonacci():
    gate = "G0.Fibonacci-rigidity"
    rho = (refs.TAU + 2) / 5
    x = refs.fibonacci_points(10_000 * C.SIZE / rho) * rho
    rig = rigidity.rigidity(x, 2.0)
    w = rigidity.rigidity(lock_train(0), 2.0)
    out = dict(rigidity=rig, witness=dict(train="planted-lock Poisson", rigidity=w, all_fail=not w["passes"]))
    return gate, out, bool(rig["passes"]), bool(not w["passes"]), None


ROWS = {"lock": row_lock, "lock_family": row_lock_family, "zeta": row_zeta, "fibonacci": row_fibonacci}


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    gate, out, ok, wfail, conv = ROWS[sys.argv[1]]()
    # D24: conv None = not computed in this script (decided by gates/convergence.py from the .x2 run); wfail None = no
    # witness exists for this row. Neither is ever written as True.
    conv_ok = True if conv is None else conv
    wf_ok = True if wfail is None else wfail
    gate = C.x2_gate(gate)
    out.update(gate=gate, passed=bool(ok), witness_fails_as_required=None if wfail is None else bool(wfail),
               convergence_agrees=None if conv is None else bool(conv),
               convergence="decided by gates/convergence.py (D24)" if conv is None else "computed in-script",
               outcome=("PASS" if ok and wf_ok and conv_ok else "VOID" if not (wf_ok and conv_ok) else "FAIL")
               + (" (no witness)" if wfail is None else ""))
    C.audit_imports()
    print(gate, out["outcome"], C.write_result(gate, out), flush=True)
    print(json.dumps({k: v for k, v in out.items() if k not in ("S_binned_reported",)}, default=float)[:1500])


if __name__ == "__main__":
    main()

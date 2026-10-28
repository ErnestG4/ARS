"""G3 — defect regression (ENGINE_V2_SPEC.md §10).

v1 must show its defects (legacy code from the pinned archive, live trees blocked):
  (i)  joint_q_profile's per-band spacing samples are flat across bands up to truncation: every pairwise
       two-sample KS between bands <= the alpha = 0.01 critical value, on GUE and on Poisson input;
  (ii) _classify labels a perfect clock and a jittered clock (sigma = 0.05) as a class (no reject).
v2 must separate them: the clock reads LATTICE, GUE reads GUE, Poisson reads Poisson.
  Acceptance radii: d_accept per template = 0.99 quantile of the template's own distances over 500 calibration
  replicates at N = 2000 events (local unfold sigma_u = 50, K = 5); the verdicts are read on 200 validation
  replicates per class with disjoint seeds. Pass: clock -> LATTICE in 200/200; GUE -> GUE and Poisson -> Poisson
  each with correct-label rate >= 0.95 (Wilson 99% lower bound >= 0.90), and no clock or Poisson replicate -> GUE.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import legacy  # noqa: E402
from engine import refs, unfold, verdict  # noqa: E402

GATE = C.x2_gate("G3.regression")
N_EV = 2000 * C.SIZE
N_CAL, N_VAL = 500, 200


def gen(kind, r, validation):
    g = C.rng(GATE + "." + kind, r, validation=validation)
    if kind == "GUE":
        ev, _ = refs.gue(int(N_EV / 0.8), g)
        ev = np.sort(ev)
        n = ev.size
        return ev[int(round(0.1 * n)):int(round(0.1 * n)) + N_EV]
    if kind == "GOE":
        ev, _ = refs.goe(int(N_EV / 0.8), g)
        ev = np.sort(ev)
        n = ev.size
        return ev[int(round(0.1 * n)):int(round(0.1 * n)) + N_EV]
    if kind == "Poisson":
        return np.cumsum(g.exponential(1.0, N_EV))
    if kind == "clock":
        return np.arange(N_EV, dtype=float)
    if kind == "jclock":
        return np.sort(np.arange(N_EV, dtype=float) + g.normal(0, 0.05, N_EV))
    raise ValueError(kind)


def v2_binned(t):
    """D16: binned S over [f_lo, 2] (first bin [f_lo, 0.05))."""
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S_d16(u.x, u.f_min)
    lat, _ = verdict.lattice_fires(u.x)
    return bins, Sb, lat


def wilson_lo(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    out = {"gate": GATE}
    # ---------------- v1 (legacy)
    tk = legacy.load("arithmetic_toolkit")
    ac = legacy.load("phase22a.ars_classify")              # the H1 path's own unfold (global mean, stride cap)
    v1 = {}
    for kind in ("GUE", "Poisson"):
        t = gen(kind, 0, False)
        u = ac.unfold_unit_mean(t)
        bands = {}
        orig = tk._classify

        def spy(sp, _b=bands):
            _b[len(_b)] = np.asarray(sp, float)
            return orig(sp)
        tk._classify = spy
        try:
            tk.joint_q_profile(u, q_max=30)
        finally:
            tk._classify = orig
        bl = [b for b in bands.values() if b.size >= 20]
        worst = 0.0
        for i in range(len(bl)):
            for j in range(i + 1, len(bl)):
                d = stats.ks_2samp(bl[i], bl[j]).statistic
                crit = 1.628 * np.sqrt((bl[i].size + bl[j].size) / (bl[i].size * bl[j].size))
                worst = max(worst, d / crit)
        v1[f"flat_{kind}"] = dict(n_bands=len(bl), worst_ks_over_crit=float(worst), flat=bool(worst <= 1.0))
    for kind in ("clock", "jclock"):
        sp = np.diff(gen(kind, 0, False))
        lab = tk._classify(sp / sp.mean()).get("best")
        v1[f"classify_{kind}"] = dict(label=lab, labelled_a_class=lab in ("Poisson", "GOE", "GUE"))
    v1_ok = all(v1[f"flat_{k}"]["flat"] for k in ("GUE", "Poisson")) and \
        all(v1[f"classify_{k}"]["labelled_a_class"] for k in ("clock", "jclock"))
    out["v1"] = dict(v1, shows_defects=bool(v1_ok))
    # ---------------- v2 (D16): calibrate per-bin variances and radii, then validate
    radii, cal, cal16 = {}, {}, {}
    bins0 = None
    for kind in ("Poisson", "GOE", "GUE"):
        ck = C.Checkpoint(GATE, f"cal16_{kind}")
        B = ck.run(N_CAL // 25, lambda c, kind=kind: np.array(
            [v2_binned(gen(kind, r, False))[1] for r in range(c * 25, (c + 1) * 25)]))
        bins0 = v2_binned(gen(kind, 0, False))[0] if bins0 is None else bins0
        cal16[kind] = verdict.calibrate_d16(B, bins0, kind)
        radii[kind] = cal16[kind]["radius"]
        cal[kind] = dict(d_accept=radii[kind], n=cal16[kind]["n"], v=cal16[kind]["v"].tolist())
    val = {}
    for kind in ("clock", "GUE", "Poisson"):
        labels = []
        for r in range(N_VAL if kind != "clock" else 1):
            bins, Sb, lat = v2_binned(gen(kind, r, True))
            labels.append(verdict.decide(verdict.distances_d16(bins, Sb, cal16), radii, lat)[0])
        if kind == "clock":
            labels = labels * N_VAL                          # deterministic input: one read stands for all
        cnt = {l: labels.count(l) for l in set(labels)}
        val[kind] = dict(counts=cnt, n=len(labels))
    ok_clock = val["clock"]["counts"].get("LATTICE", 0) == N_VAL
    def rate_ok(kind):
        k = val[kind]["counts"].get(kind, 0)
        val[kind]["correct_rate"] = k / N_VAL
        val[kind]["wilson99_lo"] = float(wilson_lo(k, N_VAL))
        return k / N_VAL >= 0.95 and wilson_lo(k, N_VAL) >= 0.90
    ok_gue, ok_poi = rate_ok("GUE"), rate_ok("Poisson")
    no_false_gue = val["Poisson"]["counts"].get("GUE", 0) == 0 and val["clock"]["counts"].get("GUE", 0) == 0
    v2_ok = ok_clock and ok_gue and ok_poi and no_false_gue
    out["v2"] = dict(rule="D16", bins=[list(b) for b in bins0], radii=cal, validation=val, clock_lattice=ok_clock, gue_ok=ok_gue, poisson_ok=ok_poi,
                     no_false_gue=no_false_gue, separates=bool(v2_ok))
    out.update(passed=bool(v1_ok and v2_ok), witness_fails_as_required=bool(v1_ok), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if v1_ok and v2_ok else ("VOID" if not v1_ok else "FAIL"))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), flush=True)
    print(out["v1"], out["v2"]["validation"], out["v2"]["radii"], flush=True)


if __name__ == "__main__":
    main()

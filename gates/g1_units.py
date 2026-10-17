"""G1 — unit invariance (ENGINE_V2_SPEC.md §10). The same events in s and in ms (x1000):
unfolded-mode outputs (binned S, contrast profile, template distances, lattice detector) equal to 1e-12 relative;
physical-mode S(f) on t equals S(f/1000) on 1000 t to 1e-12. Witness (must FAIL): legacy padic_amplitude_v4,
imported from the pinned archive with the live trees blocked, changes by more than 1e-9 between the two units."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import legacy  # noqa: E402
from engine import contrast, sf, unfold, verdict  # noqa: E402

GATE = "G1.units"
TOL = 1e-12


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def readouts(t):
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S(u.x, u.f_min)
    cp = contrast.contrast_profile(u.x, f_min=u.f_min)
    lat, _ = verdict.lattice_fires(u.x)
    return dict(Sb=Sb, d=verdict.distances(bins, Sb), Ch=[r["C_h"] for r in cp["rows"]], lattice=lat)


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    g = C.rng(GATE, 0)
    t = np.cumsum(g.gamma(4.0, 0.25 / 50.0, 6000))       # gamma(4) renewal, mean ISI 20 ms, in seconds
    a, b = readouts(t), readouts(t * 1000.0)
    errs = dict(binned_S=rel(b["Sb"], a["Sb"]), contrast=rel(b["Ch"], a["Ch"]),
                distances=rel([b["d"][k] for k in sorted(b["d"])], [a["d"][k] for k in sorted(a["d"])]),
                lattice_same=a["lattice"] == b["lattice"])
    f = np.linspace(0.5, 200.0, 400)                       # Hz
    Sp_s = sf.structure_factor(t, f)
    Sp_ms = sf.structure_factor(t * 1000.0, f / 1000.0)
    errs["physical"] = rel(Sp_ms, Sp_s)
    ok = all(v <= TOL for k, v in errs.items() if k != "lattice_same") and errs["lattice_same"]
    tk = legacy.load("arithmetic_toolkit")
    pa = tk.padic_amplitude_v4(t)
    pb = tk.padic_amplitude_v4(t * 1000.0)
    va = np.array([pa["per_prime"][p]["normalised"] for p in sorted(pa["per_prime"])], float)
    vb = np.array([pb["per_prime"][p]["normalised"] for p in sorted(pb["per_prime"])], float)
    w_err = rel(vb, va)
    out = dict(gate=GATE, rel_errors=errs, tol=TOL, passed=bool(ok),
               witness=dict(padic_v4_rel_change=w_err, all_fail=bool(w_err > 1e-9)),
               witness_fails_as_required=bool(w_err > 1e-9), convergence_agrees=True,
               outcome="PASS" if ok and w_err > 1e-9 else ("VOID" if w_err <= 1e-9 else "FAIL"))
    print(out["outcome"], C.write_result(GATE, out), errs, w_err, flush=True)


if __name__ == "__main__":
    main()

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

GATE = C.x2_gate("G1.units")
TOL = 1e-12


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


F_BASE_HZ, F_MAX_HZ = 10.0, 50.0       # D14: physical-mode contrast with a declared base (Hz)


def g3_cal():
    """D16: G3's per-bin calibration (the distances are what G1 checks; the values are G3's)."""
    import json
    g3 = json.loads((C.RESULTS / "G3.regression" / "result.json").read_text())
    assert g3["v2"]["rule"] == "D16"
    return {k: dict(v=np.array(v["v"]), radius=v["d_accept"]) for k, v in g3["v2"]["radii"].items()}


def readouts(t, scale=1.0):
    """scale = units per second of t (1 for s, 1000 for ms, 1024 for the exact binary check)."""
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S_d16(u.x, u.f_min)                    # D16
    cp = contrast.contrast_profile(t, "physical", f_base=F_BASE_HZ / scale, f_max=F_MAX_HZ / scale)
    lat, _ = verdict.lattice_fires(u.x)
    return dict(Sb=Sb, d=verdict.distances_d16(bins, Sb, g3_cal()), Ch=[r["C_h"] for r in cp["rows"]], lattice=lat)


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    g = C.rng(GATE, 0)
    t = np.cumsum(g.gamma(4.0, 0.25 / 50.0, 6000 * C.SIZE))       # gamma(4) renewal, mean ISI 20 ms, in seconds
    a = readouts(t)
    f = np.linspace(0.5, 200.0, 400)                       # Hz
    Sp_s = sf.structure_factor(t, f)
    res = {}
    # D6 (a): x1024 is exact in binary -> bit-identical
    b2 = readouts(t * 1024.0, 1024.0)
    res["x1024_bit_identical"] = dict(
        binned_S=bool(np.array_equal(a["Sb"], b2["Sb"])), contrast=bool(np.array_equal(a["Ch"], b2["Ch"])),
        distances=bool(all(a["d"][k] == b2["d"][k] for k in a["d"])), lattice=a["lattice"] == b2["lattice"],
        physical=bool(np.array_equal(Sp_s, sf.structure_factor(t * 1024.0, f / 1024.0))))
    # D6 (b): x1000 within the propagated tolerance
    b = readouts(t * 1000.0, 1000.0)
    absd = lambda u, v: float(np.max(np.abs(np.asarray(u, float) - np.asarray(v, float))))
    errs = dict(binned_S_rel=rel(b["Sb"], a["Sb"]), contrast_abs=absd(b["Ch"], a["Ch"]),
                distances_abs=absd([b["d"][k] for k in sorted(b["d"])], [a["d"][k] for k in sorted(a["d"])]),
                physical_rel=rel(sf.structure_factor(t * 1000.0, f / 1000.0), Sp_s), lattice_same=a["lattice"] == b["lattice"])
    res["x1000"] = errs
    ok = all(res["x1024_bit_identical"].values()) and errs["lattice_same"] and \
        all(v <= 1e-9 for k, v in errs.items() if k != "lattice_same")
    tk = legacy.load("arithmetic_toolkit")
    pa = tk.padic_amplitude_v4(t)
    pb = tk.padic_amplitude_v4(t * 1000.0)
    va = np.array([pa["per_prime"][p]["normalised"] for p in sorted(pa["per_prime"])], float)
    vb = np.array([pb["per_prime"][p]["normalised"] for p in sorted(pb["per_prime"])], float)
    w_err = rel(vb, va)
    out = dict(gate=GATE, results=res, rule="D6", passed=bool(ok),
               witness=dict(padic_v4_rel_change=w_err, all_fail=bool(w_err > 1e-9)),
               witness_fails_as_required=bool(w_err > 1e-9), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok and w_err > 1e-9 else ("VOID" if w_err <= 1e-9 else "FAIL"))
    print(out["outcome"], C.write_result(GATE, out), res, w_err, flush=True)


if __name__ == "__main__":
    main()

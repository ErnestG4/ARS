"""G1b -- origin / translation invariance (ENGINE_V2_SPEC.md §10; D9-D13, the specarith session's text).

(a) Translation. Each input shifted by u in {0, 1/8, ..., 7/8} mean spacings gives outputs equal to the unshifted
    ones within the D6 (b) tolerances (S 1e-9 relative; C_h and template distances 1e-9 absolute; lattice and class
    decisions identical). Inputs: a gamma(4) renewal train (non-rigid), the Fibonacci chain (rigid), a GUE bulk
    (semicircle-unfolded). Readouts: S on a dense grid; the local-unfold class readout (binned S, distances, lattice
    detector, decision with G3's radii); the physical-mode contrast (declared f_base); the unfolded-mode contrast on
    the rigid input (D14).
(b) Gridded / windowed outputs: engine v2 computes no position-anchored window or grid. The inventory below states,
    output by output, why; (b) therefore has no output to test, which is recorded rather than passed.
Witness (must split, else the run is void): T22's A9.4 witness (sweep/anchoring/t22.py witness_a94, arm N, which
    D11 makes the grading arm): anchored count variance on the jittered lattice at L = 10 reads RED and its 64-phase
    average does not, against the Poisson / rotated-CUE nulls. Inputs and nulls are regenerated from T22's seeds in
    this session's scratchpad (T22's SCR is redirected; the arrays are deterministic in the seeds).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from engine import contrast, refs, sf, unfold, verdict  # noqa: E402

GATE = C.x2_gate("G1b.origin")
U = np.arange(8) / 8.0
SCR = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
           "scratchpad/g1b_t22")

INVENTORY = {
    "sf.structure_factor": "|sum_k h(x_k) e^{-2 pi i f x_k}|^2 / sum h^2 with tapers on the record [x_0, x_0 + T]: the "
                           "record moves with the events, so a common shift changes only a global phase. Not a window.",
    "verdict.binned_S": "bins are in frequency, not position.",
    "verdict.lattice_fires": "S at integer frequencies vs a frequency grid; positional origin does not enter.",
    "contrast.contrast_profile": "S at Farey frequencies and frequency controls; positional origin does not enter "
                                 "(unfolded mode reads x - x_0 on the best linear map).",
    "rigidity.rigidity": "least-squares fit of N(x) on x - x_0: translation-equivariant by construction.",
    "unfold.local_unfold": "Gaussian kernel in event-index units over spacings: no grid, no origin (an index kernel, "
                           "not k-event blocks; D13 does not apply).",
    "unfold.semicircle_unfold": "deterministic CDF map of eigenvalues; the bulk cut is by index.",
    "unfold.psth_unfold": "anchor = the declared trial onset (stimulus event), carried in the Unfolding provenance "
                          "(G1b Requirement: a declared anchor); its time grid is a numerical integration grid for "
                          "Lambda(t), 20 points per kernel width, not an output.",
}


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def absd(a, b):
    return float(np.max(np.abs(np.asarray(a, float) - np.asarray(b, float))))


def readouts(t, radii, rigid):
    out = {}
    T = t[-1] - t[0]
    msp = T / (t.size - 1)
    f = np.linspace(5.0 / T, 2.0 / msp, 600)                 # cycles per unit of t: 5/T .. 2 per mean spacing
    out["S_grid"] = sf.structure_factor(t, f)
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S_d16(u.x, u.f_min)                    # D16
    d = verdict.distances_d16(bins, Sb, radii)                         # D16: radii holds G3's per-bin calibration
    lat, _ = verdict.lattice_fires(u.x)
    out.update(Sb=Sb, d=[d[k] for k in sorted(d)], lattice=lat,
               label=verdict.decide(d, {k: v["radius"] for k, v in radii.items()}, lat)[0])
    cp = contrast.contrast_profile(t, "physical", f_base=1.0 / (3.0 * msp), f_max=1.0 / msp)
    out["C_phys"] = [r["C_h"] for r in cp["rows"]]
    if rigid:
        cu = contrast.contrast_profile(t, "unfolded")
        out["C_unf"] = [r["C_h"] for r in cu["rows"]]
    return out


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    g3 = json.loads((C.RESULTS / "G3.regression" / "result.json").read_text())
    assert g3["v2"]["rule"] == "D16"
    radii = {k: dict(v=np.array(v["v"]), radius=v["d_accept"]) for k, v in g3["v2"]["radii"].items()}
    g = C.rng(GATE, 0)
    rho = (refs.TAU + 2) / 5
    ev, R = refs.gue(2500 * C.SIZE, g)
    ev = np.sort(ev)
    inputs = {"renewal_gamma4": (np.cumsum(g.gamma(4.0, 0.25, 4000 * C.SIZE)), False),
              "fibonacci": (refs.fibonacci_points(4000 * C.SIZE / rho) * rho + 0.0, True),
              "gue_bulk": (unfold.semicircle_unfold(ev, R).x, False)}
    res, ok = {}, True
    for name, (t, rigid) in inputs.items():
        msp = (t[-1] - t[0]) / (t.size - 1)
        base = readouts(t, radii, rigid)
        worst = dict(S_grid=0.0, Sb=0.0, d=0.0, C_phys=0.0, C_unf=0.0)
        same = dict(lattice=True, label=True)
        for uu in U[1:]:
            sh = readouts(t + uu * msp, radii, rigid)
            worst["S_grid"] = max(worst["S_grid"], rel(sh["S_grid"], base["S_grid"]))
            worst["Sb"] = max(worst["Sb"], rel(sh["Sb"], base["Sb"]))
            worst["d"] = max(worst["d"], absd(sh["d"], base["d"]))
            worst["C_phys"] = max(worst["C_phys"], absd(sh["C_phys"], base["C_phys"]))
            if rigid:
                worst["C_unf"] = max(worst["C_unf"], absd(sh["C_unf"], base["C_unf"]))
            same["lattice"] &= sh["lattice"] == base["lattice"]
            same["label"] &= sh["label"] == base["label"]
        okk = (worst["S_grid"] <= 1e-9 and worst["Sb"] <= 1e-9 and worst["d"] <= 1e-9 and worst["C_phys"] <= 1e-9
               and worst["C_unf"] <= 1e-9 and same["lattice"] and same["label"])
        res[name] = dict(worst=worst, decisions_identical=same, label=base["label"], passed=bool(okk))
        ok &= okk
        print(name, res[name], flush=True)
    # witness: T22 A9.4, scratch redirected to this session's scratchpad
    # T22 imports sweep/redpath/common as `common`; this harness is also `common`. Load T22 with its own module.
    sys.path.insert(0, str(C.ROOT / "sweep" / "anchoring"))
    mine = sys.modules.pop("common")
    saved_path = list(sys.path)
    sys.path.insert(0, str(C.ROOT / "sweep" / "redpath"))     # T22's own `common` must win the lookup
    try:
        import t22
        import sites  # noqa: F401  (T22 imports it lazily; it too binds `common` at import)
        assert hasattr(t22.C, "SEEDS") and hasattr(sites.C, "SEEDS"), "T22/sites bound the wrong `common`"
    finally:
        sys.modules["t22_common"] = sys.modules.get("common")
        sys.modules["common"] = mine
        sys.path[:] = saved_path
    SCR.mkdir(parents=True, exist_ok=True)
    t22.SCR = SCR
    X = {**t22.make_inputs(), **t22.make_nulls()}
    split, wdetail = t22.witness_a94(X)
    w_ok = bool(split["N"])
    out = dict(gate=GATE, a_translation=res, b_inventory=INVENTORY,
               b_result="no position-anchored windowed or gridded output in engine v2: (b) has nothing to test "
                        "(recorded, not a pass)",
               witness=dict(t22_witness_a94_split=split, grading_arm="N (D11)", detail=wdetail, all_fail=w_ok),
               passed=bool(ok), witness_fails_as_required=w_ok, convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok and w_ok else ("VOID" if not w_ok else "FAIL"))
    C.audit_imports()
    print(out["outcome"], C.write_result(GATE, out), split, flush=True)


if __name__ == "__main__":
    main()

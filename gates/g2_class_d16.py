"""G2, class-label half, successor under ENGINE_V2_SPEC D16 (band from the read floor; every-bin standardized
distance). Same negatives, forbidden outcomes, pass rule, validation seeds and witness as g2_class.py (D1); only the
readout changes. Single trains use G3-D16's per-bin calibration (gates/results/G3.regression/result.json, rule D16).
Segmented reads (G2.rate under the PSTH unfold) use a read floor f_lo = 5 / median segment span, fixed from
validation replicate 0's segments, bins band_bins_d16(f_lo), and segment-matched D16 calibration (500 replicates per
template, same segment counts).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import g2_class as G1  # noqa: E402  (D1 generators; imported, not copied)
import legacy  # noqa: E402
from engine import sf, unfold, verdict  # noqa: E402

GATE = "G2.class"
N_VAL, N_CAL_SEG, CHUNK = 1000, 500, 50


def g3_cal():
    g3 = json.loads((C.RESULTS / "G3.regression" / "result.json").read_text())
    if g3["v2"].get("rule") != "D16":
        raise RuntimeError("G3 result is not the D16 run")
    cal = {k: dict(v=np.array(v["v"]), radius=v["d_accept"]) for k, v in g3["v2"]["radii"].items()}
    return [tuple(b) for b in g3["v2"]["bins"]], cal


def read_single(t, bins_ref, cal):
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S_d16(u.x, u.f_min)
    if [tuple(np.round(b, 10)) for b in bins] != [tuple(np.round(b, 10)) for b in bins_ref]:
        raise RuntimeError("bins differ from the calibration's")
    lat, _ = verdict.lattice_fires(u.x)
    radii = {k: v["radius"] for k, v in cal.items()}
    return verdict.decide(verdict.distances_d16(bins, Sb, cal), radii, lat)[0]


def seg_binned16(segments, f_lo):
    grid = np.arange(f_lo, 2.0, 0.01)
    bins = verdict.band_bins_d16(f_lo)
    acc, n = np.zeros(grid.size), 0
    for x in segments:
        if x.size >= 30:
            acc += sf.structure_factor(x, grid, K=5)
            n += 1
    if n == 0:
        raise sf.EngineRefusal("no usable segment")
    S = acc / n
    return bins, np.array([S[(grid >= a) & (grid < b)].mean() for a, b in bins])


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    bins_ref, cal = g3_cal()
    out = {"gate": GATE, "rule": "D16", "rows": {}}
    ok_all = True

    def tally(name, labels, forbidden):
        k = sum(l in forbidden for l in labels)
        hi = float(G1.wilson_hi(k, len(labels)))
        ok = k / len(labels) <= 0.01 and hi <= 0.02
        out["rows"][name] = dict(n=len(labels), counts={l: labels.count(l) for l in set(labels)},
                                 forbidden=sorted(forbidden), forbidden_rate=k / len(labels), wilson99_hi=hi, passed=bool(ok))
        print(name, out["rows"][name], flush=True)
        return ok

    for shape in (2, 4):
        labs = C.Checkpoint(GATE, f"d16_renewal{shape}").run(N_VAL // CHUNK, lambda c, s=shape: np.array(
            [read_single(G1.renewal(s, C.rng(GATE + f".renewal{s}", r, validation=True)), bins_ref, cal)
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        ok_all &= tally(f"G2.renewal.gamma{shape}", labs.tolist(), {"GUE", "GOE"})
    for br in (0.5, 0.8):
        labs = C.Checkpoint(GATE, f"d16_hawkes{br}").run(N_VAL // CHUNK, lambda c, b=br: np.array(
            [read_single(G1.hawkes(b, C.rng(GATE + f".hawkes{b}", r, validation=True)), bins_ref, cal)
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        ok_all &= tally(f"G2.hawkes.b{br}", labs.tolist(), {"Poisson", "GUE", "GOE"})

    def rate_segs(r):
        trials, conds = G1.rate_trials(C.rng(GATE + ".rate", r, validation=True))
        segs, drops = unfold.psth_unfold(trials, conds)
        return [s.x for s in segs], drops
    segs0, drops0 = rate_segs(0)
    use = [x for x in segs0 if x.size >= 30]
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in use]))
    counts = [x.size for x in use]
    seg_cal = {}
    for kind in ("Poisson", "GOE", "GUE"):
        B = C.Checkpoint(GATE, f"d16_segcal_{kind}").run(N_CAL_SEG // CHUNK, lambda c, kind=kind: np.array(
            [seg_binned16(G1.template_segments(kind, counts, C.rng(GATE + ".segcal." + kind, r)), f_lo)[1]
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        seg_cal[kind] = verdict.calibrate_d16(B, verdict.band_bins_d16(f_lo), kind)
    out["segmented"] = dict(f_lo=f_lo, n_bins=len(verdict.band_bins_d16(f_lo)),
                            radii={k: v["radius"] for k, v in seg_cal.items()}, drops_example=drops0)
    seg_radii = {k: v["radius"] for k, v in seg_cal.items()}

    def rate_label(r):
        segs = rate_segs(r)[0]
        bins, Sb = seg_binned16(segs, f_lo)
        # D28 (A6): the lattice detector is computed (superseded gate; its committed D16 result predates this)
        return verdict.decide(verdict.distances_d16(bins, Sb, seg_cal), seg_radii, verdict.lattice_fires_segments(segs)[0])[0]
    labs = C.Checkpoint(GATE, "d16_rate").run(N_VAL // CHUNK, lambda c: np.array(
        [rate_label(r) for r in range(c * CHUNK, (c + 1) * CHUNK)]))
    ok_all &= tally("G2.rate.psth", labs.tolist(), {"GUE", "GOE"})
    tk = legacy.load("arithmetic_toolkit")
    sp = np.diff(G1.renewal(4, C.rng(GATE + ".witness", 0)))
    lab = tk._classify(sp / sp.mean()).get("best")
    w_fail = lab in ("GUE", "GOE")
    out["witness"] = dict(legacy_classify_gamma4=lab, all_fail=bool(w_fail))
    out.update(passed=bool(ok_all), witness_fails_as_required=bool(w_fail), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok_all and w_fail else ("VOID" if not w_fail else "FAIL"))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

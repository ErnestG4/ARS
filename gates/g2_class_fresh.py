"""G2 class half under D18 (fresh seeds; only this run counts toward the seal). Usage: g2_class_fresh.py [workers]

N = N_min from gates/results/Nmin/result.json. Calibration at N_min on FRESH_CAL (500 per template, single-train and
segment-matched; segment counts and f_lo from FRESH_CAL replicate 0 of the rate negative). Negatives on FRESH_VAL,
1,000 replicates each, with the G2 forbidden outcomes; pass: <= 0.01 and Wilson 99% upper <= 0.02 per negative.
UNDERPOWERED check (a code-path check of the label rule): 50 trains of N_min / 2 events (Poisson, Hawkes 0.5) must read UNDERPOWERED through
verdict.decide_n. Witness: legacy _classify labels gamma(4) renewal spacings a class (fresh seed).
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
import nmin as M  # noqa: E402  (generators and readers; imported, not copied)
from engine import unfold, verdict  # noqa: E402

GATE = C.x2_gate("G2.class.fresh")
N_CAL, N_VAL, CH = 500, 1000, 25


def path(what, c):
    return C.RESULTS / GATE / "chunks" / what / f"chunk_{c:04d}.npy"


def save(p, a):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp.npy")
    np.save(tmp, a)
    os.replace(tmp, p)


def load(what, k):
    return np.concatenate([np.load(path(what, c)) for c in range(k // CH)])


def t_cal(args):
    n, kind, c = args
    C.cap_memory(4.0)
    p = path(f"cal_{kind}", c)
    if not p.exists():
        save(p, np.array([M.single_binned(M.tmpl_train(kind, n, C.rng(GATE + ".cal." + kind, r, base=C.FRESH_CAL)))[1]
                          for r in range(c * CH, (c + 1) * CH)]))
    return str(p)


def t_segcal(args):
    n, kind, c, f_lo, counts = args
    C.cap_memory(4.0)
    p = path(f"segcal_{kind}", c)
    if not p.exists():
        save(p, np.array([M.seg_binned(M.seg_template(kind, counts, C.rng(GATE + ".segcal." + kind, r, base=C.FRESH_CAL)), f_lo)[1]
                          for r in range(c * CH, (c + 1) * CH)]))
    return str(p)


def t_neg(args):
    n, name, c, f_lo = args
    C.cap_memory(4.0)
    p = path(f"neg_{name}", c)
    if p.exists():
        return str(p)
    rows = []
    for r in range(c * CH, (c + 1) * CH):
        g = C.rng(GATE + "." + name, r, base=C.FRESH_VAL)
        if name == "rate":
            segs = M.rate_trials(n, g)
            lat = float(verdict.lattice_fires_segments(segs)[0])      # D28 (A6): computed, never a literal 0.0
            rows.append(np.concatenate([[lat, sum(x.size for x in segs)], M.seg_binned(segs, f_lo)[1]]))
            continue
        t = Ng.STATIONARY[name](n, g)
        u = unfold.local_unfold(t, sigma_u=50)
        bins, Sb = verdict.binned_S_d16(u.x, u.f_min)
        lat, _ = verdict.lattice_fires(u.x)
        rows.append(np.concatenate([[float(lat), t.size], Sb]))
    save(p, np.array(rows))
    return str(p)


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def main():
    nums = [a for a in sys.argv[1:] if a.isdigit()]
    workers = int(nums[0]) if nums else max(1, min(12, int(C.mem_available_gb() / 4.5)))
    nm = json.loads((C.RESULTS / "Nmin" / "result.json").read_text())["N_min"]
    if not isinstance(nm, int):
        raise RuntimeError(f"N_min is {nm}: no grid N meets the rate; the G2 class gate cannot be run at N_min")
    N = nm * C.SIZE                                    # D24: the 2x run reads trains of 2 N_min; labels still gate at N_min
    segs0 = M.rate_trials(N, C.rng(GATE + ".rate.spec", 0, base=C.FRESH_CAL))
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in segs0]))
    counts = [x.size for x in segs0]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(t_cal, [(N, k, c) for k in ("Poisson", "GOE", "GUE") for c in range(N_CAL // CH)], chunksize=1))
        list(ex.map(t_segcal, [(N, k, c, f_lo, counts) for k in ("Poisson", "GOE", "GUE") for c in range(N_CAL // CH)],
                    chunksize=1))
        list(ex.map(t_neg, [(N, name, c, f_lo) for name in M.NEG for c in range(N_VAL // CH)], chunksize=1))
    bins = M.single_binned(M.tmpl_train("Poisson", N, C.rng(GATE + ".bins", 0, base=C.FRESH_CAL)))[0]
    sb = verdict.band_bins_d16(f_lo)
    cal = {k: verdict.calibrate_d16(load(f"cal_{k}", N_CAL), bins, k) for k in ("Poisson", "GOE", "GUE")}
    segc = {k: verdict.calibrate_d16(load(f"segcal_{k}", N_CAL), sb, k) for k in ("Poisson", "GOE", "GUE")}
    out = {"gate": GATE, "rule": "D18" + ("; D24 2x" if C.X2 else ""), "N_min": nm, "N": N, "rows": {}}
    ok = True
    for name, forb in M.NEG.items():
        A = load(f"neg_{name}", N_VAL)
        cc, bb = (segc, sb) if name == "rate" else (cal, bins)
        rad = {k: v["radius"] for k, v in cc.items()}
        labs = [verdict.decide_n(verdict.distances_d16(bb, row[2:], cc), rad, bool(row[0]), int(row[1]), nm)[0] for row in A]
        k = sum(l in forb for l in labs)
        hi = float(wilson_hi(k, len(labs)))
        pas = k / len(labs) <= 0.01 and hi <= 0.02
        out["rows"][name] = dict(misclassified=k, n=len(labs), rate=k / len(labs), wilson99_hi=hi, passed=bool(pas),
                                 counts={l: labs.count(l) for l in set(labs)})
        ok &= pas
        print(name, out["rows"][name], flush=True)
    under = []
    for kind in ("poisson", "hawkes0.5"):
        for r in range(50):
            t = Ng.STATIONARY[kind](nm // 2, C.rng(GATE + ".under." + kind, r, base=C.FRESH_VAL))
            u = unfold.local_unfold(t, sigma_u=50)
            b2, Sb = verdict.binned_S_d16(u.x, u.f_min)
            # D28 (A5): the read is computed and used (distances, radii, lattice), not constants
            lab = verdict.decide_n(verdict.distances_d16(b2, Sb, cal), {k: v["radius"] for k, v in cal.items()},
                                   verdict.lattice_fires(u.x)[0], t.size, nm)[0]
            under.append(lab)
    under_ok = all(l == "UNDERPOWERED" for l in under)
    out["underpowered_check"] = dict(n=len(under), all_underpowered=bool(under_ok))
    if C.X2:   # D24: the witness is a fixed 2,000-event legacy read, independent of the gate's size; not re-run at 2x
        out.update(passed=bool(ok and under_ok), witness="not re-run at 2x (size-independent)",
                   outcome="PASS" if ok and under_ok else "FAIL")
        print(out["outcome"], C.write_result(GATE, out), flush=True)
        return
    import legacy
    tk = legacy.load("arithmetic_toolkit")
    sp = np.diff(Ng.gamma_renewal(2000, C.rng(GATE + ".witness", 0, base=C.FRESH_VAL), 4))
    lab = tk._classify(sp / sp.mean()).get("best")
    w = lab in ("GUE", "GOE", "Poisson")
    out["witness"] = dict(legacy_classify_gamma4=lab, all_fail=bool(w))
    out.update(passed=bool(ok and under_ok), witness_fails_as_required=bool(w), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok and under_ok and w else ("VOID" if not w else "FAIL"))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

"""G2, class-label half (ENGINE_V2_SPEC.md §10; D14 keeps class templates in unfolded mode). Usage: g2_class.py

Negatives (validation seeds, 1,000 replicates each) and their forbidden outcomes:
  G2.renewal  gamma renewal, shapes 2 and 4, refractory dead time 0.1 mean spacing, N = 2000: GUE or GOE label
  G2.hawkes   exponential-kernel Hawkes, branching 0.5 and 0.8, kernel decay 5 mean spacings, N = 2000: any class
              label (Poisson, GOE, GUE)
  G2.rate     trial-structured inhomogeneous Poisson: 8 orientations x 20 trials of 2 s, OSI-like von Mises tuning
              with rate ratio 10 (4..40 Hz) and an onset transient; PSTH leave-one-trial-out unfold; S averaged
              over trial segments: GUE or GOE label
Single-train negatives use G3's radii (calibrated at N = 2000, sigma_u = 50, K = 5 on G3's calibration seeds).
G2.rate uses radii calibrated here on template replicates with the same segment structure (500 per template).
Pass: each forbidden outcome's rate <= 0.01 with Wilson 99% upper bound <= 0.02.
Witness (must FAIL): legacy _classify (pinned archive, live trees blocked) labels gamma(4) renewal spacings GUE or
GOE.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import legacy  # noqa: E402
from engine import farey, refs, sf, unfold, verdict  # noqa: E402

GATE = "G2.class"
N_EV, N_VAL, N_CAL_SEG = 2000, 1000, 500
CHUNK = 50


def wilson_hi(k, n, z=2.5758):
    p = k / n
    return (p + z * z / (2 * n) + z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def renewal(shape, g, d=0.1):
    return np.cumsum(d + g.gamma(shape, (1 - d) / shape, N_EV))


def hawkes(branch, g, decay=5.0):
    """Cluster construction: immigrants at rate mu, each event begets Poisson(branch) children at Exp(decay) lags.
    mu chosen so the mean rate is 1; simulate on a span giving ~N_EV events, then keep the first N_EV."""
    span = N_EV * 1.3
    mu = 1.0 - branch
    gen = [np.sort(g.uniform(0, span, g.poisson(mu * span)))]
    allev = list(gen[0])
    while gen[-1].size:
        parents = gen[-1]
        nk = g.poisson(branch, parents.size)
        kids = np.repeat(parents, nk) + g.exponential(decay, nk.sum())
        kids = kids[kids < span]
        allev.extend(kids.tolist())
        gen.append(kids)
    ev = np.sort(np.array(allev))
    ev = ev[np.concatenate([[True], np.diff(ev) > 0])]
    return ev[:N_EV]


def read_single(t, radii):
    u = unfold.local_unfold(t, sigma_u=50)
    bins, Sb = verdict.binned_S(u.x, u.f_min)
    lat, _ = verdict.lattice_fires(u.x)
    return verdict.decide(verdict.distances(bins, Sb), radii, lat)[0]


# ------------------------------------------------------------------------------------------- trial-structured
ORI = np.arange(8) * np.pi / 8
N_TR, DUR = 20, 2.0


def rate_trials(g):
    pref = g.uniform(0, np.pi)
    peak = 4 + 36 * np.exp(2.0 * (np.cos(2 * (ORI - pref)) - 1))          # 4..40 Hz, ratio 10
    trials, conds = [], []
    for ci, r0 in enumerate(peak):
        for _ in range(N_TR):
            lam_max = r0 * 1.5
            n = g.poisson(lam_max * DUR)
            c = np.sort(g.uniform(0, DUR, n))
            keep = g.uniform(0, 1, n) < (r0 * (1 + 0.5 * np.exp(-c / 0.1))) / lam_max
            ev = c[keep]
            ev = ev[np.concatenate([[True], np.diff(ev) > 0])] if ev.size else ev
            trials.append((ev, DUR))
            conds.append(ci)
    return trials, conds


GRID = np.arange(0.05, 2.0, 0.01)
BINS = verdict.band_bins(0.05)


def seg_binned(segments):
    """S averaged over segments on a common grid (each segment its own tapers), then binned."""
    acc, n = np.zeros(GRID.size), 0
    for x in segments:
        if x.size >= 30:
            acc += sf.structure_factor(x, GRID, K=5)
            n += 1
    if n == 0:
        raise sf.EngineRefusal("no usable segment")
    S = acc / n
    return np.array([S[(GRID >= a) & (GRID < b)].mean() for a, b in BINS]), n


def template_segments(kind, counts, g):
    if kind == "Poisson":
        return [np.cumsum(g.exponential(1.0, c)) for c in counts]
    beta = 2 if kind == "GUE" else 1
    tot = int(sum(counts) / 0.8) + 10
    ev, rad = refs.beta_hermite(tot, beta, g)
    x = unfold.semicircle_unfold(ev, rad).x
    segs, i = [], 0
    for c in counts:
        if i + c > x.size:
            ev, rad = refs.beta_hermite(tot, beta, g)
            x, i = unfold.semicircle_unfold(ev, rad).x, 0
        segs.append(x[i:i + c] - x[i])
        i += c
    return segs


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    g3 = json.loads((C.RESULTS / "G3.regression" / "result.json").read_text())
    radii = {k: v["d_accept"] for k, v in g3["v2"]["radii"].items()}
    out = {"gate": GATE, "radii_single_from_G3": radii, "rows": {}}
    ok_all = True

    def tally(name, labels, forbidden):
        k = sum(l in forbidden for l in labels)
        hi = float(wilson_hi(k, len(labels)))
        ok = k / len(labels) <= 0.01 and hi <= 0.02
        out["rows"][name] = dict(n=len(labels), counts={l: labels.count(l) for l in set(labels)},
                                 forbidden=sorted(forbidden), forbidden_rate=k / len(labels), wilson99_hi=hi, passed=bool(ok))
        print(name, out["rows"][name], flush=True)
        return ok

    for shape in (2, 4):
        labs = C.Checkpoint(GATE, f"renewal{shape}").run(N_VAL // CHUNK, lambda c, s=shape: np.array(
            [read_single(renewal(s, C.rng(GATE + f".renewal{s}", r, validation=True)), radii)
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        ok_all &= tally(f"G2.renewal.gamma{shape}", labs.tolist(), {"GUE", "GOE"})
    for br in (0.5, 0.8):
        labs = C.Checkpoint(GATE, f"hawkes{br}").run(N_VAL // CHUNK, lambda c, b=br: np.array(
            [read_single(hawkes(b, C.rng(GATE + f".hawkes{b}", r, validation=True)), radii)
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        ok_all &= tally(f"G2.hawkes.b{br}", labs.tolist(), {"Poisson", "GUE", "GOE"})
    # G2.rate: radii calibrated on segment-matched template replicates
    def rate_read(r, validation):
        g = C.rng(GATE + ".rate", r, validation=validation)
        trials, conds = rate_trials(g)
        segs, drops = unfold.psth_unfold(trials, conds)
        return [s.x for s in segs], drops
    segs0, drops0 = rate_read(0, True)
    counts = [x.size for x in segs0 if x.size >= 30]
    seg_radii, cal = {}, {}
    for kind in ("Poisson", "GOE", "GUE"):
        D = C.Checkpoint(GATE, f"segcal_{kind}").run(N_CAL_SEG // CHUNK, lambda c, kind=kind: np.array(
            [[verdict.distances(BINS, seg_binned(template_segments(kind, counts, C.rng(GATE + ".segcal." + kind, r)))[0])[kind]]
             for r in range(c * CHUNK, (c + 1) * CHUNK)]))
        seg_radii[kind], n = verdict.calibrate_radius(D[:, 0])
        cal[kind] = dict(d_accept=seg_radii[kind], n=n, segment_counts_from="validation replicate 0")
    out["radii_segmented"] = cal

    def rate_label(r):
        segs, _ = rate_read(r, True)
        Sb, n = seg_binned(segs)
        # D28 (A6): the lattice detector is computed (superseded gate; its committed D1 result predates this)
        return verdict.decide(verdict.distances(BINS, Sb), seg_radii, verdict.lattice_fires_segments(segs)[0])[0]
    labs = C.Checkpoint(GATE, "rate").run(N_VAL // CHUNK, lambda c: np.array(
        [rate_label(r) for r in range(c * CHUNK, (c + 1) * CHUNK)]))
    ok_all &= tally("G2.rate.psth", labs.tolist(), {"GUE", "GOE"})
    out["rows"]["G2.rate.psth"]["drops_example"] = drops0
    # witness: legacy _classify on gamma(4) renewal spacings
    tk = legacy.load("arithmetic_toolkit")
    sp = np.diff(renewal(4, C.rng(GATE + ".witness", 0)))
    lab = tk._classify(sp / sp.mean()).get("best")
    w_fail = lab in ("GUE", "GOE")
    out["witness"] = dict(legacy_classify_gamma4=lab, all_fail=bool(w_fail))
    out.update(passed=bool(ok_all), witness_fails_as_required=bool(w_fail), convergence_agrees=None, convergence="decided by gates/convergence.py (D24), never by this script",
               outcome="PASS" if ok_all and w_fail else ("VOID" if not w_fail else "FAIL"))
    legacy.audit()
    print(out["outcome"], C.write_result(GATE, out), flush=True)


if __name__ == "__main__":
    main()

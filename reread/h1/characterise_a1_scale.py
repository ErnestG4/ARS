"""H1 Amendment 1: characterise the PSTH unfold's within-presentation spacing scale on SYNTHETIC trains, before A1 reads.

Table: an Allen-like drifting-grating schedule, 8 orientations x 5 TFs (1, 2, 4, 8, 15 Hz) = 40 conditions x 15
repeats = 600 presentations of 2 s with 1 s gaps, in a seeded random order (no blanks).
Trains: renewal processes with gamma(k) intervals, k = 1 (Poisson), 2, 4, unit mean in operational time, mapped to clock
time through the cumulative rate (time rescaling), so the generating law of every spacing is known:
  constant   20 Hz throughout;
  modulated  5 Hz in gaps; in a presentation r0(theta) (von Mises-like tuning 4..40 Hz, random preferred orientation per
             train) x (1 + 3 exp(-(t - start)/0.15)) (onset transient) x (1 + 0.5 cos 2 pi TF (t - start)).
Per train (exactly A1's construction, reread/h1/arms.py): within-presentation spacings under the leave-one-out PSTH
unfold per condition (engine.unfold.psth_unfold, k_p = 20, every presentation with >= 2 events):
  mean unfolded spacing; KS to the GUE surmise literal (A1) and renormalised to unit mean (A1r); their shift; and, as
  the reference that says which normalisation recovers the truth, KS to the generating gamma(k) law, literal and
  renormalised. A0b's KS to the GUE surmise (global mean, raw spacings) is reported alongside.
Seeds: [20261050, crc32(case), replicate]; table [20261050, crc32('table')].
Output: reread/results/H1/a1_scale_characterisation.json. Usage: characterise_a1_scale.py [n_trains] [workers]
"""
import json
import os
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import arms, config as CF  # noqa: E402
from reread.h1.data import condition_labels, presentation_trials  # noqa: E402

OUT = CF.RESULTS / "a1_scale_characterisation.json"
TFS = (1.0, 2.0, 4.0, 8.0, 15.0)
SHAPES = (1, 2, 4)
DT = 1e-3


def table():
    g = np.random.default_rng([CF.A1_SCALE_SEED, zlib.crc32(b"table")])
    conds = [(o, tf) for o in np.arange(8) * 45.0 for tf in TFS] * 15
    rows, t = [], 10.0
    for i in g.permutation(len(conds)):
        o, tf = conds[i]
        rows.append(dict(start_time=t, stop_time=t + 2.0, orientation=o, temporal_frequency=tf))
        t += 3.0
    df = pd.DataFrame(rows)
    df["condition"] = condition_labels(df)
    return df


def rate_grid(pres, modulated, g):
    t = np.arange(0.0, float(pres["stop_time"].max()) + 10.0, DT)
    if not modulated:
        return t, np.full(t.shape, 20.0)
    lam = np.full(t.shape, 5.0)
    pref = g.uniform(0, 180)
    for s0, s1, o, tf in pres[["start_time", "stop_time", "orientation", "temporal_frequency"]].itertuples(index=False):
        m = (t >= s0) & (t < s1)
        r0 = 4 + 36 * np.exp(2.0 * (np.cos(2 * np.deg2rad(o - pref)) - 1))
        u = t[m] - s0
        lam[m] = r0 * (1 + 3 * np.exp(-u / 0.15)) * (1 + 0.5 * np.cos(2 * np.pi * tf * u))
    return t, lam


def train(pres, shape, modulated, rep):
    g = np.random.default_rng([CF.A1_SCALE_SEED, zlib.crc32(f"{shape}|{modulated}".encode()), rep])
    t, lam = rate_grid(pres, modulated, g)
    Lam = np.concatenate([[0.0], np.cumsum(0.5 * (lam[1:] + lam[:-1]) * DT)])
    n = int(Lam[-1] * 1.1) + 100
    u = np.cumsum(g.gamma(shape, 1.0 / shape, n)) - g.uniform(0, 1.0)        # random phase at the origin
    u = u[(u > 0) & (u < Lam[-1])]
    return np.interp(u, Lam, t)


def one(args):
    shape, modulated, rep = args
    pres = table()
    tr, lab, rec = presentation_trials(train(pres, shape, modulated, rep), pres)
    s0 = np.concatenate(arms.within_spacings(tr))
    segs, urec = arms.psth_by_condition(tr, lab, CF.A1_N_SEG_MIN)
    s = np.concatenate([np.diff(x) for x in segs if x.size >= 2])
    m = float(s.mean())
    true = lambda x: stats.gamma.cdf(x, shape, scale=1.0 / shape)  # noqa: E731
    return dict(shape=shape, modulated=modulated, rep=rep, n_spikes=rec["n_spikes"], n_spacings=int(s.size),
                mean_spacing=m, median_spacing=float(np.median(s)),
                ks_gue_literal=arms.ks(s), ks_gue_renorm=arms.ks(s / m),
                ks_true_literal=arms.ks(s, true), ks_true_renorm=arms.ks(s / m, true),
                ks_gue_A0b=arms.ks(s0 / s0.mean()), conditions_refused=len(urec["conditions_refused"]))


def summarise(rows):
    out = {}
    for shape in SHAPES:
        for mod in (False, True):
            r = [x for x in rows if x["shape"] == shape and x["modulated"] == mod]
            if not r:
                continue

            def ms(k):
                v = np.array([x[k] for x in r], float)
                return dict(mean=float(v.mean()), sd=float(v.std(ddof=1)) if v.size > 1 else None,
                            min=float(v.min()), max=float(v.max()))
            shift = [x["ks_gue_literal"] - x["ks_gue_renorm"] for x in r]
            out[f"{'poisson' if shape == 1 else f'gamma{shape}'}|{'modulated' if mod else 'constant'}"] = dict(
                n_trains=len(r), mean_spacing=ms("mean_spacing"), median_spacing=ms("median_spacing"),
                ks_gue_literal=ms("ks_gue_literal"), ks_gue_renorm=ms("ks_gue_renorm"),
                ks_gue_shift_literal_minus_renorm=dict(mean=float(np.mean(shift)), sd=float(np.std(shift, ddof=1))
                                                       if len(shift) > 1 else None),
                ks_true_literal=ms("ks_true_literal"), ks_true_renorm=ms("ks_true_renorm"),
                ks_gue_A0b=ms("ks_gue_A0b"), spikes_per_train=ms("n_spikes"))
    return out


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else max(1, min(12, (os.cpu_count() or 2) - 2))
    jobs = [(k, m, r) for k in SHAPES for m in (False, True) for r in range(n)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(one, jobs, chunksize=1))
    res = dict(what="H1 Amendment 1: PSTH-unfold within-presentation spacing scale, synthetic only",
               table=dict(conditions=40, repeats=15, presentation_s=2.0, gap_s=1.0, tfs=TFS),
               seed_base=CF.A1_SCALE_SEED, k_p=CF.K_P, a1_n_seg_min=CF.A1_N_SEG_MIN, n_trains_per_case=n,
               summary=summarise(rows), per_train=rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res["summary"], indent=1))
    print(f"wrote {OUT} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()

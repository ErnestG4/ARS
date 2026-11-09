# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 on Allen, POST-HOC (Will 2026-11-09): rate-only surrogates under the per-condition unfold, on the 12 sessions
already read (A0-A2). Not a verdict; labelled post-hoc. It answers whether a rate-only process reproduces A1's
meta-fixed partial rho(ks_gue, OSI | mean rate) = -0.267.

Surrogate (per unit, per draw): within each presentation, an inhomogeneous Poisson train with the unit's own
per-condition time-varying rate lambda_c(t). lambda_c is the Gaussian-kernel PSTH of all the unit's trials of that
condition, with the unfold's own width rule (the time containing k_p = 20 pooled events; engine.unfold.psth_unfold).
It keeps tuning and stimulus-locked rate modulation, and removes everything else (spike history, trial-to-trial
gain). The surrogate presentations are read exactly as A1 reads real ones (reread/h1/arms.arm_a1: within-presentation
spacings under the leave-one-out PSTH unfold per condition, KS to the GUE surmise), together with A0b (raw
within-presentation spacings) and the A1r diagnostic. Per draw, the same per-session partial Spearman and fixed-effect
meta-analysis as the read (reread/h1/stats.per_session + meta_fixed).

Inputs: the pinned NWB files (sha256 checked), the banked unit table, the pinned presentation tables; the real A1
values come from the committed read (reread/results/H1/<arm>/result.json). Seeds: [20261109, crc32('rate_surrogate'), session,
unit, draw]. Output: reread/results/H1/posthoc_rate_surrogates/ (summary.json, per_draw.jsonl).

  python runs/h1_allen_rate_surrogates_2026-11-09.py [DRAWS] [WORKERS]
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

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "gates"))
from reread.h1 import config as CF  # noqa: E402

OUT = R / "reread/results/H1/posthoc_rate_surrogates"
BASE = 20261109
TAG = zlib.crc32(b"rate_surrogate")
LABEL = "POST-HOC (Will 2026-11-09): rate-only surrogates on the 12 read sessions; not a verdict"


def psth(trials, k_p=CF.K_P):
    """Per-condition rate on a fine grid: Gaussian kernel of all trials' events, width = time of k_p pooled events
    (the unfold's rule), normalised per trial. Returns (grid, lam)."""
    dur = trials[0][1]
    pool = np.sort(np.concatenate([np.asarray(e, float) for e, _ in trials]))
    n = len(trials)
    if pool.size == 0:
        return np.array([0.0, dur]), np.zeros(2)
    bw = k_p / (pool.size / (dur * n) * n)
    grid = np.linspace(0.0, dur, int(np.ceil(dur / bw * 20)) + 1)
    lam = np.zeros(grid.size)
    for a in range(0, pool.size, 4096):
        z = (grid[:, None] - pool[None, a:a + 4096]) / bw
        lam += np.exp(-0.5 * z * z).sum(axis=1)
    return grid, lam / (np.sqrt(2 * np.pi) * bw * n)


def surrogate(trials, labels, g):
    """One rate-only draw: per presentation, thinning from a homogeneous Poisson at the condition's peak rate."""
    out = [None] * len(trials)
    for lab in sorted(set(labels)):
        idx = [i for i, l in enumerate(labels) if l == lab]
        grid, lam = psth([trials[i] for i in idx])
        lmax = float(lam.max())
        for i in idx:
            dur = trials[i][1]
            if lmax <= 0:
                out[i] = (np.zeros(0), dur)
                continue
            n = g.poisson(lmax * dur)
            t = np.sort(g.uniform(0.0, dur, n))
            keep = g.uniform(0.0, lmax, n) < np.interp(t, grid, lam)
            out[i] = (t[keep], dur)
    return out


def unit_task(args):
    from gates import common as C
    C.cap_memory(4.0)
    from reread.h1 import arms
    sid, uid, trials, labels, draws = args
    rows = []
    for d in range(draws):
        g = np.random.default_rng([BASE, TAG, sid, uid, d])
        tr = surrogate(trials, labels, g)
        a0b = arms.arm_a0b(tr)
        a1, a1r = arms.arm_a1(tr, labels)
        rows.append((d, a0b["ks_gue"], a1["ks_gue"], a1r["ks_gue"], int(sum(e.size for e, _ in tr))))
    return sid, uid, rows


def real_values():
    """The committed read's arm results (A0b, A1, A1r): meta, bootstrap CI and per-unit statistic."""
    return {arm: json.loads((R / f"reread/results/H1/{arm}/result.json").read_text()) for arm in ("A0b", "A1", "A1r")}


def main():
    from reread.h1 import data as D, stats as S
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    OUT.mkdir(parents=True, exist_ok=True)
    units, brec = D.load_banked()
    man = D.manifest()
    res = real_values()
    t0 = time.time()
    jobs = []
    for sid in CF.SESSIONS:
        uids = units.loc[units["session_id"] == sid, "unit_id"].astype(int).tolist()
        pres, _ = D.load_presentations(sid, man=man)
        nwb = Path(CF.ALLEN_CACHE) / f"session_{sid}" / f"session_{sid}.nwb"
        spikes, _ = D.load_spikes(nwb, uids, man[f"session_{sid}"]["nwb_sha256"])
        for u in uids:
            trials, labels, _ = D.presentation_trials(spikes[u], pres)
            jobs.append((int(sid), int(u), trials, labels, draws))
    per = {}
    with ProcessPoolExecutor(workers) as ex:
        for sid, uid, rows in ex.map(unit_task, jobs, chunksize=1):
            per[(sid, uid)] = rows
    # per draw: the read's per-session partial Spearman and fixed-effect meta, on each statistic
    df0 = units.copy()
    draw_rows = []
    with open(OUT / "per_draw.jsonl", "w") as fh:
        for d in range(draws):
            rec = dict(draw=d)
            for j, arm in ((1, "A0b"), (2, "A1"), (3, "A1r")):
                df = df0.copy()
                df["stat"] = [per[(int(s), int(u))][d][j] for s, u in zip(df["session_id"], df["unit_id"])]
                rows = S.per_session(df, "stat")
                rec[arm] = S.meta_fixed(rows)["fixed_rho"]
                rec[arm + "_sessions_positive"] = int(sum(1 for r in rows if r.get("spearman_partial") is not None
                                                          and np.isfinite(r["spearman_partial"])
                                                          and r["spearman_partial"] > 0))
            draw_rows.append(rec)
            fh.write(json.dumps(rec) + "\n")
    summ = dict(label=LABEL, draws=draws, n_units=len(per), seconds=round(time.time() - t0),
                surrogate="inhomogeneous Poisson at the unit's own per-condition PSTH (k_p = 20 kernel rule), "
                          "within presentations; read by arms.arm_a0b / arm_a1 exactly as the real read",
                seeds=[BASE, TAG, "session", "unit", "draw"])
    for arm in ("A0b", "A1", "A1r"):
        v = np.array([r[arm] for r in draw_rows], float)
        real_rho = res[arm]["meta"]["fixed_rho"]
        summ[arm] = dict(real_meta_rho=real_rho, real_ci95=res[arm]["bootstrap"].get("ci"),
                         surrogate_mean=float(np.nanmean(v)), surrogate_sd=float(np.nanstd(v, ddof=1)),
                         surrogate_q025_q975=[float(np.nanquantile(v, .025)), float(np.nanquantile(v, .975))],
                         surrogate_min_max=[float(np.nanmin(v)), float(np.nanmax(v))],
                         fraction_of_draws_at_or_below_real=float(np.mean(v <= real_rho)),
                         surrogate_sessions_positive_median=float(np.median([r[arm + "_sessions_positive"]
                                                                             for r in draw_rows])))
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

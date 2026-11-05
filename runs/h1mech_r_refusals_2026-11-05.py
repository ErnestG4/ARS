# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 mech, post-hoc (Will 2026-11-05): why do the F4 confound arms R2/R4 refuse about half their replicates?
Synthetic trains only (the R arms' gamma renewals); no spike data. For a sample of R2/R4 jobs and replicates it
reruns blocks.f4_train + the λ̂_LOO profile exactly as blocks.f4_rep does, but keeps the EngineRefusal's message and
the innermost frame. Each reproduced refused flag is checked against the committed chunk's aux[3] for the same
replicate. Committed results are opened read-only; output goes to reread/results/H1/mech/posthoc/ only.

  python runs/h1mech_r_refusals_2026-11-05.py [N_PER_JOB]
"""
import collections
import json
import sys
import traceback

import numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from engine.sf import EngineRefusal  # noqa: E402
from reread.h1.mech import blocks as B, jobs as J, stats as ST  # noqa: E402

M = R / "reread/results/H1/mech"
OUT = M / "posthoc" / "R_refusals.json"


def one(args):
    job, r = args
    g = B.rng(job, r)
    tab = B.table_of(job)
    t, how = B.f4_train(job, g, tab)
    try:
        ST.profile_loo(t, tab) if how == "loo" else ST.profile_const(t, tab)
        return dict(job_id=job["job_id"], r=r, refused=False)
    except EngineRefusal as e:
        tb = traceback.extract_tb(e.__traceback__)
        fr = [f"{Path(f.filename).relative_to(R) if f.filename.startswith(str(R)) else f.filename}:{f.lineno} {f.name}"
              for f in tb]
        return dict(job_id=job["job_id"], r=r, refused=True, message=str(e)[:300], innermost=fr[-1], stack=fr[-4:],
                    n_events=int(t.size))


def committed_flags(man, jid):
    flags = {}
    for p in sorted((M / "chunks" / jid).glob("*.npz")):
        r0 = int(p.stem.split("__")[0])
        _, _, aux = J.read_chunk(p)
        for i, a in enumerate(aux):
            flags[r0 + i] = bool(a[3] == 1)
    return flags


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    man = J.load_manifest(M / "MECH_JOBS.json")
    jobs = sorted((j for j in man["jobs"].values() if j["block"] == "F4conf" and j["gen"] == "gamma"),
                  key=lambda j: j["job_id"])
    pick = jobs[::6]                                   # 8 of the 48 R jobs, both shapes, spread over sessions
    tasks = [(j, r) for j in pick for r in range(n)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(one, tasks))
    agree, checked = 0, 0
    for j in pick:
        fl = committed_flags(man, j["job_id"])
        for x in res:
            if x["job_id"] == j["job_id"] and x["r"] in fl:
                checked += 1
                agree += fl[x["r"]] == x["refused"]
    ref = [x for x in res if x["refused"]]
    # every replicate of the sampled jobs (generation only, no read): committed refused flag vs "the train's last
    # event is after the epoch's t1" (span_gamma draws a fixed count from t0, so the train's end is random about t1)
    tally, over = collections.Counter(), []
    for j in pick:
        fl, tab = committed_flags(man, j["job_id"]), B.table_of(j)
        for r in range(j["n"]):
            t, _ = B.f4_train(j, B.rng(j, r), tab)
            tally[f"refused={fl[r]}, ends_after_t1={bool(t[-1] > tab.sc['t1'])}"] += 1
            over.append(float(t[-1] - tab.sc["t1"]))
    out = dict(
        what="F4 confound arms R2/R4 (gamma renewal, dead time 0.1, whole train at the group span and rate, read "
             "through λ̂_LOO): cause of EngineRefusal, reproduced on a sample. Synthetic trains only.",
        jobs=[j["job_id"] for j in pick], replicates_per_job=n, n=len(res), n_refused=len(ref),
        reproduction_matches_committed_aux=f"{agree}/{checked}",
        by_innermost_frame=dict(collections.Counter(x["innermost"] for x in ref)),
        by_message=dict(collections.Counter(x["message"] for x in ref)),
        examples=ref[:6],
        all_replicates_of_sampled_jobs=dict(
            n=sum(tally.values()), committed_refused_vs_train_end=dict(tally),
            train_end_minus_t1_s=dict(median=float(np.median(over)), q05=float(np.quantile(over, .05)),
                                      q95=float(np.quantile(over, .95)))),
        cause=("gen.span_gamma draws a fixed count n = round(span_rate x span) of gamma(shape) intervals with dead time "
               "0.1 from t0, so the train's last event lands at random about the epoch's end t1. When it falls after "
               "the lambda_LOO grid's end, engine/sf.py structure_factor_rate refuses 'rate grid does not cover the "
               "record'. About half the replicates by construction. Not a fit, a condition or a pool: the generator. "
               "The F4 null family gamma4 uses the same generator but is read at a constant rate (profile_const), "
               "which takes the record from the table, so it never refused."),
        before_reuse=("A reused R arm must generate on the span and stop at t1 (or truncate there), and be re-sealed; "
                      "the refused half here is counted, never substituted (blocks.f4_rep), so the reported R2/R4 "
                      "F4 fire rates rest on the replicates whose train ended inside the epoch."))
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("n", "n_refused", "reproduction_matches_committed_aux", "by_innermost_frame",
                                          "by_message")}, indent=1))


if __name__ == "__main__":
    main()

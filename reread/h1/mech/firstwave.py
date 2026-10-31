"""First wave (reread/H1_MECH_RULE.md §5 step 1): one chunk of each block, timed, and F5 timed on 10 synthetic units.

  firstwave.py --jobs MECH_JOBS.json --machine NAME --workers W [--chunks DIR] [--f5]

Per block: the first chunk (r0 = 0) of the block's first job (sorted by id) is computed as a production chunk (it
counts toward the block) unless it already exists, whose sidecar is then used. Written to <chunks>/../firstwave/:
  <machine>.timing.json   per block: measured s per replicate, the model (COST_MODEL_S x machine factor), the ratio,
                          stop = ratio > 1.25 (the F1/F2 blocks); for F4 the measurement replaces the model, and the
                          F4 projection (workstation-equivalent: measured / machine factor, x the four F4 rows'
                          replicates) is compared with 1.25 x 654 CPU-h; F5 on 10 units projected to 221 against 5 CPU-h
  F5_decision.json        (with --f5) {"decision": "run" | "skip", "reason": text without numbers}: read.py takes it.
                          The numbers stay in the sidecar, never in a file the double read compares.
The F5 units are synthetic: Poisson trains on a real session table at the per-condition rates of 10 A2 strata
medoids (structures.json; blank = the mean condition rate; between presentations = half of it). No spike is read.
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import config as CF, jobs as J  # noqa: E402


def first_chunks(man):
    out = {}
    for b in CF.BLOCKS:
        js = sorted(j for j, v in man["jobs"].items() if v["block"] == b)
        if js:
            out[b] = (js[0], 0, min(man["jobs"][js[0]]["n"], man["chunk"]))
    return out


def f4_cell_chunks(man):
    """Correction M3: an F4 block mixes job kinds of very different cost (constant-rate Poisson / gamma(4) reads at
    ~0.4 s, lambda_LOO reads at ~2.5 s), so one chunk of the block's first job does not measure the block. Per F4 block:
    the first chunk of the first job of EVERY cell, and the cell's replicate weight in the block."""
    out = {}
    for b in CF.F4_BLOCKS:
        cells = {}
        for j in sorted(j for j, v in man["jobs"].items() if v["block"] == b):
            c = man["jobs"][j]["cell"]
            if c not in cells:
                cells[c] = dict(first=(j, 0, min(man["jobs"][j]["n"], man["chunk"])), weight=0)
            cells[c]["weight"] += man["jobs"][j]["n"]
        if cells:
            out[b] = cells
    return out


def job_rate(job):
    """The cost covariate of an F4 job (Correction M4's stratified first wave): its medoid's (or member's) mean rate
    over the drifting-grating span, from the manifest's rates (counts only)."""
    return float(job["rates"]["span_rate"])


def f4_strata_chunks(man):
    """Correction M4 (cost; supersedes M3's one-job-per-cell sampling, which timed only the sparsest group): per F4
    block and cell, the first chunk of the jobs at the cheapest, median and most expensive cost covariate (job_rate;
    the median is the lower middle job), with the cell's replicate weight and every job's covariate."""
    out = {}
    for b in CF.F4_BLOCKS:
        cells = {}
        for j in sorted(j for j, v in man["jobs"].items() if v["block"] == b):
            cells.setdefault(man["jobs"][j]["cell"], []).append(j)
        res = {}
        for c, js in cells.items():
            srt = sorted(js, key=lambda j: (job_rate(man["jobs"][j]), j))
            pick = sorted({srt[0], srt[(len(srt) - 1) // 2], srt[-1]}, key=srt.index)
            res[c] = dict(firsts=[(j, 0, min(man["jobs"][j]["n"], man["chunk"])) for j in pick],
                          weight=sum(man["jobs"][j]["n"] for j in js),
                          jobs={j: dict(rate=job_rate(man["jobs"][j]), n=man["jobs"][j]["n"]) for j in js})
        if res:
            out[b] = res
    return out


def cell_model(points, rate):
    """s per replicate at a job's covariate: linear interpolation through the measured points (flat outside)."""
    xs = np.array([p[0] for p in points], float)
    ys = np.array([p[1] for p in points], float)
    o = np.argsort(xs, kind="stable")
    return float(np.interp(rate, xs[o], ys[o]))


def f5_unit(args):
    i, sid, cond, first_n = args
    from reread.h1 import data as D
    from reread.h1.mech import gen, stats as ST, tables as TB
    tab = TB.load_table(sid, first_n)
    g = np.random.default_rng([20261060, 5, sid, i])
    mean = float(np.mean(list(cond.values())))
    t = gen.table_train(tab, cond, mean, mean / 2, 0.0, g)
    trials, labels, _ = D.presentation_trials(t, tab.pres)
    t0 = time.perf_counter()
    r = ST.f5_spectrum(trials, labels)
    return dict(unit=i, session_id=sid, wall_s=time.perf_counter() - t0, n_segments=r["n_segments"])


def f5_units(man, k=CF.F5_N_TIMED):
    from reread.h1.mech import structures as SS
    a2 = SS.load_a2(man["inputs"]["structures"], man["inputs"]["jobs"])     # the manifest's own structure files
    meds = [(s["session_id"], s["medoid"]) for s in man["f12"]][:k]
    return [(i, sid, a2["units"][(sid, uid)]["cond_rates"], man.get("first_n")) for i, (sid, uid) in enumerate(meds)]


def run(man, machine, workers, chunks, do_f5=False):
    chunks = Path(chunks)
    fwd = chunks.parent / "firstwave"
    fwd.mkdir(parents=True, exist_ok=True)
    man = dict(man, code_sha256=J.code_sha())
    done = J.verify(man, chunks)
    env, csha = J.versions(), man["code_sha256"]
    fc = {b: t for b, t in first_chunks(man).items() if b not in CF.F4_BLOCKS}
    f4c = f4_strata_chunks(man)
    want = dict(fc)
    want.update({(b, c, t[0]): t for b, cells in f4c.items() for c, v in cells.items() for t in v["firsts"]})
    todo = {k: t for k, t in want.items() if (t[0], t[1]) not in done}
    got = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {k: ex.submit(J.compute_chunk, (man["jobs"][t[0]], t[1], t[2], machine, str(chunks), env, csha))
                for k, t in todo.items()}
        f5f = [ex.submit(f5_unit, a) for a in f5_units(man)] if do_f5 else []
        for k, f in futs.items():
            got[k] = f.result()[1]
        f5t = [f.result() for f in f5f]
    for k, t in want.items():
        if k not in got:
            p = J.chunk_path(chunks, t[0], t[1], machine)
            s = p.with_name(p.name[:-4] + ".timing.json")
            if s.exists():
                got[k] = json.loads(s.read_text())
    timings = {b: got[b] for b in fc if b in got}
    for b, cells in f4c.items():                       # M4: per cell, 3 strata; the block model sums every job's
        keys = [(b, c, t[0]) for c, v in cells.items() for t in v["firsts"]]      # interpolated model
        if all(k in got for k in keys):
            cm = {}
            tot_s = tot_n = 0.0
            for c, v in cells.items():
                pts = [[v["jobs"][t[0]]["rate"], got[(b, c, t[0])]["wall_s"] / (t[2] - t[1]), t[0]] for t in v["firsts"]]
                for j, jv in v["jobs"].items():
                    tot_s += cell_model(pts, jv["rate"]) * jv["n"]
                    tot_n += jv["n"]
                cm[c] = dict(points=pts, replicates=v["weight"])
            timings[b] = dict(job_id=f"{len(cells)} cells x 3 strata", r0=0, r1=1, wall_s=tot_s / tot_n, cells=cm)
    fac = CF.MACHINE_FACTOR[machine]
    rep = dict(machine=machine, workers=workers, blocks={}, rule="§5 first-wave rule (round 84)")
    if fac is None:                                   # Correction M4 (spot): the factor is this wave's measurement,
        f12 = [b for b in timings if b not in CF.F4_BLOCKS]          # mean of measured / model over the F1/F2 blocks
        fac = float(np.mean([timings[b]["wall_s"] / (timings[b]["r1"] - timings[b]["r0"]) / CF.COST_MODEL_S[b]
                             for b in f12]))
        rep["machine_factor_measured"] = fac
        rep["machine_factor_note"] = ("measured by this wave (F1/F2 chunks): its F1/F2 ratios are 1 by construction; "
                                      "the 25/50/75% checkpoints still apply")
    for b, t in sorted(timings.items()):
        s = t["wall_s"] / (t["r1"] - t["r0"])
        model = CF.COST_MODEL_S[b] * fac
        row = dict(job_id=t["job_id"], replicates=t["r1"] - t["r0"], measured_s_per_rep=s, model_s_per_rep=model,
                   ratio=s / model)
        if "cells" in t:
            row.update(replicates=None, cells=t["cells"],
                       method=("Correction M4: per cell, the cheapest / median / most expensive job by medoid span "
                               "rate; each job's model interpolated in its rate; block = replicate-weighted mean"))
        if b in CF.F4_BLOCKS:
            row["note"] = "the F4 model is replaced by this measurement"
        else:
            row["stop"] = bool(s / model > CF.FIRST_WAVE_MAX_RATIO)
        rep["blocks"][b] = row
    f4 = [b for b in CF.F4_BLOCKS if b in rep["blocks"]]
    if f4:
        reps = {b: man["replicates_by_block"][b] for b in CF.F4_BLOCKS}
        proj = sum(rep["blocks"][b]["measured_s_per_rep"] / fac * reps[b] for b in f4 if reps[b]) / 3600
        missing_rows = [b for b in CF.F4_BLOCKS if b not in f4 or not reps[b]]
        rep["F4_projection"] = dict(workstation_equivalent_cpu_h=proj, limit_cpu_h=CF.FIRST_WAVE_MAX_RATIO *
                                    CF.F4_MODEL_CPU_H, stop_before_step3=bool(proj > CF.FIRST_WAVE_MAX_RATIO *
                                                                             CF.F4_MODEL_CPU_H),
                                    rows_not_projected=missing_rows, replicates=reps)
    if do_f5:
        per = float(np.mean([x["wall_s"] for x in f5t]))
        proj = per * CF.N_READ_UNITS / 3600
        rep["F5"] = dict(units=f5t, mean_s_per_unit=per, projected_cpu_h_221=proj, limit_cpu_h=CF.F5_MAX_CPU_H,
                         skip=bool(proj > CF.F5_MAX_CPU_H))
        (fwd / "F5_decision.json").write_text(json.dumps(dict(
            decision="skip" if proj > CF.F5_MAX_CPU_H else "run",
            reason=("first wave: 221 units project above 5 CPU-h; F5 skipped and recorded as skipped (rule §1 F5)"
                    if proj > CF.F5_MAX_CPU_H else "first wave: 221 units project within 5 CPU-h"),
            sidecar=f"{machine}.timing.json"), indent=1, sort_keys=True) + "\n")
    (fwd / f"{machine}.timing.json").write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    stop = any(r.get("stop") for r in rep["blocks"].values()) or rep.get("F4_projection", {}).get("stop_before_step3")
    print(json.dumps({b: round(r["ratio"], 3) for b, r in rep["blocks"].items()}))
    return 5 if stop else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", default=str(CF.OUT / "MECH_JOBS.json"))
    ap.add_argument("--machine", required=True)
    ap.add_argument("--workers", type=int, required=True)
    ap.add_argument("--chunks", default=str(J.DEFAULT_CHUNKS))
    ap.add_argument("--f5", action="store_true")
    a = ap.parse_args()
    return run(J.load_manifest(a.jobs), a.machine, a.workers, a.chunks, a.f5)


if __name__ == "__main__":
    sys.exit(main())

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
    fc = first_chunks(man)
    todo = {b: t for b, t in fc.items() if (t[0], t[1]) not in done}
    timings = {}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {b: ex.submit(J.compute_chunk, (man["jobs"][t[0]], t[1], t[2], machine, str(chunks), env, csha))
                for b, t in todo.items()}
        f5f = [ex.submit(f5_unit, a) for a in f5_units(man)] if do_f5 else []
        for b, f in futs.items():
            timings[b] = f.result()[1]
        f5t = [f.result() for f in f5f]
    for b, t in fc.items():
        if b not in timings:
            p = J.chunk_path(chunks, t[0], t[1], machine)
            s = p.with_name(p.name[:-4] + ".timing.json")
            if s.exists():
                timings[b] = json.loads(s.read_text())
    fac = CF.MACHINE_FACTOR[machine]
    rep = dict(machine=machine, workers=workers, blocks={}, rule="§5 first-wave rule (round 84)")
    for b, t in sorted(timings.items()):
        s = t["wall_s"] / (t["r1"] - t["r0"])
        model = CF.COST_MODEL_S[b] * fac
        row = dict(job_id=t["job_id"], replicates=t["r1"] - t["r0"], measured_s_per_rep=s, model_s_per_rep=model,
                   ratio=s / model)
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

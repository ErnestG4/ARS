"""Correction M4's witness (reread/H1_MECH_RULE.md, Correction M4 §W). SYNTHETIC trains only; no spike is read.

  witness_m4.py --out DIR --workers W [--n 800] [--arms null,W1a,W1b,W2] [--models m2,m4]   compute (resumable)
  witness_m4.py --out DIR --evaluate                                                       thresholds and verdicts
  witness_m4.py --out DIR --f12-recompute --chunks CHUNKS --jobs MECH_JOBS.json [--k 20]   W0, F1/F2 byte identity

Every number below is fixed before the witness runs (committed with M4):
  table     session 754312389 (the D22 instance; every session has the same block layout)
  rates     condition 5 (1 + 0.5 cos ori) Hz, blank 5 Hz, every gap rate unit 5 Hz unless an arm scales it;
            schedule-locked depth 0.5 (F4's sched family)
  arms      null  every gap rate unit at 5 Hz, no movie profile (W2's null)
            null_W1a, null_W1b  every gap rate unit at the time-weighted mean of W1a's (W1b's) rates: the pre-M4
                  pipeline's null for such data (one pooled gap rate), so an arm and its null differ only in how the
                  gap rate is distributed, never in the expected gap event count
            W1a   DG blocks' inter-presentation gaps x (1, 0.5, 2) in time order; const pieces x 2, x 0.5, ... in time
                  order (starting x 2); movies x 1
            W1b   movie blocks in time order: NM3[3] x 0.5, NM1[4] x 2, NM3[6] x 2; everything else x 1
            W2    every level x 1; each movie's repeats carry one movie-locked profile: Gaussian-smoothed white noise
                  (sigma 0.05 s, step 0.005 s), w = clip(x / (3 SD), -1, 1), depth 1.0 (rate r (1 + w))
  read      max_Ch of contrast_profile(physical, f_max 2, protocol lines) under lambda_LOO 'm2' (pre-M4, one pooled
            gap rate), 'm4' (Correction M4) and 'm4b' (M4b: movie repeats excised), on the same train
  decision  every arm PASS or INERT under m4: production uses m4. A movie arm (W1b, W2) FAIL under m4: M4b (Will's
            pre-authorised fallback), provided W1a, W1b and W2 are each PASS or INERT under m4b; N_min is then
            re-checked per unit after excision. W1a FAIL, or any arm FAIL under the model production would use:
            stop and report to Will.
  rule      per arm and model: c = q95 of the arm's matched null's n reads under that model (stats.threshold's
            order-statistic rule at q = 0.95); arm exceedance k / n of max_Ch > c. For W1a / W1b, m4 against the
            matched-constant null asks whether the lambda fix ALONE removes the mismatch (production M4 nulls also
            carry the unit's own per-segment rates, which match such data by construction); for W2 it is the
            production pipeline itself (M4 nulls carry no movie profile). FIRES (m2): Wilson 99% lower > 0.10. CLEAN (m4): Wilson 99% upper
            <= 0.125. PASS = FIRES and CLEAN; INERT = CLEAN without FIRES (the old model shows nothing to remove at
            these ratios); FAIL = not CLEAN. P(all three arms CLEAN | exact) = 0.9995 (simulated: n 800, one
            independent matched null per arm, 10,000 sims, seed (20261072, 1)); P(FIRES | exact) = 0.
  seeds     replicate r of arm A: [20261072, crc32('H1.MECH.M4W.' + A), r]; profile of movie M:
            [20261072, crc32('H1.MECH.M4W.profile.' + M)]
  W0        F1/F2 gap immunity: k = 20 completed F1/F2 null chunks (chosen by seed [20261072, 0]) recomputed under the
            M4 code: rows and aux byte-identical, or F1/F2's pre-M4 chunks are not kept
"""
import argparse
import json
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import config as CF  # noqa: E402

SID = 754312389
BASE_HZ = 5.0
ARMS = ("null", "null_W1a", "null_W1b", "W1a", "W1b", "W2")
NULL_OF = {"W1a": "null_W1a", "W1b": "null_W1b", "W2": "null"}       # each arm against its matched-constant null
MODELS = ("m2", "m4", "m4b")             # m4b (movie repeats excised) is read on the same trains: M4b's own witness
N_DEFAULT = 800
Q_W = 0.95
FIRE_LO = 0.10
CLEAN_HI = 0.125
CHUNK = 25
PROFILE_SIGMA = 0.05
PROFILE_DT = 0.005
PROFILE_DEPTH = 1.0
TAG = "H1.MECH.M4W."


def words(arm, r):
    return [CF.SEED_M4_WITNESS, zlib.crc32((TAG + arm).encode()), int(r)]


def cond_rates(tab):
    return {lab: BASE_HZ * (1 + 0.5 * np.cos(np.deg2rad(o))) for lab, o in zip(tab.labels, tab.sc["ori"])
            if lab != "blank"}


def arm_gap_rates(gm, arm):
    from reread.h1.mech import gaps as GP
    keys = []
    for k, s in enumerate(gm.segments):
        key = GP.rate_key(s, k)
        if key not in keys:
            keys.append(key)                                           # time order of first appearance
    if arm.startswith("null_"):                                       # matched-constant null: one gap rate, the
        r = arm_gap_rates(gm, arm[5:])                                  # time-weighted mean of the arm's rates
        sec = {}
        for k, s in enumerate(gm.segments):
            sec[GP.rate_key(s, k)] = sec.get(GP.rate_key(s, k), 0.0) + s["b"] - s["a"]
        mean = sum(r[k] * sec[k] for k in keys) / sum(sec.values())
        return {k: mean for k in keys}
    mult = {k: 1.0 for k in keys}
    if arm == "W1a":
        dg = [k for k in keys if k.startswith("dg_isi:")]
        for k, f in zip(dg, (1.0, 0.5, 2.0)):
            mult[k] = f
        for i, k in enumerate(k for k in keys if k.startswith("const:")):
            mult[k] = 2.0 if i % 2 == 0 else 0.5
    elif arm == "W1b":
        mv = [k for k in keys if k.startswith("movie:")]
        want = {"movie:natural_movie_three:3.0": 0.5, "movie:natural_movie_one:4.0": 2.0,
                "movie:natural_movie_three:6.0": 2.0}
        if sorted(mv) != sorted(want):
            raise RuntimeError(f"movie blocks {mv} are not the declared three")
        mult.update(want)
    return {k: BASE_HZ * mult[k] for k in keys}


def profiles(gm):
    out = {}
    for name in gm.movie_names():
        durs = [s["b"] - s["rel0"] for s in gm.of_kind("movie") if s["movie"] == name]
        n = int(np.ceil((max(durs) + 1.0) / PROFILE_DT))
        g = np.random.default_rng([CF.SEED_M4_WITNESS, zlib.crc32((TAG + "profile." + name).encode())])
        x = g.normal(size=n + 400)
        k = np.exp(-0.5 * (np.arange(-200, 201) * PROFILE_DT / PROFILE_SIGMA) ** 2)
        x = np.convolve(x, k / k.sum(), "valid")[:n]                   # 'valid': no edge padding
        out[name] = (np.clip(x / (3 * x.std()), -1.0, 1.0), PROFILE_DT, PROFILE_DEPTH)
    return out


def train(arm, r):
    from reread.h1.mech import gaps as GP, gen, tables as TB
    tab = TB.load_table(SID)
    gm = GP.gap_model(SID)
    g = np.random.default_rng(words(arm, r))
    prof = profiles(gm) if arm == "W2" else None
    return gen.table_train_m4(tab, cond_rates(tab), BASE_HZ, arm_gap_rates(gm, arm), CF.SCHED_DEPTH, g,
                              movie_profile=prof), tab


def rep(arm, r, models=MODELS):
    from reread.h1.mech import stats as ST
    t, tab = train(arm, r)
    out = []
    for m in models:
        cp = ST.profile_loo(t, tab, model=m)
        out.append(cp["max_Ch"] if cp["max_Ch"] is not None else -np.inf)
    return out + [float(t.size)]


def chunk_task(args):
    arm, r0, r1, out, models = args
    import time
    p = Path(out) / "chunks" / arm / f"{r0:05d}.npy"
    if p.exists():
        return str(p), None
    t0 = time.perf_counter()
    rows = np.array([rep(arm, r, models) for r in range(r0, r1)], float)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp.npy")
    np.save(tmp, rows)
    os.replace(tmp, p)
    p.with_suffix(".timing.json").write_text(json.dumps(dict(arm=arm, r0=r0, r1=r1, wall_s=time.perf_counter() - t0)))
    return str(p), None


def compute(out, workers, n=N_DEFAULT, arms=ARMS, models=MODELS):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "spec.json").write_text(json.dumps(dict(n=n, arms=list(arms), models=list(models), sid=SID, q=Q_W,
                                                   fire_lo=FIRE_LO, clean_hi=CLEAN_HI, chunk=CHUNK), indent=1) + "\n")
    tasks = [(a, r0, min(n, r0 + CHUNK), str(out), tuple(models)) for r0 in range(0, n, CHUNK) for a in arms]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for _ in ex.map(chunk_task, tasks):
            pass
    return 0


def load(out, arm, n):
    parts = [np.load(Path(out) / "chunks" / arm / f"{r0:05d}.npy") for r0 in range(0, n, CHUNK)]
    return np.concatenate(parts)


def evaluate(out):
    from reread.h1.mech import stats as ST
    spec = json.loads((Path(out) / "spec.json").read_text())
    n, models = spec["n"], spec["models"]
    data = {a: load(out, a, n) for a in spec["arms"]}
    res = dict(spec=spec, thresholds={}, arms={})
    for nl in sorted(set(NULL_OF.values()) & set(data)):
        res["thresholds"][nl] = {}
        for i, m in enumerate(models):
            v = np.sort(data[nl][:, i])
            pos = Q_W * (v.size - 1)
            lo, hi = int(np.floor(pos)), int(np.ceil(pos))
            c = float(v[lo] + (v[hi] - v[lo]) * (pos - lo)) if np.isfinite(v[lo]) and np.isfinite(v[hi]) else float(v[hi])
            res["thresholds"][nl][m] = c
    for a in spec["arms"]:
        if a not in NULL_OF:
            continue
        row = dict(null=NULL_OF[a])
        for i, m in enumerate(models):
            k = int(np.sum(data[a][:, i] > res["thresholds"][NULL_OF[a]][m]))
            lo, hi = ST.wilson(k, n, CF.Z99)
            row[m] = dict(k=k, n=n, rate=k / n, wilson99=[lo, hi])
        fires = row["m2"]["wilson99"][0] > FIRE_LO
        clean = row["m4"]["wilson99"][1] <= CLEAN_HI
        clean_b = (row["m4b"]["wilson99"][1] <= CLEAN_HI) if "m4b" in row else None
        row.update(fires_m2=bool(fires), clean_m4=bool(clean), clean_m4b=clean_b,
                   verdict="PASS" if fires and clean else ("INERT" if clean else "FAIL"),
                   verdict_m4b=(None if clean_b is None else ("PASS" if fires and clean_b else
                                                               ("INERT" if clean_b else "FAIL"))),
                   mean_events=float(data[a][:, -1].mean()))
        res["arms"][a] = row
    res["null_mean_events"] = {nl: float(data[nl][:, -1].mean()) for nl in res["thresholds"]}
    (Path(out) / "witness.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps({a: (r["verdict"], r["verdict_m4b"], r["m2"]["rate"], r["m4"]["rate"], r.get("m4b", {}).get("rate"))
                      for a, r in res["arms"].items()}))
    return 0


def f12_recompute(out, chunks, jobs, k=20):
    """W0: recompute k completed F1/F2 null chunks under the current (M4) code; rows and aux must match byte for
    byte. Writes out/W0_f12_recompute.json."""
    from reread.h1.mech import blocks as BK, jobs as J
    man = J.load_manifest(jobs)
    files = sorted(p for p in Path(chunks).glob("F12.*__*/*.npz"))
    files = [p for p in files if man["jobs"].get(J.parse_name(p)[0], {}).get("block") == "F12null"]
    pick = np.random.default_rng([CF.SEED_M4_WITNESS, 0]).choice(len(files), size=min(k, len(files)), replace=False)
    rows = []
    for i in sorted(pick):
        p = files[i]
        meta, r_old, a_old = J.read_chunk(p)
        job = man["jobs"][meta["job_id"]]
        new = [BK.compute_rep(job, r) for r in range(meta["r0"], meta["r1"])]
        r_new = np.array([x[0] for x in new], float)
        a_new = np.array([x[1] for x in new], float)
        rows.append(dict(chunk=str(p.relative_to(chunks)), machine=meta["machine"], old_code=meta["code_sha256"],
                         identical=bool(r_old.tobytes() == r_new.tobytes() and a_old.tobytes() == a_new.tobytes())))
    res = dict(k=len(rows), all_identical=all(r["identical"] for r in rows), new_code=J.code_sha(), chunks=rows)
    (Path(out) / "W0_f12_recompute.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(dict(k=res["k"], all_identical=res["all_identical"])))
    return 0 if res["all_identical"] else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--n", type=int, default=N_DEFAULT)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--f12-recompute", action="store_true")
    ap.add_argument("--chunks")
    ap.add_argument("--jobs")
    ap.add_argument("--k", type=int, default=20)
    a = ap.parse_args()
    if a.evaluate:
        return evaluate(a.out)
    if a.f12_recompute:
        return f12_recompute(a.out, a.chunks, a.jobs, a.k)
    return compute(a.out, a.workers, a.n, a.arms.split(","), a.models.split(","))


if __name__ == "__main__":
    sys.exit(main())

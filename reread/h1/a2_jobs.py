"""A2 shared-calibration jobs (reread/H1_RULE.md Amendment 3): manifest, self-describing chunks, workers, status.

  a2_jobs.py --prepare --out STRUCT.json         REAL DATA (after preflight): every unit's A2 structure (strata.py)
  a2_jobs.py --build --structures STRUCT.json --out JOBS.json
                                                 round-1 manifest: one job per (session, stratum) and per subset unit
  a2_jobs.py --build-verdict --structures STRUCT.json --jobs JOBS.json --strata S:L,S:L,... --out JOBS_verdict.json
                                                 verdict-only GUE jobs for the strata that failed the verdict check
  a2_jobs.py --worker --machine NAME --workers W --jobs JOBS.json [--chunks DIR] [--share I/N]
                                                 computes the MISSING chunks of this machine's share only
  a2_jobs.py --status --jobs JOBS.json [--chunks DIR]
                                                 per-job completion and the cost-model ratio per machine
  a2_jobs.py --verify --jobs JOBS.json [--chunks DIR]
                                                 verifies every chunk against the manifest (after an rsync merge)

A job = 3 templates x (2,000 calibration + 4,000 validation) per-segment replicates (perseg.seg_template_perseg) on one
structure (segment counts in the session's stimulus order, and the stratum's f_lo), in chunks of 25 replicates.
Replicate r of (job, template, set) has seed words [20261049, crc32('H1.A2.<set>.<template>'), session, crc32(job), r].

A chunk is a .npz holding `rows` (binned S, one row per replicate), `redraws`, and `meta`, a JSON string: job id,
template, set, replicate range, every seed word, the structure sha256, f_lo, n_bins, machine, the environment dict,
wall and CPU seconds, and the code sha256. The file is chunks/<job>/<template>_<set>_<r0>__<machine>.npz, so chunks
computed on different machines can be rsynced into one directory. --verify (and every worker and assemble) refuses a
chunk whose meta disagrees with the manifest, and refuses a duplicate: two files for one (job, template, set, r0).

FIRST-WAVE RULE (round 84, Amendment 3). A worker computes ratio = sum of measured wall seconds / sum of model seconds
(COST_MODEL_S x MACHINE_FACTOR[machine] x replicates) over the chunks it has completed in this run. The check runs
after the first wave (the first W chunks completed) and when this machine's share first reaches 25%, 50% and 75%
complete. If ratio > 1.25 the worker cancels its queue, writes chunks/STOP_<machine>.json and exits 5. It refuses to
start while that record exists (removing it is a human decision).
"""
import argparse
import hashlib
import json
import os
import socket
import sys
import time
import zlib
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import config as CF  # noqa: E402

SETS = (("cal", "N_CAL_A2"), ("val", "N_VAL_A2"))
DEFAULT_CHUNKS = CF.RESULTS / "A2_calibration" / "chunks"
CODE_FILES = ("reread/h1/perseg.py", "reread/h1/a2_jobs.py", "gates/nmin.py", "engine/refs.py", "engine/unfold.py",
              "engine/sf.py", "engine/verdict.py", "engine/farey.py")


def _sha_text(s):
    return hashlib.sha256(s.encode()).hexdigest()


def code_sha():
    h = hashlib.sha256()
    for rel in CODE_FILES:
        h.update(rel.encode() + b"\0" + (CF.ROOT / rel).read_bytes())
    return h.hexdigest()


def structure_sha(counts, f_lo):
    return _sha_text(json.dumps(dict(counts=[int(c) for c in counts], f_lo=repr(float(f_lo)))))


def seed_words(job_id, template, set_, session_id, r, base=None):
    """base: the job's seed base (CF.A2_SEED for the calibration jobs; CF.VERDICT_SEED for the verdict-only jobs)."""
    return [CF.A2_SEED if base is None else int(base), zlib.crc32(f"H1.A2.{set_}.{template}".encode()), int(session_id),
            zlib.crc32(job_id.encode()),
            int(r)]


# ------------------------------------------------------------------------------------------------------ manifest
def make_job(job_id, kind, session_id, stratum, unit_id, counts, f_lo, round_=1, seed_base=None):
    j = dict(job_id=job_id, kind=kind, session_id=int(session_id), stratum=stratum, unit_id=int(unit_id),
             counts=[int(c) for c in counts], f_lo=float(f_lo), structure_sha256=structure_sha(counts, f_lo),
             round=int(round_))
    if seed_base is not None:
        j["seed_base"] = int(seed_base)
    return j


def verdict_job_id(sid, uid, f_lo):
    return f"v{sid}_u{uid}_f{_sha_text(repr(float(f_lo)))[:10]}"


def build_verdict(structures, parent, strata_list, n_cal=None, chunk=None, void_jobs=()):
    """Per-unit calibration FOR THE VERDICT STATISTIC ONLY (Will's rule after the verdict check; the caller's reading in
    reread/H1_OPEN_QUESTIONS.md): one 'verdict_gue' job per unit of the listed strata that lacks an own calibration in
    the parent manifest. Each job is the GUE template only, n_cal (2,000) calibration replicates, no validation set,
    on THAT unit's own structure at the stratum's f_lo, with seed base 20261054. Units that have an own calibration
    reuse it, unless that calibration is VOID (void_jobs, from assembled/job_calibrations.json): then the unit gets a
    verdict job too, recorded in replaced_void_own."""
    by = {(u["session_id"], u["unit_id"]): u for u in structures}
    st = {int(k): v for k, v in (parent.get("strata_current") or parent["strata"]).items()}
    jobs, reused, replaced = {}, {}, {}
    for item in strata_list:
        sid_s, lab = item.split(":", 1)
        sid = int(sid_s)
        if lab not in st.get(sid, {}):
            raise ValueError(f"stratum {item} is not in the parent manifest")
        d = st[sid][lab]
        for uid in d["members"]:
            own = unit_job_id(sid, uid, d["f_lo"])
            if own in parent["jobs"] and own not in void_jobs:
                reused[f"{sid}:{uid}"] = own
                continue
            if own in parent["jobs"]:
                replaced[f"{sid}:{uid}"] = own
            jid = verdict_job_id(sid, uid, d["f_lo"])
            jobs[jid] = make_job(jid, "verdict_gue", sid, lab, uid, by[(sid, uid)]["counts"], d["f_lo"],
                                 seed_base=CF.VERDICT_SEED)
    return dict(version=1, kind="verdict", n_min=parent["n_min"], n_cal=int(n_cal or CF.N_CAL_A2), n_val=0,
                chunk=int(chunk or CF.CHUNK_REPS), seed_base=CF.VERDICT_SEED, templates=["GUE"],
                cost_model=parent["cost_model"], strata_verdict=list(strata_list), reused_own=reused,
                replaced_void_own=replaced, jobs=jobs,
                parent_sha256=_sha_text(json.dumps(parent, sort_keys=True)), rounds=[1])


def stratum_job_id(sid, stratum):
    return f"s{sid}_{stratum}"


def unit_job_id(sid, uid, f_lo):
    """A unit's own calibration depends on its structure and the f_lo of its stratum only, so a split that leaves the
    f_lo unchanged reuses the job."""
    return f"s{sid}_u{uid}_f{_sha_text(repr(float(f_lo)))[:10]}"


def build(structures, n_min, n_cal=None, n_val=None, chunk=None, cost_model=None):
    """Round 1: one job per (session, stratum) on its medoid's structure, and one per validation-subset unit on its
    own structure. Every job of a stratum uses the stratum's f_lo (strata.py S6)."""
    from reread.h1 import strata
    by = {(u["session_id"], u["unit_id"]): u for u in structures}
    st = strata.assign(structures, n_min)
    sub = strata.subsets(structures, n_min)
    # Amendment 4: band lost per unit; split by floor once if more than a quarter of the units lose more than 2x
    loss0 = strata.band_loss(structures, st)
    fired = loss0["fraction_ratio_gt2"] > strata.BAND_LOSS_FRACTION
    if fired:
        st = strata.split_by_floor(structures, st)
    loss = dict(before_split=loss0, split_fired=bool(fired),
                after_split=strata.band_loss(structures, st) if fired else None)
    jobs = {}
    for sid, ss in st.items():
        for lab, d in ss.items():
            med = by[(sid, d["medoid"])]
            jid = stratum_job_id(sid, lab)
            jobs[jid] = make_job(jid, "stratum", sid, lab, med["unit_id"], med["counts"], d["f_lo"])
        for uid in sub[sid]:
            lab = next(l for l, d in ss.items() if uid in d["members"])
            jid = unit_job_id(sid, uid, ss[lab]["f_lo"])
            jobs[jid] = make_job(jid, "unit", sid, lab, uid, by[(sid, uid)]["counts"], ss[lab]["f_lo"])
    return dict(version=1, n_min=int(n_min), n_cal=int(n_cal or CF.N_CAL_A2), n_val=int(n_val or CF.N_VAL_A2),
                chunk=int(chunk or CF.CHUNK_REPS), seed_base=CF.A2_SEED, templates=list(CF.CAL_TEMPLATES),
                cost_model=cost_model or dict(per_replicate_s=CF.COST_MODEL_S, machine_factor=CF.MACHINE_FACTOR,
                                              max_ratio=CF.FIRST_WAVE_MAX_RATIO),
                strata=st, subsets=sub, jobs=jobs, rounds=[1], band_loss_summary=dict(
                    split_fired=loss["split_fired"], before=_loss_head(loss0),
                    after=_loss_head(loss["after_split"]) if fired else None)), loss


def _loss_head(l):
    return {k: l[k] for k in ("n_units", "n_ratio_gt2", "fraction_ratio_gt2")}


def projected_cpu_h(man, machine="workstation"):
    """Cost-model projection in workstation-equivalent CPU-hours (COST_MODEL_S x replicates; machine factor 1)."""
    per_job = sum(man["cost_model"]["per_replicate_s"][t] for t in man["templates"]) * (man["n_cal"] + man["n_val"])
    return len(man["jobs"]) * per_job * man["cost_model"]["machine_factor"][machine] / 3600


def tasks(man):
    """Every chunk of the manifest: (job_id, template, set, r0, r1), ordered round-robin across jobs so that any wave
    spans the templates and the structures."""
    per_job = []
    for jid in sorted(man["jobs"]):
        lst = []
        for t in man["templates"]:
            for set_, nkey in SETS:
                n = man["n_cal"] if set_ == "cal" else man["n_val"]
                lst += [(jid, t, set_, r0, min(n, r0 + man["chunk"])) for r0 in range(0, n, man["chunk"])]
        per_job.append(lst)
    out = []
    for i in range(max((len(x) for x in per_job), default=0)):
        out += [x[i] for x in per_job if i < len(x)]
    return out


# --------------------------------------------------------------------------------------------------------- chunks
def chunk_path(chunks, jid, template, set_, r0, machine):
    return Path(chunks) / jid / f"{template}_{set_}_{r0:05d}__{machine}.npz"


def parse_name(p):
    stem = Path(p).name[:-4]
    head, machine = stem.split("__", 1)
    template, set_, r0 = head.split("_")
    return Path(p).parent.name, template, set_, int(r0), machine


def compute_chunk(args):
    """Worker task: one chunk, written atomically. Returns its meta."""
    man_job, template, set_, r0, r1, machine, chunks, env, csha = args
    from gates import common as C
    C.cap_memory(CF.WORKER_GB)
    from reread.h1 import perseg
    import nmin
    t0, c0 = time.time(), time.process_time()
    rows, redraws, words = [], [], []
    for r in range(r0, r1):
        w = seed_words(man_job["job_id"], template, set_, man_job["session_id"], r, man_job.get("seed_base"))
        rec = {}
        segs = perseg.seg_template_perseg(template, man_job["counts"], np.random.default_rng(w), rec)
        rows.append(nmin.seg_binned(segs, man_job["f_lo"])[1])
        redraws.append(rec.get("redraws", 0))
        words.append(w)
    rows = np.array(rows)
    meta = dict(job_id=man_job["job_id"], template=template, set=set_, r0=int(r0), r1=int(r1), seed_words=words,
                structure_sha256=man_job["structure_sha256"], f_lo=man_job["f_lo"], n_bins=int(rows.shape[1]),
                machine=machine, host=socket.gethostname(), environment=env, code_sha256=csha,
                wall_s=time.time() - t0, cpu_s=time.process_time() - c0)
    p = chunk_path(chunks, man_job["job_id"], template, set_, r0, machine)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "wb") as f:
        np.savez(f, rows=rows, redraws=np.array(redraws), meta=np.array(json.dumps(meta)))
    os.replace(tmp, p)
    return meta


def read_meta(p):
    with np.load(p) as z:
        return json.loads(str(z["meta"])), z["rows"].copy(), z["redraws"].copy()


def verify(man, chunks, load_rows=False):
    """Index every chunk file under `chunks`, verified against the manifest. Raises on any disagreement or duplicate.
    Returns {(job, template, set, r0): dict(path, meta[, rows, redraws])}."""
    from engine import verdict
    idx, seen = {}, {}
    files = sorted(Path(chunks).glob("*/*.npz"))
    for p in files:                                   # duplicates first: two files for one chunk, whatever their content
        key = parse_name(p)[:4]
        if key in seen:
            raise RuntimeError(f"duplicate chunk {key}: {seen[key]} and {p}")
        seen[key] = p
    for p in files:
        jid, template, set_, r0, machine = parse_name(p)
        key = (jid, template, set_, r0)
        meta, rows, red = read_meta(p)
        job = man["jobs"].get(jid)
        if job is None:
            raise RuntimeError(f"{p}: job {jid} is not in the manifest")
        n = man["n_cal"] if set_ == "cal" else man["n_val"]
        r1 = min(n, r0 + man["chunk"])
        want = dict(job_id=jid, template=template, set=set_, r0=r0, r1=r1, structure_sha256=job["structure_sha256"],
                    f_lo=job["f_lo"], machine=machine,
                    seed_words=[seed_words(jid, template, set_, job["session_id"], r, job.get("seed_base"))
                                for r in range(r0, r1)])
        bad = {k: (meta.get(k), v) for k, v in want.items() if meta.get(k) != v}
        nb = len(verdict.band_bins_d16(job["f_lo"]))
        if rows.shape != (r1 - r0, nb):
            bad["rows.shape"] = (rows.shape, (r1 - r0, nb))
        if not np.all(np.isfinite(rows)) or not np.all(rows > 0):
            bad["rows"] = "non-finite or non-positive binned S"
        if not isinstance(meta.get("environment"), dict):
            bad["environment"] = "missing"
        if bad:
            raise RuntimeError(f"{p}: chunk disagrees with the manifest: {bad}")
        idx[key] = dict(path=str(p), meta=meta, **(dict(rows=rows, redraws=red) if load_rows else {}))
    return idx


# --------------------------------------------------------------------------------------------------------- worker
def model_seconds(man, template, n_reps, machine):
    cm = man["cost_model"]
    return cm["per_replicate_s"][template] * cm["machine_factor"][machine] * n_reps


def share_of(all_tasks, share):
    """'I/N' takes every task with index % N == I; 'A-B/N' or 'I,J,K/N' takes several residues, so machines can be given
    shares in proportion to their throughput (shares must not overlap across machines; the merge refuses duplicates)."""
    res, n = share.split("/")
    n = int(n)
    keep = set()
    for part in res.split(","):
        a, _, b = part.partition("-")
        keep |= set(range(int(a), int(b or a) + 1))
    if not keep or max(keep) >= n:
        raise ValueError(f"share {share!r}: residues must lie in 0..{n - 1}")
    return [t for k, t in enumerate(all_tasks) if k % n in keep]


def worker(man, machine, workers, chunks=DEFAULT_CHUNKS, share="0/1", compute=compute_chunk):
    from gates import common as C
    chunks = Path(chunks)
    stop_p = chunks / f"STOP_{machine}.json"
    if stop_p.exists():
        print(f"REFUSED: {stop_p} exists (a first-wave stop record; removing it is a human decision)", file=sys.stderr)
        return 6
    if machine not in man["cost_model"]["machine_factor"]:
        raise SystemExit(f"machine {machine!r} has no cost-model factor")
    done = verify(man, chunks)
    mine = share_of(tasks(man), share)
    todo = [t for t in mine if (t[0], t[1], t[2], t[3]) not in done]
    n_share, n_before = len(mine), len(mine) - len(todo)
    env = C.environment()
    csha = code_sha()
    checkpoints = sorted({q for q in (0.25, 0.5, 0.75) if n_before / max(n_share, 1) < q})
    meas = mod = 0.0
    n_run = 0
    stop = None
    pending = {}
    it = iter(todo)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        def submit():
            t = next(it, None)
            if t is not None:
                jid, tmpl, set_, r0, r1 = t
                pending[ex.submit(compute, (man["jobs"][jid], tmpl, set_, r0, r1, machine, str(chunks), env, csha))] = t
        for _ in range(workers):
            submit()
        while pending:
            fin, _ = wait(list(pending), return_when=FIRST_COMPLETED)
            for f in fin:
                t = pending.pop(f)
                meta = f.result()
                meas += meta["wall_s"]
                mod += model_seconds(man, t[1], t[4] - t[3], machine)
                n_run += 1
                ratio = meas / mod
                frac = (n_before + n_run) / n_share
                hit = None
                if n_run == workers:
                    hit = "first wave"
                while checkpoints and frac >= checkpoints[0]:
                    hit = f"{int(checkpoints.pop(0) * 100)}% complete"
                if hit and ratio > man["cost_model"]["max_ratio"]:
                    stop = dict(machine=machine, checkpoint=hit, ratio=ratio, measured_s=meas, model_s=mod,
                                chunks_this_run=n_run, share=share, share_done=n_before + n_run, share_total=n_share,
                                max_ratio=man["cost_model"]["max_ratio"], time=time.strftime("%Y-%m-%dT%H:%M:%S"))
                if hit:
                    print(json.dumps(dict(checkpoint=hit, ratio=round(ratio, 3), done=n_before + n_run, of=n_share)),
                          flush=True)
            if stop:
                for f in pending:
                    f.cancel()
                break
            for _ in fin:
                submit()
    if stop:
        stop_p.parent.mkdir(parents=True, exist_ok=True)
        stop_p.write_text(json.dumps(stop, indent=1) + "\n")
        print(f"STOPPED (first-wave rule): {json.dumps(stop)}", file=sys.stderr)
        return 5
    return 0


# --------------------------------------------------------------------------------------------------------- status
def status(man, chunks=DEFAULT_CHUNKS):
    idx = verify(man, chunks)
    per_job = {}
    for jid, tmpl, set_, r0, r1 in tasks(man):
        d = per_job.setdefault(jid, {})
        k = f"{tmpl}_{set_}"
        n_done, n_all = d.get(k, (0, 0))
        d[k] = (n_done + ((jid, tmpl, set_, r0) in idx) * (r1 - r0), n_all + (r1 - r0))
    by_machine = {}
    for (jid, tmpl, set_, r0), v in idx.items():
        m = v["meta"]
        a = by_machine.setdefault(m["machine"], [0.0, 0.0, 0])
        a[0] += m["wall_s"]
        a[1] += model_seconds(man, tmpl, m["r1"] - m["r0"], m["machine"])
        a[2] += 1
    total = sum(r1 - r0 for *_, r0, r1 in tasks(man))
    done = sum(v["meta"]["r1"] - v["meta"]["r0"] for v in idx.values())
    return dict(jobs={j: {k: f"{a}/{b}" for k, (a, b) in d.items()} for j, d in per_job.items()},
                complete_jobs=sum(all(a == b for a, b in d.values()) for d in per_job.values()), n_jobs=len(per_job),
                replicates_done=done, replicates_total=total,
                cost_ratio={m: dict(ratio=a / b if b else None, chunks=n, measured_h=a / 3600, model_h=b / 3600)
                            for m, (a, b, n) in by_machine.items()},
                stop_records=sorted(p.name for p in Path(chunks).glob("STOP_*.json")))


# -------------------------------------------------------------------------------------------------------- prepare
def prepare(out, data_root=CF.ALLEN_CACHE, banked_dir=CF.BANKED_DIR, stimulus_dir=CF.STIMULUS):
    """REAL DATA: preflight, then every banked unit's A2 structure (cheap: the PSTH unfold only, no S, no calibration)."""
    from reread.h1 import data as D, run_h1 as R, strata
    pre = R.preflight()
    units, brec = D.load_banked(banked_dir)
    man = D.manifest(Path(stimulus_dir) / "MANIFEST.json")
    rows = []
    for sid in CF.SESSIONS:
        uids = units.loc[units["session_id"] == sid, "unit_id"].astype(int).tolist()
        pres, _ = D.load_presentations(sid, stimulus_dir, man)
        spikes, _ = D.load_spikes(Path(data_root) / f"session_{sid}" / f"session_{sid}.nwb", uids,
                                  man[f"session_{sid}"]["nwb_sha256"])
        for u in uids:
            trials, labels, _ = D.presentation_trials(spikes[u], pres)
            rows.append(strata.unit_structure(sid, u, trials, labels))
    Path(out).write_text(json.dumps(dict(preflight=pre, banked=brec, units=rows), indent=1, default=float) + "\n")
    return 0


def main():
    ap = argparse.ArgumentParser()
    for f in ("--prepare", "--build", "--build-verdict", "--worker", "--status", "--verify"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--structures")
    ap.add_argument("--strata", help="--build-verdict: comma-separated session:stratum list")
    ap.add_argument("--assembled", help="--build-verdict: the assembled/ dir (VOID own calibrations are not reused)")
    ap.add_argument("--jobs")
    ap.add_argument("--out")
    ap.add_argument("--machine")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--share", default="0/1")
    ap.add_argument("--chunks", default=str(DEFAULT_CHUNKS))
    a = ap.parse_args()
    if a.prepare:
        return prepare(a.out)
    if a.build:
        st = json.loads(Path(a.structures).read_text())["units"]
        man, loss = build(st, CF.read_nmin())
        from reread.h1 import arms
        d23 = arms.d23_check()
        man["d23_validation"] = dict(d23, n_calibrations=len(man["jobs"]),
                                     expected_void_calibrations=len(man["jobs"]) * (1 - d23["p_three_templates"]))
        out = Path(a.out)
        loss_p = out.with_name(out.stem + "_band_loss.json")
        man["band_loss_report"] = loss_p.name
        out.write_text(json.dumps(man, indent=1) + "\n")
        loss_p.write_text(json.dumps(loss, indent=1) + "\n")
        n_kind = {k: sum(j["kind"] == k for j in man["jobs"].values()) for k in ("stratum", "unit")}
        print(json.dumps(dict(jobs=len(man["jobs"]), by_kind=n_kind, chunks=len(tasks(man)),
                              projected_workstation_cpu_h=projected_cpu_h(man), band_loss=man["band_loss_summary"],
                              band_loss_report=str(loss_p), d23=man["d23_validation"]), indent=1))
        return 0
    if a.build_verdict:
        st = json.loads(Path(a.structures).read_text())["units"]
        parent = json.loads(Path(a.jobs).read_text())
        void = ()
        if a.assembled:
            jc = json.loads((Path(a.assembled) / "job_calibrations.json").read_text())
            void = {j for j, c in jc.items() if not c["valid"]}
        man = build_verdict(st, parent, [x.strip() for x in a.strata.split(",") if x.strip()], void_jobs=void)
        Path(a.out).write_text(json.dumps(man, indent=1) + "\n")
        print(json.dumps(dict(jobs=len(man["jobs"]), reused_own=len(man["reused_own"]),
                              replaced_void_own=man["replaced_void_own"], chunks=len(tasks(man)),
                              projected_workstation_cpu_h=projected_cpu_h(man)), indent=1))
        return 0
    man = json.loads(Path(a.jobs).read_text())
    if a.worker:
        if not a.machine or not a.workers:
            ap.error("--worker needs --machine and --workers")
        return worker(man, a.machine, a.workers, a.chunks, a.share)
    if a.status:
        print(json.dumps(status(man, a.chunks), indent=1))
        return 0
    if a.verify:
        print(f"{len(verify(man, a.chunks))} chunks verified")
        return 0
    ap.error("one of --prepare, --build, --worker, --status, --verify")


if __name__ == "__main__":
    sys.exit(main())

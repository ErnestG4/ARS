"""Mechanistic-report jobs (reread/H1_MECH_RULE.md §1-§5): manifest, self-describing chunks, worker, verify, status.

  jobs.py --build [--rates RATES.json] --out MECH_JOBS.json      the production manifest (A2's structures; no data)
  jobs.py --worker --jobs M.json --machine NAME --workers W [--block B[,B]] [--job-range A:B] [--share I/N] [--chunks D]
                                                                computes the MISSING chunks of the selection
  jobs.py --verify --jobs M.json [--chunks D]                   every chunk against the manifest; gaps listed
  jobs.py --status --jobs M.json [--chunks D]                   per-block completion and the cost ratio per machine

A job = one cell (e.g. F12.cal, F4.conf.U1, F4.power.1-3.e0.05) on one structure (an A2 stratum, an F4 group, or a
member of the validation subset), with n replicates in chunks of `chunk`. Replicate r has seed words
[base, crc32(tag), session, stratum or group index, r] (blocks.seed_words); tag = the manifest's tag_prefix + cell,
plus '.u<unit>' for a member job.

A chunk is chunks/<job_id>/<r0:05d>__<machine>.npz holding rows, aux and meta (a JSON string: job id, block, cell,
r0, r1, every seed word, the structure sha256, the code sha256, the machine tag and the package versions). It is
written with fixed zip timestamps, so the same seed words give the same bytes. Chunk meta carries NO timing: wall and
CPU seconds go to the sidecar <chunk>.timing.json, which nothing compares. Chunks are not a double-read output: the
cmp'd outputs are the data read's files (read.py).

DRAIN (Correction M4, for changing compute): touch chunks/DRAIN_<machine> and that machine's worker starts no new
chunk, lets its in-flight chunks finish and exits 7; delete the file and rerun the same command to resume. Nothing
computed is lost; a kill loses at most the in-flight chunks (one per worker).

FIRST-WAVE RULE (rule §5, round 84's). Per block, ratio = measured wall seconds / model seconds over the chunks this
run completed; the model is COST_MODEL_S x MACHINE_FACTOR, except that an F4 block's model is the first-wave
measurement once firstwave/<machine>.timing.json records it. The check runs after the block's first wave (its first
`workers` chunks) and at 25%, 50% and 75% of this run's share of the block. Over 1.25: that block's queue is cancelled,
chunks/STOP_<machine>_<block>.json is written, and the worker exits 5 when done. A block with a STOP record is refused.
"""
import argparse
import hashlib
import io
import json
import os
import sys
import time
import zipfile
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import config as CF  # noqa: E402

DEFAULT_CHUNKS = CF.OUT / "chunks"
CODE_FILES = ("reread/h1/mech/config.py", "reread/h1/mech/tables.py", "reread/h1/mech/gen.py", "reread/h1/mech/stats.py",
              "reread/h1/mech/blocks.py", "reread/h1/mech/jobs.py", "reread/h1/mech/gaps.py", "reread/h1/config.py", "reread/h1/data.py",
              "reread/h1/arms.py", "reread/h1/strata.py", "gates/nmin.py", "gates/negatives.py", "gates/power.py",
              "engine/sf.py", "engine/unfold.py", "engine/verdict.py", "engine/farey.py", "engine/contrast.py",
              "engine/protocol.py", "engine/rigidity.py", "engine/refs.py")


def _sha_text(s):
    return hashlib.sha256(s.encode()).hexdigest()


def code_sha(root=CF.ROOT):
    h = hashlib.sha256()
    for rel in CODE_FILES:
        h.update(rel.encode() + b"\0" + (Path(root) / rel).read_bytes())
    return h.hexdigest()


def versions():
    import platform
    import scipy
    return dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__)


# ------------------------------------------------------------------------------------------------------- manifest
def _sha_job(job):
    return _sha_text(json.dumps({k: v for k, v in job.items() if k not in ("job_id", "structure_sha256")},
                                sort_keys=True, default=float))


def _fmt(x):
    return f"{x:g}"


def build_manifest(a2, rates=None, n=None, chunk=CF.CHUNK, tag_prefix=CF.TAG_PREFIX, first_n=None, kind="production",
                   inputs=None, gap_rates=None, kept_code_sha256=None):
    """a2: structures.load_a2(...); rates: {"sid:uid": summary} or None (jobs that need rates are then omitted and
    listed in `omitted_pending_rates`). n: replicate counts per role (default: the rule's)."""
    from reread.h1.mech import structures as SS
    n = dict(dict(cal=CF.N_CAL, val=CF.N_VAL, conf=CF.N_CONF, power=CF.N_POWER, member=CF.N_MEMBER), **(n or {}))
    f12, f4, mem = SS.f12_structures(a2), SS.f4_groups(a2), SS.member_list(a2)
    by12 = {s["struct_id"]: s for s in f12}
    jobs, omitted = {}, []

    def rt(sid, uid):
        return SS.rates_of(rates, sid, uid) if rates is not None and f"{sid}:{uid}" in rates else None

    def rt4(sid, uid):
        """F4 jobs (Correction M4): the unit's rates plus its M4 gap rates; None (job omitted) without both."""
        r = rt(sid, uid)
        if r is None or gap_rates is None or f"{sid}:{uid}" not in gap_rates:
            return None
        return dict(r, gap_rates=gap_rates[f"{sid}:{uid}"]["gap_rates"])

    def add(block, cell, struct, n_, base, needs_rates=False, member=None, **kw):
        sid = struct["session_id"]
        jid = f"{cell}__{struct['struct_id'] if member is None else f's{sid}_u{member}'}"
        if needs_rates and kw.get("rates") is None:
            omitted.append(jid)
            return
        job = dict(job_id=jid, block=block, cell=cell, struct_id=struct["struct_id"], session_id=int(sid),
                   idx=int(struct["idx"]), tag=tag_prefix + cell + ("" if member is None else f".u{member}"),
                   base=int(base), n=int(n_), first_n=first_n, **kw)
        if member is not None:
            job["unit_id"] = int(member)
        job["structure_sha256"] = _sha_job(job)
        jobs[jid] = job

    for s in f12:
        com = dict(feature="F12", counts=s["counts"], f_lo=s["f_lo"], n_bins=s["n_bins"])
        add("F12null", "F12.cal", s, n["cal"], CF.SEED["F12.cal"], gen="poisson", **com)
        add("F12null", "F12.val", s, n["val"], CF.SEED["F12.val"], gen="poisson", **com)
        r_med = rt(s["session_id"], s["medoid"])
        for m in CF.U_DEPTHS:
            add("F12conf", f"F12.conf.U{_fmt(m)}", s, n["conf"], CF.SEED["conf"], True, gen="U", m=m, rates=r_med, **com)
        for k in CF.R_SHAPES:
            add("F12conf", f"F12.conf.R{k}", s, n["conf"], CF.SEED["conf"], gen="renewal", shape=k, **com)
        add("F12conf", "F12.conf.G", s, n["conf"], CF.SEED["conf"], True, gen="G", rates=r_med, **com)
        for e in CF.F1_EPS:
            add("F12power", f"F12.power.F1.e{_fmt(e)}", s, n["power"], CF.SEED["power"], gen="cluster", eps=e, **com)
        for t in CF.F2_TARGETS:
            fp = s["f_p_centres"][repr(t)]
            for d in CF.F2_DEPTHS:
                if fp is None:
                    omitted.append(f"F12.power.F2.t{_fmt(t)}.d{_fmt(d)}__{s['struct_id']} (no testable bin)")
                    continue
                add("F12power", f"F12.power.F2.t{_fmt(t)}.d{_fmt(d)}", s, n["power"], CF.SEED["power"], gen="sinusoid",
                    d=d, f_p=fp, target=t, f_p_bin=s["f_p_bins"][repr(t)], **com)
    for m in mem:
        s = by12[m["stratum"]]
        add("F12member", "F12.member", s, n["member"], CF.SEED["member"], member=m["unit_id"], feature="F12",
            gen="poisson", counts=m["counts"], f_lo=s["f_lo"], n_bins=s["n_bins"])
    by4 = {g["struct_id"]: g for g in f4}
    for g4 in f4:
        r_med = rt4(g4["session_id"], g4["medoid"])
        com = dict(feature="F4", rates=r_med, medoid=g4["medoid"])
        for role in ("cal", "val"):
            base = CF.SEED_F4_M4[f"F4.{role}"]
            add("F4null", f"F4.{role}.poisson", g4, n[role], base, True, gen="poisson", **com)
            add("F4null", f"F4.{role}.gamma4", g4, n[role], base, True, gen="gamma", shape=CF.GAMMA_SHAPE_F4, read="const",
                **com)
            add("F4null", f"F4.{role}.sched", g4, n[role], base, True, gen="sched", **com)
        for m_ in CF.U_DEPTHS:
            add("F4conf", f"F4.conf.U{_fmt(m_)}", g4, n["conf"], CF.SEED_F4_M4["conf"], True, gen="U", m=m_, **com)
        for k in CF.R_SHAPES:
            add("F4conf", f"F4.conf.R{k}", g4, n["conf"], CF.SEED_F4_M4["conf"], True, gen="gamma", shape=k, read="loo",
                **com)
        add("F4conf", "F4.conf.G", g4, n["conf"], CF.SEED_F4_M4["conf"], True, gen="G", **com)
        for (a, q) in CF.F4_FRACS:
            for e in CF.F4_EPS:
                add("F4power", f"F4.power.{a}-{q}.e{_fmt(e)}", g4, n["power"], CF.SEED_F4_M4["power"], True, gen="plant",
                    frac=[a, q], eps=e, **com)
    for m in mem:
        g4 = by4[m["group"]]
        add("F4member", "F4.member", g4, n["member"], CF.SEED_F4_M4["member"], True, member=m["unit_id"], feature="F4",
            gen="sched", rates=rt4(m["session_id"], m["unit_id"]), medoid=g4["medoid"])
    return dict(version=2, kind=kind, correction="M4", kept_code_sha256=kept_code_sha256 or {}, rule=str(CF.RULE.relative_to(CF.ROOT)), rule_commit=CF.RULE_COMMIT,
                tag_prefix=tag_prefix, n=n, chunk=int(chunk), first_n=first_n, inputs=inputs or a2["inputs"],
                cost_model=dict(per_replicate_s=CF.COST_MODEL_S, machine_factor=CF.MACHINE_FACTOR,
                                max_ratio=CF.FIRST_WAVE_MAX_RATIO),
                f12=f12, f4=f4, members=mem, jobs=jobs, omitted_pending_rates=sorted(omitted),
                n_jobs_by_block={b: sum(j["block"] == b for j in jobs.values()) for b in CF.BLOCKS},
                replicates_by_block={b: sum(j["n"] for j in jobs.values() if j["block"] == b) for b in CF.BLOCKS})


def tasks(man, blocks=None, job_range=None):
    """Every chunk (job_id, r0, r1) of the selected blocks, round-robin across the selection's jobs. job_range 'A:B'
    indexes the selection's jobs sorted by id."""
    sel = sorted(j for j, v in man["jobs"].items() if blocks is None or v["block"] in blocks)
    if job_range:
        a, _, b = job_range.partition(":")
        sel = sel[int(a or 0):(int(b) if b else None)]
    per = [[(j, r0, min(man["jobs"][j]["n"], r0 + man["chunk"])) for r0 in range(0, man["jobs"][j]["n"], man["chunk"])]
           for j in sel]
    out = []
    for i in range(max((len(x) for x in per), default=0)):
        out += [x[i] for x in per if i < len(x)]
    return out


def share_of(all_tasks, share):
    res, n = share.split("/")
    n = int(n)
    keep = set()
    for part in res.split(","):
        a, _, b = part.partition("-")
        keep |= set(range(int(a), int(b or a) + 1))
    if not keep or max(keep) >= n:
        raise ValueError(f"share {share!r}: residues must lie in 0..{n - 1}")
    return [t for k, t in enumerate(all_tasks) if k % n in keep]


# --------------------------------------------------------------------------------------------------------- chunks
def chunk_path(chunks, jid, r0, machine):
    return Path(chunks) / jid / f"{r0:05d}__{machine}.npz"


def parse_name(p):
    head, machine = Path(p).name[:-4].split("__", 1)
    return Path(p).parent.name, int(head), machine


def save_npz(path, **arrays):
    """np.savez with fixed member timestamps and order: identical arrays give identical bytes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED) as zf:
        for k in sorted(arrays):
            buf = io.BytesIO()
            np.lib.format.write_array(buf, np.asanyarray(arrays[k]), allow_pickle=False)
            zi = zipfile.ZipInfo(k + ".npy", date_time=(1980, 1, 1, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, buf.getvalue())
    os.replace(tmp, path)


def chunk_arrays(job, r0, r1, machine, csha, env):
    """The chunk's content (pure). Returns dict(rows, aux, meta)."""
    from reread.h1.mech import blocks as BK
    rows, aux, words = [], [], []
    for r in range(r0, r1):
        row, ax = BK.compute_rep(job, r)
        rows.append(row)
        aux.append(ax)
        words.append(BK.seed_words(job, r))
    meta = dict(job_id=job["job_id"], block=job["block"], cell=job["cell"], r0=int(r0), r1=int(r1), seed_words=words,
                structure_sha256=job["structure_sha256"], code_sha256=csha, machine=machine, environment=env)
    return dict(rows=np.array(rows, float), aux=np.array(aux, float), meta=np.array(json.dumps(meta, sort_keys=True)))


def compute_chunk(args):
    """Worker task: one chunk (atomic write) and its timing sidecar. Returns (meta, timing)."""
    job, r0, r1, machine, chunks, env, csha = args
    from gates import common as C
    C.cap_memory(CF.WORKER_GB)
    t0, c0 = time.perf_counter(), time.process_time()
    arr = chunk_arrays(job, r0, r1, machine, csha, env)
    p = chunk_path(chunks, job["job_id"], r0, machine)
    save_npz(p, **arr)
    timing = dict(job_id=job["job_id"], block=job["block"], r0=r0, r1=r1, machine=machine,
                  wall_s=time.perf_counter() - t0, cpu_s=time.process_time() - c0)
    p.with_name(p.name[:-4] + ".timing.json").write_text(json.dumps(timing) + "\n")
    return json.loads(str(arr["meta"])), timing


def read_chunk(p):
    with np.load(p) as z:
        return json.loads(str(z["meta"])), z["rows"].copy(), z["aux"].copy()


def verify(man, chunks, load_rows=False):
    """Index every chunk under `chunks`, each verified against the manifest; raises on any disagreement or duplicate.
    Returns {(job_id, r0): dict(path, meta[, rows, aux])}."""
    from reread.h1.mech import blocks as BK
    files = sorted(p for p in Path(chunks).glob("*/*.npz"))
    seen = {}
    for p in files:
        key = parse_name(p)[:2]
        if key in seen:
            raise RuntimeError(f"duplicate chunk {key}: {seen[key]} and {p}")
        seen[key] = p
    csha = man.get("code_sha256")
    kept = man.get("kept_code_sha256", {})        # Correction M4: {block: [pre-M4 code sha]} for gap-independent blocks
    idx = {}
    for p in files:
        jid, r0, machine = parse_name(p)
        job = man["jobs"].get(jid)
        if job is None:
            raise RuntimeError(f"{p}: job {jid} is not in the manifest")
        meta, rows, aux = read_chunk(p)
        r1 = min(job["n"], r0 + man["chunk"])
        if r0 % man["chunk"] or r0 >= job["n"]:
            raise RuntimeError(f"{p}: r0 {r0} is not a chunk start of {jid}")
        want = dict(job_id=jid, block=job["block"], cell=job["cell"], r0=r0, r1=r1, machine=machine,
                    structure_sha256=job["structure_sha256"], seed_words=[BK.seed_words(job, r) for r in range(r0, r1)])
        if csha and meta.get("code_sha256") not in kept.get(job["block"], []):
            want["code_sha256"] = csha
        bad = {k: (meta.get(k), v) for k, v in want.items() if meta.get(k) != v}
        if rows.shape != (r1 - r0, BK.row_width(job)) or aux.shape != (r1 - r0, BK.N_AUX):
            bad["shape"] = (rows.shape, aux.shape)
        if bad:
            raise RuntimeError(f"{p}: chunk disagrees with the manifest: {bad}")
        idx[(jid, r0)] = dict(path=str(p), meta=meta, **(dict(rows=rows, aux=aux) if load_rows else {}))
    return idx


def missing(man, idx, blocks=None):
    return [(j, r0) for j, r0, _ in tasks(man, blocks) if (j, r0) not in idx]


def job_rows(man, idx, jid):
    """All rows of a complete job, in replicate order (raises on a gap)."""
    job = man["jobs"][jid]
    parts, auxs = [], []
    for r0 in range(0, job["n"], man["chunk"]):
        if (jid, r0) not in idx:
            raise RuntimeError(f"job {jid}: chunk r0={r0} missing")
        e = idx[(jid, r0)]
        if "rows" not in e:
            _, rows, aux = read_chunk(e["path"])
        else:
            rows, aux = e["rows"], e["aux"]
        parts.append(rows)
        auxs.append(aux)
    return np.concatenate(parts), np.concatenate(auxs)


# --------------------------------------------------------------------------------------------------------- worker
def firstwave_models(chunks, machine):
    """F4 blocks: the first-wave measurement replaces the model (rule §5). Since Correction M4 a block entry may carry
    per-cell points [[rate, s_per_rep, job_id], ...]: a job's model is then interpolated in its rate."""
    p = Path(chunks).parent / "firstwave" / f"{machine}.timing.json"
    if not p.exists():
        return {}
    fw = json.loads(p.read_text())
    out = {b: dict(mean=v["measured_s_per_rep"], cells={c: cv["points"] for c, cv in v.get("cells", {}).items()
                                                         if isinstance(cv, dict) and "points" in cv})
           for b, v in fw.get("blocks", {}).items() if b in CF.F4_BLOCKS and v.get("measured_s_per_rep")}
    if fw.get("machine_factor_measured") is not None:
        out["_machine_factor"] = fw["machine_factor_measured"]
    return out


def model_s_per_rep(man, block, machine, fw=None, job=None):
    if fw and block in fw:
        e = fw[block]
        if not isinstance(e, dict):
            return e
        if job is not None and job["cell"] in e["cells"]:
            from reread.h1.mech import firstwave as FW
            return FW.cell_model(e["cells"][job["cell"]], FW.job_rate(job))
        return e["mean"]
    cm = man["cost_model"]
    fac = cm["machine_factor"][machine]
    if fac is None:                                   # Correction M4: measured by the machine's own first wave
        fac = (fw or {}).get("_machine_factor")
        if fac is None:
            raise SystemExit(f"machine {machine!r}: its factor is measured by its first wave, which has not run")
    return cm["per_replicate_s"][block] * fac


def worker(man, machine, workers, chunks=DEFAULT_CHUNKS, blocks=None, job_range=None, share="0/1",
           compute=compute_chunk):
    from gates import common as C
    chunks = Path(chunks)
    if machine not in man["cost_model"]["machine_factor"]:
        raise SystemExit(f"machine {machine!r} has no cost-model factor entry")
    blocks = list(blocks or CF.BLOCKS)
    stopped = [b for b in blocks if (chunks / f"STOP_{machine}_{b}.json").exists()]
    if stopped:
        print(f"REFUSED for blocks {stopped}: STOP records exist (removing one is a human decision)", file=sys.stderr)
        blocks = [b for b in blocks if b not in stopped]
        if not blocks:
            return 6
    man = dict(man, code_sha256=code_sha())
    done = verify(man, chunks)
    mine = share_of(tasks(man, blocks, job_range), share)
    todo = [t for t in mine if (t[0], t[1]) not in done]
    blk = lambda t: man["jobs"][t[0]]["block"]  # noqa: E731
    share_n = {b: sum(blk(t) == b for t in mine) for b in blocks}
    before = {b: share_n[b] - sum(blk(t) == b for t in todo) for b in blocks}
    cps = {b: list(CF.CHECKPOINTS) for b in blocks}   # M10: checkpoints are fractions of this launch's to-do
    fw = firstwave_models(chunks, machine)
    acc = {b: [0.0, 0.0, 0] for b in blocks}
    stops = {}
    env, csha = versions(), man["code_sha256"]
    pending = {}
    queue = list(todo)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        drain = chunks / f"DRAIN_{machine}"
        drained = []

        def submit():
            if drain.exists():                         # graceful stop: in-flight chunks finish, nothing new starts
                if not drained:
                    drained.append(True)
                    print(f"DRAIN: {drain} present; finishing {len(pending)} in-flight chunks", file=sys.stderr, flush=True)
                return
            while queue:
                t = queue.pop(0)
                if blk(t) in stops:
                    continue
                job = man["jobs"][t[0]]
                pending[ex.submit(compute, (job, t[1], t[2], machine, str(chunks), env, csha))] = t
                return
        for _ in range(workers):
            submit()
        while pending:
            fin, _ = wait(list(pending), return_when=FIRST_COMPLETED)
            for f in fin:
                t = pending.pop(f)
                if f.cancelled():
                    continue
                b = blk(t)
                meta, timing = f.result()
                a = acc[b]
                a[0] += timing["cpu_s" if machine in CF.CPU_TIMED_MACHINES else "wall_s"]
                a[1] += model_s_per_rep(man, b, machine, fw, man["jobs"][t[0]]) * (t[2] - t[1])
                a[2] += 1
                ratio = a[0] / a[1]
                hit = "first wave" if a[2] == workers else None
                frac = a[2] / max(share_n[b] - before[b], 1)
                while cps[b] and frac >= cps[b][0]:
                    hit = f"{int(cps[b].pop(0) * 100)}% complete"
                if hit:
                    print(json.dumps(dict(block=b, checkpoint=hit, ratio=round(ratio, 3), done=before[b] + a[2],
                                          of=share_n[b])), flush=True)
                    if ratio > man["cost_model"]["max_ratio"] and b not in stops:
                        stops[b] = dict(machine=machine, block=b, checkpoint=hit, ratio=ratio, measured_s=a[0],
                                        model_s=a[1], chunks_this_run=a[2], max_ratio=man["cost_model"]["max_ratio"])
                        for g_, tt in list(pending.items()):
                            if blk(tt) == b:
                                g_.cancel()
                submit()
    for b, rec in stops.items():
        p = chunks / f"STOP_{machine}_{b}.json"
        p.write_text(json.dumps(rec, indent=1) + "\n")
        print(f"STOPPED (first-wave rule): {json.dumps(rec)}", file=sys.stderr)
    if stops:
        return 5
    return 7 if drained else 0


def status(man, chunks=DEFAULT_CHUNKS):
    idx = verify(man, chunks)
    out = {}
    for b in CF.BLOCKS:
        tl = tasks(man, [b])
        reps = sum(r1 - r0 for _, r0, r1 in tl)
        got = sum(r1 - r0 for j, r0, r1 in tl if (j, r0) in idx)
        out[b] = dict(replicates_done=got, replicates_total=reps, chunks_missing=sum((j, r0) not in idx for j, r0, _ in tl))
    by_m = {}
    for p in Path(chunks).glob("*/*.timing.json"):
        t = json.loads(p.read_text())
        d = by_m.setdefault(t["machine"], {}).setdefault(t["block"], [0.0, 0])
        d[0] += t["wall_s"]
        d[1] += t["r1"] - t["r0"]
    def _m(b, m):
        e = model_s_per_rep(man, b, m, firstwave_models(chunks, m)) if m in man["cost_model"]["machine_factor"] else None
        return e

    cost = {m: {b: dict(s_per_rep=v[0] / v[1], model=_m(b, m),
                        ratio=(v[0] / v[1] / _m(b, m)) if _m(b, m) else None)
                for b, v in d.items()} for m, d in by_m.items()}
    return dict(blocks=out, cost=cost, stop_records=sorted(p.name for p in Path(chunks).glob("STOP_*.json")))


def load_manifest(p):
    return json.loads(Path(p).read_text())


def write_manifest(man, out):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(man, indent=1, sort_keys=True, default=float) + "\n")


def main():
    ap = argparse.ArgumentParser()
    for f in ("--build", "--worker", "--verify", "--status"):
        ap.add_argument(f, action="store_true")
    ap.add_argument("--rates", help="--build: the rates file (structures.py --prepare-rates; BUILD_NOTES Q1)")
    ap.add_argument("--gap-rates", help="--build: the M4 gap-rates file (structures.py --prepare-gap-rates)")
    ap.add_argument("--keep-f12-code-sha", help="--build: the pre-M4 code sha whose F1/F2 chunks are kept (M4)")
    ap.add_argument("--structures", default=str(CF.A2_STRUCTURES))
    ap.add_argument("--a2-jobs", default=str(CF.A2_JOBS))
    ap.add_argument("--out")
    ap.add_argument("--jobs", default=str(CF.OUT / "MECH_JOBS.json"))
    ap.add_argument("--machine")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--block", help="comma-separated blocks (default all): " + ",".join(CF.BLOCKS))
    ap.add_argument("--job-range", help="A:B over the selection's jobs sorted by id")
    ap.add_argument("--share", default="0/1")
    ap.add_argument("--chunks", default=str(DEFAULT_CHUNKS))
    a = ap.parse_args()
    if a.build:
        from reread.h1.mech import structures as SS
        a2 = SS.load_a2(a.structures, a.a2_jobs)
        SS.check_void()
        rates = json.loads(Path(a.rates).read_text())["rates"] if a.rates else None
        gr = json.loads(Path(a.gap_rates).read_text())["gap_rates"] if a.gap_rates else None
        kept = ({b: [a.keep_f12_code_sha] for b in CF.BLOCKS if b.startswith("F12")} if a.keep_f12_code_sha else None)
        man = build_manifest(a2, rates, gap_rates=gr, kept_code_sha256=kept)
        if a.rates:
            man["inputs"]["rates"], man["inputs"]["rates_sha256"] = a.rates, SS.sha_file(a.rates)
        if a.gap_rates:
            man["inputs"]["gap_rates"], man["inputs"]["gap_rates_sha256"] = a.gap_rates, SS.sha_file(a.gap_rates)
        write_manifest(man, a.out or a.jobs)
        print(json.dumps(dict(jobs=len(man["jobs"]), by_block=man["n_jobs_by_block"],
                              replicates=man["replicates_by_block"], omitted=len(man["omitted_pending_rates"])), indent=1))
        return 0
    man = load_manifest(a.jobs)
    blocks = a.block.split(",") if a.block else None
    if a.worker:
        if not a.machine or not a.workers:
            ap.error("--worker needs --machine and --workers")
        return worker(man, a.machine, a.workers, a.chunks, blocks, a.job_range, a.share)
    if a.verify:
        man = dict(man, code_sha256=code_sha())
        idx = verify(man, a.chunks)
        gaps = missing(man, idx, blocks)
        print(json.dumps(dict(chunks_verified=len(idx), missing=len(gaps), first_missing=gaps[:5])))
        return 0 if not gaps else 1
    if a.status:
        print(json.dumps(status(man, a.chunks), indent=1))
        return 0
    ap.error("one of --build, --worker, --verify, --status")


if __name__ == "__main__":
    sys.exit(main())

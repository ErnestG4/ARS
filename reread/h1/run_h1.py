"""The H1 re-read orchestrator (reread/H1_RULE.md).

  run_h1.py                 preflight, then read 1 and read 2 (two separate processes, sequential), compare, publish
  run_h1.py --preflight     the refusal checks only
  run_h1.py --read N        one read (called by the orchestrator in a fresh process): A0 gate first (stop and attribute
                            on failure), then A0b, A1, A2 per unit with per-unit checkpoints, then the statistics
  run_h1.py --compare D1 D2 the double-read comparator

Refuses (exit 2, nothing computed) unless: gates/SEAL.json exists; reread/H1_RULE.md is tracked, clean, and last
committed in a descendant of the seal commit; the rule text carries the sealed numbers; engine/*.py match the sha256
in SEAL.json; reread/h1/ has no uncommitted change; the interpreter and versions are the rule's pinned environment.

Outputs: reread/results/H1/read{1,2}/... (each read complete on its own), then, if the reads are bit-identical,
reread/results/H1/<arm>/... (copied from read 1) and reread/results/H1/result.json. A read that differs is void.
"""
import argparse
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import config as CF  # noqa: E402

HERE = Path(__file__).resolve()


class Refusal(RuntimeError):
    pass


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------------ preflight
def preflight(root=CF.ROOT, check_env=True, check_code=True):
    root = Path(root)
    seal_p, rule_p = root / "gates" / "SEAL.json", root / "reread" / "H1_RULE.md"
    if not seal_p.exists():
        raise Refusal("gates/SEAL.json does not exist: the spec is not sealed")
    seal = json.loads(seal_p.read_text())
    if not rule_p.exists():
        raise Refusal("reread/H1_RULE.md does not exist (the draft is not the rule)")
    if _git(root, "ls-files", "--error-unmatch", "reread/H1_RULE.md").returncode:
        raise Refusal("reread/H1_RULE.md is not committed")
    if _git(root, "status", "--porcelain", "--", "reread/H1_RULE.md").stdout.strip():
        raise Refusal("reread/H1_RULE.md has uncommitted changes")
    if _git(root, "status", "--porcelain", "--", "gates/SEAL.json").stdout.strip():
        raise Refusal("gates/SEAL.json is not committed as it stands")
    rule_commit = _git(root, "log", "-1", "--format=%H", "--", "reread/H1_RULE.md").stdout.strip()
    sc = seal.get("sealed_at_commit", "")
    if not sc or _git(root, "merge-base", "--is-ancestor", sc, rule_commit).returncode or sc == rule_commit:
        raise Refusal(f"the rule's commit {rule_commit[:12]} is not after the seal commit {sc[:12]}")
    txt = rule_p.read_text()
    for need in ("4,000", "10,000", "20261023"):
        if need not in txt:
            raise Refusal(f"the committed rule does not carry the sealed value {need!r}")
    for rel, h in seal.get("engine", {}).items():
        if not (root / rel).exists() or _sha(root / rel) != h:
            raise Refusal(f"{rel} differs from the sealed engine")
    if check_code and _git(root, "status", "--porcelain", "--", "reread/h1").stdout.strip():
        raise Refusal("reread/h1/ has uncommitted changes: the read code must be committed before it runs")
    env = environment()
    if check_env:
        bad = {k: (env.get(k), v) for k, v in CF.PINNED_ENV.items() if env.get(k) != v}
        if sys.executable != CF.PINNED_PYTHON:
            bad["executable"] = (sys.executable, CF.PINNED_PYTHON)
        if bad:
            raise Refusal(f"not the pinned environment: {bad}")
    return dict(seal_commit=sc, rule_commit=rule_commit, rule_sha256=_sha(rule_p), seal_sha256=_sha(seal_p),
                d30_fallback=CF.d30_fallback(seal), uncertified=seal.get("uncertified", []),
                code_commit=_git(root, "log", "-1", "--format=%H", "--", "reread/h1").stdout.strip(), environment=env)


def environment():
    import platform
    import numpy
    import pandas
    import scipy
    import mpmath
    out = {"python": platform.python_version(), "numpy": numpy.__version__, "scipy": scipy.__version__,
           "pandas": pandas.__version__, "mpmath": mpmath.__version__, "machine": platform.node(),
           "executable": sys.executable}
    try:
        import pynwb
        out["pynwb"] = pynwb.__version__
    except ImportError:
        out["pynwb"] = None
    return out


# ---------------------------------------------------------------------------------------------------- JSON output
def jsonable(o):
    import numpy as np
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    return o


def write_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(jsonable(obj), indent=1, sort_keys=True) + "\n")
    os.replace(tmp, p)


# ------------------------------------------------------------------------------------------------- double read
def _ulps(a, b):
    ia, ib = (struct.unpack("<q", struct.pack("<d", float(v)))[0] for v in (a, b))
    ia, ib = (i if i >= 0 else -(1 << 63) - i for i in (ia, ib))
    return abs(ia - ib)


def _first_diff(a, b, path=""):
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return dict(path=path, a=repr(a)[:80], b=repr(b)[:80], kind="type")
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return dict(path=f"{path}/{k}", kind="key missing")
            d = _first_diff(a[k], b[k], f"{path}/{k}")
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return dict(path=path, kind="length", a=len(a), b=len(b))
        for i, (x, y) in enumerate(zip(a, b)):
            d = _first_diff(x, y, f"{path}[{i}]")
            if d:
                return d
        return None
    if isinstance(a, float) or isinstance(b, float):
        fa, fb = float(a), float(b)
        if (math.isnan(fa) and math.isnan(fb)) or struct.pack("<d", fa) == struct.pack("<d", fb):
            return None
        return dict(path=path, a=fa, b=fb, kind="float", ulps=_ulps(fa, fb))
    return None if a == b else dict(path=path, a=repr(a)[:80], b=repr(b)[:80], kind="value")


def compare_reads(d1, d2, ignore_suffixes=(".log", ".tmp")):
    """Bit-identity of two read directories: same relative file set, same bytes. Where bytes differ, the first
    differing leaf of a JSON file is located (with its distance in ulps). Logs carry wall-clock lines and are not
    outputs."""
    d1, d2 = Path(d1), Path(d2)

    def files(d):
        return {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and not p.name.endswith(ignore_suffixes)}

    f1, f2 = files(d1), files(d2)
    out = dict(identical=True, n_files=len(f1 | f2), only_in_1=sorted(f1 - f2), only_in_2=sorted(f2 - f1), differ=[])
    for rel in sorted(f1 & f2):
        b1, b2 = (d1 / rel).read_bytes(), (d2 / rel).read_bytes()
        if b1 == b2:
            continue
        row = dict(file=rel)
        if rel.endswith(".json"):
            try:
                row["first_diff"] = _first_diff(json.loads(b1), json.loads(b2))
            except ValueError:
                pass
        out["differ"].append(row)
    out["identical"] = not (out["only_in_1"] or out["only_in_2"] or out["differ"])
    return out


# --------------------------------------------------------------------------------------------------------- a read
def _unit_task(args):
    from gates import common as C
    C.cap_memory(CF.WORKER_GB)
    from reread.h1 import arms
    path, sid, uid, trials, labels, n_min, d30, load_rec = args
    if Path(path).exists():
        return path
    write_json(path, arms.unit_record(sid, uid, trials, labels, n_min, d30, load_rec))
    return path


def default_workers():
    from gates import common as C
    return max(1, min((os.cpu_count() or 2) - 1, int(C.mem_available_gb() / (CF.WORKER_GB + 0.5))))


def run_read(n, out_root=CF.RESULTS, workers=None, data_root=CF.ALLEN_CACHE, banked_dir=CF.BANKED_DIR,
             stimulus_dir=CF.STIMULUS):
    from reread.h1 import data as D
    pre = preflight()
    rd = Path(out_root) / f"read{n}"
    rd.mkdir(parents=True, exist_ok=True)
    write_json(rd / "preflight.json", pre)
    # A0 first, as a gate: stop and attribute before any other arm
    r = subprocess.run([sys.executable, str(HERE.parent / "a0_reproduce.py"), "--run", "--out", str(rd / "A0"),
                        "--data-root", str(data_root), "--banked-dir", str(banked_dir)],
                       env=dict(os.environ, **CF.THREAD_ENV))
    if r.returncode:
        write_json(rd / "STOPPED.json", dict(stopped_at="A0", returncode=r.returncode,
                                             attribution=str(rd / "A0" / "attribution.json")))
        return 3
    n_min = CF.read_nmin()
    units, brec = D.load_banked(banked_dir)
    _, srec = D.load_sessions_csv(Path(data_root) / CF.SESSIONS_CSV.name)
    man = D.manifest(Path(stimulus_dir) / "MANIFEST.json")
    inputs = dict(banked=brec, sessions_csv=srec, presentations={}, nwb={})
    workers = workers or default_workers()
    jobs = []
    for sid in CF.SESSIONS:
        uids = units.loc[units["session_id"] == sid, "unit_id"].astype(int).tolist()
        pres, prec = D.load_presentations(sid, stimulus_dir, man)
        inputs["presentations"][sid] = prec
        todo = [u for u in uids if not (rd / "units" / str(sid) / f"{u}.json").exists()]
        if not todo:
            continue
        nwb = Path(data_root) / f"session_{sid}" / f"session_{sid}.nwb"
        spikes, nrec = D.load_spikes(nwb, todo, man[f"session_{sid}"]["nwb_sha256"])
        inputs["nwb"][sid] = nrec
        for u in todo:
            trials, labels, lrec = D.presentation_trials(spikes[u], pres)
            jobs.append((str(rd / "units" / str(sid) / f"{u}.json"), sid, u, trials, labels, n_min,
                         pre["d30_fallback"], lrec))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(_unit_task, jobs, chunksize=1))
    records = [json.loads((rd / "units" / str(s) / f"{u}.json").read_text())
               for s, u in units[["session_id", "unit_id"]].itertuples(index=False)]
    import pandas as pd
    a0 = pd.read_parquet(rd / "A0" / CF.BANKED_ARS)
    a0 = a0[a0["condition"] == CF.LEGACY_CONDITION][["session_id", "unit_id", "ks_gue_med"]]
    summary = assemble(units.drop(columns=["ks_gue_med"]).merge(a0, on=["session_id", "unit_id"], how="left"),
                       records, n_min=n_min)
    summary["inputs"] = {k: v for k, v in inputs.items() if k != "nwb"}      # nwb shas: identical across reads
    summary["preflight"] = pre
    for arm in CF.ARMS:
        write_json(rd / arm / "result.json", summary["arms"][arm])
    write_json(rd / "summary.json", {k: v for k, v in summary.items() if k != "arms"})
    return 0


def assemble(units, records, n_min, B=CF.B):
    """Per-unit records -> the per-arm reads, the readable-subset reports, secondaries, mechanistic report and the
    attribution. `units`: session_id, unit_id, osi, mean_rate, ks_gue_med (A0, reproduced)."""
    import numpy as np
    import pandas as pd
    from reread.h1 import stats as S
    by = {(r["session_id"], r["unit_id"]): r for r in records}
    df = units.copy()
    get = lambda arm, k: [by[(int(s), int(u))][arm].get(k, np.nan) if (int(s), int(u)) in by else np.nan  # noqa: E731
                          for s, u in zip(df["session_id"], df["unit_id"])]
    df["ks_gue_A0b"] = pd.to_numeric(pd.Series(get("A0b", "ks_gue")), errors="coerce").to_numpy()
    df["ks_gue_A1"] = pd.to_numeric(pd.Series(get("A1", "ks_gue")), errors="coerce").to_numpy()
    df["readable_A2"] = [bool(x) if isinstance(x, bool) else False for x in get("A2", "readable")]
    dg = pd.to_numeric(pd.Series(get("A2", "d_GUE")), errors="coerce").to_numpy()
    df["d_GUE"] = np.where(df["readable_A2"], dg, np.nan)
    df["cv2"] = pd.to_numeric(pd.Series(get("secondary", "cv2")), errors="coerce").to_numpy()
    df["rate_var"] = pd.to_numeric(pd.Series(get("secondary", "rate_var")), errors="coerce").to_numpy()
    col = {"A0": "ks_gue_med", "A0b": "ks_gue_A0b", "A1": "ks_gue_A1", "A2": "d_GUE"}
    n_read = df[df["readable_A2"]].groupby("session_id").size().reindex(list(CF.SESSIONS), fill_value=0)
    a2_sessions = tuple(int(s) for s, k in n_read.items() if k >= CF.A2_MIN_READABLE_UNITS)
    arms, holds = {}, {}
    sub = df[df["readable_A2"]]
    for arm in CF.ARMS:
        if arm == "A2":
            res = S.read_arm(sub, col[arm], session_set=a2_sessions, agree_set=a2_sessions, B=B)
            res["sessions_underpowered"] = [int(s) for s in CF.SESSIONS if s not in a2_sessions]
        else:
            res = S.read_arm(df, col[arm], B=B)
            res["on_A2_readable_subset"] = S.read_arm(sub, col[arm], session_set=a2_sessions,
                                                      agree_set=a2_sessions, B=B)
        res["secondary"] = S.secondary(sub if arm == "A2" else df, col[arm],
                                       sessions=a2_sessions if arm == "A2" else CF.SESSIONS)
        res["per_unit"] = df[["session_id", "unit_id", col[arm], CF.DESCRIPTOR, CF.CONTROL]].rename(
            columns={col[arm]: CF.STATISTIC[arm]}).to_dict("records")
        if arm == "A2":
            labels = [by[(int(s), int(u))]["A2"].get("label") if (int(s), int(u)) in by else None
                      for s, u in zip(df["session_id"], df["unit_id"])]
            res["labels_descriptive"] = {str(k): int(v) for k, v in pd.Series(labels).value_counts(dropna=False).items()}
            res["readable_units_per_session"] = {int(k): int(v) for k, v in n_read.items()}
        arms[arm] = res
        holds[arm] = res["decision"]["holds"]
    return dict(arms=arms, holds=holds, attribution=S.attribution(holds), n_min=int(n_min), a2_sessions=list(a2_sessions),
                mechanistic=dict(readable=S.mechanistic(df, records, True), all_with_segments=S.mechanistic(df, records, False)),
                refusals=dict(A1_conditions_refused=sum(len(r["A1"].get("unfold", {}).get("conditions_refused", {}))
                                                       for r in records),
                              A2_refused=sum(1 for r in records if r["A2"].get("label") == "REFUSED"),
                              A2_lattice_detector_inert=sum(1 for r in records if r["A2"].get("lattice_inert")),
                              A2_readable_with_lattice_inert=sum(1 for r in records if r["A2"].get("lattice_inert")
                                                                 and r["A2"].get("readable"))))


# ----------------------------------------------------------------------------------------------------------- main
def orchestrate(out_root=CF.RESULTS, workers=None):
    pre = preflight()
    out_root = Path(out_root)
    rcs = {}
    for n in (1, 2):
        args = [sys.executable, str(HERE), "--read", str(n), "--out-root", str(out_root)]
        if workers:
            args += ["--workers", str(workers)]
        rcs[n] = subprocess.run(args, env=dict(os.environ, **CF.THREAD_ENV)).returncode
        if rcs[n] == 3:
            write_json(out_root / "result.json", dict(outcome="STOPPED_AT_A0", preflight=pre,
                                                       attribution=str(out_root / f"read{n}" / "A0" / "attribution.json")))
            return 3
        if rcs[n]:
            raise SystemExit(f"read {n} exited {rcs[n]}")
    cmp = compare_reads(out_root / "read1", out_root / "read2")
    if not cmp["identical"]:
        write_json(out_root / "result.json", dict(outcome="VOID", reason="the two reads are not bit-identical",
                                                   compare=cmp, preflight=pre))
        return 4
    for arm in CF.ARMS:
        shutil.rmtree(out_root / arm, ignore_errors=True)
        shutil.copytree(out_root / "read1" / arm, out_root / arm)
    summ = json.loads((out_root / "read1" / "summary.json").read_text())
    write_json(out_root / "result.json", dict(outcome="READ", holds=summ["holds"], attribution=summ["attribution"],
                                               compare=dict(identical=True, n_files=cmp["n_files"]), preflight=pre,
                                               a2_sessions=summ["a2_sessions"], n_min=summ["n_min"]))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--read", type=int, choices=(1, 2))
    ap.add_argument("--compare", nargs=2)
    ap.add_argument("--out-root", default=str(CF.RESULTS))
    ap.add_argument("--workers", type=int)
    a = ap.parse_args()
    try:
        if a.preflight:
            print(json.dumps(jsonable(preflight()), indent=1))
            return 0
        if a.compare:
            c = compare_reads(*a.compare)
            print(json.dumps(c, indent=1))
            return 0 if c["identical"] else 4
        if a.read:
            return run_read(a.read, a.out_root, a.workers)
        return orchestrate(a.out_root, a.workers)
    except Refusal as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

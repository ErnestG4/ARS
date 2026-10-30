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
    amend = engine_amendments(root)
    for rel, h in seal.get("engine", {}).items():
        if not (root / rel).exists():
            raise Refusal(f"{rel} differs from the sealed engine (missing)")
        cur = _sha(root / rel)
        if cur != h and not any(a.get("file") == rel and a.get("sealed_sha256") == h and a.get("amended_sha256") == cur
                                for a in amend):
            raise Refusal(f"{rel} differs from the sealed engine and no committed entry in "
                          f"gates/SEAL_AMENDMENTS.json records this change")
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


def engine_amendments(root):
    """Post-seal engine amendments, as recorded by the caller in a COMMITTED gates/SEAL_AMENDMENTS.json:
    {"amendments": [{"file", "sealed_sha256", "amended_sha256", "rule", "commit"}]}. An uncommitted file counts as none."""
    p = Path(root) / "gates" / "SEAL_AMENDMENTS.json"
    if not p.exists() or _git(root, "ls-files", "--error-unmatch", "gates/SEAL_AMENDMENTS.json").returncode \
            or _git(root, "status", "--porcelain", "--", "gates/SEAL_AMENDMENTS.json").stdout.strip():
        return []
    return json.loads(p.read_text()).get("amendments", [])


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
    path, sid, uid, trials, labels, load_rec = args
    if not Path(path).exists():
        write_json(path, arms.unit_record(sid, uid, trials, labels, load_rec))
    return path


_NO_CAL = dict(source_job=None, f_lo=None)


def _refuse_cal(*a, **k):
    raise RuntimeError("a unit at or above N_min has no assembled calibration: the calibration table is incomplete")


def _a2_task(args):
    from gates import common as C
    C.cap_memory(CF.WORKER_GB)
    from reread.h1 import arms
    path, sid, uid, trials, labels, n_min, d30, cal_entry = args
    if not Path(path).exists():
        if cal_entry is _NO_CAL or (isinstance(cal_entry, dict) and cal_entry.get("source_job") is None):
            rec = arms.unit_record_a2(sid, uid, trials, labels, n_min, d30, calibrate_fn=_refuse_cal)
        elif cal_entry is None:                     # per-unit calibration computed here (Amendment 1 path)
            rec = arms.unit_record_a2(sid, uid, trials, labels, n_min, d30)
        else:                                       # Amendment 3: the assembled shared / own calibration
            from reread.h1 import a2_assemble as AS
            vcal = cal_entry.get("verdict_gue") if cal_entry.get("verdict") == "own" else None
            rec = arms.unit_record_a2(sid, uid, trials, labels, n_min, d30,
                                      calibrate_fn=AS.calibrate_fn_from({f"{sid}:{uid}": cal_entry}),
                                      f_lo_cal=cal_entry["f_lo"], verdict_cal=vcal)
            rec["calibration_source"] = cal_entry["source_job"]
            rec["verdict_assignment"] = cal_entry.get("verdict", "labels calibration")
            if cal_entry.get("labels_note"):
                rec["labels_note"] = cal_entry["labels_note"]
        write_json(path, rec)
    return path


def default_workers():
    from gates import common as C
    return max(1, min((os.cpu_count() or 2) - 1, int(C.mem_available_gb() / (CF.WORKER_GB + 0.5))))


def run_read(n, out_root=CF.RESULTS, workers=None, data_root=CF.ALLEN_CACHE, banked_dir=CF.BANKED_DIR,
             stimulus_dir=CF.STIMULUS, with_a2=False, a2_calibrations=None):
    """One read. A2 runs only with with_a2 (Amendment 1: A2 waits for Will's decision on its cost); before any A2
    compute the D23 pass probability is checked (arms.d23_check raises below 0.95)."""
    from reread.h1 import arms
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
    d23 = arms.d23_check() if with_a2 else None
    cal_table = json.loads(Path(a2_calibrations).read_text()) if a2_calibrations else None
    units, brec = D.load_banked(banked_dir)
    _, srec = D.load_sessions_csv(Path(data_root) / CF.SESSIONS_CSV.name)
    man = D.manifest(Path(stimulus_dir) / "MANIFEST.json")
    inputs = dict(banked=brec, sessions_csv=srec, presentations={})
    workers = workers or default_workers()
    jobs, jobs_a2 = [], []
    for sid in CF.SESSIONS:
        uids = units.loc[units["session_id"] == sid, "unit_id"].astype(int).tolist()
        pres, prec = D.load_presentations(sid, stimulus_dir, man)
        inputs["presentations"][sid] = prec
        p_base = {u: rd / "units" / str(sid) / f"{u}.json" for u in uids}
        p_a2 = {u: rd / "units_a2" / str(sid) / f"{u}.json" for u in uids}
        todo = [u for u in uids if not p_base[u].exists() or (with_a2 and not p_a2[u].exists())]
        if not todo:
            continue
        nwb = Path(data_root) / f"session_{sid}" / f"session_{sid}.nwb"
        spikes, _ = D.load_spikes(nwb, todo, man[f"session_{sid}"]["nwb_sha256"])
        for u in todo:
            trials, labels, lrec = D.presentation_trials(spikes[u], pres)
            if not p_base[u].exists():
                jobs.append((str(p_base[u]), sid, u, trials, labels, lrec))
            if with_a2 and not p_a2[u].exists():
                entry = None
                if cal_table is not None:
                    entry = cal_table.get(f"{sid}:{u}")      # None for a unit below N_min (reads UNDERPOWERED)
                jobs_a2.append((str(p_a2[u]), sid, u, trials, labels, n_min, pre["d30_fallback"],
                                entry if entry is not None else (None if cal_table is None else _NO_CAL)))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        list(ex.map(_unit_task, jobs, chunksize=1))
        list(ex.map(_a2_task, jobs_a2, chunksize=1))
    records = []
    for s_, u in units[["session_id", "unit_id"]].itertuples(index=False):
        rec = json.loads((rd / "units" / str(s_) / f"{u}.json").read_text())
        pa = rd / "units_a2" / str(s_) / f"{u}.json"
        rec["A2"] = json.loads(pa.read_text()) if (with_a2 and pa.exists()) else dict(not_run=True)
        records.append(rec)
    import pandas as pd
    a0 = pd.read_parquet(rd / "A0" / CF.BANKED_ARS)
    a0 = a0[a0["condition"] == CF.LEGACY_CONDITION][["session_id", "unit_id", "ks_gue_med"]]
    summary = assemble(units.drop(columns=["ks_gue_med"]).merge(a0, on=["session_id", "unit_id"], how="left"),
                       records, n_min=n_min, a2_run=with_a2)
    summary["inputs"] = inputs
    summary["preflight"] = pre
    summary["d23"] = d23
    for arm, res in summary["arms"].items():
        write_json(rd / arm / "result.json", res)
    write_json(rd / "summary.json", {k: v for k, v in summary.items() if k != "arms"})
    return 0


def assemble(units, records, n_min, B=CF.B, a2_run=True):
    """Per-unit records -> the per-arm reads (A0, A0b, A1 deciding; A1r diagnostic; A2 if run), the A2-readable-subset
    reports, the governing (>= 20 units per session, legacy) and the descriptive (>= 5) A2 session sets, secondaries,
    the mechanistic report and the attribution. `units`: session_id, unit_id, osi, mean_rate, ks_gue_med (A0)."""
    import numpy as np
    import pandas as pd
    from reread.h1 import stats as S
    by = {(r["session_id"], r["unit_id"]): r for r in records}
    df = units.copy()

    def get(arm, k):
        return [by[(int(s), int(u))].get(arm, {}).get(k, np.nan) if (int(s), int(u)) in by else np.nan
                for s, u in zip(df["session_id"], df["unit_id"])]

    num = lambda v: pd.to_numeric(pd.Series(v), errors="coerce").to_numpy()  # noqa: E731
    df["ks_gue_A0b"], df["ks_gue_A1"], df["ks_gue_A1r"] = num(get("A0b", "ks_gue")), num(get("A1", "ks_gue")), \
        num(get("A1r", "ks_gue"))
    df["readable_A2"] = [r is True and v is True for r, v in zip(get("A2", "readable"), get("A2", "valid"))]
    df["d_GUE"] = np.where(df["readable_A2"], num(get("A2", "d_GUE")), np.nan)
    df["cv2"], df["rate_var"] = num(get("secondary", "cv2")), num(get("secondary", "rate_var"))
    col = dict(CF.STAT_COLUMN)
    n_read = df[df["readable_A2"]].groupby("session_id").size().reindex(list(CF.SESSIONS), fill_value=0)
    gov = tuple(int(s) for s, k in n_read.items() if k >= CF.CROSSVAL_N_MIN)          # Amendment 1: governs
    sens = tuple(int(s) for s, k in n_read.items() if k >= CF.A2_MIN_READABLE_UNITS)  # descriptive sensitivity
    sub = df[df["readable_A2"]]
    arms, holds = {}, {}
    for arm in CF.ARMS + CF.DIAGNOSTIC_ARMS:
        if arm == "A2" and not a2_run:
            arms[arm] = dict(not_run=True, reason="Amendment 1: A2 waits for Will's decision on its calibration cost")
            continue
        if arm == "A2":
            res = S.read_arm(sub, col[arm], session_set=gov, agree_set=gov, B=B)
            res["sessions_underpowered"] = [int(s) for s in CF.SESSIONS if s not in gov]
            res["sensitivity_ge5"] = S.read_arm(sub, col[arm], session_set=sens, agree_set=sens, B=B,
                                                unit_min=CF.A2_MIN_READABLE_UNITS)
            res["sensitivity_ge5"]["descriptive"] = True
        else:
            res = S.read_arm(df, col[arm], B=B)
            if a2_run:
                res["on_A2_readable_subset"] = S.read_arm(sub, col[arm], session_set=gov, agree_set=gov, B=B)
                res["on_A2_readable_subset_ge5"] = S.read_arm(sub, col[arm], session_set=sens, agree_set=sens, B=B,
                                                              unit_min=CF.A2_MIN_READABLE_UNITS)
        res["secondary"] = S.secondary(sub if arm == "A2" else df, col[arm], sessions=gov if arm == "A2" else CF.SESSIONS)
        res["per_unit"] = df[["session_id", "unit_id", col[arm], CF.DESCRIPTOR, CF.CONTROL]].rename(
            columns={col[arm]: CF.STATISTIC[arm]}).to_dict("records")
        if arm in CF.DIAGNOSTIC_ARMS:
            res["diagnostic"] = True
        if arm == "A2":
            a2s = [by[(int(s), int(u))]["A2"] if (int(s), int(u)) in by else {} for s, u in zip(df["session_id"],
                                                                                                    df["unit_id"])]
            res["labels_descriptive"] = {f"{k[0]} | lattice {k[1]}": int(v) for k, v in pd.Series(
                [(a.get("label"), a.get("lattice")) for a in a2s]).value_counts(dropna=False).items()}
            res["readable_units_per_session"] = {int(k): int(v) for k, v in n_read.items()}
            res["void_units"] = sum(1 for a in a2s if a.get("valid") is False)
        arms[arm] = res
        if arm in CF.ARMS:
            holds[arm] = res["decision"]["holds"]
    a2s = [r.get("A2", {}) for r in records]
    return dict(arms=arms, holds=holds,
                attribution=S.attribution(holds, a1r_holds=arms["A1r"]["decision"]["holds"]),
                n_min=int(n_min), a2_run=bool(a2_run), a2_sessions_governing=list(gov), a2_sessions_ge5=list(sens),
                mechanistic=(dict(readable=S.mechanistic(df, records, True),
                                  all_with_segments=S.mechanistic(df, records, False)) if a2_run else None),
                refusals=dict(A1_conditions_refused=sum(len(r["A1"].get("unfold", {}).get("conditions_refused", {}))
                                                       for r in records),
                              A2_refused=sum(1 for a in a2s if a.get("label") == "REFUSED"),
                              A2_lattice_not_evaluated=sum(1 for a in a2s if a.get("lattice") == "NOT_EVALUATED"),
                              A2_readable_lattice_not_evaluated=sum(1 for a in a2s if a.get("lattice") == "NOT_EVALUATED"
                                                                    and a.get("readable")),
                              A2_void=sum(1 for a in a2s if a.get("valid") is False)))


# ----------------------------------------------------------------------------------------------------------- main
def orchestrate(out_root=CF.RESULTS, workers=None, with_a2=False, a2_calibrations=None):
    pre = preflight()
    out_root = Path(out_root)
    rcs = {}
    for n in (1, 2):
        args = [sys.executable, str(HERE), "--read", str(n), "--out-root", str(out_root)]
        if workers:
            args += ["--workers", str(workers)]
        if with_a2:
            args += ["--with-a2"]
        if a2_calibrations:
            args += ["--a2-calibrations", str(a2_calibrations)]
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
    for arm in CF.ARMS + CF.DIAGNOSTIC_ARMS:
        shutil.rmtree(out_root / arm, ignore_errors=True)
        shutil.copytree(out_root / "read1" / arm, out_root / arm)
    summ = json.loads((out_root / "read1" / "summary.json").read_text())
    write_json(out_root / "result.json", dict(outcome="READ", holds=summ["holds"], attribution=summ["attribution"],
                                               compare=dict(identical=True, n_files=cmp["n_files"]), preflight=pre,
                                               a2_run=summ["a2_run"], a2_sessions_governing=summ["a2_sessions_governing"],
                                               n_min=summ["n_min"]))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--read", type=int, choices=(1, 2))
    ap.add_argument("--compare", nargs=2)
    ap.add_argument("--out-root", default=str(CF.RESULTS))
    ap.add_argument("--workers", type=int)
    ap.add_argument("--with-a2", action="store_true", help="run A2 (Amendment 1: only after Will confirms the cost)")
    ap.add_argument("--a2-calibrations", help="Amendment 3: the assembled calibrations.json, or after the verdict "
                    "check calibrations_final.json (a2_assemble.py)")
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
            return run_read(a.read, a.out_root, a.workers, with_a2=a.with_a2, a2_calibrations=a.a2_calibrations)
        return orchestrate(a.out_root, a.workers, with_a2=a.with_a2, a2_calibrations=a.a2_calibrations)
    except Refusal as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

"""The mechanistic data read (reread/H1_MECH_RULE.md §0, §1, §5 step 5): ONE read, deterministic, no clock.
It is run twice in separate processes by doubleread.py, which then cmp's every output file.

  read.py --read N --mode {real,standin} --jobs MANIFEST --assembled DIR --out-root DIR [--standin DIR] [--workers W]
          [--f5-decision FILE | --f5 {run,skip}] [--relaxed-preflight]

real     the 221 A2-readable units: spikes from the pinned NWB files (sha256 first), tables from the MANIFEST. It
         refuses (exit 2, nothing read) unless the preflight passes and every gate file exists with a filed outcome
         for every structure (gate_check; fail closed), and the first wave's F5 decision exists.
standin  the §9.F dry run: the synthetic stand-in units of structures.build_standin (Poisson trains on a real session
         table), through the same data path; their own (dry-run) manifest and gate files.

Per unit (read<N>/units/<session>/<unit>.json):
  F1/F2   A2's object: the PSTH-unfolded segments (>= 30 events) -> nmin.seg_binned on the stratum's f_lo; z with the
          stratum's calibration m_b, s_b; B, n_pos, P, its argmax bin; the label (see `label`); F2's physical coverage
          = the testable bin centres x the unit's in-presentation mean rate (descriptive; warped by the unfold)
  F3      C(f) at every named line (display); TF lines above 2 Hz listed and marked, not read
  F4      contrast_profile (physical, λ̂_LOO, F3's lines) -> lock_readout at the group's c*_g; fundamental UNVALIDATED
  F5      segment-averaged physical S at 1..100 Hz (display; "uncalibrated, not read for any verdict"), or skipped
Summary (read<N>/summary.json): label counts and the proportion firing among units read as fires / not detected,
with Wilson 95%, per stratum, per session and per OSI tercile; the units listed and not read.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import assemble as AS, config as CF, jobs as J, stats as ST, structures as SS  # noqa: E402

NAMES = dict(F1=("broad low-f excess", "bursts"), F2=("peaks", "oscillation"), F4=("locking (family level)", None))


class Refusal(RuntimeError):
    pass


# ------------------------------------------------------------------------------------------------- gate check
def gate_check(assembled, man):
    """Fail closed: every gate result file exists, matches ASSEMBLED.json, belongs to this manifest, and files an
    outcome for every structure (PASS or FAIL; F2 may be INAPPLICABLE where no bin is testable)."""
    d = Path(assembled)
    ap = d / "ASSEMBLED.json"
    if not ap.exists():
        raise Refusal(f"{ap} does not exist: the gates have not been assembled")
    A = json.loads(ap.read_text())
    if not A.get("complete"):
        raise Refusal(f"{ap}: assembly incomplete {A.get('sections')} ({A.get('chunks_missing')} chunks missing)")
    if A.get("manifest_sha256") != AS.manifest_sha(man):
        raise Refusal("ASSEMBLED.json belongs to a different manifest")
    G = {}
    for name, sha in A["files"].items():
        p = d / name
        if not p.exists() or AS.sha_file(p) != sha:
            raise Refusal(f"{p}: missing or changed since assembly")
        G[name] = json.loads(p.read_text())
        if not G[name].get("complete"):
            raise Refusal(f"{p}: incomplete")
    for s in man["f12"]:
        g = G["gates_F12.json"]["strata"].get(s["struct_id"])
        if not g or g["F1"].get("outcome") not in ("PASS", "FAIL") or \
                g["F2"].get("outcome") not in ("PASS", "FAIL", "INAPPLICABLE"):
            raise Refusal(f"gates_F12.json: no filed outcome for {s['struct_id']}")
    for g4 in man["f4"]:
        if G["gates_F4.json"]["groups"].get(g4["struct_id"], {}).get("outcome") not in ("PASS", "FAIL"):
            raise Refusal(f"gates_F4.json: no filed outcome for {g4['struct_id']}")
    for m in man["members"]:
        r = G["member_check.json"]["members"].get(f"s{m['session_id']}_u{m['unit_id']}")
        if not r or any(r[f].get("outcome") not in ("PASS", "FAIL", "INAPPLICABLE") for f in ("F1", "F2", "F4")):
            raise Refusal(f"member_check.json: no filed outcome for s{m['session_id']}_u{m['unit_id']}")
    return G


# ---------------------------------------------------------------------------------------------------- labels
def label(feature, struct_id, fires, G, size90=None):
    """Precedence: INAPPLICABLE (report-level witness) > VOID (gate FAIL as sealed; member check) > unreadable (F2, no
    testable bin) > UNPOWERED > fires / not detected (BUILD_NOTES I12)."""
    pw = G["power.json"]["features"].get(feature, {})
    if pw.get("status") != "APPLICABLE":
        return dict(label="INAPPLICABLE", reason="witness: no structure powered at the largest planted size")
    if feature in ("F1", "F2"):
        g = G["gates_F12.json"]["strata"][struct_id][feature]
    else:
        g = G["gates_F4.json"]["groups"][struct_id]
    if g.get("outcome") == "FAIL":
        return dict(label="VOID", reason="FAIL as sealed (gate)")
    if struct_id in G["member_check.json"]["void_structures"][feature]:
        return dict(label="VOID", reason=G["member_check.json"]["void_reason"])
    if g.get("outcome") == "INAPPLICABLE":
        return dict(label="unreadable", reason="no testable bin: unreadable, not absent")
    ps = pw["structures"].get(struct_id)
    if ps is None or ps["unpowered"]:
        return dict(label="UNPOWERED", power=ps)
    if fires:
        flags = G["confounds.json"]["not_separated_from"][feature].get(struct_id, [])
        out = dict(label="fires", name=NAMES[feature][0])
        if flags:
            out["not_separated_from"] = sorted(flags)
        elif NAMES[feature][1]:
            out["reading"] = NAMES[feature][1]
        return out
    s90 = {k: c["size90"] for k, c in ps["cells"].items()}
    return dict(label="not detected", size90_here=s90,
                text="not detected; " + "; ".join(f"size₉₀ = {v} here" + ("" if k == "all" else f" ({k})")
                                                  for k, v in sorted(s90.items())))


# ------------------------------------------------------------------------------------------------- one unit
def read_unit(args):
    sid, uid, spikes, ctx = args
    from gates import common as C
    C.cap_memory(6.0)
    from engine.sf import EngineRefusal
    from reread.h1 import arms, data as D
    from reread.h1.mech import tables as TB
    import negatives as Ng
    import nmin
    tab = TB.load_table(sid, ctx["first_n"])
    G = ctx["G"]
    th = G["thresholds_F12.json"]["strata"][ctx["stratum"]]
    s12 = ctx["s12"]
    rec = dict(session_id=sid, unit_id=uid, stratum=ctx["stratum"], group=ctx["group"], table=tab.record())
    trials, labels, lrec = D.presentation_trials(spikes, tab.pres)
    rec["load"] = lrec
    segs, urec = arms.psth_by_condition(trials, labels, CF.N_SEG_MIN)
    segs = [x for x in segs if x.size >= CF.N_SEG_MIN]
    counts = sorted(int(x.size) for x in segs)
    if counts != sorted(ctx["expected_counts"]):
        raise RuntimeError(f"s{sid}_u{uid}: segment counts differ from the structure file (fail closed)")
    n_pres = sum(len(ev) for ev, _ in trials)
    rate_in = n_pres / sum(d for _, d in trials)
    rec["n_qualifying"] = int(sum(counts))
    rec["in_presentation_rate"] = rate_in
    try:
        bins, Sb = nmin.seg_binned(segs, s12["f_lo"])
        if [list(map(float, b)) for b in bins] != th["bins"]:
            raise RuntimeError("read bins differ from the calibration's bins")
        z = ST.zscores(Sb[None, :], np.asarray(th["m_b"]), np.asarray(th["s_b"]))[0]
        B, npos = ST.f1_stat(z)
        f1f = bool(ST.f1_fires(B, npos, float(th["c_B"]))[0])
        rec["F1"] = dict(B=float(B[0]), n_pos=int(npos[0]), c_B=th["c_B"], fires=f1f, z=z.tolist(), S_binned=Sb.tolist(),
                         low_band=th["low_band"], **label("F1", ctx["stratum"], f1f, G))
        if th["c_P"] is None:
            rec["F2"] = dict(fires=None, **label("F2", ctx["stratum"], False, G))
        else:
            P, arg = ST.f2_stat(z[None, :], th["j"])
            f2f = bool(P[0] > float(th["c_P"]))
            cen = ST.bin_centres(th["bins"])
            rec["F2"] = dict(P=float(P[0]), argmax_bin=int(arg[0]), argmax_centre=cen[int(arg[0])], c_P=th["c_P"],
                             fires=f2f, j=th["j"], testable_bins=th["testable"],
                             coverage=dict(cycles_per_spacing=[min(th["testable_centres"]), max(th["testable_centres"])],
                                           hz_descriptive=[min(th["testable_centres"]) * rate_in,
                                                           max(th["testable_centres"]) * rate_in],
                                           note="bin centre x in-presentation mean rate; warped by the unfold"),
                             **label("F2", ctx["stratum"], f2f, G))
    except EngineRefusal as e:
        rec["F1"] = rec["F2"] = dict(label="REFUSED", reason=str(e))
    u = Ng.dedup(np.sort(np.asarray(spikes, float)))
    te = u[(u >= tab.sc["t0"]) & (u <= tab.sc["t1"])]
    rec["epoch"] = dict(t0=tab.sc["t0"], t1=tab.sc["t1"], n_events=int(te.size), ties_dropped=int(len(spikes) - u.size))
    try:
        te, rate, n_empty, m4rec = ST.m4_read_inputs(tab, te)          # Correction M4 (CF.M4_MODEL)
        rec["epoch"]["lambda_empty_pool_presentations"] = int(n_empty)   # Correction M2
        rec["epoch"]["lambda_m4"] = m4rec
        rec["F3"] = ST.f3_contrasts(te, tab, rate)
        c_star = float(G["gates_F4.json"]["groups"][ctx["group"]]["c_star"])    # "-inf" is stored as a string
        cp, lr = ST.f4_read(te, tab, c_star)
        rec["F4"] = dict(lock_readout=lr, max_Ch=cp["max_Ch"], argmax=cp["argmax"], n_points=cp["n_points"],
                         n_testable=cp["n_testable"], untestable=cp["untestable"],
                         excluded_by_protocol_lines=cp["excluded_by_protocol_lines"], rows=cp["rows"],
                         **label("F4", ctx["group"], bool(lr["locked"]), G))
    except (EngineRefusal, ValueError) as e:
        rec["F3"] = rec.get("F3") or dict(label="REFUSED", reason=str(e))
        rec["F4"] = dict(label="REFUSED", reason=str(e))
    for k in ("F3", "F4"):
        if isinstance(rec.get(k), dict):
            rec[k]["gap_caveat"] = CF.GAP_LABEL_M4B if CF.M4_MODEL == "m4b" else CF.GAP_LABEL_M4
    if ctx["f5"] == "run":
        rec["F5"] = ST.f5_spectrum(trials, labels)
        rec["F5"]["marked_lines"] = [d["f"] for d in tab.tf_lines_above(0.0, CF.F5_FREQS[-1])]
    else:
        rec["F5"] = dict(skipped=True, reason=ctx["f5_reason"], label=CF.F5_LABEL)
    AS.write_json(ctx["path"], rec)
    return ctx["path"]


# --------------------------------------------------------------------------------------------------- inputs
def load_inputs(mode, standin_dir=None):
    if mode == "real":
        a2 = SS.load_a2()
        SS.check_void()
        units = SS.readable_units(a2)
        return a2, units, None
    d = Path(standin_dir)
    a2 = SS.load_a2(d / "standin_structures.json", d / "standin_jobs.json")
    units = SS.readable_units(a2, void=(0, 0))
    rates = json.loads((d / "standin_rates.json").read_text())["rates"]
    return a2, units, rates


def spikes_for(mode, sid, uids, standin_dir=None):
    if mode == "real":
        from reread.h1 import config as H1, data as D
        man = D.manifest()
        sp, _ = D.load_spikes(Path(H1.ALLEN_CACHE) / f"session_{sid}" / f"session_{sid}.nwb", uids,
                              man[f"session_{sid}"]["nwb_sha256"])
        return sp
    with np.load(Path(standin_dir) / "standin_spikes.npz") as z:
        return {u: z[f"s{sid}_u{u}"].copy() for u in uids}


def osi_of(mode, units, rates):
    if mode == "real":
        from reread.h1 import data as D
        b, _ = D.load_banked()
        m = {(int(s), int(u)): float(o) for s, u, o in b[["session_id", "unit_id", "osi"]].itertuples(index=False)}
        return {(x["session_id"], x["unit_id"]): m.get((x["session_id"], x["unit_id"]), float("nan")) for x in units}
    return {(x["session_id"], x["unit_id"]): float(rates[f"{x['session_id']}:{x['unit_id']}"]["osi_standin"])
            for x in units}


# -------------------------------------------------------------------------------------------------- summary
def summarize(records, osi):
    """Proportion 'fires' among units labelled fires / not detected, Wilson 95%, per stratum, per session and per OSI
    tercile (terciles of OSI over the read units: T1 <= q1/3 < T2 <= q2/3 < T3; BUILD_NOTES I13)."""
    keys = [(r["session_id"], r["unit_id"]) for r in records]
    o = np.array([osi[k] for k in keys], float)
    fin = np.isfinite(o)
    q = np.quantile(o[fin], [1 / 3, 2 / 3]) if fin.sum() >= 3 else None
    terc = {}
    for k, v in zip(keys, o):
        terc[k] = None if (q is None or not np.isfinite(v)) else ("T1" if v <= q[0] else ("T2" if v <= q[1] else "T3"))
    out = dict(n_units=len(records), osi_tercile_edges=None if q is None else q.tolist(), features={})
    for f in ("F1", "F2", "F4"):
        counts, groups = {}, {"stratum": {}, "session": {}, "osi_tercile": {}}
        for r, k in zip(records, keys):
            lab = r[f].get("label")
            counts[lab] = counts.get(lab, 0) + 1
            if lab not in ("fires", "not detected"):
                continue
            for gname, gkey in (("stratum", r["stratum"] if f != "F4" else r["group"]), ("session", str(r["session_id"])),
                                ("osi_tercile", terc[k])):
                if gkey is None:
                    continue
                a = groups[gname].setdefault(gkey, [0, 0])
                a[0] += lab == "fires"
                a[1] += 1
        out["features"][f] = dict(label_counts=dict(sorted(counts.items(), key=lambda kv: str(kv[0]))),
                                  proportions={g: {k: ST.proportion(*v) for k, v in sorted(d.items())}
                                               for g, d in groups.items()},
                                  descriptive="no count clause decides anything (rule §0)")
    out["F5_label"] = CF.F5_LABEL
    return out


# ----------------------------------------------------------------------------------------------------- a read
def preflight(mode, relaxed=False):
    from reread.h1 import run_h1 as R
    if mode == "standin" and relaxed:
        return dict(relaxed=True, note="stand-in read with the relaxed preflight (tests only)")
    try:
        pre = R.preflight()
    except R.Refusal as e:
        raise Refusal(str(e))
    rel = "reread/H1_MECH_RULE.md"
    if R._git(CF.ROOT, "ls-files", "--error-unmatch", rel).returncode:
        raise Refusal(f"{rel} is not committed")
    if R._git(CF.ROOT, "status", "--porcelain", "--", rel).stdout.strip():
        raise Refusal(f"{rel} has uncommitted changes")
    if R._git(CF.ROOT, "merge-base", "--is-ancestor", CF.RULE_COMMIT, "HEAD").returncode:
        raise Refusal(f"the rule commit {CF.RULE_COMMIT} is not an ancestor of HEAD")
    pre["mech_rule_commit"] = R._git(CF.ROOT, "log", "-1", "--format=%H", "--", rel).stdout.strip()
    return pre


def f5_setting(mode, f5, f5_decision):
    if f5_decision:
        d = json.loads(Path(f5_decision).read_text())
        return d["decision"], d.get("reason", "")
    if mode == "real":
        raise Refusal("the real read needs the first wave's F5 decision (--f5-decision firstwave/F5_decision.json)")
    return f5 or "run", "stand-in read: F5 set on the command line"


def run_read(n, mode, jobs, assembled, out_root, standin_dir=None, workers=1, f5=None, f5_decision=None, relaxed=False):
    pre = preflight(mode, relaxed)
    man = J.load_manifest(jobs)
    G = gate_check(assembled, man)
    f5_mode, f5_reason = f5_setting(mode, f5, f5_decision)
    a2, units, rates = load_inputs(mode, standin_dir)
    s12 = {s["struct_id"]: s for s in man["f12"]}
    rd = Path(out_root) / f"read{n}"
    tasks = []
    for sid in sorted({u["session_id"] for u in units}):
        su = [u for u in units if u["session_id"] == sid]
        sp = spikes_for(mode, sid, [u["unit_id"] for u in su], standin_dir)
        for u in su:
            p = rd / "units" / str(sid) / f"{u['unit_id']}.json"
            ctx = dict(G=G, stratum=u["stratum"], group=u["group"], s12=s12[u["stratum"]], first_n=man.get("first_n"),
                       expected_counts=a2["units"][(sid, u["unit_id"])]["counts"], f5=f5_mode, f5_reason=f5_reason,
                       path=str(p))
            tasks.append((sid, u["unit_id"], sp[u["unit_id"]], ctx))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            list(ex.map(read_unit, tasks, chunksize=1))
    else:
        for t in tasks:
            read_unit(t)
    records = [json.loads(Path(t[3]["path"]).read_text()) for t in tasks]
    summ = summarize(records, osi_of(mode, units, rates))
    summ.update(mode=mode, manifest_sha256=AS.manifest_sha(man), assembled=json.loads((Path(assembled) /
                                                                                      "ASSEMBLED.json").read_text()),
                listed_not_read=SS.listed_not_read(a2) if mode == "real" else None, f5=dict(mode=f5_mode, reason=f5_reason),
                preflight=pre)
    AS.write_json(rd / "summary.json", summ)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--read", type=int, choices=(1, 2), required=True)
    ap.add_argument("--mode", choices=("real", "standin"), required=True)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--assembled", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--standin")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--f5", choices=("run", "skip"))
    ap.add_argument("--f5-decision")
    ap.add_argument("--relaxed-preflight", action="store_true", help="stand-in mode only (tests)")
    a = ap.parse_args()
    if a.relaxed_preflight and a.mode != "standin":
        ap.error("--relaxed-preflight is for the stand-in read only")
    try:
        return run_read(a.read, a.mode, a.jobs, a.assembled, a.out_root, a.standin, a.workers, a.f5, a.f5_decision,
                        a.relaxed_preflight)
    except Refusal as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    os.environ.setdefault("PYTHONHASHSEED", "0")
    sys.exit(main())

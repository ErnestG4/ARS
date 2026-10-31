"""Assembly of the mechanistic report's gates (reread/H1_MECH_RULE.md §1, §2, §2b, §3, §4), once chunks exist.

  assemble.py --jobs MECH_JOBS.json [--chunks DIR] --out DIR

Writes into DIR (sorted-key JSON; no clock value anywhere):
  thresholds_F12.json  per stratum: m_b, s_b (ddof 1) of the 2,000 calibration ln S̄_b; c_B, c_P = their q99.5; j,
                       the testable bins, the low band, f_p per target
  gates_F12.json       per stratum: F1 and F2 validation (4,000; exceedance B > c_B, P > c_P; <= 1.5% and Wilson 99%
                       upper <= 0.02); F2 INAPPLICABLE where no bin is testable. The fire rates (both F1 clauses) are
                       reported beside the gate
  gates_F4.json        per group: q99.5 per family (2,000 each), c*_g = their max, validation of each family (4,000;
                       max_Ch > c*_g), the gate = all three rows
  member_check.json    per member (26): F1, F2 against its stratum's c_B / c_P on the stratum's m_b, s_b; F4 against
                       its group's c*_g; the structures whose feature reads VOID ("shared null not valid for its members")
  confounds.json       per structure x arm x feature: fire rate with Wilson 95%; "not separated from <arm>" where the
                       lower bound > 0.015
  power.json           per structure x feature x cell: detection with Wilson 95%; size₉₀; UNPOWERED; the witness
                       (INAPPLICABLE for the report if no structure is powered at its largest size)
  ASSEMBLED.json       the manifest and code sha256, every file's sha256, per-section completeness. read.py refuses
                       unless it exists, is complete, and every structure has a filed outcome.
A section whose chunks are incomplete is written with complete = false and no outcomes (nothing is ever inferred
from a partial set).
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import config as CF, jobs as J, stats as ST  # noqa: E402


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        v = float(o)
        return v if np.isfinite(v) else repr(v)          # -inf / nan as strings: strict JSON, stable bytes
    return o


def write_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(jsonable(obj), indent=1, sort_keys=True, allow_nan=False) + "\n")
    os.replace(tmp, p)


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class Rows:
    def __init__(self, man, idx):
        self.man, self.idx = man, idx

    def complete(self, jid):
        job = self.man["jobs"].get(jid)
        return job is not None and all((jid, r0) in self.idx for r0 in range(0, job["n"], self.man["chunk"]))

    def get(self, jid):
        return J.job_rows(self.man, self.idx, jid)


def _f12_reads(rows, th):
    z = ST.zscores(rows, np.asarray(th["m_b"]), np.asarray(th["s_b"]))
    B, npos = ST.f1_stat(z)
    P, arg = ST.f2_stat(z, th["j"])
    return B, npos, P, arg


def f12_thresholds(s, cal):
    if not np.all(np.isfinite(cal)) or np.any(cal <= 0):
        raise RuntimeError(f"{s['struct_id']}: non-finite calibration rows")
    m, sd = ST.calibration_moments(cal)
    th = dict(struct_id=s["struct_id"], n_cal=int(cal.shape[0]), m_b=m, s_b=sd, j=s["j"], testable=s["testable"],
              low_band=s["low_band"], bins=s["bins"], f_p_centres=s["f_p_centres"], testable_centres=s["testable_centres"])
    B, npos, P, _ = _f12_reads(cal, th)
    th["c_B"] = ST.threshold(B)
    th["c_P"] = ST.threshold(P) if P is not None else None
    th["F2_status"] = "readable" if P is not None else "unreadable: no testable bin"
    return th


def _fire_rate(fires, readable):
    k, n = int(np.sum(fires & readable)), int(np.sum(readable))
    return ST.proportion(k, n)


def f12_eval(rows, th):
    """Per row: readable mask, F1 fires, F1 exceed (B > c_B), F2 fires (= exceed)."""
    ok = np.all(np.isfinite(rows), axis=1) & np.all(rows > 0, axis=1)
    safe = np.where(ok[:, None], rows, 1.0)
    B, npos, P, arg = _f12_reads(safe, th)
    f1x = (B > th["c_B"]) & ok
    f1 = ST.f1_fires(B, npos, th["c_B"]) & ok
    f2 = (ST.f2_fires(P, th["c_P"]) & ok) if th["c_P"] is not None else None
    return dict(ok=ok, B=B, npos=npos, P=P, arg=arg, f1_exceed=f1x, f1_fires=f1, f2_fires=f2)


def f4_eval(rows, c):
    ok = ~np.isnan(rows[:, 0])                          # max_Ch = -inf (nothing testable) is a read; NaN = refused
    return dict(ok=ok, exceed=(rows[:, 0] > c) & ok, locked=(rows[:, 2] > c) & ok, detected=(rows[:, 3] > c) & ok,
                f0_testable=np.nan_to_num(rows[:, 4]) > 0.5)


def assemble(man, chunks, out):
    man = dict(man, code_sha256=J.code_sha())
    idx = J.verify(man, chunks)
    R = Rows(man, idx)
    jobs = man["jobs"]
    out = Path(out)
    sections = {}

    # ---------------------------------------------------------------- F1/F2 nulls
    th12, g12 = {}, {}
    ok_null12 = all(R.complete(f"F12.{r}__{s['struct_id']}") for s in man["f12"] for r in ("cal", "val"))
    if ok_null12:
        for s in man["f12"]:
            sid = s["struct_id"]
            cal, _ = R.get(f"F12.cal__{sid}")
            val, _ = R.get(f"F12.val__{sid}")
            th = f12_thresholds(s, cal)
            th12[sid] = th
            ev = f12_eval(val, th)
            if not ev["ok"].all():
                raise RuntimeError(f"{sid}: non-finite validation rows")
            n = int(ev["ok"].sum())
            f1 = dict(ST.gate_row(int(ev["f1_exceed"].sum()), n), c_B=th["c_B"], statistic="B > c_B (exceedance)",
                      fire_rate=_fire_rate(ev["f1_fires"], ev["ok"]))
            if th["c_P"] is None:
                f2 = dict(outcome="INAPPLICABLE", reason="no testable bin (unreadable, not absent)")
            else:
                f2 = dict(ST.gate_row(int(ev["f2_fires"].sum()), n), c_P=th["c_P"], statistic="P > c_P (exceedance)")
            g12[sid] = dict(F1=f1, F2=f2, n_cal=th["n_cal"], n_val=n)
    write_json(out / "thresholds_F12.json", dict(complete=ok_null12, strata=th12))
    write_json(out / "gates_F12.json", dict(complete=ok_null12, rule="§1: q99.5 of 2,000; 4,000 validation, <= 1.5% and "
                                            "Wilson 99% upper <= 0.02", strata=g12))
    sections["F12null"] = ok_null12

    # ---------------------------------------------------------------- F4 nulls
    g4 = {}
    ok_null4 = all(R.complete(f"F4.{r}.{f}__{g['struct_id']}") for g in man["f4"] for r in ("cal", "val")
                   for f in CF.F4_FAMILIES)
    if ok_null4:
        for g in man["f4"]:
            gid = g["struct_id"]
            q = {}
            for f in CF.F4_FAMILIES:
                cal, _ = R.get(f"F4.cal.{f}__{gid}")
                if np.isnan(cal[:, 0]).any():
                    raise RuntimeError(f"{gid} {f}: refused calibration replicates")
                q[f] = ST.threshold(cal[:, 0])
            c = max(q.values())
            rows = {}
            for f in CF.F4_FAMILIES:
                val, _ = R.get(f"F4.val.{f}__{gid}")
                ev = f4_eval(val, c)
                rows[f] = ST.gate_row(int(ev["exceed"].sum()), int(ev["ok"].sum()))
                rows[f]["refused"] = int((~ev["ok"]).sum())
            okg = all(r["passed"] for r in rows.values())
            g4[gid] = dict(q995=q, c_star=c, validation=rows, outcome="PASS" if okg else "FAIL", medoid=g["medoid"],
                           fundamental_status="UNVALIDATED (D20)")
    write_json(out / "gates_F4.json", dict(complete=ok_null4, rule="§1 F4: D22 design, 3 families, 1 set, q99.5 of 2,000 "
                                           "each; 4,000 validation each", groups=g4))
    sections["F4null"] = ok_null4

    # ---------------------------------------------------------------- member check
    mc, void = {}, {"F1": [], "F2": [], "F4": []}
    ok_mem = ok_null12 and ok_null4 and all(R.complete(f"F12.member__s{m['session_id']}_u{m['unit_id']}") and
                                            R.complete(f"F4.member__s{m['session_id']}_u{m['unit_id']}")
                                            for m in man["members"])
    if ok_mem:
        for m in man["members"]:
            key = f"s{m['session_id']}_u{m['unit_id']}"
            th = th12[m["stratum"]]
            rows, _ = R.get(f"F12.member__{key}")
            ev = f12_eval(rows, th)
            n = int(ev["ok"].sum())
            rec = dict(stratum=m["stratum"], group=m["group"],
                       F1=ST.gate_row(int(ev["f1_exceed"].sum()), n),
                       F2=(ST.gate_row(int(ev["f2_fires"].sum()), n) if th["c_P"] is not None
                           else dict(outcome="INAPPLICABLE")))
            rows4, _ = R.get(f"F4.member__{key}")
            e4 = f4_eval(rows4, g4[m["group"]]["c_star"])
            rec["F4"] = ST.gate_row(int(e4["exceed"].sum()), int(e4["ok"].sum()))
            for f, st_ in (("F1", m["stratum"]), ("F2", m["stratum"]), ("F4", m["group"])):
                if rec[f]["outcome"] == "FAIL" and st_ not in void[f]:
                    void[f].append(st_)
            mc[key] = rec
    write_json(out / "member_check.json", dict(complete=ok_mem, members=mc, void_structures={k: sorted(v) for k, v in
                                                                                         void.items()},
                                               void_reason="shared null not valid for its members"))
    sections["member"] = ok_mem

    # ---------------------------------------------------------------- confounds
    conf = {"F12": {}, "F4": {}}
    ok_conf = ok_null12 and ok_null4 and all(R.complete(j) for j, v in jobs.items() if v["block"] in ("F12conf", "F4conf"))
    if ok_conf:
        for j, v in sorted(jobs.items()):
            if v["block"] == "F12conf":
                arm = v["cell"].split(".", 2)[2]
                th = th12[v["struct_id"]]
                rows, aux = R.get(j)
                ev = f12_eval(rows, th)
                d = dict(F1=_fire_rate(ev["f1_fires"], ev["ok"]),
                         F2=(_fire_rate(ev["f2_fires"], ev["ok"]) if ev["f2_fires"] is not None else None),
                         n_refused=int((~ev["ok"]).sum()), mean_segments=float(np.nanmean(aux[:, 0])))
                conf["F12"].setdefault(v["struct_id"], {})[arm] = d
            elif v["block"] == "F4conf":
                arm = v["cell"].split(".", 2)[2]
                rows, _ = R.get(j)
                ev = f4_eval(rows, g4[v["struct_id"]]["c_star"])
                conf["F4"].setdefault(v["struct_id"], {})[arm] = dict(
                    F4=_fire_rate(ev["locked"], ev["ok"]), n_refused=int((~ev["ok"]).sum()))
        flags = {"F1": {}, "F2": {}, "F4": {}}
        for fam, per in conf.items():
            for sid, arms in per.items():
                for arm, d in arms.items():
                    for f in (("F1", "F2") if fam == "F12" else ("F4",)):
                        if d.get(f) and d[f]["n"] and d[f]["wilson95"][0] > CF.CONF_WILSON95_LO:
                            flags[f].setdefault(sid, []).append(arm)
        any_fire = {}
        for fam, per in conf.items():
            for f in (("F1", "F2") if fam == "F12" else ("F4",)):
                any_fire[f] = sorted({a for arms in per.values() for a, d in arms.items() if d.get(f) and d[f]["k"] > 0})
        conf_out = dict(complete=True, arms=conf, not_separated_from=flags, arms_that_fired_anywhere=any_fire,
                        rule="§2: label 'not separated from <arm>' where the arm's fire rate has Wilson 95% lower > 0.015")
    else:
        conf_out = dict(complete=False)
    write_json(out / "confounds.json", conf_out)
    sections["confounds"] = ok_conf

    # ---------------------------------------------------------------- power
    ok_pow = ok_null12 and ok_null4 and all(R.complete(j) for j, v in jobs.items() if v["block"] in ("F12power", "F4power"))
    if ok_pow:
        pw = {"F1": {}, "F2": {}, "F4": {}}
        for j, v in sorted(jobs.items()):
            if v["block"] == "F12power":
                th = th12[v["struct_id"]]
                rows, _ = R.get(j)
                ev = f12_eval(rows, th)
                if v["gen"] == "cluster":
                    pw["F1"].setdefault(v["struct_id"], {}).setdefault("eps", {})[repr(v["eps"])] = \
                        _fire_rate(ev["f1_fires"], ev["ok"])
                else:
                    if ev["f2_fires"] is None:
                        continue
                    cell = _fire_rate(ev["f2_fires"], ev["ok"])
                    loc = ev["ok"] & (np.abs(np.asarray(ev["arg"]) - v["f_p_bin"]) <= 1)
                    cell["argmax_within_1_bin_of_f_p"] = ST.proportion(int((loc & ev["f2_fires"]).sum()),
                                                                        int(ev["ok"].sum()))
                    pw["F2"].setdefault(v["struct_id"], {}).setdefault(repr(v["target"]), dict(
                        f_p=v["f_p"], f_p_bin=v["f_p_bin"], d={}))["d"][repr(v["d"])] = cell
            elif v["block"] == "F4power":
                rows, _ = R.get(j)
                ev = f4_eval(rows, g4[v["struct_id"]]["c_star"])
                cell = _fire_rate(ev["detected"], ev["ok"])
                cell["f0_testable_fraction"] = float(ev["f0_testable"].mean())
                fr = f"{v['frac'][0]}/{v['frac'][1]}"
                pw["F4"].setdefault(v["struct_id"], {}).setdefault(fr, {})[repr(v["eps"])] = cell
        power_out = summarize_power(pw)
    else:
        power_out = dict(complete=False)
    write_json(out / "power.json", power_out)
    sections["power"] = ok_pow

    files = {n: sha_file(out / n) for n in ("thresholds_F12.json", "gates_F12.json", "gates_F4.json", "member_check.json",
                                            "confounds.json", "power.json")}
    missing = J.missing(man, idx)
    write_json(out / "ASSEMBLED.json", dict(manifest_sha256=manifest_sha(man), code_sha256=man["code_sha256"],
                                            files=files, sections=sections, complete=all(sections.values()) and not missing,
                                            chunks_missing=len(missing), d23_rule_table="§4 (simulated 2026-10-31; "
                                            "not recomputed here)"))
    return dict(sections=sections, chunks_missing=len(missing))


def manifest_sha(man):
    return hashlib.sha256(json.dumps({k: v for k, v in man.items() if k != "code_sha256"}, sort_keys=True,
                                     default=float).encode()).hexdigest()


def summarize_power(pw):
    """Per structure and feature: UNPOWERED iff the largest planted size is detected < 90% in ANY of its cells (F2's
    three f_p, F4's three fractions; BUILD_NOTES Q3); size₉₀ per cell otherwise. Witness: the feature is INAPPLICABLE
    for the report if no structure is powered."""
    out = dict(complete=True, features={})
    for f, per in pw.items():
        rows = {}
        for sid, d in per.items():
            if f == "F1":
                cells = {"all": d["eps"]}
            elif f == "F2":
                cells = {t: c["d"] for t, c in d.items()}
            else:
                cells = d
            summ = {}
            for name, sizes in cells.items():
                ks = sorted(sizes, key=float)
                rates = [sizes[k]["p"] for k in ks]
                largest = sizes[ks[-1]]
                summ[name] = dict(sizes={k: sizes[k] for k in ks}, largest=float(ks[-1]), largest_rate=largest["p"],
                                  size90=ST.size90([float(k) for k in ks], rates))
            unp = any(not (c["largest_rate"] >= CF.POWER_LEVEL) for c in summ.values()) or not summ
            rows[sid] = dict(cells=summ, unpowered=bool(unp), label="UNPOWERED" if unp else "powered")
        powered = [s for s, r in rows.items() if not r["unpowered"]]
        out["features"][f] = dict(structures=rows, witness=dict(fires=bool(powered), powered_structures=sorted(powered)),
                                  status="APPLICABLE" if powered else "INAPPLICABLE")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", default=str(CF.OUT / "MECH_JOBS.json"))
    ap.add_argument("--chunks", default=str(J.DEFAULT_CHUNKS))
    ap.add_argument("--out", default=str(CF.OUT / "assembled"))
    a = ap.parse_args()
    r = assemble(J.load_manifest(a.jobs), a.chunks, a.out)
    print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())

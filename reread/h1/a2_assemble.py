"""A2 shared-calibration assembly (reread/H1_RULE.md Amendment 3), run once every chunk of the manifest exists.

  a2_assemble.py --jobs JOBS.json --agree-mode {will_2se_unit,diff_3se} --out DIR [--chunks DIR] [--structures S.json]

Per job and template: calibrate_d16 on the 2,000 calibration rows gives the radius c* and the per-bin variances. The
validation rule: the acceptance of the 4,000 validation rows (d_T <= c*) must be >= 0.98, with Wilson 99% lower bound
>= 0.975, or that calibration is VOID. SE(c*) is a bootstrap over the 2,000 calibration replicates (B = 1,000; each
resample re-runs calibrate_d16).

AGREEMENT of each validation-subset unit's own calibration with its stratum's, per template:
  diff_3se       |c*_shared - c*_unit| <= 3 sqrt(SE_unit^2 + SE_shared^2)   (RULED, Amendment 4; the default)
  will_2se_unit  |c*_shared - c*_unit| <= 2 SE_unit                          (Amendment 3 as written; D23 fails;
                                                                             selectable for the record only)
POWER (Amendment 4), computed once the calibration chunks exist and before any read, and written to DIR/power.json.
For each subset unit and template, the unit's own calibration radius is shifted by delta (c* -> (1 + delta) c*, by
scaling its calibration distances), for delta in {0.5, 1, 2, 3, 5, 7.5, 10}%. In each of 200 bootstrap re-draws
(both calibrations' rows resampled; calibrate_d16 re-run), detection means the agreement criterion fails. Reported:
the detection rate per delta, and the smallest delta detected at >= 90%, per template, as the median over the
subset. A delta = 0 baseline (the actual shared-vs-own difference) is reported alongside.
A unit agrees iff all three templates agree.

Rounds:
  1  If more than 10% of the subset (over all sessions) disagrees, every stratum holding a disagreeing subset unit is
     split once, into event-count halves (strata.split_once). The extra jobs are a stratum job per half (its medoid,
     the half's f_lo), plus a per-unit job for each of the half's subset units whose f_lo changed (a unit job's id
     carries its f_lo, so an unchanged one is reused). They are written to
     DIR/JOBS_round2.json, and the run exits 4 (NEEDS_JOBS).
  2  Halves where a subset unit still disagrees go to per-unit calibration: one job per member. These are written to
     DIR/JOBS_round3.json, and the run exits 4.
  3  Every unit has a calibration.
Assignment: a unit uses its OWN calibration if it has one (subset units, per-unit strata); otherwise its (half-)
stratum's. That is written to DIR/calibrations.json ({"<session>:<unit>": bins, f_lo, per-template v and radius,
validation, valid, source job}) for arms.arm_a2 (via calibrate_fn_from / run_h1.py --a2-calibrations).
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import a2_jobs as J, arms, config as CF, strata  # noqa: E402
from engine import verdict  # noqa: E402


# ------------------------------------------------------------------------------------------------- per calibration
def radius_boot_se(rows, bins, template, B=CF.AGREE_B, seed=None, chunk=50):
    """sd of c* over B bootstrap resamples of the calibration rows (calibrate_d16 re-run on each resample)."""
    return float(radius_boot(rows, bins, template, B, seed, chunk).std(ddof=1))


def radius_boot(rows, bins, template, B, seed=None, chunk=50):
    """B bootstrap radii c*_b (calibrate_d16 re-run on each resample of the calibration rows)."""
    L = np.log(np.asarray(rows, float)) - np.log(verdict.template_bins(bins)[template])[None, :]
    n = L.shape[0]
    g = np.random.default_rng(seed)
    out = []
    for i in range(0, B, chunk):
        idx = g.integers(0, n, (min(chunk, B - i), n))
        Ls = L[idx]                                            # (b, n, bins)
        v = Ls.var(axis=1, ddof=1)
        dmax = np.max(Ls ** 2 / v[:, None, :], axis=2)
        out.append(np.quantile(dmax, 0.99, axis=1))
    return np.concatenate(out)


def calibration(cal_rows, val_rows, bins, template, boot_seed, B=CF.AGREE_B):
    c = verdict.calibrate_d16(cal_rows, bins, template, q=CF.CAL_Q)
    d = np.array([verdict.distances_d16(bins, r, {template: c})[template] for r in val_rows])
    k = int(np.sum(d <= c["radius"]))
    lo = float(arms.wilson_lo(k, len(d)))
    val = dict(accepted=k, n=int(len(d)), rate=k / len(d), wilson99_lo=lo,
               passed=bool(k / len(d) >= CF.VAL_MIN_RATE and lo >= CF.VAL_WILSON_LO))
    return dict(v=c["v"].tolist(), radius=c["radius"], n=c["n"], se=radius_boot_se(cal_rows, bins, template, B, boot_seed),
                validation=val)


def job_calibrations(man, idx, jid, B=CF.AGREE_B):
    job = man["jobs"][jid]
    bins = verdict.band_bins_d16(job["f_lo"])
    out = {}
    for t in man["templates"]:
        rows = {}
        for set_ in ("cal", "val"):
            n = man["n_cal"] if set_ == "cal" else man["n_val"]
            parts = [idx[(jid, t, set_, r0)]["rows"] for r0 in range(0, n, man["chunk"])]
            rows[set_] = np.concatenate(parts)
        out[t] = calibration(rows["cal"], rows["val"], bins, t,
                             [CF.A2_SEED, 7, J.zlib.crc32(f"boot|{jid}|{t}".encode())], B)
    return dict(job_id=jid, f_lo=job["f_lo"], bins=[[float(a), float(b)] for a, b in bins], templates=out,
                valid=all(v["validation"]["passed"] for v in out.values()))


def cal_rows(man, idx, jid, template):
    return np.concatenate([idx[(jid, template, "cal", r0)]["rows"] for r0 in range(0, man["n_cal"], man["chunk"])])


POWER_GRID = (0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10)


def power_check(man, idx, cals, pairs, mode="diff_3se", draws=200, grid=POWER_GRID):
    """pairs: {"<session>:<unit>": (shared job id, own job id)} over the validation subset. Returns the power record."""
    per_unit = {}
    for key, (sj, uj) in sorted(pairs.items()):
        bins = [tuple(b) for b in cals[sj]["bins"]]
        rows_t = {}
        for t in man["templates"]:
            seed = [CF.A2_SEED, 9, J.zlib.crc32(f"power|{key}|{t}".encode())]
            g = np.random.default_rng(seed)
            rs = radius_boot(cal_rows(man, idx, sj, t), bins, t, draws, int(g.integers(1 << 62)))
            ru = radius_boot(cal_rows(man, idx, uj, t), bins, t, draws, int(g.integers(1 << 62)))
            se_s, se_u = cals[sj]["templates"][t]["se"], cals[uj]["templates"][t]["se"]
            rate = {}
            for dlt in (0.0,) + tuple(grid):
                cu, su = (1 + dlt) * ru, (1 + dlt) * se_u          # scaling the distances scales c* and its SE
                tol = (2 * su if mode == "will_2se_unit" else 3 * np.hypot(se_s, su))
                rate[repr(dlt)] = float(np.mean(np.abs(rs - cu) > tol))
            hit = [d for d in grid if rate[repr(d)] >= 0.9]
            rows_t[t] = dict(detection_rate=rate, smallest_delta_90=min(hit) if hit else None)
        per_unit[key] = rows_t
    summ = {}
    for t in man["templates"]:
        v = [per_unit[k][t]["smallest_delta_90"] for k in per_unit]
        vv = np.array([np.inf if x is None else x for x in v])
        med = float(np.median(vv)) if vv.size else None
        summ[t] = dict(median_smallest_delta_90=(None if med is None or not np.isfinite(med) else med),
                       n_units=len(v), n_never_90pct=int(sum(x is None for x in v)),
                       median_detection_rate={repr(d): float(np.median([per_unit[k][t]["detection_rate"][repr(d)]
                                                                        for k in per_unit])) for d in (0.0,) + grid})
    return dict(mode=mode, draws=draws, grid=list(grid), per_template=summ, per_unit=per_unit)


# ------------------------------------------------------------------------------------------------------ agreement
def agrees(shared, own, mode):
    if mode not in CF.AGREE_MODES:
        raise ValueError(f"agreement mode {mode!r} not in {CF.AGREE_MODES}")
    rows = {}
    for t in shared["templates"]:
        a, b = shared["templates"][t], own["templates"][t]
        tol = 2 * b["se"] if mode == "will_2se_unit" else 3 * np.hypot(a["se"], b["se"])
        rows[t] = dict(shared=a["radius"], own=b["radius"], diff=a["radius"] - b["radius"], tol=float(tol),
                       passed=bool(abs(a["radius"] - b["radius"]) <= tol))
    return dict(templates=rows, passed=all(r["passed"] for r in rows.values()))


# ---------------------------------------------------------------------------------------------------------- rounds
def missing(man, idx):
    return [t for t in J.tasks(man) if (t[0], t[1], t[2], t[3]) not in idx]


def assemble(man, chunks, structures, mode="diff_3se", out=None, B=CF.AGREE_B, power_draws=200):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    idx = J.verify(man, chunks, load_rows=True)
    miss = missing(man, idx)
    if miss:
        rec = dict(outcome="INCOMPLETE", missing_chunks=len(miss), first=miss[:5])
        (out / "assemble_status.json").write_text(json.dumps(rec, indent=1) + "\n")
        return 3, rec
    by = {(u["session_id"], u["unit_id"]): u for u in structures}
    cals = {jid: job_calibrations(man, idx, jid, B) for jid in sorted(man["jobs"])}
    rounds = man["rounds"]
    st = man["strata"] if "strata_current" not in man else man["strata_current"]
    st = {int(k): v for k, v in st.items()}
    sub = {int(k): v for k, v in man["subsets"].items()}
    per_unit_strata = set(map(tuple, man.get("per_unit_strata", [])))

    def stratum_of(sid, uid):
        return next(l for l, d in st[sid].items() if uid in d["members"])

    checks = {}
    for sid, uids in sub.items():
        for uid in uids:
            lab = stratum_of(sid, uid)
            if (sid, lab) in per_unit_strata:
                continue
            sj, uj = J.stratum_job_id(sid, lab), J.unit_job_id(sid, uid, st[sid][lab]["f_lo"])
            checks[f"{sid}:{uid}"] = dict(stratum=lab, **agrees(cals[sj], cals[uj], mode))
    pairs = {k: (J.stratum_job_id(int(k.split(":")[0]), v["stratum"]),
                 J.unit_job_id(int(k.split(":")[0]), int(k.split(":")[1]), st[int(k.split(":")[0])][v["stratum"]]["f_lo"]))
             for k, v in checks.items()}
    power = power_check(man, idx, cals, pairs, mode, power_draws)
    (out / f"power_round{max(rounds)}.json").write_text(json.dumps(power, indent=1, sort_keys=True) + "\n")
    if max(rounds) == 1:
        (out / "power.json").write_text(json.dumps(power, indent=1, sort_keys=True) + "\n")
    failing = {(int(k.split(":")[0]), v["stratum"]) for k, v in checks.items() if not v["passed"]}
    n_sub = sum(len(v) for v in sub.values())
    frac = sum(not v["passed"] for v in checks.values()) / max(n_sub, 1)
    rec = dict(mode=mode, round=max(rounds), subset_units=n_sub, power=power["per_template"], disagreeing=sorted(k for k, v in checks.items()
                                                                                       if not v["passed"]),
               fraction_disagreeing=frac, checks=checks)
    new_jobs = {}
    if max(rounds) == 1 and frac > CF.SPLIT_FAIL_FRACTION and failing:
        st2 = {sid: dict(v) for sid, v in st.items()}
        for sid, lab in sorted(failing):
            halves = strata.split_once({u: by[(sid, u)] for u in st[sid][lab]["members"]}, st[sid][lab]["members"])
            del st2[sid][lab]
            for h, mem in halves.items():
                if not mem:
                    continue
                ml = [by[(sid, u)] for u in mem]
                nl = f"{lab}.{h}"
                st2[sid][nl] = dict(members=mem, medoid=strata.medoid(ml)["unit_id"], f_lo=strata.stratum_f_lo(ml),
                                    split_from=lab)
                jid = J.stratum_job_id(sid, nl)
                med = by[(sid, st2[sid][nl]["medoid"])]
                new_jobs[jid] = J.make_job(jid, "stratum", sid, nl, med["unit_id"], med["counts"], st2[sid][nl]["f_lo"], 2)
                for uid in sub[sid]:
                    uj = J.unit_job_id(sid, uid, st2[sid][nl]["f_lo"])
                    if uid in mem and uj not in man["jobs"]:          # reused when the half keeps the f_lo
                        new_jobs[uj] = J.make_job(uj, "unit", sid, nl, uid, by[(sid, uid)]["counts"],
                                                  st2[sid][nl]["f_lo"], 2)
        man2 = dict(man, jobs={**man["jobs"], **new_jobs}, strata_current=st2, rounds=rounds + [2],
                    split=sorted(f"{s}:{l}" for s, l in failing))
        return _needs(out, man2, 2, rec, new_jobs)
    if max(rounds) == 2 and failing:
        pu = sorted(per_unit_strata | failing)
        for sid, lab in sorted(failing):
            for uid in st[sid][lab]["members"]:
                uj = J.unit_job_id(sid, uid, st[sid][lab]["f_lo"])
                if uj not in man["jobs"]:
                    new_jobs[uj] = J.make_job(uj, "unit", sid, lab, uid, by[(sid, uid)]["counts"], st[sid][lab]["f_lo"], 3)
        man3 = dict(man, jobs={**man["jobs"], **new_jobs}, rounds=rounds + [3], per_unit_strata=[list(x) for x in pu])
        return _needs(out, man3, 3, rec, new_jobs)
    # final assignment
    table = {}
    for sid, ss in st.items():
        for lab, d in ss.items():
            for uid in d["members"]:
                own = J.unit_job_id(sid, uid, d["f_lo"])
                src = own if own in cals else J.stratum_job_id(sid, lab)
                c = cals[src]
                table[f"{sid}:{uid}"] = dict(source_job=src, stratum=lab, f_lo=c["f_lo"], bins=c["bins"], valid=c["valid"],
                                             templates={t: dict(v=x["v"], radius=x["radius"], n=x["n"],
                                                                validation=x["validation"])
                                                        for t, x in c["templates"].items()})
    rec.update(outcome="ASSEMBLED", n_units=len(table), void_calibrations=sorted(j for j, c in cals.items() if not c["valid"]))
    (out / "calibrations.json").write_text(json.dumps(table, indent=1, sort_keys=True) + "\n")
    (out / "assemble_status.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    (out / "job_calibrations.json").write_text(json.dumps(cals, indent=1, sort_keys=True) + "\n")
    return 0, rec


def _needs(out, man_next, r, rec, new_jobs):
    p = Path(out) / f"JOBS_round{r}.json"
    p.write_text(json.dumps(man_next, indent=1) + "\n")
    rec.update(outcome="NEEDS_JOBS", next_manifest=str(p), new_jobs=sorted(new_jobs))
    (Path(out) / "assemble_status.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return 4, rec


# ------------------------------------------------------------------------------------------------------- hand-off
def calibrate_fn_from(table):
    """A calibrate_fn for arms.arm_a2 that returns the unit's assembled calibration instead of computing one."""
    def fn(counts, f_lo, session_id, unit_id, n_cal=None, n_val=None):
        e = table[f"{int(session_id)}:{int(unit_id)}"]
        bins = [tuple(b) for b in e["bins"]]
        cal = {t: dict(v=np.array(x["v"]), radius=x["radius"], n=x["n"]) for t, x in e["templates"].items()}
        val = {t: x["validation"] for t, x in e["templates"].items()}
        return bins, cal, val
    return fn


def f_lo_for(table, session_id, unit_id):
    return table[f"{int(session_id)}:{int(unit_id)}"]["f_lo"]


LABELS_STRATUM_VERDICT_OWN = "labels: stratum calibration (verdict per-unit)"


def assemble_verdict(vman, vchunks, assembled):
    """After the verdict check (Will's rule): for every unit of vman['strata_verdict'], the verdict statistic d_GUE
    uses the unit's OWN GUE calibration, while labels keep their current calibration. Own GUE calibration comes from
    the unit's 'verdict_gue' job (calibrate_d16 on its 2,000 GUE calibration replicates) or, for a unit with an own
    calibration (a subset unit), from that calibration's GUE template. Writes <assembled>/calibrations_final.json:
    calibrations.json plus, for every unit, 'verdict': 'own' | 'stratum', and for 'own' a 'verdict_gue' entry
    {v, radius, n, source_job}. Returns (exit code, record)."""
    assembled = Path(assembled)
    table = json.loads((assembled / "calibrations.json").read_text())
    jc = json.loads((assembled / "job_calibrations.json").read_text())
    idx = J.verify(vman, vchunks, load_rows=True)
    miss = missing(vman, idx)
    if miss:
        rec = dict(outcome="INCOMPLETE", missing_chunks=len(miss), first=miss[:5])
        (assembled / "verdict_assemble_status.json").write_text(json.dumps(rec, indent=1) + "\n")
        return 3, rec
    own_gue = {}
    for jid, job in sorted(vman["jobs"].items()):
        bins = verdict.band_bins_d16(job["f_lo"])
        c = verdict.calibrate_d16(cal_rows(vman, idx, jid, "GUE"), bins, "GUE", q=CF.CAL_Q)
        own_gue[f"{job['session_id']}:{job['unit_id']}"] = dict(v=c["v"].tolist(), radius=c["radius"], n=c["n"],
                                                                source_job=jid, f_lo=job["f_lo"],
                                                                bins=[[float(a), float(b)] for a, b in bins])
    for key, jid in vman["reused_own"].items():
        g = jc[jid]["templates"]["GUE"]
        own_gue[key] = dict(v=g["v"], radius=g["radius"], n=g["n"], source_job=jid, f_lo=jc[jid]["f_lo"],
                            bins=jc[jid]["bins"])
    strata_v = set(vman["strata_verdict"])
    final, n_own = {}, 0
    for key, e in sorted(table.items()):
        e = dict(e)
        in_v = f"{key.split(':')[0]}:{e['stratum']}" in strata_v
        if in_v:
            if key not in own_gue:
                raise RuntimeError(f"{key}: in a verdict stratum but has no own GUE calibration")
            g = own_gue[key]
            if g["bins"] != e["bins"] or g["f_lo"] != e["f_lo"]:
                raise RuntimeError(f"{key}: own GUE calibration is not on the stratum-f_lo bins")
            e.update(verdict="own", verdict_gue={k: g[k] for k in ("v", "radius", "n", "source_job")},
                     labels_note=(LABELS_STRATUM_VERDICT_OWN
                                  if e["source_job"] == J.stratum_job_id(int(key.split(":")[0]), e["stratum"])
                                  else "labels: own calibration (subset unit)"))
            n_own += 1
        else:
            e["verdict"] = "stratum"
        final[key] = e
    rec = dict(outcome="ASSEMBLED", n_units=len(final), n_verdict_own=n_own, verdict_jobs=len(vman["jobs"]),
               reused_own=len(vman["reused_own"]), strata_verdict=sorted(strata_v))
    (assembled / "calibrations_final.json").write_text(json.dumps(final, indent=1, sort_keys=True) + "\n")
    (assembled / "verdict_assemble_status.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return 0, rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs")
    ap.add_argument("--structures")
    ap.add_argument("--agree-mode", default="diff_3se", choices=CF.AGREE_MODES,
                    help="diff_3se is ruled (Amendment 4); will_2se_unit only for the record")
    ap.add_argument("--out", help="the assembly directory (with --verdict-jobs: the existing assembled/ directory)")
    ap.add_argument("--chunks", default=str(J.DEFAULT_CHUNKS))
    ap.add_argument("--verdict-jobs", help="JOBS_verdict.json: assemble the verdict-only GUE calibrations")
    ap.add_argument("--verdict-chunks", default=str(J.DEFAULT_CHUNKS.parent / "chunks_verdict"))
    a = ap.parse_args()
    if a.verdict_jobs:
        if not a.out:
            ap.error("--verdict-jobs needs --out (the assembled/ directory holding calibrations.json)")
        code, rec = assemble_verdict(json.loads(Path(a.verdict_jobs).read_text()), a.verdict_chunks, a.out)
        print(json.dumps(rec, indent=1))
        return code
    if not (a.jobs and a.structures and a.out):
        ap.error("--jobs, --structures and --out are required")
    man = json.loads(Path(a.jobs).read_text())
    st = json.loads(Path(a.structures).read_text())["units"]
    code, rec = assemble(man, a.chunks, st, a.agree_mode, a.out)
    print(json.dumps({k: v for k, v in rec.items() if k != "checks"}, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main())

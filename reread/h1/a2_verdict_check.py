"""A2 option (b): the verdict-level equivalence check (Will 2026-10-30; DECISIONS.md, last entry). It is committed
before it runs. It is synthetic only: it reads the calibration chunks (template trains) and the assembled calibrations,
and never any spike data.

WILL'S CRITERIA (verbatim, DECISIONS.md 2026-10-30):
> Data: each subset unit's existing validation replicates (schedule-locked synthetic trains). Use no real spikes; doing so would be part of A2's read.
> Statistics: for each replicate, the distance to GUE and the verdict class under the unit's own calibration and under its stratum's.
> Criteria (fixed now):
> verdict-class agreement >= 98% per subset unit;
> the median absolute difference in distance <= 0.25 of the median distance from the decision boundary.
> Power: plant per-bin variance mismatches of known size (for example 5%, 10%, 20%). Report the smallest mismatch that flips >= 5% of verdicts, and confirm the check detects that size at >= 90%. Check the D23 pass probability when exactly right (>= 0.95).
> If it passes, read A2 with the shared calibrations. If it fails, report it; affected strata go to per-unit calibration for the verdict statistic only.

OPERATIONAL READING (the caller's, DECISIONS.md; this code implements it):
  - Units: every validation-subset unit with a VALID own calibration (a VOID own calibration is listed and skipped).
  - Replicates: the unit's own job's 4,000 x 3 template VALIDATION trains (Poisson, GOE, GUE), as binned S from the
    chunks: 12,000 replicates on the stratum-f_lo bins, which both calibrations use.
  - For each replicate and each calibration X (own; stratum): dist_T = verdict.distances_d16(bins, S, X), d_GUE =
    dist_GUE, and the class verdict.decide(dist, radii_X, lattice=False). The lattice is NOT_EVALUATED, as in A2.
  - PASS per unit iff (A) class agreement >= 98% over the 12,000 AND
    (B) median |d_GUE_own - d_GUE_stratum| <= 0.25 x median |d_GUE_own - r_GUE_own| (distance from the GUE
    acceptance boundary under the unit's own calibration).
  - D23, P(PASS | exactly right) per unit: the unit's own 2,000 calibration replicates are split at random into two
    halves of 1,000, two calibrations are built (calibrate_d16), and the check is applied between them (half 1 as
    "own", half 2 as "stratum") on the same 12,000 validation replicates. This is repeated over 200 random splits,
    with seed words [20261053, crc32('d23|<session>:<unit>'), split]. Reported: the per-unit pass rate, its minimum
    and median. Required: >= 0.95.
  - Power: per-bin VARIANCE mismatches planted into the stratum calibration (its radii unchanged), for m in
    {2.5, 5, 10, 20, 40}%:
      P1 uniform: v_b -> v_b (1 + m) for every bin;
      P2 random sign: v_b -> v_b (1 + m s_b), s_b = +-1 from seed words
         [20261053, crc32('P2|<session>:<unit>|<template>')].
    For each m: the fraction of verdicts flipped (own vs planted stratum; median over units), and the check's
    detection rate. Detection is reported two ways: the fraction of units whose check FAILS; and, per unit, the
    fraction of 200 bootstrap re-draws of its 12,000 validation replicates (seed words
    [20261053, crc32('boot|<P>|<m>|<session>:<unit>'), b]) in which the check fails, as the median over units.
    Reported: the smallest m flipping >= 5% of verdicts (median over units), and whether the check detects that m at
    >= 90%. "Detects" holds when the fraction of units failing is >= 0.90, with the median bootstrap detection reported
    beside it.
  - Outcome: PASS/FAIL per unit. The strata of failing units are listed for per-unit calibration of the verdict
    statistic only.
  - Integrity: every chunk read is verified against the manifest (a2_jobs.verify). Each assembled calibration used is
    recomputed from its chunks (calibrate_d16 radius and variances) and must match to 1e-12, or the run refuses.

Usage:
  a2_verdict_check.py --selftest     tiny synthetic manifest + chunks in a temporary directory (mechanics only)
  a2_verdict_check.py                THE CHECK: writes reread/results/H1/A2_calibration/verdict_check/
                                     {result.json, power.json, d23.json}
"""
import argparse
import json
import sys
import tempfile
import zlib
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import a2_jobs as J, config as CF  # noqa: E402
from engine import verdict  # noqa: E402

SEED = 20261053
AGREE_MIN = 0.98
B_FRACTION = 0.25
D23_SPLITS = 200
D23_MIN = 0.95
POWER_M = (0.025, 0.05, 0.10, 0.20, 0.40)
POWER_BOOT = 200
FLIP_TARGET = 0.05
DETECT_MIN = 0.90
BASE = CF.RESULTS / "A2_calibration"
TEMPLATES = ("Poisson", "GOE", "GUE")


def rng(*words):
    return np.random.default_rng([SEED] + [zlib.crc32(w.encode()) if isinstance(w, str) else int(w) for w in words])


# --------------------------------------------------------------------------------------------- the statistics
def classify(lnS, cal, bins):
    """Vectorised verdict.decide(distances_d16(...), radii, lattice=False) over rows of ln S. cal: {T: {v, radius}}.
    Returns (labels array of str, d_GUE array)."""
    tb = verdict.template_bins(bins)
    d = {t: np.max((lnS - np.log(tb[t])[None, :]) ** 2 / np.asarray(cal[t]["v"])[None, :], axis=1) for t in TEMPLATES}
    acc = np.stack([d[t] <= cal[t]["radius"] for t in TEMPLATES], axis=1)
    n_acc = acc.sum(axis=1)
    names = np.array(TEMPLATES)
    lab = np.where(n_acc == 1, names[np.argmax(acc, axis=1)], np.where(n_acc > 1, "AMBIGUOUS", "REJECT"))
    return lab, d["GUE"]


def check(lnS, own, stratum, bins, idx=None):
    """Criteria (A) and (B) on the rows `idx` (all rows if None)."""
    lo, go = classify(lnS, own, bins)
    ls, gs = classify(lnS, stratum, bins)
    return _crit(lo, go, ls, gs, own["GUE"]["radius"], idx)


def _crit(lo, go, ls, gs, r_gue, idx=None):
    if idx is not None:
        lo, go, ls, gs = lo[idx], go[idx], ls[idx], gs[idx]
    agree = float(np.mean(lo == ls))
    md = float(np.median(np.abs(go - gs)))
    mb = float(np.median(np.abs(go - r_gue)))
    return dict(class_agreement=agree, median_abs_dgue_diff=md, median_dist_from_boundary=mb,
                ratio=md / mb if mb > 0 else float("inf"), A=bool(agree >= AGREE_MIN), B=bool(md <= B_FRACTION * mb),
                passed=bool(agree >= AGREE_MIN and md <= B_FRACTION * mb))


def calib(rows, bins):
    return {t: verdict.calibrate_d16(rows[t], bins, t, q=CF.CAL_Q) for t in TEMPLATES}


def d23(lnS, cal_rows, bins, key, splits=D23_SPLITS):
    """P(PASS | exactly right): two calibrations from random halves of the unit's own calibration replicates."""
    n = next(iter(cal_rows.values())).shape[0]
    passes = []
    for k in range(splits):
        perm = rng(f"d23|{key}", k).permutation(n)
        a, b = perm[: n // 2], perm[n // 2: 2 * (n // 2)]
        ca = calib({t: cal_rows[t][a] for t in TEMPLATES}, bins)
        cb = calib({t: cal_rows[t][b] for t in TEMPLATES}, bins)
        passes.append(check(lnS, ca, cb, bins)["passed"])
    return dict(splits=splits, pass_rate=float(np.mean(passes)))


def planted(stratum, pattern, m, key, n_bins):
    out = {}
    for t in TEMPLATES:
        v = np.asarray(stratum[t]["v"], float)
        if pattern == "P1":
            f = np.full(n_bins, 1 + m)
        else:
            s = rng(f"P2|{key}|{t}").choice([-1.0, 1.0], n_bins)
            f = 1 + m * s
        out[t] = dict(v=v * f, radius=stratum[t]["radius"])
    return out


def power(lnS, own, stratum, bins, key, grid=POWER_M, boot=POWER_BOOT):
    lo, go = classify(lnS, own, bins)
    out = {}
    for P in ("P1", "P2"):
        for m in grid:
            ps = planted(stratum, P, m, key, len(bins))
            ls, gs = classify(lnS, ps, bins)
            base = _crit(lo, go, ls, gs, own["GUE"]["radius"])
            n = lnS.shape[0]
            fails = [not _crit(lo, go, ls, gs, own["GUE"]["radius"], rng(f"boot|{P}|{m}|{key}", b).integers(0, n, n))["passed"]
                     for b in range(boot)]
            out[f"{P}|{m!r}"] = dict(flip_fraction=1 - base["class_agreement"], check_fails=not base["passed"],
                                     boot_detection=float(np.mean(fails)), A=base["A"], B=base["B"], ratio=base["ratio"])
    return out


# --------------------------------------------------------------------------------------------------- the run
def load_unit(man, idx, cals, sid, uid):
    """The unit's validation ln S (12,000 x bins), its own calibration rows (3 x 2,000), and both assembled
    calibrations (recomputed from the chunks and required equal)."""
    st = {int(k): v for k, v in man["strata"].items()}[sid]
    lab = next(l for l, d in st.items() if uid in d["members"])
    oj, sj = J.unit_job_id(sid, uid, st[lab]["f_lo"]), J.stratum_job_id(sid, lab)
    bins = [tuple(b) for b in cals[sj]["bins"]]
    if [tuple(b) for b in cals[oj]["bins"]] != bins:
        raise RuntimeError(f"{sid}:{uid}: own and stratum calibrations are on different bins")

    def rows(jid, t, set_):
        n = man["n_cal"] if set_ == "cal" else man["n_val"]
        return np.concatenate([idx[(jid, t, set_, r0)]["rows"] for r0 in range(0, n, man["chunk"])])

    val = np.log(np.concatenate([rows(oj, t, "val") for t in TEMPLATES]))
    own_cal_rows = {t: rows(oj, t, "cal") for t in TEMPLATES}
    out = {}
    for name, jid in (("own", oj), ("stratum", sj)):
        c = calib({t: rows(jid, t, "cal") for t in TEMPLATES}, bins)
        for t in TEMPLATES:
            a = cals[jid]["templates"][t]
            if abs(a["radius"] - c[t]["radius"]) > 1e-12 * max(1, abs(a["radius"])) or \
                    not np.allclose(a["v"], c[t]["v"], rtol=1e-12, atol=0):
                raise RuntimeError(f"{jid}/{t}: assembled calibration differs from its chunks")
        out[name] = {t: dict(v=np.asarray(cals[jid]["templates"][t]["v"]), radius=cals[jid]["templates"][t]["radius"])
                     for t in TEMPLATES}
    return dict(stratum_label=lab, own_job=oj, stratum_job=sj, own_valid=cals[oj]["valid"], bins=bins, val=val,
                own_cal_rows=own_cal_rows, own=out["own"], stratum=out["stratum"])


def run(base=BASE, out=None, splits=D23_SPLITS, boot=POWER_BOOT, grid=POWER_M):
    base = Path(base)
    out = Path(out) if out else base / "verdict_check"
    man = json.loads((base / "JOBS.json").read_text())
    cals = json.loads((base / "assembled" / "job_calibrations.json").read_text())
    idx = J.verify(man, base / "chunks", load_rows=True)
    units, skipped, res, d23s, pw = [], [], {}, {}, {}
    for s_, uids in sorted(man["subsets"].items()):
        for uid in uids:
            u = load_unit(man, idx, cals, int(s_), int(uid))
            key = f"{int(s_)}:{int(uid)}"
            if not u["own_valid"]:
                skipped.append(dict(unit=key, reason="own calibration VOID", job=u["own_job"]))
                continue
            units.append(key)
            res[key] = dict(stratum=u["stratum_label"], own_job=u["own_job"], stratum_job=u["stratum_job"],
                            **check(u["val"], u["own"], u["stratum"], u["bins"]))
            d23s[key] = d23(u["val"], u["own_cal_rows"], u["bins"], key, splits)
            pw[key] = power(u["val"], u["own"], u["stratum"], u["bins"], key, grid, boot)
    rates = [v["pass_rate"] for v in d23s.values()]
    d23_rec = dict(per_unit=d23s, min=float(min(rates)) if rates else None, median=float(np.median(rates)) if rates else None,
                   required=D23_MIN, passed=bool(rates and min(rates) >= D23_MIN), splits=splits, seed_base=SEED)
    summ = {}
    for P in ("P1", "P2"):
        for m in grid:
            k = f"{P}|{m!r}"
            summ[k] = dict(median_flip_fraction=float(np.median([pw[u][k]["flip_fraction"] for u in units])),
                           fraction_units_failing=float(np.mean([pw[u][k]["check_fails"] for u in units])),
                           median_boot_detection=float(np.median([pw[u][k]["boot_detection"] for u in units])))
    target = {}
    for P in ("P1", "P2"):
        hit = [m for m in grid if summ[f"{P}|{m!r}"]["median_flip_fraction"] >= FLIP_TARGET]
        if hit:
            k = f"{P}|{hit[0]!r}"
            target[P] = dict(smallest_m_flipping_5pct=hit[0], fraction_units_failing=summ[k]["fraction_units_failing"],
                             median_boot_detection=summ[k]["median_boot_detection"],
                             detected_at_90pct=bool(summ[k]["fraction_units_failing"] >= DETECT_MIN))
        else:
            target[P] = dict(smallest_m_flipping_5pct=None, note=f"no m in the grid flips >= {FLIP_TARGET:.0%}")
    power_rec = dict(grid=list(grid), boot=boot, per_unit=pw, summary=summ, target=target, seed_base=SEED)
    failing = sorted(k for k, v in res.items() if not v["passed"])
    result = dict(criteria=__doc__, units=units, skipped=skipped, per_unit=res,
                  n_pass=len(units) - len(failing), n_fail=len(failing), failing=failing,
                  strata_for_per_unit_verdict_calibration=sorted({f"{k.split(':')[0]}:{res[k]['stratum']}"
                                                                  for k in failing}),
                  outcome=("PASS" if not failing else "FAIL"), d23=dict(min=d23_rec["min"], median=d23_rec["median"],
                                                                         passed=d23_rec["passed"]), power=target)
    out.mkdir(parents=True, exist_ok=True)
    for name, obj in (("result.json", result), ("power.json", power_rec), ("d23.json", d23_rec)):
        (out / name).write_text(json.dumps(obj, indent=1, sort_keys=True, default=float) + "\n")
    print(json.dumps({k: result[k] for k in ("outcome", "n_pass", "n_fail", "failing", "skipped", "d23", "power")},
                     indent=1, default=float))
    return result


# ------------------------------------------------------------------------------------------------------ selftest
def selftest():
    """A tiny synthetic manifest (2 sessions x 2 units per stratum), its chunks, assembly-style job calibrations, then
    the full check at tiny sizes, all in a temporary directory. Mechanics only."""
    from reread.h1 import a2_assemble as AS
    from gates import common as C
    units = []
    for sid in (1, 2):
        for i in range(8):
            units.append(dict(session_id=sid, unit_id=100 * sid + i, n_qualifying=4000 + 100 * i, counts=[35] * 6,
                              f_lo_unit=0.15, cond_rates={"a": 10.0, "b": 10.0 + i, "c": 10.0 - i / 2},
                              conditions_refused=[]))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        man, _ = J.build(units, 4000, n_cal=60, n_val=40, chunk=20)
        (d / "JOBS.json").write_text(json.dumps(man))
        env, csha = C.environment(), J.code_sha()
        cap = C.cap_memory
        C.cap_memory = lambda gb: None
        try:
            for jid, t, s, r0, r1 in J.tasks(man):
                J.compute_chunk((man["jobs"][jid], t, s, r0, r1, "workstation", str(d / "chunks"), env, csha))
        finally:
            C.cap_memory = cap
        idx = J.verify(man, d / "chunks", load_rows=True)
        cals = {jid: AS.job_calibrations(man, idx, jid, B=20) for jid in man["jobs"]}
        for c in cals.values():
            c["valid"] = True                          # 40 validation rows cannot pass Wilson: mechanics only
        (d / "assembled").mkdir()
        (d / "assembled" / "job_calibrations.json").write_text(json.dumps(cals))
        r = run(base=d, out=d / "verdict_check", splits=10, boot=10, grid=(0.05, 0.4))
        files = sorted(p.name for p in (d / "verdict_check").iterdir())
    return dict(ok=True, files=files, outcome=r["outcome"], n_units=len(r["units"]), d23=r["d23"], power=r["power"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        print(json.dumps(selftest(), indent=1, default=float))
    else:
        run()


if __name__ == "__main__":
    main()

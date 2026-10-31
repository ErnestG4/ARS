"""Calibration structures of the mechanistic report (reread/H1_MECH_RULE.md §0, §1 F4, §2b).

  F1/F2   one per A2 stratum (JOBS.json `strata`; ≤ 48): the medoid's segment counts (A2's job), the stratum f_lo, the
          D16 bins, T_seg (the medoid's median segment count), j, the testable bins, the low band, and f_p per target.
  F4      24 groups = session × A2 event-count half (E0 = E0M0 ∪ E0M1; E1 = E1M0 ∪ E1M1); the VOID unit is not a
          member; medoid = the member nearest the group's median qualifying-event count, ties to the lower unit_id
          (reread.h1.strata.medoid, the same rule).
  members A2's validation subset (JOBS.json `subsets`) minus the VOID unit: 26 units; each against its own stratum
          (F1, F2) and its own group (F4).

Rates. F4's families, the F4 member check and the U / G confounds need, per unit, the blank rate, the between-
presentation rate and the mean rate over the drifting-grating span. structures.json carries only the (orientation, TF)
rates, so these come from a rates file (`--prepare-rates`, REAL DATA, NOT RUN: BUILD_NOTES Q1). The stand-in builder
derives the same summaries from synthetic trains through the same function (unit_summary).
"""
import argparse
import hashlib
import json
import re
import sys
import zlib
from pathlib import Path

import numpy as np

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1 import data as D, strata as A2S  # noqa: E402
from reread.h1.mech import config as CF, stats as ST, tables as TB  # noqa: E402
from engine import verdict  # noqa: E402
import negatives as Ng  # noqa: E402

_LAB = re.compile(r"^E([01])M([01])$")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stratum_index(label):
    m = _LAB.match(label)
    if not m:
        raise ValueError(f"stratum label {label!r} is not E?M? (a split stratum has no index in the rule's seed words)")
    return 2 * int(m.group(1)) + int(m.group(2))


# ------------------------------------------------------------------------------------------------------ A2 inputs
def load_a2(structures=CF.A2_STRUCTURES, jobs=CF.A2_JOBS):
    st = json.loads(Path(structures).read_text())["units"]
    man = json.loads(Path(jobs).read_text())
    units = {(int(u["session_id"]), int(u["unit_id"])): u for u in st}
    strata = {int(s): v for s, v in (man.get("strata_current") or man["strata"]).items()}
    subsets = {int(s): [int(u) for u in v] for s, v in man["subsets"].items()}
    return dict(units=units, strata=strata, subsets=subsets, jobs=man["jobs"], n_min=int(man["n_min"]),
                inputs=dict(structures=str(structures), structures_sha256=sha_file(structures), jobs=str(jobs),
                            jobs_sha256=sha_file(jobs)))


def f12_structure(sid, lab, d, counts, f_lo):
    bins = verdict.band_bins_d16(f_lo)
    T = float(np.median(counts))
    j = ST.f2_offset(T)
    tb = ST.f2_testable(len(bins), j)
    fp = {repr(t): ST.nearest_testable(bins, tb, t) for t in CF.F2_TARGETS}
    cen = ST.bin_centres(bins)
    return dict(struct_id=f"s{sid}_{lab}", session_id=int(sid), label=lab, idx=stratum_index(lab),
                medoid=int(d["medoid"]), members=[int(u) for u in d["members"]], counts=[int(c) for c in counts],
                f_lo=float(f_lo), n_bins=len(bins), bins=[[float(a), float(b)] for a, b in bins], T_seg=T, j=j,
                testable=tb, testable_centres=[cen[b] for b in tb], low_band=list(range(min(CF.LOW_BAND_BINS, len(bins)))),
                f_p_bins={k: v for k, v in fp.items()},
                f_p_centres={k: (cen[v] if v is not None else None) for k, v in fp.items()})


def f12_structures(a2):
    out = []
    for sid in sorted(a2["strata"]):
        for lab, d in sorted(a2["strata"][sid].items()):
            job = a2["jobs"].get(f"s{sid}_{lab}")
            med = a2["units"][(sid, int(d["medoid"]))]
            if job is None or [int(c) for c in job["counts"]] != [int(c) for c in med["counts"]] \
                    or float(job["f_lo"]) != float(d["f_lo"]) or int(job["unit_id"]) != int(d["medoid"]):
                raise RuntimeError(f"A2 job s{sid}_{lab} disagrees with structures.json / its stratum")
            out.append(f12_structure(sid, lab, d, med["counts"], d["f_lo"]))
    return out


def f4_groups(a2, void=CF.VOID_UNIT):
    out = []
    for sid in sorted(a2["strata"]):
        for e in (0, 1):
            mem = sorted({int(u) for lab, d in a2["strata"][sid].items() if lab.startswith(f"E{e}")
                          for u in d["members"]} - ({void[1]} if sid == void[0] else set()))
            if not mem:
                continue
            med = A2S.medoid([a2["units"][(sid, u)] for u in mem])
            out.append(dict(struct_id=f"s{sid}_E{e}", session_id=int(sid), idx=e, members=mem, medoid=int(med["unit_id"]),
                            median_events=float(np.median([a2["units"][(sid, u)]["n_qualifying"] for u in mem]))))
    return out


def member_list(a2, void=CF.VOID_UNIT):
    out = []
    for sid in sorted(a2["subsets"]):
        for uid in a2["subsets"][sid]:
            if (sid, uid) == tuple(void):
                continue
            lab = next(l for l, d in a2["strata"][sid].items() if uid in [int(x) for x in d["members"]])
            out.append(dict(session_id=int(sid), unit_id=int(uid), stratum=f"s{sid}_{lab}", group=f"s{sid}_{lab[:2]}",
                            idx_stratum=stratum_index(lab), idx_group=int(lab[1]),
                            counts=[int(c) for c in a2["units"][(sid, uid)]["counts"]]))
    return out


def readable_units(a2, void=CF.VOID_UNIT):
    """The units the data read covers: every member of a stratum, minus the VOID unit (A2's 221 readable units)."""
    out = []
    for sid in sorted(a2["strata"]):
        for lab, d in sorted(a2["strata"][sid].items()):
            for u in d["members"]:
                if (sid, int(u)) != tuple(void):
                    out.append(dict(session_id=sid, unit_id=int(u), stratum=f"s{sid}_{lab}", group=f"s{sid}_{lab[:2]}"))
    return sorted(out, key=lambda x: (x["session_id"], x["unit_id"]))


def listed_not_read(a2, n_min=CF.N_MIN, void=CF.VOID_UNIT):
    below = sorted(f"s{s}_u{u}" for (s, u), v in a2["units"].items() if v["n_qualifying"] < n_min)
    return dict(below_N_min=below, n_below_N_min=len(below), void=[f"s{void[0]}_u{void[1]}"])


def check_void(cal_final=CF.A2_CAL_FINAL, void=CF.VOID_UNIT):
    """Fail closed: the VOID unit must be the only invalid A2 calibration among the qualified units."""
    c = json.loads(Path(cal_final).read_text())
    bad = sorted(k for k, v in c.items() if not v.get("valid"))
    if bad != [f"{void[0]}:{void[1]}"]:
        raise RuntimeError(f"A2's invalid calibrations are {bad}, not the rule's VOID unit {void}")
    return bad


# ----------------------------------------------------------------------------------------------------- rates
def unit_summary(session_id, unit_id, spikes, tab):
    """A unit's A2 structure (reread.h1.strata.unit_structure, unchanged) plus the rates the F4 families and the U / G
    arms need, from its spike train on the table. Counts only; nothing here is a statistic of spike timing."""
    trials, labels, lrec = D.presentation_trials(spikes, tab.pres)
    st = A2S.unit_structure(session_id, unit_id, trials, labels)
    u = Ng.dedup(np.sort(np.asarray(spikes, float)))
    sc = tab.sc
    te = u[(u >= sc["t0"]) & (u <= sc["t1"])]
    n_in = int(sum(((te >= s) & (te < e)).sum() for s, e in zip(sc["start"], sc["stop"])))   # lam_loo_grid's windows
    t_in = float(np.sum(sc["stop"] - sc["start"]))
    nb = sum(len(ev) for (ev, _), lab in zip(trials, labels) if lab == "blank")
    tbk = sum(dur for (_, dur), lab in zip(trials, labels) if lab == "blank")
    n_pres = sum(len(ev) for ev, _ in trials)
    t_pres = sum(dur for _, dur in trials)
    st.update(n_epoch=int(te.size), span=tab.span, span_rate=te.size / tab.span,
              between_rate=(te.size - n_in) / (tab.span - t_in), blank_rate=(nb / tbk if tbk > 0 else float("nan")),
              in_presentation_rate=n_pres / t_pres, load=lrec)
    return st


def rates_of(rates, sid, uid):
    r = rates[f"{sid}:{uid}"]
    return dict(cond_rates=r["cond_rates"], blank_rate=r["blank_rate"], between_rate=r["between_rate"],
                span_rate=r["span_rate"], in_presentation_rate=r["in_presentation_rate"])


def prepare_rates(out, ruling, a2=None, data_root=None, stimulus_dir=None):
    """REAL DATA. Reads the spike trains of the 222 N_min-qualified units (counts only) to write their rate summaries.
    NOT RUN in this build: the rule's §0 'Sequence' forbids reading real spikes before the gates, and the F4 families
    need these rates (BUILD_NOTES Q1). It refuses without a ruling string, which it records."""
    if not ruling or not ruling.strip():
        raise SystemExit("REFUSED: --prepare-rates reads real spikes; pass --ruling '<Will's ruling, DECISIONS.md entry>'")
    from reread.h1 import config as H1, run_h1 as R
    pre = R.preflight()
    a2 = a2 or load_a2()
    data_root = Path(data_root or H1.ALLEN_CACHE)
    man = D.manifest(Path(stimulus_dir or H1.STIMULUS) / "MANIFEST.json")
    rows = {}
    for sid in sorted(a2["strata"]):
        uids = sorted({int(u) for d in a2["strata"][sid].values() for u in d["members"]})
        tab = TB.load_table(sid)
        sp, rec = D.load_spikes(data_root / f"session_{sid}" / f"session_{sid}.nwb", uids, man[f"session_{sid}"]["nwb_sha256"])
        for u in uids:
            s = unit_summary(sid, u, sp[u], tab)
            a = a2["units"][(sid, u)]
            if s["counts"] != a["counts"] or s["cond_rates"] != a["cond_rates"]:
                raise RuntimeError(f"s{sid}_u{u}: recomputed structure differs from A2's structures.json")
            rows[f"{sid}:{u}"] = {k: v for k, v in s.items() if k != "counts"}
    Path(out).write_text(json.dumps(dict(ruling=ruling, preflight=pre, inputs=a2["inputs"], rates=rows), indent=1,
                                    sort_keys=True, default=float) + "\n")
    return 0


def gap_summary(spikes, tab):
    """Correction M4: the unit's per-segment gap counts and rates (gaps.counts; COUNTS ONLY, inside the epoch)."""
    from reread.h1.mech import gaps as GP
    u = Ng.dedup(np.sort(np.asarray(spikes, float)))
    te = u[(u >= tab.sc["t0"]) & (u <= tab.sc["t1"])]
    gm = GP.gap_model(tab.session_id, tab.first_n)
    c = GP.counts(gm, te)
    return dict(gap_counts={k: [int(n), float(sec)] for k, (n, sec) in sorted(c.items())},
                gap_rates={k: (n / sec if sec > 0 else 0.0) for k, (n, sec) in sorted(c.items())},
                gap_model=gm.record())


def prepare_gap_rates(out, ruling, a2=None, data_root=None, stimulus_dir=None):
    """REAL DATA (counts only), Correction M4: per-segment gap rates of the 222 N_min-qualified units. Run only after
    M4 is committed (sealed). Refuses without a ruling string, which it records."""
    if not ruling or not ruling.strip():
        raise SystemExit("REFUSED: --prepare-gap-rates reads real spikes; pass --ruling '<Will's ruling>'")
    from reread.h1 import config as H1, run_h1 as R
    pre = R.preflight()
    a2 = a2 or load_a2()
    data_root = Path(data_root or H1.ALLEN_CACHE)
    man = D.manifest(Path(stimulus_dir or H1.STIMULUS) / "MANIFEST.json")
    rows = {}
    for sid in sorted(a2["strata"]):
        uids = sorted({int(u) for d in a2["strata"][sid].values() for u in d["members"]})
        tab = TB.load_table(sid)
        sp, rec = D.load_spikes(data_root / f"session_{sid}" / f"session_{sid}.nwb", uids, man[f"session_{sid}"]["nwb_sha256"])
        for u in uids:
            rows[f"{sid}:{u}"] = gap_summary(sp[u], tab)
    Path(out).write_text(json.dumps(dict(ruling=ruling, preflight=pre, inputs=a2["inputs"], gap_rates=rows), indent=1,
                                    sort_keys=True, default=float) + "\n")
    return 0


# ------------------------------------------------------------------------------------------------- stand-ins
STANDIN_SESSION = 754312389            # the D22 instance
# (base Hz, tuning amplitude, preferred orientation): two low-count weakly tuned and two high-count strongly tuned
# units, so the session's E and M halves coincide: 2 strata (E0M0, E1M1) and 2 groups (E0, E1).
STANDIN_UNITS = ((14.0, 0.10, 0.0), (15.0, 0.15, 45.0), (24.0, 0.50, 90.0), (26.0, 0.60, 135.0))
STANDIN_SEED = (20261060, zlib.crc32(b"H1.MECH.DRYRUN.standin"))


def standin_trains(tab, units=STANDIN_UNITS):
    """Synthetic stand-in units (rule §5 step 0): Poisson trains placed on a real session table. Per (orientation, TF)
    condition a constant rate base (1 + a cos 2(θ − pref)); blank: base; between presentations: base / 2."""
    out = {}
    for i, (base, a, pref) in enumerate(units):
        g = np.random.default_rng(list(STANDIN_SEED) + [tab.session_id, i])
        cond = {}
        for lab, o in zip(tab.labels, tab.sc["ori"]):
            if lab != "blank":
                cond[lab] = base * (1 + a * np.cos(2 * np.deg2rad(o - pref)))
        out[900000000 + i] = (Ng.dedup(_piecewise(tab, cond, base, base / 2, g)), dict(base=base, a=a, pref=pref))
    return out


def _piecewise(tab, cond, blank, between, g):
    from reread.h1.mech import gen
    return gen.table_train(tab, cond, blank, between, 0.0, g)


def build_standin(out_dir, first_n=None, session_id=STANDIN_SESSION, n_min=0):
    """Writes out_dir/standin_spikes.npz (the synthetic trains), standin_structures.json (structures.json schema),
    standin_jobs.json (A2's JOBS.json schema: strata, subsets, jobs) and standin_rates.json, all via the real data
    path (tables.load_table -> data.presentation_trials -> strata.unit_structure / unit_summary)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tab = TB.load_table(session_id, first_n)
    trains = standin_trains(tab)
    units, rates = [], {}
    for uid, (t, par) in sorted(trains.items()):
        s = unit_summary(session_id, uid, t, tab)
        units.append({k: s[k] for k in ("session_id", "unit_id", "n_qualifying", "counts", "cond_rates", "f_lo_unit",
                                        "conditions_refused")})
        rates[f"{session_id}:{uid}"] = dict({k: v for k, v in s.items() if k != "counts"}, standin=par,
                                            osi_standin=float(par["a"]))
    st = A2S.assign(units, n_min)
    sub = A2S.subsets(units, n_min)
    by = {(u["session_id"], u["unit_id"]): u for u in units}
    jobs = {}
    for sid, ss in st.items():
        for lab, d in ss.items():
            med = by[(sid, d["medoid"])]
            jobs[f"s{sid}_{lab}"] = dict(job_id=f"s{sid}_{lab}", kind="stratum", session_id=sid, stratum=lab,
                                         unit_id=med["unit_id"], counts=med["counts"], f_lo=d["f_lo"])
    np.savez(out_dir / "standin_spikes.npz", **{f"s{session_id}_u{u}": t for u, (t, _) in trains.items()})
    (out_dir / "standin_structures.json").write_text(json.dumps(dict(units=units), indent=1) + "\n")
    (out_dir / "standin_jobs.json").write_text(json.dumps(dict(n_min=n_min, strata=st, subsets=sub, jobs=jobs),
                                                          indent=1) + "\n")
    (out_dir / "standin_gap_rates.json").write_text(json.dumps(dict(
        ruling="synthetic stand-ins (dry run)",
        gap_rates={f"{session_id}:{uid}": gap_summary(t, tab) for uid, (t, _) in sorted(trains.items())}),
        indent=1, sort_keys=True, default=float) + "\n")
    (out_dir / "standin_rates.json").write_text(json.dumps(dict(ruling="synthetic stand-ins (dry run)", rates=rates),
                                                           indent=1, sort_keys=True, default=float) + "\n")
    # A2's validity file: every stand-in valid except none; the VOID rule is not exercised by stand-ins
    return dict(table=tab.record(), strata={str(k): v for k, v in st.items()}, subsets={str(k): v for k, v in sub.items()},
                units=[u["unit_id"] for u in units])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare-rates", action="store_true", help="REAL DATA (not run in the build; BUILD_NOTES Q1)")
    ap.add_argument("--prepare-gap-rates", action="store_true", help="REAL DATA, counts only (Correction M4)")
    ap.add_argument("--ruling", default="")
    ap.add_argument("--out", default=str(CF.RATES_DEFAULT))
    ap.add_argument("--standin", help="build the dry-run stand-in inputs into this directory")
    ap.add_argument("--first-n", type=int)
    ap.add_argument("--summary", action="store_true", help="print the F1/F2 strata, F4 groups and members (no data)")
    a = ap.parse_args()
    if a.prepare_rates:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        return prepare_rates(a.out, a.ruling)
    if a.prepare_gap_rates:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        return prepare_gap_rates(a.out, a.ruling)
    if a.standin:
        print(json.dumps(build_standin(a.standin, a.first_n), indent=1, default=float))
        return 0
    if a.summary:
        a2 = load_a2()
        f12, f4, mem = f12_structures(a2), f4_groups(a2), member_list(a2)
        print(json.dumps(dict(n_f12=len(f12), n_f4=len(f4), n_members=len(mem), n_readable=len(readable_units(a2)),
                              f4=[{k: g[k] for k in ("struct_id", "medoid", "median_events")} | {"n": len(g["members"])}
                                  for g in f4]), indent=1))
        return 0
    ap.error("one of --prepare-rates, --standin, --summary")


if __name__ == "__main__":
    sys.exit(main())

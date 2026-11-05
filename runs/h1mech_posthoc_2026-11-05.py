# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 mech, post-hoc and descriptive (Will 2026-11-05). Not verdicts; nothing here is interpreted. Opens committed
results read-only and writes only to reread/results/H1/mech/posthoc/.

  (a) period2_metadata.json   the drifting-grating presentation tables only (sha256-pinned CSVs; no spike data):
      is there period-two structure (alternating conditions, durations, gaps, blanks, frame timing) in the sessions
      and DG blocks of the 11 units with F4 max_Ch > c*_g? The other 7 sessions are tabulated alongside as context.
  (b) f2_f4_overlap.json      the two units in both F2's eight and F4's eleven: F2's argmax bin (cycles per mean
      spacing, and the rule's descriptive Hz = centre x in-presentation rate, warped by the unfold) beside each F4
      family's frequency (fraction x f_base) and its odd multiple of f_base/2.
  (c) oscillation_units.json  the 8 F2 "oscillation" units: peak bin, descriptive Hz, session, area (Allen
      units.csv -> channels.csv ecephys_structure_acronym; no cortical layer is in the cache), OSI and OSI tercile.

  python runs/h1mech_posthoc_2026-11-05.py
"""
import collections
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from reread.h1 import config as H1, data as D  # noqa: E402

M = R / "reread/results/H1/mech"
U = M / "read/read1/units"
OUT = M / "posthoc"
FRAME_HZ = 60.0
BLOCK_GAP_S = 100.0
LABEL = "POST-HOC, descriptive (Will 2026-11-05): not a verdict; not interpreted"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def units():
    return {(int(p.parent.name), int(p.stem)): json.loads(p.read_text()) for p in sorted(U.glob("*/*.json"))}


def alternation(x):
    """For a series x_0..x_{n-1}: lag-1 and lag-2 autocorrelation, the alternating component
    |mean((-1)^i (x_i - mean))| / sd, and the even- and odd-index means. A pure period-two series gives r1 = -1,
    r2 = +1 and an alternating component of 1; a constant series gives None."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size < 4 or np.std(x) == 0:
        return dict(n=int(x.size), constant=True, value=float(x[0]) if x.size else None)
    z = (x - x.mean()) / x.std()
    sgn = (-1.0) ** np.arange(z.size)
    return dict(n=int(x.size), constant=False, r1=float(np.mean(z[:-1] * z[1:])), r2=float(np.mean(z[:-2] * z[2:])),
                alternating_component=float(abs(np.mean(sgn * z))), even_mean=float(x[::2].mean()),
                odd_mean=float(x[1::2].mean()),
                null_sd_alternating_component=float(1 / np.sqrt(z.size)))


def top(vals, k=6, nd=4):
    c = collections.Counter(round(float(v), nd) for v in vals)
    return [[v, n] for v, n in c.most_common(k)]


def block_stats(df):
    st, sp = df["start_time"].to_numpy(), df["stop_time"].to_numpy()
    dur, isi = sp - st, np.diff(st)
    gap = st[1:] - sp[:-1]
    cond = df["condition"].tolist()
    blank = np.array([c == "blank" for c in cond], float)
    p = np.array(list(collections.Counter(cond).values()), float) / len(cond)
    frames_isi = isi * FRAME_HZ
    return dict(
        n=len(df), t0=float(st[0]), t1=float(sp[-1]),
        start_to_start_s=dict(median=float(np.median(isi)), min=float(isi.min()), max=float(isi.max()),
                              most_common=top(isi), alternation=alternation(isi)),
        duration_s=dict(median=float(np.median(dur)), most_common=top(dur), alternation=alternation(dur)),
        gap_s=dict(median=float(np.median(gap)), most_common=top(gap), alternation=alternation(gap)),
        frames_start_to_start=dict(most_common=top(np.round(frames_isi), nd=0),
                                   fractional_part_most_common=top(frames_isi - np.round(frames_isi), nd=2),
                                   alternation=alternation(np.round(frames_isi))),
        conditions=dict(n_distinct=len(set(cond)),
                        same_as_next=float(np.mean([a == b for a, b in zip(cond, cond[1:])])),
                        same_as_next_but_one=float(np.mean([a == b for a, b in zip(cond, cond[2:])])),
                        expected_if_unordered=float(np.sum(p ** 2))),
        blank=dict(n=int(blank.sum()), fraction_at_even_index=float(blank[::2].sum() / max(blank.sum(), 1)),
                   alternation=alternation(blank)),
        orientation=alternation(df["orientation"].to_numpy(float)),
        temporal_frequency=alternation(df["temporal_frequency"].to_numpy(float)))


def split_blocks(df):
    """(stimulus_block ids, rows) per DG block; load_presentations keeps the CSV's row order."""
    st = df["start_time"].to_numpy()
    cut = np.r_[0, np.nonzero(np.diff(st) > BLOCK_GAP_S)[0] + 1, len(df)]
    return [(a, b) for a, b in zip(cut[:-1], cut[1:])]


def half_multiple(frac):
    """frac as a multiple of f_base/2, and whether that multiple is odd."""
    m = Fraction(frac) * 2
    return dict(multiple_of_f_base_over_2=str(m), odd_integer=m.denominator == 1 and m.numerator % 2 == 1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    recs = units()
    th = {}
    gates4 = json.loads((M / "assembled/gates_F4.json").read_text())["groups"]
    f4 = sorted(k for k, r in recs.items() if r["F4"]["lock_readout"].get("locked"))
    f2 = sorted(k for k, r in recs.items() if r["F2"].get("label") == "fires" and not r["F2"].get("not_separated_from"))
    man = D.manifest()

    # (a) the presentation tables
    sessions = sorted({k[0] for k in recs})
    f4_sessions = sorted({k[0] for k in f4})
    tabs = {}
    for sid in sessions:
        df, rec = D.load_presentations(sid, man=man)
        raw = pd.read_csv(rec["path"])["stimulus_block"].to_numpy(float)
        cuts = split_blocks(df)
        blocks = [df.iloc[a:b].reset_index(drop=True) for a, b in cuts]
        ids = [sorted({int(x) for x in raw[a:b]}) for a, b in cuts]
        f_base = 1.0 / float(np.median(np.diff(df["start_time"].to_numpy())))
        k0 = next(k for k in sorted(recs) if k[0] == sid)
        lines = [dict(f=x["f"], f_over_f_base=x["f"] / f_base, declared_D17=x.get("declared_D17"),
                      status=x.get("status")) for x in recs[k0]["F3"]["lines"]]
        tabs[str(sid)] = dict(
            csv=rec["path"].replace(str(R) + "/", ""), csv_sha256=rec["sha256"], n=rec["n"],
            has_f4_units=sid in f4_sessions, f4_units=[u for s, u in f4 if s == sid],
            f_base_hz=f_base, f_base_over_2_hz=f_base / 2,
            timing_lines_F3=dict(note="positions of F3's named lines (from the table only); the C values are not "
                                      "copied here", lines=lines),
            whole_epoch=block_stats(df),
            dg_blocks=[dict(stimulus_block=i, **block_stats(b)) for i, b in zip(ids, blocks)])
    fam = {f"{s}/{u}": dict(group=recs[(s, u)]["group"], max_Ch=recs[(s, u)]["F4"]["max_Ch"],
                            c_star=gates4[recs[(s, u)]["group"]]["c_star"],
                            families=[dict(fundamental=f["fundamental"], members=f["members"],
                                           **half_multiple(f["fundamental"]))
                                      for f in recs[(s, u)]["F4"]["lock_readout"]["families"]])
           for s, u in f4}
    (OUT / "period2_metadata.json").write_text(json.dumps(dict(
        label=LABEL, question="(a) period-two structure in the presentation tables of the 11 F4 units' sessions and "
                              "DG blocks; table metadata only, no spike data",
        method=dict(blocks=f"DG blocks split where start-to-start > {BLOCK_GAP_S} s",
                    alternation="r1, r2 = lag-1, lag-2 autocorrelation of the standardised series; alternating "
                                "component = |mean((-1)^i z_i)|; a pure period-two series gives r1 = -1, r2 = +1, "
                                "component 1; for an unordered series the component's SD is about 1/sqrt(n)",
                    frames=f"start-to-start x {FRAME_HZ:g} Hz", conditions="(orientation, TF), blank its own"),
        f4_units=fam, sessions=tabs), indent=1, default=float) + "\n")

    # (b) the two units in both lists
    both = sorted(set(f4) & set(f2))
    ov = {}
    for s, u in both:
        r = recs[(s, u)]
        fb = r["F3"]["f_base"]
        hz = r["F2"]["argmax_centre"] * r["in_presentation_rate"]
        ov[f"{s}/{u}"] = dict(
            F2=dict(argmax_bin=r["F2"]["argmax_bin"], argmax_centre_cycles_per_spacing=r["F2"]["argmax_centre"],
                    P=r["F2"]["P"], c_P=r["F2"]["c_P"], in_presentation_rate_hz=r["in_presentation_rate"],
                    descriptive_hz=hz, coverage=r["F2"]["coverage"],
                    descriptive_hz_over_f_base_over_2=hz / (fb / 2)),
            F4=dict(f_base_hz=fb, max_Ch=r["F4"]["max_Ch"], families=[
                dict(fundamental=f["fundamental"], members=f["members"], **half_multiple(f["fundamental"]),
                     fundamental_hz=float(Fraction(f["fundamental"])) * fb,
                     member_hz=[float(Fraction(m)) * fb for m in f["members"]])
                for f in r["F4"]["lock_readout"]["families"]]),
            note="F2's Hz is the rule's descriptive coverage (bin centre x in-presentation mean rate, warped by the "
                 "unfold), not a physical frequency estimate; F4's is fraction x f_base in physical time")
    (OUT / "f2_f4_overlap.json").write_text(json.dumps(dict(
        label=LABEL, question="(b) F2 peak vs F4 family",
        status="NOT COMPARABLE (Will 2026-11-05): F2 peaks are in unfolded coordinates (cycles per mean spacing); F4 "
               "families are fractions of f_base in physical time. The values are kept for the record only.",
        units=ov), indent=1, default=float) + "\n")

    # (c) the 8 oscillation units
    b, _ = D.load_banked()
    osi = {(int(s), int(u)): float(o) for s, u, o in b[["session_id", "unit_id", "osi"]].itertuples(index=False)}
    summ = json.loads((M / "read/read1/summary.json").read_text())
    q1, q2 = summ["osi_tercile_edges"]
    uc = Path(H1.ALLEN_CACHE) / "units.csv"
    cc = Path(H1.ALLEN_CACHE) / "channels.csv"
    ut = pd.read_csv(uc, usecols=["id", "ecephys_channel_id"]).set_index("id")["ecephys_channel_id"]
    ct = pd.read_csv(cc, usecols=["id", "ecephys_structure_acronym", "probe_vertical_position"]).set_index("id")
    rows = []
    for s, u in f2:
        r = recs[(s, u)]
        o = osi.get((s, u), float("nan"))
        ch = int(ut.get(u)) if u in ut.index else None
        rows.append(dict(session_id=s, unit_id=u, stratum=r["stratum"], P=r["F2"]["P"], c_P=r["F2"]["c_P"],
                         argmax_centre_cycles_per_spacing=r["F2"]["argmax_centre"],
                         descriptive_hz=r["F2"]["argmax_centre"] * r["in_presentation_rate"],
                         in_presentation_rate_hz=r["in_presentation_rate"],
                         area=None if ch is None else str(ct.loc[ch, "ecephys_structure_acronym"]),
                         probe_vertical_position_um=None if ch is None else float(ct.loc[ch, "probe_vertical_position"]),
                         osi=o, osi_tercile=None if not np.isfinite(o) else ("T1" if o <= q1 else "T2" if o <= q2 else "T3"),
                         also_in_F4_eleven=(s, u) in set(f4)))
    (OUT / "oscillation_units.json").write_text(json.dumps(dict(
        label=LABEL, sources=dict(units_csv=str(uc), units_csv_sha256=sha(uc), channels_csv=str(cc),
                                  channels_csv_sha256=sha(cc), osi="the banked unit table (reread/h1/data.load_banked)",
                                  osi_tercile_edges=[q1, q2]),
        layer="not available: the Allen cache's units/channels tables carry the structure acronym, not a cortical layer",
        caveat="The population excess of F2 positives is conditional on the null calibration: the member check "
               "(§2b) failed for 3 of 26 members on F2 and VOIDed 3 strata, so the shared nulls are not valid for "
               "every member; the strata that passed are validated on their medoid and checked members only.",
        units=rows), indent=1, default=float) + "\n")
    print(json.dumps(dict(f4=len(f4), f2_clean=len(f2), both=[f"{s}/{u}" for s, u in both],
                          sessions=len(tabs)), indent=None))


if __name__ == "__main__":
    main()

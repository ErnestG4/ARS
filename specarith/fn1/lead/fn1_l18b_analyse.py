# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18b analysis (Will, 2026-11-04), committed BEFORE the run. Descriptive; the readings are the committed signatures,
not a sealed verdict.

Inputs: the run record (fn1_l18b_run.py), the committed h = 1 references (results/h2/FN1H2_REFS.json), (★)'s committed
predictions (D′ = 5: FN1H2_PRED.json 7cf50f19…; D′ = 13, 17: FN1_L18_PRED.json b3f6957c…), and the root-number
covariate (FN1_L18B_ROOTNO.json c7d98fcd…).

Validity first: status DONE and the plus-half anchor (L18's thin R, bit for bit) in every field; otherwise VOID or
INCOMPLETE, with no reading.

Per field, D′ and β: ΔR⁺ = R(plus) − R_ref, ΔR⁻ = R(minus) − R_ref (mirrored, each normalised by its own N/K).
(★) gives both halves the same ΔR★ = ½[R★(C) + R★(C + 2 log D′)] − R★(C), under X and under N.
- difference ΔR⁺ − ΔR⁻ (the cross term); (★) predicts 0;
- sum ΔR⁺ + ΔR⁻ (the twisted family's own variance); (★) predicts 2ΔR★.
Counts per cell (nine fields; hi = max(★X, ★N), lo = min(★X, ★N)):
  k⁺_exc = #{ΔR⁺ > hi}; k⁻_exc = #{ΔR⁻ > hi}; k⁻_def = #{ΔR⁻ < lo}; k_sum = #{ΔR⁺ + ΔR⁻ > 2·hi};
  k_diff = #{ΔR⁺ − ΔR⁻ > 0}; each with its exact one-sided sign p, P(Bin(9, ½) ≥ k).
Magnitudes (means over the nine): e_sum = mean[(ΔR⁺ + ΔR⁻)/2 − ★N], e_diff = mean[(ΔR⁺ − ΔR⁻)/2]. The plus half's
excess over ★N is e_sum + e_diff and the minus half's is e_sum − e_diff; share_sum = e_sum / (e_sum + e_diff).
**Committed signatures (Will, verbatim):** "cross-term mechanisms (Chebyshev-type, prime squares, since χ′² = 1) put
the excess in the difference, with a deficit in the − half; twisted-family mechanisms (central zeros or root numbers)
put it in the sum, with both halves in excess; the mirror candidate shows as a difference between mirrored and
unmirrored R."
Cell reading, β 0.40 and 0.45 (β 0.55 descriptive only), k ≥ 8 of 9 meaning "shown" (p = 0.0195):
- TWISTED-FAMILY pattern iff k⁺_exc ≥ 8 and k⁻_exc ≥ 8 (both halves in excess);
- CROSS-TERM pattern iff k_diff ≥ 8 and k⁻_def ≥ 8 (excess in the difference, deficit in the − half);
- both or neither: MIXED / NEITHER, with the magnitudes deciding nothing.
Mirror (identity check, all sets and β): z = (R_unm − ½·R_mir − ½)·√K, expected N(0, 1) under the identity
E[R_unm | data] = ½R_mir + ½. For the ufull set R_mir is R_ref. "Identity holds" iff max |z| ≤ 4.5 over all
9 × (3 × 2 + 1) × 3 = 189 values (for 189 N(0, 1) values, P(max > 4.5) ≈ 0.0013). If it holds, no
mirrored-unmirrored difference beyond noise; if not, the code or the reading of the archive is wrong (the identity is
exact conditional on the data), and that is reported before anything else.
Counts: n⁺ − n⁻ per field and D′, and (n⁺ − n⁻)/√(n⁺ + n⁻) (descriptive; the Chebyshev-type candidate's own signature).
Root numbers: the covariate is +1 throughout the sample and under the closed form, so the root-number version of the
twisted-family candidate has no variation to correlate with; reported as such.

    python fn1_l18b_analyse.py run RUN_JSON OUT_REL
    python fn1_l18b_analyse.py selftest OUT_REL
TOOLKIT §9.I: safeio.enforce(); output to scratch.
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

FN1 = os.path.join(HERE, "..")
SHAS = dict(pred5="7cf50f1903861faba23fc87f641721b0e0a994a32b074fc68972cf8ab6570cda",
            pred1317="b3f6957cc4b2ea6e74c25ed87bfdc466127834e3cdf5081d141331582ff987e5",
            rootno="c7d98fcd777b7900c08c12a2335ed6323f3bcc28796617fc32219cc138a67979")
REFS_PREFIX = "f2d390cf"
H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
DPS = ["5", "13", "17"]
BETAS = ["0.55", "0.45", "0.4"]
TEST = ["0.45", "0.4"]
KP = {"0.55": 57801, "0.45": 7873, "0.4": 2906}
Z_MAX = 4.5


def p_sign(k, n=9):
    return sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n


def load_inputs():
    pr5 = os.path.join(HERE, "FN1H2_PRED.json")
    pr = os.path.join(HERE, "FN1_L18_PRED.json")
    rn = os.path.join(HERE, "FN1_L18B_ROOTNO.json")
    rf = os.path.join(FN1, "results", "h2", "FN1H2_REFS.json")
    assert safeio.sha256_file(pr5) == SHAS["pred5"] and safeio.sha256_file(pr) == SHAS["pred1317"]
    assert safeio.sha256_file(rn) == SHAS["rootno"] and safeio.sha256_file(rf).startswith(REFS_PREFIX)
    p5 = safeio.read_json(pr5)["h1"]
    p13 = safeio.read_json(pr)["pred"]
    pred = {"5": {b: {f: dict(X=p5[b][f]["dR_runs_in_X"], N=p5[b][f]["dR_runs_in_N"]) for f in H1} for b in BETAS}}
    for dp in ("13", "17"):
        pred[dp] = {b: {f: dict(X=p13[dp][b][f]["dR_thin_runs_in_X"], N=p13[dp][b][f]["dR_thin_runs_in_N"])
                        for f in H1} for b in BETAS}
    rootno = safeio.read_json(rn)
    return pred, safeio.read_json(rf)["h1_refs"], rootno


def analyse(run, pred, refs, rootno):
    out = dict(run_status=run["status"])
    anchors = [run["fields"].get(f, {}).get("anchor_plus_equals_L18") for f in H1]
    if run["status"].startswith("VOID") or any(a is False for a in anchors):
        out["reading"] = "VOID (plus-half anchor does not reproduce L18's thin R)"
        return out
    if run["status"] != "DONE" or any(a is None for a in anchors):
        out["reading"] = f"INCOMPLETE ({run['status']}); no reading"
        return out
    out["anchor"] = "plus halves equal L18's thin R (and so READ1's chi' control at D' = 5) in all nine fields"
    # mirror identity
    zs = []
    for f in H1:
        fr = run["fields"][f]
        for b in BETAS:
            K = KP[b]
            zs.append(((fr["ufull"]["R"][b] - 0.5 * refs[f]["R"][b] - 0.5) * math.sqrt(K), f, "full", b))
            for dp in DPS:
                for h in ("plus", "minus"):
                    zs.append(((fr[f"u{h}{dp}"]["R"][b] - 0.5 * fr[f"{h}{dp}"]["R"][b] - 0.5) * math.sqrt(K),
                               f, h + dp, b))
    zmax = max(zs, key=lambda z: abs(z[0]))
    out["mirror"] = dict(n=len(zs), max_abs_z=abs(zmax[0]), at=zmax[1:], mean_z=sum(z[0] for z in zs) / len(zs),
                         rms_z=math.sqrt(sum(z[0] ** 2 for z in zs) / len(zs)),
                         identity_holds=abs(zmax[0]) <= Z_MAX)
    cells, counts = {}, {}
    for dp in DPS:
        counts[dp] = {f: dict(n_plus=run["fields"][f][f"plus{dp}"]["n"], n_minus=run["fields"][f][f"minus{dp}"]["n"],
                              z=(run["fields"][f][f"plus{dp}"]["n"] - run["fields"][f][f"minus{dp}"]["n"])
                              / math.sqrt(run["fields"][f][f"plus{dp}"]["n"] + run["fields"][f][f"minus{dp}"]["n"]))
                      for f in H1}
        for b in BETAS:
            rows = {}
            for f in H1:
                fr, ref, pr = run["fields"][f], refs[f]["R"][b], pred[dp][b][f]
                dp_, dm = fr[f"plus{dp}"]["R"][b] - ref, fr[f"minus{dp}"]["R"][b] - ref
                hi, lo = max(pr["X"], pr["N"]), min(pr["X"], pr["N"])
                rows[f] = dict(dR_plus=dp_, dR_minus=dm, diff=dp_ - dm, sum=dp_ + dm, pred_X=pr["X"], pred_N=pr["N"],
                               plus_exc=dp_ > hi, minus_exc=dm > hi, minus_def=dm < lo, sum_exc=dp_ + dm > 2 * hi,
                               diff_pos=dp_ - dm > 0)
            k = {key: sum(r[key] for r in rows.values()) for key in ("plus_exc", "minus_exc", "minus_def", "sum_exc",
                                                                      "diff_pos")}
            m = lambda key: sum(r[key] for r in rows.values()) / 9
            e_sum = m("sum") / 2 - m("pred_N")
            e_diff = m("diff") / 2
            cell = dict(k={key: dict(k=v, p=p_sign(v)) for key, v in k.items()}, mean_dR_plus=m("dR_plus"),
                        mean_dR_minus=m("dR_minus"), mean_diff=m("diff"), mean_sum=m("sum"), mean_pred_X=m("pred_X"),
                        mean_pred_N=m("pred_N"), e_sum=e_sum, e_diff=e_diff,
                        share_sum=(e_sum / (e_sum + e_diff)) if (e_sum + e_diff) != 0 else None, fields=rows)
            if b in TEST:
                tw = k["plus_exc"] >= 8 and k["minus_exc"] >= 8
                cr = k["diff_pos"] >= 8 and k["minus_def"] >= 8
                lab = "TWISTED-FAMILY pattern" if tw and not cr else (
                      "CROSS-TERM pattern" if cr and not tw else ("MIXED (both patterns)" if tw else "NEITHER"))
                cell["reading"] = (f"{lab} (k+exc {k['plus_exc']}, k-exc {k['minus_exc']}, k-def {k['minus_def']}, "
                                   f"k diff>0 {k['diff_pos']} of 9)")
            else:
                cell["reading"] = "descriptive (beta 0.55)"
            cells[f"D{dp}_b{b}"] = cell
    out["cells"] = cells
    out["counts"] = counts
    out["rootno"] = dict(all_plus1_on_sample=rootno["closed_form_all_plus1_holds_on_sample"],
                         window_covariate=rootno["window_covariate"],
                         note="root number +1 throughout: the root-number version of the twisted-family candidate "
                              "has no variation to correlate with")
    out["reading"] = {c: v["reading"] for c, v in cells.items() if not c.endswith("0.55")}
    return out


def synthetic(pred, refs, mode, anchor=True, status="DONE"):
    """mode: 'sum' (both halves +0.05 over hi), 'diff' (plus +0.05, minus −0.05 under lo), 'none' (both at (★)_N)."""
    run = dict(status=status, fields={})
    for f in H1:
        o = dict(anchor_plus_equals_L18=anchor, ufull=dict(n=10, R={b: 0.5 * refs[f]["R"][b] + 0.5 for b in BETAS}))
        for dp in DPS:
            hi = {b: max(pred[dp][b][f]["X"], pred[dp][b][f]["N"]) for b in BETAS}
            lo = {b: min(pred[dp][b][f]["X"], pred[dp][b][f]["N"]) for b in BETAS}
            nn = {b: pred[dp][b][f]["N"] for b in BETAS}
            if mode == "sum":
                pl = {b: refs[f]["R"][b] + hi[b] + 0.05 for b in BETAS}; mi = dict(pl)
            elif mode == "diff":
                pl = {b: refs[f]["R"][b] + hi[b] + 0.05 for b in BETAS}
                mi = {b: refs[f]["R"][b] + lo[b] - 0.05 for b in BETAS}
            else:
                pl = {b: refs[f]["R"][b] + nn[b] for b in BETAS}; mi = dict(pl)
            o[f"plus{dp}"] = dict(n=5, R=pl)
            o[f"minus{dp}"] = dict(n=5, R=mi)
            o[f"uplus{dp}"] = dict(n=5, R={b: 0.5 * pl[b] + 0.5 for b in BETAS})
            o[f"uminus{dp}"] = dict(n=5, R={b: 0.5 * mi[b] + 0.5 for b in BETAS})
        run["fields"][f] = o
    return run


def selftest():
    pred, refs, rootno = load_inputs()
    res = {}
    for mode, want in (("sum", "TWISTED-FAMILY"), ("diff", "CROSS-TERM"), ("none", "NEITHER")):
        a = analyse(synthetic(pred, refs, mode), pred, refs, rootno)
        res[mode] = dict(reading=a["reading"], mirror=a["mirror"]["identity_holds"],
                         ok=all(v.startswith(want) for v in a["reading"].values()) and a["mirror"]["identity_holds"])
    bad = synthetic(pred, refs, "sum")
    bad["fields"]["-7"]["uplus5"]["R"]["0.4"] += 0.2            # 0.2 · √2906 ≈ 10.8 SD
    a = analyse(bad, pred, refs, rootno)
    res["mirror broken"] = dict(max_abs_z=a["mirror"]["max_abs_z"], ok=not a["mirror"]["identity_holds"])
    a = analyse(synthetic(pred, refs, "sum", anchor=False, status="VOID (anchor mismatch at -7)"), pred, refs, rootno)
    res["anchor"] = dict(reading=a["reading"], ok=a["reading"].startswith("VOID"))
    r = synthetic(pred, refs, "sum", status="STOPPED (cost)")
    for f in H1[3:]:
        del r["fields"][f]
    a = analyse(r, pred, refs, rootno)
    res["stopped"] = dict(reading=a["reading"], ok=a["reading"].startswith("INCOMPLETE"))
    res["all_ok"] = all(v["ok"] for v in res.values())
    return res


def main(argv):
    if argv[0] == "selftest":
        res = selftest()
        p = safeio.write_json(safeio.scratch(argv[1]), res, overwrite=True)
        print(json.dumps(res, indent=1)); print("written", p)
        return 0 if res["all_ok"] else 1
    pred, refs, rootno = load_inputs()
    run = safeio.read_json(argv[1])
    res = analyse(run, pred, refs, rootno)
    res["inputs"] = dict(SHAS, run_sha256=safeio.sha256_file(argv[1]))
    p = safeio.write_json(safeio.scratch(argv[2]), res, overwrite=True)
    print(json.dumps(res["reading"], indent=1)); print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

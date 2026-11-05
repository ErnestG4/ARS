# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18 analysis (Will, 2026-11-04), committed BEFORE the run with its predictions (FN1_L18_PRED.json, sha256
b3f6957c…). Descriptive lead run: the readings below are the brief's sign test, not a sealed verdict.

Inputs: the run's R values (fn1_l18_run.py), the committed h = 1 references (results/h2/FN1H2_REFS.json, the D2 (b)
file the sealed read reproduced bit for bit), the committed predictions.

Validity first: the run's status must be "DONE" and the D′ = 5 anchor must equal the sealed READ1 χ′ control in every
field. Otherwise: VOID (anchor) or INCOMPLETE (stopped), and no reading is made.

(b) The prediction, per D′ ∈ {13, 17} and β ∈ {0.45, 0.40} (four cells):
- per field, ΔR = R_thin − R_ref; "above both" iff ΔR > max(ΔR★_X, ΔR★_N) ((★)'s "runs in X" and "runs in N");
- k = number of the nine fields above both; one-sided sign test p = P(Bin(9, ½) ≥ k), exact;
- reading: "EXCEEDS (★) under X and N" iff k ≥ 8 (p = 10/512 = 0.0195 ≤ 0.05); else "NOT SHOWN".
  k = 7 gives p = 0.0898 and reads NOT SHOWN.
- magnitudes, descriptive: mean ΔR, mean ΔR★_X and ΔR★_N, mean excess over each, and every field's values.
- No combined reading over the four cells is made here (that is Will's call). Disclosed: under p = ½ per field and
  independent cells, P(at least one cell k ≥ 8) ≤ 1 − (1 − 0.0195)⁴ = 0.076.
- β 0.55: the same numbers, descriptive, no reading (outside the prediction).
(c) The control (descriptive, no reading): ΔR_pre = R_prefix − R_ref per field, beside (★) at log X_N and at the
prefix's own largest norm; the character excess E = ΔR_thin − ΔR_pre beside (★)'s excess under X and N; the count of
fields with E above both, with its exact one-sided p shown for description only.

    python fn1_l18_analyse.py run RUN_JSON OUT_REL
    python fn1_l18_analyse.py selftest OUT_REL      (synthetic inputs; every branch must come out as constructed)
TOOLKIT §9.I: safeio.enforce(); output to scratch.
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fn1h2_pred as P          # rstar; calls safeio.enforce() on import
import safeio

FN1 = os.path.join(HERE, "..")
PRED_SHA = "b3f6957cc4b2ea6e74c25ed87bfdc466127834e3cdf5081d141331582ff987e5"
REFS_SHA_PREFIX = "f2d390cf"
H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
DPS = ["13", "17"]
TEST_BETAS = ["0.45", "0.4"]
BETAS = ["0.55", "0.45", "0.4"]
K_MIN = 8


def p_sign(k, n=9):
    return sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n


def analyse(run, pred, refs):
    out = dict(run_status=run["status"])
    anchors = [run["fields"].get(f, {}).get("anchor_thin5_equals_READ1") for f in H1]
    if run["status"].startswith("VOID") or not all(a is True for a in anchors if a is not None) \
            or any(a is False for a in anchors):
        out["reading"] = "VOID (D′ = 5 anchor does not reproduce the sealed READ1 χ′ control)"
        return out
    if run["status"] != "DONE" or any(a is None for a in anchors):
        out["reading"] = f"INCOMPLETE ({run['status']}); no reading"
        return out
    out["anchor"] = "thin5 equals the sealed READ1 χ′ control in all nine fields"
    cells, ctrl = {}, {}
    for dp in DPS:
        for b in BETAS:
            rows = {}
            for f in H1:
                fr = run["fields"][f]
                pr = pred[dp][b][f]
                ref = refs[f]["R"][b]
                dR = fr[f"thin{dp}"]["R"][b] - ref
                dpre = fr[f"pre{dp}"]["R"][b] - ref
                K = run["K_P"][b]
                C = pr["C"]
                pre_at_pmax = P.rstar(C, math.log(fr[f"pre{dp}"]["p_max"]), K) - pr["ref"]
                rows[f] = dict(dR=dR, pred_X=pr["dR_thin_runs_in_X"], pred_N=pr["dR_thin_runs_in_N"],
                               above_both=dR > max(pr["dR_thin_runs_in_X"], pr["dR_thin_runs_in_N"]),
                               dR_prefix=dpre, pred_prefix_at_X_N=pr["dR_prefix_at_X_N"],
                               pred_prefix_at_p_max=pre_at_pmax,
                               excess=dR - dpre, pred_excess_X=pr["excess_thin_minus_prefix_runs_in_X"],
                               pred_excess_N=pr["excess_thin_minus_prefix_runs_in_N"],
                               excess_above_both=(dR - dpre) > max(pr["excess_thin_minus_prefix_runs_in_X"],
                                                                   pr["excess_thin_minus_prefix_runs_in_N"]),
                               n_thin=fr[f"thin{dp}"]["n"], n_prefix=fr[f"pre{dp}"]["n"],
                               p_max_prefix=fr[f"pre{dp}"]["p_max"])
            m = lambda key: sum(r[key] for r in rows.values()) / 9
            k = sum(r["above_both"] for r in rows.values())
            cell = dict(k_above_both=k, p_sign_one_sided=p_sign(k), mean_dR=m("dR"), mean_pred_X=m("pred_X"),
                        mean_pred_N=m("pred_N"), mean_excess_over_X=m("dR") - m("pred_X"),
                        mean_excess_over_N=m("dR") - m("pred_N"), fields=rows)
            if b in TEST_BETAS:
                cell["reading"] = ("EXCEEDS (★) under X and N" if k >= K_MIN else "NOT SHOWN") + \
                                  f" (k = {k} of 9, one-sided sign p = {p_sign(k):.4f})"
            else:
                cell["reading"] = "descriptive (β 0.55 is outside the prediction)"
            cells[f"D{dp}_b{b}"] = cell
            ke = sum(r["excess_above_both"] for r in rows.values())
            ctrl[f"D{dp}_b{b}"] = dict(mean_dR_prefix=m("dR_prefix"), mean_pred_prefix_at_X_N=m("pred_prefix_at_X_N"),
                                       mean_pred_prefix_at_p_max=m("pred_prefix_at_p_max"),
                                       mean_excess=m("excess"), mean_pred_excess_X=m("pred_excess_X"),
                                       mean_pred_excess_N=m("pred_excess_N"), k_excess_above_both=ke,
                                       p_descriptive=p_sign(ke))
    out["cells"] = cells
    out["control"] = ctrl
    out["reading"] = {c: v["reading"] for c, v in cells.items() if not c.endswith("0.55")}
    return out


def load_inputs():
    pp = os.path.join(HERE, "FN1_L18_PRED.json")
    assert safeio.sha256_file(pp) == PRED_SHA, "predictions file"
    rp = os.path.join(FN1, "results", "h2", "FN1H2_REFS.json")
    assert safeio.sha256_file(rp).startswith(REFS_SHA_PREFIX), "refs file"
    return safeio.read_json(pp)["pred"], safeio.read_json(rp)["h1_refs"]


def synthetic(pred, refs, deltas, anchor=True, status="DONE"):
    """A run record whose thinned R sit at ref + max(pred_X, pred_N) + delta_f, prefixes at ref + (★) prefix."""
    run = dict(status=status, K_P=P.KP, fields={})
    for i, f in enumerate(H1):
        o = dict(anchor_thin5_equals_READ1=anchor, thin5=dict(n=1, R={}))
        for dp in DPS:
            o[f"thin{dp}"] = dict(n=2, R={b: refs[f]["R"][b] + max(pred[dp][b][f]["dR_thin_runs_in_X"],
                                                                   pred[dp][b][f]["dR_thin_runs_in_N"]) + deltas[i]
                                          for b in BETAS})
            o[f"pre{dp}"] = dict(n=2, p_max=10 ** 10, R={b: refs[f]["R"][b] + pred[dp][b][f]["dR_prefix_at_X_N"]
                                                         for b in BETAS})
        run["fields"][f] = o
    return run


def selftest():
    pred, refs = load_inputs()
    cases = {"all above (k 9)": ([0.01] * 9, "EXCEEDS", 9), "all below (k 0)": ([-0.01] * 9, "NOT SHOWN", 0),
             "k 8": ([0.01] * 8 + [-0.01], "EXCEEDS", 8), "k 7": ([0.01] * 7 + [-0.01] * 2, "NOT SHOWN", 7)}
    res = {}
    for name, (dl, want, k) in cases.items():
        a = analyse(synthetic(pred, refs, dl), pred, refs)
        got = a["reading"]
        ok = all(v.startswith(want) and f"k = {k} of 9" in v for v in got.values()) and len(got) == 4
        res[name] = dict(reading=got, ok=ok)
    a = analyse(synthetic(pred, refs, [0.01] * 9, anchor=False, status="VOID (anchor mismatch at -7)"), pred, refs)
    res["anchor mismatch"] = dict(reading=a["reading"], ok=a["reading"].startswith("VOID"))
    run = synthetic(pred, refs, [0.01] * 9, status="STOPPED (cost)")
    for f in H1[4:]:
        del run["fields"][f]
    a = analyse(run, pred, refs)
    res["stopped"] = dict(reading=a["reading"], ok=a["reading"].startswith("INCOMPLETE"))
    res["p_sign"] = {k: p_sign(k) for k in range(10)}
    res["all_ok"] = all(v["ok"] for v in res.values() if isinstance(v, dict) and "ok" in v)
    return res


def main(argv):
    if argv[0] == "selftest":
        res = selftest()
        p = safeio.write_json(safeio.scratch(argv[1]), res, overwrite=True)
        print(json.dumps({k: v for k, v in res.items() if k != "p_sign"}, indent=1))
        print("written", p)
        return 0 if res["all_ok"] else 1
    pred, refs = load_inputs()
    run = safeio.read_json(argv[1])
    res = analyse(run, pred, refs)
    res["inputs"] = dict(pred_sha256=PRED_SHA, run_sha256=safeio.sha256_file(argv[1]))
    p = safeio.write_json(safeio.scratch(argv[2]), res, overwrite=True)
    print(json.dumps(res["reading"], indent=1))
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

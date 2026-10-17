"""H2 reader: write sweep/tierB/H2.jsonl from the dispositions below (one per input group, input order).

Dispositions were made by reading each blob (git cat-file -p); no legacy code was run.
on_main is computed here with `git rev-parse fe9176617e13:<path>`.
"""
import json
import subprocess

REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H2.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/sweep/tierB/H2.jsonl"

COORD0 = ("0 of 46,687 lines in the 90 committed cross_substrate/coordinates/*.jsonl at the pin fail to parse "
          "(checked with reader/H2/badjsonl.py)")
APPROX = ("not a failure path: the driver pre-filters singular genus-2 curves with its own squarefree/gcd check, so "
          "the only g2_Nv asserts left are algebraic identities (deg-5 leading coeff, N2 parity, S[2]==s2) and p is "
          "odd, so the catch cannot drop a smooth curve; banked n = 212 = 57 + 155, the full smooth battery")
NULLREC = ("a classify() failure writes ks_gue_med = null into the banked record next to the unit's other axes; the "
           "failure is marked per record (visible null), not a substituted value or a silent drop")
RESUME = "resume bookkeeping: an unparseable line only leaves a session un-marked as done, so it is recomputed"

# idx -> (disposition, fo_label, reason, shape_lines, enclosing, fired, confidence, record_ref)
D = {
    0: ("FP", "BENIGN", APPROX, [], "<module>", None, "medium", None),
    1: ("FP", "BENIGN", APPROX, [], "<module>", None, "medium", None),
    2: ("FP", "BENIGN", APPROX + " (n_cases 212)", [], "<module>", None, "medium", None),
    3: ("FP", "BENIGN", APPROX + " (every vmax in the sweep banks n = 212)", [], "battery", None, "medium", None),
    4: ("FP", "BENIGN", "a failed box-dimension eigensolve sets bx = None, printed as '-' in a diagnostic table; it "
        "feeds no statistic or verdict", [], "<module>", None, "high", None),
    5: ("FP", "BENIGN", "same code as 0a039c354fde: bx = None is printed as '-' in a diagnostic table and feeds no "
        "statistic", [], "<module>", None, "high", None),
    6: ("FP", "BENIGN", APPROX.replace("the driver pre-filters", "the verifier pre-filters (sqfree)"), [], "<module>",
        None, "medium", None),
    7: ("FP", "BENIGN", "solver control flow: a singular lu_solve for one choice of the fixed unknown moves to the next "
        "choice in the search for the Mobius map", [], "mobius_of_cubic", None, "high", None),
    8: ("FP", "BENIGN", "both catches fall through to recompute (an unreadable cached shard is re-parsed); nothing is "
        "substituted or dropped", [], "acquire_window", None, "high", None),
    9: ("SHAPE", "FAIL_OPEN", "load() silently drops any coordinates/*.jsonl line that fails to parse, so the rail-pinned "
        "counts and percentages (TOTAL AT A BOUND x/N) are computed over the survivors with no skipped count; "
        "not shown to fire: " + COORD0, [43, 44, 45, 46], "load", "not_shown", "medium", None),
    10: ("FP", "BENIGN", RESUME, [], "_done_sessions", None, "high", None),
    11: ("FP", "BENIGN", RESUME, [], "_done_sessions", None, "high", None),
    12: ("FP", "BENIGN", RESUME, [], "_done_sessions", None, "high", None),
    13: ("FP", "COUNTED", NULLREC + " (pop and per-cell records)", [], "_process", None, "medium", None),
    14: ("FP", "COUNTED", NULLREC + " (pop and per-cell records)", [], "_process", None, "medium", None),
    15: ("FP", "COUNTED", NULLREC, [], "_process", None, "medium", None),
    16: ("SHAPE", "FAIL_OPEN", "_load() silently drops coordinate lines that fail to parse, and the attractor comparisons "
         "(Cliff's delta / Mann-Whitney over ks_gue, brody_q, w1, brho) run on the survivors with no skipped count; "
         "not shown to fire: " + COORD0, [45, 46, 47, 48], "_load", "not_shown", "medium", None),
    17: ("FP", "COUNTED", "L78 writes a visible null ks_gue_med on a joint_q_profile failure; L90 leaves the III.1 RF "
         "keys absent from that alpha's record (visible absence, the per-class table prints it); no stand-in value",
         [], "_fingerprint", None, "medium", None),
    18: ("FP", "COUNTED", "same code as 671481213213: visible null (L78) or absent RF keys (L90) in the record; no "
         "stand-in value", [], "_fingerprint", None, "medium", None),
    19: ("FP", "COUNTED", "L58 leaves RF keys absent (visible); L68 drops an exemplar whose predict_partials raises, and "
         "run() prints 'len(recs)/len(tasks) exemplars fingerprinted', so the drop is counted", [], "_fingerprint; _task",
         None, "medium", None),
    20: ("FP", "COUNTED", "same code as 1766ddabfdcb: absent RF keys are visible and dropped exemplars are counted in "
         "the printed recs/tasks line", [], "_fingerprint; _task", None, "medium", None),
    21: ("FP", "COUNTED", NULLREC + " (pop and per-cell records)", [], "_process", None, "medium", None),
    22: ("FP", "COUNTED", NULLREC + " (pop and per-cell records)", [], "_process", None, "medium", None),
    23: ("FP", "COUNTED", "prior (ledger/failopen/reader/F1.tsv): an engine failure becomes a row labelled "
         "'underpowered' with NaN axes, visible in the primaries lists", [], "chialvo_trajectory", None, "high", None),
    24: ("FP", "BENIGN", "prior (ledger/failopen/reader/F1.tsv): brentq bracket control flow in ns_locus, which no "
         "claim path calls", [], "ns_locus", None, "high", None),
    25: ("FP", "COUNTED", NULLREC.replace("ks_gue_med = null", "ks_gue_med = null (place-field record)"), [],
         "process_session", None, "medium", None),
    26: ("FP", "COUNTED", NULLREC + " (pop and per-cell records)", [], "_process", None, "medium", None),
    27: ("FP", "COUNTED", "a generator that writes no artifact is recorded as rerun_ok=False with its exit code and "
         "printed RE-RUN FAILED; it is marked, not passed", [], "<module>", None, "high", None),
    28: ("FP", "BENIGN", "provenance metadata: a failed git log gives commit None in the harvest record; no statistic "
         "reads it", [], "_commit_of", None, "high", None),
    29: ("FP", "COUNTED", NULLREC + " (place-field, pop and per-cell records)", [], "_placefields; _process", None,
         "medium", None),
    30: ("FP", "COUNTED", NULLREC + " (place-field, pop and per-cell records)", [], "_placefields; _process", None,
         "medium", None),
    31: ("SHAPE", "FAIL_OPEN", "if the electrodes/location or max_electrode read fails (L84), every unit in the session "
         "gets region '?', so is_visual is False for all of them: in visual_only mode their per-cell records are "
         "silently skipped (L99-100), and otherwise they leave the PILLAR-2 'VISUAL cells only' contrast/choice-vs-"
         "ks_gue test with no count; L103 (null ks_gue) is a visible null. Not shown to fire: 0 of 1,141 banked "
         "ibl-port-cell records and 0 of 417 ibl-port-cell-visual records carry region '?' (a visual_only drop would "
         "leave no record)", [80, 81, 82, 83, 84, 85, 98, 99, 100], "_task", "not_shown", "medium", None),
    32: ("SHAPE", "FAIL_OPEN", "same code as 4c0a76332659: a failed electrode-location read sets region '?' for the whole "
         "session, which silently removes its units from the visual-only per-cell run and the visual-cell PILLAR-2 test; "
         "not shown to fire (no '?' region in the banked ibl-port-cell records)", [80, 81, 82, 83, 84, 85, 98, 99, 100],
         "_task", "not_shown", "medium", None),
    33: ("SHAPE", "FAIL_OPEN", "prior FAIL_OPEN (ledger/failopen/reader/F1.tsv): a bare except in gue_positions swaps the "
         "GUE eigenspectrum for an unflagged Matern-II hard-core surrogate that enters every reference band and "
         "'real GUE' arm that calls it; not shown to fire (pinned call sites n <= 4000; RIGIDGATE R1 reference means "
         "sit near Mehta). L849/L852 are FP: a missing verdict reads as not METHOD_SATURATED, so that check fails "
         "closed", [235, 236, 237, 238, 239, 240, 241, 242, 243, 244], "gue_positions", "not_shown", "high", None),
    34: ("FP", "BENIGN", "HTTP retry loop: the last attempt re-raises, so nothing is substituted", [], "_fetch_block",
         None, "high", None),
    35: ("FP", "COUNTED", "a cell_id whose X cannot be parsed is reported as a BAD_X row in that substrate's report, not "
         "dropped or given a value", [], "main", None, "medium", None),
    36: ("FP", "COUNTED", "L155 is resume bookkeeping (BENIGN); L190 writes a visible null ks_gue_med into the "
         "population record (marked, not substituted)", [], "run", None, "medium", None),
    37: ("FP", "COUNTED", "L97 writes a visible null ks_gue_med into the stratified record; L146 is resume bookkeeping "
         "(an unparseable line means the cell is recomputed)", [], "_task; run", None, "medium", None),
    38: ("SHAPE", "FAIL_OPEN", "_per_cell_crossref silently skips allen-depth.jsonl lines that fail to parse, and the "
         "per-area mean per-cell I.5_ks_gue (the H1-analogue cross-reference against the population corr-eig gradient) "
         "is taken over the survivors with no count; not shown to fire (allen-depth.jsonl parses fully at the pin; "
         + COORD0 + ")", [156, 157, 158, 159, 160], "_per_cell_crossref", "not_shown", "medium", None),
    39: ("SHAPE", "FAIL_OPEN", "load() silently drops coordinate lines that fail to parse, so the rail audit's per-axis "
         "pileup counts and fractions (audit_axis) are computed over the survivors with no skipped count; not shown "
         "to fire: " + COORD0, [81, 82, 83, 84], "load", "not_shown", "medium", None),
    40: ("FP", "COUNTED", NULLREC, [], "_process", None, "medium", None),
    41: ("FP", "COUNTED", NULLREC, [], "_process", None, "medium", None),
    42: ("SHAPE", "FAIL_OPEN", "_ksg returns None on any classify failure; _task then filters None surrogates out of "
         "both null lists, and the record's K counts only the Poisson survivors, so z_vs_isishuffle (and the |z|>2 "
         "fractions) can rest on fewer ISI-shuffle draws with no count. Not shown to fire: the banked "
         "ret1-surrogate.jsonl has K = 10 for all 325 cells and no null z (the shuffle count is not recorded)",
         [45, 46, 47, 48, 49, 50], "_ksg", "not_shown", "medium", None),
    43: ("SHAPE", "FAIL_OPEN", "same code as c8287c92d42b: failed surrogate classify calls are filtered out uncounted for "
         "the ISI-shuffle arm (K records only the Poisson survivors), so z_vs_isishuffle can rest on fewer draws; not "
         "shown to fire (banked K = 10 for all 325 cells)", [45, 46, 47, 48, 49, 50], "_ksg", "not_shown", "medium", None),
    44: ("FP", "BENIGN", "a missing or None verdict fails pin4 (!= 'SURVIVES_BOTH' appends a failure), a missing artifact "
         "is itself a failure via need(), and brocot_perAlpha_confounds.json at the pin has no amended-verdict key; "
         "fails closed", [], "<module>", None, "high", None),
    45: ("FP", "BENIGN", "a missing or None verdict matches neither accepted value, so the check appends to bad (fails "
         "closed); the regraph artifact at the pin has no amended-verdict key", [], "<module>", None, "high", None),
    46: ("FP", "BENIGN", "the verdict is copied into the report and printed only; the ALL_GATES_GREEN_AND_UNCHANGED "
         "decision reads exit codes and number diffs, not the verdict", [], "<module>", None, "high", None),
    47: ("FP", "BENIGN", "a missing or non-certified gpu_solver_gate verdict selects the CPU reference solver (the declared "
         "contingency), so a failure cannot pass the GPU path; every committed version of gpu_solver_gate.json has "
         "only 'verdict' (no amendment key)", [], "solver_choice", None, "medium", None),
    48: ("FP", "BENIGN", "multi-start fit: a start that raises is skipped, and if all fail _best stays None and the next "
         "line raises (fails closed)", [], "<module>", None, "high", None),
    49: ("FP", "COUNTED", "multi-start skip; a None fit in the bootstrap is dropped but counted (n_ok in boot[b], printed "
         "as nok/B_BOOT), and the full fit would raise on None", [], "sealed_fit", None, "high", None),
    50: ("FP", "BENIGN", "prior (ledger/failopen/reader/F2.tsv): a raising start is skipped in a deterministic multi-start "
         "grid; the reported fit is a converged start", [], "fit_ladder", None, "high", None),
    51: ("FP", "COUNTED", "multi-start skip; the sealed fit raises on None (fails closed) and bootstrap drops are counted "
         "(n_ok = min of the two survivor counts, recorded per window)", [], "fit_f3", None, "high", None),
    52: ("SHAPE", "FAIL_OPEN", "as stage3c's fit_f3 (ledger prior): if every start raises or is non-finite, fit_f3 returns "
         "None and the surface loop (ok = False; continue) silently omits that (k_lo, rule) cell, so sep_spread (C1), "
         "zbeta_swing (C2) and the sealed percentile (C3) are taken over fewer than 15 cells with no cell count; "
         "bootstrap drops into se_k are uncounted too. Not shown to fire: the banked stage3b_window_surface.json has all "
         "15 surface cells", [157, 158, 224, 225, 226, 227, 232, 233, 250, 251, 252], "fit_f3", "not_shown", "medium",
         None),
    53: ("SHAPE", "FAIL_OPEN", "prior FAIL_OPEN (ledger/failopen/reader/F2.tsv): an all-failed fit_f3 returns None and the "
         "surface loop silently omits that (n, k_lo, rule) cell from per_n spread and swing; not shown to fire: the "
         "banked stage3c_window_surface_alln.json has all 45 surface cells", [141, 144, 145], "fit_f3", "not_shown",
         "high", None),
    54: ("SHAPE", "FAIL_OPEN", "same construction as stage3c: an all-failed fit_f3 returns None, the surface loop "
         "(ok = False; continue) silently drops that (n, k_lo, rule) cell, and per_n swing_cov / swing_boot / pct_boot "
         "(C1, C2) are over fewer cells with no cell count (bootstrap drops are counted per cell as n_ok). Not shown "
         "to fire: the banked stage3d_error_model.json has all 45 surface cells", [140, 141, 193, 194, 195, 196, 198, 199],
         "fit_f3", "not_shown", "medium", None),
    55: ("SHAPE", "FAIL_OPEN", "prior FAIL_OPEN at L127 (ledger/failopen/reader/F2.tsv): an all-failed fit_native in the C3 "
         "bootstrap cloud is discarded and redrawn uncounted, so sd_tau and corr(tau, beta) are over converged "
         "resamples only; no output records the redraws, so firing is unknown. L145 is a prior BENIGN; L252 is BENIGN "
         "(bestg None raises at bestg.cost, fails closed)", [125, 127, 128], "fit_native", "unknown", "high", None),
    56: ("SHAPE", "FAIL_OPEN", "the undeclared-constant census silently skips any .py it cannot read (continue), so a new "
         "undeclared dependency in such a file is missing from rows and the len(rows) > BASELINE ratchet can PASS; no "
         "skipped count. Not shown to fire: all 1,071 .py blobs at the pin decode as UTF-8 (reader/H2/nonutf8.py), "
         "though the checker walks the live tree", [85, 86, 87, 88], "<module>", "not_shown", "medium", None),
    57: ("SHAPE", "FAIL_OPEN", "same code as 0a5373da3829: an unreadable .py is skipped uncounted, which can only lower "
         "len(rows) toward PASS of the BASELINE ratchet; not shown to fire (all pinned .py decode as UTF-8)",
         [85, 86, 87, 88], "<module>", "not_shown", "medium", None),
    58: ("SHAPE", "FAIL_OPEN", "an unreadable .py is skipped uncounted (continue), which can only lower len(rows) and so "
         "PASS the BASELINE = 17 ratchet over a missed undeclared dependency; not shown to fire (all 1,071 pinned .py "
         "blobs decode as UTF-8)", [84, 85, 86, 87], "<module>", "not_shown", "medium", None),
    59: ("FP", "BENIGN", "a git failure returns 0, which the caller maps to CUTOFF_UNIX (post-rule, must declare "
         "lineage), the stricter branch; fails closed", [], "added_at", None, "high", None),
    60: ("FP", "COUNTED", "multi-start skips; bootstrap drops are counted (n_ok per class and rule), a failed GLS fit is "
         "recorded as a null row in the banked gls dict, and an all-failed sweep scores rel = 99 (fails)", [],
         "sealed_fit; gls_fit", None, "high", None),
    61: ("FP", "COUNTED", "a calibrator seed whose generator raises is skipped, but per_class records n_total_seeds, and "
         "the fixed seed_threshold makes a skip push toward 'not distinct', the conservative side", [], "distinct_pair",
         None, "medium", None),
    62: ("FP", "BENIGN", "prior (ledger/failopen/reader/F2.tsv): every body found at the pin tokenizes cleanly", [],
         "strip_comments", None, "high", None),
    63: ("FP", "BENIGN", "a missing row or verdict compares unequal, so P-B / P-C score MISSED (fails closed); the rows are "
         "built in-script and carry no amended verdict", [], "<module>", None, "high", None),
    64: ("FP", "BENIGN", "prior (ledger/failopen/reader/F2.tsv): all 1,071 pinned .py files parse, and the listed claim "
         "carries no statistic from this scan", [], "scan", None, "high", None),
    65: ("SHAPE", "FAIL_OPEN", "scan() silently skips any .py that fails to parse, so the importer/consumer counts and the "
         "dead-guard list are over the parseable files with no skipped count. Same code as the prior-BENIGN "
         "0171fdb4215e (differs only by '.claude' in SKIP_DIRS); labelled on the shape here, not on firing, so this "
         "disagrees with that prior and needs a session read. Not shown to fire (all pinned .py parse, per the prior)",
         [88, 89, 90, 91], "scan", "not_shown", "low", None),
    66: ("SHAPE", "FAIL_OPEN", "same as 5c1f4e098296: an unparseable .py drops out of the guard-consumer census uncounted; "
         "disagrees with the prior BENIGN on the near-identical 0171fdb4215e; not shown to fire", [88, 89, 90, 91],
         "scan", "not_shown", "low", None),
    67: ("FP", "BENIGN", "the verdict is used only as the text of an InvarianceFailure that is raised either way", [],
         "require", None, "high", None),
    68: ("FP", "COUNTED", "L153: a missing grids module gives grid_declared / grid_missing_from_bank = null in the summary "
         "(visible); L367: the 'INAPPLICABLE' default is unreachable (that branch runs only when rw has a truthy "
         "status or rw is None, and rw None with m2_ok True raises); L1030: resume check, recomputes", [],
         "declared_grid; analyse_unit; main", None, "medium", None),
    69: ("SHAPE", "FAIL_OPEN", "the in-training B-G1 GatePuller swallows every failure (ssh error, a missing verdict "
         "file read as empty via '|| true', one malformed jsonl line that aborts the whole parse, a missing 'pass' key), "
         "so an unreadable verdict set is read as 'no FAIL' and training continues without the STOP. The queue runner's "
         "gate, made fail-closed in c9b96740 (same gate_not_fail_closed construction, other file), still guards the "
         "next arm, so this is fail-open on the early stop only; firing unknown (no log of swallowed pulls)",
         [253, 254, 255, 256, 257, 258, 259, 260, 261, 262], "run", "unknown", "low", "c9b96740aa5b"),
    70: ("SHAPE", "FAIL_OPEN", "same as 44a896b6a2f7: GatePuller.run swallows ssh / parse / missing-key failures, so an "
         "unreadable B-G1 verdict set reads as no FAIL and the STOP file is never written; fail-open on the early stop "
         "only (queue_runner's gate, fixed in c9b96740, is fail-closed); firing unknown",
         [214, 215, 216, 217, 218, 219, 220, 221, 222, 223], "run", "unknown", "low", "c9b96740aa5b"),
    71: ("FP", "BENIGN", "the size total is display text only (-1 MB on a stat failure); the path status stays OK on "
         "the existence and entry checks", [], "resolve", None, "high", None),
    72: ("FP", "BENIGN", "the size total is display text only (-1 MB on a stat failure); the status is unaffected", [],
         "resolve", None, "high", None),
    73: ("FP", "BENIGN", "the size total is display text only (-1 MB on a stat failure); the status is unaffected", [],
         "resolve", None, "high", None),
    74: ("SHAPE", "FAIL_OPEN", "every loader silently drops a whole session, file or monkey on any exception (L118/L137 "
         "also drop the rest of an NWB after some units were yielded), with no count. Only job_A logs a count against "
         "BANKED_N (hc3/ret1/allen only); the other run_overnight jobs and LOADERS_EXT (buzsaki, ibl, pvc-11; the "
         "ladder_extended / ladder_n6 inputs, whose driver is not committed) have no denominator. Firing unknown: "
         "overnight.log shows hc3-port-cell 875 vs banked 923 in job A, but axes_of also drops cells, so the gap is "
         "not attributable to this branch", [58, 59, 60, 61, 73, 85, 86, 108, 118, 119, 126, 137, 138, 155, 156, 157, 158],
         "load_hc3; load_ret1; load_buzsaki; load_ibl; load_pvc11", "unknown", "medium", None),
    75: ("FP", "BENIGN", "a stream failure writes VERDICT_DRPORT.md 'STREAM FAILED -- a FAILURE, not a null' with n_seen "
         "/ n_used and returns; fails closed", [], "main", None, "high", None),
}


def on_main(path, blob):
    r = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip().startswith(blob)


groups = [json.loads(l) for l in open(INP)]
assert len(groups) == len(D) == 76, (len(groups), len(D))
lines = []
for i, g in enumerate(groups):
    disp, fo, reason, sl, enc, fired, conf, ref = D[i]
    # priors: a prior FAIL_OPEN forces SHAPE; COUNTED/BENIGN priors are copied
    pri = [h["prior"]["label"] for h in g["hits"] if "prior" in h]
    if "FAIL_OPEN" in pri:
        assert disp == "SHAPE", i
    elif pri and len(pri) == len(g["hits"]):
        assert disp == "FP" and fo in pri, i
    shape = disp == "SHAPE"
    lines.append(json.dumps({
        "family": g["family"], "path": g["path"], "blob": g["blob"],
        "disposition": disp, "reason": reason,
        "shape_lines": sl if shape else [],
        "enclosing": enc,
        "record": ("MISSED" if shape else None),
        "record_ref": ref if shape else None,
        "known_unfixed": False,
        "on_main": on_main(g["path"], g["blob"]),
        "confidence": conf,
        "detail": {"fo_label": fo, "fired": fired if (shape and fo == "FAIL_OPEN") else None},
    }, ensure_ascii=False))
open(OUT, "w").write("\n".join(lines) + "\n")
print(len(lines), "lines written")

"""H3 reader: write sweep/tierB/H3.jsonl from the dispositions below (made by reading each blob).

Legacy code was never run. on_main and enclosing come from dump_ctx.py's meta.json (git rev-parse at the pin; ast parse).
Usage: python3 write_h3.py <input_H3.jsonl> <meta.json> <out H3.jsonl>
"""
import json
import sys

inp, meta_p, out_p = sys.argv[1:4]
meta = {m["i"]: m for m in json.load(open(meta_p))}

F, S = "FP", "SHAPE"
# idx: (disposition, fo_label, fired, shape_lines, enclosing(None = from hits), record, record_ref, confidence, reason)
D = {
 0: (S, "FAIL_OPEN", "not_shown", [455], "job_C", "MISSED", None, "medium",
     "job_C's per-cell `except Exception: pass` silently drops any cell whose irep_unclipped or brody_unbounded raises (and can desynchronise the two lists), and the CLUSTERED consistency gate (% I_rep<0, % q<0, medians) is computed over survivors; the 'cells' column is the survivor count with no attempted/failed count. Banked VERDICT_C.md shows 400/400 for allen-hpf and hc3-port (the cap) and 325 for ret1, so no drop is shown, but a brody-only failure would not change 'cells'. The other hits (sha() -> 'unknown', job-level excepts that write FAILED verdicts) fail loud: BENIGN."),
 1: (F, "BENIGN", None, [], None, None, None, "high",
     "all(r.get('verdict') ...) makes a missing or empty verdict FAIL the check, so the read fails closed."),
 2: (F, "BENIGN", None, [], None, None, None, "high",
     "the match is the word 'except:' in the module docstring, not code."),
 3: (S, "FAIL_OPEN", "unknown", [300], "surrogate_state_modulated", "MISSED", None, "low",
     "an svds (ARPACK) failure silently replaces the PC1 latent with the population-mean latent, and the state_modulated surrogate is generated from it with no record of which path ran. The lstsq excepts at 195/258 guard closed-form least squares on finite counts (no raising path): BENIGN. Unsure how reachable ARPACK non-convergence is here."),
 4: (S, "FAIL_OPEN", "unknown", [300], "surrogate_state_modulated", "MISSED", None, "low",
     "same code as blob 25cb77a56a37 (differs only in $HOME expansion): an svds failure silently swaps the state_modulated surrogate's latent for the population mean with no record; the lstsq excepts at 195/258 are on finite data (no raising path), BENIGN."),
 5: (F, "COUNTED", None, [], None, None, None, "medium",
     "150 guards lstsq on finite counts (no raising path); 216 sets stim_per_bin None so the ln_evoked surrogate is not generated for that session/condition: a visible absence of parquet rows (keyed by session, condition, surrogate), not a substituted value."),
 6: (F, "COUNTED", None, [], None, None, None, "medium",
     "150 guards lstsq on finite counts (no raising path); 216 leaves the ln_evoked surrogate out for that session/condition, visible as absent parquet rows keyed by session/condition/surrogate; nothing is substituted."),
 7: (F, "COUNTED", None, [], None, None, None, "medium",
     "a kruskal failure (e.g. all values identical) gives NaN kw_stat/p in the output table and p -> 1 (not rejected), which can only withhold significance; the .get('verdict') == 'CORRELATED'/'ATTENUATED' reads fail closed (missing -> not passed) and 292/294 are display."),
 8: (F, "BENIGN", None, [], None, None, None, "medium",
     "91: a failing FA fold scores -inf, which can only disqualify a candidate dimension (as the ledger's BENIGN on per_cell_decomposition.py:214); 232: bootstrap lstsq on finite data has no raising path."),
 9: (F, "COUNTED", None, [], None, None, None, "medium",
     "a chunks_for failure drops that (session, condition) the same way 'no chunks' does; the output rows are keyed by session/condition and main prints n per condition, so the removal is visible in the reported denominator. (The z against 5 uniform surrogates is an F08 matter, not this family.)"),
 10: (F, "COUNTED", None, [], None, None, None, "medium",
     "as allen_per_window_remaining6.py: a chunks_for failure drops the (session, condition), visible as absent keyed rows and in the printed n per condition."),
 11: (F, "BENIGN", None, [], None, None, None, "high",
     "prior ledger disposition BENIGN (ledger/failopen/reader/F3.tsv): np.asarray on a stored list of floats does not raise."),
 12: (F, "BENIGN", None, [], None, None, None, "high",
     "169-171 build print-only lists of primes by verdict; a missing prime simply is not printed. (The cross-recording default 'PER_WINDOW_NULL' at 196 is unreachable: a recording with no valid window crashes at idxmax on line 159 first.)"),
 13: (F, "BENIGN", None, [], None, None, None, "high",
     "214 carries the ledger's BENIGN (reader/F3.tsv); 265 guards a LinearRegression fit/score on a finite, NaN-masked bootstrap resample, which has no raising path."),
 14: (F, "COUNTED", None, [], None, None, None, "high",
     "prior ledger disposition COUNTED (reader/F3.tsv): a dropped cell is visible as a missing fit in the 16-cell list; did not fire."),
 15: (F, "BENIGN", None, [], None, None, None, "high",
     "load_level_index's counts are only printed as a level eigenvalue-count check in run_nns_classification.main; the statistic uses iter_maass_forms, which prints every skip."),
 16: (F, "BENIGN", None, [], None, None, None, "high",
     "load_level_index's counts are only printed (run_nns_classification.main 'Level eigenvalue-count check'); the classified spectra come from iter_maass_forms, which prints each skipped file."),
 17: (F, "COUNTED", None, [], None, None, None, "medium",
     "a missing golden baseline returns None and the leg is written as {'error': 'missing data or baseline'} in per_leg of the results JSON; it is excluded from the overall terminal, but the exclusion is carried in the output."),
 18: (F, "BENIGN", None, [], None, None, None, "high",
     "a polyfit failure only sets the descriptive loglog_decay_alpha to None; convergence and the terminal do not read alpha."),
 19: (F, "BENIGN", None, [], None, None, None, "high",
     "missing baselines fail closed: _baseline_sens None -> apparatus identity fails -> FLIP_N_INSTRUMENT_INCONSISTENT HALT; _baseline_n70k_ratio None -> per_leg error -> FLIP_N_PHI_RATIO_INDETERMINATE; 277 only nulls a descriptive alpha."),
 20: (F, "BENIGN", None, [], None, None, None, "high",
     "108: a missing b0haqgof3 baseline sets id_ok False (instrument inconsistent, halt); 268: a polyfit failure leaves descriptive alpha None, not read by the terminal."),
 21: (S, "FAIL_OPEN", "not_shown", [116], "_bh22_n100k_substrate", "MISSED", None, "high",
     "if sub_Liter_convergence_results.json cannot be read, _bh22_n100k_substrate returns None, main substitutes ref = means[LS[-1]] (the cell's own top value), so rel = 0 and every cell scores L_converged -> SUB_L_CONVERGED, a pass where the comparator was missing (substrate_ref None is written but the terminal is not flagged). Banked test3_sub_L_extend_results.json has substrate 0.000133 loaded and terminal SUB_L_STILL_DECAYING, so it did not fire there. 104 (_bh22_at) fails closed via the identity check: BENIGN."),
 22: (F, "BENIGN", None, [], None, None, None, "high",
     "113: a missing sensitivity_confirm spread sets id_ok False and the run halts INSTRUMENT_INCONSISTENT; 265: a polyfit failure only leaves descriptive alphas None."),
 23: (F, "BENIGN", None, [], None, None, None, "high",
     "105: a missing Test-1 baseline fails the apparatus identity check (halt); 240: polyfit failure only leaves descriptive alphas None."),
 24: (S, "FAIL_OPEN", "not_shown", [57], "load_certified", "MISSED", None, "medium",
     "an unreadable regated_instrument_results.json gives an empty certified map, every row's comparator becomes '—', and the summary verdict_changed_vs_certified is computed as False (rows with '—' are excluded), i.e. 'ratio-clean unfolding did not change the certified verdict' is reported with no comparator. Banked zoo_gap_recheck_results.json has a certified quad on all 6 rows, so it did not fire there."),
 25: (S, "FAIL_OPEN", "unknown", [59], "both_axes", "MISSED", None, "medium",
     "a seed whose joint_q_profile/joint_quadrant_diagnostic raises gets rep_med/quad None, and _agg takes the mean rep and modal quad over the surviving seeds with no count of how many contributed, the same shape as the ledger's FAIL_OPEN at phase36/kaneko_gcm.py:98; the arm verdicts (pivot BL, sub-side fires) read these. Whether any seed raised is not shown."),
 26: (S, "FAIL_OPEN", "unknown", [98], "snapshot_fingerprint", "MISSED", None, "high",
     "prior ledger disposition FAIL_OPEN (reader/F4.tsv): a raising snapshot is silently dropped and rep_med/quad are taken over survivors with no count; reachability was not established (AGREEMENT.md)."),
 27: (S, "FAIL_OPEN", "unknown", [47], "both_axes", "MISSED", None, "medium",
     "a (K, seed) cell whose joint_q_profile raises gets rep_med/quad None and run() averages rep_med and takes the modal quad over the survivors with no count, which feeds the repulsion-axis separation sep(d,'rep_med') read against the banked INSENSITIVE verdict; same shape as kaneko_gcm.py:98. Not shown to fire."),
 28: (S, "FAIL_OPEN", "unknown", [68], "snapshot_axes", "MISSED", None, "medium",
     "per-snapshot bare `except: pass`: a raising snapshot is dropped and rep/quad are the mean/mode over survivors with no count of contributing snapshots, and the K/Kc rows (desync 'clean BL' reading) are built from them; identical construction to the ledger's FAIL_OPEN at kaneko_gcm.py:98. Not shown to fire."),
 29: (F, "BENIGN", None, [], None, None, None, "high",
     "bank.get('verdict') is only echoed as a string into the result record and markdown; pass_ is computed from no_flip, both_flat and cell_match, not from the banked verdict."),
 30: (F, "BENIGN", None, [], None, None, None, "high",
     "prior ledger disposition BENIGN (reader/F4.tsv): the failure drops only optional rep_med/quad keys that the F1 promotion booleans never read."),
 31: (F, "COUNTED", None, [], None, None, None, "medium",
     "a failing quad_of returns (None, None) for that row, and every row, None included, is written to set4_calibrator_family_map.jsonl, so the drop is countable from the banked output; the printed per-(family, knob) means skip None. Unsure whether the printed table rather than the jsonl is the reported statistic."),
 32: (F, "BENIGN", None, [], None, None, None, "medium",
     "the bootstrap's `except: pass` guards spearmanr / rank-lstsq partials on resampled finite arrays, which return NaN rather than raise; no raising path, so no replicate is dropped."),
 33: (F, "BENIGN", None, [], None, None, None, "medium",
     "same boot_ci as blob adfe518fc2bb (only ROOT expansion differs): spearmanr / lstsq on finite resamples do not raise, so no replicate is dropped."),
 34: (F, "BENIGN", None, [], None, None, None, "medium",
     "stratified() cannot raise on a resample (0/0 gives NaN with a warning, not an exception), so the bootstrap's `except: pass` drops nothing."),
 35: (F, "BENIGN", None, [], None, None, None, "medium",
     "same code as blob 3ba5bdde042f: stratified() has no raising path on a resample, so no bootstrap replicate is dropped."),
 36: (F, "BENIGN", None, [], None, None, None, "high",
     "torch.cuda.empty_cache() cleanup; not a failure path for any value."),
 37: (S, "FAIL_OPEN", "not_shown", [51], "main", "MISSED", None, "medium",
     "one malformed line in a coordinate file drops the whole substrate, including the cells already read, from the two-axis re-audit with no count; the printed 'N substrates with the rate-robust axis' and the FAST-CLUSTERED (axis-incomplete) flag list then read as if that substrate had been examined and was clean. At 9e65faac (the commit that banked reaudit_twoaxis_summary.json) every tracked coordinate .jsonl parses, so it is not shown to fire."),
 38: (F, "BENIGN", None, [], None, None, None, "high",
     "torch/gc cleanup after the cascade; not a failure path for any value."),
 39: (F, "BENIGN", None, [], None, None, None, "high",
     "58 is cupy/GPU detection falling back to CPU (GPU_AVAILABLE False); 331 carries the ledger's BENIGN (reader/F4.tsv)."),
 40: (S, "FAIL_OPEN", "unknown", [97, 171], "_measure_shared; scan", "MISSED", None, "medium",
     "the propagation watcher skips any tracked .py it cannot open (e.g. tracked but deleted in the working tree): at 97 its imports are not counted toward SHARED_MIN (a module can silently fall out of SHARED), and at 171 the file is not scanned, so its hits are missed and the watcher stays green with no count of skipped files. 66 (fingerprint) and 90 (corrupt cache -> re-measure) are BENIGN."),
 41: (S, "FAIL_OPEN", "fired", [117, 118, 119], "lift", "REPORTED", "86b89a941b12", "high",
     "when DREiMac has no standard-range class, lift() falls back to standard_range=False and returns a coordinate, so compare() emits a winding count n_est for a row marked readable (mode='nonstandard_range') instead of UNREADABLE. Commit 86b89a941b12 records that the fallback emitted wrong counts in 14/15 rows below the censored rho edges (never read); the guard went into ring/detectors.py and this generator blob is unchanged."),
 42: (F, "BENIGN", None, [], None, None, None, "low",
     "the try wraps pari.charorder / zncharconductor on valid characters from chargalois, which have no raising path; the printed count is of characters actually used. Unsure: if it did raise, a character would be dropped uncounted."),
 43: (F, "BENIGN", None, [], None, None, None, "low",
     "same code as blob b035631c04fa (differs only in sys.path $HOME expansion): charorder/zncharconductor on valid characters do not raise; the used-character count is printed."),
 44: (F, "BENIGN", None, [], None, None, None, "high",
     "prior ledger disposition BENIGN (reader/F4.tsv): all 37,284 rows of usgs_M45_5yr.csv parse and n_events is reported."),
 45: (F, "BENIGN", None, [], None, None, None, "high",
     "morning-summary display generator: a missing/corrupt JSON gives None (section skipped), a failed Σ² lookup prints '?', and the ps listing is informational; no statistic is computed."),
 46: (F, "BENIGN", None, [], None, None, None, "medium",
     "a to_datetime failure falls back to a numeric parse of the same column (an alternate reading, not a substituted value); the event count is printed and too few events falls through loudly to the synthetic demo."),
 47: (F, "BENIGN", None, [], None, None, None, "medium",
     "per-row time-parse failure on usgs_M45_5yr.csv would drop a row, but the ledger re-checked that all 37,284 rows parse (run_earthquake_nns.py:63, BENIGN) and this driver prints the earthquake event count."),
 48: (F, "BENIGN", None, [], None, None, None, "medium",
     "same as blob 741eb4eac399: the USGS CSV rows all parse (ledger, run_earthquake_nns.py:63) and the event count is printed."),
 49: (F, "BENIGN", None, [], None, None, None, "high",
     "torch.cuda.empty_cache() cleanup; not a failure path for any value."),
 50: (F, "BENIGN", None, [], None, None, None, "high",
     "both are torch.cuda.empty_cache() cleanup; load failures themselves are recorded as error rows."),
 51: (F, "BENIGN", None, [], None, None, None, "high",
     "both are torch.cuda.empty_cache() cleanup; load failures are recorded as '_load' error entries."),
 52: (F, "COUNTED", None, [], None, None, None, "high",
     "prior ledger dispositions (reader/F4.tsv): 164 COUNTED (import failure -> whole signal skipped, visible absence), 173 BENIGN (unreachable on the claim's 18 files)."),
 53: (F, "BENIGN", None, [], None, None, None, "high",
     "both are torch.cuda.empty_cache() cleanup; architecture failures are recorded as error rows with flagged=True."),
 54: (F, "BENIGN", None, [], None, None, None, "medium",
     "per-row time parse on usgs_M45_5yr.csv: 'time' is column 0, so the naive comma split is safe, and the ledger found all 37,284 rows parse (run_earthquake_nns.py:63); the series is then capped by subsampling anyway."),
 55: (F, "BENIGN", None, [], None, None, None, "high",
     "prior ledger disposition BENIGN (reader/F4.tsv): unreachable on the claim's data (all 18 fungal CSVs load)."),
 56: (F, "BENIGN", None, [], None, None, None, "medium",
     "per-row USGS time parse: all 37,284 rows parse (ledger, run_earthquake_nns.py:63) and n_events is printed per family."),
 57: (F, "BENIGN", None, [], None, None, None, "medium",
     "same as blob 23f78164903a: the USGS rows all parse and n_events is printed."),
 58: (F, "BENIGN", None, [], None, None, None, "high",
     "nns_ks verdict is only recorded in the synthetic-validation dict; PIPELINE_VALID is decided by the ratio statistic alone."),
 59: (F, "BENIGN", None, [], None, None, None, "high",
     "nns_ks verdict is only recorded in the synthetic-validation dict; PIPELINE_VALID reads ratio_nearest only."),
 60: (F, "BENIGN", None, [], None, None, None, "medium",
     "the NaN return guards a 3-fold cross_val_predict on a cell where every kept type has >= 3 members (so StratifiedKFold is valid) and features are nan_to_num'd; no raising path, so the isfinite filter in within_B_cell drops nothing."),
 61: (F, "BENIGN", None, [], None, None, None, "high",
     "r.get('layer_b', {}).get('verdict') only records layer_b (absent by design for the G0s_* configs) as None in the synthetic-run output; nothing reads it as a pass."),
 62: (S, "FAIL_OPEN", "unknown", [198], "_fit_hawkes_exponential", "MISSED", None, "low",
     "if the L-BFGS-B Hawkes fit raises (or returns non-finite, lines 200-201), the initial guesses (mu = rate/2, branching 0.5) are returned as the fitted parameters with no flag, and the Hawkes surrogate is simulated from them as if fitted (res.success is also never checked). Low: minimize rarely raises on this objective."),
 63: (S, "FAIL_OPEN", "unknown", [198], "_fit_hawkes_exponential", "MISSED", None, "low",
     "same code as blob 263ac2271515 plus the public alias: a raising or non-finite Hawkes fit silently returns the initial guesses (branching 0.5) as fitted parameters for the surrogate; reachability is unclear."),
 64: (F, "BENIGN", None, [], None, None, None, "high",
     "this is the 22f6bb647395 fix site: _verdict_of returns verdict_amended or verdict (effective verdict), and an unreadable artifact returns None, which != minted and so is flagged stale (fails closed); 1492 is docstring."),
 65: (F, "BENIGN", None, [], None, None, None, "high",
     "the 22f6bb647395 fix site: amended verdict wins, and a missing/unreadable artifact gives None, which reads as warrant_stale (fails closed); 1461 is docstring."),
 66: (S, "FAIL_OPEN", "unknown", [55], "main", "MISSED", None, "low",
     "the publish-boundary gate silently skips any file it cannot read (read_text with errors='replace' leaves only OSError, e.g. permissions), so a leaking file it could not open passes as clean; 'files scanned' counts only the read files and no skip count is reported. Low: the reachable failure set is narrow."),
 67: (F, "COUNTED", None, [], None, None, None, "medium",
     "a raising sub-window is kept as a row labelled 'underpowered' with rep_med NaN, the same visible marker as the other too-few-events paths, and the mode/transition logic excludes underpowered labels explicitly; nothing is substituted as a measured value."),
 68: (F, "COUNTED", None, [], None, None, None, "medium",
     "same as blob ca7358491d39: the failing sub-window stays in the trajectory as a visible 'underpowered' row, which _stable_mode and the transition logic exclude by name."),
 69: (F, "BENIGN", None, [], None, None, None, "medium",
     "80/128/366 record or print the guarded verdict (None shows as None; status OK/BLOCKED is separate); 300 skips a unit whose spikes cannot be read only when ranking candidate units for a 3-unit verification sample, and the chosen units' statistics are unaffected."),
 70: (F, "BENIGN", None, [], None, None, None, "medium",
     "80/128/366 only record/print the guarded verdict; 300 affects only which pvc-11 units are picked for the 3-unit verification sample, not any unit's statistic."),
 71: (F, "BENIGN", None, [], None, None, None, "high",
     "multi-start curve_fit: a failed start is skipped and the best chi2 over the other starts is kept (normal control flow); if all fail, best is None and the caller crashes loudly. (absolute_sigma=True on an estimated sigma is an F13 matter.)"),
 72: (F, "BENIGN", None, [], None, None, None, "medium",
     "skipping an unparseable/unreadable .py can only remove consumers or guard edges, which turns the board red (a new dark guard, an edge-count mismatch or a DARK new guard); it cannot manufacture a pass."),
 73: (F, "BENIGN", None, [], None, None, None, "medium",
     "as blob 8ed27feca336: a skipped file can only shrink consumers/edges, which fails the check; no false pass."),
 74: (F, "BENIGN", None, [], None, None, None, "medium",
     "a skipped file can only remove consumers/edges, which turns the board red. (This blob's os.walk lacks '.claude' in SKIP, so nested worktrees count as consumers: an F17 tree-walk issue, not F16.)"),
 75: (F, "BENIGN", None, [], None, None, None, "high",
     "a seal-integrity check that must read the sealed 'verdict' (threadledger._verdict_of docstring names it), checks that verdict_amended is present on the next row, and a missing verdict fails."),
 76: (F, "BENIGN", None, [], None, None, None, "high",
     "a seal-integrity check: reads the sealed label by design and separately requires the correction key; a missing verdict fails the row."),
}

groups = [json.loads(l) for l in open(inp)]
assert len(groups) == 77 and set(D) == set(range(77))
with open(out_p, "w") as fh:
    for i, g in enumerate(groups):
        disp, fo, fired, sl, encl, rec, ref, conf, reason = D[i]
        m = meta[i]
        if encl is None:
            seen = []
            for h in g["hits"]:
                e = m["encl"][str(h["line"])]
                if e not in seen:
                    seen.append(e)
            encl = "; ".join(seen)
        if disp == "FP":
            assert fo in ("COUNTED", "BENIGN") and fired is None and not sl and rec is None
        else:
            assert fo == "FAIL_OPEN" and fired in ("fired", "not_shown", "unknown") and sl and rec
            assert all(any(h["line"] == x for h in g["hits"]) or x in (118, 119) for x in sl)
        for h in g["hits"]:
            p = h.get("prior")
            if p:
                if p["label"] == "FAIL_OPEN":
                    assert disp == "SHAPE"
        row = {"family": g["family"], "path": g["path"], "blob": g["blob"],
               "disposition": disp, "reason": reason, "shape_lines": sl, "enclosing": encl,
               "record": rec if disp == "SHAPE" else None, "record_ref": ref,
               "known_unfixed": False, "on_main": bool(m["on_main"]), "confidence": conf,
               "detail": {"fo_label": fo, "fired": fired}}
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
print("wrote", out_p)

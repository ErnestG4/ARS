"""Build F4.tsv from input_F4.jsonl + the dispositions below. Claims None = all of the function's claims."""
import json
import sys

INP = "/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/input_F4.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/F4.tsv"
F, C, B = "FAIL_OPEN", "COUNTED", "BENIGN"

D = {}


def put(ref, line, pat, disp, reason, claims=None):
    D[(ref, line, pat)] = (disp, claims, reason)


r = "phase34e/run_cross_level.py:main"
put(r, 54, "EXC", B, "missing Test-1 file prints ERROR and returns before any output is written (fails closed)")
put(r, 60, "EXC", C, "missing berry_robnik.json -> t2=None -> test2_consistent=None, which the fully_consistent verdict treats as a pass; the substitution is marked: summary.test2_consistent is written as null. Banked cross_level_test4.json has test2_consistent=true (file present)")
put(r, 70, "EXC", F, "if sato_tate_v3.json is absent the loop silently falls back to the superseded v1 sato_tate.json and its KS stats / normalization gate enter test3_* as if v3; nothing records which file was read. Latent: banked cross_level_test4.json (all four summary fields true) and data/phase34e_results show v3 was read. Conservative on the verdict: v1's normalization_gate pass_check is False at all 6 levels, so the fallback gives PARTIAL, but v1 KS stats would be reported as test3_ks_consistent. If neither file exists t3=None is marked null in summary")
put(r, 84, "GETD", B, "run_nns_classification.main writes every PRIMARY_LEVELS key unconditionally (it raises otherwise), so the None default is unreachable")
put(r, 85, "SKIP", B, "as 84 (unreachable)")
put(r, 93, "SKIP", B, "as 84 (print loop only; unreachable)")
put(r, 119, "SKIP", B, "run_berry_robnik writes every level unconditionally; unreachable")
put(r, 145, "SKIP", B, "run_sato_tate_v3 (and v1) write every level unconditionally; unreachable")

put("phase34e/run_nns_classification.py:main", 140, "GETD", B, "print-only count of forms per level; never reaches a statistic")

r = "phase34e/run_sato_tate_v3.py:run_level_st_v3"
put(r, 93, "SKIP", B, "bad primes p | N excluded by definition (Sato-Tate is stated at good primes); design selection, not a failure; n_ap reported")
put(r, 111, "NANR", B, "KS NaN only if <= 1 a(p) inside [-2,2]; thousands per level, unreachable; NaN would also fail the ks_consistent comparison (fail closed)")

r = "phase34f/run_pipeline_validation.py:synth_weyl_3d"
put(r, 85, "NANAGG", B, "wigner_unfold returns NaN only for eigenvalues outside the semicircle radius 2 sqrt(N); sample_rmt_unfolded has already cut 7.5% per edge, so no NaN reaches the mask (unreachable). Note: the [:n] slice yields 0.85(n+200) < n points, a size shortfall unrelated to this hit")
put(r, 97, "NANAGG", B, "as 85")

r = "phase34f/zomega_loader.py:normalization_gate"
put(r, 153, "NANAGG", B, "finiteness check feeding an assert (a guard that raises)")
put(r, 162, "NANAGG", B, "as 153")

r = "phase34f_cohh/bianchi_data_loader.py:parse_newforms"
put(r, 62, "SKIP", B, "blank line; normal control flow")
put(r, 65, "SKIP", C, "malformed / non-weight-2 lines counted in parse_newforms.stats n_bad, printed by run_cohh ('skipped N malformed'); findings record 0 malformed of 40,030 + 42,343 forms")
put(r, 70, "EXC", C, "as 65 (n_bad)")
put(r, 73, "SKIP", C, "as 65 (n_bad)")

put("phase34f_cohh/bianchi_data_loader.py:rp_good", 225, "SKIP", B, "bad primes excluded by definition (Hecke eigenvalue only at good primes); design selection, not a failure")

r = "phase34f_cohh/bianchi_data_loader.py:select_ordering"
put(r, 168, "NANR", B, "tot = 0 -> NaN, which fails every passes() comparison -> verdict UNRESOLVED -> run_cohh halts (fails closed)")
put(r, 180, "SKIP", B, "bad-prime exclusion inside the decode gate's RP-bound check; design")
put(r, 184, "NANR", B, "as 168")

r = "phase34f_cohh/run_cohh.py:main"
put(r, 181, "SKIP", C, "empty stratum written as verdict EMPTY with n=0 in st_results.json; cell verdict then PARTIAL")
put(r, 189, "SKIP", C, "n < 200 written as verdict UNDERPOWERED with n in st_results.json")
put(r, 199, "NANR", B, "NaN only when no P-cut has >= 200 values; chen_shrinks then requires len(scan) >= 2 and is False -> ENGINE_DISCREPANCY (fails closed); NaN only printed. finite_P_scan lists the cuts that survived")
put(r, 200, "NANR", B, "as 199")
put(r, 229, "GETD", B, "missing stratum key -> '' -> not ok -> COHOMOLOGICAL_H_PARTIAL (fails closed)")

put("phase34f_cohh/run_floor_analysis.py:floor", 55, "NANR", B, "called only after len(xs) >= 200; n > 0 always, unreachable")
put("phase34f_cohh/run_floor_analysis.py:main", 87, "SKIP", C, "a depth k with < 200 pooled values is left out of the scan; every surviving row carries per_form_depth and n, so the drop is a visible absence in floor_analysis.json (and the 'deep' endpoint is labelled with its actual depth). Off-hit: line 68 ignores select_ordering's verdict, so an UNRESOLVED decode (ordering None) silently falls to ratprime ordering; run_cohh resolved it on the banked data")

r = "phase35a/run_35b_diagnostic.py:cell_row"
put(r, 57, "NANR", B, "joint_q_profile always returns a rep_int_q column; the NaN fallback is unreachable")
put(r, 57, "NANAGG", B, "nanmedian over ALL bands (not only well-powered) drops NaN-rep bands uncounted, but at N=2584 every q <= 30 band has >= 50 pooled spacings, so no NaN occurs; and P36_TRACK0 item 3 gates on modal quadrant + a bit-match against run_35b_results.json made by this same function, so the match boolean cannot be moved by it")

r = "phase36/kaneko_gcm.py:snapshot_fingerprint"
put(r, 98, "EXC", F, "bare except: pass. A snapshot whose joint_q_profile / joint_quadrant_diagnostic raises is silently dropped, and rep_med (mean of per-snapshot medians) and the modal quad are taken over the survivors; nothing records how many of the ~30 snapshots per epsilon contributed (the same uncounted drop applies to snapshots with no well-powered band, line 95). Touches the repulsion-axis readout (rep_med/quad, sep_rep) of both claims; CV and mass<0.3 are computed before the try and are unaffected. Reachability not established: a local probe of all 14 epsilon cells did not finish in 15 min, so whether any snapshot raises is unmeasured")
put(r, 100, "NANR", C, "no surviving snapshot -> rep_med/quad None, printed as None in the epsilon table; sep_rep excludes None cells explicitly. Visible marking; the uncounted part is the per-snapshot drop at 98")

put("phase36/lanczos_local_measure.py:phi_exact", 74, "NANR", B, "pattern matched the None newaxis in w[None, :]; not a failure path")
put("phase36/lanczos_local_measure.py:phi_from_measure", 68, "NANR", B, "as phi_exact:74 (None is a newaxis index)")

put("phase36/track0_regression.py:main", 196, "EXC", B, "an item that raises is set to False, the error recorded in RESULTS[error_*], and overall_pass becomes False (fails closed)")

put("phase36/track4_frontend.py:f1_crossing_intervals", 90, "NANR", C, "too few 2pi crossings -> None -> f1_readout None; in f1_run a None band/alpha is left out of band_sweep/alpha_sweep and counted by verdict F1_n_bands_measured / F1_n_alpha_measured (robustness needs >= 2); lambda_bracket keeps None entries (visible) and monotonicity needs >= 4; metal/insul None -> F1_separates False")
r = "phase36/track4_frontend.py:f1_readout"
put(r, 101, "NANR", C, "as f1_crossing_intervals:90")
put(r, 113, "EXC", B, "a joint_q_profile failure drops only the optional rep_med/quad keys; F1 promotion booleans use W1d (computed before the try) and never read rep_med/quad")
put("phase36/track4_frontend.py:phi_t", 75, "NANR", B, "pattern matched the None newaxis index; not a failure path")

put("pll_bank.py:pll_bank_gpu", 331, "EXC", B, "kernel-compile failure falls back to the CPU implementation of the same PLL bank; and the claim is a call-site census with no statistic")

r = "railed.py:brody_q"
put(r, 145, "NANR", B, "missing key -> Bounded(value=None) (railed=False), but brody_q has no call site on the rail-count path: verify_pvc11_retention.py reads pvc-11.jsonl directly and fails on any null (arm E) and on a count != 1152 (arm D)")
put(r, 146, "GETD", B, "flat-record fallback for the axes dict; and off the counting path as 145")

r = "rigidgate/annotate_rates.py:main"
for ln in (78, 79, 80, 81):
    put(r, ln, "GETD", B, "R2, R3 (gate_measured.json) and witness, hyper_arm (kag_measured.json) are all present at the pin; default unreachable (n_rows = 22 also reported)")

put("rigidgate/delta3_short_lever.py:d3_pair", 53, "NANR", B, "delta3 returns None only for < 200 points or span <= L; here n >= 343 unit-mean points and L <= 40, so NaN is unreachable")
r = "rigidgate/delta3_short_lever.py:main"
put(r, 81, "NANAGG", B, "no NaN can arise (see d3_pair:53), so the finite-mask removes nothing; note the FP dict carries no n if it ever did")
put(r, 82, "SKIP", B, "unreachable (as 81); would write an explicit error row")
put(r, 92, "NANAGG", B, "as 81")
put(r, 98, "NANAGG", B, "as 81 (GOE/clock/antithetic FP draws all finite)")

put("rigidgate/proposed_rule.py:deployed_cell", 68, "NANR", B, "None = 'not RIGID_GUE, defer to the Poisson-side cells'; the rule's normal output, not a failure")
put("rigidgate/proposed_rule.py:rigid_cell", 61, "NANR", B, "as deployed_cell:68 (documented hand-off value)")

put("run_dirichlet_edge.py:gamma1_norm", 86, "NANR", B, "no character has an empty zero list (min 114 zeros of 630); unreachable. Would also show as gamma1_raw.n < n_real (same filter)")
put("run_dirichlet_edge.py:two_sample_ks", 38, "NANR", B, "group sizes 92 / 538 >= 5; unreachable")
put("run_dirichlet_family.py:aggregate_pool", 207, "NANR", B, "all three groups non-empty (4.05M / 566k / 3.49M pooled); unreachable. The size > 50 filter at 206 drops nothing either (recomputed: every character pools > 50)")
r = "run_dirichlet_family.py:analytical_nns"
put(r, 57, "SKIP", B, "f_pll <= 1/2 bands excluded by design (fixed bank definition), not a failure")
put(r, 63, "SKIP", B, "recomputed from data/dirichlet_zeros.json: 0 bands dropped over 630 characters, and the pooled total 4,051,472 equals the banked aggregate n exactly")
put(r, 65, "SKIP", B, "unreachable after >= 11 sorted distinct heights")

r = "run_earthquake_nns.py:parse_csv"
put(r, 60, "NANR", B, "empty mag -> NaN affects only magnitude-band masks; the claim's mass03 is on the global catalogue (times only). 0 empty mags in the CSV")
put(r, 61, "NANR", B, "latitude never reaches the global statistic")
put(r, 62, "NANR", B, "longitude never reaches the global statistic")
put(r, 63, "EXC", B, "unparseable rows would be dropped uncounted, but all 37,284 rows of usgs_M45_5yr.csv parse (re-checked) and n_events = 37284 is reported; unreachable on the claim's data")

put("run_eeg_full.py:agg_print", 146, "NANR", B, "pools are defaultdict lists created only on append, so an empty pool never reaches agg_print; unreachable")
put("run_eeg_full.py:load_eeg", 62, "NANR", B, "subjects are admitted only with >= 14 EDFs (the full R01-R14 set), so a missing run file is unreachable for used subjects; a missing subject x condition would anyway appear as absent segment rows")

r = "run_fungal_nns.py:detect_spikes"
put(r, 85, "NANAGG", B, "nanstd after nan_to_num: no NaN remains, so nothing is skipped")
put(r, 107, "SKIP", B, "e <= s cannot occur after the start/end alignment; guard")
put(r, 109, "SKIP", B, "minimum spike width is part of the detector definition (normal control flow), not a failure")

put("run_lmfdb_edge.py:two_sample_ks", 55, "NANR", B, "root-number groups n = 70 / 17 >= 5; unreachable")
r = "run_lmfdb_family.py:aggregate_pool"
put(r, 208, "GETD", B, "classification always set for every curve in the per-curve loop; default unreachable")
put(r, 208, "SKIP", B, "no curve is 'insufficient' (recomputed at height 200: every curve pools > 50; total 748,013 = banked aggregate n); per_curve records best anyway")
r = "run_lmfdb_family.py:analytical_nns"
put(r, 73, "SKIP", B, "f_pll <= 1/2 excluded by design")
put(r, 79, "SKIP", B, "recomputed at height 200 over 87 curves: 0 bands dropped, pooled 748,013 = banked n")
put(r, 81, "SKIP", B, "unreachable after >= 11 sorted distinct heights")
put("run_lmfdb_family.py:ks_to", 91, "NANR", B, "classify is only reached with >= 50 spacings; unreachable")

r = "run_phase13_layer_sweep.py:main"
put(r, 103, "SKIP", C, "layer with < 20 peaks written as a per_layer row with error='insufficient'")
put(r, 110, "SKIP", C, "full_analysis error written into the layer's row")
put(r, 120, "GETD", B, "pair_correlation_full always returns repulsion_integral; its 0.0 insufficient branch (t.size < 20) is unreachable because full_analysis requires >= 20 events")
put(r, 125, "GETD", B, "print-only")
put(r, 125, "NANR", B, "print-only")
put(r, 126, "GETD", B, "print-only (as 120)")

r = "run_phase15_calibrators.py:main"
put(r, 105, "EXC", F, "a generator that raises silently drops that (class, seed) from the parquet and so from KNN train/test, while phase15_seeds.json still lists all 5 seeds for the class (seeds_log is filled before the loop). Reachable for the file-backed zeta_first_2000 loader (missing odlyzko_zeros6.txt); the synthetic generators are pure numpy. Latent: banked parquet has all 8 synthetic classes x seeds 0-4 and zeta seed 0")
put(r, 139, "NANAGG", B, "re-checked on the banked parquet: 8200 well-powered rows before and after dropna (n = 2000 gives >= 50 pooled spacings in every non-underpowered band)")
put(r, 203, "SKIP", B, "plot-only")

put("run_phase15_cross_signal.py:load_binance", 149, "NANR", C, "no day file -> None -> main skips the signal with a printed message and it has no rows in the parquet; the claim's number is absent rather than substituted (visible absence)")
r = "run_phase15_cross_signal.py:load_fungal_pool"
put(r, 164, "EXC", C, "import failure -> None -> whole signal skipped (visible absence)")
put(r, 165, "NANR", C, "as 164")
put(r, 173, "EXC", B, "a per-file load failure would drop the file from the pool uncounted, but the identical load_fungal_csv loads all 18 CSVs (run_fungal_nns reports n_files = 18 of 18 found); unreachable on the claim's data")
put(r, 189, "NANR", B, "pool has 35 units on the claim's data; unreachable")
r = "run_phase15_cross_signal.py:load_solar_M_plus"
put(r, 133, "NANR", C, "missing CSV -> None -> signal skipped (visible absence)")
put(r, 136, "NANAGG", B, "re-checked: 0 of 358,885 tstart values fail to parse, so dropna removes nothing")
put(r, 138, "NANR", B, "9,750 M/X flares >= 100; unreachable")
r = "run_phase15_cross_signal.py:main"
put(r, 217, "EXC", C, "loader exception -> signal skipped with a printed message and no parquet rows; each listed claim reads one signal, which is then absent rather than substituted")
put(r, 220, "SKIP", C, "as 217")
put(r, 262, "GETD", B, "plot colour")

r = "run_phase17_extractor_arch_matrix.py:main"
put(r, 286, "EXC", C, "an architecture that fails has no rows in the parquet (visible absence); the claim's per-arch rep median is then missing, not substituted")
put(r, 307, "NANAGG", B, "per-extractor sigma-hat spread, not the claim's statistic (per-arch rep_int_q median); n_valid is reported anyway")
put(r, 308, "SKIP", B, "as 307")
put(r, 311, "NANR", B, "as 307 (spread NaN with n_valid recorded)")
put(r, 328, "NANAGG", B, "as 307")
r = "run_phase17_extractor_arch_matrix.py:run_architecture_extractors"
put(r, 136, "EXC", C, "extractor failure written as a row with NaN, flagged=True and the error string")
for ln in (141, 142, 143):
    put(r, ln, "NANR", C, "as 136 (row marked by error and flagged)")
put(r, 147, "SKIP", C, "< 50 events written as a row with n and error='underpowered' (banked: Qwen/Phi-3 target_jumps n = 139 / 55, both measured)")
for ln in (154, 155, 156):
    put(r, ln, "NANR", C, "as 147")
put(r, 163, "NANR", B, "with >= 50 events every q band has n_events_q >= 30, so `well` is never empty; unreachable. Per-band NaN rep (the joint_q_profile 801 mechanism) needs < 50 pooled spacings, also unreachable at n >= 50 with q_max = 30")

r = "run_phase17_limits.py:main"
put(r, 66, "NANR", B, "truth values 1.0 / 2.0 / 0.10 / 7 are all non-zero; unreachable")
put(r, 87, "SKIP", B, "every class has rows; plot-only")
put(r, 119, "SKIP", B, "every class has rows; unreachable")
r = "run_phase17_pure_recovery.py:main"
put(r, 149, "SKIP", B, "every class is generated; unreachable (and len(summary) is printed)")
put(r, 173, "SKIP", B, "plot-only")
put(r, 177, "SKIP", B, "plot-only")

r = "run_phase17_real_signal_recovery.py:main"
put(r, 164, "EXC", C, "loader failure -> no row for that signal (visible absence in the parquet); the claim's sigma-hat is then missing, not substituted")
put(r, 167, "SKIP", C, "< 50 events written as a row with n = 0, flagged, error='insufficient'")
put(r, 170, "NANR", C, "as 167")
put(r, 206, "SKIP", B, "print loop over absent rows (normal control flow)")
put(r, 217, "SKIP", B, "as 206")
put(r, 225, "SKIP", B, "as 206")
put(r, 231, "NANAGG", B, "forest-plot only")
put(r, 250, "GETD", B, "plot colour")
put(r, 258, "GETD", B, "plot colour")

r = "run_phase17_threshold_induction.py:measure"
put(r, 88, "NANR", C, "< 30 events -> row with underpowered=True; the aggregate excludes it and n_seeds counts valid seeds (banked: none underpowered)")
put(r, 89, "NANR", C, "as 88")
put(r, 92, "NANR", B, "with >= 30 events the q = 1 band alone has n_events_q >= 30, so `well` is never empty; unreachable (banked: all 25 rows finite)")
put(r, 101, "NANR", B, "as 92")

for fn, (l1, l2, l3) in (("load_dirichlet_pooled", (151, 152, 156)), ("load_lmfdb_pooled", (128, 129, 133))):
    r = f"run_phase18_finding_validation.py:{fn}"
    put(r, l1, "GETD", B, "every record has a 'zeros' key; default unreachable")
    put(r, l2, "SKIP", B, "min zero count is 114 (Dirichlet) / 233 below height 200 (LMFDB); unreachable")
    put(r, l3, "SKIP", B, "unreachable after >= 5 distinct sorted heights")

r = "run_phase20_classification.py:main"
note = "claim PHASE20_BGP_POC states no statistic (exploratory status line), so nothing reaches one"
put(r, 184, "SKIP", B, note + "; missing quiescent parquet is printed")
put(r, 205, "SKIP", B, note + "; missing event parquet is printed")
put(r, 211, "SKIP", B, note + "; empty trajectory is printed")
put(r, 234, "SKIP", B, note + "; (a collector without a baseline would drop silently from the descriptor table / R^2)")
put(r, 266, "SKIP", B, note + "; insufficient-data R^2 is printed")
put(r, 272, "NANR", B, note + "; zero-variance R^2 printed as nan")
put(r, 297, "GETD", B, "plot colour")
put(r, 331, "SKIP", B, "plot-only")

put("run_phase9.py:load_earthquakes_unfolded", 117, "NANAGG", B, "re-checked with pandas: 0 of 37,284 USGS times coerce to NaT, so dropna removes nothing")
put("run_phase9.py:load_fungal_pool", 86, "EXC", B, "a per-file load failure would drop the file uncounted, but the identical loader loads all 18 CSVs (run_fungal_nns n_files = 18); unreachable on the claim's data")

put("survey/mask_kag.py:kag", 92, "SKIP", C, "a tile with < 500 data points is skipped; each kept tile is a row with ra0/dec0/n_d, so a skipped tile is a visible absence in the gate output")
put("survey/mask_kag.py:run_tile", 61, "NANAGG", F, "g bins with non-finite (DD = 0) or <= 25 effective DD pairs are silently left out of zs, so the D1 gate's worst_z and mean_z are computed over fewer bins, with no per-tile count of excluded bins in the rows. Reachable at the smallest separations (0.05-0.10 deg) in sparse tiles near the 500-point floor (~30 expected pairs in a 10x10-deg tile). Direction: removes chances to exceed 4.5, i.e. favours PASS on the must-read-1 arm; F and its z are unaffected")

r = "survey/tiling.py:build_tiles"
put(r, 57, "SKIP", B, "polar-row guard; footprint construction, not a failure")
put(r, 61, "SKIP", B, "empty dec row; normal control flow")
put(r, 70, "SKIP", B, "sealed pre-measurement acceptance rule (effective area >= 60% of nominal) defining the tile population, not a failure path")

put("thermo/gauss_thermo.py:GaussOperator.leading_perron", 243, "SKIP", B, "an eigenvector column cannot be identically zero; guard. Off-hit: lines 252-253 silently fall back to the power-iteration eigenvalue (the pollution-prone one) when no sign-definite vector is found, with nothing marking it")
put("thermo/tier1_compare.py:main", 81, "GETD", B, "every control_exact row is created with digits_vs_published; default 99 unreachable")

r = "transition_diagnostic.py:characterize_transition"
put(r, 465, "NANAGG", B, "non-finite trajectory feature reported as None (marked); the Chialvo claim rests on rep_med separation, not on these features")
put(r, 466, "NANAGG", B, "as 465")

r = "universality.py:compute_nns"
put(r, 111, "NANR", B, "NaN result carries an explicit 'insufficient' label; unreachable on the zeta windows (thousands of zeros) and the trended-GUE draws")
put(r, 116, "NANR", B, "as 111 ('empty' label)")


def main():
    rows = ["ref\tline\tpattern\tdisposition\tclaims\treason"]
    missing = []
    for l in open(INP):
        d = json.loads(l)
        allc = ",".join(c["id"] for c in d["claims"]) or "none"
        for h in d["hits"]:
            k = (d["ref"], h["line"], h["pattern"])
            if k not in D:
                missing.append(k)
                continue
            disp, claims, reason = D[k]
            cl = claims or allc
            rows.append("\t".join([d["ref"], str(h["line"]), h["pattern"], disp, cl,
                                   reason.replace("\t", " ").replace("\n", " ")]))
    open(OUT, "w").write("\n".join(rows) + "\n")
    print(len(rows) - 1, "rows;", "missing:", missing)
    from collections import Counter
    print(Counter(r.split("\t")[3] for r in rows[1:]))


main()

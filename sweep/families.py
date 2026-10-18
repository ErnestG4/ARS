"""Task 0b step 2b — the defect-family catalogue, as data. Committed BEFORE any site is searched.

Every raw pattern name on a code-bearing row (kind CODE_DEFECT, or CLAIM_RETRACTION with a code_signature)
maps to exactly one family. `python3 sweep/families.py` refuses (exit 1) if any such name is unmapped,
mapped twice, or mapped to an unknown family, and otherwise writes sweep/family_map.tsv (row-level:
hash, pattern, family) and prints per-family row counts.

TIERS (what the sweep does with a family):
  A — instrument families: grep every site, classify each hit, and run a red-path test that reproduces the
      original symptom at every testable site.
  B — site inventory by grep, with a mechanical test where one exists; otherwise disposition by reading.
  C — no site sweep: inference-design, checker-tooling and arc-local defects. They feed ARSv2's own
      construction-time rules and the claim ledger (Task 2), not a grep.
Rows with no code (PROCESS_DEFECT, DOC_DEFECT, CLAIM_RETRACTION without code_signature) are handled by
step 3 (every documented "fixed" claim gets its test or is marked UNVERIFIED) and by the ledger.
"""
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

FAMILIES = {
    "F01": ("A", "Clipped, railed or truncated bounded estimators (value pinned at a bound; pileup)"),
    "F02": ("A", "Unfolding mismatched to the density or scale (global mean, self-unfold across conditions, "
                 "local bandwidth that is a high-pass, per-call renormalisation)"),
    "F03": ("A", "Farey-band / RF axis collapse (passage t*f-1 cancels f; band-count bias in per-prime RF)"),
    "F04": ("A", "Output tied to the unit of t (1-unit bins, fc_ref = 1.0, absolute ms thresholds, fixed L "
                 "across substrates, time-origin offsets; the Task 0 2*pi mismatch)"),
    "F05": ("A", "Counting-function fit unfolds (polyfit degree/conditioning, wrong L-function degree, fixed "
                 "reference N)"),
    "F06": ("A", "Argmin-to-surmise classifiers with no reject option (a clock reads GUE)"),
    "F08": ("B", "Null and surrogate calibration (few draws, ddof, reseeding, shared seeds, wrong structural "
                 "null, KS p-values at large n)"),
    "F09": ("B", "Copy drift: re-implemented estimators, re-typed reference constants and literals"),
    "F10": ("A", "Superposition and pooling of trains or objects before a spacing/RF statistic"),
    "F11": ("A", "Event extraction from continuous traces that manufactures repulsion (peaks, crossings, "
                 "minimum-separation filters, integer quantisation)"),
    "F12": ("A", "Stride decimation and positional slicing before a pair statistic"),
    "F13": ("B", "Error models, pooling weights, rates and denominators"),
    "F14": ("B", "Numerical precision, grids and convergence (tier A for the large-phase sub-pattern, which "
                 "engine v2's S(f) inherits)"),
    "F15": ("C", "Verdict and inference design (lattices, dead/inert arms, existence statistics, selection, "
                 "theorem-fixed fits, location error bars)"),
    "F16": ("B", "Fail-open lookups and silent-miss logic (.get defaults, superseded fields, truthiness)"),
    "F17": ("B", "Harness, shell and paths (literal $HOME, pipes masking $?, pgrep self-match, tree walkers, "
                 "partial runs rewriting outputs)"),
    "F18": ("C", "Checker and audit tooling (vacuous red paths, inert witnesses, checkers that mirror the code "
                 "they check, orphaned guards)"),
    "F19": ("A", "RMT/arithmetic generators and reference formulas (variances, constants, signs, conventions)"),
    "F20": ("A", "Data completeness and input pinning (missing zeros, close pairs, unpinned globs and seals)"),
    "F21": ("C", "Arc-local or external-code defects with no ARS-wide shape"),
    "F07": ("C", "One-sided calibration, thresholds and sweeps; calibrator realism"),
    # Added 2026-10-18 (round 56; PATTERNS.md A9), after the step-2 classification. No classified legacy commit
    # carries it: its source is the specarith cs4 (B) finding (a window grid anchored on the data's own origin,
    # phase-locked to a near-lattice; the phase-averaging calibrator could not see it). Its MAP entry is empty.
    "F22": ("A", "Anchoring / origin: a gridded or windowed statistic whose grid origin is tied to the data "
                 "(floor((x - x0)/L), bins from the first event or data min, fixed-stride windows from index 0), "
                 "so the output depends on the grid phase; a calibrator that averages over phase cannot see it"),
}

MAP = {
    "F01": """railed_bounded_estimator censored_rail_fused_into_verdict_class repair_not_propagated_to_shared_module
              tail_truncation_discards_signal estimator_constant_output bundled_undisclosed_estimator_change
              rail_detected_by_proximity_not_pileup rail_flag_not_independently_checked""",
    "F02": """global_mean_unfold_nonstationary global_cv_on_concatenated_epochs unit_mean_normalise_destroys_period
              estimator_floor_read_as_signal stimulus_rate_not_removed_by_self_unfold per_call_self_normalisation
              within_block_rescale_drift_smear untagged_estimator_provenance_conflation
              local_kde_unfold_absorbs_long_range""",
    "F03": """overlapping_band_pooling band_invariant_unit_mean_nns band_count_bias_per_prime_amplitude""",
    "F04": """units_tied_to_seconds grid_dependent_threshold absolute_vs_relative_time_origin
              absolute_threshold_substrate_dependent_quantile fixed_window_length_across_substrates""",
    "F05": """polynomial_staircase_unfold fixed_reference_unfold_ratio_artifact underfit_polynomial_unfold_curvature
              ill_conditioned_raw_polyfit underordered_polynomial_unfold unfold_wrong_degree_counting_function""",
    "F06": """argmin_classifier_no_null_option argmin_classifier_no_rejection_region ks_against_point_mass_degenerate
              nns_marginal_read_as_class""",
    "F07": """one_sided_threshold one_sided_boundary_reporting ordered_known_answer_gate_blind
              calibrator_bias_equals_finding unswept_nuisance_threshold arbitrary_unjustified_threshold
              degenerate_positive_control known_answer_breaks_seed_config_correlation one_sided_parameter_sweep""",
    "F08": """rate_matched_poisson_wrong_structural_null rng_reseeded_inside_loop ks_pvalue_at_large_n
              ks_statistic_without_n_floor point_estimate_nuisance_in_null ci_vs_point_null_ignores_reference_width
              null_mismatched_to_construction z_score_null_sd_instability wrong_null_for_gate
              z_extrapolated_beyond_null_draws diagnostic_null_assumed_nominal null_variance_missing_term
              surrogate_blind_spot_unstated null_refits_baseline_per_permutation shared_bootstrap_seed_across_units""",
    "F09": """copy_drift_reimplemented_estimator undeclared_instrument_constant typed_literal_not_read_from_artifact
              unpinned_literal_constant hardcoded_stale_literal stale_constant_ref_after_refactor
              verifier_mirrors_checked_code unsealed_instrument_parameter copy_drift_reference_constant""",
    "F10": """duplicate_units_inflate_n pooling_k_objects_induces_q_eq_k concatenate_then_diff_superposition
              pooled_train_superposition_for_repulsion time_grid_quantization_pooled_train
              sqrtN_scaling_statistic_compared_across_N""",
    "F11": """find_peaks_on_autocorrelated_continuous_trace bandpass_zero_crossing_events
              integer_position_metric_quantization threshold_upcross_induces_repulsion
              min_separation_event_extraction_hard_core""",
    "F12": """stride_decimation_destroys_pair_correlation positional_slice_as_value_trim
              stride_decimation_destroys_pair_structure subsampled_below_native_resolution""",
    "F13": """ensemble_mean_estimand_for_per_realization_gate fit_covariance_ignores_shared_replicate_correlation
              boundary_rate_without_denominator count_scope_mismatch aggregate_banked_without_spread
              inverse_variance_pooling_estimated_weights unweighted_mean_of_unequal_parts wrong_denominator
              se_quoted_as_ci_bound variance_ratio_evaluated_at_different_p asymmetric_chi2_dof_rescale
              absolute_sigma_true_under_misspecification error_model_picked_by_inspection
              degenerate_fit_parameterization residual_noise_estimate_understates_sigma""",
    "F14": """underresolved_reference_grid underconverged_iteration_parameter large_phase_double_precision_loss
              coarse_grid_aliases_oscillating_term newton_accept_on_step_only nearest_grid_readout_not_matched_L
              estimator_not_scale_converged sup_over_grid_excludes_endpoint signed_value_in_error_bound
              overstrict_gate_criterion extrapolation_holds_moving_target_flat float_boundary_comparison_rational
              ratio_near_zero_denominator spectral_pollution_largest_modulus_eig point_sample_peak_estimator
              unnormalised_large_offset_power_sum fit_range_includes_saturated_regime bin_center_mask_includes_boundary
              underresolved_prediction_quadrature richardson_outside_asymptotic_regime
              numerical_cdf_inversion_interpolation_floor unconverged_fixed_point_linearisation
              euler_maclaurin_cutoff_too_small batched_broadcast_bug_scalar_selftest_blind""",
    "F15": """median_for_existence_question incomplete_verdict_lattice single_representative_per_class
              inert_arm_scored_as_verdict share_read_as_absence selected_max_with_winner_bootstrap
              single_shot_verdict_near_boundary max_minus_min_drift_discriminant
              single_nuisance_slice_reported_as_constant auto_verdict_tag_wrong_discriminant
              orthogonality_from_unreliable_axis verdict_without_input_sanity first_failure_scan_estimator_bias
              conjunction_veto_negative_verdict lenient_verdict_criteria argmax_without_location_error_bar
              nonevidence_scored_as_verdict selected_on_outcome_subset incommensurable_comparison
              relative_statistic_for_absolute_claim verdict_head_from_wrong_arms discriminating_flag_conflates_causes
              dead_arm_unreachable_bar fit_exponent_theorem_fixes shape_parameter_as_level_proxy
              dead_arm_scored_as_verdict""",
    "F16": """case_sensitive_label_matcher stale_memoization_across_global_state silent_unresolved_read_passes
              substring_key_match_conflates_fields silent_key_miss_drops_stratum truthiness_skips_zero
              reads_superseded_field division_by_zero_falls_through_to_pass bare_substring_match_on_short_stem
              fallback_emits_value_instead_of_unreadable gate_not_fail_closed fail_open_dict_get_default""",
    "F17": """literal_home_path_unexpanded pipe_masks_exit_status pgrep_self_match memory_exhaustion_unbounded_resident
              leading_dash_pattern_parsed_as_flag wrong_cli_flag_in_launcher hardcoded_absolute_paths
              wait_on_artifact_not_pid gitignore_pattern_anchoring partial_run_rewrites_full_output
              use_before_definition git_history_simplification provenance_hook_ignores_newer_run
              tree_walker_descends_nested_worktrees retry_misses_error_class jsonl_blank_line_parse_crash
              entry_point_branch_ignores_mode""",
    "F18": """audit_detector_syntax_blind_spot checker_counts_own_text presence_check_not_value_check inert_witness_arm
              hardcoded_outcome_string invariant_transform_vacuous_null identity_check_tolerance_below_storage_rounding
              registry_bypass_axis_never_runs inert_falsifier_varies_ignored_quantity permanently_red_checker
              guard_specificity_untested orphaned_guard_never_invoked guard_checks_wrong_quantity
              checker_does_not_pin_owned_headline vacuous_redpath_zero_cases audit_scope_misses_helper_layer
              closure_builder_incomplete get_source_segment_drops_decorators checker_samples_single_record
              noop_mutation_reported_applied checker_prints_failure_text_on_pass one_sided_redpath
              independent_check_reuses_same_code refusal_path_untested syntactic_detector_for_semantic_defect
              validation_left_in_uncommitted_driver self_contamination_grep_counts_instrument
              guard_module_without_call_sites printed_verdict_unpinned reused_witness_scale_mismatch
              verifier_expectation_wrong_no_positive_control witness_cannot_fire reference_shares_flaw""",
    "F19": """transcribed_published_formula_sign_error corrupt_reference_constant thinning_proposal_count_fudge
              sign_error_normal_cdf_via_erfc hecke_eigenvalue_normalisation_convention unnormalised_closed_form_pdf_mle
              synthetic_spectrum_zero_start fibonacci_off_by_one_indexing swapped_reference_constants
              newton_identity_missing_terms parity_label_convention_swap beta_hermite_diag_variance
              jitter_clip_pileup_window_edge""",
    "F20": """unpinned_glob_input_set_drift server_side_filter_assumed incomplete_upstream_dataset
              zero_catalogue_missing_zeros wrong_checkpoint_lineage_assumed pari_lfunzeros_misses_close_pairs
              inputs_not_verified_against_seal unpinned_cross_repo_input""",
    "F21": """unintersected_comparison_domains algebraic_grid_offset_exceptional_set universal_family_counted_as_ratio_dependent
              index_blind_coincidence_criterion float_inversion_to_recover_integer fixed_point_scale_iteration_collapse
              default_config_leakage fp16_grad_underflow_loss_scale wrong_estimator_for_substrate_type
              wrong_recursion_operator wrong_convergent_ladder_targets marginal_instead_of_conditional_distribution
              a_tail_vs_lambda_tail symmetric_offset_double_count independent_combs_model_misses_cross_partials
              cross_partial_attributed_to_both_operators""",
    "F22": "",   # no classifier row (A9): sites come from sweep/anchoring/f22_search.py, not from family_map.tsv
}


def code_bearing(r):
    return r["kind"] == "CODE_DEFECT" or (r["kind"] == "CLAIM_RETRACTION" and r.get("code_signature"))


def main():
    name_to_fam, errors = {}, []
    for fam, names in MAP.items():
        if fam not in FAMILIES:
            errors.append(f"unknown family {fam}")
        for n in names.split():
            if n in name_to_fam:
                errors.append(f"{n} mapped twice ({name_to_fam[n]}, {fam})")
            name_to_fam[n] = fam
    rows = [json.loads(line) for line in open(HERE / "classified.jsonl")]
    used = {r["pattern"] for r in rows if code_bearing(r)}
    for n in sorted(used - name_to_fam.keys()):
        errors.append(f"unmapped code-bearing pattern: {n}")
    unused = sorted(n for n in name_to_fam.keys() - used
                    if n not in {r["pattern"] for r in rows})  # names no row carries at all
    for n in unused:
        errors.append(f"mapped name carried by no row: {n}")
    if errors:
        print("REFUSED:", *errors, sep="\n  ")
        sys.exit(1)
    counts = collections.Counter()
    with open(HERE / "family_map.tsv", "w") as f:
        f.write("hash\tdate\tkind\tpattern\tfamily\ttier\n")
        for r in rows:
            if not code_bearing(r):
                continue
            fam = name_to_fam[r["pattern"]]
            counts[fam] += 1
            f.write(f"{r['hash']}\t{r['date']}\t{r['kind']}\t{r['pattern']}\t{fam}\t{FAMILIES[fam][0]}\n")
    for fam in sorted(FAMILIES):
        print(f"{fam} tier {FAMILIES[fam][0]}  rows {counts[fam]:3d}  {FAMILIES[fam][1][:70]}")
    print("code-bearing rows:", sum(counts.values()))


if __name__ == "__main__":
    main()

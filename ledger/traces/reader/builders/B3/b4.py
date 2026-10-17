R = "READER"
NNS = [["unfolding", "phase22a/ars_classify.py:unfold_unit_mean", "GLOBAL mean spacing, stride decimation to cap 1500", R],
       ["function", "phase22a/ars_classify.py:classify", "", R],
       ["function", "arithmetic_toolkit.py:joint_q_profile", "q_max=30; passage t*a/q - 1 then sp/sp.mean(), pooled per q", R],
       ["function", "arithmetic_toolkit.py:_classify", "ks_u = sup|F_emp - nns_cdf_gue|", R],
       ["function", "arithmetic_toolkit.py:pair_correlation_full", "repulsion_integral -> rep_int_q", R],
       ["function", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "quadrant labels (cuts 0.10/0.55)", R]]
RF = [["function", "arithmetic_toolkit.py:padic_amplitude_v4", "", R],
      ["function", "arithmetic_toolkit.py:ramanujan_fourier", "normalize=False: indicator on floor(t - t.min()) bins", R]]
POP = ["function", "phase22a/population_events.py:extract_events", "population events, timestamps in seconds", R]


def F(flag, ev, eff):
    return [flag, ev, R, eff]


C = []
C.append(dict(
    id="PHASE28_H2_NOT_LOCAL", trace_status="TRACED",
    verdict_statistic=("Per spatial bin, frac_TR = fraction of anchored local clusters whose classify() primary quadrant == "
                       "'TR', vs rate-matched surrogate frac_TR; aggregate_verdict labels SPATIAL-SCALE-DEPENDENT (Allen "
                       "Neuropixels, natural_movie_one blocks, k_thresh 5, q_max 30). pvc-11 leg: phase27 analysis3 "
                       "CONTRA-OHIORHENUAN on 600-um local clusters of H2 units."),
    deps=[["script", "phase28/analysis1_spatial_scale_neuropixels.py", "Allen spatial bins", R],
          ["function", "phase28/analysis1_spatial_scale_neuropixels.py:per_unit_binned_spikes", "natural_movie_one stimulus blocks", R],
          ["function", "phase28/analysis1_spatial_scale_neuropixels.py:cluster_events", "", R],
          ["function", "phase28/analysis1_spatial_scale_neuropixels.py:rate_matched_surrogate", "", R],
          ["function", "phase28/analysis1_spatial_scale_neuropixels.py:aggregate_verdict", "frac_TR by bin", R],
          ["script", "phase27/analysis3_spatial_scale.py", "pvc-11 Utah leg", R],
          ["function", "phase27/analysis3_spatial_scale.py:aggregate_verdict", "", R],
          ["function", "phase27/analysis3_spatial_scale.py:extract_cluster_events", "", R]] + NNS,
    flags=[F("joint_q_profile", "phase22a/ars_classify.py:104", "the per-cluster label is classify()'s modal quadrant over collapsed q-bands"),
           F("calibrator", "arithmetic_toolkit.py:828", "'TR-structured' = rep_int between the Phase 15 cuts 0.10 and 0.55"),
           F("global_mean_nonstationary", "phase22a/ars_classify.py:48", "cluster events over natural-movie blocks (stimulus-driven rate) unfolded by one global mean"),
           F("spacing_only", "arithmetic_toolkit.py:829", "the TR quadrant is a cut on rep_int from the pooled NNS spacings (no RF spike)")],
    note="The 'TR fraction' is quadrant-label based; per-bin numbers not re-read here."))

C.append(dict(
    id="PHASE25_GLM_FIT_CEILING", trace_status="TRACED",
    verdict_statistic=("FIT-CEILING = no cell of the 24-cell grid (n_lags x bin_ms x variant) has configuration_verdict == "
                       "'FIT-PROPER' (fit_quality.py:161); summarize_grid.aggregate_verdict returns FIT-CEILING. "
                       "History-kernel max is from glm_fit.fit_one_unit diagnostics."),
    deps=[["script", "phase25/run_phase25.py", "grid driver", R],
          ["function", "phase25/run_phase25.py:fit_cell", "", R],
          ["function", "phase25/run_phase25.py:verify_fit_quality", "", R],
          ["function", "phase25/glm_fit.py:fit_one_unit", "", R],
          ["function", "phase25/fit_quality.py:per_unit_pass", "", R],
          ["function", "phase25/fit_quality.py:configuration_verdict", "FIT-PROPER criterion", R],
          ["function", "phase25/summarize_grid.py:aggregate_verdict", "FIT-CEILING when zero FIT-PROPER", R],
          ["script", "phase25/multiframe_sta.py", "stim-mis-routing diagnostic", R]],
    flags=[], note="The verdict rests on GLM fit quality, not on an ARS statistic; survival never ran because no cell was FIT-PROPER."))

C.append(dict(
    id="BAND_INVARIANCE_7TER10", trace_status="NOT_APPLICABLE",
    verdict_statistic=("none (architecture theorem). The invariance is visible in code: joint_q_profile's per-(a,q) "
                       "passage spacings are divided by their own mean (arithmetic_toolkit.py:774), cancelling f_pll; "
                       "v4 acceptance is run_padic_v4.py (ratio > 1.5 on Poisson + period-7 injection)."),
    deps=[["function", "arithmetic_toolkit.py:joint_q_profile", "sp / sp.mean() per band", R],
          ["function", "arithmetic_toolkit.py:padic_profile", "pre-v4 profile engine", R],
          ["function", "arithmetic_toolkit.py:padic_per_band", "", R],
          ["function", "arithmetic_toolkit.py:_analytical_passage", "", R],
          ["script", "run_padic_v3.py", "v3 acceptance (failed)", R],
          ["script", "run_padic_v4.py", "v4 acceptance", R]],
    flags=[], note="Statement about the engine, not a data finding; it is the band-collapse property itself."))

C.append(dict(
    id="TWO_ENGINE_ARCH", trace_status="PARTIAL",
    verdict_statistic=("Code fact: in joint_q_profile each band's spacings are sp/sp.mean() of sort(t*a/q - 1), so every q "
                       "band carries the same normalised spacing set up to the first ~q/a events (arithmetic_toolkit.py:769-774); "
                       "ks_gue_q and rep_int_q are therefore q-flat. Per-q variation enters only via the RF amplitudes "
                       "(arithmetic_toolkit.py:746). The quoted std ~1e-5 is not produced by a committed script found here."),
    deps=[["function", "arithmetic_toolkit.py:joint_q_profile", "", R],
          ["function", "arithmetic_toolkit.py:ramanujan_fourier", "per-q |a_q|", R],
          ["script", "phase31b/sensitivity.py", "Phase 31b finite-difference sensitivities built on the Phase 31a split", R],
          ["function", "pll_bank.py:farey_rationals", "the only pll_bank import on the deployed path", R],
          ["data", "RESULTS.md", "section 7.ter.39 Phase 31a: 'ks_gue_q std across q ~ 5e-5 on Poisson, 0 on periodic'", R]],
    flags=[F("joint_q_profile", "arithmetic_toolkit.py:774", "the claim is the band collapse: q-indexed NNS columns are one number")],
    note=("Phase 31a's empirical check (Poisson N=5000, periodic q=7) has no committed generator at the pin as far as "
          "found; the prose figure (~1e-5) and RESULTS.md (~5e-5) differ. pll_bank.py:farey_rationals verified at pll_bank.py:374.")))

C.append(dict(
    id="RATE_STRATIFIED_DISCIPLINE", trace_status="TRACED",
    verdict_statistic=("Per finding: within-recording (pvc-11) / within-session (Allen) unit rate tertiles; Spearman of the "
                       "finding's pair (OSI~ks_gue_med, DSI~ks_gue_med, F1/F0~rep_med) per tertile vs unstratified; "
                       "SURVIVES_STRATIFIED / PARTIAL_SURVIVAL / MATERIAL_SHIFT (h1_f1f0_rate_stratified.py:208-212) and "
                       "SUBSTRATE_SYSTEMATIC_SURVIVES_STRATIFIED / PARTIAL_SURVIVAL (allen_f1f0_rate_stratified.py:165-169, "
                       "sign-consistent in >= 70% of sessions and magnitude range < 0.3)."),
    deps=[["script", "phase31b/h1_f1f0_rate_stratified.py", "pvc-11; writes H1_F1F0_rate_stratified_verdict.json", R],
          ["function", "phase31b/h1_f1f0_rate_stratified.py:stratified_correlations", "", R],
          ["script", "phase31b/allen_f1f0_rate_stratified.py", "Allen", R],
          ["function", "phase31b/allen_f1f0_rate_stratified.py:signs_consistent", "", R],
          ["function", "phase31b/allen_f1f0_rate_stratified.py:magnitude_range", "", R],
          ["data", "data/phase22a_results/h1_classifications.parquet", "pvc-11 per-unit ks_gue_med, rep_med", R],
          ["data", "data/phase24_results/per_session_h1_ars.parquet", "Allen per-unit rep_med", R],
          ["script", "phase22a/h1_per_unit_ars.py", "", R],
          ["function", "phase22a/loader.py:Recording.concatenated_spikes", "pvc-11: all conditions stitched, gap 0", R],
          ["function", "phase24/loader.py:AllenRecording.concatenated_spikes_drifting", "Allen: all directions stitched", R]] + NNS,
    flags=[F("joint_q_profile", "phase22a/ars_classify.py:104", "the stratified statistics are classify() outputs (band collapse)"),
           F("global_mean_nonstationary", "phase22a/ars_classify.py:48", "units' trains concatenate stimulus conditions and are unfolded by one global mean; stratifying by mean rate does not remove within-train rate changes"),
           F("spacing_only", "arithmetic_toolkit.py:112", "ks_gue_med (H1/DSI) and rep_med (F1/F0, from a cumsum of the pooled spacings) are spacing-marginal functionals")],
    note="Kind is method but the four grades are code verdicts; traced to the two stratification scripts."))

C.append(dict(
    id="PERWINDOW_DISCIPLINE", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (scope commitment); supporting cases: H2 WINDOW_MIXTURE on monkey2_gratings_movie and the p=7 per-window/full-recording split",
    deps=[["script", "phase31b/h2_per_window_surrogate.py", "Phase 31f H2 per-window", R],
          ["script", "phase31b/pvc11_per_window_padic_all.py", "", R],
          ["script", "phase31b/allen_per_window_padic.py", "", R],
          ["data", "data/phase31b_results/SURROGATE_SCALE_AUDIT.md", "per-finding scope audit", R]],
    flags=[], note="Discipline statement; the supporting results are traced elsewhere (P7 claims)."))

C.append(dict(
    id="QMAX200_REQUIRED", trace_status="TRACED",
    verdict_statistic=("Surrogate above-threshold fraction: padic v4 recomputed from CACHED joint_q_profile rf_amp_per_q "
                       "(q_max=30) on pvc-11 rate-matched surrogate parquets, above_threshold = max normalised_per_q > 1.5; "
                       "95.6% (padic_v4_sweep.py:202-205). The 1.5x threshold itself was validated by run_padic_v4.py at "
                       "q_max=200 on synthetic Poisson + period-7 injection."),
    deps=[["script", "phase31b/padic_v4_sweep.py", "writes padic_v4_pvc11_surrogates.parquet, padic_v4_summary.json", R],
          ["function", "phase31b/padic_v4_sweep.py:padic_v4_from_amps", "", R],
          ["function", "phase31b/padic_v4_sweep.py:sweep_parquet", "reads rf_amp_per_q", R],
          ["script", "phase31b/padic_v4_real_vs_surrogate.py", "matched z alternative", R],
          ["script", "run_padic_v4.py", "q_max=200 acceptance (section 7.ter.13)", R],
          ["function", "arithmetic_toolkit.py:joint_q_profile", "source of cached rf_amp_per_q (RF on unit-mean-unfolded times)", R]] + RF,
    flags=[F("joint_q_profile", "phase31b/padic_v4_sweep.py:122", "the q_max=30 RF amplitudes are joint_q_profile's, computed on classify's unit-mean-unfolded times")],
    note=("The q_max=30 arm is RF on unit-mean time (via classify), while the q_max=200 deployments call padic_amplitude_v4 "
          "on physical-time population events; the two arms differ in time base as well as q_max.")))

C.append(dict(
    id="CAPABILITY_APPLICATION_GAP", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (capability-envelope statement; lists extractor artifacts in sections 7.ter.19 and 7.ter.6)",
    deps=[], flags=[], note="Discipline statement."))

C.append(dict(
    id="DATASET_SELECTION_7TER19", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (dataset-compatibility gate: spike-sorted single units vs continuous-trace aggregate requiring find_peaks)",
    deps=[], flags=[], note="Discipline statement."))

C.append(dict(
    id="CROSSDOMAIN_PULSAR_33A", trace_status="PARTIAL",
    verdict_statistic=("Direct statistics on unit-mean-normalised TOA spacings (CV, mass<0.3, median spacing, KS to GUE/"
                       "Poisson) and their z vs 10 uniform rate-matched surrogates, Mode A raw TOAs / Mode B epoch-collapsed "
                       "(eps 3600 s). STRUCTURAL_MISMATCH and 'apparatus structure' are prose readings; no code emits them."),
    deps=[["script", "phase33a/pilot_direct_stats.py", "", R],
          ["function", "phase33a/pilot_direct_stats.py:normalize_unit_mean", "iei / iei.mean() over the whole TOA set", R],
          ["function", "phase33a/pilot_direct_stats.py:stats_for", "", R],
          ["function", "phase33a/pilot_direct_stats.py:ks_distance", "", R],
          ["function", "phase33a/pilot_direct_stats.py:rep_int", "", R],
          ["function", "phase33a/pilot_direct_stats.py:epoch_collapse", "Mode B", R],
          ["function", "phase33a/pilot_direct_stats.py:run_one", "", R],
          ["script", "phase33a/pilot_ars_runs.py", "the full-engine pilot (joint_q_profile + padic v4) the claim says was not the basis", R]],
    flags=[F("global_mean_nonstationary", "phase33a/pilot_direct_stats.py:72", "TOA cadence is scheduling-driven (CV 9.7-14.7); one global mean over the span"),
           F("spacing_only", "phase33a/pilot_direct_stats.py:81", "CV, mass<0.3 and KS are all spacing-marginal statistics")],
    note="Verdict label is a hand reading of the numbers; the 2026-06-01 re-audit noted in the input is not traced."))

C.append(dict(
    id="KSGUEMED_UNBIASED_PROXY", trace_status="TRACED",
    verdict_statistic=("OLS of I.5q (= classify ks_gue_med) on I.5 (= KS-to-GUE of the matched plain-unfold spacings), "
                       "unbiased iff slope 1 and intercept 0 at 5%: R1 pvc-11 n=1159 slope 1.001; R2 7 substrate medians "
                       "slope 0.991; R3 pooled n=1182 slope 0.999 (intercept p 0.03, unbiased_at_5pct False). Small-N floor "
                       "-> recommended_min_n 100."),
    deps=[["script", "cross_substrate/agreement_check.py", "writes cross_substrate/agreement_check.json", R],
          ["function", "cross_substrate/agreement_check.py:collect", "reads coordinates/*.jsonl axes I.5_ks_gue, I.5q_ks_gue_med", R],
          ["function", "cross_substrate/agreement_check.py:regress", "", R],
          ["script", "cross_substrate/harvest.py", "I.5q from banked ks_gue_med / agg_ks_med", R],
          ["script", "cross_substrate/phase2b_recompute.py", "I.5: unfold_unit_mean(concatenated_spikes) -> axes", R],
          ["function", "cross_substrate/axes.py:I5_ks_gue", "", R]] + NNS,
    flags=[F("joint_q_profile", "phase22a/ars_classify.py:104", "I.5q is the band-collapsed median of one KS"),
           F("global_mean_nonstationary", "cross_substrate/phase2b_recompute.py:114", "both legs start from unfold_unit_mean of the same stitched pvc-11 trains"),
           F("spacing_only", "arithmetic_toolkit.py:112", "both legs are KS distances of a spacing marginal to the GUE surmise")],
    note=("Code fact relevant to reading the slope: the pvc-11 matched leg I.5 is unfold_unit_mean (same global mean, "
          "same stride decimation) of the same train, and under band collapse I.5q is a KS of that same spacing set, so "
          "slope ~1 is close to built in for R1/R3 (pvc-11 dominates). Prose drops R3's intercept failure. The matched-leg axis is cross_substrate/axes.py:I5_ks_gue (axes.py:113).")))

C.append(dict(
    id="ALLEN_PERCELL_COHERE_POP_FRAGMENT", trace_status="PARTIAL",
    verdict_statistic=("(a) per-cell: Spearman rho(OSI, I.5q) per area on drifting gratings (allen_depth_analysis.py:"
                       "h1_across_areas), I.5q = classify ks_gue_med per (cell, stimulus) train. (b) population: four "
                       "aggregates of one session (corr-matrix bulk eigenvalues, avalanche onsets, sync upcrossings, rate peaks) "
                       "fingerprinted with I.5q/I.5/W1/Brody/Sigma2 and compared to calibration anchors. No verdict label in code."),
    deps=[["script", "cross_substrate/allen_depth.py", "per (cell, stimulus) classify + unfold_unit_mean", R],
          ["script", "cross_substrate/allen_depth_analysis.py", "", R],
          ["function", "cross_substrate/allen_depth_analysis.py:h1_across_areas", "", R],
          ["function", "cross_substrate/allen_depth_analysis.py:cross_area", "", R],
          ["script", "cross_substrate/population_fingerprint.py", "", R],
          ["function", "cross_substrate/population_fingerprint.py:_corr_eig", "", R],
          ["function", "cross_substrate/population_fingerprint.py:_avalanche_onsets", "", R],
          ["function", "cross_substrate/population_fingerprint.py:_sync_events", "", R],
          ["function", "cross_substrate/population_fingerprint.py:_fp", "canonical_spacings fingerprint", R],
          ["unfolding", "cross_substrate/axes.py:canonical_spacings", "", R],
          ["script", "cross_substrate/allen_avalanche.py", "avalanche orthogonality", R]] + NNS,
    flags=[F("joint_q_profile", "cross_substrate/allen_depth.py:117", "I.5q per cell is classify()'s band-collapsed ks_gue_med"),
           F("global_mean_nonstationary", "phase22a/ars_classify.py:48", "per (cell, stimulus) train across presentations unfolded by one global mean; the file's own finding (e) is that I.5q moves with stimulus state"),
           F("spacing_only", "arithmetic_toolkit.py:112", "H1 per area rests on ks_gue of the spacing marginal")],
    note=("Three results in one row; 'aggregation, not biology, sets the class' and the avalanche orthogonality are "
          "readings with no code verdict. The 8,462-cell count is from PROGRESS_REPORT.md, not re-derived.")))

C.append(dict(
    id="FM_REPINT_SIGNAL_LEVEL_SCALAR", trace_status="TRACED",
    verdict_statistic=("std across well-powered q (1..30) of joint_q_profile rep_int_q on field_generator uniform_jitter "
                       "(sigma 0.05-0.20, n=1000, seed 0): ~1e-4 (printed by report())."),
    deps=[["script", "diagnose_phase17_sigma_saturation.py", "", R],
          ["function", "diagnose_phase17_sigma_saturation.py:report", "", R],
          ["function", "field_generator.py:generate", "uniform_jitter class", R],
          ["function", "arithmetic_toolkit.py:joint_q_profile", "", R],
          ["function", "arithmetic_toolkit.py:pair_correlation_full", "", R]],
    flags=[F("joint_q_profile", "diagnose_phase17_sigma_saturation.py:69", "the q-flatness measured IS the band collapse")],
    note="No artifact is written; the std is console output only."))

C.append(dict(
    id="FM_SIGMAHAT_GAP_POSITION", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (interpretive statement about what sigma-hat describes)",
    deps=[["script", "diagnose_phase17_sigma_saturation.py", "the sigma-hat saturation diagnostic behind it", R]],
    flags=[], note=""))

C.append(dict(
    id="FM_SAMPLE_SIZE_BY_CLASS", trace_status="TRACED",
    verdict_statistic=("CI coverage (truth inside recover_fn's CI) per class x n_events in {200,500,1000,2000,5000}, "
                       "N_SEEDS = 3 per cell (run_phase17_limits.py:33); Wigner beta via recover_wigner_beta = linear "
                       "interpolation of rep_med on hardcoded Phase 15 calibrator anchors."),
    deps=[["script", "run_phase17_limits.py", "writes data/phase17_recovery_limits.parquet", R],
          ["function", "field_generator.py:generate", "", R],
          ["calibrator", "field_generator.py:_gen_wigner_beta", "signal_gen.make_beta_ensemble_eigenvalues", R],
          ["function", "bulk_recovery.py:recover_wigner_beta", "rep_anchor 0.311/0.368/0.430 for beta 1/2/4 (Phase 15 medians)", R],
          ["function", "bulk_recovery.py:recover_poisson_rate", "", R],
          ["function", "bulk_recovery.py:recover_uniform_jitter_sigma", "", R],
          ["function", "bulk_recovery.py:recover_periodic_q", "", R],
          ["function", "arithmetic_toolkit.py:joint_q_profile", "", R]],
    flags=[F("joint_q_profile", "run_phase17_limits.py:63", "recovery reads rep_int_q medians over collapsed bands"),
           F("calibrator", "bulk_recovery.py:127", "beta-hat is read off Phase 15 calibrator anchors; the test signals come from signal_gen.make_beta_ensemble_eigenvalues (field_generator.py:37)")],
    note="With 3 seeds per cell, 'coverage >= 80%' can only be 0/33/67/100% per cell; the 80% figure needs pooling not visible in the script."))

C.append(dict(
    id="FM_INTEGER_SPACING_CONFOUND", trace_status="PARTIAL",
    verdict_statistic=("mass_lt_0_3_q from _classify on pooled normalised spacings; the claimed 'diagnosis flag in "
                       "joint_q_profile' is not present in joint_q_profile at the pin (its output columns have no integer-"
                       "spacing flag)."),
    deps=[["function", "arithmetic_toolkit.py:joint_q_profile", "returns mass_lt_0_3_q; no integer-support diagnostic", R],
          ["function", "arithmetic_toolkit.py:_classify", "mass03", R],
          ["script", "diagnose_phase17_sigma_saturation.py", "random-integer-support demonstration block", R]],
    flags=[F("joint_q_profile", "arithmetic_toolkit.py:815", "mass<0.3 is a per-band column of the collapsed bands"),
           F("spacing_only", "arithmetic_toolkit.py:815", "mass<0.3 is a spacing-marginal statistic")],
    note="Prose-vs-code: README says joint_q_profile reports the confound 'when detectable'; no such flag is emitted by joint_q_profile at fe91766."))

C.append(dict(
    id="FM_RATE_MATCHED_NOT_SUFFICIENT", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (failure-mode statement; evidence traced under RATEMATCH_DKS_RESIDUAL_LOWRATE and RATE_STRATIFIED_DISCIPLINE)",
    deps=[["script", "phase31b/analysis_rate_matched_stratification.py", "", R]],
    flags=[], note=""))

C.append(dict(
    id="FM_PERCELL_RATE_NONSTATIONARY", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (status statement: capability-uncertain territory for rate-evolving inputs)",
    deps=[["script", "grb_pipeline.py", "GRB lightcurves", R], ["script", "bgp_pipeline.py", "BGP cascades", R],
          ["script", "lightcurve_modulated_surrogate.py", "", R]],
    flags=[], note="No statistic stated; section 7.ter.36 evidence not traced."))

C.append(dict(
    id="FM_ONESIDED_THRESHOLD_FAR_SIDE", trace_status="TRACED",
    verdict_statistic=("deployed_cell: RIGID_GUE iff Sigma2(L) <= GUE ensemble mean + 2.5 sd, z = (Sigma2 - mean)/sd; a "
                       "perfect clock (positions arange(n)) has Sigma2 = 0 -> z = -5.09 -> RIGID_GUE (gate_measured.json); "
                       "the fix rigid_cell adds HYPER_RIGID below mean - 2.5 sd."),
    deps=[["script", "rigidgate/run_gate.py", "writes rigidgate/gate_measured.json", R],
          ["function", "rigidgate/proposed_rule.py:deployed_cell", "", R],
          ["function", "rigidgate/proposed_rule.py:rigid_cell", "", R],
          ["function", "rigidgate/gate_probe.py:sigma2", "", R],
          ["function", "rigidgate/gate_probe.py:bands", "finite-N GUE / Poisson bands", R],
          ["function", "cross_substrate/longrange_discriminator.py:_reference_ensembles", "", R],
          ["function", "cross_substrate/instrument_confound.py:gue_positions", "own DE beta=2 tridiagonal, semicircle unfold", R],
          ["script", "rigidgate/kag_gate.py", "HYPER_RIGID arm can fire", R],
          ["data", "rigidgate/gate_measured.json", "clock z -5.0917", R]],
    flags=[],
    note=("Statistic is the number variance Sigma2(L), not a nearest-neighbour spacing statistic; the GUE band is built "
          "from instrument_confound.gue_positions, not signal_gen, so no calibrator flag. run_gate.py and gate_probe.py "
          "hardcode ROOT=/home/combust/fmexplorer/criticality_tool and import from the LIVE tree, not the pin.")))

R = "READER"
# ARS NNS path via phase22a classify
NNS = [["unfolding", "phase22a/ars_classify.py:unfold_unit_mean", "GLOBAL mean spacing, stride decimation to cap 1500", R],
       ["function", "phase22a/ars_classify.py:classify", "", R],
       ["function", "arithmetic_toolkit.py:joint_q_profile", "q_max=30; passage t*a/q - 1 then sp/sp.mean() per (a,q), pooled per q", R],
       ["function", "arithmetic_toolkit.py:_classify", "ks_u = sup|F_emp - nns_cdf_gue|", R],
       ["function", "arithmetic_toolkit.py:pair_correlation_full", "repulsion_integral -> rep_int_q", R],
       ["function", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "quadrant labels (cuts 0.10/0.55); well = not underpowered", R]]
RF = [["function", "arithmetic_toolkit.py:padic_amplitude_v4", "per-prime sum of |a_q| over pure powers, normalised_per_q", R],
      ["function", "arithmetic_toolkit.py:ramanujan_fourier", "normalize=False: indicator on floor(t - t.min()) bins", R]]
POP = ["function", "phase22a/population_events.py:extract_events", "population events, timestamps in SECONDS", R]
F_JQ = ["joint_q_profile", "phase22a/ars_classify.py:104", R, None]
F_GM = ["global_mean_nonstationary", "phase22a/ars_classify.py:48", R, None]
F_RF = ["rf_physical_time", "arithmetic_toolkit.py:364", R, None]
F_SP = ["spacing_only", "arithmetic_toolkit.py:112", R, None]
F_CAL = ["calibrator", "arithmetic_toolkit.py:828", R, None]


def fl(t, effect):
    x = list(t); x[3] = effect; return x


C = []
C.append(dict(
    id="CROSS_ENGINE_INDEP_AXES", trace_status="TRACED",
    verdict_statistic=("assign_verdict on cross-session Spearman rho(f1f0_repmed_rho, p7_score): Allen n=6 sessions, "
                       "f1f0_repmed_rho = within-session Spearman(f1_f0_pref, rep_med) over units (drifting_pooled), "
                       "p7_score = mean per-window z(p=7) over 5 natural_movie_one windows (padic v4, q_max=200, rate-matched "
                       "uniform surrogate); INDEPENDENT_AXES if |rho| < 0.2. pvc-11: same with full-recording p=7 z, n=3."),
    deps=[["script", "phase32b/cross_engine_correlation.py", "writes data/phase32b_results/cross_engine_verdict.json", R],
          ["function", "phase32b/cross_engine_correlation.py:pvc11_per_recording_scores", "", R],
          ["function", "phase32b/cross_engine_correlation.py:allen_per_session_scores", "", R],
          ["function", "phase32b/cross_engine_correlation.py:assign_verdict", "|rho| thresholds 0.2 / 0.5", R],
          ["script", "phase24/run_per_session_h1.py", "writes data/phase24_results/per_session_h1_ars.parquet (Allen rep_med)", R],
          ["function", "phase24/loader.py:AllenRecording.concatenated_spikes_drifting", "all drifting-grating presentations stitched, gap_sec=0", R],
          ["function", "phase24/run_h1.py:_classify_one", "", R],
          ["function", "phase24/run_h1.py:f1_f0_at_preferred", "", R],
          ["script", "phase22a/h1_per_unit_ars.py", "pvc-11 per-unit rep_med (h1_classifications.parquet)", R]] + NNS + [
          ["script", "phase31b/allen_per_window_padic.py", "per-window padic on Allen population events", R],
          ["script", "phase31b/allen_per_window_sst_replication.py", "writes allen_per_window_padic_combined.parquet (6 sessions)", R],
          ["script", "phase31b/pvc11_all_qmax200.py", "pvc-11 full-recording p=7 z", R],
          ["script", "phase31b/monkey12_gratings_qmax200.py", "", R],
          POP] + RF + [
          ["data", "data/phase24_results/per_session_h1_ars.parquet", "", R],
          ["data", "data/phase31b_results/allen_per_window_padic_combined.parquet", "", R],
          ["data", "data/phase32b_results/cross_engine_verdict.json", "", R]],
    flags=[fl(F_JQ, "rep_med is the median over identical q-bands (band collapse) of rep_int"),
           fl(F_GM, "Allen spikes are all drifting-grating directions stitched (rate varies with orientation) and divided by one global mean ISI"),
           fl(F_RF, "p=7 score is RF on population-event times in seconds: 1-s bins, so q=7 is a 7-s period, not the 35 ms the prose maps it to")],
    note=("Cross-session Spearman at n=6 (Allen) and n=3 (pvc-11); verdict thresholds 0.2/0.5 are the brief's. "
          "The rep_med side and the p=7 side are different engines on different event sets (per-unit spikes vs population events).")))

C.append(dict(
    id="KURAMOTO_KAXIS_IEI", trace_status="TRACED",
    verdict_statistic=("Spearman across all (K, seed) aggregate cells: rho(order_param_mean, agg_ks_med) = +0.925, "
                       "rho(rate_std, agg_ks_med) = -0.503 (multiseed_mechanism_verdict.json q3); agg_ks_med = ks_gue_med of "
                       "classify() on the pooled aggregate spike train of all oscillators. Script's own verdict is "
                       "NARROWING_GENERALIZES_DELTA_KS_INCONSISTENT."),
    deps=[["script", "phase30/analysis1_K_sweep.py", "simulate + classify; writes data/phase30_results/analysis1_aggregate.parquet", R],
          ["function", "phase30/kuramoto.py:simulate", "", R],
          ["function", "phase30/kuramoto.py:aggregate_spikes", "concatenate all oscillators' spikes", R],
          ["function", "phase30/kuramoto.py:per_oscillator_rates", "rate_std", R],
          ["function", "phase30/analysis1_K_sweep.py:_classify_one", "", R]] + NNS + [
          ["script", "phase31b/multiseed_mechanism_check.py", "Q3 Spearman; writes multiseed_mechanism_verdict.json", R],
          ["data", "data/phase31b_results/multiseed_mechanism_verdict.json", "q3_rho_order_param_vs_agg_ks_med 0.9248, q3_rho_rate_std_vs_agg_ks_med -0.5035", R]],
    flags=[fl(F_JQ, "agg_ks_med is the median over identical q-bands of one KS distance"),
           fl(F_SP, "agg_ks_med is a KS distance of the global-mean-normalised spacing marginal to the GUE surmise")],
    note=("The 'mechanism' claim (order-parameter-driven aggregate-IEI structure) is a reading of two Spearman rhos; the "
          "script's verdict label is about rate narrowing and an inconsistent delta-ks across seeds. Simulation is "
          "post-transient stationary, so the global-mean flag is not set.")))

C.append(dict(
    id="RATEMATCH_DKS_RESIDUAL_LOWRATE", trace_status="TRACED",
    verdict_statistic=("CARRIED_BY_RATE_REGIME: per-oscillator delta_ks = ks_gue_med(real) - ks_gue_med(rate-matched Poisson "
                       "surrogate); in the band sigma_factor in {0.4, 0.6, 0.8} (5525 oscillator-cells), "
                       "band['delta_ks'].corr(band['rate']) = -0.847 -- a PEARSON correlation pooled across all (K, sigma, "
                       "seed) cells of the band; overall mean delta_ks 0.215."),
    deps=[["script", "phase30/analysis2_Ksigma_phase_space.py", "writes analysis2_per_oscillator_real/surrogate.parquet", R],
          ["function", "phase30/kuramoto.py:rate_matched_poisson_surrogate", "per-oscillator homogeneous Poisson at empirical rate", R],
          ["script", "phase31b/analysis_rate_matched_stratification.py", "writes RateMatch_stratification_verdict.json", R]] + NNS + [
          ["data", "data/phase31b_results/RateMatch_stratification_verdict.json", "modal_agreement_band.rho_dks_rate -0.8465", R]],
    flags=[fl(F_JQ, "per-oscillator ks_gue_med through classify"),
           fl(F_SP, "delta of two NNS-marginal KS distances")],
    note=("Prose-vs-code: 'within each (K, sigma) cell' -- the -0.847 is pooled across cells in the band "
          "(analysis_rate_matched_stratification.py:106), and pandas .corr is Pearson, not Spearman. Per-cell "
          "correlations are in RateMatch_correlation_summary.parquet (rho_dks_rate per cell, also Pearson).")))

C.append(dict(
    id="P7_MONKEY1_SPONT_COHERENCE", trace_status="TRACED",
    verdict_statistic=("PER_WINDOW_STATIONARY_P7 = >= 4/5 windows with z(p=7) > 2, z = (normalised_per_q(p=7) real - "
                       "surrogate mean)/surrogate sd over 5 uniform rate-matched surrogates per window, padic v4 at q_max=200 "
                       "on H2-unit population events. monkey1_spontaneous: 4/5, mean z 3.25, with 5 windows of 247 s; at 10 "
                       "windows of 123 s it is PER_WINDOW_MIXTURE (6/10)."),
    deps=[["script", "phase31b/p7_per_window_stationarity.py", "writes p7_per_window_stationarity_verdict.json", R],
          ["function", "phase31b/p7_per_window_stationarity.py:analyze_window", "", R],
          ["script", "phase31b/monkey1_spont_10window_p7.py", "5/10/20-window granularity; writes monkey1_spont_10window_p7.json", R],
          ["script", "phase31b/pvc11_per_window_padic_all.py", "all recordings x all primes per window", R],
          ["script", "phase31b/pvc11_all_qmax200.py", "full-recording z per prime", R],
          ["function", "phase22a/population_events.py:build_unit_matrix", "", R], POP] + RF + [
          ["data", "data/phase31b_results/p7_per_window_stationarity_verdict.json", "", R],
          ["data", "data/phase31b_results/pvc11_all_qmax200_per_prime.parquet", "monkey1_spontaneous z_p7 = +1.91", R]],
    flags=[fl(F_RF, "padic v4 on event times in seconds: 1-s bins, so p=7 multiples are 7-s, 49-s periods")],
    note=("Prose-vs-artifact: (1) 'full-recording z = +9.77 also satisfied' -- pvc11_all_qmax200_per_prime.parquet gives "
          "monkey1_spontaneous z_p7 = +1.91; +9.77 is monkey1_gratings (the conflation the input notes suspected). "
          "(2) 'window lengths 60-120 s' -- the STATIONARY verdict is at 5 x 247 s; at 10 x 123 s the code returns "
          "MIXTURE.")))

C.append(dict(
    id="PHASE30_KURAMOTO_NO_MECHANISM", trace_status="TRACED",
    verdict_statistic=("(1) INSENSITIVE: aggregate classify() primary (modal quadrant over q-bands) across the K sweep "
                       "(analysis1_K_sweep.py:353). (2) RATE_REGIME_CONFOUNDED (analysis2_Ksigma_phase_space.py:314). (3) "
                       "NO_MECHANISTIC_MATCH (analysis3_realdata_mapping.py:270): each real-data row matched to the Kuramoto "
                       "(K, sigma) map by equal agg_modal quadrant then Euclidean distance in (ks_gue_med, rep_med), clean if "
                       "<= 0.10; n_no_match 156 of 160 non-underpowered (191 total, 31 underpowered), n_clean 1."),
    deps=[["script", "phase30/analysis1_K_sweep.py", "", R],
          ["script", "phase30/analysis2_Ksigma_phase_space.py", "writes analysis2_summary_by_cell.parquet (the map)", R],
          ["script", "phase30/analysis2_rate_matched.py", "", R],
          ["script", "phase30/analysis3_realdata_mapping.py", "writes data/phase30_results/analysis3_verdict.json", R],
          ["function", "phase30/analysis3_realdata_mapping.py:locate_on_map", "DIST_CLEAN 0.10, DIST_AMBIG_FACTOR 1.5", R],
          ["function", "phase30/analysis3_realdata_mapping.py:load_pvc11", "h2_population_classifications.parquet", R],
          ["function", "phase30/analysis3_realdata_mapping.py:load_allen", "per_session_h2_population.parquet", R],
          ["function", "phase30/analysis3_realdata_mapping.py:load_phase27_local_clusters", "", R],
          ["script", "phase22a/h2_population.py", "real-data pvc-11 H2 population classify", R],
          ["function", "phase22a/h2_population.py:_classify_recording", "", R],
          ["function", "phase30/kuramoto.py:aggregate_spikes", "", R], POP] + NNS + [
          ["script", "phase36/kuramoto_snapshot_repulsion.py", "correction box (a)", R],
          ["script", "phase36/magnitude_vs_R.py", "correction box", R],
          ["script", "phase36/falsification_calibrator.py", "correction box", R],
          ["data", "data/phase30_results/analysis3_verdict.json", "n_no_match 156, n_underpowered 31, n_clean 1", R]],
    flags=[fl(F_JQ, "both the Kuramoto map and the real-data rows are classify() outputs"),
           fl(F_CAL, "the modal-match gate compares quadrant labels set by the 0.10/0.55 rep_int cuts"),
           fl(F_GM, "real-data side: pvc-11 movie/gratings population events (stimulus-driven rate) unfolded by one global mean"),
           fl(F_SP, "match coordinates are ks_gue_med and rep_med, both from the pooled NNS spacings (rep_int from a synthetic cumsum of those spacings)")],
    note=("Unitised as one row; the Phase-36 correction boxes are listed as deps but their sub-results are not traced "
          "separately. 156/160 = n_no_match / (n_total - n_underpowered).")))

C.append(dict(
    id="KURAMOTO_PERWINDOW_PADIC_NULL", trace_status="TRACED",
    verdict_statistic=("Per-window padic v4 above-threshold rate (normalised_per_q(p) > 1.5) and z vs uniform rate-matched "
                       "surrogate at q_max=200 on the Kuramoto aggregate spike train, 5 windows per K cell "
                       "(kuramoto_per_window_padic_verdict.json). The q_max=30 +13.4 pp is from padic v4 on cached "
                       "rf_amp_per_q (padic_v4_sweep.py, padic_v4_kuramoto_a1.parquet)."),
    deps=[["script", "phase31b/kuramoto_per_window_padic.py", "writes kuramoto_per_window_padic.parquet / _verdict.json", R],
          ["function", "phase30/kuramoto.py:simulate", "", R],
          ["function", "phase30/kuramoto.py:aggregate_spikes", "", R]] + RF + [
          ["script", "phase31b/padic_v4_sweep.py", "q_max=30 arm on cached joint_q_profile RF amplitudes", R],
          ["function", "phase31b/padic_v4_sweep.py:padic_v4_from_amps", "", R],
          ["threshold", "phase31b/kuramoto_per_window_padic.py", "1.5x absolute threshold (section 7.ter.13)", R]],
    flags=[fl(F_RF, "Kuramoto spike times are in seconds; padic v4 bins floor(t - t.min()), 1-s bins")],
    note=("'fails to match on both engines' composes this null with the Phase 30 NNS legs (traced under "
          "PHASE30_KURAMOTO_NO_MECHANISM). Line of the padic call: phase31b/kuramoto_per_window_padic.py:81.")))

import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import mk
CLAIMS, C = mk()

_P32A_DEPS = [
   ("script", "phase32a/extract_natural_movie_comparison.py:main", "reads the two Phase 31b per-window parquets; filters pvc-11 natural-movie / gratings-movie recordings and Allen natural_movie_one; mean z and frac z>2 per prime; writes data/phase32a_results/natural_movie_per_window_padic_{comparison.parquet,verdict.json}"),
   ("function", "phase32a/extract_natural_movie_comparison.py:stationarity_verdict", "PER_WINDOW_* label from the count of windows with z>2"),
   ("script", "phase31b/pvc11_per_window_padic_all.py:main", "pvc-11: population events, 5 equal-duration windows, padic_amplitude_v4 q_max=200 per window, z vs 5 uniform-in-window surrogates; writes data/phase31b_results/pvc11_per_window_padic_all.parquet"),
   ("function", "phase22a/population_events.py:build_unit_matrix", "pvc-11 binned unit matrix"),
   ("function", "phase22a/population_events.py:extract_events", "pvc-11 synchronous population events (k-threshold), times in seconds"),
   ("script", "phase31b/allen_per_window_padic.py:main", "Allen 3 sessions x 3 conditions x 5 windows; same p-adic v4 + surrogate z"),
   ("script", "phase31b/allen_per_window_sst_replication.py:main", "3 more Allen sessions; writes data/phase31b_results/allen_per_window_padic_combined.parquet (6 sessions)"),
   ("function", "phase24/run_per_session_h2.py:extract_events", "Allen population events"),
   ("function", "arithmetic_toolkit.py:padic_amplitude_v4", "per-prime normalised_per_q from ramanujan_fourier(normalize=False) amplitudes"),
   ("function", "arithmetic_toolkit.py:ramanujan_fourier", "indicator mode: f(n) = #{k: floor(t_k - t_min) == n}"),
   ("data", "data/phase31b_results/pvc11_per_window_padic_all.parquet", ""),
   ("data", "data/phase31b_results/allen_per_window_padic_combined.parquet", ""),
   ("data", "data/phase32a_results/natural_movie_per_window_padic_verdict.json", "")]
_RF_FLAG = ("rf_physical_time", "phase31b/pvc11_per_window_padic_all.py:108",
            "padic_amplitude_v4 runs on window event times in seconds (win_events = events - t0), so the RF indicator bins are 1 s wide and q indexes periods in seconds; same at phase31b/allen_per_window_padic.py:77. The per-prime z is therefore a 1-s-grid period statistic, compared against a uniform-in-window surrogate")

C("P32A_STIMULUS_CONTENT_RULED_OUT", "TRACED",
  "pvc-11 natural-movie (monkey1/2_natural_movie) per-window z(p=7) = (real normalised_per_q - mean_sur)/std_sur over 5 uniform-in-window Poisson surrogates, from padic_amplitude_v4 at q_max=200 on population-event times in 5 equal-duration windows; summarised as mean z (-0.253) and count of windows with z>2 (0/10), against the same on Allen natural_movie_one (+3.49, 19/30). Verdict assigned by present = mean_z > 1.5 and frac_z>2 >= 0.4 per substrate.",
  list(_P32A_DEPS) + [("threshold", "phase32a/extract_natural_movie_comparison.py:main", "assign_verdict (nested): present iff mean_z > 1.5 and frac_gt2 >= 0.4")],
  [_RF_FLAG],
  "assign_verdict is a nested function inside main (phase32a/extract_natural_movie_comparison.py:153), so it is referenced through main. The surrogate is uniform on [0, win_dur) with matched count, i.e. it destroys within-window rate modulation as well as any arithmetic structure; the z reads 'p=7 beyond a flat-rate window'. The legacy note that p=7 is withdrawn elsewhere is not checked here.")

C("P32A_P2_SUBSTRATE_SHARED", "TRACED",
  "Per-window z(p=2) from the same Phase 31b p-adic v4 per-window pipeline as P32A_STIMULUS_CONTENT_RULED_OUT: pvc-11 natural-movie mean z +2.53, pvc-11 monkey2_gratings_movie mean z +5.15 (PER_WINDOW_STATIONARY from stationarity_verdict: >= 4 windows with z>2), Allen natural_movie_one +7.92.",
  list(_P32A_DEPS),
  [_RF_FLAG],
  "'p=2 substrate-shared vs p=7 substrate-systematic' is a prose contrast of the per-prime means; no code computes a shared/systematic label.")

C("P32B_SESSION_INDEPENDENT_AXES", "TRACED",
  "Spearman rho across the 6 Allen sessions between (a) per-session Spearman(f1_f0_pref, rep_med) over drifting-grating units and (b) per-session mean per-window z(p=7) on natural_movie_one: rho = -0.086. INDEPENDENT_AXES requires |rho| < 0.2 in BOTH substrates (pvc-11 per-recording rho(F1/F0_rho, p7_z) also).",
  [("script", "phase32b/cross_engine_correlation.py:main", "writes data/phase32b_results/{pvc11_per_recording,allen_per_session}_scores.parquet and the verdict"),
   ("function", "phase32b/cross_engine_correlation.py:allen_per_session_scores", "per-session F1/F0<->rep_med Spearman and per-window p7 mean z"),
   ("function", "phase32b/cross_engine_correlation.py:pvc11_per_recording_scores", "pvc-11 side of the verdict"),
   ("threshold", "phase32b/cross_engine_correlation.py:assign_verdict", "|rho| < 0.2 both -> INDEPENDENT_AXES; > 0.5 both -> SHARED_AXIS"),
   ("script", "phase24/run_per_session_h1.py:process_session", "per-unit rep_med on concatenated drifting-grating spikes -> data/phase24_results/per_session_h1_ars.parquet"),
   ("function", "phase24/loader.py:AllenRecording.concatenated_spikes_drifting", "drifting-grating trials concatenated per unit"),
   ("function", "phase24/run_h1.py:_classify_one", "ars_classify.classify per unit"),
   ("function", "phase22a/ars_classify.py:classify", "unfold_unit_mean -> joint_q_profile -> rep_med"),
   ("unfolding", "phase22a/ars_classify.py:unfold_unit_mean", "one global mean ISI per unit, stride cap 1500"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", "rep_int_q per band"),
   ("function", "phase24/run_h1.py:f1_f0_at_preferred", "F1/F0 at preferred direction"),
   ("script", "phase31b/allen_per_window_sst_replication.py:main", "p=7 per-window side (combined parquet)"),
   ("function", "arithmetic_toolkit.py:padic_amplitude_v4", "per-window p=7"),
   ("data", "data/phase24_results/per_session_h1_ars.parquet", ""),
   ("data", "data/phase24_results/per_session_h1_functional.parquet", ""),
   ("data", "data/phase31b_results/allen_per_window_padic_combined.parquet", "")],
  [("joint_q_profile", "phase24/run_h1.py:60", "rep_med per unit is ars_classify.classify -> joint_q_profile"),
   ("global_mean_nonstationary", "phase22a/ars_classify.py:48", "rep_med per unit is computed on concatenated drifting-grating spikes divided by one global mean ISI; grating responses are stimulus-rate-modulated"),
   ("rf_physical_time", "phase31b/allen_per_window_padic.py:77", "the p=7 side is padic_amplitude_v4 on window times in seconds")],
  "n = 6 sessions; the verdict also depends on the pvc-11 side (n = 9 recordings per the script's print). Reader agrees with the input note that the WITHDRAWN-PENDING-RERUN bracket attaches to the per-cell sentence, which is produced by a different script (phase32b/per_cell_decomposition.py).")

C("V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS", "PARTIAL",
  "Rests on three axes and their FA-independence: H1 = Spearman partial rho(ks_gue_med, OSI | rate) (see named H1 trace); F1/F0-rep_med and per-window p=7 = per-cell R^2 of each on Williamson FA loadings and on raw per-cell properties (Allen, n = 465), labelled ORTHOGONAL if R^2 < R2_ORTHOGONAL_CEIL, giving BOTH_ORTHOGONAL; plus the session-aggregate INDEPENDENT_AXES rho.",
  [("script", "phase32b/per_cell_decomposition.py:main", "per-cell regression; writes data/phase32b_results/per_cell_decomposition_verdict.json; BOTH_ORTHOGONAL"),
   ("function", "phase32b/per_cell_decomposition.py:per_cell_per_window_p7", "per-cell per-window padic v4 z(p=7) vs uniform surrogates"),
   ("function", "phase32b/per_cell_decomposition.py:fit_session_fa", "200 ms counts, sqrt(x+0.5), FactorAnalysis with CV-selected n_factors"),
   ("function", "phase32b/per_cell_decomposition.py:cv_fa_dim", "n_factors selection"),
   ("statistic", "phase32b/per_cell_decomposition.py:r2_with_bootstrap", "R^2 with bootstrap"),
   ("threshold", "phase32b/per_cell_decomposition.py:classify_r2", "ORTHOGONAL / PARTIAL / SUBSUMED cuts"),
   ("script", "phase32b/cross_engine_correlation.py:main", "session-aggregate INDEPENDENT_AXES"),
   ("script", "phase27/analysis2_ars_vs_fa.py", "Phase 27 FA protocol and the pvc-11 SUBSUMED(ks_gue_med)/ORTHOGONAL(rep_med) pattern (pointer only)"),
   ("function", "phase22a/ars_classify.py:classify", "rep_med / ks_gue_med per unit"),
   ("function", "arithmetic_toolkit.py:padic_amplitude_v4", "p=7")],
  [("joint_q_profile", "phase24/run_h1.py:60", "rep_med and ks_gue_med per unit come from ars_classify.classify -> joint_q_profile"),
   ("global_mean_nonstationary", "phase22a/ars_classify.py:48", "rep_med / ks_gue_med per unit on concatenated stimulus-driven spikes divided by one global mean ISI"),
   ("rf_physical_time", "phase32b/per_cell_decomposition.py:133", "per-cell per-window p=7 is padic_amplitude_v4 on spike times shifted to window start, in seconds")],
  "Framing claim over three separately produced axes. The per-cell decomposition it leans on is marked WITHDRAWN-PENDING-RERUN at EPISTEMIC_STATE.md:1648 (surrogate leak); this framing sentence itself is not marked. R2 threshold constants not read; H1 path is the named-claims trace, not re-traced. phase27/analysis2_ars_vs_fa.py listed by path only.")

C("NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN", "PARTIAL",
  "Per (detector, energy band) cell of GRB 230307A: fraction of 100 ms sub-windows whose modal joint_quadrant_diagnostic label is TR, real vs 5 lightcurve-modulated Poisson surrogates preserving the cell's per-bin rate profile; 'surrogate reproduces most of the TR signal' = surrogate TR fraction close to real.",
  [("script", "phase26/per_cell_surrogate.py:main", "per-cell surrogate TR fractions"),
   ("function", "phase26/per_cell_surrogate.py:per_cell_surrogate", "lightcurve-modulated surrogates, classified with the Phase 23 sub-window machinery"),
   ("script", "phase26/per_cell_classify.py:main", "real per-cell TR fractions"),
   ("function", "phase26/energy_binning.py:assign_bands_to_events", "energy-band cells"),
   ("function", "lightcurve_modulated_surrogate.py:lightcurve_modulated_poisson", "inhomogeneous Poisson at the empirical lightcurve"),
   ("function", "lightcurve_modulated_surrogate.py:empirical_lightcurve", "binned rate profile"),
   ("function", "phase23/run_phase23_targeted.py:trajectory_classify", "slides 100 ms sub-windows"),
   ("function", "phase23/run_phase23_targeted.py:classify_subwindow", "us -> s; unfold_unit_mean; joint_q_profile; joint_quadrant_diagnostic; modal quadrant"),
   ("unfolding", "phase22a/ars_classify.py:unfold_unit_mean", "one mean per sub-window"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", ""),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "TR = 0.10 <= rep_int_q < 0.55")],
  [("joint_q_profile", "phase23/run_phase23_targeted.py:107", "TR labels come from joint_q_profile bands"),
   ("calibrator", "phase23/run_phase23_targeted.py:109", "TR = the Phase 15 quadrant band 0.10..0.55"),
   ("global_mean_nonstationary", "phase23/run_phase23_targeted.py:101", "each 100 ms sub-window of a GRB lightcurve is unit-mean normalised by its own single mean while the rate changes within it; this is the confound the claim names")],
  "The claim is a structural-decision statement; its one empirical clause (surrogate reproduces most of the TR signal) is traced to the Phase 26 per-cell surrogate. 'Most' is not quantified in code. The other substrates listed (BGP, earthquakes, solar, Binance) are cited as members of the class, not measured here.")

C("V1_SIDE_CLOSURE_STATUS", "NOT_APPLICABLE",
  "None new: roll-up restating SPATIAL-SCALE-DEPENDENT, PER_WINDOW_SUBSTRATE_CONSISTENT, INDEPENDENT_AXES, BOTH_ORTHOGONAL, DATA_PATHWAY_BOUNDED.",
  [("script", "phase28/analysis1_spatial_scale_neuropixels.py", "Phase 28 spatial-scale <300 um on Allen NP (pointer only; not traced)"),
   ("script", "phase32a/extract_natural_movie_comparison.py:main", "PER_WINDOW_SUBSTRATE_CONSISTENT (see P32A_STIMULUS_CONTENT_RULED_OUT)"),
   ("script", "phase32b/cross_engine_correlation.py:main", "INDEPENDENT_AXES (see P32B_SESSION_INDEPENDENT_AXES)"),
   ("script", "phase32b/per_cell_decomposition.py:main", "BOTH_ORTHOGONAL (WITHDRAWN-PENDING-RERUN)")],
  [], "Roll-up; components traced in their own claims. The Phase 28 spatial-scale item is listed by script only.")

C("P32C_AWAKE_MACAQUE_DATA_PATHWAY", "NOT_APPLICABLE",
  "None: data-pathway audit of public awake-macaque V1 datasets against criteria (spike-sorted single units, >= ~30 V1 units/session, comparable conditions).",
  [], [], "Literature/data-availability survey; no Phase 32c code exists at the pin (no phase32c directory). The verdict DATA_PATHWAY_BOUNDED is a prose judgement.")

"""F22 dispositions (PATTERNS.md A9), by the session, at the blob. Rulings are data; this script applies them.

Every hit in sites_F22.tsv is covered by exactly one ruling keyed by (path, enclosing function), or the script
refuses. Hits under specarith/ are OUT_OF_SCOPE (handled by the specarith session, round 56 scope split).

Shape rule applied (A9): a grid (bins, windows, blocks) whose origin is the data's own first event / minimum, an
arbitrary coordinate (0 of a recording or of an unfolded axis) or a fixed event index, feeding a statistic of
counts or positions on that grid, and not averaged over the phase. FP classes are named by code below. Two
readings fixed here before any test ran:
  - a per-window statistic is SHAPE only if it reads positions relative to the window origin (re-origin
    `ev - t0`, then a phase or residue statistic such as p-adic v4) or counts on the grid; a per-window spacing or
    classifier statistic, where the grid only selects events, is FP for F22 (any origin dependence of the
    classifier itself is F03 / F04's object);
  - a grid anchored at a declared stimulus, trial or epoch-onset clock (PSTH, grating index, movie chunk) is FP:
    onset-locking is the intent. Population count matrices binned from an interval start are SHAPE (the bin
    phase is arbitrary relative to the spikes) and UNTESTABLE (T22's sealed inputs are single sequences).

Output: sweep/anchoring/dispositions_F22.jsonl, one row per (path, blob, enclosing). Grade SESSION.
Usage: /home/combust/fmexplorer/bin/python3 sweep/anchoring/dispose_F22.py
"""
import ast
import csv
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"

FP = {
    "CF": "continued-fraction digit or integer floor of a number, not a grid on events",
    "INT": "integer arithmetic or index bookkeeping, not a grid on events",
    "PLOT": "plot, figure or print grid",
    "CDFGRID": "evaluation grid of a CDF or analytic curve, not a count grid",
    "ANALYTIC": "analytic reference formula (def-name match only; no events)",
    "VALUE": "binning or masking of values (spacings, magnitudes, ranks, energies, radii, tokens), not positions on a "
             "translation axis",
    "DECLARED": "grid anchored at a declared stimulus / trial / epoch clock or a declared domain; onset-locking is the "
                "intent",
    "RANDOM": "window origins drawn at random (phase-averaged by construction)",
    "SELECT": "a range or window mask that selects events; no statistic reads the grid origin",
    "PERWIN_LOCAL": "per-window spacing / classifier statistic; the window grid only selects events (classifier origin "
                    "dependence is F03 / F04's object)",
    "QUAD": "dense quadrature grid of a continuous-time function (>= 20 points per mean spacing over the record)",
    "CONTINUUM": "continuum prediction or analysis-window mask in the rank coordinate; no event grid statistic",
    "ARITH": "residues or windows of integer positions on the arithmetic object's own origin (0); a physical-time use is "
             "F04's object",
    "CIRC": "continuous circular sliding window over the whole sector (5,000 centres): the integral, no anchoring",
    "TEST": "unit test",
    "COARSE_SURR": "coarse K-bin (K = 50) rate model for a surrogate on integer positions over the full range",
    "DERIVED": "pseudo-edges derived from a count matrix's row index, not a grid on events",
    "KDE": "KDE / quadrature evaluation grid on values with kernel width >> grid step",
    "SIM": "simulation time grid or phase-wrap detection inside a generator",
}

POP = ("SHAPE", "zero", "UNTESTABLE", "population count matrix binned from an interval start at a fixed bin; T22's "
       "sealed inputs are single sequences and the statistic (corr-eig, sync events) is computed downstream")
PLL = ("SHAPE", "zero", "UNTESTABLE_INLINE", "Fano factor of PLL lock onsets in disjoint windows from sample 0; needs a "
       "PLL lock map from a driver run")
PERWIN_PADIC = ("SHAPE", "zero", "UNTESTABLE_INLINE", "windows w*win_dur from the recording origin, events re-origined "
                "to each window start and read by p-adic v4 (a residue statistic); driver needs recording data")


def fp(code):
    return ("FP", None, None, FP[code])


# (path, enclosing) -> (disposition, anchor, test, reason).  test: a T22 SPEC key ('callable' form), or
# UNTESTABLE / UNTESTABLE_INLINE (reason given), or None for FP.
R = {
    ("approximability/G_insample_seal.py", "cf_at"): fp("CF"),
    ("approximability/class_probe.py", "sigma2_curve"): ("SHAPE", "first", "UNTESTABLE", "inherits axes.II1_sigma2_at_L; "
                                                         "no event input (builds a Sturmian spectrum from alpha)"),
    ("approximability/farey_class_certify.py", "main"): fp("CDFGRID"),
    ("approximability/ff_curve.py", "legendre"): fp("INT"),
    ("approximability/ff_curve.py", "g2_Nv"): fp("INT"),
    ("criticality_tool/approximability/ff_curve.py", "legendre"): fp("INT"),
    ("criticality_tool/approximability/ff_curve.py", "g2_Nv"): fp("INT"),
    ("approximability/fifth_battery.py", "cf_at"): fp("CF"),
    ("approximability/fifth_battery.py", "<module>"): fp("CF"),
    ("approximability/fifth_cusp_map.py", "cf_at"): fp("CF"),
    ("approximability/fifth_cusp_map.py", "<module>"): fp("CF"),
    ("approximability/fifth_ladder.py", "box_dim"): ("SHAPE", "first", "UNTESTABLE", "box counting int((lo - e0)/eps) "
                                                     "anchored at e0; input is spectral bands (intervals), not events"),
    ("approximability/fifth_lambda16.py", "box_dim"): ("SHAPE", "first", "UNTESTABLE", "as fifth_ladder.box_dim"),
    ("approximability/fifth_lambda16_v2.py", "box_dim"): ("SHAPE", "first", "UNTESTABLE", "as fifth_ladder.box_dim"),
    ("approximability/task1_pi_depth5.py", "box_dim"): ("SHAPE", "first", "UNTESTABLE_INLINE", "as fifth_ladder.box_dim, "
                                                        "nested in a driver function"),
    ("approximability/panel_A_gate.py", "box_dim_from_eigs"): ("SHAPE", "first", "approximability.panel_A_gate:box_dim_from_eigs",
                                                               "box counting floor(e/s) after e = (e - e[0])/span"),
    ("approximability/panel_B_cleanroom.py", "sigma2_poisson"): fp("ANALYTIC"),
    ("approximability/panel_B_cleanroom.py", "sigma2_gue"): fp("ANALYTIC"),
    ("approximability/panel_B_cleanroom.py", "sigma2_curve"): ("SHAPE", "first", "approximability.panel_B_cleanroom:sigma2_curve",
                                                               "inherits axes.II1_sigma2_at_L (windows from e[0])"),
    ("approximability/panel_B_farey.py", "window_gate"): ("SHAPE", "first", "approximability.panel_B_farey:window_gate",
                                                          "density CV over 12 bins from pos[0] to pos[-1]"),
    ("approximability/panel_B_farey.py", "sigma2_farey"): ("SHAPE", "first", "UNTESTABLE", "inherits axes.II1_sigma2_at_L; "
                                                           "no event input (builds Farey values from alpha, Q, delta)"),
    ("approximability/panel_B_spectral.py", "spectral_sigma2"): ("SHAPE", "first", "UNTESTABLE", "inherits "
                                                                 "axes.II1_sigma2_at_L; no event input"),
    ("approximability/task1_pi_depth5.py", "cf_frac"): fp("CF"),
    ("approximability/task3_d3_windowscaling.py", "cf_frac"): fp("CF"),
    ("approximability/thread3_constants.py", "cf_logqn"): fp("CF"),
    ("arithmetic_toolkit.py", "fano_curve"): ("SHAPE", "first", "arithmetic_toolkit:fano_curve",
                                              "histogram edges linspace(t[0], t[0] + n_bins*T) (Fano factor F(T))"),
    ("arithmetic_toolkit.py", "_F_at"): ("SHAPE", "first", "arithmetic_toolkit:fano_curve",
                                         "nested in fano_curve: F at T = 1, 5, 20 mean spacings, edges from t[0]"),
    ("arsrh/cubic/gate0_ladder.py", "inthroot"): fp("INT"),
    ("arsrh/cubic/gate0h_injection.py", "gk_events"): fp("CF"),
    ("arsrh/phase3_sigma2.py", "sigma2"): ("SHAPE", "first", "A5:arsrh/phase3_sigma2.py:sigma2",
                                           "window starts arange(x[0], x[-1] - L, 0.25)"),
    ("arsrh/phase3b_curvature.py", "sigma2"): ("SHAPE", "first", "A5:arsrh/phase3b_curvature.py:sigma2",
                                               "window starts arange(x[0], x[-1] - L, 0.25)"),
    ("arsrh/phase5c_followups.py", "counts"): ("SHAPE", "first", "A5:arsrh/phase5c_followups.py:counts",
                                               "window starts arange(x[0], x[-1] - L, 0.25); returns the counts"),
    ("arsrh/phase5c_followups.py", "<module>"): ("FP", None, None, "counts windows straddling group boundaries for a "
                                                 "printed diagnostic"),
    ("arsrh/phase5d_maass_gate.py", "sigma2"): ("SHAPE", "first", "A5:arsrh/phase5d_maass_gate.py:sigma2",
                                                "window starts arange(x[0], x[-1] - L, 0.25)"),
    ("arsrh/phase5d_maass_gate.py", "goe_sigma2"): fp("ANALYTIC"),
    ("arsrh/phase6_r040_run.py", "measure"): ("SHAPE", "first", "A5:arsrh/phase6_r040_run.py:measure",
                                              "S(x) = N(x) - x sampled on linspace(0, u[-1]) at 8 per spacing, u = "
                                              "N(g) - N(g[0])"),
    ("arsrh/phase7_exact_moments.py", "sampled_var"): ("SHAPE", "first", "A5:arsrh/phase7_exact_moments.py:sampled_var",
                                                       "as phase6 measure (the OLD estimator)"),
    ("arsrh/scout11_prereg_r040.py", "<module>"): fp("CDFGRID"),
    ("arsrh/scout2_cap_and_power.py", "<module>"): ("FP", None, None, "block loop that searches a lever arm; no "
                                                    "statistic on a grid"),
    ("arsrh/scout3_primes_and_systematics.py", "<module>"): ("SHAPE", "first", "UNTESTABLE_INLINE", "count histogram "
                                                             "on range (0, u[-1]) at BPU bins per spacing, then a "
                                                             "periodogram; module-level loop over zero blocks"),
    ("arsrh/scout4_peak_estimator.py", "<module>"): ("SHAPE", "first", "UNTESTABLE_INLINE", "as scout3"),
    ("arsrh/scout5_precision_and_height.py", "build"): ("SHAPE", "first", "UNTESTABLE_INLINE", "as scout3; the "
                                                        "function builds its blocks from the zero list it loads"),
    ("arsrh/scout8_intercept_collision.py", "varS"): ("SHAPE", "first", "A5:arsrh/scout8_intercept_collision.py:varS",
                                                      "as phase6 measure, per_spacing grid"),
    ("arsrh/scout9_audit_the_prediction.py", "varS"): ("SHAPE", "first", "A5:arsrh/scout9_audit_the_prediction.py:varS",
                                                       "as phase6 measure"),
    ("arsrh/scout_zeta_longrange_window.py", "sigma2"): ("SHAPE", "first", "A5:arsrh/scout_zeta_longrange_window.py:sigma2",
                                                         "window starts arange(x[0], x[-1] - L, 0.25)"),
    ("arsrh/scout_zeta_longrange_window.py", "<module>"): fp("QUAD"),
    ("arsrh/solar_surrogate_port.py", "rate_envelope"): ("SHAPE", "zero", "UNTESTABLE", "daily count bins from t = 0 "
                                                         "then Gaussian smoothing; returns a rate curve whose length "
                                                         "follows the span; consumer is the surrogate generator"),
    ("arsrh/taskB_diagnostics.py", "<module>"): fp("QUAD"),
    ("arsrh/taskB_diagnostics2.py", "logbin"): fp("VALUE"),
    ("arsrh/taskB_falpha.py", "sigma2"): ("SHAPE", "first", "A5:arsrh/taskB_falpha.py:sigma2",
                                          "window starts arange(x[0], x[-1] - L, 0.25) (verbatim Phase-3 copy)"),
    ("arsrh/taskB_falpha.py", "form_factor_pairsum"): ("FP", None, None, "def-name match (pair sum): a double sum over "
                                                       "pairs, no grid"),
    ("bridge/dpp_python.py", "contrast"): fp("VALUE"),
    ("bridge/observer_b.py", "sigma2_from_g_1d"): fp("ANALYTIC"),
    ("bridge/observer_b.py", "sigma2_from_g_2d"): fp("ANALYTIC"),
    ("bridge/observer_b.py", "sigma2_disk_direct"): fp("RANDOM"),
    ("bridge/observer_b.py", "sigma2_direct_1d"): ("SHAPE", "first", "bridge.observer_b:sigma2_direct_1d",
                                                   "window starts arange(e[0], e[-1] - L, max(0.1 L, 1)): unit stride "
                                                   "from the first event for L <= 10"),
    ("bridge/run_bridge_b.py", "<module>"): fp("VALUE"),
    ("bulk_recovery.py", "recover_wigner_beta"): fp("VALUE"),
    ("comb/exact_offsets.py", "in_window"): ("FP", None, None, "geometric domain in norm and angle (declared)"),
    ("cross_substrate/allen_avalanche.py", "_avalanches"): ("SHAPE", "first", "cross_substrate.allen_avalanche:_avalanches",
                                                            "bins of width dt from the first spike; avalanches = runs "
                                                            "of non-empty bins"),
    ("cross_substrate/allen_hpf.py", "_multi_matrix"): POP,
    ("cross_substrate/allen_hpf.py", "_pop_observables"): fp("DERIVED"),
    ("cross_substrate/axes.py", "_w1_cdf"): fp("CDFGRID"),
    ("cross_substrate/axes.py", "_window_starts"): ("SHAPE", "first", "cross_substrate.axes:II1_sigma2_at_L",
                                                    "window starts linspace(e[0], e[-1] - L, n_win); tested through "
                                                    "II1_sigma2_at_L"),
    ("cross_substrate/axes.py", "II1_sigma2_at_L"): ("SHAPE", "first", "cross_substrate.axes:II1_sigma2_at_L",
                                                     "counts in [x0, x0 + L) at _window_starts"),
    ("cross_substrate/axes.py", "II2_delta3_at_L"): ("SHAPE", "first", "cross_substrate.axes:II2_delta3_at_L",
                                                     "Delta3 over windows at _window_starts"),
    ("cross_substrate/axes.py", "V1_lyapunov"): fp("INT"),
    ("cross_substrate/brocot_asymmetric_horizon.py", "<module>"): fp("CF"),
    ("cross_substrate/brocot_asymmetric_horizon.py", "witness"): fp("INT"),
    ("cross_substrate/brocot_audible_horizon.py", "<module>"): fp("CF"),
    ("cross_substrate/brocot_decorrelation_battery.py", "<module>"): fp("INT"),
    ("cross_substrate/brocot_decorrelation_battery_v2.py", "<module>"): fp("INT"),
    ("cross_substrate/brocot_linear_morph.py", "<module>"): fp("CDFGRID"),
    ("cross_substrate/brocot_linear_morph_erb.py", "<module>"): fp("CDFGRID"),
    ("cross_substrate/brocot_modulation_cue.py", "<module>"): fp("INT"),
    ("cross_substrate/buzsaki_placefields.py", "_rate_map"): fp("DECLARED"),
    ("cross_substrate/buzsaki_port.py", "_multi_matrix"): POP,
    ("cross_substrate/buzsaki_port.py", "_pop_observables"): fp("DERIVED"),
    ("cross_substrate/buzsaki_selectivity.py", "_spatial_info"): fp("DECLARED"),
    ("cross_substrate/buzsaki_thetagamma.py", "_task"): fp("SELECT"),
    ("cross_substrate/chialvo_calibrate.py", "chialvo_trajectory"): fp("PERWIN_LOCAL"),
    ("cross_substrate/dimension_theory_check.py", "box_counts"): ("SHAPE", "first",
                                                                  "cross_substrate.dimension_theory_check:box_counts",
                                                                  "box counting floor((e - e[0])/s), s = span/2^k"),
    ("cross_substrate/dual_region_port.py", "_matrix"): POP,
    ("cross_substrate/dual_region_port.py", "_pop_observables"): fp("DERIVED"),
    ("cross_substrate/e_vs_metallics_visuals.py", "fig_breakaway"): fp("PLOT"),
    ("cross_substrate/e_vs_metallics_visuals.py", "fig_superimposed"): fp("PLOT"),
    ("cross_substrate/hc3_cv2_diagnostic.py", "main"): fp("PLOT"),
    ("cross_substrate/hc3_ec_pillar1.py", "pooled_corr_eig"): POP,
    ("cross_substrate/hc3_figure.py", "<module>"): fp("PLOT"),
    ("cross_substrate/hc3_port.py", "_matrix"): POP,
    ("cross_substrate/hc3_port.py", "_process"): fp("DERIVED"),
    ("cross_substrate/ibl_port.py", "_task"): POP,
    ("cross_substrate/longrange_discriminator.py", "rate_aware_unfold"): ("SHAPE", "first",
                                                                          "cross_substrate.longrange_discriminator:rate_aware_unfold",
                                                                          "count histogram from e[0] at 4 bins per spacing, "
                                                                          "Gaussian-smoothed rate, time-rescaling unfold"),
    ("cross_substrate/phase2b_arith.py", "positions_liouville"): fp("SELECT"),
    ("cross_substrate/population_fingerprint.py", "_pop_spike_matrix"): POP,
    ("cross_substrate/population_fingerprint.py", "_avalanche_onsets"): ("SHAPE", "first",
                                                                         "cross_substrate.population_fingerprint:_avalanche_onsets",
                                                                         "histogram bins of width dt over [min, max]; "
                                                                         "onsets of active runs"),
    ("cross_substrate/population_ratematch.py", "_corr_q"): POP,
    ("cross_substrate/population_strat.py", "_block_matrix"): POP,
    ("cross_substrate/ret1_rf.py", "strf_for_recording"): fp("DECLARED"),
    ("cross_substrate/sturmian_hamiltonian_run.py", "box_dim"): ("SHAPE", "first",
                                                                 "cross_substrate.sturmian_hamiltonian_run:box_dim",
                                                                 "box counting floor((e - e[0])/sz), sz = span/2^k"),
    ("cross_substrate/sturmian_hamiltonian_run.py", "box_counts"): ("SHAPE", "first",
                                                                    "cross_substrate.sturmian_hamiltonian_run:box_counts",
                                                                    "as box_dim"),
    ("cross_substrate/trace_map_dimension.py", "_degt_figure"): fp("PLOT"),
    ("cross_substrate/trial_psth_unfold.py", "psth_unfold"): fp("DECLARED"),
    ("demod_ret1/prior_look/demod_labels_and_ret1_toy.py", "demod"): ("SHAPE", "zero", "UNTESTABLE", "bincount(t/DT) "
                                                                      "from t = 0 then smoothing (rate for an unfold); "
                                                                      "branch-only blob, T22 runs at the pin"),
    ("demod_ret1/prior_look/demod_labels_and_ret1_toy.py", "sigma2_slope"): fp("RANDOM"),
    ("derivflow/modes/m0_manifest.py", "<module>"): fp("INT"),
    ("derivflow/step1_lattice_k1.py", "mp_verify"): fp("INT"),
    ("derivflow/track0_harness.py", "bulk_idx"): fp("INT"),
    ("derivflow/track0_harness.py", "sigma2"): ("SHAPE", "first", "derivflow.track0_harness:sigma2",
                                                "window starts arange(u[0], u[-1] - L, 0.5)"),
    ("derivflow/track0_iid_scaling.py", "_abs_cdf_at_roots"): fp("KDE"),
    ("extractors.py", "synthesize_continuous"): ("FP", None, None, "sampling grid of a synthesized continuous trace at "
                                                 "`oversample` points per spacing; not a count statistic"),
    ("extractors.py", "extract_modular_bin_events"): ("SHAPE", "first", "extractors:extract_modular_bin_events",
                                                      "1-unit bins floor(t - t.min()); returns occupied bin indices as "
                                                      "events"),
    ("fix_gue_generator.py", "ks_to_wigner_gue"): fp("CDFGRID"),
    ("fix_gue_generator.py", "per_pll_fano"): PLL,
    ("fullseq/transitions_1d.py", "sigma2"): ("SHAPE", "first", "fullseq.transitions_1d:sigma2",
                                              "window starts arange(e[0], e[-1] - L, max(0.1 L, 1))"),
    ("holonomy/invariance_demo.py", "pred"): fp("CONTINUUM"),
    ("holonomy/p1_degree_diagnostic.py", "predict"): fp("CONTINUUM"),
    ("holonomy/p1_finite_n_arm.py", "predict"): fp("CONTINUUM"),
    ("holonomy/p1_residual_scaling.py", "predict"): fp("CONTINUUM"),
    ("holonomy/p1_straddle_centroid.py", "predict"): fp("CONTINUUM"),
    ("holonomy/p1_straddle_law.py", "predict"): fp("CONTINUUM"),
    ("holonomy/predict_p1.py", "predict"): fp("CONTINUUM"),
    ("holonomy/predict_p1_absorption.py", "sigma2_gue"): fp("ANALYTIC"),
    ("holonomy/predict_p1_absorption.py", "absorption"): fp("CONTINUUM"),
    ("holonomy/predict_p1_absorption.py", "main"): fp("CONTINUUM"),
    ("holonomy/predict_p2.py", "strip_fit_continuum"): fp("CONTINUUM"),
    ("holonomy/ridge_stageA.py", "predict_cont"): fp("CONTINUUM"),
    ("holonomy/run_p1_absorption_test.py", "<module>"): fp("CONTINUUM"),
    ("holonomy/transitions.py", "central_ranks"): fp("INT"),
    ("holonomy/transitions.py", "sigma2_at"): ("SHAPE", "first", "holonomy.transitions:sigma2_at",
                                               "delegates to bridge.observer_b.sigma2_direct_1d"),
    ("holonomy/transitions.py", "fit_lambda_strips"): fp("DECLARED"),
    ("intermittency.py", "fano_factor"): ("SHAPE", "zero", "intermittency:fano_factor",
                                          "disjoint windows events // T from sample 0"),
    ("intermittency.py", "fast_sweep_summary"): PLL,
    ("intermittency.py", "analyze_lock_map"): PLL,
    ("khinchin/render.py", "R6"): fp("PLOT"),
    ("lcap/policy_rederive.py", "sigma2_curves"): ("SHAPE", "first", "lcap.policy_rederive:sigma2_curves",
                                                   "inherits rigidgate.gate_probe.sigma2 -> axes.II1_sigma2_at_L"),
    ("lcap/policy_rederive.py", "cap_smooth"): fp("CDFGRID"),
    ("lcap/policy_rederive60.py", "sigma2_curves"): ("SHAPE", "first", "lcap.policy_rederive60:sigma2_curves",
                                                     "inherits rigidgate.gate_probe.sigma2 -> axes.II1_sigma2_at_L"),
    ("lcap/policy_rederive60.py", "cap_smooth"): fp("CDFGRID"),
    ("lightcurve_modulated_surrogate.py", "empirical_lightcurve"): ("SHAPE", "first", "UNTESTABLE", "count bins from "
                                                                    "int(min) at bin_us then smoothing; returns a "
                                                                    "lightcurve whose length follows the span; "
                                                                    "consumer is the surrogate generator"),
    ("llmspec/armb/b0_bench.py", "data_feed"): fp("INT"),
    ("llmspec/armb/pdyn_m2.py", "autocorr"): fp("VALUE"),
    ("llmspec/divisor/divisor_freq_control.py", "cmd_count"): fp("VALUE"),
    ("llmspec/peaks.py", "kde"): fp("KDE"),
    ("llmspec/peaks.py", "modes"): fp("VALUE"),
    ("llmspec/stage2_g7.py", "main"): fp("VALUE"),
    ("llmspec/stage3_analyze.py", "band_of_desc"): fp("VALUE"),
    ("llmspec/stage3_confounds.py", "<module>"): fp("INT"),
    ("llmspec/stage3_ladder.py", "main"): fp("VALUE"),
    ("overnight_2026_07_12/run_drport.py", "halves"): ("FP", None, None, "alternating-bin split of a train into two "
                                                       "halves for a reliability check; not a statistic"),
    ("phase22a/ars_classify.py", "unfold_unit_mean_windowed"): ("SHAPE", "index",
                                                                "phase22a.ars_classify:unfold_unit_mean_windowed",
                                                                "blocks of `window` spacings from index 0, each "
                                                                "divided by its own mean"),
    ("phase22a/h1_functional.py", "gratings_movie_tuning"): fp("DECLARED"),
    ("phase22a/population_events.py", "build_unit_matrix"): fp("DECLARED"),
    ("phase22b/pass_d_glm_surrogate.py", "raised_cosine_basis"): fp("CDFGRID"),
    ("phase23/run_phase23_targeted.py", "trajectory_classify"): fp("PERWIN_LOCAL"),
    ("phase24/loader.py", "spikes_in_window"): fp("SELECT"),
    ("phase24/run_h1.py", "f1_f0_at_preferred"): fp("DECLARED"),
    ("phase24/run_h2.py", "build_unit_matrix_from_chunks"): fp("DECLARED"),
    ("phase24/run_per_session_h2.py", "build_unit_matrix_chunks"): fp("DECLARED"),
    ("phase24/run_sensitivity_grid.py", "build_unit_matrix_chunks"): fp("DECLARED"),
    ("phase26/energy_binning.py", "build_cell_table"): fp("VALUE"),
    ("phase28/analysis1_spatial_scale_neuropixels.py", "per_unit_binned_spikes"): POP,
    ("phase28/pilot_bins.py", "main"): POP,
    ("phase30/kuramoto.py", "simulate"): fp("SIM"),
    ("phase30/stationarity.py", "classify_in_windows"): fp("PERWIN_LOCAL"),
    ("phase31b/allen_per_window_padic.py", "analyze"): PERWIN_PADIC,
    ("phase31b/allen_per_window_remaining6.py", "analyze"): PERWIN_PADIC,
    ("phase31b/allen_per_window_sst_replication.py", "analyze"): PERWIN_PADIC,
    ("phase31b/h2_per_window_surrogate.py", "slice_events_into_windows"): ("SHAPE", "zero", "UNTESTABLE",
                                                                           "returns the re-origined window lists; the "
                                                                           "residue statistic is computed by the driver"),
    ("phase31b/kuramoto_per_window_padic.py", "main"): PERWIN_PADIC,
    ("phase31b/monkey1_spont_10window_p7.py", "main"): PERWIN_PADIC,
    ("phase31b/p7_per_window_stationarity.py", "main"): PERWIN_PADIC,
    ("phase31b/pvc11_per_window_padic_all.py", "main"): PERWIN_PADIC,
    ("phase32b/per_cell_decomposition.py", "per_cell_per_window_p7"): ("SHAPE", "zero",
                                                                       "phase32b.per_cell_decomposition:per_cell_per_window_p7",
                                                                       "windows w*win_dur from t_start, events "
                                                                       "re-origined, p-adic v4 z(p = 7) per window"),
    ("phase32b/per_cell_decomposition.py", "main"): fp("SELECT"),
    ("phase34a/fast_rf.py", "fast_rf_indicator"): fp("ARITH"),
    ("phase34a/run_falsify.py", "squarefree_local_density"): fp("COARSE_SURR"),
    ("phase34a/run_falsify.py", "falsification_B"): fp("ARITH"),
    ("phase34a/surrogate.py", "local_density_poisson"): fp("COARSE_SURR"),
    ("phase34a/surrogate.py", "_sanity_check"): fp("PLOT"),
    ("phase34b/run_survey.py", "within_window_stability"): fp("ARITH"),
    ("phase34c/survey_engine.py", "within_window_stability"): fp("PERWIN_LOCAL"),
    ("phase34c/zeros_loaders.py", "zeta_height_band"): fp("SELECT"),
    ("phase34d/eisenstein_primes.py", "_tonelli_shanks"): fp("INT"),
    ("phase34d/eisenstein_primes.py", "_split_p_eisenstein_brute"): fp("INT"),
    ("phase34d/gaussian_primes.py", "_tonelli_shanks"): fp("INT"),
    ("phase34d/run_rw_variance_direct.py", "variance_in_arcs"): fp("CIRC"),
    ("phase35a/q3_halt_extraction.py", "<module>"): fp("INT"),
    ("phase35a/regated_instrument.py", "_cdf_wigner"): fp("CDFGRID"),
    ("phase35a/unfold_rotnum.py", "ids_rotnum"): fp("INT"),
    ("phase35a/unfold_rotnum.py", "spacings_value_trimmed"): fp("VALUE"),
    ("phase35a/unfolding_invariance_campaign.py", "_cdf_wigner"): fp("CDFGRID"),
    ("phase36/lanczos_local_measure.py", "f1_W1d"): fp("SIM"),
    ("phase36/lanczos_local_measure.py", "calibrate"): fp("SIM"),
    ("phase36/lanczos_local_measure.py", "convergence_ladder"): fp("SIM"),
    ("phase36/lanczos_local_measure.py", "high_n_alpha_resolution"): fp("SIM"),
    ("phase36/track4_frontend.py", "f2_unfold"): fp("KDE"),
    ("phase36/track4_frontend.py", "f1_crossing_intervals"): fp("SIM"),
    ("phase38/ladder_burst_reliability.py", "split_half_windows"): fp("PERWIN_LOCAL"),
    ("phase38/reliability_ledger.py", "_cell"): PERWIN_PADIC,
    ("pll_bank.py", "pll_bank_gpu"): fp("INT"),
    ("rf_lenses/threadA_wiener_khinchin.py", "rate_variability"): ("SHAPE", "first",
                                                                   "rf_lenses.threadA_wiener_khinchin:rate_variability",
                                                                   "density CV over 50 blocks from pos.min() to pos.max()"),
    ("rf_lenses/threadD_tropical.py", "cf"): fp("CF"),
    ("rigidgate/gate_probe.py", "sigma2"): ("SHAPE", "first", "rigidgate.gate_probe:sigma2",
                                            "longrange_stats -> axes.II1_sigma2_at_L after a degree-6 unfold"),
    ("rigidgate/gate_probe.py", "sigma2_gue_analytic"): fp("ANALYTIC"),
    ("rigidgate/gate_probe.py", "sigma2_renewal_analytic"): fp("ANALYTIC"),
    ("ring/stage3_lift.py", "compare"): fp("SIM"),
    ("ring/stage3_lift.py", "run_cloud"): fp("SIM"),
    ("ring/stage3e_msd.py", "slope_between"): fp("VALUE"),
    ("run_calibration.py", "per_pll_stats"): PLL,
    ("run_controls.py", "per_pll_nns"): PLL,
    ("run_controls.py", "<module>"): fp("VALUE"),
    ("run_decisive.py", "per_pll_stats"): PLL,
    ("run_dirichlet_edge.py", "<module>"): fp("PLOT"),
    ("run_earthquake_nns.py", "<module>"): fp("VALUE"),
    ("run_fungal_nns.py", "_main"): fp("VALUE"),
    ("run_lmfdb_edge.py", "<module>"): fp("PLOT"),
    ("run_per_pll_nns.py", "per_pll_nns"): PLL,
    ("run_phase21_classification.py", "per_event_trajectory"): fp("PERWIN_LOCAL"),
    ("run_phase21_falsification.py", "main"): fp("INT"),
    ("run_phase3.py", "per_pll_fano_at_L1"): PLL,
    ("run_phase4.py", "<module>"): fp("PLOT"),
    ("run_phase5.py", "<module>"): fp("PLOT"),
    ("run_primes_scaling.py", "fano_scaling_row"): ("SHAPE", "first", "A5:run_primes_scaling.py:fano_scaling_row",
                                                    "inherits arithmetic_toolkit.fano_curve"),
    ("sessionK/consolidate.py", "<module>"): fp("VALUE"),
    ("sessionK/nns_stats.py", "sigma2_poisson"): fp("ANALYTIC"),
    ("sessionK/nns_stats.py", "sigma2_gue"): fp("ANALYTIC"),
    ("sessionK/nns_stats.py", "sigma2_goe"): fp("ANALYTIC"),
    ("sessionK/nns_stats.py", "sigma2_gse"): fp("ANALYTIC"),
    ("sessionK/nns_stats.py", "number_variance"): ("SHAPE", "first", "sessionK.nns_stats:number_variance",
                                                   "origins linspace(lo, hi - L, 400) from the first level"),
    ("sessionK/nns_stats.py", "delta3"): ("SHAPE", "first", "sessionK.nns_stats:delta3",
                                          "origins linspace(lo, hi - L, 200) from the first level"),
    ("sessionK/nns_stats.py", "classify_nns"): fp("CDFGRID"),
    ("sessionK/partC_refusal_zoo.py", "_density_cv"): ("SHAPE", "first", "sessionK.partC_refusal_zoo:_density_cv",
                                                       "density CV over 11 bins from x[0] to x[-1]"),
    ("sessionK/run3_lengthspec.py", "run"): fp("VALUE"),
    ("signal_gen.py", "make_beta_ensemble_eigenvalues"): fp("INT"),
    ("signal_gen.py", "make_ginibre_projected"): fp("INT"),
    ("survey/estimators.py", "cells_F"): ("SHAPE", "zero", "UNTESTABLE", "2-D counts-in-cells grid from the extent "
                                          "corner; T22's sealed inputs are 1-D"),
    ("survey/estimators.py", "grid_mass"): ("SHAPE", "zero", "UNTESTABLE", "nested in cells_F; as cells_F"),
    ("survey/survey_io.py", "load_cat"): fp("SELECT"),
    ("survey/tiling.py", "build_tiles"): ("FP", None, None, "sky tiling of randoms on the declared coordinate; "
                                          "selection, not a statistic"),
    ("tests/test_intermittency.py", "sample_power_law"): fp("TEST"),
    ("tests/test_known_defects.py", "test_windowed_unfold_removes_drift_global_leaves"): fp("TEST"),
    ("tests/test_known_defects.py", "test_box_dim_windowed_beats_deployed_on_a_set_of_known_dimension"): fp("TEST"),
    ("transition_diagnostic.py", "trajectory_from_events"): fp("PERWIN_LOCAL"),
    ("universality.py", "nns_cdf_gue"): fp("CDFGRID"),
    ("universality.py", "number_variance"): ("SHAPE", "first", "universality:number_variance",
                                             "window starts arange(e[0], e[-1] - L, max(0.1 L, 1)): unit stride from "
                                             "the first event for L <= 10"),
}
# The one legacy record that touches the shape: f7e58d6c18 (F04 absolute_vs_relative_time_origin) fixed the
# transient offset at this site; the per-window re-origin itself remains.
FIXED = {("phase31b/kuramoto_per_window_padic.py", "main"): "f7e58d6c181b8f4b638d0ff0c63f315c5aaed8a0"}


def git(*a):
    return subprocess.run(["git", "-C", LEGACY, *a], capture_output=True, text=True, check=True).stdout


def enclosing(tree, line):
    best = "<module>"
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= line <= n.end_lineno:
            best = n.name
    return best


def main():
    rows = list(csv.DictReader(open(HERE / "sites_F22.tsv"), delimiter="\t"))
    groups, trees = {}, {}
    for r in rows:
        key = (r["path"], r["blob"])
        if key not in trees:
            src = git("cat-file", "-p", r["blob"])
            trees[key] = (ast.parse(src), src)
        enc = "<out-of-scope>" if r["path"].startswith("specarith/") else enclosing(trees[key][0], int(r["line"]))
        g = groups.setdefault((r["path"], r["blob"], enc), dict(lines=set(), sigs=set(), on_pin=0, n_revs=0))
        g["lines"].add(int(r["line"])); g["sigs"].add(r["sig"])
        g["on_pin"] = max(g["on_pin"], int(r["on_pin"])); g["n_revs"] = max(g["n_revs"], int(r["n_revs"]))
    missing = sorted({(p, e) for p, _, e in groups if not p.startswith("specarith/")} - R.keys())
    unused = sorted(R.keys() - {(p, e) for p, _, e in groups})
    if missing or unused:
        raise SystemExit(f"REFUSED: uncovered {missing} / unused rulings {unused}")
    out = []
    for (path, blob, enc), g in sorted(groups.items()):
        base = dict(family="F22", path=path, blob=blob, enclosing=enc, shape_lines=sorted(g["lines"]),
                    sigs=sorted(g["sigs"]), on_main=bool(g["on_pin"]), n_revs=g["n_revs"], grade="SESSION")
        if path.startswith("specarith/"):
            out.append(dict(base, disposition="OUT_OF_SCOPE", reason="specarith: handled by the specarith session "
                            "(round 56 scope split)", anchor=None, test=None, record=None))
            continue
        disp, anchor, test, reason = R[(path, enc)]
        rec = None
        if disp == "SHAPE":
            rec = "FIXED_SITE" if (path, enc) in FIXED else "MISSED"
        out.append(dict(base, disposition=disp, anchor=anchor, test=test, reason=reason, record=rec,
                        record_ref=FIXED.get((path, enc))))
    with open(HERE / "dispositions_F22.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    import collections
    c = collections.Counter(r["disposition"] for r in out)
    s = [r for r in out if r["disposition"] == "SHAPE"]
    print(dict(c), "| SHAPE on pin:", sum(r["on_main"] for r in s),
          "| SHAPE paths:", len({r["path"] for r in s}),
          "| tests:", collections.Counter("callable" if r["test"] and ":" in r["test"] and not r["test"].startswith("UNTEST")
                                          else r["test"] for r in s))


if __name__ == "__main__":
    main()

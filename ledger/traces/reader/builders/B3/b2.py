R = "READER"
BAR = ["threshold", "reachable.py:Bar.score", "bar scoring", R]
CMP = ["function", "verdictlattice.py:compose", "verdict head", R]
# derivflow common path
DF = [["function", "derivflow/science_rate_question.py:gue_seed", "own DE beta=2 tridiagonal seed (not signal_gen)", R],
      ["function", "derivflow/science_rate_question.py:one_flow", "repeated diff_step; records 1-<r~> on the bulk per k", R],
      ["function", "derivflow/track0_harness.py:diff_step", "polynomial differentiation step (root flow)", R],
      ["unfolding", "derivflow/track0_iid_scaling.py:reference_cdf", "free-convolution reference CDF of the seed at s=k/n", R],
      ["function", "derivflow/free_conv.py:F_empirical", "empirical seed CDF", R],
      ["function", "derivflow/track0_harness.py:bulk_idx", "central bulk window", R],
      ["statistic", "derivflow/track0_harness.py:rtilde", "mean adjacent-gap ratio min/max", R]]
SP_DF = ["spacing_only", "derivflow/science_rate_question.py:55", R,
         "the ladder observable is 1-<r~>, the nearest-neighbour gap ratio (track0_harness.py:110); tau/beta/k* are fit parameters of its decay along the flow"]

C = []
C.append(dict(
    id="SURVEY_FILING_LATENESS", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (filing-discipline note: D4 executed 23 days late)",
    deps=[], flags=[], note="Discipline statement; no statistic."))

C.append(dict(
    id="FITTED_PARAM_STANDS_IN_PATTERN", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (pattern statement over the approximability F-cells and derivflow C2; see APPROX_GENUS_EXPONENT_NOT_EMPIRICAL and DERIVFLOW_TAU_UNSAFE_USE_KSTAR)",
    deps=[["script", "approximability/F_oscillation_amendment.py", "", R],
          ["script", "derivflow/gue_isoconfig_kstar_amendment.py", "", R]],
    flags=[], note="Method statement; the two instances are traced under their own claims."))

C.append(dict(
    id="APPROX_GENUS_EXPONENT_NOT_EMPIRICAL", trace_status="TRACED",
    verdict_statistic=("No verdict lattice (POST-HOC, UNSEALED amendment). identity_max_error = max over 212 curves "
                       "(genus 1 n=57 elliptic, genus 2 n=155, p in {7..29}, vmax 12) of |fitted log-residual slope "
                       "ratio - (1 - trend(log10 oscillation)/(0.5 log10 p))| = 2.77e-3; gates_hold = 212 (rh_gate and "
                       "hasse_weil_gate); oscillation_amplitude_ratio = mean |trend| genus 2 / genus 1 = 0.0653/0.00608 = 10.74."),
    deps=[["script", "approximability/F_oscillation_amendment.py", "writes approximability/F_oscillation_amendment.json", R],
          ["function", "approximability/ff_curve.py:g1_Nv", "point counts N_v, genus 1", R],
          ["function", "approximability/ff_curve.py:g2_Nv", "point counts N_v, genus 2", R],
          ["function", "approximability/ff_curve.py:rh_gate", "|alpha_i| = sqrt(p) check", R],
          ["function", "approximability/ff_curve.py:hasse_weil_gate", "", R],
          ["function", "approximability/F_oscillation_amendment.py:squarefree", "", R],
          ["function", "approximability/F_oscillation_amendment.py:theil_sen", "trend estimator", R],
          ["function", "approximability/F_oscillation_amendment.py:analyse", "ratio, oscillation trend, identity error", R],
          ["data", "approximability/F_oscillation_amendment.json", "identity_max_error 0.00277, n_curves 212, ratio 10.74", R],
          ["script", "approximability/F_reproduce.py", "prior cell: genus_gap 0.1138 (vmax 6)", R],
          ["script", "approximability/F_genus_exponent.py", "prior cell: 0.0800 (Theil-Sen)", R],
          ["script", "approximability/F_window_exponent.py", "prior cell: gap moved 0.0049 vs 0.01 bar", R]],
    flags=[],
    note=("Finite-field curve arithmetic, no spacing engine; no flag applies. The amendment is explicitly post-hoc and "
          "unsealed; it moves no banked verdict.")))

C.append(dict(
    id="MORNING_F_NUMBERS_DO_NOT_REPLICATE", trace_status="TRACED",
    verdict_statistic=("SESSION_F_CLAIMS_DO_NOT_REPLICATE (F_reproduce.py compose): rate_ratio per genus on an "
                       "independent 212-curve family at vmax 6 (g1 1.0008, g2 1.1147) vs banked MORNING_F values "
                       "(0.9748, 0.9583); genus_gap 0.1138 vs 0.05 tol. Hasse-Weil 212/212 and RH 212/212 replicate."),
    deps=[["script", "approximability/F_reproduce.py", "writes approximability/F_reproduce.json", R],
          ["function", "approximability/F_reproduce.py:poly_gcd_deg", "squarefree test", R],
          ["function", "approximability/F_reproduce.py:rate_ratio", "log-slope fit of log10|N_n/p^n - 1| vs n", R],
          ["function", "approximability/ff_curve.py:g1_Nv", "", R],
          ["function", "approximability/ff_curve.py:g2_Nv", "", R],
          ["function", "approximability/ff_curve.py:rh_gate", "", R],
          ["data", "approximability/F_results.json", "the banked Session F numbers being compared", R],
          ["data", "approximability/F_reproduce.json", "", R],
          ["script", "approximability/F_oscillation_amendment.py", "the genus-independence-is-correct-arithmetic half", R], CMP],
    flags=[],
    note=("'correct about the arithmetic' is from F_oscillation_amendment.json reading; 'numbers do not replicate' is "
          "F_reproduce's verdict. F_results.json's own generator is not identified here.")))

C.append(dict(
    id="DERIVFLOW_TAU_UNSAFE_USE_KSTAR", trace_status="TRACED",
    verdict_statistic=("(a) slowest-bin k* (fitted curve crossing KSTAR_LEVEL=1e-2) ratio K_COND=2 / K_COND=1 from the "
                       "banked per-bin fits: iid 13.631/13.510 = 1.009, gue 7.039/6.754 = 1.042 vs C2's 1.5 bar (C2 itself, "
                       "a cross-form tau ratio, MISSED at 1.897 and stays missed). (b) census: k* strictly decreasing across "
                       "bins in 4 of 5 conditionings; tau ordering in 1 of those 4. No verdict moves."),
    deps=[["script", "derivflow/gue_isoconfig_adapted.py", "sealed cell; writes gue_isoconfig_adapted.json (C2 miss)", R],
          ["function", "derivflow/gue_isoconfig_adapted.py:run_arm", "", R],
          ["function", "derivflow/step2_env_decomposition.py:per_root_ratios", "per-root r = min/max adjacent unfolded gaps, binned by environment", R],
          ["function", "derivflow/science_rate_question.py:fit_ladder", "AICc selection among F1/F2/F3 (form selected per bin)", R],
          ["script", "derivflow/gue_isoconfig_kstar_amendment.py", "post-hoc; writes gue_isoconfig_kstar_amendment.json", R],
          ["function", "derivflow/gue_isoconfig_kstar_amendment.py:kstar", "level crossing per form", R],
          ["function", "derivflow/gue_isoconfig_kstar_amendment.py:arm", "", R],
          ["script", "derivflow/tau_vs_kstar_census.py", "post-hoc census; writes tau_vs_kstar_census.json", R],
          ["function", "derivflow/tau_vs_kstar_census.py:arm_kstar", "", R],
          ["function", "derivflow/tau_vs_kstar_census.py:strictly_decreasing", "", R],
          ["threshold", "derivflow/science_rate_question.py:KSTAR_LEVEL", "1e-2", R]] + DF[2:],
    flags=[["spacing_only", "derivflow/step2_env_decomposition.py:60", R,
            "per-bin curves are the per-root nearest-neighbour gap ratio; k*/tau are fit parameters of its decay"]],
    note="Both amendment cells are post-hoc/unsealed by their own statement; 'PROSE now quotes k*' not checked."))

C.append(dict(
    id="PREMISE_ARMS_COST_OF_FINDING", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (discipline statement); 0/80, 0/10, 0/16, 0/40 are PREMISE-arm mismatch counts in the night's cells, not individually traced",
    deps=[], flags=[], note="Counts not attributed to specific cells in the prose; not traced."))

C.append(dict(
    id="BOARD_41_GUARD_CENSUS", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (board inventory); 'guard census fails if a consumed guard drops to zero' = verify_guard_usage.py over guard_usage_census.json",
    deps=[["script", "guard_usage_census.py", "writes guard_usage_census.json", R],
          ["script", "verify_guard_usage.py", "board row", R],
          ["script", "verify_all.py", "board runner (41/41 at that date)", R],
          ["script", "railed.py", "named as a codified rule with no call sites", R]],
    flags=[], note="Infrastructure statement; the 'live rail unflagged in the bridge arc' is not detailed or traced."))

C.append(dict(
    id="RECERT_INSTRUMENT_SOUND_GATE_D", trace_status="PARTIAL",
    verdict_statistic=("NO_RESOLVABLE_BANDWIDTH_BIAS_AT_THE_SCIENCES_OPERATING_POINT (recert_bias_surface.py compose): "
                       "Richardson-read relative bias of 1-<r~> against Gate D's exact truth (2/sqrt(pi))*eta on a "
                       "disordered perturbed lattice, n=4096, 16 reps, across eps/Delta 0.125-4.5; the 0.79% is Gate D's "
                       "1-sigma detectable_bias at that window (gate_resolution). The ~2e-5 absolute edge offset comes from "
                       "Stage 2a (recert_section_sweep.py, verdict FLATNESS_IS_AN_ARTIFACT_OF_THE_CENTRAL_WINDOW) as re-read "
                       "in RECERT_CORRECTIONS.md item 5."),
    deps=[["script", "derivflow/recert_bias_surface.py", "Stage 1; writes recert_bias_surface.json", R],
          ["function", "derivflow/recert_bias_surface.py:config", "", R],
          ["function", "derivflow/recert_bias_surface.py:read_arms", "raw and Richardson arms", R],
          ["function", "derivflow/recert_bias_surface.py:mu_s_quantile", "", R],
          ["calibrator", "knownanswer.py:exact_statistic", "Gate D truth 1-<r~> = (2/sqrt(pi)) eta", R],
          ["function", "knownanswer.py:perturbed_lattice", "", R],
          ["threshold", "knownanswer.py:detectable_bias", "1-sigma resolution (0.792%)", R],
          ["script", "derivflow/recert_section_sweep.py", "Stage 2a; centre_bias, outer_bias, edge_position", R],
          ["function", "derivflow/recert_section_sweep.py:section_idx", "has the clamp bug named in RECERT_CORRECTIONS item 6", R],
          ["unfolding", "derivflow/track0_iid_scaling.py:reference_cdf", "", R],
          ["statistic", "derivflow/track0_harness.py:rtilde", "", R],
          ["data", "derivflow/RECERT_CORRECTIONS.md", "items 1 and 5: |bias| < 0.79% statement; ~2e-5 absolute offset", R],
          BAR, CMP],
    flags=[["spacing_only", "derivflow/track0_harness.py:110", R,
            "the instrument certified is the 1-<r~> nearest-neighbour gap-ratio readout"]],
    note=("Gate D is the repo's own known-answer construction (knownanswer.py), not signal_gen/Phase 9, so the "
          "calibrator flag is not set. The '~2e-5 fixed absolute offset' reading is 'verified separately' in "
          "RECERT_CORRECTIONS.md with no committed generator found at the pin -> PARTIAL.")))

C.append(dict(
    id="RECERT_STAGE2B_INVALID_2C_PARKED", trace_status="PARTIAL",
    verdict_statistic=("Stage 2b: INVALID from recert_finite_seed.py compose (PREMISE P2 'the finite reference converges to "
                       "the limit' fails: limit_gap 14.96, fitted_exponent -0.58) -- the cell's premise, not its head. "
                       "Stage 2c: no code at the pin."),
    deps=[["script", "derivflow/recert_finite_seed.py", "Stage 2b; writes recert_finite_seed.json (verdict INVALID, runtime 25766 s)", R],
          ["function", "derivflow/recert_finite_seed.py:sc_sample", "finite semicircle seed", R],
          ["function", "derivflow/recert_finite_seed.py:sc_cdf", "", R],
          ["calibrator", "knownanswer.py:exact_statistic", "truth held exact", R],
          ["data", "derivflow/MORNING_2026_09_14.md", "Stage 2c parked: seven constructions (prose only)", R],
          BAR, CMP],
    flags=[["spacing_only", "derivflow/track0_harness.py:110", R, "1-<r~> readout"]],
    note=("The seven Stage 2c constructions and their failure taxonomy appear only in prose (MORNING_2026_09_14.md:98, "
          "EPISTEMIC_STATE.md:2547); no generator for them at the pin.")))

C.append(dict(
    id="RATE_SEED_DEPENDENT_SURVIVES_KSTAR", trace_status="TRACED",
    verdict_statistic=("SEPARATION_ROBUST_AND_SIGNIFICANCE_WINDOW_DEPENDENT_AT_EVERY_N (stage3c compose): C1 worst-over-n "
                       "(max-min)/mean of |k*_iid - k*_gue| across 15 window rules (5 k_lo x 3 upper rules) = 0.0625/0.0780/0.0614 "
                       "at n=1024/2048/4096 (bar <= 0.25). '5 sigma' = per-cell z_kstar = sep / bootstrap se (min 16.9 over 45 "
                       "cells); not a bar. Fits are F3 on the 16-replicate mean 1-<r~> ladder."),
    deps=[["script", "derivflow/stage3c_window_surface_alln.py", "writes stage3c_window_surface_alln.json", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:_one", "recovers flows at n=1024, 2048", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:fit_f3", "", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:kstar_of", "", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:mask", "window rule", R],
          ["script", "derivflow/stage3b_window_surface.py", "n=4096 surface, reproduced (P3)", R],
          ["data", "derivflow/stage3_commensurable_window.json", "banked n=4096 per-replicate curves", R],
          ["data", "derivflow/science_dense_grid.json", "the sealed science bank", R]] + DF + [BAR, CMP],
    flags=[SP_DF],
    note="The '6-8%' is C1's spread; '5 sigma under every rule' is read from z_kstar in the surface, not a sealed bar."))

C.append(dict(
    id="ZBETA_WINDOW_DIAGNOSTIC_NOT_RESULT", trace_status="TRACED",
    verdict_statistic=("Same stage3c cell: per-n z(beta) = |beta_iid - beta_gue| / hypot(cov se) at the sealed rule "
                       "(k_lo=1, sealed_1e-3) = 3.80 / 3.11 / 9.31; swing = max/min z(beta) over the 15 rules = 108.9 / 15.1 / "
                       "95.6 (C2: swing >= 3x at all 3 n). The covariance-based se is curve_fit absolute_sigma=True."),
    deps=[["script", "derivflow/stage3c_window_surface_alln.py", "per_n sealed_zbeta, swing", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:fit_f3", "", R],
          ["function", "derivflow/stage3c_window_surface_alln.py:mask", "", R],
          ["script", "derivflow/stage3d_error_model.py", "same surface under a bootstrap error model (WINDOW_SWING_SURVIVES_THE_CORRECT_ERROR_MODEL)", R],
          ["script", "derivflow/zbeta_correlated_error.py", "", R],
          ["script", "derivflow/stage3e_identifiability.py", "z(tau), z(beta) as marginals of one constraint (eigen)", R]] + DF + [BAR, CMP],
    flags=[SP_DF],
    note="'Section 4 of the paper now leads with the separation' is a paper-text fact (derivflow/paper), not checked."))

C.append(dict(
    id="TAU_OVERPARAM_F3_WRONG_IID", trace_status="TRACED",
    verdict_statistic=("TAU_IS_THE_OVERPARAMETERIZATION (stage3e compose): native F3 fit corr(tau,beta) from the covariance "
                       "= 0.982 (iid) / 0.994 (gue) at the sealed window; synthetic exact-F3 corr 0.992 -> 0.997 over 1.6 -> 22.5 "
                       "decades; GLS chi2/dof with across-k replicate covariance (shrink 0.05..0.4) iid 11.4 -> 5.7 vs OLS 3.76."),
    deps=[["script", "derivflow/stage3e_identifiability.py", "writes stage3e_identifiability.json", R],
          ["function", "derivflow/stage3e_identifiability.py:fit_native", "", R],
          ["function", "derivflow/stage3e_identifiability.py:fit_kstar", "", R],
          ["function", "derivflow/stage3e_identifiability.py:f3k", "", R],
          ["function", "errormodel.py:degeneracy_of", "", R],
          ["data", "derivflow/stage3_commensurable_window.json", "banked curves", R]] + DF + [BAR, CMP],
    flags=[SP_DF], note=""))

C.append(dict(
    id="KSTAR_CONSTRAINED_EIGENVECTOR_SEPARATION", trace_status="TRACED",
    verdict_statistic=("stage3e reparam: F3 refit in (lambda, beta, k*) gives corr(beta,k*) 0.316 (iid) / 0.522 (gue); eigen: "
                       "class difference projected on the constrained eigenvector of the pooled (tau,beta) covariance, "
                       "z = 50.94; Mahalanobis z = 54.70 (marginals z_tau 20.4, z_beta 9.31)."),
    deps=[["script", "derivflow/stage3e_identifiability.py", "", R],
          ["function", "derivflow/stage3e_identifiability.py:fit_kstar", "", R],
          ["function", "derivflow/stage3e_identifiability.py:kstar_from_native", "", R],
          ["function", "derivflow/stage3e_identifiability.py:fit_native", "", R]] + DF + [CMP],
    flags=[SP_DF], note=""))

C.append(dict(
    id="TWO_ERROR_MODELS_BRACKET", trace_status="PARTIAL",
    verdict_statistic=("No single verdict. Covariance understatement ~1.9x = sqrt(OLS chi2/dof 3.76) (verify_paper_numbers.py:220); "
                       "bootstrap cloud corr(tau,beta) 0.93 (iid sealed) .. 0.995 (gue k5-11) at B 400/2000/8000 from "
                       "stage3e bootstrap_cloud; 6.5x = covariance sigma_tau 0.643 / bootstrap 0.099 on the k=5..11 iid "
                       "window at n=4096 (RECERT_CORRECTIONS item 20). Selection by declared threshold in errormodel.shape_z."),
    deps=[["function", "errormodel.py:shape_z", "refuses without a declared degeneracy threshold; records both z's", R],
          ["function", "errormodel.py:degeneracy_of", "", R],
          ["script", "derivflow/stage3e_identifiability.py", "bootstrap_cloud", R],
          ["script", "derivflow/stage3d_error_model.py", "bootstrap vs covariance surface", R],
          ["script", "derivflow/paper/verify_paper_numbers.py", "recomputes the 1.9x and the 0.643 from banked curves", R],
          ["data", "derivflow/RECERT_CORRECTIONS.md", "items 14, 17, 20", R]],
    flags=[SP_DF],
    note=("errormodel.py:shape_z has no production caller at the pin (only verify_errormodel.py); degeneracy_of is "
          "used by stage3e and verify_paper_numbers. The 0.643 covariance sigma_tau is not in stage3e's JSON top level; "
          "it is said to be recomputed by verify_paper_numbers.py -> PARTIAL.")))

C.append(dict(
    id="BROCOT_PRIOR_ART_BERRY_TABOR", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (literature positioning)",
    deps=[["script", "cross_substrate/brocot_perAlpha.py", "the object positioned", R],
          ["data", "cross_substrate/BROCOT_LITERATURE_STATUS.md", "", R]],
    flags=[], note="No statistic."))

C.append(dict(
    id="BOSHERNITZAN_DYSON_THREAT_TESTED", trace_status="TRACED",
    verdict_statistic=("SATURATION_SURVIVES_GAP_ALPHABET_CONTROL (compose): C1 retention = |partial rho(D_Q, u | N_distinct)| / "
                       "|rho(D_Q, u)| = 0.6765/0.7028 = 0.963 at depth 8, where u = unbounded Brody q of the canonical "
                       "(2-98% trim, unit-mean) spacings of the FM partial spectrum, D_Q from brocot_perAlpha.json, N_distinct = "
                       "distinct raw spacings at tolerance tau (alphabet; median 12, tau-invariant over six decades)."),
    deps=[["script", "cross_substrate/brocot_gap_alphabet.py", "writes brocot_gap_alphabet.json (n=255 alphas)", R],
          ["function", "cross_substrate/brocot_gap_alphabet.py:partials", "", R],
          ["function", "cross_substrate/brocot_gap_alphabet.py:raw_spacings", "", R],
          ["function", "cross_substrate/brocot_gap_alphabet.py:n_distinct", "alphabet size", R],
          ["function", "cross_substrate/brocot_gap_alphabet.py:partial_corr", "", R],
          ["function", "cross_substrate/brocot_gap_alphabet.py:pearson_ci", "", R],
          ["unfolding", "cross_substrate/axes.py:canonical_spacings", "2-98% trim + unit-mean renorm", R],
          ["statistic", "cross_substrate/axes.py:I8_brody_q_unbounded", "u", R],
          ["function", "cross_substrate/axes.py:I8_brody_q", "P1 reproduction of banked bounded q", R],
          ["function", "$HOME/fmexplorer/brocot/phase3/partial_prediction.py:predict_partials", "EXTERNAL, not at the pin", R],
          ["data", "cross_substrate/brocot_perAlpha.json", "D_Q and banked q per alpha", R], BAR, CMP],
    flags=[["spacing_only", "cross_substrate/brocot_gap_alphabet.py:226", R,
            "the 'rigidity' side of the D_Q-rigidity relation is a Brody-q fit to the nearest-neighbour spacing marginal"]],
    note=("Prose says '343 spacings'; the code's spacing count per alpha is n_spacings_by_depth (not checked to equal 343). "
          "Script declares itself exploratory/unsealed.")))

C.append(dict(
    id="TWENTYONE_COMMIT_OVERSTATEMENTS", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (audit of commit messages; 21 items in derivflow/RECERT_CORRECTIONS.md; board 47 -> 54)",
    deps=[["data", "derivflow/RECERT_CORRECTIONS.md", "", R],
          ["script", "knownanswer.py", "construction-time guard", R],
          ["script", "spacings.py", "", R], ["script", "lineage.py", "", R], ["script", "errormodel.py", "", R],
          ["script", "derivflow/verify_declared_params.py", "", R]],
    flags=[], note="Discipline statement."))

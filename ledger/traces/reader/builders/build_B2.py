import json
R = "READER"
OUT = "/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B2.json"
C = []


def add(id, status, stat, deps, flags, note):
    C.append(dict(id=id, trace_status=status, verdict_statistic=stat,
                  deps=[[k, ref, n, R] for k, ref, n in deps],
                  flags=[[f, ev, R, eff] for f, ev, eff in flags], note=note))


# 1
add("HOLONOMY_PILOT_REGISTRY", "NOT_APPLICABLE",
    "none (registry of ruled orders as data; checker asserts consistency)",
    [("script", "holonomy/canonical.py:assert_canonical", "CANONICAL dict holds every ruled order; call sites assert through it"),
     ("script", "holonomy/verify_holonomy.py:chk", "live checker over the measured JSONs + registry"),
     ("data", "holonomy/COMMUTATOR_TABLE.md", "prose evidence table")],
    [], "Instrument/registry statement; no single statistic. Scope pairwise only (COMMUTATOR_TABLE.md:186).")

# 2
add("HOLONOMY_P1_UNFOLD_WINDOW", "TRACED",
    "Family-wise z of mean Delta Sigma^2(L) = Sigma^2(unfold_then_window) - Sigma^2(window_then_unfold) per (dial, L) cell on trended GUE (a=0.25, deg 5, 24 seeds) vs sealed continuum prediction (14/15 within z_fam); correctness ruling = mean |Sigma^2 - Sigma^2(truth-unfolded window)| per order (bias 0.09 vs 4.85 at dial 1.0/L20); zeta leg = compute_nns KS (poisson/goe/gue) under both orders on zeros_2000.npy (Delta KS ~5e-14).",
    [("script", "holonomy/run_p1.py:main", "COMMITTED GENERATOR of holonomy/p1_measured.json"),
     ("function", "holonomy/run_p1.py:synth_leg", "per seed: gen_trended_set -> p1_apply both orders -> sigma2_at; bias vs truth window; rtilde control; nns_ks_gue secondary"),
     ("function", "holonomy/transitions.py:gen_trended_set", "GUE truth-unfolded then warped by rho(x)=1+a sin(2pi x/ell)"),
     ("function", "holonomy/transitions.py:gen_gue_unfolded", "own complex-Gaussian GUE + analytic semicircle CDF (not signal_gen)"),
     ("unfolding", "holonomy/transitions.py:unfold_poly", "polyfit(x, 1..n, deg) -> polyval; the transition under test"),
     ("function", "holonomy/transitions.py:p1_apply", "central n_W ranks; unfold on full vs on window"),
     ("statistic", "holonomy/transitions.py:sigma2_at", "bridge/observer_b.sigma2_direct_1d"),
     ("function", "holonomy/transitions.py:rtilde", "<r~> control (halt tripwire)"),
     ("function", "holonomy/run_p1.py:zeta_leg", "RvM smooth count + per-set renorm (s.mean()) both orders; compute_nns KS banked for materiality"),
     ("function", "universality.py:compute_nns", "zeta-leg NNS class calls (gue/gue)"),
     ("threshold", "holonomy/run_p1.py:z_fam", "Bonferroni on two-sided k-sigma, sealed k_arc"),
     ("data", "holonomy/p1_prediction.json", "sealed continuum prediction (holonomy/predict_p1.py:predict)"),
     ("data", "holonomy/p1_measured.json", "measured cells"),
     ("data", "zeros_2000.npy", "zeta leg input"),
     ("script", "holonomy/resolve_arc.py:main", "lattice_h.resolve_pair -> arc_verdicts.json P1 ORDER_RULING_REQUIRED")],
    [], "Headline verdict rests on Sigma^2 differences (not spacing-only); only the zeta re-derivation uses NNS KS. Zeta leg renorm divides by one mean spacing after RvM unfolding (stationary after unfold; not flagged). Ruling recorded in holonomy/canonical.py CANONICAL['unfold_window_1d'].")

# 3
add("HOLONOMY_P2_REWEIGHT_EDGE", "TRACED",
    "Family-wise z of measured Delta K_inhom(r) (reweight-then-edge minus edge-then-reweight) vs sealed continuum prediction over the exp-gradient ladder to G=4.30 (max fam-z 2.16 vs z_fam 3.58); correctness vs K_true = pi r^2.",
    [("script", "holonomy/run_p2.py:main", "COMMITTED GENERATOR of holonomy/p2_measured.json"),
     ("function", "holonomy/transitions.py:sample_inhom_poisson", "lambda(x)=lam0 exp(beta x), thinning"),
     ("function", "holonomy/transitions.py:p2_apply", "both orders: fit_lambda_strips on full vs eroded domain"),
     ("function", "holonomy/transitions.py:fit_lambda_strips", "lambda-hat strip fit"),
     ("function", "holonomy/transitions.py:erode", "edge correction"),
     ("statistic", "holonomy/transitions.py:k_inhom_marks", "inhomogeneous K"),
     ("data", "holonomy/p2_prediction.json", "holonomy/predict_p2.py:main sealed prediction"),
     ("script", "holonomy/ownership_map.py:main", "census C3 (no live lambda-hat-estimating caller) -> STRUCTURAL_CLEAN materiality")],
    [], "Materiality STRUCTURAL_CLEAN rests on the ownership_map census classification, not a measurement.")

# 4
add("HOLONOMY_P3_WEIGHT_THIN", "TRACED",
    "Over 32 pre-drawn u-draws: sign of retained-count difference (nA-nB) vs sealed sign -1 (32/32; mean dcount -10,003 vs predicted -9,991); mean Delta F (pooled F of thinned randoms) per L in {0.1,0.5} deg vs family-wise threshold; MDD = max z_fam*sem <= sealed 0.01.",
    [("script", "holonomy/run_p3.py:main", "COMMITTED GENERATOR of holonomy/p3_measured.json"),
     ("function", "holonomy/transitions.py:thin_pre", "u-threading variant of survey/mask_kag.thin_to_data"),
     ("function", "holonomy/transitions.py:p3_keep_probs", "weighted vs count keep-rate normalisation"),
     ("function", "holonomy/p3_common.py:load_all", "D1 KAG randoms + nulls"),
     ("statistic", "holonomy/p3_common.py:pooled_F", "self-normalising F over tiles"),
     ("threshold", "holonomy/lattice_h.py:resolve_pair", "verdict lattice -> POINT_CHECK_CLEAN")],
    [], "Survey (2-D angular) dialect; no spacing statistic.")

# 5
add("HOLONOMY_OP1_SURROGATE_UNFOLD", "TRACED",
    "OP1: paired Delta Sigma^2(20) = Sigma^2(surrogate(unfold(x))) - Sigma^2(unfold(surrogate(x))) on trended GUE at dial 1.0 (+1.15 +- 0.23, z 4.9). Materiality: renewal-arm min Sigma^2 vs RIGID_GUE boundary (gue_mean + 2.5 sd) through longrange_discriminator (margin 1.4x|Delta| < k=3). Correctness: z of lensed renewal data vs matched-lens vs unlensed null bands (z -0.04 vs -0.32).",
    [("script", "holonomy/run_opt.py:op1", "COMMITTED GENERATOR of holonomy/opt_measured.json (OP1 leg)"),
     ("function", "holonomy/transitions.py:gen_trended_set", "substrate"),
     ("unfolding", "holonomy/transitions.py:unfold_poly", "lens"),
     ("statistic", "holonomy/transitions.py:sigma2_at", "Sigma^2(L)"),
     ("script", "holonomy/op1_materiality.py:main", "COMMITTED GENERATOR of op1_materiality.json; margin through the consumer module"),
     ("function", "cross_substrate/longrange_discriminator.py:_reference_ensembles", "GUE/Poisson reference bands (instrument_confound.gue_positions, Dumitriu-Edelman beta=2 tridiagonal)"),
     ("function", "cross_substrate/longrange_discriminator.py:wigner_renewal", "renewal decoy"),
     ("function", "cross_substrate/longrange_discriminator.py:longrange_stats", "Sigma^2 under deg-6 unfold lens"),
     ("script", "holonomy/op1_correctness.py:main", "COMMITTED GENERATOR of op1_correctness.json; matched vs mixed lens z"),
     ("threshold", "holonomy/canonical.py:assert_canonical", "registry ruling MATCHED_LENS / UNDER_RESOLVED")],
    [], "Statistic is Sigma^2 (long-range), not NNS. GUE reference here is instrument_confound.gue_positions, not signal_gen.make_beta_ensemble_eigenvalues, so calibrator flag not set.")

# 6
add("HOLONOMY_OP2_DISATTENUATE_POOL", "TRACED",
    "z = (mean paired Delta - delta_pred)/sem with sealed Jensen-gap delta_pred = rho*(1 - mean_g sqrt(Rxg Ryg)/sqrt(Rxbar Rybar)) on two synthetic groups (z 0.64).",
    [("script", "holonomy/run_opt.py:op2", "COMMITTED GENERATOR of holonomy/opt_measured.json (OP2 leg); delta_pred at run_opt.py:71, z at :95")],
    [], "Synthetic reliabilities; truth by construction.")

# 7
add("HOLONOMY_CENSUS_KAG", "TRACED",
    "Census: coverage = classified/enumerated over committed symbol list (53/53 = 1.000 vs 0.9 floor). KAG: worst relative Delta over exact-commutation nulls (1.5e-16 vs FP_TOL 1e-12).",
    [("script", "holonomy/ownership_map.py:main", "COMMITTED GENERATOR of ownership_map.json; coverage at ownership_map.py:215"),
     ("function", "holonomy/ownership_map.py:verify_enum", "each symbol must exist at its cited line"),
     ("script", "holonomy/kag_holonomy.py:main", "COMMITTED GENERATOR of kag_measured.json; worst rel delta at kag_holonomy.py:243"),
     ("function", "holonomy/kag_holonomy.py:null_1d", "exact-commutation null"),
     ("function", "holonomy/kag_holonomy.py:null_2d", ""),
     ("function", "holonomy/kag_holonomy.py:null_survey_dialect", ""),
     ("function", "holonomy/kag_holonomy.py:red_p1", "red demo (first construction inert under rank windowing, replaced)"),
     ("threshold", "holonomy/kag_holonomy.py", "FP_TOL = 1e-12 (line 33)")],
    [], "C4 'registered-unmeasured' at this point; later measured (C4_WINDOW_PROJECT_MATCHED).")

# 8
add("RIGIDGATE_CHARACTERIZED", "TRACED",
    "R1: relative deviation of GUE reference-band mean Sigma^2 from Mehta (sigma2_gue_analytic) and renewal (VAR_S_WIGNER*L) asymptotes. R2: margin_sigma = (mean renewal-decoy Sigma^2 - boundary)/sd_renewal and false_rigid_rate = P(renewal Sigma^2 <= gue_mean + 2.5*gue_sd) per config (n>=1200: 3.6-3.8 sigma, 0.000; n=343: 1.5 sigma, 0.035).",
    [("script", "rigidgate/run_gate.py", "COMMITTED GENERATOR of rigidgate/gate_measured.json (module-level, sections R1/R2)"),
     ("function", "rigidgate/gate_probe.py:bands", "gate's own reference ensembles via longrange_discriminator._reference_ensembles"),
     ("function", "cross_substrate/longrange_discriminator.py:_reference_ensembles", "GUE (instrument_confound.gue_positions) + Poisson poles, deg-6 lens"),
     ("function", "cross_substrate/instrument_confound.py:gue_positions", "Dumitriu-Edelman beta=2 tridiagonal + semicircle unfold"),
     ("function", "rigidgate/gate_probe.py:decoy_sample", "renewal decoy draws"),
     ("function", "cross_substrate/longrange_discriminator.py:wigner_renewal", "iid Wigner-surmise renewal decoy"),
     ("unfolding", "cross_substrate/longrange_discriminator.py:unfold_empirical", "deg-6 polynomial lens (via longrange_stats)"),
     ("statistic", "rigidgate/gate_probe.py:sigma2", "longrange_stats(...)['sigma2']"),
     ("threshold", "rigidgate/gate_probe.py:gue_boundary", "gue_mean + 2.5*gue_ensemble_sd"),
     ("calibrator", "rigidgate/gate_probe.py:sigma2_gue_analytic", "Mehta asymptote (analytic)"),
     ("calibrator", "rigidgate/gate_probe.py:sigma2_renewal_analytic", "renewal asymptote (analytic)"),
     ("data", "rigidgate/gate_measured.json", "")],
    [], "Sigma^2 gate, not NNS. Reference GUE is instrument_confound.gue_positions (not signal_gen.make_beta_ensemble_eigenvalues). The 'n=343 is the configuration the banked approximability rows use' link is prose, not computed here.")

# 9
add("RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE", "TRACED",
    "z = (Sigma^2(clock) - gue_mean)/gue_sd at config C-zeta; deployed_cell returns RIGID_GUE whenever Sigma^2 <= gue_mean + 2.5 sd (one-sided), so clock z=-5.09 -> RIGID_GUE; proposed rigid_cell splits HYPER_RIGID at z<-2.5.",
    [("script", "rigidgate/run_gate.py", "R3 extras: clock = np.arange(n) (run_gate.py:114)"),
     ("function", "rigidgate/proposed_rule.py:deployed_cell", "replicates deployed one-sided rule"),
     ("function", "rigidgate/proposed_rule.py:rigid_cell", "proposed two-sided split"),
     ("function", "rigidgate/gate_probe.py:bands", "reference band"),
     ("statistic", "rigidgate/gate_probe.py:sigma2", ""),
     ("function", "cross_substrate/longrange_discriminator.py:longrange_verdict", "deployed _judge (one-sided RIGID branch, now with HYPER_RIGID)"),
     ("script", "rigidgate/kag_gate.py:main", "HYPER_RIGID arm can fire (clock must trip it)")],
    [], "Prose calls the clock 'a banked zoo calibrator'; in code it is np.arange(n) built inline, not read from signal_gen/calibrator_panel, so the calibrator flag is not set.")

# 10
add("DELTA3_GROWTH_FIX_NOT_CANDIDATE", "PARTIAL",
    "FP(GOE) = fraction of 14 GOE draws whose Delta_3 increment (short and long lever) passes the GUE-derived growth threshold (14/14 = 1.00) at n=343/1200 (delta3_short_lever.py) and n=2000 (delta3_n2000_confirm.json).",
    [("script", "rigidgate/delta3_short_lever.py:main", "COMMITTED GENERATOR of delta3_short_lever.json (N_GRID; long/short levers, FN, SNR, FP_goe)"),
     ("function", "rigidgate/delta3_short_lever.py:d3_pair", "Delta_3 at two L (lever)"),
     ("function", "rigidgate/delta3_short_lever.py:sample", ""),
     ("function", "lcap/policy.py:goe_positions", "real-symmetric GOE + semicircle unfold"),
     ("function", "rigidgate/gate_probe.py:delta3", "longrange_stats delta3 under deg-6 lens"),
     ("function", "rigidgate/proposed_rule.py:delta3_growth_diagnostic", "growth z (reported, not gated)"),
     ("data", "rigidgate/delta3_n2000_confirm.json", "n=2000 FP_goe 1.0 k=14 n=14 both levers; NO writer at the pin")],
    [], "The n=2000 confirmation file (commit 967fd6d) has no committed generator at the pin ('targeted 14-draw run after the full sweep timed out'); n=343/1200 come from delta3_short_lever.py. The 'Berry saturation 5.99 vs matched-L 40' clause not traced.")

# 11
add("SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF", "TRACED",
    "R3: Sigma^2 of the marginal-exact antithetic decoy family over f grid and bisected f* where it crosses the RIGID_GUE boundary; NNS identity check ks_gue(cumsum(s)) == ks_gue(cumsum(antithetic_order(s))) on the same draw.",
    [("script", "rigidgate/run_gate.py", "R3 section (run_gate.py:84-123)"),
     ("function", "rigidgate/gate_probe.py:antithetic_renewal", "permute Wigner spacings, f = shuffled fraction"),
     ("function", "rigidgate/gate_probe.py:antithetic_order", "large-small alternation; multiset preserved"),
     ("function", "rigidgate/gate_probe.py:wigner_spacings", "iid Wigner surmise via _C_GRID/_S_GRID"),
     ("function", "rigidgate/gate_probe.py:ks_gue_of", "universality.compute_nns ks_gue"),
     ("statistic", "rigidgate/gate_probe.py:sigma2", ""),
     ("threshold", "rigidgate/gate_probe.py:gue_boundary", "")],
    [], "RG-ADD-1..5 self-corrections live in rigidgate/patch_addenda*.py (seal patches), not traced.")

# 12
add("C4_WINDOW_PROJECT_MATCHED", "TRACED",
    "Per tile size: z of measured membership-difference fraction q vs continuum prediction q(tile) = |A_sky XOR A_plane|/|A_sky| by quadrature (q ~ 0.79 theta^2; z +0.90/+0.77/+1.39 at 10/20/30, tile-5 z +5.57); statistic leg Delta F(L) under matched ordering via cells_F.",
    [("script", "holonomy/run_c4.py", "COMMITTED GENERATOR of holonomy/c4_measured.json (module-level)"),
     ("function", "holonomy/run_c4.py:order_A", "cut in (ra,dec) then gnomonic"),
     ("function", "holonomy/run_c4.py:order_B", "project then cut in plane"),
     ("function", "holonomy/run_c4.py:F_of", "survey estimators.cells_F"),
     ("function", "holonomy/predict_c4.py:q_symmetric_difference", "sealed quadrature prediction (NQ dependence = the tile-5 artifact)"),
     ("data", "holonomy/c4_prediction.json", ""),
     ("threshold", "holonomy/lattice_h.py:resolve_pair", "MATCHED / NO_TRUTH_BY_CONSTRUCTION")],
    [], "The tile-5 'quadrature artifact' demonstration (NQ 3000->24000) is described in COMMUTATOR_TABLE.md; not checked whether a committed generator reruns predict_c4 at higher NQ.")

# 13
add("HOLONOMY_ADD7_ATTRIBUTION_REFUTED", "TRACED",
    "T1 in-sample mean |z| (trend vs trend+absorption) over 15 cells; T2 dial-flatness chi^2 of trend-only residuals at fixed L (122.5/4 dof); T3 OOS mean |z| at dials 1.5, 3.0. Absorption term A_O(L) magnitude 0.003-0.027 vs residual +0.224.",
    [("script", "holonomy/predict_p1_absorption.py:main", "COMMITTED GENERATOR of p1_absorption.json (parameter-free derivation)"),
     ("function", "holonomy/predict_p1_absorption.py:absorption", "A_O(L) from LS projector"),
     ("function", "holonomy/predict_p1_absorption.py:sigma2_gue", "analytic GUE number variance for C(u,u')"),
     ("function", "holonomy/predict_p1_absorption.py:projector_rows", ""),
     ("script", "holonomy/run_p1_absorption_test.py", "COMMITTED GENERATOR of p1_absorption_test.json (module-level T1/T2/T3)"),
     ("function", "holonomy/transitions.py:p1_apply", ""),
     ("statistic", "holonomy/transitions.py:sigma2_at", "")],
    [], "'~80x too small' is the ratio of the residual (+0.224) to the term (prose arithmetic).")

# 14
add("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR", "TRACED",
    "Per polynomial degree (5..15) at dial 2.0: residual = measured Delta Sigma^2 - continuum prediction; verdict UNDER_ORDERED_ESTIMATOR when deg 5 alone fails and all higher-degree residuals are within 3 sem; ridge stage B: held-out deg 7/11 ridge centroids vs sealed stage-A predictions.",
    [("script", "holonomy/p1_degree_diagnostic.py:main", "COMMITTED GENERATOR of p1_degree_diagnostic.json; verdict string at p1_degree_diagnostic.py:125, 3-sem test at :116"),
     ("function", "holonomy/p1_degree_diagnostic.py:predict", "continuum prediction per degree"),
     ("function", "holonomy/condfit.py:fit_eval", "conditioned polyfit (repair of np.polyfit Vandermonde ill-conditioning)"),
     ("function", "holonomy/transitions.py:gen_gue_unfolded", ""),
     ("function", "holonomy/transitions.py:p1_apply", ""),
     ("script", "holonomy/ridge_stageA.py:main", "seals ridge(deg) predictions for deg 7/11"),
     ("function", "holonomy/ridge_stageA.py:measure", ""),
     ("script", "holonomy/ridge_stageB.py:main", "held-out degree test"),
     ("data", "holonomy/p1_straddle_law.json", "failure surface 3 deg x 10 dials (holonomy/p1_straddle_law.py:main)")],
    [], "COMMUTATOR_TABLE.md itself scopes the 403x figure to the dial-2.0 column only (deg 9 fails at dial 4.0/6.0); the claim text states it without that scope. 'Slope 1/2, offset open' grading from ridge_stageB criteria.")

# 15
add("HOLONOMY_P1_LAW_OOS_CONFIRMED", "TRACED",
    "T3: per cell at dials 1.5 and 3.0 (fresh seeds), z of measured Delta Sigma^2 vs sealed trend-only P1 prediction (6/6 |z| <= 1.51).",
    [("script", "holonomy/run_p1_absorption_test.py", "T3 out-of-sample block (OOS = [1.5, 3.0], line 106)"),
     ("function", "holonomy/predict_p1.py:predict", "sealed continuum prediction"),
     ("function", "holonomy/transitions.py:gen_trended_set", ""),
     ("statistic", "holonomy/transitions.py:sigma2_at", ""),
     ("data", "holonomy/p1_absorption_test.json", "")],
    [], "")

# 16
add("FULLSEQ_BRIEF_DRAFTED", "NOT_APPLICABLE", "none (brief)",
    [("data", "FULL_SEQUENCE_BRIEF.md", "design document")], [],
    "Method statement; the run is FULLSEQ_HIGHER_ORDER_MEASURED.")

# 17
add("ESTIMAND_PER_REALIZATION_POLICY", "TRACED",
    "Lens-deployment rejection now on the per-realization arm (decoy_false_rigid) alone; pole_sep = mean Sigma^2_Poisson / mean Sigma^2_GUE (ratio of ensemble means) demoted to diagnostic. Fitter certification: per-realization sd across 12 seeds <= gap_to_nearest/5 and not railed.",
    [("function", "cross_substrate/longrange_discriminator.py:validate_rate_unfold", "pole_sep at :412, sep_collapsed :414, demotion note :418-427"),
     ("script", "cross_substrate/validate_fitters.py:main", ""),
     ("function", "cross_substrate/validate_fitters.py:reliability_arm", "per-realization arm"),
     ("function", "cross_substrate/validate_fitters.py:_nearest_gap", ""),
     ("data", "lcap/ESTIMAND_CENSUS.md", "Instances 1 and 2")],
    [], "Policy statement with code-level repair; 'INADEQUATE' label not located.")

# 18
add("ESTIMAND_OWN_ARM_TWO_DEFECTS", "TRACED",
    "validate_fitters reliability arm: sd of fitter estimates across 12 seeds; _railed() marks values at a bound with sd <= _RAIL_SD_TOL as UNCERTIFIABLE_RAILED (censoring, not precision); rail guard scoped so GOE rho at its bound is not over-fired.",
    [("function", "cross_substrate/validate_fitters.py:reliability_arm", ""),
     ("function", "cross_substrate/validate_fitters.py:_railed", "zero scatter at a bound = censoring"),
     ("function", "cross_substrate/axes.py:I8_brody_q", "bounded Brody [0,1]"),
     ("function", "cross_substrate/axes.py:I9_berry_robnik_rho", ""),
     ("function", "cross_substrate/validate_fitters.py:sample_goe", "inverse-sample from universality.nns_cdf_goe (surmise, not signal_gen)"),
     ("function", "cross_substrate/validate_fitters.py:_inverse_sample", "")],
    [], "Fitters are validated on iid spacings drawn from the surmise CDFs, not on make_beta_ensemble_eigenvalues.")

# 19
add("LCAP_CAPS_FP_BINDING", "TRACED",
    "Per (n, L): FP = fraction of 60 GOE draws with Sigma^2 inside [gue_mean +- 2.5 gue_sd] of a disjoint 60-draw GUE reference; FN = fraction of 60 test-GUE draws outside; admissible iff bootstrap p95 of both <= 0.05. n=343 FP 0.32-0.90; only admissible cell n=2000/L=5; matched_L = clip(0.02n,5,50).",
    [("script", "lcap/policy_rederive60.py:main", "COMMITTED GENERATOR of lcap/policy_rederive60.json"),
     ("function", "lcap/policy_rederive60.py:sigma2_curves", ""),
     ("function", "lcap/policy_rederive60.py:rates", "FP/FN"),
     ("function", "lcap/policy_rederive60.py:cap_hardmax", ""),
     ("function", "lcap/policy_rederive60.py:cap_smooth", ""),
     ("function", "lcap/policy.py:goe_positions", "real-symmetric GOE + semicircle unfold"),
     ("function", "cross_substrate/instrument_confound.py:gue_positions", "via gate_probe G.gue_positions"),
     ("statistic", "rigidgate/gate_probe.py:sigma2", "deg-6 lens"),
     ("threshold", "lcap/RELIABILITY_THRESHOLDS.md", "FP<=0.05 and FN<=0.05 at bootstrap p95"),
     ("function", "lcap/census_n_column.py:matched_L", "default scale policy 40/24/6.9")],
    [], "'8x or more above' = matched_L(2000)=40 vs admissible L=5 (prose arithmetic).")

# 20
add("BROCOT_SETTLED_N343_MORE_DATA", "PARTIAL",
    "Admissibility table of lcap/policy_rederive60.json (only n=2000/L=5 admissible; n=343 inadmissible at every L) plus LC-ADD-1 n-dependent discrimination cap from lcap/policy_n_dependence.py.",
    [("script", "lcap/policy_rederive60.py:main", "admissible cells"),
     ("script", "lcap/policy_n_dependence.py:main", "LC-ADD-1: discrimination cap at substrate's own n"),
     ("function", "lcap/policy_n_dependence.py:discrimination_L_at", ""),
     ("data", "rigidgate/delta3_n2000_confirm.json", "Delta_3 alternative rejected (no generator at pin)")],
    [], "'Not rescuable by re-analysis' and 'n>=2000 reachable only by raising FM index' are reasoning, not computed; resolution is in commit 967fd6d's message and cross_substrate/PROGRESS_REPORT.md.")

# 21
add("FULLSEQ_HIGHER_ORDER_MEASURED", "TRACED",
    "S2: per admissible ordering, Delta(sigma) = mean over seeds of Sigma^2(L_STAT) after the ordering minus after the reference ordering; S1: H = measured Delta - first-order sum of pairwise commutators (H up to +0.785, z 10.0); S3 kill: Delta_max / sd(reference Sigma^2) vs sealed threshold (2.32 sigma vs 0.201).",
    [("script", "fullseq/run_fullseq.py", "COMMITTED GENERATOR of fullseq/fullseq_measured.json (module-level S0-S4)"),
     ("function", "fullseq/run_fullseq.py:gue_unfolded", "own complex GUE + semicircle unfold"),
     ("function", "fullseq/run_fullseq.py:substrate", ""),
     ("function", "fullseq/run_fullseq.py:dials", "S0 dial propagation"),
     ("function", "fullseq/transitions_1d.py:apply_sequence", "T1 window, T2 unfold, T3 thin, T4 rescale, T5 pool"),
     ("unfolding", "fullseq/transitions_1d.py:t2_unfold", "deg-6 polynomial"),
     ("function", "fullseq/transitions_1d.py:t5_pool", ""),
     ("statistic", "fullseq/transitions_1d.py:sigma2", ""),
     ("function", "fullseq/transitions_1d.py:rtilde", "control"),
     ("threshold", "fullseq/prereg_sealed.json", "kill_criterion.threshold_sigma (fullseq/seal_prereg.py)")],
    [], "Sigma^2-based, not NNS. Sub-additivity headline from this sample retracted separately (subadditivity_test.py).")

# 22
add("FULLSEQ_SATURATION_MECHANISM", "PARTIAL",
    "Over the exhaustive admissible orderings: orderings with significant H < 0 (super-additive) and their UNFOLD (T2) slot; measured Delta of those orderings (~ -3.20).",
    [("script", "fullseq/subadditivity_test.py:main", "COMMITTED GENERATOR of fullseq/subadditivity.json (H per ordering, all 52+ orderings)"),
     ("function", "fullseq/subadditivity_test.py:inversions", ""),
     ("function", "fullseq/transitions_1d.py:apply_sequence", ""),
     ("statistic", "fullseq/transitions_1d.py:sigma2", ""),
     ("script", "fullseq/regime_law.py:main", "post-hoc two-regime law built on the mechanism (docstring states 'UNFOLD last or second-to-last ... pinned at ~ -3.20')")],
    [], "The 'all 10 place UNFOLD last or second-to-last' tally and the -3.20 pin are read off subadditivity.json in prose (RESULTS_FULLSEQ.md, regime_law.py docstring); no generator emits the tally. Text at line 2258 rephrases as 'UNFOLD after POOL', a different condition.")

# 23
add("FULLSEQ_SURVEY_SIDE_CELL_MARGIN", "PARTIAL",
    "smallest banked survey margin (0.0624 F) / (sum of pairwise bounds C4+P3 = 0.00361 F x worst measured underestimate factor 6.9) = 2.5x.",
    [("script", "fullseq/survey_side_cell.py:main", "COMMITTED GENERATOR of survey_side_cell.json; emits margin_over_bound = 17.29 (pre-retraction)"),
     ("data", "fullseq/survey_side_cell.json", "pairwise_bounds_F, smallest_banked_margin_F"),
     ("data", "fullseq/subadditivity.json", "source of the 6.9x underestimate factor")],
    [], "Code emits 17x; the 2.5x re-reading (0.00361 x 6.9 = 0.0249 vs 0.0624) is prose arithmetic in RESULTS_FULLSEQ.md:158-161 with no generator.")

# 24
add("FULLSEQ_UNFOLD_AFTER_POOL_RISK", "PARTIAL",
    "Fraction of orderings with H <= 0 among those with T2 (UNFOLD) after T5 (POOL) vs before: 55%/50% vs 13% across run 1 (n=1600) and run 2 (n=2400, fresh seeds).",
    [("script", "fullseq/subadditivity_test.py:main", "per-ordering H"),
     ("script", "fullseq/regime_law.py:main", "run 1 (n=1600 seeds 0-23) and run 2 (n=2400 seeds 700-723) via measure()"),
     ("function", "fullseq/regime_law.py:measure", ""),
     ("script", "fullseq/verify_fullseq.py", "checker recomputes the after/before H<=0 fractions from subadditivity.json (lines 76-84) and asserts after > 2x before")],
    [], "The 55%/50%/13% figures are not written by a generator; verify_fullseq.py recomputes only the subadditivity.json fraction and asserts a ratio, not the stated rates.")

# 25
add("ESTIMAND_CENSUS_CLOSED", "NOT_APPLICABLE",
    "none (census of code sites; detector self-test 1 of 2)",
    [("data", "lcap/ESTIMAND_CENSUS.md", "census record; per-site judgments")],
    [], "Method/census statement. The AST detector that was self-tested (1 of 2 known positives) has no committed script located at the pin.")

# 26
add("DERIVFLOW_NOT_DERIVABLE_STRUCTURAL", "PARTIAL",
    "Worst relative residual |e~_j(flowed) - e~_j(seed)| / scale over 42 (n, seed, k) cells of the root-differentiation flow (6.8e-10, PASS < 1e-9); verdict NOT_DERIVABLE argued from invariant constant (2.6e-14) vs measured statistic moving 4,492x.",
    [("script", "derivflow/cumulant_gate.py:run", "COMMITTED GENERATOR of derivflow/cumulant_gate.json; worst_rel_residual 6.816e-10"),
     ("function", "derivflow/cumulant_gate.py:e_tilde", "normalized elementary symmetric coefficients"),
     ("function", "derivflow/track0_harness.py:diff_step", "one differentiation step of the root flow"),
     ("data", "derivflow/DERIVABILITY_MEMO.md", "the 2.6e-14 / 4,492x argument (lines 38-44)")],
    [], "Gate seeds are iid uniform, Hermite roots and a lattice (cumulant_gate.py:76-80), not GUE as the substrate label says. The 2.6e-14 invariance at n=4096 and the 0.366 -> 8.15e-5 (4,492x) movement of the measured statistic have no located generator; they appear in DERIVABILITY_MEMO.md:41-43 and ROADMAP.md:466.")

# 27
add("RIGIDGATE_RATE_ANNOTATIONS", "TRACED",
    "Clopper-Pearson 95% interval (boundary_rate.interval/classify) for each denominator-less banked boundary rate, with n recovered from the generators' sealed draw counts.",
    [("script", "rigidgate/annotate_rates.py:main", "COMMITTED GENERATOR of rigidgate/rate_annotations.json"),
     ("function", "rigidgate/annotate_rates.py:collect", ""),
     ("function", "boundary_rate.py:classify", "informative/uninformative call"),
     ("function", "boundary_rate.py:interval", "Clopper-Pearson, ALPHA 0.05")],
    [], "'22 of 41' denominator count comes from the boundary-rate sweep, not traced here.")

# 28
add("NEAREST_CONFUSABLE_SETS_REQUIREMENT", "NOT_APPLICABLE", "none (TOOLKIT rule)",
    [("data", "TOOLKIT.md", "positive rule")], [], "Discipline statement.")

# 29
add("LCAP_AQ_FLOOR_ONE_SIDED", "TRACED",
    "floor = 95th percentile of peak normalized RF a_q amplitude (max rf_amplitude_q_normalized over q>=2 from joint_q_profile) across the no-period calibrator classes (6.098); detection rate = fraction of _gen_periodic(period 7) trains with a_q at q=7 >= floor, swept over jitter and train length (plateau 0.90; CP on 36/40).",
    [("script", "cross_substrate/aq_floor_sweep.py:main", "COMMITTED GENERATOR of cross_substrate/aq_floor_sweep.json"),
     ("function", "cross_substrate/aq_floor_sweep.py:detection_rate", ""),
     ("function", "cross_substrate/rf_decoy_battery.py:run_ground_truth_and_decoy", "returns the floor"),
     ("calibrator", "cross_substrate/rf_decoy_battery.py:calibrate_floor", "95th pct over CALIBRATORS minus KNOWN_PERIODS classes"),
     ("calibrator", "calibrator_panel.py", "STATIONARY_CALIBRATORS (beta=1/2/4 via signal_gen.make_beta_ensemble_eigenvalues, poisson, zeta_first_400, uniform_jitter, ...)"),
     ("function", "cross_substrate/rf_decoy_battery.py:aq_profile", "joint_q_profile(t, q_max) -> peak rf_amplitude_q_normalized"),
     ("function", "cross_substrate/rf_decoy_battery.py:aq_at", ""),
     ("function", "arithmetic_toolkit.py:joint_q_profile", "RF a_q per q band"),
     ("function", "extractor_distinctness.py:_gen_periodic", "periodic_q7 generator (imported via calibrator_panel)")],
    [("joint_q_profile", "cross_substrate/rf_decoy_battery.py:109", "the a_q amplitude and the floor both come from joint_q_profile's rf_amplitude_q_normalized"),
     ("calibrator", "calibrator_panel.py:61", "the floor is the 95th percentile over no-period calibrator classes that include make_beta_ensemble_eigenvalues GOE/GUE/GSE (rf_decoy_battery.py:166 iterates CALIBRATORS = STATIONARY_CALIBRATORS + rigid_grid)")],
    "Note (from the claim): the sweep script's verdict string is itself wrong and the raw JSON keeps it. 'Miss rate up to 24%' is the CP upper bound on 36/40 (prose). Calibrator inputs are unit-mean event sequences, not physical time, so rf_physical_time not set.")

# 30
add("ONESIDED_DETECTORS_NOT_GREPPABLE", "NO_CODE",
    "known-positive self-test of two syntactic one-sidedness detectors (both failed)",
    [("data", "gate_census/GATE_CENSUS.md", "line 4: 'the syntactic sweep for that failed its own known-positive self-test twice'"),
     ("data", "cross_substrate/PROGRESS_REPORT.md", "line 770")],
    [], "No committed detector script or self-test generator located at the pin; the result appears only in prose (GATE_CENSUS.md:4, PROGRESS_REPORT.md:770). boundary_rate.py (cited) is the CP-interval module, not a detector.")

# 31
add("INVARIANCE_DUAL_GRID_GUARD", "TRACED",
    "dual_grid_statistic on the deg-13 ridge centroid over GRID_A (skips dial 5.0) vs GRID_B: fires with the raw ill-conditioned polyfit prediction (sensitivity 1/1), stays quiet with the conditioned prediction (specificity 1/1).",
    [("script", "holonomy/invariance_demo.py:main", "COMMITTED GENERATOR of holonomy/invariance_demo.json"),
     ("function", "holonomy/invariance_demo.py:measure_row", ""),
     ("function", "holonomy/invariance_demo.py:pred", "raw vs conditioned"),
     ("function", "holonomy/invariance_demo.py:centroid", ""),
     ("function", "invariance.py:dual_grid_statistic", "the guard"),
     ("function", "holonomy/condfit.py:fit_eval", "conditioned fit")],
    [], "n=1 each side.")

# 32
add("CLASSIFY_ARGMIN_NO_NULL", "TRACED",
    "For each synthetic spacing set (n=2000, unit-mean): _classify best = argmin(KS to Poisson/GOE/GUE Wigner surmise); best_ks vs KS critical 1.63/sqrt(n) at alpha 0.01. Clock (all spacings 1) -> GUE with best_ks 0.533 = 15x critical.",
    [("script", "gate_census/gate1_specificity.py", "module-level; prints table (no JSON written)"),
     ("function", "arithmetic_toolkit.py:_classify", "argmin over three surmises; no rejection branch (lines 105-114)"),
     ("function", "universality.py:nns_cdf_gue", "analytic surmise CDFs"),
     ("threshold", "gate_census/gate1_specificity.py", "crit = 1.63/sqrt(n) at line 39"),
     ("data", "gate_census/GATE_CENSUS.md", "table lines 35-43")],
    [("spacing_only", "gate_census/gate1_specificity.py:36", "the verdict is the NNS argmin/KS of _classify on a spacing array")],
    "Prose says '7/7 non-members'; the script's cases are 6 non-members plus one true Poisson member (gate1_specificity.py:19-28), and its printed tally n_labelled counts all 7 inputs. '93 files' dependency count not traced.")

# 33
add("GATE_CENSUS_754_OVERCLAIMED", "TRACED",
    "Over banked records carrying ks_p/ks_o/ks_u and n: count with best_ks = min(ks_p,ks_o,ks_u) >= 0.09 ('no better than uniform non-member through _classify') = 754 of 1655; >= 0.334 (bimodal) = 45. Q3 is a proof from argmin form.",
    [("script", "gate_census/sweep_rejected_fits.py:main", "COMMITTED GENERATOR of gate_census/rejected_fits.json; arithmetic on stored KS values"),
     ("function", "gate_census/sweep_rejected_fits.py:scan_obj", ""),
     ("function", "gate_census/sweep_rejected_fits.py:crit", "KS critical (significance tier, discarded)"),
     ("threshold", "gate_census/gate1_specificity.py", "tier thresholds = non-member best_ks through _classify (uniform 0.091, lognormal 0.104, bimodal 0.334)"),
     ("function", "arithmetic_toolkit.py:_classify", "producer of the banked ks_* triples"),
     ("data", "gate_census/rejected_fits.json", "")],
    [("spacing_only", "arithmetic_toolkit.py:110", "the swept quantity is the NNS KS triple ks_p/ks_o/ks_u that _classify stores")],
    "The 0.09 tier was later superseded by 0.0629 (calibrate_fitpoor.py), moving 754 -> 936 (GATE_CENSUS.md:90-98); the claim quotes the superseded 754. 'No stated finding rests on a bad label' is a judgment, not computed.")

# 34
add("ONESIDED_9_OF_11_CLASSIFIERS", "TRACED",
    "Mechanical verdict per distinct def-extractable classifier implementation against sealed Q1-Q4 criteria; count with no rejection region or unrecorded complementary rate = 9 of 11 (prediction 4-6).",
    [("script", "gate_census/run_sweep.py", "COMMITTED GENERATOR of gate_census/sweep_table.json (module-level)"),
     ("function", "gate_census/run_sweep.py:judge", "code-feature -> verdict mapping (DECLARED, not sealed)"),
     ("function", "gate_census/run_sweep.py:body", ""),
     ("data", "gate_census/TRIAGE_CRITERIA_SEALED.md", "sealed questions and prediction"),
     ("data", "gate_census/SWEEP_TRIAGE_TABLE.md", ""),
     ("script", "gate_census/measure_copy_dedup.py", "the 11 distinct implementations")],
    [], "Denominator is 11 distinct def-extractable implementations, not the 21 decision sites (GATE_CENSUS.md:189).")

# 35
add("ARGMIN_COPIES_C3_RECONCILIATION", "TRACED",
    "Normalised-content hash of each site's classifier body: sites_checked 19, bodies_found 15, N_distinct 11; migration_may_begin() raises while the ordering condition is unmet.",
    [("script", "gate_census/measure_copy_dedup.py", "COMMITTED GENERATOR of gate_census/copy_dedup.json (module-level)"),
     ("function", "gate_census/measure_copy_dedup.py:strip_comments", ""),
     ("function", "gate_census/measure_copy_dedup.py:body", ""),
     ("function", "gate_census/c3_rulings.py:migration_may_begin", "raises"),
     ("function", "gate_census/c3_rulings.py:guard_decision", "ruling R-series as code")],
    [], "19 files checked but only 15 bodies extracted; the 11 is over the 15 (copy_dedup.json).")

# 36
add("KS_PVALUES_COMPUTED_NEVER_COMPARED", "PARTIAL",
    "COMPUTED_UNUSED axis: quantities assigned/returned but never compared, per decision site (KS p-values at run_phase4, run_analytical_nns, run_per_pll_nns, universality.compute_nns = 4 of 15).",
    [("script", "gate_census/c3_divergence_inventory.py", "COMMITTED GENERATOR of c3_divergences.json; D2 COMPUTED_UNUSED over def sites (run_phase4 pv_o/pv_p/pv_u)"),
     ("function", "gate_census/c3_divergence_inventory.py:analyse", ""),
     ("script", "gate_census/c3_inline_inventory.py:main", "COMMITTED GENERATOR of c3_inline_divergences.json; the inline sites (run_analytical_nns, run_per_pll_nns, universality)"),
     ("function", "gate_census/c3_inline_inventory.py:computed_unused_names", ""),
     ("data", "gate_census/C3_DIVERGENCE_DOCKET.md", "Ruling 3 adjudication")],
    [], "The 4-of-15 tally is assembled by adjudication (Ruling 3, GATE_CENSUS.md:197) across two inventories; c3_divergences.json alone lists ks_* (statistics, not p-values) as computed-unused at 9 def sites and pv_* only at run_phase4. Denominator 15 not reconciled in code here.")

# 37
add("BRODY_Q_RAIL_BRENT_TERMINAL", "PARTIAL",
    "Fraction of banked bounded I.8_brody_q values within TOL 1e-3 of the lower bound 0 (15,174 / 20,558 = 73.8%), with distinct-value count among them; bit-identical value 6.610696135189609e-05.",
    [("script", "bounded_census/measure_rails.py", "COMMITTED GENERATOR of bounded_census/rail_fractions.json (n 20,558, near-lo 73.8%)"),
     ("script", "gate_census/rail_concentration.py:main", "COMMITTED GENERATOR of rail_concentration.json (per-file concentration)"),
     ("function", "cross_substrate/axes.py:I8_brody_q", "minimize_scalar bounds (0,1), method bounded, xatol 1e-4 (axes.py:160-161): the source of the rail"),
     ("data", "bounded_census/rail_fractions.json", "")],
    [], "The terminal-step provenance tests (vary xatol 1e-3..1e-6; move lower bound; three clustered draws identical) are reported in GATE_CENSUS.md:362-385 with no committed generator located at the pin.")

# 38
add("RAIL_IS_PILEUP_NOT_PROXIMITY", "TRACED",
    "Distinct-value ratio among near-bound banked values (distinct = len({round(x,15)}) / n_near): brody_q 4/15,174 = 0.0003 vs berry_robnik_rho 7,319/7,328 = 0.9988.",
    [("script", "bounded_census/measure_rails.py", "distinct-ratio rule at measure_rails.py:98-99"),
     ("script", "bounded_census/discriminator_redpath.py", "applies the discriminator to every classified site (red path)"),
     ("data", "bounded_census/RESULTS_C1.md", ""),
     ("function", "cross_substrate/axes.py:I9_berry_robnik_rho", "")],
    [], "Rule adopted after the distance-only pass (RESULTS_C1.md states this provenance).")

# 39
add("BROCOT_PERCLASS_RHO_NOT_ERRORBARRED", "TRACED",
    "Spearman rho(Lagrange rank, Brody q) over 9 class representatives (-0.909), bootstrap CI; within-class RMS sd of q (0.192) vs between-class sd (0.217) from prepended-CF class members; class-mean swap.",
    [("script", "cross_substrate/brocot_within_class.py", "COMMITTED GENERATOR of brocot_within_class.json"),
     ("function", "cross_substrate/brocot_within_class.py:prepend_cf", "class members by prepending CF terms"),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL (~/fmexplorer/brocot, not in the legacy tree): FM partial frequencies"),
     ("function", "cross_substrate/axes.py:canonical_spacings", "phase35a.unfold_rotnum.spacings: 2-98% trim + unit-mean renorm"),
     ("statistic", "cross_substrate/axes.py:I8_brody_q", "bounded Brody q of NNS")],
    [("spacing_only", "cross_substrate/axes.py:149", "q is the bounded Brody fit to nearest-neighbour spacings of the partial frequencies")],
    "predict_partials is imported from the separate brocot repo, so the substrate generator is outside the pin.")

# 40
add("BROCOT_PER_ALPHA_RESOLVED", "TRACED",
    "Spearman rho(D_Q(alpha), q(alpha)) over 255 alphas with bootstrap CI (+0.699 [+0.612, +0.768]); D_Q = min_{q<=Q} q||q alpha||, Q = 2*DEPTH; q = bounded Brody q of NNS of FM partials. Confounds: rho with n_partials (C1) and unbounded-Brody rerun (C2), partial rho controlling n.",
    [("script", "cross_substrate/brocot_perAlpha.py:main", "COMMITTED GENERATOR of brocot_perAlpha.json"),
     ("function", "cross_substrate/brocot_perAlpha.py:approx_D", ""),
     ("function", "cross_substrate/brocot_perAlpha.py:q_of", "predict_partials -> canonical_spacings -> I8_brody_q"),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL (brocot repo)"),
     ("function", "cross_substrate/axes.py:canonical_spacings", "trim + unit-mean renorm"),
     ("statistic", "cross_substrate/axes.py:I8_brody_q", "bounded [0,1]"),
     ("script", "cross_substrate/brocot_perAlpha_confounds.py", "COMMITTED GENERATOR of brocot_perAlpha_confounds.json; verdict SURVIVES_BOTH"),
     ("function", "cross_substrate/axes.py:I8_brody_q_unbounded", "C2 rerun")],
    [("spacing_only", "cross_substrate/brocot_perAlpha.py:71", "the response variable q is a Brody fit to nearest-neighbour spacings only")],
    "The headline rho uses the BOUNDED Brody q, of which 39.6% sit at the q=1 rail (brocot_perAlpha_confounds.json C2); the unbounded rerun gives +0.658.")

# 41
add("BROCOT_RAIL_OPPOSITE_END", "TRACED",
    "Fraction of the 255 per-alpha bounded Brody q values at the upper rail (q >= 0.999): 101/255 = 39.6%.",
    [("script", "cross_substrate/brocot_perAlpha_confounds.py", "COMMITTED GENERATOR of brocot_perAlpha_confounds.json; railed = sum(q >= 0.999) at line 70, C2.railed_frac"),
     ("function", "cross_substrate/axes.py:I8_brody_q", "bounded [0,1] Brent search; upper bound is the rail here"),
     ("function", "cross_substrate/axes.py:canonical_spacings", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL (brocot repo)")],
    [], "'One distinct value' is not computed in the confounds script (it counts q >= 0.999 only). Instrument note about the fitter's rail, not a substrate verdict, so spacing_only not set.")

# 42
add("B1_METALLIC_ORDERING_SURVIVES", "TRACED",
    "Spearman rho(max CF term class index maxq in {1..5}, per-class median UNBOUNDED Brody q) over the five metallic classes with bootstrap CI (-1.000 [-1.000, -0.800]); sealed pass iff rho <= -0.60 and CI excludes 0. Cell-level rho(D_Q, u) over 255 alphas = +0.658.",
    [("script", "overnight_2026_08_22/run_b1_b2_brocot.py", "COMMITTED GENERATOR of b1_b2_results.json (module-level b1())"),
     ("data", "cross_substrate/brocot_perAlpha.json", "alpha population, D_Q, depth"),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL (brocot repo)"),
     ("function", "cross_substrate/axes.py:canonical_spacings", ""),
     ("statistic", "cross_substrate/axes.py:I8_brody_q_unbounded", ""),
     ("threshold", "overnight_2026_08_22/SEALED_CRITERIA.md", "rho <= -0.60, CI excludes 0"),
     ("script", "verify_seal_order.py", "seal-before-generator ordering")],
    [("spacing_only", "overnight_2026_08_22/run_b1_b2_brocot.py:25", "u is the unbounded Brody fit to nearest-neighbour spacings of the partials")],
    "With 5 classes a Spearman of -1.000 is a perfect rank ordering of 5 medians; the bootstrap resamples within class.")

# 43
add("B2_REVERSAL_RANGE_RESTRICTION", "TRACED",
    "Spearman rho(D_Q, unbounded Brody u) within the top D_Q tercile (selection on the predictor) with bootstrap CI (+0.362 [+0.132, +0.565]); reversal real iff negative and CI excludes 0.",
    [("script", "overnight_2026_08_22/run_b1_b2_brocot.py", "B2 block (lines ~59-72)"),
     ("statistic", "cross_substrate/axes.py:I8_brody_q_unbounded", ""),
     ("function", "cross_substrate/axes.py:canonical_spacings", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL")],
    [("spacing_only", "overnight_2026_08_22/run_b1_b2_brocot.py:25", "u is a Brody fit to nearest-neighbour spacings")],
    "'Banked as ATTENUATION WITHOUT REVERSAL' label from RESULTS_B1_B2.md; code verdict string is 'REVERSAL DOES NOT SURVIVE'.")

# 44
add("B3_BOUNDED_FIT_MISSED", "TRACED",
    "Count of DISTINCT banked numeric key names (regex over all json/jsonl, excluding brody_q/berry_robnik/rep_int) categorised BOUNDED_FIT by categorise(): 69 of 2,882 vs sealed <= 15.",
    [("script", "overnight_2026_08_22/run_b3_keys.py", "COMMITTED GENERATOR of b3_keys.json (module-level)"),
     ("function", "overnight_2026_08_22/run_b3_keys.py:categorise", "the over-inclusive categoriser"),
     ("threshold", "overnight_2026_08_22/SEALED_CRITERIA.md", "predicted BOUNDED_FIT <= 15")],
    [], "'Actionable subset is five' is the post-hoc >=20-occurrence triage, stated as unscored in b3_keys.json; '11x off' denominator is prose.")

# 45
add("B4_COMPUTES_AND_IGNORES", "TRACED",
    "Per argmin site without a classify() def: enclosing scope's fit-quality quantities computed vs ever compared; sites computed-but-not-compared counted.",
    [("script", "overnight_2026_08_22/run_b4_extraction.py", "COMMITTED GENERATOR of b4_extraction.json"),
     ("function", "overnight_2026_08_22/run_b4_extraction.py:enclosing", ""),
     ("function", "overnight_2026_08_22/run_b4_extraction.py:is_fn", ""),
     ("function", "redpath.py:redpath", "non-vacuity floor adopted after two detector failures"),
     ("script", "overnight_2026_08_22/verify_overnight_b.py", "")],
    [], "The 'four sites' figure is the computes-and-ignores total across the B4 rows plus the earlier run_phase4 site; mapping is DECLARED not SEALED (b4_extraction.json mapping_status).")

# 46
add("R3_ARTIFACT_BASELINES", "TRACED",
    "Def stratum: per site, mutants (guard flip/boundary, label flip, key drop, argmin swap, statistic_perturb) rebuilt through the shipped builder and observed on 55 sealed inputs; detected/applicable = 92/95. Serialiser: sites whose statistic_perturb is visible at %.17g (16/16) vs %.9g (0/16). Module stratum statistic_perturb 5/10.",
    [("script", "overnight_2026_08_23/capture_def_baselines.py", "baselines_def.json"),
     ("script", "overnight_2026_08_23/mutate_def_baselines.py:main", "COMMITTED GENERATOR of mutations_def.json"),
     ("function", "overnight_2026_08_23/mutate_def_baselines.py:m_statistic_perturb", ""),
     ("function", "overnight_2026_08_23/mutate_def_baselines.py:observe", ""),
     ("script", "overnight_2026_08_23/serialiser_sensitivity.py", "COMMITTED GENERATOR of serialiser_sensitivity.json"),
     ("function", "overnight_2026_08_23/serialiser_sensitivity.py:render", "precision rendering"),
     ("script", "overnight_2026_08_23/capture_module_baselines.py", "baselines_module.json"),
     ("script", "overnight_2026_08_23/mutate_module_baselines.py", "mutations_module.json"),
     ("script", "overnight_2026_08_23/site_verdicts.py", "one verdict per decision site"),
     ("data", "overnight_2026_08_23/inputs.json", "overnight_2026_08_23/make_inputs.py")],
    [], "'13 defects banked' is a prose tally in overnight_2026_08_23/RESULTS.md.")

# 47
add("R3_P3_P5_PREDICTIONS_MISSED", "NOT_APPLICABLE", "none (scoring of sealed predictions; diagnosis of an instrument artifact)",
    [("data", "overnight_2026_08_23/SEALED_CRITERIA.md", "P3, P5"),
     ("data", "overnight_2026_08_23/RESULTS.md", "")], [],
    "Method statement; the INERT verdict attributed to ast.get_source_segment dropping decorators was diagnosed in prose.")

# 48
add("BROCOT_DEPTHS_IS_MODULATION_INDEX", "TRACED",
    "Per musical modulation index I in 0.1-3.0: bootstrapped (partial) Spearman of D_Q vs unbounded Brody u of NNS of predict_partials([1,alpha],[I,I]) partials; verdict HOLDS_IN_MUSICAL_REGIME vs alternatives.",
    [("script", "cross_substrate/brocot_musical_depth.py", "COMMITTED GENERATOR of brocot_musical_depth.json (module-level)"),
     ("function", "cross_substrate/brocot_musical_depth.py:measure", ""),
     ("function", "cross_substrate/brocot_musical_depth.py:partial_rho", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py predict_partials (not at the pin)", "EXTERNAL (brocot repo); `depths` arg = modulation index"),
     ("function", "cross_substrate/axes.py:canonical_spacings", ""),
     ("statistic", "cross_substrate/axes.py:I8_brody_q_unbounded", "")],
    [("spacing_only", "cross_substrate/brocot_musical_depth.py:108", "the saturation reading rests on a Brody fit to nearest-neighbour spacings of the partials")],
    "The governing correction (depths = modulation index; all prior brocot runs at I=8) is a reading of predict_partials' signature, which lives outside the pin. 'Class-level result does not reach the instrument (power limit)' is prose.")

# 49
add("BROCOT_STRUCTURE_HORIZON_THEOREM", "TRACED",
    "Per (Stern-Brocot node, I): presence of an exact sideband coincidence 1 + n1 + n2*alpha (|n|<=order_bound(I)) vs predicted max(p,q) <= 2*order_bound(I); disagreement count 0 at 508/508; q* = 2*order_bound + 1 at every I -> MECHANISM_CONFIRMED.",
    [("script", "cross_substrate/brocot_useful_depth.py", "COMMITTED GENERATOR of brocot_useful_depth.json (module-level)"),
     ("function", "cross_substrate/brocot_useful_depth.py:coincidences", "exact rational arithmetic"),
     ("function", "cross_substrate/brocot_useful_depth.py:descriptors", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py order_bound (not at the pin)", "EXTERNAL (brocot repo): largest |n| with |J_n(I)| > eps")],
    [], "Exact-arithmetic check, not a spacing statistic. order_bound is defined outside the pin.")

# 50
add("BROCOT_PERCEPTUAL_PARENT_THEOREM", "TRACED",
    "Per (alpha, A) in the probed populations: parent (denominator-weighted minimiser) is a Stern-Brocot ancestor / convergent; tally 37016/37023 overall, failures outside (1/A, A) characterised as carrier category.",
    [("script", "cross_substrate/brocot_parent_theorem.py", "COMMITTED GENERATOR of brocot_parent_theorem.json (module-level)"),
     ("function", "cross_substrate/brocot_parent_theorem.py:minimisers", ""),
     ("function", "cross_substrate/brocot_parent_theorem.py:parent", ""),
     ("function", "cross_substrate/brocot_parent_theorem.py:convergents", ""),
     ("function", "cross_substrate/brocot_parent_theorem.py:ancestors", ""),
     ("function", "existence.py:summarise", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py order_bound (not at the pin)", "EXTERNAL")],
    [], "The '7 out-of-scope failures de-laundered' correction is from the adversarial review (EPISTEMIC_STATE.md:2430); not checked whether the JSON headline carries 37016/37023 or the earlier figure.")

# 51
add("BROCOT_TIE_CASE_THEOREM", "TRACED",
    "Over ties (546) in the population: shipped tie-break (smallest-q minimiser) selects a convergent where it names a rational (545/545); one case (alpha=7, A=6) selects a2=0 and names none.",
    [("script", "cross_substrate/brocot_tie_lemma.py", "COMMITTED GENERATOR of brocot_tie_lemma.json (module-level)"),
     ("function", "cross_substrate/brocot_tie_lemma.py:all_minimisers", ""),
     ("function", "cross_substrate/brocot_tie_lemma.py:prefix_monotone", ""),
     ("function", "cross_substrate/brocot_tie_lemma.py:convergents", ""),
     ("function", "existence.py:summarise", "")],
    [], "Verdict string TIE_CASE_IS_A_THEOREM_WHERE_IT_NAMES_A_RATIONAL (brocot_tie_lemma.py:192); threadledger.py:143 carries the note.")

# 52
add("BROCOT_MAP_VORONOI", "TRACED",
    "Construction assertions: each REGION's parent has gap 0 and is the nearest node in the weighted metric (A5: the field is a Voronoi tessellation of horizon nodes); run fails if any assertion is false.",
    [("script", "cross_substrate/brocot_two_layer_field.py", "COMMITTED GENERATOR of brocot_two_layer_field.json; A5 assertion block at line 136"),
     ("function", "cross_substrate/brocot_two_layer_field.py:build", ""),
     ("function", "cross_substrate/brocot_two_layer_field.py:gap_and_parent", ""),
     ("engine", "EXTERNAL ~/fmexplorer/brocot phase3/partial_prediction.py order_bound (not at the pin)", "EXTERNAL")],
    [], "A construction with self-checks, not a measurement.")

# 53
add("BROCOT_SCOPED_TWO_SINE", "TRACED",
    "Above-horizon coincidence fraction per operator count N (random ratio sets) vs nothing-fitted local-CLT prediction P = 1 - exp(-(E-1)), E = (2A+1)^N d/(sigma sqrt(2pi)); max |error| 0.076; verdict SCOPED_TO_TWO_SINE_OPERATORS when N=2 rate < 0.10 and the horizon dissolves.",
    [("script", "cross_substrate/brocot_horizon_extensions.py", "COMMITTED GENERATOR of brocot_horizon_extensions.json; verdict at line 204"),
     ("function", "cross_substrate/brocot_horizon_extensions.py:has_coincidence", ""),
     ("function", "ratiopinned.py:counts", "shared filter"),
     ("script", "cross_substrate/brocot_dissolution_curve.py", "COMMITTED GENERATOR of brocot_dissolution_curve.json: local-CLT curve"),
     ("function", "cross_substrate/brocot_dissolution_curve.py:predict_rate", ""),
     ("function", "cross_substrate/brocot_dissolution_curve.py:coeffs", "")],
    [], "'Horizon gone by N~7-8' is the curve's extrapolation beyond the measured N=2..5.")

# 54
add("BROCOT_PUNCTUATION_SCALE_FREE", "TRACED",
    "Reduction factor in step-size CV of the timbral descriptor (unbounded Brody u of NNS of partials) along morphs when waypoints are chosen by timbre vs by ratio, per index I <= 3.0, against a 3x bar; no index reaches it -> PUNCTUATION_IS_SCALE_FREE.",
    [("script", "cross_substrate/brocot_horizon_resolution.py", "COMMITTED GENERATOR of brocot_horizon_resolution.json; verdict at line 151"),
     ("function", "cross_substrate/brocot_horizon_resolution.py:u_of", "predict_partials -> canonical_spacings -> I8_brody_q_unbounded"),
     ("function", "cross_substrate/brocot_horizon_resolution.py:cv_max", ""),
     ("function", "cross_substrate/brocot_horizon_resolution.py:pick_timbral", ""),
     ("script", "cross_substrate/brocot_linear_morph.py", "first linearisation attempt (same u_of)"),
     ("script", "cross_substrate/brocot_waypoint_scorer.py", "second attempt, 1.31x vs 3x"),
     ("script", "cross_substrate/brocot_linear_morph_erb.py", "ERB-coordinate attempt (erb_vec, not spacings), 0.985x"),
     ("statistic", "cross_substrate/axes.py:I8_brody_q_unbounded", "")],
    [("spacing_only", "cross_substrate/brocot_horizon_resolution.py:75", "the descriptor whose steps are linearised is a Brody fit to nearest-neighbour spacings (the ERB attempt is the exception)")],
    "'Two non-colliding layers' conclusion is implemented as brocot_two_layer_field.py (construction). Which three attempts are meant is not stated; listed the candidates.")

if __name__ == "__main__":
    json.dump({"claims": C}, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(len(C))

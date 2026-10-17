import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import mk
CLAIMS, C = mk()

C("P34E_SARNAK_ANOMALY_REPLICATED", "TRACED",
  "Three tests per level N in {91,95,85,77,93,87}: (1) modal joint_quadrant_diagnostic label ('BL') from ars_classify.classify on Weyl-unfolded Maass spectral parameters, full data plus 20 x 80% subsamples; (2) Berry-Robnik rho by ML fit of the normalised BR pdf to unit-mean spacings (clipped s<10), bootstrap mean, averaged across levels (0.1264); the 0.09 'pure-Poisson fitter baseline' is the phase34f synthetic harness; (3) scipy kstest of a(p) at good primes (no rescale, v3) against the semicircular CDF, p-values 0.22-0.77.",
  [("script", "phase34e/run_nns_classification.py:main", "Test 1; writes data/phase34e_results/nns_classification.json"),
   ("function", "phase34e/run_nns_classification.py:run_level", "load + unfold + mean-spacing check + classify full + 20 subsample seeds"),
   ("function", "phase34e/maass_loader.py:load_eigenvalues_at_level", "Seymour-Howell Zenodo rigorous spectral parameters"),
   ("unfolding", "phase34e/maass_loader.py:unfold_gamma0", "x = ([SL2Z:Gamma0(N)]/12) r^2 (Weyl leading term)"),
   ("function", "phase34e/sl2z_unfolding.py:mean_spacing_check", "<s> ~ 1 sanity"),
   ("function", "phase22a/ars_classify.py:classify", "unfold_unit_mean (global mean, cap 1500 stride) -> joint_q_profile(q_max=30) -> joint_quadrant_diagnostic; primary = modal quadrant"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", "per-band passage spacings"),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "BL = rep_int_q < 0.10, no RF spike"),
   ("script", "phase34e/run_berry_robnik.py:main", "Test 2; writes data/phase34e_results/berry_robnik.json"),
   ("statistic", "phase34e/run_berry_robnik.py:fit_rho", "bounded ML over rho in [0,1] on berry_robnik_pdf_normalized; 30 bootstraps"),
   ("function", "phase34e/run_berry_robnik.py:berry_robnik_pdf_normalized", "the corrected (normalised) pdf after the SQ-2 fitter-bias fix"),
   ("calibrator", "phase34f/run_pipeline_validation.py:validate", "synthetic Poisson / GOE / BR(0.3) streams through fit_rho give the fitter rails (pure Poisson ~0.09)"),
   ("script", "phase34e/run_sato_tate_v3.py:main", "Test 3 v3; writes data/phase34e_results/sato_tate_v3.json"),
   ("function", "phase34e/run_sato_tate_v3.py:run_level_st_v3", "a(p) at good primes, clipped to [-2,2], kstest vs semicircular"),
   ("function", "phase34e/run_sato_tate.py:semicircular_cdf", "SU(2) Sato-Tate CDF"),
   ("script", "phase34e/run_cross_level.py:main", "Test 4: cross-level agreement of the three tests"),
   ("data", "data/phase34e_results/nns_classification.json", ""),
   ("data", "data/phase34e_results/berry_robnik.json", ""),
   ("data", "data/phase34e_results/sato_tate_v3.json", "")],
  [("joint_q_profile", "phase34e/run_nns_classification.py:74", "Test 1's 'bulk-Delta NNS BL' is ars_classify.classify -> joint_q_profile"),
   ("calibrator", "phase22a/ars_classify.py:106", "'BL on all 6' is the quadrant label from the Phase 15 calibrator-scatter cut rep_int_low = 0.10 (arithmetic_toolkit.py:828)")],
  "The 'replicated' verdict combines a quadrant label, an ML-fitted rho and a KS p-value; no code emits SARNAK_ANOMALY_REPLICATED_AT_GAMMA0_N_SQUAREFREE (prose label in PHASE34E_FINDINGS.md:5). Berry-Robnik main unit-mean normalises the Weyl-unfolded spacings again before fitting. The '0.09 pure-Poisson baseline' cited in the claim is a synthetic-rail number from the 34f harness; the legacy findings also say the rho-vs-literature convention alignment was never audited (PHASE34E_FINDINGS.md:162).")

C("P34FG_E_BIANCHI_PIPELINES", "TRACED",
  "Six boolean gates on synthetic 3-D Weyl streams (n=5000): unfolding <s>~1; Poisson -> 'BL' quadrant; GOE(beta=1) -> TR/TR_GOE/BR_artifact; BR rho(Poisson) < 0.15; rho(GOE) > 0.7; |rho(BR0.3) - 0.3| < 0.15. All true -> PIPELINE_VALIDATED_READY_TO_FIRE. Volume pin: volume_constants_self_test asserts G/3 reproduces Then 2003's 0.305.",
  [("script", "phase34f/run_pipeline_validation.py:main", "34f-G Picard; writes data/phase34f_results/pipeline_validation.json"),
   ("function", "phase34f/run_pipeline_validation.py:validate", "synth -> unfold -> classify + fit_rho"),
   ("function", "phase34f/run_pipeline_validation.py:synth_weyl_3d", "Poisson / beta=1 RMT (phase34c rmt_sampler) / BR(0.3) mixture synthetic streams"),
   ("function", "phase34c/rmt_sampler.py:sample_rmt_unfolded", "GOE rail (beta-Hermite)"),
   ("unfolding", "phase34f/bianchi_unfolding.py:unfold_bianchi_3d", "cubic 3-D Weyl law, lambda = r^2 + 1"),
   ("function", "phase34f/bianchi_unfolding.py:picard_volume", "Humbert G/3"),
   ("function", "phase34f/bianchi_unfolding.py:volume_constants_self_test", "asserts the Then-2003 anchor 0.305 to 4 s.f."),
   ("script", "phase34f/run_pipeline_validation_e.py:main", "34f-E Z[omega]; identical six-gate structure; data_availability_gate fires"),
   ("function", "phase34f/zomega_loader.py:data_availability_gate", "declares no accessible Z[omega] Maass dataset"),
   ("function", "phase34f/zomega_loader.py:normalization_gate", "lambda convention / volume check on the stream"),
   ("function", "phase22a/ars_classify.py:classify", "quadrant label gates"),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "BL / TR cuts 0.10 / 0.55 used by two of the six gates"),
   ("statistic", "phase34e/run_berry_robnik.py:fit_rho", "rho gates")],
  [("joint_q_profile", "phase34f/run_pipeline_validation.py:117", "two of six gates read ars_classify.classify primary quadrant"),
   ("calibrator", "phase34f/run_pipeline_validation.py:157", "poisson_classifies_BL / goe_classifies_TR gates are the Phase 15 quadrant cuts")],
  "Validation-only; the substantive bulk-NNS is DATA_ACQUISITION_BLOCKED by data_availability_gate, which is a declaration in code, not a measurement. The GOE rail is phase34c's beta-Hermite sampler, not signal_gen.make_beta_ensemble_eigenvalues; the calibrator flag is set only for the quadrant-cut gates.")

C("BCGNT2025_PROVEN_THEOREM_TIER", "NOT_APPLICABLE",
  "None: literature lock plus a METHODS labelling tier.", [], [],
  "Literature statement (Boxer-Calegari-Gee-Newton-Thorne 2025) and a documentation change to METHODS.md section 1; no code.")

C("P34F_COHOMOLOGICAL_H_SATO_TATE", "TRACED",
  "Per field (Q(i), Q(sqrt-3)) and stratum B/C: KS statistic of RP-normalised Hecke eigenvalues a_p pooled over forms, truncated at per-form prime depth k in {25,50,100,200,400,800, max}, divided by the perfect-sample Kolmogorov floor 0.8687/sqrt(n). Verdict text compares the deep endpoint (~1.4-3x floor) to the bulk (~12-78x floor). Stratum A (CM) is a one-sided negative control (KS >= 0.10 expected).",
  [("script", "phase34f_cohh/run_floor_analysis.py:main", "depth scan, KS/floor; writes data/phase34f_cohh/floor_analysis.json; verdict string"),
   ("threshold", "phase34f_cohh/run_floor_analysis.py:floor", "E[D_n] = 0.8687/sqrt(n)"),
   ("function", "phase34f_cohh/run_floor_analysis.py:semicircular_cdf", "Sato-Tate target"),
   ("script", "phase34f_cohh/run_cohh.py:main", "gates 6 (engine prevalidation) and 4 (decode) then substantive per-field ST"),
   ("function", "phase34f_cohh/run_cohh.py:gate_6_engine_prevalidation", "kstest on semicircular draws vs uniform"),
   ("function", "phase34f_cohh/run_cohh.py:gate_4_decode", "decode/ordering resolution"),
   ("function", "phase34f_cohh/bianchi_data_loader.py:parse_newforms", "Cremona bianchi-data newforms"),
   ("function", "phase34f_cohh/bianchi_data_loader.py:select_ordering", "prime-ideal ordering decode"),
   ("function", "phase34f_cohh/bianchi_data_loader.py:rp_good", "RP-normalised good-prime eigenvalues"),
   ("function", "phase34f_cohh/bianchi_data_loader.py:stratum", "A (CM) / B / C stratum assignment"),
   ("data", "data/phase34f_cohh/floor_analysis.json", "")],
  [],
  "The retraction of METHODOLOGY_VALIDATED_AT_FINITE_P and the attribution to Thorner/Murty-Sinha are prose (the latter is embedded as a string in the floor-analysis verdict). The run_floor_analysis.py comments note that a max-depth endpoint pool is biased toward long forms (selection), which the scan handles by fixed-k truncation.")

C("QSQRT3_DELTA_CLOSER_BLOCKED", "NOT_APPLICABLE",
  "None: data-acquisition-blocked status.",
  [("function", "phase34f/zomega_loader.py:data_availability_gate", "the code-side declaration of the Z[omega] Maass data block")],
  [], "Status claim; no statistic.")

C("ARITH_OPEN_FRONTIER", "NOT_APPLICABLE",
  "None: forward plan.", [], [], "Plan and data-block list; no measured result.")

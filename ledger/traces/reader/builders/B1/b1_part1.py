import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import mk
CLAIMS, C = mk()
C("CROSSDOMAIN_PARTICLE_33B", "TRACED",
  "Mass-spectrum framing only: per sample (Zmumu, Jpsimumu, Ymumu, Dimuon_full), z = (real - mean_sur)/std_sur over 10 seeds of a rate-matched uniform-in-[m_min,m_max] surrogate, for CV, mass<0.3, rep_int(kappa=0.3), KS to the GUE surmise and KS to Poisson, all computed on spacings of the sorted invariant-mass values divided by their single global mean. The time-domain STRUCTURAL_MISMATCH half has no code (the docstring states CSV/NanoAOD carry no timestamps).",
  [("script", "phase33b/pilot_mass_spectrum.py:main", "reads data/phase33b_results/{Zmumu,Jpsimumu,Ymumu,Dimuon_DoubleMu}.csv; writes data/phase33b_results/pilot_mass_spectrum_stats.parquet"),
   ("function", "phase33b/pilot_mass_spectrum.py:compute_invariant_mass", "massless-muon M = sqrt(2 pt1 pt2 (cosh deta - cos dphi))"),
   ("function", "phase33b/pilot_mass_spectrum.py:run_one", "sorts finite M>0; real stats + 10-seed uniform-in-mass surrogate; z per statistic"),
   ("unfolding", "phase33b/pilot_mass_spectrum.py:normalize_unit_mean", "diff of sorted masses, drops zero gaps, divides by ONE global mean gap"),
   ("function", "phase33b/pilot_mass_spectrum.py:stats_for", "CV, mass<0.3, rep_int, KS_GUE, KS_Poisson; n<30 -> None"),
   ("statistic", "phase33b/pilot_mass_spectrum.py:ks_distance", "sup|F_emp - F_target| (one-sample KS distance)"),
   ("function", "phase33b/pilot_mass_spectrum.py:gue_cdf", "analytic GUE Wigner surmise CDF"),
   ("function", "phase33b/pilot_mass_spectrum.py:poisson_cdf", "1 - exp(-x)"),
   ("data", "data/phase33b_results/pilot_mass_spectrum_stats.parquet", "per-sample stats and z-scores")],
  [("global_mean_nonstationary", "phase33b/pilot_mass_spectrum.py:78", "the 'rate' here is the event density along the mass axis, which is strongly non-uniform (resonance peaks plus falling continuum); one global mean gap converts that density variation into clustering in CV/mass<0.3/KS, which is the z the prose reads as 'the known resonance peaks'"),
   ("spacing_only", "phase33b/pilot_mass_spectrum.py:81", "every statistic is a function of the nearest-neighbour gap multiset; no long-range or order statistic")],
  "Producing script at the pin is the only Phase 33b script. The 'combined verdict STRUCTURAL_MATCH_BOUNDED' and the two methodological generalisations are prose readings of these z values; no code computes a verdict label. The uniform-in-mass surrogate is the one the notes themselves call inadequate (trivially large z).")

C("CROSSDOMAIN_SMF_33C", "NOT_APPLICABLE",
  "None: survey/literature verdict; no ARS pilot statistic.",
  [], [],
  "No phase33c directory or Phase 33c script exists at the pin (git grep for phase33c finds only docs). The verdict rests on literature (Crouch/Sauer/Schuette 2014; Houel et al. 2016) and on the calibrator-zoo gap (no power-law-mixture class), not on computed numbers.")

C("CROSSDOMAIN_SYNTHESIS_33", "NOT_APPLICABLE",
  "None: synthesis of Phase 33a/b/c verdicts into a three-question pre-pilot discipline.",
  [("script", "phase33a/pilot_direct_stats.py:main", "Phase 33a input to the synthesis (pulsar TOAs); listed for provenance only"),
   ("script", "phase33b/pilot_mass_spectrum.py:main", "Phase 33b input to the synthesis; see CROSSDOMAIN_PARTICLE_33B")],
  [],
  "Method/discipline statement. The envelope IN/BOUNDED/OUT lists are prose classifications with no producing code.")

C("NT_INSTRUMENT_VALIDATION", "PARTIAL",
  "zeta: median over well-powered q-bands (q<=200) of ks_gue_q (KS of pooled per-band unit-mean passage spacings to the GUE surmise) and of rep_int_q, from joint_q_profile on the first 2000 Odlyzko zeros unfolded by Riemann-von Mangoldt; heights ~1e6 = same on the last 2000 zeros of zeros6 (0.012 is the Phase 9 direct-NNS value on the high window). sigma-hat primes / twin primes = inversion of the Phase 15 uniform-jitter calibrator curve rep_int_q(sigma). L-function families: KS of pooled conductor-unfolded spacings to the surmises. The 2026-08-19 reopening rests on _classify's argmin and the best_ks / ks_crit_01 / fit_poor (0.0629) keys.",
  [("script", "run_phase15_cross_signal.py:main", "zeta_low / zeta_high / primes / twin primes / LMFDB / Dirichlet pools through joint_q_profile + joint_quadrant_diagnostic; prints rep_int and KS_GUE medians over well-powered q; writes data/phase15_cross_signal_joint.parquet"),
   ("function", "run_phase15_cross_signal.py:load_zeta_low", "first 2000 zeros of odlyzko_zeros6.txt; unfold (z/2pi) log(z/(2 pi e)) + 7/8"),
   ("function", "run_phase15_cross_signal.py:load_zeta_high", "last 2000 zeros of zeros6 (heights ~1.1e6), same unfold"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", "per q: passage = t*a/q - 1 over coprime a, sp/sp.mean() per (p,q) band, pooled; _classify -> ks_gue_q; rep_int_q"),
   ("function", "arithmetic_toolkit.py:_classify", "argmin over {Poisson, GOE, GUE} surmise KS; best_ks, ks_crit_01 = 1.63/sqrt(n), fit_poor = best_ks >= 0.0629"),
   ("function", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "applied; supplies 'underpowered' filtering and quadrant labels (labels not the quoted statistic)"),
   ("script", "run_phase17_real_signal_recovery.py:main", "sigma-hat for primes <=1e6 and twin primes <=1e7"),
   ("function", "run_phase17_real_signal_recovery.py:load_primes", "sieve; unfold p / log p"),
   ("function", "run_phase17_real_signal_recovery.py:load_twin_primes", "twin primes; unfold p / log p"),
   ("calibrator", "bulk_recovery.py:recover_uniform_jitter_sigma", "inverts the Phase 15 calibrator rep_int_q(sigma) curve; bootstrap CI"),
   ("calibrator", "bulk_recovery.py:_load_calibrator", "reads data/phase15_calibrator_joint.parquet (written by run_phase15_calibrators.py)"),
   ("script", "run_lmfdb_family.py:classify", "87 EC L-functions: pooled spacings KS to surmises; root-number edge split"),
   ("script", "run_dirichlet_family.py:classify", "Dirichlet q<=149 pooled spacings KS to surmises"),
   ("script", "gate_census/gate1_specificity.py", "7/7 non-member inputs and the perfect-clock 15x-critical read"),
   ("script", "gate_census/sweep_rejected_fits.py:main", "the 754 banked classifications that fit no better than a non-member (writes gate_census/rejected_fits.json)"),
   ("data", "data/phase15_zeta_joint.parquet", "canonical zeta first-2000 joint output cited by RESULTS.md:2392; NO writer for this file at the pin (only a docstring mention in run_phase15_cross_signal.py:9)"),
   ("data", "data/phase15_cross_signal_joint.parquet", "cross-signal joint rows incl. zeta low/high")],
  [("joint_q_profile", "run_phase15_cross_signal.py:224", "zeta/primes/L-function KS_GUE_q and rep_int_q are medians over q-bands of joint_q_profile, whose per-band sp/sp.mean() (arithmetic_toolkit.py:774) makes bands near-copies of one marginal"),
   ("spacing_only", "arithmetic_toolkit.py:111", "KS_GUE_q / rep_int_q / sigma-hat are nearest-neighbour-spacing statistics")],
  "Several sub-claims bundled. The 0.041 / 0.425 'canonical' numbers are attributed to data/phase15_zeta_joint.parquet, which no script at the pin writes; run_phase15_cross_signal.py recomputes the same zeta_low input, so the path is reconstructable but the banked artifact is unattributed. 0.012 at heights ~1e6 appears in the Phase 9 direct-NNS table (RESULTS.md:1211, run_phase9_extended.py lineage, not re-traced here). sigma-hat routes through the Phase 15 uniform_jitter calibrator curve (make_uniform_jitter, not the beta ensemble), so the calibrator flag as defined is not set; the curve file is the same parquet that holds the beta-ensemble calibrators. LMFDB/Dirichlet sub-claims traced to script level only.")

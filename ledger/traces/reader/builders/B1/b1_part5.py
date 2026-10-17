import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import mk
CLAIMS, C = mk()

W1D_FLAG = ("spacing_only", "phase35a/unfold_rotnum.py:98",
            "W1delta = mean |s - 1| over unit-mean nearest-neighbour spacings (positional 2-98% slice in spacings()); the verdict is a spacing-marginal distance")
AM_DEPS = [("function", "phase35a/unfold_rotnum.py:am_diag", "Almost-Mathieu diagonal 2 lam cos(2 pi alpha_g n + phi), golden frequency"),
           ("statistic", "phase35a/unfold_rotnum.py:W1d", "mean |s - 1| of spacings"),
           ("function", "phase35a/unfold_rotnum.py:spacings", "diff of sorted positions, POSITIONAL 2-98% slice (docstring: removes no outliers), unit mean")]

C("P36_NOT_SPECTRALLY_SEPARABLE_DEFINED", "NOT_APPLICABLE",
  "None: verdict-label definition.", [], [], "Vocabulary definition; no statistic.")

C("P36_TRACK0_REGRESSION_PASS", "TRACED",
  "Boolean: each of 5 items re-runs its banked computation and compares to the banked JSON (bit-exact on the deterministic AM leg); overall_pass = all five. Item 3 (35b NFP) reproduces 'no quadrant flip' from per-cell modal quadrants; 'VALIDATED' is human adjudication of the auto-verdict UNRESOLVED.",
  [("script", "phase36/track0_regression.py:main", "writes phase36/track0_regression.{json,md}"),
   ("function", "phase36/track0_regression.py:item1_ids_leg", "IDS-unfold leg ratio-free"),
   ("function", "phase36/track0_regression.py:item2_zoo_gap", "zoo-gap 56x sub/super contrast"),
   ("function", "phase36/track0_regression.py:item3_nfp", "35b no-false-positive vs banked run_35b_results.json"),
   ("function", "phase36/track0_regression.py:item4_sensitivity_floor", "N >~ 5e4 sensitivity floor"),
   ("function", "phase36/track0_regression.py:item5_dynamical_loci", "logistic + Mackey-Glass loci"),
   ("function", "phase36/track0_regression.py:banked_35b", "reads phase35a/run_35b_results.json"),
   ("function", "phase35a/run_35b_diagnostic.py:cell_row", "rotnum-unfolded AM cell -> joint_q_profile -> joint_quadrant_diagnostic -> modal quadrant, rep_med"),
   ("unfolding", "phase35a/unfold_rotnum.py:unfold_rotnum", "rotation-number (Sturm) IDS unfold via ids_rotnum"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", ""),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "quadrant labels whose non-flip is item 3"),
   ("function", "transition_calibrators_dynamical.py:logistic_period_doubling_sweep", "item 5 logistic locus (pointer)"),
   ("function", "transition_calibrators_dynamical.py:mackey_glass", "item 5 MG locus (pointer)"),
   ("data", "phase35a/run_35b_results.json", "banked 35b verdict"),
   ("data", "phase36/track0_regression.json", "")],
  [("joint_q_profile", "phase35a/run_35b_diagnostic.py:53", "items reproducing 35b go through joint_q_profile"),
   ("calibrator", "phase35a/run_35b_diagnostic.py:54", "the NFP 'no quadrant flip' is defined on the Phase 15 quadrant cuts")],
  "A regression gate certifies reproducibility, not correctness; the claim says so.")

C("P36_TRACK11_CHIALVO", "PARTIAL",
  "As banked: rep_med (median rep_int_q over well-powered joint_q_profile bands) on the |Delta peak-amplitude| observable, torus vs chaos, in-sample 0.046 -> 0.342 (BL -> TR), separation chaos - torus = +0.296 in-sample vs -0.067 on a fresh (b,k) = (0.35,0.08) slice. The committed harness instead runs the median-upcrossing timing observable through per-subwindow joint_q_profile + characterize_transition and banks DETECTED-but-NFP-FAILED.",
  [("script", "cross_substrate/chialvo_calibrate.py:main", "Track 1.1 harness; writes phase36/track1_1_chialvo_results.json and cross_substrate/coordinates/chialvo.jsonl"),
   ("function", "cross_substrate/chialvo_calibrate.py:chialvo_trajectory", "per-subwindow sp/sp.mean() unit-mean, joint_q_profile, joint_quadrant_diagnostic"),
   ("function", "cross_substrate/chialvo_calibrate.py:run_detection", "swept-a trajectory"),
   ("function", "cross_substrate/chialvo_calibrate.py:run_nfp", "stationary torus / chaos no-false-positive"),
   ("function", "cross_substrate/chialvo_run.py:chialvo_swept_a_events_tagged", "Chialvo map events (median upcrossings)"),
   ("function", "cross_substrate/chialvo_run.py:median_upcrossing_events", "default timing observable"),
   ("function", "cross_substrate/chialvo_run.py:chialvo_lyapunov", "ground-truth lambda_1 (Benettin)"),
   ("function", "cross_substrate/chialvo_run.py:ns_locus", "analytic Neimark-Sacker onset"),
   ("function", "transition_diagnostic.py:characterize_transition", "transition detection on the quadrant trajectory"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", ""),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "BL/TR labels"),
   ("data", "phase36/track1_1_chialvo_results.json", "status_tag 'DETECTED-but-NFP-FAILED'")],
  [("joint_q_profile", "cross_substrate/chialvo_calibrate.py:65", "the harness and (per the findings) the |Delta peak-amp| readout use joint_q_profile rep_med"),
   ("calibrator", "cross_substrate/chialvo_calibrate.py:65", "BL -> TR reading of 0.046 -> 0.342 uses the Phase 15 quadrant cuts via joint_quadrant_diagnostic (called on the same path)")],
  "GAP: the observable investigation that produced the banked verdict numbers (IEI|Delta x|, |Delta peak-amp| in-sample 0.046 -> 0.342, out-of-sample -0.067) has no committed script at the pin; the harness docstring says to read TRACK1_1_CHIALVO_FINDINGS.md and not to read its own auto-string as the verdict. So the verdict statistic is quoted from phase36/TRACK1_1_CHIALVO_FINDINGS.md:39 and :56, not produced by pinned code. The later 'CORRECTS' (clustering axis CV +0.196 / +0.124) likewise has no producing script found.")

C("P36_TRACK14_KANEKO_GCM", "TRACED",
  "Snapshot spatial NNS of a globally coupled circle-map ensemble: per coupling eps, circular nearest-neighbour phase gaps of each snapshot (unit mean), averaged over snapshots: CV (std of unit-mean gaps) and mass<0.3 (clustering axis), and rep_med = median rep_int_q over well-powered joint_q_profile(q_max=25) bands + modal quadrant (repulsion axis). Separation = mean over R>0.6 (clustered) minus mean over R<0.3 (desync), in-sample (N=3000, K=0.6, Delta=0.04) and out-of-sample (N=1500, K=1.0, Delta=0.06).",
  [("script", "phase36/kaneko_gcm.py", "__main__ 'instrument' mode: two instrument runs + adjudication (sep_rep, sep_clust defined inline)"),
   ("function", "phase36/kaneko_gcm.py:instrument", "eps sweep; R and snapshot fingerprints"),
   ("function", "phase36/kaneko_gcm.py:gcm_run", "GCM iteration; sync order parameter R; snapshots"),
   ("function", "phase36/kaneko_gcm.py:gcm_step", "map step"),
   ("function", "phase36/kaneko_gcm.py:circular_gaps", "sorted phases mod 1, wrap gap, / mean"),
   ("function", "phase36/kaneko_gcm.py:snapshot_fingerprint", "CV, mass<0.3, rep_med, quadrant"),
   ("function", "phase36/kaneko_gcm.py:feasibility", "pre-check that gap-CV moves across the transition"),
   ("function", "arithmetic_toolkit.py:joint_q_profile", "q_max=25, min_events_per_q=100"),
   ("threshold", "arithmetic_toolkit.py:joint_quadrant_diagnostic", "BL label of the flat repulsion axis")],
  [("joint_q_profile", "phase36/kaneko_gcm.py:93", "the repulsion-axis half (rep_med FLAT at 0/BL) is joint_q_profile"),
   ("calibrator", "phase36/kaneko_gcm.py:94", "'0/BL' is the quadrant label from the Phase 15 cuts"),
   ("spacing_only", "phase36/kaneko_gcm.py:90", "both axes are functions of the nearest-neighbour circular-gap multiset of a snapshot (CV, mass<0.3, and rep_int via joint_q_profile on cumsum of gaps)")],
  "The 2026-08-31 flag on the repulsion half is consistent with rep_int being the clipped repulsion integral (exact 0 = clustering detection); not judged here. 'in-sample +36.95, oos +25.89' are the sep_clust CV differences printed by the __main__ block (no named function).")

C("P36_UNIFYING_TAXONOMY", "PARTIAL",
  "Classification of torus-breakdown transitions by which axis separates out-of-sample: Kaneko (clustering axis CV, kaneko_gcm.py adjudication) and Chialvo re-read on the clustering axis (CV of |Delta peak-amp| +0.196 in-sample / +0.124 oos) vs AM (rigidity axis W1delta, Track 4).",
  [("script", "phase36/kaneko_gcm.py", "Kaneko member (see P36_TRACK14_KANEKO_GCM)"),
   ("function", "phase36/kaneko_gcm.py:snapshot_fingerprint", "clustering axis CV / mass<0.3"),
   ("script", "phase36/track4_frontend.py:main", "AM rigidity member (W1delta)"),
   ("script", "phase36/kuramoto_clustering_recheck.py", "clustering-axis recheck on Kuramoto (related; pointer only)")],
  [("spacing_only", "phase36/kaneko_gcm.py:90", "both taxonomy axes (W1delta, CV/mass<tau) are nearest-neighbour spacing statistics")],
  "GAP: the Chialvo clustering-axis cross-check numbers (+0.196 / +0.124, mass<0.3 0.148 -> 0.230) have no producing script at the pin (not in cross_substrate/chialvo_calibrate.py, phase36/kaneko_gcm.py or phase36/kuramoto_clustering_recheck.py); they appear only in phase36/TRACK1_1_CHIALVO_FINDINGS.md:9-13. The taxonomy itself is a prose synthesis.")

C("P36_TRACK31_PVC11_DEFERRED", "NOT_APPLICABLE",
  "None: status line.", [], [], "Deferral; no measured result.")

C("P36_TRACK4_CONTINUOUS_FRONTEND", "PARTIAL",
  "Two front-ends on the Almost-Mathieu operator (N=2584, metal lam=0.5 vs insulator lam=1.5): F2 = W1delta of eigenvalues unfolded by a KDE-smoothed IDS at 4 bandwidths; F1 = W1delta of unit-mean 2pi-crossing intervals of the Hilbert phase of the band-passed wavepacket return amplitude phi(t), swept over lam, band and alpha. Promotion booleans computed in main. The 'phi(t) bridge |phi| late/early 0.08 -> 0.99' ratio is the mean |phi| over t > 0.8T divided by over t < 5, computed in the Lanczos calibrate step (exact diag).",
  [("script", "phase36/track4_frontend.py:main", "F1 + F2 + promotion verdict; writes phase36/track4_frontend_results.json")] + AM_DEPS + [
   ("function", "phase36/track4_frontend.py:f2_run", "F2 bandwidth sweep, separation, knob-robustness"),
   ("function", "phase36/track4_frontend.py:f2_unfold", "gaussian_kde DOS -> CDF -> unfold"),
   ("function", "phase36/track4_frontend.py:f1_run", "F1 lambda bracket, band sweep, alpha sweep"),
   ("function", "phase36/track4_frontend.py:f1_readout", "W1delta + optional joint_q_profile quadrant readout"),
   ("function", "phase36/track4_frontend.py:f1_crossing_intervals", "butter band-pass, Hilbert, unwrap, 2pi crossings"),
   ("function", "phase36/track4_frontend.py:phi_t", "return amplitude from full eigendecomposition"),
   ("function", "phase36/lanczos_local_measure.py:calibrate", "late/early |phi| ratio (exact vs Lanczos)"),
   ("data", "phase36/track4_frontend_results.json", "")],
  [W1D_FLAG],
  "The |phi| late/early 0.08/0.99 numbers are not computed in track4_frontend.py; the only producing code found is phase36/lanczos_local_measure.py:calibrate at N=1200, not the N=2584 Track 4 run, so attribution of that bridge number to this claim is uncertain. 'No real continuous data run' (prose) agrees with the code: synthetic AM only. joint_q_profile is called in f1_readout for an auxiliary quadrant readout but the verdict booleans rest on W1delta only, so the joint_q_profile flag is not set.")

C("P36_TRACK4_F1_HILBERT", "TRACED",
  "F1 W1delta (mean |s-1| of unit-mean 2pi-crossing intervals of the Hilbert phase of band-passed phi(t)) at N=2584: lambda-bracket monotonicity at alpha=0 (0.097 metal -> 0.001 insulator), band-robust sign, and the alpha sweep of sep = W1delta_insul - W1delta_metal at alpha in {0, 0.13, 0.27, 0.41}; F1_promoted requires separation, band- and alpha-robust sign.",
  [("script", "phase36/track4_frontend.py:main", "F1_alpha_robust / F1_promoted booleans")] + AM_DEPS + [
   ("function", "phase36/track4_frontend.py:f1_run", "lambda bracket, band sweep, alpha sweep"),
   ("function", "phase36/track4_frontend.py:f1_readout", "s = iv / iv.mean(); W1delta"),
   ("function", "phase36/track4_frontend.py:f1_crossing_intervals", "Hilbert 2pi-crossing intervals"),
   ("function", "phase36/track4_frontend.py:phi_t", "")],
  [W1D_FLAG],
  "Tag CARRIES_TRANSITION_alpha-CONFOUND-UNRESOLVABLE_AT_REACHABLE_N is prose; code emits only booleans. The 'unresolvable at reachable N' clause is overtaken by P36_LANCZOS_LOCAL_MEASURE_GATE / P36_TRACK4_F1_ALPHA_INTRINSIC.")

C("P36_TRACK4_F2_KDE", "TRACED",
  "F2 W1delta of AM eigenvalues unfolded by a gaussian_kde-smoothed IDS (h_factor in {0.25,0.5,1,2} x Silverman), metal vs insulator: insul - metal separation at every bandwidth (+0.35), vs the banked floor test min metal W1delta < 0.02 (BANKED_FLOOR) which fails (metal 0.48-1.0) -> SEPARATES_ROBUST_BUT_NO_FLOOR.",
  [("script", "phase36/track4_frontend.py:main", "F2_status string SEPARATES_ROBUST_BUT_NO_FLOOR; BANKED_FLOOR = 0.02")] + AM_DEPS + [
   ("function", "phase36/track4_frontend.py:f2_run", "separation and knob-robustness"),
   ("function", "phase36/track4_frontend.py:f2_unfold", "KDE-DOS IDS unfold"),
   ("function", "phase36/track4_frontend.py:am_eig_full", "eigh_tridiagonal")],
  [W1D_FLAG],
  "Prose quotes the banked floor as ~0.005; the code's floor test threshold is 0.02 (generous band, per the in-code comment).")

C("P36_LANCZOS_LOCAL_MEASURE_GATE", "TRACED",
  "Calibration gate at N=1200: Lanczos-Jacobi local spectral measure reproduces exact phi(t) (max |Delta phi|), the |phi| late/early ratio and the F1 W1delta (insulator floor 0.00135) across reorth {none, periodic, full} and m in {N/2, N}; convergence ladder at N=8000 for m in {1500..6000}; 'none'-reorth guard at N=8000 before the high-N run.",
  [("script", "phase36/lanczos_local_measure.py", "__main__ modes calibrate / converge / highn")] + AM_DEPS + [
   ("function", "phase36/lanczos_local_measure.py:calibrate", "exact vs Lanczos at N=1200"),
   ("function", "phase36/lanczos_local_measure.py:convergence_ladder", "sub-N m convergence at N=8000"),
   ("function", "phase36/lanczos_local_measure.py:lanczos_jacobi", "Lanczos with reorth option -> Ritz values/weights"),
   ("function", "phase36/lanczos_local_measure.py:phi_from_measure", "phi(t) from (theta, w)"),
   ("function", "phase36/lanczos_local_measure.py:phi_exact", "exact reference"),
   ("statistic", "phase36/lanczos_local_measure.py:f1_W1d", "F1 W1delta")],
  [W1D_FLAG],
  "Printed comparison only; the gate's pass/fail is a reading of printed values (no assert/boolean verdict in code).")

C("P36_TRACK4_F1_ALPHA_INTRINSIC", "TRACED",
  "F1 W1delta separation (insul - metal) at alpha in {0, 0.13, 0.27, 0.41} from the Lanczos local measure at N=50000 (m passed on the command line; the claim states m=2000, default is 4500), compared with the N=2584 exact-diag alpha sweep: [-0.096, +0.002, -0.003, -0.112], mixed sign, identical to N=2584.",
  [("script", "phase36/lanczos_local_measure.py", "__main__ 'highn' mode: n, m from argv")] + AM_DEPS + [
   ("function", "phase36/lanczos_local_measure.py:high_n_alpha_resolution", "guard at N=8000 then alpha sweep at high N"),
   ("function", "phase36/lanczos_local_measure.py:lanczos_jacobi", "reorth='none'"),
   ("statistic", "phase36/lanczos_local_measure.py:f1_W1d", ""),
   ("script", "phase36/track4_frontend.py:f1_run", "N=2584 alpha sweep it is compared against")],
  [W1D_FLAG],
  "m=2000 in the claim vs default m=4500 in code: the run's m is a CLI argument, so the claim's value is not checkable from code alone. 'bit-identical to N=2584' is a prose comparison of printed values.")

C("P36_TRACK4_F2_KPM_RIGIDITY", "TRACED",
  "F2 with a KPM (Jackson-kernel Chebyshev, R=24 random vectors) global DOS -> IDS unfold of exact eigenvalues at N=1200: metal W1delta vs moment count M in {256..4096} (1.10 -> 1.15, floor not recovered); alpha-invariance spread of metal W1delta at M=2048 over 4 alphas (< 0.02 passes; 0.0088); insul - metal separation.",
  [("script", "phase36/kpm_dos.py:gate", "the whole KPM F2 gate (prints)")] + AM_DEPS + [
   ("function", "phase36/kpm_dos.py:f2_kpm_W1d", "KPM IDS unfold -> W1delta"),
   ("function", "phase36/kpm_dos.py:kpm_moments", "stochastic Chebyshev moments"),
   ("function", "phase36/kpm_dos.py:kpm_ids", "Jackson-damped DOS -> IDS"),
   ("function", "phase36/kpm_dos.py:jackson_kernel", "")],
  [W1D_FLAG],
  "'floor is spectral RIGIDITY, not density' / 'resolution limit, not ergodicity failure' is an interpretation; the code computes the M ladder and alpha spread only.")

C("P36_TRACK4_CLOSED", "NOT_APPLICABLE",
  "None new: closing synthesis of F1 (track4_frontend + Lanczos) and F2 (KDE + KPM).",
  [("script", "phase36/track4_frontend.py:main", "see P36_TRACK4_*"),
   ("script", "phase36/kpm_dos.py:gate", "see P36_TRACK4_F2_KPM_RIGIDITY"),
   ("function", "phase36/lanczos_local_measure.py:high_n_alpha_resolution", "see P36_TRACK4_F1_ALPHA_INTRINSIC")],
  [], "Roll-up of claims traced individually above.")

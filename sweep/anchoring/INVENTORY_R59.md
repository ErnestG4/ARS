# INVENTORY_R59 — inputs and sample sizes behind the 39 T22 entries (round 59, step 3)

Rule: PATTERNS.md A9.5 (step 3) and A9.5a. Machine-readable: `r59/inventory.jsonl` (one row per entry, claim and input), `r59/plan.jsonl` (rerun cells), `r59/controls.json` (control points). Generator: `r59_plan.py` from the reader parts `r59/inventory_parts/B1–B6.jsonl` (READER grade; instructions in `r59/inventory_parts/READER_INSTRUCTIONS.md`). No statistic was computed for this inventory.

## Summary

- Rows: 1104 over 112 claims (the 112-claim scope of step 2; RIGIDGATE_RATE_ANNOTATIONS reaches no entry).
- Entries with a dependent claim: 15 of 39; the other entries (the ten arsrh A5 copies, run_primes_scaling, the approximability panels, dimension_theory_check, sturmian box_counts, extract_modular_bin_events, intermittency.fano_factor, lcap.policy_rederive, phase22a, rf_lenses rate_variability, sessionK) have no ledger claim depending on them.
- Rows needing a rerun (rigid, n > 6,400, or n unknown; not off-path): 967; off the claim's run path: 29; n unknown: 77.
- Rows whose site output feeds the claim's verdict statistic (reader's call): 301 yes, 48 unclear, 755 no (informative only; it removes no row).

## Claims by rigid class used (rows on the run path)

| class | claims | rows | n range (all known n) |
|---|---|---|---|
| ZETA | 22 | 103 | 1,000–1,999,800 |
| RMT | 42 | 220 | 192–399,800 |
| LATTICE | 40 | 169 | 40–399,800 |
| CHAIN | 1 | 14 | 44,001–306,250 |
| SUBPOISSON | 23 | 176 | 214–399,791 |
| UNCLEAR | 40 | 183 | 46–7,137,058 |
| NONRIGID | 57 | 210 | 142–399,800 |

- Claims with at least one rigid input on the run path: 90; with n > 6,400: 68; with neither: 11.

## Per entry

| entry | claims | rows | classes (rows) | n range |
|---|---|---|---|---|
| `None` | 1 | 1 | UNCLEAR 1 | — |
| `arithmetic_toolkit:fano_curve` | 71 | 366 | LATTICE 93, NONRIGID 88, RMT 34, SUBPOISSON 23, UNCLEAR 84, ZETA 44 | 40–1,999,800 |
| `bridge.observer_b:sigma2_direct_1d` | 11 | 20 | NONRIGID 3, RMT 13, UNCLEAR 2, ZETA 2 | 600–100,000 |
| `cross_substrate.allen_avalanche:_avalanches` | 1 | 1 | UNCLEAR 1 | — |
| `cross_substrate.axes:II1_sigma2_at_L` | 23 | 281 | CHAIN 7, LATTICE 29, NONRIGID 54, RMT 59, SUBPOISSON 62, UNCLEAR 46, ZETA 24 | 200–7,137,058 |
| `cross_substrate.axes:II2_delta3_at_L` | 23 | 281 | CHAIN 7, LATTICE 29, NONRIGID 54, RMT 59, SUBPOISSON 62, UNCLEAR 46, ZETA 24 | 200–7,137,058 |
| `cross_substrate.longrange_discriminator:rate_aware_unfold` | 17 | 20 | NONRIGID 1, RMT 2, SUBPOISSON 1, UNCLEAR 16 | 1,500–2,500 |
| `cross_substrate.population_fingerprint:_avalanche_onsets` | 1 | 1 | UNCLEAR 1 | — |
| `cross_substrate.sturmian_hamiltonian_run:box_dim` | 1 | 4 | SUBPOISSON 4 | 8,000–200,000 |
| `derivflow.track0_harness:sigma2` | 6 | 17 | RMT 8, UNCLEAR 9 | 192–819 |
| `fullseq.transitions_1d:sigma2` | 4 | 8 | RMT 8 | 1,232–2,208 |
| `holonomy.transitions:sigma2_at` | 7 | 15 | NONRIGID 2, RMT 12, ZETA 1 | 600–1,200 |
| `lcap.policy_rederive60:sigma2_curves` | 2 | 6 | RMT 6 | 343–2,000 |
| `phase32b.per_cell_decomposition:per_cell_per_window_p7` | 3 | 3 | UNCLEAR 3 | 46–37,666 |
| `rigidgate.gate_probe:sigma2` | 7 | 78 | LATTICE 17, NONRIGID 9, RMT 19, SUBPOISSON 25, ZETA 8 | 343–2,000 |
| `universality:number_variance` | 2 | 2 | LATTICE 1, UNCLEAR 1 | 200–200 |

## Per claim

| claim | rows | rigid classes on path | n range | rerun rows | unknown n | cells | cells this pass |
|---|---|---|---|---|---|---|---|
| ALLEN_PERCELL_COHERE_POP_FRAGMENT | 15 | SUBPOISSON, UNCLEAR | 50–7,137,058 | 15 | 2 | 54 | 0 |
| ALLEN_PHASE24_REPLICATION | 4 | LATTICE | 184–89,939 | 4 | 0 | 24 | 0 |
| ALLEN_SINGLE_SESSION_TRIAGE | 7 | LATTICE, UNCLEAR | 3,142–89,939 | 7 | 0 | 31 | 0 |
| AM_FIB | 12 | SUBPOISSON | 8,000–200,000 | 12 | 0 | 24 | 0 |
| ARITH_POOLED_LONGRANGE_MARGINAL_ONLY | 19 | RMT, SUBPOISSON, ZETA | 2,000–8,001 | 14 | 0 | 14 | 4 |
| BAND_INVARIANCE_7TER10 | 1 | — | — | 0 | 0 | 0 | 0 |
| BINANCE_BTC_RANDOM | 1 | UNCLEAR | 107,888–399,600 | 1 | 0 | 2 | 0 |
| BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE | 1 | — | — | 0 | 0 | 0 | 0 |
| BRIDGE_FIX2_TWIN_SPATIAL | 1 | — | — | 0 | 0 | 0 | 0 |
| BRIDGE_GLUING_IDENTITY_SNR_LAW | 1 | RMT | 3,688–3,688 | 1 | 0 | 1 | 0 |
| BRIDGE_TRANSITIONS_GLUE | 3 | LATTICE, ZETA | 200–100,000 | 3 | 0 | 3 | 0 |
| BROCOT_SETTLED_N343_MORE_DATA | 20 | RMT | 343–2,000 | 17 | 0 | 51 | 0 |
| CROSSDOMAIN_PULSAR_33A | 7 | — | 1,160–89,970 | 6 | 0 | 22 | 0 |
| CROSS_ENGINE_BOTH_ORTHOGONAL | 1 | UNCLEAR | 46–37,666 | 1 | 0 | 11 | 0 |
| CROSS_ENGINE_INDEP_AXES | 3 | — | 184–89,939 | 3 | 0 | 22 | 0 |
| DELTA3_GROWTH_FIX_NOT_CANDIDATE | 13 | LATTICE, RMT, SUBPOISSON | 343–2,000 | 12 | 0 | 32 | 0 |
| DERIVFLOW_TAU_UNSAFE_USE_KSTAR | 1 | — | — | 0 | 0 | 0 | 0 |
| DSI_KSGUE | 3 | — | 184–89,939 | 3 | 0 | 22 | 0 |
| ESTIMAND_CENSUS_CLOSED | 1 | — | — | 0 | 0 | 0 | 0 |
| ESTIMAND_PER_REALIZATION_POLICY | 12 | RMT, SUBPOISSON | 1,500–2,500 | 9 | 0 | 9 | 0 |
| F1F0_REPMED | 3 | — | 184–89,939 | 3 | 0 | 22 | 0 |
| FM_BOUNDED_FITTER_RAIL | 2 | — | 1,030–2,979 | 0 | 0 | 0 | 0 |
| FM_FINDPEAKS_AUTOCORR_RHYTHM | 1 | LATTICE | 40–133 | 1 | 0 | 3 | 0 |
| FM_INTEGER_SPACING_CONFOUND | 3 | LATTICE | 967–29,969 | 3 | 0 | 9 | 0 |
| FM_ONESIDED_THRESHOLD_FAR_SIDE | 29 | LATTICE, RMT, SUBPOISSON, ZETA | 343–2,000 | 23 | 0 | 45 | 3 |
| FM_PAIRWISE_HOLONOMY_NOT_BOUND | 1 | RMT | 1,232–1,472 | 1 | 0 | 1 | 0 |
| FM_REPINT_RESOLUTION_COLLAPSE | 3 | LATTICE | 967–29,969 | 3 | 0 | 9 | 0 |
| FM_REPINT_SIGNAL_LEVEL_SCALAR | 3 | LATTICE | 967–29,969 | 3 | 0 | 9 | 0 |
| FM_SAMPLE_SIZE_BY_CLASS | 4 | LATTICE, RMT | 1,550–149,970 | 4 | 0 | 32 | 0 |
| FM_SIGMAHAT_GAP_POSITION | 3 | LATTICE | 967–29,969 | 3 | 0 | 9 | 0 |
| FM_SIGNIFICANCE_IS_WINDOW_DIAGNOSTIC | 4 | RMT, UNCLEAR | 192–819 | 4 | 0 | 8 | 0 |
| FM_THRESHOLD_UPCROSSING_TR | 5 | LATTICE, SUBPOISSON, UNCLEAR | 837–29,760 | 5 | 0 | 14 | 0 |
| FULLSEQ_HIGHER_ORDER_MEASURED | 1 | RMT | 1,232–1,472 | 1 | 0 | 1 | 0 |
| FULLSEQ_SATURATION_MECHANISM | 3 | RMT | 1,232–2,208 | 3 | 0 | 3 | 0 |
| FULLSEQ_UNFOLD_AFTER_POOL_RISK | 3 | RMT | 1,232–2,208 | 3 | 0 | 3 | 0 |
| FUNGAL_INTRINSIC_CLUSTERING | 2 | — | 78,991–293,799 | 2 | 0 | 6 | 0 |
| GAUSS_EISENSTEIN_RW_VARIANCE | 6 | SUBPOISSON | 12,006–49,979 | 6 | 0 | 16 | 0 |
| H1 | 3 | — | 184–89,939 | 3 | 0 | 22 | 0 |
| H2 | 3 | LATTICE | 11,950–89,939 | 3 | 0 | 10 | 0 |
| HOLONOMY_ADD7_ATTRIBUTION_REFUTED | 4 | RMT | 600–600 | 4 | 0 | 4 | 0 |
| HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR | 8 | RMT | 600–600 | 8 | 0 | 8 | 0 |
| HOLONOMY_CENSUS_KAG | 4 | RMT | 600–892 | 4 | 0 | 6 | 0 |
| HOLONOMY_OP1_SURROGATE_UNFOLD | 17 | RMT, UNCLEAR | 1,200–1,200 | 10 | 0 | 10 | 0 |
| HOLONOMY_P1_LAW_OOS_CONFIRMED | 2 | RMT | 600–600 | 2 | 0 | 2 | 0 |
| HOLONOMY_P1_UNFOLD_WINDOW | 6 | RMT, ZETA | 600–1,000 | 6 | 0 | 6 | 0 |
| IC_ARC_APPARATUS_BUILT | 42 | LATTICE, RMT, UNCLEAR, ZETA | 1,500–89,970 | 37 | 6 | 75 | 0 |
| IC_CROSS_DOMAIN_ENVELOPE | 4 | — | 55,741–173,122 | 4 | 0 | 4 | 0 |
| IC_H1_STRUCTURAL_READING_WALKED_BACK | 23 | RMT, UNCLEAR | 233–59,924 | 14 | 6 | 24 | 0 |
| IC_QUADRANT_ORDER_BLIND | 9 | LATTICE, UNCLEAR, ZETA | 11,992–89,970 | 9 | 0 | 29 | 0 |
| IC_RF_AQ_MARGINAL_DOMINATED | 15 | LATTICE, RMT, SUBPOISSON, UNCLEAR, ZETA | 1,588–47,970 | 15 | 3 | 39 | 0 |
| INVARIANCE_DUAL_GRID_GUARD | 2 | RMT | 600–600 | 2 | 0 | 2 | 0 |
| KSGUEMED_UNBIASED_PROXY | 6 | UNCLEAR | 1,030–89,310 | 4 | 1 | 8 | 0 |
| KSTAR_CONSTRAINED_EIGENVECTOR_SEPARATION | 2 | RMT, UNCLEAR | 807–819 | 2 | 0 | 2 | 0 |
| KURAMOTO_KAXIS_IEI | 4 | LATTICE, UNCLEAR | 184–89,939 | 4 | 0 | 26 | 0 |
| LCAP_AQ_FLOOR_ONE_SIDED | 12 | LATTICE, RMT, UNCLEAR, ZETA | 1,588–47,970 | 12 | 0 | 39 | 0 |
| LCAP_CAPS_FP_BINDING | 13 | RMT | 343–2,000 | 12 | 0 | 36 | 0 |
| LFN_ZEROS_NULL_BEYOND_RMT | 16 | RMT, ZETA | 4,854–75,989 | 16 | 0 | 46 | 0 |
| LIOUVILLE_NULL_ORTHO | 4 | — | 270–3,930 | 0 | 0 | 0 | 0 |
| LLM_ATTN_TARGET_JUMPS_ARCH_DESCRIPTOR | 5 | LATTICE, UNCLEAR | 51–29,969 | 5 | 1 | 18 | 0 |
| MERTENS_NULL_ORTHO | 3 | — | 6,446–57,959 | 3 | 0 | 8 | 0 |
| NANOGRAV_STRUCTURAL_MISMATCH | 3 | — | 147–89,940 | 3 | 0 | 18 | 0 |
| NET_DURABLE_METHOD_GAIN | 21 | RMT, SUBPOISSON | 1,500–2,500 | 16 | 6 | 10 | 0 |
| NET_POOLED_LONGRANGE_CAVEAT | 19 | RMT, SUBPOISSON, ZETA | 2,000–8,001 | 14 | 0 | 14 | 4 |
| NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN | 2 | UNCLEAR | 340–14,349 | 2 | 1 | 7 | 0 |
| NT_INSTRUMENT_VALIDATION | 17 | LATTICE, UNCLEAR, ZETA | 965–1,999,800 | 17 | 0 | 44 | 0 |
| P32B_SESSION_INDEPENDENT_AXES | 1 | UNCLEAR | 3,198–89,369 | 1 | 0 | 6 | 0 |
| P34AD_ARITH_ORTHOGONAL_SURVEY | 15 | SUBPOISSON, ZETA | 4,854–75,989 | 14 | 0 | 42 | 0 |
| P34E_SARNAK_ANOMALY_REPLICATED | 5 | RMT, UNCLEAR | 834–66,269 | 5 | 0 | 15 | 0 |
| P34FG_E_BIANCHI_PIPELINES | 6 | RMT | 13,142–66,269 | 6 | 0 | 14 | 0 |
| P36_TRACK0_REGRESSION_PASS | 2 | SUBPOISSON | 20,614–77,459 | 2 | 0 | 6 | 0 |
| P36_TRACK11_CHIALVO | 5 | LATTICE | 845–19,899 | 4 | 0 | 14 | 0 |
| P36_TRACK14_KANEKO_GCM | 2 | — | 13,454–74,974 | 2 | 0 | 4 | 0 |
| P36_TRACK4_CLOSED | 3 | LATTICE | 405–20,074 | 3 | 2 | 5 | 0 |
| P36_TRACK4_CONTINUOUS_FRONTEND | 3 | LATTICE | 405–20,074 | 3 | 2 | 5 | 0 |
| P36_TRACK4_F1_ALPHA_INTRINSIC | 2 | LATTICE | — | 1 | 1 | 0 | 0 |
| P36_TRACK4_F1_HILBERT | 3 | LATTICE | 405–20,074 | 3 | 2 | 5 | 0 |
| P36_TRACK4_F2_KDE | 1 | LATTICE | 3,590–20,074 | 1 | 0 | 3 | 0 |
| P36_UNIFYING_TAXONOMY | 3 | LATTICE, SUBPOISSON | 3,590–74,974 | 3 | 1 | 6 | 0 |
| PERWINDOW_DISCIPLINE | 4 | UNCLEAR | 11,950–89,939 | 4 | 0 | 16 | 0 |
| PHASE20_BGP_POC | 2 | LATTICE, UNCLEAR | — | 2 | 2 | 0 | 0 |
| PHASE21_23_26_GRB_POC | 11 | LATTICE, RMT, UNCLEAR, ZETA | 340–76,799 | 11 | 1 | 40 | 0 |
| PHASE25_GLM_FIT_CEILING | 1 | — | — | 0 | 0 | 0 | 0 |
| PHASE28_H2_NOT_LOCAL | 4 | UNCLEAR | 184–89,729 | 4 | 0 | 40 | 0 |
| PHASE30_KURAMOTO_NO_MECHANISM | 15 | LATTICE, SUBPOISSON, UNCLEAR | 184–99,974 | 15 | 0 | 72 | 0 |
| PHYSBIO_FIRSTPASS_CLASSIFICATIONS | 9 | SUBPOISSON | 142–399,799 | 8 | 0 | 28 | 0 |
| PLANAT_SCOPE | 1 | UNCLEAR | 609–698 | 1 | 0 | 1 | 0 |
| PREAMBLE_PLL_BANK_UNUSED | 1 | — | — | 0 | 0 | 0 | 0 |
| PRIMES_SIGMA_HAT | 9 | LATTICE, SUBPOISSON, UNCLEAR, ZETA | 7,950–29,970 | 9 | 2 | 21 | 0 |
| PVC11_V1_ARS_SUITE | 8 | UNCLEAR | 184–270,399 | 8 | 0 | 38 | 0 |
| QMAX200_REQUIRED | 4 | UNCLEAR | 238–64,049 | 4 | 0 | 30 | 0 |
| QPO_909HZ | 2 | UNCLEAR | — | 2 | 2 | 0 | 0 |
| R3_ARTIFACT_BASELINES | 1 | — | — | 0 | 0 | 0 | 0 |
| RATEMATCH_DKS_RESIDUAL_LOWRATE | 3 | UNCLEAR | 11,950–53,969 | 3 | 0 | 11 | 0 |
| RATE_SEED_DEPENDENT_SURVIVES_KSTAR | 4 | RMT, UNCLEAR | 192–819 | 4 | 0 | 8 | 0 |
| RATE_STRATIFIED_DISCIPLINE | 2 | UNCLEAR | 3,142–89,579 | 2 | 0 | 10 | 0 |
| RECON_NEURAL_PERUNIT_MARGINAL | 19 | RMT, UNCLEAR | 200–89,310 | 10 | 1 | 20 | 0 |
| RECON_PRINCIPLE_MARGINAL_NOT_CLASS | 50 | LATTICE, RMT, SUBPOISSON, UNCLEAR, ZETA | 392–89,970 | 43 | 0 | 93 | 4 |
| RECON_ZETA_HYPER_RIGID | 48 | LATTICE, RMT, SUBPOISSON, ZETA | 343–2,000 | 34 | 0 | 40 | 3 |
| RIGIDGATE_CHARACTERIZED | 56 | LATTICE, RMT, SUBPOISSON, ZETA | 343–2,000 | 47 | 0 | 69 | 6 |
| RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE | 69 | LATTICE, RMT, SUBPOISSON, ZETA | 343–2,000 | 55 | 0 | 93 | 6 |
| RIGIDGATE_RATE_ANNOTATIONS | 1 | — | — | 0 | 0 | 0 | 0 |
| SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | 56 | LATTICE, RMT, SUBPOISSON, ZETA | 343–2,000 | 47 | 0 | 69 | 6 |
| SOLAR_INTRINSIC_RESIDUAL | 2 | — | 107,882–399,799 | 2 | 1 | 2 | 0 |
| SYNTH_8CLASS_KNN | 9 | LATTICE, RMT, ZETA | 107,476–399,800 | 9 | 0 | 18 | 0 |
| SYNTH_PURE_CLASS_RECOVERY | 10 | LATTICE, RMT | 1,550–149,970 | 10 | 0 | 50 | 0 |
| TAU_OVERPARAM_F3_WRONG_IID | 2 | RMT, UNCLEAR | 807–819 | 2 | 0 | 2 | 0 |
| TWO_ENGINE_ARCH | 3 | LATTICE | — | 2 | 2 | 0 | 0 |
| V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS | 2 | UNCLEAR | 46–37,666 | 2 | 1 | 11 | 0 |
| V1_SIDE_CLOSURE_STATUS | 3 | UNCLEAR | 46–37,666 | 3 | 2 | 11 | 0 |
| XSUB_FINGERPRINTS | 162 | CHAIN, LATTICE, SUBPOISSON, UNCLEAR, ZETA | 214–7,137,058 | 160 | 0 | 320 | 2 |
| ZBETA_WINDOW_DIAGNOSTIC_NOT_RESULT | 4 | RMT, UNCLEAR | 192–819 | 4 | 0 | 8 | 0 |
| ZETA_2000_GUE | 5 | ZETA | 2,000–399,800 | 5 | 0 | 7 | 1 |

## Claims with no row needing a rerun (not lifted by input class alone; for Will)

BAND_INVARIANCE_7TER10, BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE, BRIDGE_FIX2_TWIN_SPATIAL, DERIVFLOW_TAU_UNSAFE_USE_KSTAR, ESTIMAND_CENSUS_CLOSED, FM_BOUNDED_FITTER_RAIL, LIOUVILLE_NULL_ORTHO, PHASE25_GLM_FIT_CEILING, PREAMBLE_PLL_BANK_UNUSED, R3_ARTIFACT_BASELINES, RIGIDGATE_RATE_ANNOTATIONS

## Rerun plan

- Cells: 1889 (FROZEN_GENERATOR 509, PIPELINE_DATA 323, PIPELINE_TSYNTH 1027, ZETA_FILE 30). A cell is (entry, input source, factor-2 n bin); the site runs at the bin's largest n, the control at the bin's lower edge (A9.5a).
- Runnable in this pass (A9.5a: ZETA_FILE with an R): 23; cells whose n exceeds the pool (UNRUN, cost): 213.
- How inputs are produced: ZETA_FILE: disjoint stretches of n zeros from `odlyzko_zeros6.txt` (the claim's own first), through the claim's own unfolding extracted verbatim; FROZEN_GENERATOR: 20 seeds through the claim's generator under the frozen finder; PIPELINE_TSYNTH: the claim's data through `joint_q_profile`'s band pooling to `t_synth` per q; PIPELINE_DATA: the claim's data pipeline.

| cell | entry | producer | class | n (site) | windows | claims | this pass |
|---|---|---|---|---|---|---|---|
| c721e87ca23 | `arithmetic_toolkit:fano_curve` | ZETA_FILE | ZETA | 2,000 | 1, 2, 5, 20, 999.5 | ZETA_2000_GUE | run |
| c0807a70ab6 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 50 | NET_POOLED_LONGRANGE_CAVEAT, RECON_PRINCIPLE_MARGINAL_NOT_CLASS | run |
| c1e5d4eb0ad | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | FM_ONESIDED_THRESHOLD_FAR_SIDE | run |
| c3dd8ae22a6 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| c70c5f101eb | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 50 | ARITH_POOLED_LONGRANGE_MARGINAL_ONLY | run |
| ca361260086 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| cd41d14eaa7 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 2,000 | 5.99226 | RECON_ZETA_HYPER_RIGID | run |
| c4da237a295 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 4,000 | 50 | ARITH_POOLED_LONGRANGE_MARGINAL_ONLY | run |
| cfb55f81448 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 4,000 | 50 | NET_POOLED_LONGRANGE_CAVEAT, RECON_PRINCIPLE_MARGINAL_NOT_CLASS | run |
| c70aa5bc64b | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 10,000 | 50 | XSUB_FINGERPRINTS | run |
| c1c8b00d551 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 50 | ARITH_POOLED_LONGRANGE_MARGINAL_ONLY | run |
| c40964155b4 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | FM_ONESIDED_THRESHOLD_FAR_SIDE | run |
| c550e139bdc | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| c60772d0c71 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 50 | NET_POOLED_LONGRANGE_CAVEAT, RECON_PRINCIPLE_MARGINAL_NOT_CLASS | run |
| c6ef773ae16 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 5.99226 | RECON_ZETA_HYPER_RIGID | run |
| c93ab3f90c4 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| c650c708fe5 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 4,000 | 50 | NET_POOLED_LONGRANGE_CAVEAT, RECON_PRINCIPLE_MARGINAL_NOT_CLASS | run |
| c67fbe82533 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 4,000 | 50 | ARITH_POOLED_LONGRANGE_MARGINAL_ONLY | run |
| c4b58e73a62 | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 10,000 | 50 | XSUB_FINGERPRINTS | run |
| c4d8e6c85e4 | `rigidgate.gate_probe:sigma2` | ZETA_FILE | ZETA | 2,000 | 5.99226 | RECON_ZETA_HYPER_RIGID | run |
| c624934df6f | `rigidgate.gate_probe:sigma2` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| c70d341d151 | `rigidgate.gate_probe:sigma2` | ZETA_FILE | ZETA | 2,000 | 40 | FM_ONESIDED_THRESHOLD_FAR_SIDE | run |
| ca2ec01032b | `rigidgate.gate_probe:sigma2` | ZETA_FILE | ZETA | 2,000 | 40 | RIGIDGATE_CHARACTERIZED, RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF | run |
| c5dde8b57fe | `arithmetic_toolkit:fano_curve` | ZETA_FILE | ZETA | 100,000 | 1, 2, 5, 20, 49999.5 | ZETA_2000_GUE | not run |
| cfc96b8d006 | `arithmetic_toolkit:fano_curve` | ZETA_FILE | ZETA | 100,000 | 1, 2, 5, 20, 49999.5 | ZETA_2000_GUE | not run |
| cf94f103187 | `bridge.observer_b:sigma2_direct_1d` | ZETA_FILE | ZETA | 1,000 | 16.667, 33.333, 66.667 | HOLONOMY_P1_UNFOLD_WINDOW | not run |
| c790d0dc6d4 | `bridge.observer_b:sigma2_direct_1d` | ZETA_FILE | ZETA | 100,000 | 2, 5, 10, 20 | BRIDGE_TRANSITIONS_GLUE | not run |
| c7e3b200d65 | `cross_substrate.axes:II1_sigma2_at_L` | ZETA_FILE | ZETA | 100,000 | 50 | XSUB_FINGERPRINTS | not run |
| cd2dbf35bff | `cross_substrate.axes:II2_delta3_at_L` | ZETA_FILE | ZETA | 100,000 | 50 | XSUB_FINGERPRINTS | not run |
| c99e9f333d4 | `holonomy.transitions:sigma2_at` | ZETA_FILE | ZETA | 1,000 | 16.667, 33.333, 66.667 | HOLONOMY_P1_UNFOLD_WINDOW | not run |

(The other 1859 cells are listed in `r59/plan.jsonl`.)

## Control points

| n (bin edge) | R | L (mean spacings) |
|---|---|---|
| 25 | 400 | 1, 5, 20 |
| 50 | 400 | 1, 5, 20 |
| 100 | 400 | 1, 2, 5, 8, 20 |
| 200 | 400 | 1, 2, 3, 5, 5.6, 6, 6.86, 7.42, 7.8, 8, 12, 17.48, 20, 30, 40, 50, 70 |
| 400 | 400 | 0.243, 0.269, 0.271, 1, 2, 5, 6.83, 7.022, 7.42, 8, 8.41, 8.439, 10, 10.92, 13.88, 15.34, 17.48, 20, 40, 50, 110.686, 304, 349 |
| 800 | 400 | 0.0026, 0.25, 0.623, 1, 2, 3, 5, 6, 6.83, 6.86, 7.42, 8, 10, 12, 14.986, 16.667, 17.24, 17.48, 20, 20.86, 21.8, 22.81, 23.12, 24, 26.06, 26.34, 30, 30.24, 30.38, 30.72, 30.82, 31, 32.12, 33.1, 33.333, 40, 50, 66.667, 70, 100, 110.686, 121.552, 1355.12 |
| 1,600 | 400 | 0.0377, 0.25, 1, 2, 3, 5, 5.99226, 6, 6.83, 6.86, 8, 10, 12, 14.986, 20, 22.81, 30, 30.24, 30.38, 30.72, 30.82, 31, 32.12, 33.1, 40, 50, 70, 100, 110.686, 121.552, 999.5, 1355.12 |
| 3,200 | 400 | 0.0193, 1, 2, 5, 10, 14.986, 20, 22.81, 50, 121.552, 1355.12 |
| 6,400 | 400 | 1, 2, 5, 14.986, 20, 22.81, 49.176, 50, 99, 121.552, 1355.12, 4874.5 |
| 12,800 | 400 | 1, 2, 5, 20, 22.81, 49.176, 50, 52.422, 99, 1355.12, 2710.01 |
| 25,600 | 200 | 0.002787, 1, 2, 5, 5.5, 17.499, 20, 20.695, 22.81, 24.999, 49.176, 50, 52.422, 99, 1355.12, 2710.01, 18640.5 |
| 51,200 | 100 | 0.0035, 0.00353, 1, 2, 5, 10, 20, 22.81, 50, 52.422, 1355.12, 2710.01, 49999.5 |
| 102,400 | UNRUN (cost) | 0.01097, 0.011, 1, 2, 5, 15.139, 20, 20.711, 50, 52.422, 2710.01 |
| 204,800 | UNRUN (cost) | 1, 2, 5, 20, 30, 30.902, 35.914, 36.603, 38.281, 52.422, 2710.01 |
| 409,600 | UNRUN (cost) | 1, 5, 20, 52.422, 2710.01 |
| 819,200 | UNRUN (cost) | 1, 5, 20 |
| 1,638,400 | UNRUN (cost) | 1, 5, 20 |

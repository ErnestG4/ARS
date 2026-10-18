# F22 anchoring / origin — legacy sweep results (round 56)

- **Rule and test:** PATTERNS.md A9 (family, signatures, T22), A9.1 (recall), A9.2 (sizes, site parameters),
  A9.3 (successor after the witness VOID at L = 3). Code: `f22_search.py`, `dispose_F22.py`, `t22.py`,
  `t22_summary.py`. Per-site evidence: `t22/<entry>.json`; summary: `t22/_SUMMARY.json`.
- **Scope:** the legacy tree only. The specarith items (Stage 1/2 block pair sums) are the specarith session's;
  their 21 hit groups are OUT_OF_SCOPE here.
- **Grade:** dispositions SESSION; RED / WITHIN_SE are TEST.

## Search and dispositions
- 429 hits (blob, line) over the frozen 0b universe (16 revs), 202 paths; both recall witnesses met after A9.1.
- 330 groups (path, blob, enclosing): FP 198, SHAPE 111 (83 at the pin), OUT_OF_SCOPE 21.

## Witness pair (L = 10, n = 1,600, 20 seeds)
| reference | D_J (jittered lattice) | D_P (Poisson) | D_G (GUE) |
|---|---|---|---|
| count variance, integer windows anchored at 0 | 9.97 | 0.67 | 1.34 |
| same, anchored at the first event | 9.71 | 0.74 | 1.46 |
| same, averaged over 64 grid phases | 0.42 | 0.03 | 0.29 |

The pair splits. At L = 3 it did not (D_P = 1.51 / 1.31): kept in `t22/sealed_fail/_witness.A9.json` (A9.3).

## Site results at the pin (D = median over seeds of max_u |stat(u) − stat(0)| / SE; worst live leaf)
| site | result | D_G | D_P | D_J |
|---|---|---|---|---|
| `universality.number_variance` | RED | 1.94 | 0.87 | 1.93 |
| `sessionK/nns_stats.number_variance` | RED | 1.53 | 0.40 | 1.88 |
| `bridge/observer_b.sigma2_direct_1d` | RED | 1.10 | 0.18 | 29.7 |
| `fullseq/transitions_1d.sigma2` | RED | 1.10 | 0.18 | 29.7 |
| `cross_substrate/axes.II1_sigma2_at_L` (+ `_window_starts`) | RED | 1.29 | 0.46 | 1.96 |
| `approximability/panel_B_cleanroom.sigma2_curve` (via II1) | RED | 1.78 | 0.60 | 1.69 |
| `arithmetic_toolkit.fano_curve` (+ `_F_at`) | RED | 1.50 | 0.22 | 1.90 |
| `run_primes_scaling.fano_scaling_row` (via fano_curve) | RED | 1.50 | 0.22 | 1.90 |
| `intermittency.fano_factor` | RED | 1.46 | 0.03 | 1.96 |
| `phase32b/per_cell_decomposition.per_cell_per_window_p7` | RED | 2.02 | 0.61 | 0.58 |
| `cross_substrate/population_fingerprint._avalanche_onsets` | RED (margin: D_P 0.97) | 1.77 | 0.97 | 2.02 |
| `cross_substrate/allen_avalanche._avalanches` | RED (margin: D_P 0.88) | 1.42 | 0.88 | 1.96 |
| `extractors.extract_modular_bin_events` | RED (margin: D_P 0.97) | 1.53 | 0.97 | 26.1 |
| `approximability/panel_A_gate.box_dim_from_eigs` | RED | 1.26 | 0.80 | 1.28 |
| `cross_substrate/sturmian_hamiltonian_run.box_dim` | RED (margin: D_P 0.99) | 1.07 | 0.99 | 1.25 |
| `…/sturmian_hamiltonian_run.box_counts`, `dimension_theory_check.box_counts` | RED (margin: D_P 0.90) | 1.22 | 0.90 | 1.30 |
| `approximability/panel_B_farey.window_gate` | RED (D_G 1.04) | 1.04 | 0.10 | 1.15 |
| `cross_substrate/axes.II2_delta3_at_L` | WITHIN_SE | 0.55 | 0.23 | 0.67 |
| `sessionK/nns_stats.delta3` | WITHIN_SE | 0.18 | 0.15 | 0.32 |
| `arsrh` sigma2 copies (phase3, phase3b, phase5c counts, phase5d, scout_zeta, taskB_falpha; step 0.25) | WITHIN_SE | 0.20 | 0.02 | 0.31 |
| `arsrh` sampled Var S (phase6 measure, phase7, scout8/9 varS; 8 points per spacing) | WITHIN_SE | ≤ 0.01 | ≤ 0.001 | ≤ 0.26 |
| `derivflow/track0_harness.sigma2` (step 0.5) | WITHIN_SE | 0.54 | 0.08 | 1.36 |
| `cross_substrate/longrange_discriminator.rate_aware_unfold` | WITHIN_SE | 0.16 | 0.02 | 0.52 |
| `phase22a/ars_classify.unfold_unit_mean_windowed` | WITHIN_SE | 0.40 | 0.18 | 0.49 |
| `sessionK/partC_refusal_zoo._density_cv` | WITHIN_SE | 0.97 | 0.10 | 1.21 |
| `rigidgate/gate_probe.sigma2`, `lcap/policy_rederive{,60}.sigma2_curves`, `holonomy/transitions.sigma2_at`, `rf_lenses/threadA.rate_variability` | UNTESTABLE (import audit: live-tree imports; pre-audit outcome RED for all five) | | | |

Pin rows in all: RED 20, WITHIN_SE 16, UNTESTABLE 27, UNTESTABLE_INLINE 20. UNTESTABLE covers population count
matrices, the import-audit failures above, functions with no event input and curve-out rate envelopes;
UNTESTABLE_INLINE covers the PLL lock-onset Fano drivers and the phase31b / phase38 per-window p-adic drivers.

## Reading
- The separation is the one the family predicts. Sliding windows from the first event at unit stride
  (`number_variance`, `sigma2_direct_1d`, `fullseq.sigma2`) read D_J ≈ 30; the same estimator at stride 0.25
  (the arsrh copies) reads 0.31 on the same jittered lattice; dense S(x) sampling reads ≤ 0.26.
- On the realistic input (GUE) the movement is per realization: a rigid spectrum's window counts change only
  through edge events, so moving a single grid moves the estimate by more than its replicate SE. The 64-phase
  reference reads 0.29 on the same input, so averaging over the phase removes it (G1b calibrator rule).
- Seven REDs have a control D_P between 0.80 and 0.99; their margin over the stationary floor is small and is
  shown above rather than hidden.
- Not tested: windows of ≲ 3 spacings (A9.3), so leaves such as Fano F at T = 1 are VOID leaves, and the
  specarith (B) case itself is outside what T22 can test.
- A RED shows the shape moves its statistic on a constructed input. Whether it moved a banked number is Task 3's
  question.

## Ledger
`ledger/f22_import.py` adds 309 F22 sites (FP 198, SHAPE 111) and 30 claim links (21 claims). The flag
`F22_anchoring` (TEST) is raised on 6 claims through 7 RED sites. The status tally does not change (all six were
already flagged or re-scoped); five claims' status grade rises from SESSION to TEST.

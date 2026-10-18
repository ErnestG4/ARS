# F22 anchoring / origin — legacy sweep results (round 56; re-graded under A9.4, round 57)

- **Rule and test:** PATTERNS.md A9 (family, signatures, T22), A9.1 (recall), A9.2 (sizes, site parameters),
  A9.3 (successor after the witness VOID at L = 3), A9.4 (round 57: frozen-commit imports, recalibrated RED rule;
  the current grades). Code: `f22_search.py`, `dispose_F22.py`, `t22.py`,
  `t22_summary.py`. Per-site evidence: `t22/<entry>.json`; summary: `t22/_SUMMARY.json`.
- **Scope:** the legacy tree only. The specarith items (Stage 1/2 block pair sums) are the specarith session's;
  their 21 hit groups are OUT_OF_SCOPE here.
- **Grade:** dispositions SESSION; RED / WITHIN_NULL (A9.4) are TEST.

## Round 57 re-grade (A9.4, current)
Rule (committed before the run, `087c0e7`):
- Per realization and leaf, m = the maximum shift over offsets and transforms. The site statistic T is the median
  of m over the 20 GUE seeds.
- RED iff T > θ, where θ = max(q99 Poisson, q99 CUE) of the same m over R = 400 null realizations each. The nulls
  have n = 1,600; the CUE null is `engine/refs.cue` with a random rotation per realization. Each null runs through
  the site's own call and window lengths.
- θ's 95% interval comes from 1,000 bootstrap resamples. MARGIN means some leaf's T falls inside that interval.
- Arms in sealed order: A (the statistic's own units), then N (each input's replicate-SE units).

**Witness (L = 10, realistic input J, the two null pools).** Arm A does not split; arm N splits, so **arm N
grades**. The expectation stated before the run in A9.4 was that arm A would not split.

| reference | arm A: T vs θ (q99 P / CUE) | arm N: T vs θ (q99 P / CUE; θ 95%) |
|---|---|---|
| anchored at 0 | 0.313 vs 1.70 (1.70 / 0.260): WITHIN_NULL | **9.97** vs 3.67 (1.43 / 3.67; 3.47–4.22): RED |
| anchored at the first event | 0.333 vs 1.55 (1.55 / 0.264): WITHIN_NULL | **9.71** vs 3.59 (1.33 / 3.59; 3.35–4.39): RED |
| 64-phase average | 0.0032 vs 0.046 (0.046 / 0.012): WITHIN_NULL | 0.419 vs 0.514 (0.050 / 0.514; 0.46–0.58): WITHIN_NULL |

- In arm A the Poisson null sets θ, as stated before the run: its count variance is about L, against about 0.6 for
  the lattice and CUE. The lattice's shift (0.31) is above the CUE q99 (0.26) but below Poisson's (1.70).
- In arm N the CUE null sets θ for the witness. It also sets θ for the worst leaf of all 39 entries below, and for
  every live leaf except some leaves of four entries (`box_counts` ×2, `phase22a`, `per_window_p7`). In SE units a
  rigid translation-invariant spectrum moves by up to 1.5–4.3 SE at its 99th percentile in 25 of the 39 entries,
  so A9.3's fixed 1 SE lay inside the floor. The θ of the dense-sampling or fine-stride arsrh copies is far smaller
  (0.04–0.79).
- The 64-phase average stays below its threshold (0.42 against 0.51, a ratio of 0.81). The anchored references
  exceed theirs by a factor of 2.7.
- The A9.3 witness, rerun unchanged, reproduces exactly (D_J 9.97 / 9.71, D_P 0.67 / 0.74, average 0.42).

**Frozen imports** (`t22/_frozen_probe.json`; every worker's audit is in its JSON as `modules_from_pin`).
- `rigidgate.gate_probe`, `lcap.policy_rederive`, `lcap.policy_rederive60` and `holonomy.transitions` now load
  only pin blobs (10, 12, 12 and 2 legacy modules). Each audit is clean.
- `rf_lenses.threadA_wiener_khinchin` cannot be frozen: the pinned `signal_gen.py` imports `scanner` from
  `riemann_explorer`, which is not in the commit. `rate_variability` (numpy-only) runs as an A5 verbatim def from
  the pinned blob, declared before the run.
- So **all five former import-audit failures are now testable**.
- The audit was red-pathed once: a one-line change to an archive copy read as a sha mismatch.
- Every entry's A9.3 numbers, recomputed in the same run from the same evaluations, equal the committed ones
  (D_G, D_P, D_J to 1e−9, all 39 entries). The five former failures reproduce their pre-audit A9.3 RED.

**Old → new, every T22 entry** (arm N; T and θ in replicate-SE units; worst leaf = largest T/θ):

| entry | A9.3 | A9.4 (arm N) | worst leaf | T | θ (95%) | q99 P / CUE | live / void leaves | arm A: T vs θ |
|---|---|---|---|---|---|---|---|---|
| `A5:arsrh/phase3_sigma2.py:sigma2` | WITHIN_SE | WITHIN_NULL | value | 0.201 | 0.787 (0.69–0.926) | 0.0724 / 0.787 | 1 / 0 | WITHIN_NULL: 0.00484 vs 0.0671 |
| `A5:arsrh/phase3b_curvature.py:sigma2` | WITHIN_SE | WITHIN_NULL | value | 0.201 | 0.787 (0.69–0.926) | 0.0724 / 0.787 | 1 / 0 | WITHIN_NULL: 0.00484 vs 0.0671 |
| `A5:arsrh/phase5c_followups.py:counts` | WITHIN_SE | WITHIN_NULL | L10.var | 0.201 | 0.787 (0.703–0.937) | 0.0724 / 0.787 | 2 / 0 | WITHIN_NULL: 0.000628 vs 0.00451 |
| `A5:arsrh/phase5d_maass_gate.py:sigma2` | WITHIN_SE | WITHIN_NULL | value | 0.201 | 0.787 (0.69–0.926) | 0.0724 / 0.787 | 1 / 0 | WITHIN_NULL: 0.00484 vs 0.0671 |
| `A5:arsrh/phase6_r040_run.py:measure` | WITHIN_SE | WITHIN_NULL | value[0] | 0.00315 | 0.0432 (0.0365–0.0563) | 0.00582 / 0.0432 | 3 / 0 | WITHIN_NULL: 0.000716 vs 0.0213 |
| `A5:arsrh/phase7_exact_moments.py:sampled_var` | WITHIN_SE | WITHIN_NULL | value | 0.00315 | 0.0432 (0.0366–0.057) | 0.00582 / 0.0432 | 1 / 0 | WITHIN_NULL: 0.000199 vs 1.33 |
| `A5:arsrh/scout8_intercept_collision.py:varS` | WITHIN_SE | WITHIN_NULL | varS | 0.00315 | 0.0432 (0.037–0.0544) | 0.00582 / 0.0432 | 1 / 0 | WITHIN_NULL: 0.000199 vs 1.33 |
| `A5:arsrh/scout9_audit_the_prediction.py:varS` | WITHIN_SE | WITHIN_NULL | varS | 0.00315 | 0.0432 (0.037–0.0544) | 0.00582 / 0.0432 | 1 / 0 | WITHIN_NULL: 0.000199 vs 1.33 |
| `A5:arsrh/scout_zeta_longrange_window.py:sigma2` | WITHIN_SE | WITHIN_NULL | value | 0.201 | 0.787 (0.69–0.926) | 0.0724 / 0.787 | 1 / 0 | WITHIN_NULL: 0.00484 vs 0.0671 |
| `A5:arsrh/taskB_falpha.py:sigma2` | WITHIN_SE | WITHIN_NULL | value | 0.201 | 0.787 (0.69–0.926) | 0.0724 / 0.787 | 1 / 0 | WITHIN_NULL: 0.00484 vs 0.0671 |
| `A5:run_primes_scaling.py:fano_scaling_row` | RED | WITHIN_NULL | F20 | 1.5 | 2.92 (2.64–3.33) | 1.03 / 2.92 | 3 / 0 | WITHIN_NULL: 0.0255 vs 0.085 |
| `approximability.panel_A_gate:box_dim_from_eigs` | RED | WITHIN_NULL | value | 1.26 | 3.21 (2.72–3.44) | 1.74 / 3.21 | 1 / 0 | WITHIN_NULL: 0.000861 vs 0.00284 |
| `approximability.panel_B_cleanroom:sigma2_curve` | RED | WITHIN_NULL | value[3] | 1.78 | 3.72 (3.39–4.11) | 1.72 / 3.72 | 8 / 0 | WITHIN_NULL: 0.0478 vs 0.308 |
| `approximability.panel_B_farey:window_gate` | RED | WITHIN_NULL (MARGIN) | max_gap_ratio | 0.00892 | 0.00936 (0.00879–0.01) | 0.00547 / 0.00936 | 2 / 0 | WITHIN_NULL: 0.00144 vs 0.00607 |
| `arithmetic_toolkit:fano_curve` | RED | WITHIN_NULL | F_at_20 | 1.5 | 2.92 (2.63–3.36) | 1.03 / 2.92 | 3 / 0 | WITHIN_NULL: 0.0255 vs 0.085 |
| `bridge.observer_b:sigma2_direct_1d` | RED | WITHIN_NULL | value | 1.1 | 2.67 (2.5–3.1) | 0.334 / 2.67 | 1 / 0 | WITHIN_NULL: 0.0362 vs 0.31 |
| `cross_substrate.allen_avalanche:_avalanches` | RED | WITHIN_NULL | durations.var | 1.41 | 3.55 (3.23–3.95) | 2.6 / 3.55 | 4 / 0 | WITHIN_NULL: 4.46 vs 9.46 |
| `cross_substrate.axes:II1_sigma2_at_L` | RED | WITHIN_NULL | L10 | 1.29 | 4.31 (3.57–4.8) | 1.19 / 4.31 | 1 / 0 | WITHIN_NULL: 0.102 vs 1.37 |
| `cross_substrate.axes:II2_delta3_at_L` | WITHIN_SE | WITHIN_NULL | L10 | 0.546 | 1.5 (1.37–1.64) | 1.15 / 1.5 | 1 / 0 | WITHIN_NULL: 0.00236 vs 0.0439 |
| `cross_substrate.dimension_theory_check:box_counts` | RED | WITHIN_NULL (MARGIN) | value[11] | 2.34 | 3.71 (3.16–4.16) | 2.64 / 3.71 | 18 / 0 | WITHIN_NULL: 15.5 vs 40 |
| `cross_substrate.longrange_discriminator:rate_aware_unfold` | WITHIN_SE | WITHIN_NULL | rtilde | 0.0299 | 0.0479 (0.0439–0.0525) | 0.0433 / 0.0479 | 3 / 0 | WITHIN_NULL: 0.000236 vs 0.000342 |
| `cross_substrate.population_fingerprint:_avalanche_onsets` | RED | WITHIN_NULL | cv | 1.77 | 3.63 (3.37–4.06) | 3.18 / 3.63 | 3 / 0 | WITHIN_NULL: 0.0701 vs 0.149 |
| `cross_substrate.sturmian_hamiltonian_run:box_counts` | RED | WITHIN_NULL (MARGIN) | value[11] | 2.34 | 3.71 (3.16–4.16) | 2.64 / 3.71 | 18 / 0 | WITHIN_NULL: 15.5 vs 40 |
| `cross_substrate.sturmian_hamiltonian_run:box_dim` | RED | WITHIN_NULL | value | 1.07 | 3.42 (2.98–4.04) | 1.99 / 3.42 | 1 / 0 | WITHIN_NULL: 0.000688 vs 0.00275 |
| `derivflow.track0_harness:sigma2` | WITHIN_SE | WITHIN_NULL | L10 | 0.542 | 1.67 (1.4–1.82) | 0.155 / 1.67 | 1 / 0 | WITHIN_NULL: 0.0156 vs 0.144 |
| `extractors:extract_modular_bin_events` | RED | WITHIN_NULL | s2ev10 | 2.04 | 4.22 (3.76–4.48) | 2.98 / 4.22 | 3 / 0 | WITHIN_NULL: 0.0156 vs 0.0364 |
| `fullseq.transitions_1d:sigma2` | RED | WITHIN_NULL | L10 | 1.1 | 2.67 (2.5–3.09) | 0.334 / 2.67 | 1 / 0 | WITHIN_NULL: 0.0362 vs 0.31 |
| `holonomy.transitions:sigma2_at` | UNTESTABLE (pre-audit RED) | WITHIN_NULL | value | 1.1 | 2.67 (2.5–3.1) | 0.334 / 2.67 | 1 / 0 | WITHIN_NULL: 0.0362 vs 0.31 |
| `intermittency:fano_factor` | RED | WITHIN_NULL | F[1] | 2.19 | 3.72 (3.21–4.05) | 2.38 / 3.72 | 9 / 0 | WITHIN_NULL: 0.0258 vs 0.0971 |
| `lcap.policy_rederive60:sigma2_curves` | UNTESTABLE (pre-audit RED) | WITHIN_NULL | value[0] | 1.31 | 3.09 (2.88–3.83) | 1.93 / 3.09 | 8 / 0 | WITHIN_NULL: 0.0512 vs 0.437 |
| `lcap.policy_rederive:sigma2_curves` | UNTESTABLE (pre-audit RED) | WITHIN_NULL | value[0] | 1.31 | 3.09 (2.88–3.83) | 1.93 / 3.09 | 8 / 0 | WITHIN_NULL: 0.0512 vs 0.437 |
| `phase22a.ars_classify:unfold_unit_mean_windowed` | WITHIN_SE | WITHIN_NULL | s2ev10 | 0.399 | 0.742 (0.627–0.868) | 0.366 / 0.742 | 3 / 0 | WITHIN_NULL: 0.000401 vs 0.0013 |
| `phase32b.per_cell_decomposition:per_cell_per_window_p7` | RED | WITHIN_NULL | frac_z_gt2 | 1.34 | 2.95 (2.7–3.22) | 2.43 / 2.95 | 7 / 0 | WITHIN_NULL: 0.2 vs 0.4 |
| `rf_lenses.threadA_wiener_khinchin:rate_variability` | UNTESTABLE (pre-audit RED) | WITHIN_NULL | value | 1.28 | 2.92 (2.55–3.15) | 0.676 / 2.92 | 1 / 0 | WITHIN_NULL: 0.00292 vs 0.0119 |
| `rigidgate.gate_probe:sigma2` | UNTESTABLE (pre-audit RED) | WITHIN_NULL | L10 | 1.3 | 3.31 (2.96–3.72) | 1.28 / 3.31 | 1 / 0 | WITHIN_NULL: 0.0921 vs 1.42 |
| `sessionK.nns_stats:delta3` | WITHIN_SE | WITHIN_NULL | value | 0.181 | 0.617 (0.572–0.698) | 0.599 / 0.617 | 1 / 0 | WITHIN_NULL: 0.000627 vs 0.0212 |
| `sessionK.nns_stats:number_variance` | RED | WITHIN_NULL | value | 1.53 | 3.11 (2.84–3.46) | 0.743 / 3.11 | 1 / 0 | WITHIN_NULL: 0.0545 vs 0.709 |
| `sessionK.partC_refusal_zoo:_density_cv` | WITHIN_SE | WITHIN_NULL | value | 0.967 | 2.6 (2.45–3.01) | 0.336 / 2.6 | 1 / 0 | WITHIN_NULL: 0.00165 vs 0.00585 |
| `universality:number_variance` | RED | WITHIN_NULL (MARGIN) | sigma2[4] | 1.53 | 2.74 (2.52–2.95) | 1.21 / 2.74 | 200 / 0 | WITHIN_NULL: 0.0251 vs 0.0988 |

**Counts.**

| | entries | pin rows (summary) |
|---|---|---|
| A9.3 RED → WITHIN_NULL | 18 | 20 |
| A9.3 WITHIN_SE → WITHIN_NULL | 16 | 16 |
| former UNTESTABLE (import audit) → WITHIN_NULL | 5 | 5 |
| RED under A9.4 | 0 | 0 |

- The seven marginal A9.3 REDs (control D_P 0.80–0.99) all read WITHIN_NULL: `population_fingerprint`,
  `allen_avalanche`, `extract_modular_bin_events`, `panel_A box_dim`, `sturmian box_dim`, and `box_counts` ×2.
  The two `box_counts` carry a MARGIN leaf.
- MARGIN entries: `panel_B_farey.window_gate` (worst T/θ = 0.95; its θ interval 0.0088–0.0100 contains
  T = 0.0089), `box_counts` ×2 and `universality.number_variance` (a leaf other than the worst one).
- Largest T/θ anywhere: 0.95. Largest fraction of G seeds above θ for any worst leaf: 0.15.
- Arm A, reported and not grading: WITHIN_NULL everywhere as well.
- Pin rows now: WITHIN_NULL 41, UNTESTABLE 22, UNTESTABLE_INLINE 20 (was RED 20, WITHIN_SE 16, UNTESTABLE 27,
  UNTESTABLE_INLINE 20). All rows, including branch variants: WITHIN_NULL 54, UNTESTABLE 30, UNTESTABLE_INLINE 27.

**Reading.**
- On the realistic input, no tested site moves its statistic with the grid origin by more than a
  translation-invariant spectrum of the same size moves by resampling alone. The jittered lattice, which has a
  phase to lock to, does read RED under the same rule.
- The A9.3 REDs on GUE are therefore attributed to the floor. At each of the 23 A9.3 RED entries' own RED leaf,
  T equals the A9.3 D_G (1.04–2.02), while θ lies between 2.67 and 4.62 SE. A fixed threshold of 1 SE lay inside
  the null's own 99th percentile.
- WITHIN_NULL does not mean the shapes cannot phase-lock. Several sites' outputs move strongly with the origin
  on the jittered lattice (D_J ≈ 26–30 for `sigma2_direct_1d`, `fullseq.sigma2`, `holonomy.sigma2_at` and
  `extract_modular_bin_events` in the A9.3 table below). Whether a banked number used such an input is still Task 3's
  question, and G1b's construction rule (average over the phase, or reproduce the anchoring in the calibrator)
  still applies.
- The witness move to L = 10 was post hoc, on synthetic controls only (A9.4). Windows of L ≤ 3 still cannot be
  certified here and must average over the phase (G1b).

## A9.3 results (round 56; superseded as grades by A9.4, numbers reproduced exactly)

## Search and dispositions
- 429 hits (blob, line) over the frozen 0b universe (16 revs), 202 paths; both recall witnesses met after A9.1.
- 330 groups (path, blob, enclosing): FP 198, SHAPE 111 (83 at the pin), OUT_OF_SCOPE 21.

### Witness pair (L = 10, n = 1,600, 20 seeds)
| reference | D_J (jittered lattice) | D_P (Poisson) | D_G (GUE) |
|---|---|---|---|
| count variance, integer windows anchored at 0 | 9.97 | 0.67 | 1.34 |
| same, anchored at the first event | 9.71 | 0.74 | 1.46 |
| same, averaged over 64 grid phases | 0.42 | 0.03 | 0.29 |

The pair splits. At L = 3 it did not (D_P = 1.51 / 1.31): kept in `t22/sealed_fail/_witness.A9.json` (A9.3).

### Site results at the pin (D = median over seeds of max_u |stat(u) − stat(0)| / SE; worst live leaf)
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

### Reading (A9.3, as filed)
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
Round 57 (A9.4): `ledger/f22_import.py` reads the A9.4 grades. No site is RED, so `F22_anchoring` is raised on no
claim (it was on 6 claims from 7 A9.3 RED sites). The 41 WITHIN_NULL pin rows are TEST grade.
`F22_suspected` (`ledger/f22_suspected.py`, raised before the re-grade on 9 claims traced through `rigidgate/`
and `lcap/`) is lifted by its clearing rule: all three rigidgate/lcap SHAPE sites read WITHIN_NULL under A9.4 with
clean frozen audits.

Round 56 (A9.3), as filed: `ledger/f22_import.py` adds 309 F22 sites (FP 198, SHAPE 111) and 30 claim links (21 claims). The flag
`F22_anchoring` (TEST) is raised on 6 claims through 7 RED sites. The status tally does not change (all six were
already flagged or re-scoped); five claims' status grade rises from SESSION to TEST.

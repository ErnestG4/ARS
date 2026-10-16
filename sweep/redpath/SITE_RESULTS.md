# Task 0b item 1 — sealed red-path tests at the importable SHAPE sites

- **Source.** `redpath/sites.py` (spec and adapters committed before the run), PATTERNS.md A6; per-entry results
  in `redpath/sites/*.json`; self-test in `redpath/sites/_selftest.json`.
- **Coverage.** 89 (callable, tree) entries covering all 104 importable SHAPE sites: `main` = `fe91766`, `tip` =
  `cf-convergence-bridge`.
- **Evidence grade.** Every RED or GREEN here is `TEST` (DECISIONS.md).

| family | RED | GREEN | UNTESTABLE | other |
|---|---|---|---|---|
| F01 rail | 2 | – | – | |
| F02 unfold | 26 | – | 5 | |
| F03 band collapse | 4 | – | 1 | |
| F04 units | 4 | – | 1 | |
| F05 counting-function unfold | 1 | 11 | 2 | |
| F06 no reject | 8 | – | – | |
| F10 pooling | – | – | – | 1 UNTESTED (test defective) |
| F11 extraction | 5 | 2 | 1 | |
| F12 decimation | 2 | 2 | 4 | |
| F14 large phase | 2 | – | – | |
| F19 references | 2 | – | – | |
| F20 completeness | – | 2 | 1 | |
| **total** | **56** | **17** | **15** | 1 |

## What a GREEN does and does not clear
A GREEN means the site passed **the family's sealed test**. For several sites the recorded defect is a
different property from the one the sealed test probes. Those GREENs do not clear the site, and the ledger
must not read them as clearing it.

| site | passed | does NOT test (the recorded concern) |
|---|---|---|
| `cross_substrate.sturmian_hamiltonian_run:poly_unfold` (main, tip) | GUE flatness | a degree-12 staircase fit on a **Cantor** spectrum, which has no smooth density to unfold to (feeds AM ≡ Fibonacci) |
| `cross_substrate.population_fingerprint:_poly_unfold` | GUE flatness | Marchenko–Pastur bulk with square-root edges, no known-truth check |
| `phase35a.*:unfold_ids_ref` (×3) | GUE flatness at one N | the ratio artefact when a statistic is compared **across N** against a fixed reference N |
| `phase35a.unfold_rotnum:spacings` (main, tip) | adjacency ⟨r̃⟩ | the code meant to trim outliers by value and instead slices by position, so outliers stay; adjacency is untouched by design |
| `llm_cascade:get_event_times` | noise extraction, **default method only** | other methods of the same extractor |
| `phase22a.population_events:extract_events_envelope` | noise extraction | the live `extract_events` 5 ms-lattice path (reader: no caller reaches the envelope variant) |

GREENs that do clear their tested property:
- `longrange_discriminator:unfold_empirical`, `fullseq.transitions_1d:t2_unfold`, `holonomy.transitions:unfold_poly` and
  `sessionK.nns_stats:unfold_poly` unfold a GUE bulk flat.
- `lcap.validity:main` and `sessionK.calibrator_zoo:run` load `zeros_2000.npy`, which passes the Turing-window
  completeness check (sha256 in the result files).

## Selected REDs, with the number that decided them
- **F06.** Every classifier names a class for a perfect clock and for a σ = 0.05 jittered clock:
  - `arithmetic_toolkit._classify` → GUE (with `fit_rejected` set, but `best` unchanged);
  - `universality.compute_nns` → gue;
  - `sessionK.nns_stats.classify_nns` → GSE;
  - plus `run_fungal_nns.classify` and `verify.tier1_lfunction_guard.classify`.
- **F02 scalar.** The four neural ports' `_burst_stats` (`hc3`, `ret1`, `dual_region`, `allen_hpf`):
  - `cv_isi` reads 1.87 on the rate-modulated train against 0.99 on its oracle-unfolded twin;
  - `burst_frac` reads 0.129 against 0.093;
  - `cv2` does not move. The test separates the robust statistic from the non-robust ones.
  - `_burst_stats` is also RED on F04: `burst_frac` changes with the unit of t (absolute 10 ms threshold).
- **F11.** Fed a structureless input, three functions return events with **no** spacing below 0.3 of the mean:
  - `population_fingerprint._avalanche_onsets` (Poisson pooled events in);
  - `surrogates.phase_randomized_events` (Poisson train in), a Phase 18 surrogate;
  - `llm_extractors.extract_residual_norm_peaks` (AR(1) noise in).
  Each manufactures a complete hard core.
- **F19.** `universality.number_variance`: the GUE curve matches exact Σ² (0.0% at L = 5, 10); the GOE curve is
  +18.3% at L = 5 and +15.5% at L = 10 (the +ln 2, VERIFIED.md V3).
- **F14.** `universality.spectral_form_factor` on unix-second-scale input: phase arguments up to about 2·10¹⁰ rad.
  The magnitude rule fires. The deviation from the exact-reduced K is recorded per entry.
- **F05 (ii).** `run_phase15_cross_signal._unfold_lfunc`: the degree-1 counting function on degree-2 heights.
- **F03.** `quadrant_marginal_test.assess` (main, tip) and `joint_q_profile` (main, tip): bands are
  indistinguishable from each other and from the spacing-shuffled train.

## Defects found in this harness while running it (fixed, each in its own commit)
The instrument that tests for a family of defects contained instances of those families. Each was caught
before its result was used:
1. **Vacuous F12 at N = 12,000.** 9,600 bulk levels give stride 1 at cap 5,000. Caught on re-read before any
   run; N = 16,000.
2. **A double computation** in the combined F02/F12 kind (no effect on results).
3. **Adapter getter.** `NNSResult.best_fit`, not `.best`: an ERROR, not a wrong result.
4. **Case-sensitive label match (an F16 instance).** `compute_nns` returns `'gue'`, which the check missed, so
   it scored a false GREEN. Caught by reading the labels behind a GREEN; re-run RED.

Lesson carried into ARSv2: **read the evidence behind every GREEN before accepting it.** An unexpected pass is
as much a finding about the test as a failure is.

# Reproducing tests for gates/SWEEP_UNCOMPUTED.md

File: `gates/tests/test_uncomputed.py`. Each reproducing test loads the gate script as it was at **93ec735** (`git show 93ec735:gates/<file>` into a pytest tmp directory). Its siblings `negatives`, `nmin` and `g0_cue` are loaded from 93ec735 as well. `common.py` and `engine/` come from the live tree: `engine/` is byte-identical to 93ec735 (checked by `test_harness_engine_is_rev`), and `--x2` is off.

Every test also does the following:
- sets `common.RESULTS` to `tmp_path`;
- makes `cap_memory` and `audit_imports` no-ops;
- puts a stub `legacy` module in `sys.modules`, so the pinned archive is never imported;
- uses no worker pools: `ProcessPoolExecutor` is replaced by an executor that runs nothing, and the chunk `.npy` files are synthetic.

Nothing is written to the real `gates/results/`. This was checked after the full run with `git status` and `find -newer`.

A reproducing test **passes while the defect exists**.

Each finding also has a **live companion**, which runs the same check on the current working-tree code:
- If the live code is fixed, the companion is a plain test that asserts the defect is gone.
- Otherwise it is marked `xfail(strict=True, raises=AssertionError)`. It only counts as xfail when the defect assertion itself fails. A harness crash is a real failure, and so is the fix landing (XPASS), at which point the marker has to come off.

Live-tree state was read at HEAD `64f2367` (2026-10-28). The working tree moved while this file was being written:
- `d47c008` fixed A1 and A2, and `g4_sensitivity`'s A3 site.
- `ef0fad5` (D25) then gave the zeta row a real witness.

The companions follow the actual live state, not the brief's snapshot. The brief listed only the G1–G4 `convergence_agrees` sites and the `g4_family` witness as fixed.

| finding | reproducing test (93ec735) | what it demonstrates | outcome | live companion | live |
|---|---|---|---|---|---|
| A1 G0 conv literal (6 rows) | `test_A1_g0_convergence_literal_true[G0.Fibonacci, G0.circle, G0.picket, G0.lock, G0.zeta-rigidity, G0.Fibonacci-rigidity]` | **Static:** every own `return` of the row function has a literal `True` as its 5th value. **Dynamic:** the engine primitive (`sf.structure_factor`, `contrast.contrast_profile` or `rigidity.rigidity`) is wrapped with a defect that fires only on inputs of at least 1.9x the sealed size. `main()` never builds such an input (the probe never fires) and still writes `convergence_agrees: true`, `PASS`. **Powered (picket):** a 2x replay of the 93ec735 source with N = 20,000 FAILS under the same defect. G0.circle uses a light stand-in for `circle_events`; G0.lock uses prebuilt null chunks at the committed q99. | 6 PASS (defect reproduced) | `test_A1_live_fixed[...]`: static for every row, plus a live `main()` run on picket that writes `convergence_agrees: null` | fixed (d47c008): 6 pass |
| A2 zeta phantom witness | `test_A2_zeta_rigidity_phantom_witness` | With `rigidity.rigidity` passing every input (so a witness would pass), `row_zeta()` returns `wfail=True` with no witness block, and `main()` writes `PASS` with `witness_fails_as_required: true`. | PASS | `test_A2_live_fixed`: accepts either `None` with "(no witness)", or a computed witness that comes out `False` with outcome `VOID` | fixed (D25 witness): pass |
| A3 G4 witness literal | `test_A3_g4_witness_literal_true` | Every ε = 0 replicate is detected in both g4_family and g4_sensitivity. Both write `passed: false, FAIL` and still `witness_fails_as_required: true` and `convergence_agrees: true`. | PASS | `test_A3_live_g4_family_fixed`, `test_A3_live_g4_sensitivity_fixed`: the same FAIL run writes `null` | both fixed: pass |
| A4 G1–G4 conv literal (10 sites) | `test_A4_g1_g4_convergence_literal_true[g1_units:75, g1b_origin:133, g2_class:180, g2_class_d16:111, g2_class_fresh:136, g2_lock:191, g2_lock:269, g3_regression:131, g4_family:132, g4_sensitivity:116]` | **STATIC** (a faithful run at 1x and 2x is impractical). At the cited line there is `convergence_agrees=True` (literal). The `outcome=` expression reads no convergence value. The module has no identifier containing `conv` and no `X2`, `SIZE`, `x2_gate` or `--x2`, so no 2x path exists. The G4 and g2_lock sites are also shown dynamically in A3 and B1. | 10 PASS | `test_A4_live_fixed[...]`: every live `convergence_agrees=` keyword is `None` | fixed: 10 pass |
| A5 underpowered from constants | `test_A5_underpowered_check_from_constants` | `g2_class_fresh.main()` runs on synthetic chunks with the under-check read sabotaged (`binned_S_d16` returns all-NaN). It still writes `{n: 100, all_underpowered: true}`. All 100 `decide_n` calls get distances 0.0, radii 1.0 and lattice `False`. | PASS | `test_A5_live` | xfail (defect present) |
| A6 rate lattice detector hard-coded | `test_A6_rate_lattice_detector_hardcoded_silent` | **Dynamic** (`g2_class_fresh.t_neg`, `g2_rate_row.t_neg`, `nmin.task_neg`): with perfect-clock segments, where `lattice_fires` fires, every stored row has lattice column 0.0, so `decide_n` can never give `LATTICE` (with `True` it does). **Static** (g2_class, g2_class_d16): `rate_label` passes the literal `False`. | PASS | `test_A6_live` | xfail |
| A7 UNREADABLE background passes | `test_A7_g4_family_unreadable_background_passes` | gamma4's ε = 0 cells have testable = 0, and also detected = 1, which would fail if counted. The run writes `eps0.gamma4 = {status: UNREADABLE}`, `passed: true`, `PASS`. | PASS | `test_A7_live` | xfail |
| B1 "PASS (witness did not fire)" | `test_B1_witness_did_not_fire_skips_v2_clause` | `g2_lock.main()` runs with the p-adic stub (z = 0, so the witness does not fire) and a planted 1/3 lock in the witness train that v2 reads: `max_Ch` is above the committed c* and `lock_readout` returns families. The outcome is `PASS (witness did not fire)`, not VOID, and there are zero `contrast_profile` calls. | PASS | `test_B1_live` | xfail |
| B2 partial background list | `test_B2_g4_sensitivity_partial_background_list` | `g4_sensitivity.py 1 poisson` writes `PASS` to the canonical `G4.sensitivity/result.json`. `eps0` has only `poisson`, and gamma4 and schedule are not mentioned anywhere in the JSON. | PASS | `test_B2_live` | xfail |
| C1 G1b C_unf = 0.0 | `test_C1_g1b_c_unf_reported_as_measured_zero` | The unfolded contrast is made shift-dependent (`C_h = x_0`). It is called only for Fibonacci (8 calls), where the worst deviation is above 1e-9. renewal_gamma4 and gue_bulk report `C_unf = 0.0`, never computed, and pass the clause vacuously. | PASS | `test_C1_live` | xfail |
| C2 jitter peaks_pass vacuous | `test_C2_jitter_peaks_pass_vacuous` | `row_jitter()` runs on synthetic replicates with no Bragg peak at all. With `bragg_weight` patched so that no peak qualifies, every σ gets `peaks_pass: true` with `peak_rows: []`, and the row passes. **Powered:** with the real `bragg_weight`, the same data FAIL. | PASS | `test_C2_live` | xfail |
| C3 G3 one clock read as 200 | `test_C3_g3_clock_one_read_reported_as_200` | The validation clock is perturbed for r ≥ 1 (r = 1 reads non-LATTICE through the same reader). The run still writes `clock = {counts: {LATTICE: 200}, n: 200}`, and gen is called for the validation clock at r = 0 only. The reader is a light tag-based stand-in for `v2_binned`. | PASS | `test_C3_live` | xfail |
| C4 ledger grade on file existence | `test_C4_ledger_regrade_keyed_on_file_existence` | **Semi-static:** the 93ec735 re-grade block is extracted from `build.main()` with `ast` and run on an in-memory ledger built from the 93ec735 schema. With an **empty** `TRACE_AGREEMENT.md`, all 24 sampled claims' script, function, unfolding and statistic deps, and all their flags (including one added later), become SESSION. Data deps stay READER. | PASS | `test_C4_live` | xfail |
| (harness) | `test_harness_engine_is_rev` | `engine/` is unchanged since 93ec735, so the live engine stands in faithfully. | PASS | n/a | n/a |

Final pytest summary (`cd ARSv2 && OMP_NUM_THREADS=2 python -m pytest gates/tests/test_uncomputed.py -q`):

```
47 passed, 9 xfailed in 162.67s (0:02:42)        (HEAD 64f2367; XFAIL: A5, A6, A7, B1, B2, C1, C2, C3, C4 live)
```

Slowest tests:
- `A1[G0.circle]`, about 59 s. The cost is in `structure_factor` on a 10,000-event train over about 13,000 frequencies, not in the stubbed bisection.
- `A1[G0.picket]` with its 2x replay, about 30 s.
- `A1[G0.Fibonacci]`, about 22 s.

Everything else takes under 8 s.

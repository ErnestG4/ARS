# Tier B (rest): results

**Rule:** PATTERNS.md A7 (`363ea90`), committed before any tier-B hit was disposed or tested.
**Population:** 1,021 tier-B hit lines.
- 69 F09 estimator definitions went to T09.
- The other 952 were grouped into reader groups: F08 93, F09 constants 16, F13 10, F16 153, F17 424.
- **Correction to A7:** that is **696** groups, not the "753" A7 states. The per-family and per-reader counts
  in `inputs.meta.json` both sum to 696. The rule is unaffected.

**F14 tier B** (grids, convergence, tolerances) is **NOT_SWEPT**: `site_signatures.py` has no signature for
it. It goes to Task 1 as a construction-time rule.

## Mechanical tests

**T17-self** (`T17_SELF_RESULTS.md`).
- 25 of ARSv2's own 0b site tests loaded legacy modules from the live checkout. The cause: legacy
  `sys.path.insert(0, '/home/combust/fmexplorer/criticality_tool')`.
- The modules were byte-identical to the pin, and a blocked-path rerun reproduced 24 of 25 banked results
  exactly.
- `calibration_anchors:_fingerprint` cannot run without the unpinned `riemann_explorer/scanner.py`. Its TEST
  grade is void, and the ledger now carries it as UNTESTABLE.

**T08** (`t08_sites.json`). Witnesses split.

| configuration (session-confirmed from the code) | null exceedance | outcome |
|---|---|---|
| N = 3, ddof 0, z > 2 one-sided | 0.146 | RED |
| N = 5, ddof 0, z > 2 one-sided | 0.089 | RED |
| N = 8, ddof 0, \|z\| > 2.5 | 0.063 | RED |
| N = 10, ddof 0, \|z\| > 2.5 | 0.0499 (exact 0.0501) | GREEN by the sealed rule, but inside simulation error |
| N = 12, 16, 24 two-sided; N = 8 to 12 one-sided; N = 40 ddof 1 | ≤ 0.042 | GREEN |

- **17 F08 sites are RED.**
  - 14 are the phase31b/32 p = 7 per-window / per-condition `z > 2` readings at N = 3 or 5. Each window also
    re-creates `default_rng(seed + 12345)`, so every window reuses the same surrogate streams (A7 (d)).
  - The other 3 read `longrange_verdict` at N = 8, two-sided: `audit/phase5_runtime.py`,
    `lcap/verify_lcap.py` and `verify/tier2_longrange_unfold.py`.
- **9 empirical-p sites** (phase22b/24/25/26, `h2_per_window_surrogate`, monkey3) read "real above the 95th
  percentile of 5–7 surrogates" as p < 0.05. 5–7 draws cannot give p below 1/(N+1) = 0.13–0.17. These are
  SHAPE BY_READING (A7 (b)); A7 attaches no ledger flag to them.
- **2 sites are UNDETERMINED:** off-main callers whose `longrange_discriminator` version, one- or two-sided,
  is not fixed.

**T09** (`t09_inventory.json`, `t09_battery.json`, `F09_drift_session.jsonl`).
- **Drift coexisting at the pin**, all already on the record:
  - `analytical_nns`: 8 variants, differing in the band guard;
  - `unfold_unit_mean`: 6 variants, with stride cap none / 1500 / 5000;
  - `rtilde`: 7 variants;
  - `rtilde_distance`: raise vs propagate;
  - `number_variance`: different origin sampling.
- **The battery:** `fullseq/transitions_1d.py:rtilde` is **RED**. It drops zero gaps: 0.789 vs 0.328 on the
  input that contains zeros. The other 6 variants agree to 1e-9.
- `_classify` and `pair_correlation_full` drift only as branch history (an older revision of the same file).

**F09 constants.**
- The table is from the primary source: Atas et al. 2013, Table I, PDF sha256 in `constants.json`.
- Every hit matches its digits.
- 5 sites use the GUE / GOE **surmise** as the large-N reference. Four are pre-fix blobs. One is still on
  main: `arsrh/phase2_dbn_flow.py:85`, the "GUE ref 0.60266" for flowed zeta zeros.

## Reader dispositions and the session check
- Six readers. Their reports are in `reader/H*/REPORT.md`.
- The session check followed the committed draw (`sample.py`, seed 20261019): a sample per stratum, plus every
  F16 SHAPE, every F17 LIVE_TREE / SILENT and every F08 SHAPE.

| family | sampled: agree / n (Wilson 95%) | census of reader SHAPE: agree / n |
|---|---|---|
| F08 | 10/10 [0.72, 1.00] | 39/39 |
| F16 | 17/17 [0.82, 1.00] | 31/31 |
| F17 | 40/44 [0.79, 0.96] | 185/211 (severity 208/211) |
| F09 constants (all 16, session) | 16/16 | |
| F13 (all 10, session) | 9/10 after revision; 6/10 on the first session read | |
| pooled sample | 67/71 [0.86, 0.98] | |

- **F17 disagreements are one convention.** In 29 of 30, a `riemann_explorer` insert from which nothing is
  imported was graded LIVE_TREE (latent) by reader H6. The session criterion (`check/f17_live.py`) requires an
  import that resolves there, so those rows are FP. H4 used the same criterion as the session. The 30th is the
  same call on a brocot insert.
- **F13: my first session read was wrong on three.** On `stage3b`, `stage3c` and `stage3e` I read only the
  premise-reproduction lines. Their adjudication bars use covariance z under shared replicates. That is the
  shape, and it is on the record (71ad1c78, c9c3faf8, b7256d3c). The revision was made **after** seeing the
  reader's calls, so it is not blind.
- **One ledger correction.** `guard_usage_census.scan:90` is FAIL_OPEN, not fired. The prior was another
  label-by-firing call (`ledger/failopen/check/CORRECTIONS.tsv`).
- **Three F17 severity changes,** from SILENT to LOUD: the phase24 per-session generators. Each reads the
  unexpanded root with `read_csv` before it reaches the silent `exists()` skip.

## What the code shows (SESSION grade unless noted)
- **Banked results computed from code outside the cited blob: LIVE_TREE.** These are imports from the live
  main checkout (bridge, comb, survey, holonomy, rigidgate, `c2_acceptance/run_c2_pvc11.py`), from the live
  brocot checkout (`phase3.partial_prediction`, about 60 brocot generators), and from the unversioned
  `riemann_explorer` (`scanner`, through `signal_gen`) and `mathtest` (refsuite).
  - Four seal generators (fullseq, lcap, rigidgate, survey) hash the **main checkout's** files into their
    freeze lists. A seal run from a worktree therefore binds main's bytes. `survey/seal_prereg.py` also
    silently omits any frozen file that does not exist there.
- **The pinned blobs of `phase33a/pilot_ars_runs.py`, `pilot_direct_stats.py` and
  `phase33b/pilot_mass_spectrum.py` do not compile.** The de-identification rewrite put `import os` before
  `from __future__`. So the banked pulsar / NANOGrav / mass-spectrum outputs were produced by earlier blobs.
  `normalize_unit_mean`, the fired pulsar fail-open, is AST-identical in every revision, so that finding
  stands.
- **New F16 FAIL_OPEN shapes:**
  - the overnight loaders drop sessions uncounted;
  - `test3_sub_L_extend` reads every cell as converged when the substrate file is missing;
  - the stage3b/3d surfaces drop failed cells;
  - `ibl_port` marks a whole session non-visual on a failed location read;
  - `verify_declared_params` and `propagation_watch` skip unreadable files, which can only pass their
    ratchets;
  - in `ring/stage3_lift`, the record shows it fired: wrong in 14 of 15 rows.

## Effect on the ledger
`ledger/build.py` now imports tier B (`ledger/tierb_import.py`).

| | before | after |
|---|---|---|
| flagged | 56 | 104 |
| open | 124 | 76 |

All 48 changes are open → flagged. The new flags:

| flag | claims |
|---|---|
| tierB_F17_live_tree | 51 |
| tierB_F09 | 28 |
| tierB_F08 | 10 (the p = 7 per-window family, including P7_MONKEY1_SPONT_COHERENCE and CROSS_ENGINE_INDEP_AXES) |
| tierB_F17_silent | 10 |
| tierB_F13 | 8 (the derivflow Stage 3 claims) |
| F16_fail_open | 45 (was 38) |

No claim is cleared.

**What the linking does not show.** The sealed rule links a site to a claim by path:enclosing, as tier A does.
A module-level `sys.path` insert (enclosing `<module>`) therefore links only to script-level deps, not to the
traced functions in the same file.
- 53 such LIVE_TREE claim–file pairs on 30 more claims sit in a file on the claim's traced path but are not
  linked. BRODY_PVC11_CLUSTERED (`run_c2_pvc11.py`) is one of them.
- Changing the rule after seeing this would be post-hoc. A linking amendment for module-level F17 is
  proposed for Will's decision, not applied.

## A8 applied (2026-10-17, Will's decision)
Module-level F17 SHAPE sites now link to every traced dep in their file.

| | A7 rule | A8 rule |
|---|---|---|
| tierB_F17_live_tree claims | 51 | 68 |
| tierB_F17_silent claims | 10 | 10 |
| flagged | 104 | 117 |
| open | 76 | 63 |

- 13 claims moved from open to flagged: the holonomy P/OP/ADD claims, fullseq saturation and pool-risk, the
  brocot n = 343 claim, rigidgate rate annotations, the invariance dual-grid guard, and DELTA3_GROWTH.
- BRODY_PVC11_CLUSTERED now carries `tierB_F17_live_tree` (`c2_acceptance/run_c2_pvc11.py` puts the main
  checkout root on `sys.path`). Its status was already set by earlier flags.
- Gap still open: the earlier count of "53 unlinked pairs on 30 claims" counted the pairs that A8 now links,
  but 13 of those 30 claims already had a live-tree flag from another site.

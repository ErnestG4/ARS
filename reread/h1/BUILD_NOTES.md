# reread/h1: build notes (code only; nothing has been read from real data)

> **Superseded in part by H1 Amendment 1 (2026-10-29); see the section of that name at the end.** I6, I7, I8 and
> the lattice finding below describe the first build, and the Amendment 1 section states what replaced each.

This directory builds the H1 re-read that `reread/H1_RULE.md` specifies (committed in ddd0145 after the seal). The
build used only synthetic inputs, plus the A0 `--dry-check`, which reads git blobs and imports the legacy modules but
opens no data. No NWB file, spike train or real unit was opened. The banked parquets were opened for their schema only
(`pyarrow.parquet.read_schema`). Nothing was written outside `reread/h1/` except scratch `git archive` copies in the
scratchpad (`.../scratchpad/legacy_run/h1_<rev12>/`). The frozen legacy tree and the `gates/legacy.py` pin archive were
not touched.

## Modules
| file | what it does |
|---|---|
| `config.py` | The rule's fixed parameters: 12 sessions (CSV order, checked at open), banked parquet paths, B = 10,000, seed 20261023, N_min read from `gates/results/Nmin/result.json` and asserted == 4000, segment >= 30, >= 5 readable units, >= 9 sessions, the arm order, the pinned environment (python 3.12.3 / numpy 2.4.4 / scipy 1.17.1 on DESKTOP-VTRRUTO, venv python), legacy pin and de-identification commits, `d30_fallback(seal)` |
| `legacy_h1.py` | Extends `gates/legacy.py` without editing it. Reuses `_BlockedFinder` and BLOCKED. Adds `git archive` at any revision into scratch, the recorded data-location substitution (with an AST guard that it changed only string constants), the T17-self audit returning the local module map, the static call graph of the H1 entry points, and the AST-identity check (strict, and modulo path constants) |
| `a0_reproduce.py` | Arm A0 as a gate. `--dry-check` runs the AST identity plus the import audit (each legacy script imported in a fresh process with the live trees blocked) and picks the revision. `--run --out DIR` runs preflight, the dry check, the NWB sha256 check against MANIFEST, legacy `run_per_session_h1.py` then `run_meta_analysis.py` as `__main__` in two separate processes (as banked), then the comparison: per-unit `ks_gue_med` to 1e-12 on (session, unit, condition), with the row sets equal and nan==nan; meta-fixed rho(osi, ks_gue_med) rounded to 3 decimals == 0.363. PASS writes `a0_gate.json` and exits 0. FAIL writes `attribution.json` (the first broken link: inputs, then legacy execution including sessions the legacy loop skips silently, then per-unit, then aggregation) and exits 3 |
| `data.py` | Opens inputs by path and sha256: the presentation CSVs (against MANIFEST), the NWB spikes (sha256 first, read as `phase24/loader.py` reads them), the banked unit set (ARS rows of `drifting_pooled` inner-joined to functional rows on (session, unit), as the legacy crossval joins them), and the sessions CSV. Tie policy: exact duplicate spike times collapsed, counted per unit (`gates/negatives.dedup`) |
| `arms.py` | A0b, A1 and A2 per unit, plus CV2 and across-condition rate variance. Uses `engine.unfold.psth_unfold`, `gates/nmin.seg_binned`/`seg_template`, and `verdict.calibrate_d16`/`distances_d16`/`decide_n`/`lattice_fires_segments`, all imported and none copied (F09). The surmise CDF is exact: F(s) = erf(2s/sqrt pi) - (4s/pi) exp(-4s^2/pi) |
| `stats.py` | Replicas of the legacy `_partial_spearman` and `meta_analyse`/`fisher_z`, tested equal to the pinned functions (bitwise on the test cases). Also the per-session rows (n < 20 gives no row), the bootstrap, the decision, the attribution, the secondary partials and the mechanistic tercile report |
| `run_h1.py` | The orchestrator: preflight refusals, then read 1 and read 2 as separate processes, run sequentially. A0 runs first in each read and the read stops if it fails. Per-unit JSON checkpoints `read{n}/units/<sid>/<uid>.json`, per-arm results, the bit-identity comparator, then `reread/results/H1/<arm>/` (copied from read 1) and `result.json`. Different reads give VOID (exit 4). Workers = min(cpus - 1, MemAvailable / 3.5 GB), each capped with `gates/common.cap_memory(3 GB)`. Reads run with single-thread BLAS and `PYTHONHASHSEED=0` |

## The AST-identity check (run here: `a0_reproduce.py --dry-check`)
- **Scope.** The static closure, over the local (archive) modules, of `run_per_session_h1.process_session`/`main` and
  `run_meta_analysis.main`. That covers 81 nodes in 9 files: run_per_session_h1, run_meta_analysis, run_h1, loader,
  ars_classify, pass_a_recording_blocked, arithmetic_toolkit, universality, pll_bank. A node is a function, a class
  method reached through an attribute name, a module constant, or a file's preamble (imports and assignments).
- **Comparison.** `ast.dump` with docstrings removed, done two ways: strict, and with path-construction expressions
  normalised (a `/home/combust/...` or `$HOME/...` literal or f-string, wrapped or not in Path / expandvars /
  expanduser).
- **Revisions.** The pin fe917661 against ce05def0 = 8a70f6c6^, the tree just before the de-identification commit.
- **Result:** 62/81 strict-identical and 72/81 identical modulo paths. **Not identical, so A0 runs ce05def0, and that
  choice is recorded.** The nine nodes that differ:
  - `ars_classify.classify` adds `rep_med_signed`.
  - `arithmetic_toolkit.joint_q_profile` adds `rep_int_signed_q`.
  - `pair_correlation_full` adds a signed integral, a mean-spacing warning and a `_ClipWarnDict` return.
  - `_ClipWarnDict` and its 3 methods are new.
  - `_classify` adds `best_ks`/`fit_poor` keys.
  - The `universality` preamble adds the alias `ks_pvalue = _ks_pvalue`.
- **None of these diffs touches the lines that compute `ks_gue_q`/`ks_gue_med`.** The rule's criterion is mechanical,
  though, so the earlier blob is used.
- **Which code produced the parquets.** No commit touches the 9 files between the code commit 6d004e31 (2026-05-10
  15:21) and the de-identification. ce05def0's blobs are those 05-10 blobs. The parquets' mtimes are 13:47 the same day,
  before that commit. So git cannot rule out uncommitted edits made between 13:47 and 15:21.
- **Import audit:** every module resolves inside the archive, the stdlib or the venv. `loader` resolves to
  `phase24/loader.py`, not `phase22a/loader.py`.

## Where the rule had to be interpreted
- **I1, the "known obstacle".** The rule says: "The pinned blob of `run_per_session_h1.py` fails loudly on its
  unexpanded `'$HOME/...'` paths (tier-B F17, `sweep/tierB/H6.jsonl`)."
  - **This is not true of the pin.** At fe917661 every `$HOME` literal in the three scripts is wrapped in
    `os.path.expandvars` (and `expanduser`), and resolves. The dry check records all 7 lines as `expanded: true`.
    H6.jsonl itself rates the pinned blobs e5a0c7db and 8bdd4717 FP.
  - The unexpanded literals were in the intermediate blobs of 8a70f6c6 (2026-06-03), repaired in 63e42f91 (2026-07-12).
    That is SILENT for `run_per_session_h1` (every session skipped) and LOUD for `run_meta_analysis`.
  - The substitution is still needed at the pin, for two reasons. First, `run_meta_analysis` reads the banked crossval
    from the live `criticality_tool` tree, a blocked tree, so A0's meta would otherwise aggregate the banked numbers and
    not the reproduced ones. Second, `run_per_session_h1` writes into its own tree.
  - Which revision runs is now decided by the AST check, not by the obstacle.
- **I2, the substitution.** The rule says: "The path constant is the only substitution, and it is recorded."
  - It is applied textually to string literals in `phase24/run_per_session_h1.py`, `run_meta_analysis.py` and
    `loader.py` in the scratch copy. A guard checks that the AST changes only inside string constants.
  - `.../allen_cache` becomes `--data-root`. At ce05def0 with the default root this is byte-identical, a no-op.
  - `.../criticality_tool/data/phase24_results` becomes the archive's own `data/phase24_results`, which is where
    `run_per_session_h1` writes. That makes the meta read the reproduced crossval.
  - Each changed line is recorded with sha256 before and after (`.H1_SUBSTITUTION.json`, and `a0_gate.json`).
- **I3, the A0b statistic.** The rule says "KS(spacings, GUE surmise)". I read this as the standard two-sided KS
  statistic against the exact surmise CDF. The legacy form (max |i/n - F|, a trapezoid CDF) is reported alongside as
  `ks_gue_legacy_form`. The A0 to A0b step therefore also carries the per-q-band median being dropped and the KS form
  (at most 1/n).
- **I4, which presentations A1 keeps.** The rule says A1 uses "within-presentation" spacings under the §3.2 unfold.
  - A1 keeps every presentation with >= 2 events (`psth_unfold(..., n_seg_min=2)`). The leave-one-out pool still uses
    every presentation of the condition.
  - The >= 30-event segment rule is applied only in A2. Otherwise A1 would also change the selection, which would be
    two changes at once.
- **I5, conditions.** (orientation, TF). A blank (orientation or TF NaN) is its own condition, with leave-one-out over
  the other blanks. All presentations are kept, as in the legacy stitch.
  - `psth_unfold` is called once per condition. This is mathematically the same as one call, because the rate only uses
    the trial's own condition. The point is that a refusal (an empty leave-one-out pool, or a single-presentation
    condition) costs only that condition. It is counted, never substituted.
- **I6, no renormalisation in A1. Amendment 1 adds A1r, renormalised, as a diagnostic.** A1's spacings are the PSTH-unfolded spacings as they come, with no extra global-mean
  step.
  - **Property to note:** within-window spacings are conditionally biased low, and the Gaussian kernel is not
    renormalised at the window edges. On synthetic trains with about 40 events per presentation the mean unfolded
    spacing is about 0.95.
  - So A1's KS to the unit-mean surmise carries a scale term. On a GUE-like synthetic train, A0b reads 0.009 and A1
    reads 0.041. Will may want this stated or changed before the real read.
- **I7, the A2 calibration (not sealed by the rule). SUPERSEDED by Amendment 1: 2,000 + 4,000 replicates, seed 20261049.**
  - 500 replicates per template (D18's size), on the unit's own segment counts and f_lo = 5 / median segment span (as
    `nmin.seg_spec`).
  - Seed words [20261023, crc32('H1.A2.cal.<template>'), session, unit, replicate]. The bootstrap uses
    [20261023, crc32('H1.boot'), session], so the streams are disjoint.
  - **Cost:** about 0.6–0.8 s per replicate at about 170 segments, so about 15–20 min per readable unit.
  - The calibration is computed only for units with >= N_min qualifying events. Below that the unit is UNDERPOWERED and
    d_GUE is nan. Binned S and the lattice detector are still computed, for the mechanistic report.
- **I8, A2's session rule vs the legacy aggregation. SUPERSEDED by Amendment 1: the legacy >= 20 governs, >= 5 is descriptive.** The rule says "the pooled A2 result is reported only over sessions
  with ≥ 5 readable units", but the legacy definitions the rule also requires give nan below n = 10
  (`_partial_spearman`), and `meta_analyse` drops n < 20.
  - A2 implements both. Sessions with >= 5 readable units are the A2 session set and the sign-agreement denominator.
  - A session with 5–19 readable units therefore contributes nothing to the meta-fixed rho or the CI. With 5–9 it
    cannot agree in sign either, because its rho is nan.
  - ">= 9 of the sessions readable in A2" is read as an absolute count of >= 9. Fewer than 9 readable sessions means A2
    cannot hold.
- **I9, the bootstrap.**
  - Within each session, the session's complete units are resampled with replacement. Each replicate applies the legacy
    partial and the legacy fixed-effect pool; a session whose replicate rho is nan is dropped from that replicate, as
    `meta_analyse` would drop it. Sessions with n < 20 are excluded throughout.
  - The CI is the 2.5 / 97.5 percentile. "CI excludes 0" means lower bound > 0, given the banked + sign.
  - The draws depend only on (session, n), so arms with the same unit count in a session share draws (a paired
    comparison).
- **I10, the secondary controls.** The rule says "the partial on mean rate, CV2 and across-condition rate variance".
  - Each is read as a first-order partial rho(stat, OSI | c), with the legacy formula, for c = mean rate, CV2 and rate
    variance. A joint partial on all three is added (inverse of the Spearman correlation matrix).
  - CV2 is Holt's, over consecutive within-presentation spacing pairs.
  - Rate variance is the variance (ddof 0) of the condition mean rates, blank included. These are reported, not
    deciding.
- **I11, the mechanistic report.** OSI terciles are assigned within each session, then the binned S (D16 bins) is
  averaged over units. This is done for readable units and, separately, for all units with segments. The report gives
  the K(tau) view, the low-f excess (mean S below 0.2, minus 1) and peaks.
  - **Not built:** the physical-mode lines at the TFs and the presentation rate. `psth_unfold` does not expose its
    leave-one-out rate, and rebuilding it here would be a second implementation (F09). It needs an engine accessor,
    which is outside this directory. It is display only in the rule.
- **I12, the reproducibility rule.** "Bit-identical" is applied to every output file except `*.log`; the legacy stage
  logs carry wall-clock lines. The comparator reports the first differing JSON leaf with its distance in ulps.
- **I13, preflight beyond the rule.** Preflight also refuses when:
  - `engine/*.py` differ from SEAL.json's sha256;
  - `reread/h1/` has uncommitted changes;
  - the rule's commit is not a strict descendant of `sealed_at_commit`;
  - the committed rule text lacks "4,000", "10,000" or "20261023";
  - the interpreter or versions are not the pinned ones.

  `a0_reproduce.py --run` runs the same preflight. In the real tree it now refuses only because `reread/h1/` is not yet
  committed. Every other condition passes.

## Found while building (for Will; nothing changed outside reread/h1)
- **The D28 segmented lattice detector is inert at Allen segment lengths.**
  - `verdict.lattice_fires_segments` takes controls at grid points >= 3 W_res from the integers, with
    W_res = (K+1)/T_median. For T_median <= 36 (K = 5) that set is empty. The median is nan, `Sm > 10*nan` is False,
    and the detector can never fire. It warns "Mean of empty slice" and returns no flag.
  - PSTH segments of 30–40 events have T of about 30–38. Synthetic units at 20 Hz read T of about 30 and are inert;
    60-event segments read T of about 50 and are not.
  - A2 records `lattice_inert` and `median_segment_span` per unit, and counts them in `refusals`. Labels are descriptive
    only, so the verdict scalar d_GUE is unaffected. But any A2 label other than LATTICE is read with that detector
    silent by construction.
- The legacy `run_per_session_h1.main` swallows per-session exceptions (`except Exception: continue`) and skips missing
  or short NWBs. A0's attribution scans the stage log for those lines, and compares the unit sets so that a skipped
  session cannot pass silently.
- A0 can fail on the environment and not the code: the banked parquets were produced on 2026-05-10 under whatever
  numpy/scipy were current then. The attribution record names the revision and the environment, so that case can be
  told apart.

## Tests (synthetic only)
- `test_stats.py`:
  - hand-computed partial Spearman (with d² ranks) and meta;
  - the legacy functions loaded from the pinned archive in a blocked subprocess, equal bit for bit on synthetic arrays
    with ties and nan;
  - the vectorised bootstrap partial equals the legacy one to 1e-12;
  - planted-correlation decisions; the sign-agreement threshold; attribution.
- `test_arms.py`:
  - the surmise CDF against quadrature; KS equals `scipy.stats.kstest`;
  - A0b uses every within-presentation spacing and no stitch spacing;
  - A1 removes a planted rate modulation (orientation tuning plus onset transient) that A0b does not: KS to Poisson
    rises by more than 0.15 in A0b and changes by less than 0.03 in A1;
  - a GUE-like train reads near the surmise;
  - a refusal costs only its own condition; ties are counted;
  - A2 reads UNDERPOWERED below N_min (and the lattice detector is inert there), and a finite, deterministic d_GUE when
    powered; LATTICE is marked uncertified under the D30 fallback.
- `test_data.py`: a pynwb-written NWB; a synthetic MANIFEST and CSV; the banked join.
- `test_run_h1.py`:
  - preflight refusals on a temporary git root: no SEAL; the rule missing, untracked or draft-only; the rule modified;
    the rule committed before the seal; sealed values missing; engine drift; dirty code; the wrong environment;
  - the comparator flags a 1-ulp difference and treats nan as identical to nan;
  - assembly and attribution on synthetic records;
  - the A0 comparison (5e-13 passes, 2e-12 fails, rho 0.3636 fails);
  - the AST normaliser, the substitution guard, the call graph, the preamble comparison, the import-audit red path, and
    the dry check end to end.

**pytest summary line (first build):** `40 passed, 270 warnings in 22.81s`. The warnings are scipy ConstantInputWarning from the
constant synthetic secondaries in one assembly test.

Run with: `cd reread/h1/tests && /home/combust/fmexplorer/bin/python3 -m pytest -q -p no:cacheprovider . --rootdir=.`

## H1 Amendment 1 (Will 2026-10-29): code side

Implemented in reread/h1/ plus the single engine accessor in item 5. Tests are synthetic only. A0's real run in
`reread/results/H1/A0/` was not touched: no file it imports was edited until it had finished.

1. **Lattice detector reported as NOT_EVALUATED (D28).**
   - `arms.arm_a2` now returns `lattice` = `'NOT_EVALUATED'` or `'computed'`, plus `lattice_fired` (None when not
     evaluated), `lattice_inert` and `median_segment_span`.
   - When the detector is inert, the D16 template decision is kept. `decide_n` is called with lattice=False, because a
     detector that never ran forbids nothing. The label is reported beside `lattice: NOT_EVALUATED` and never reads as
     LATTICE.
   - `labels_descriptive` counts (label, lattice) pairs. `refusals` counts the NOT_EVALUATED units.
   - Tests: an inert detector that "fires" yields the template decision with NOT_EVALUATED. A computed one yields
     LATTICE. Under the D30 fallback, LATTICE is marked uncertified.
2. **A1 and A1r.**
   - `arms.arm_a1` returns two reads: A1, the literal primary; and A1r, the same spacings divided by their per-unit mean.
     A1r carries `diagnostic: True` and never enters `holds`.
   - `stats.attribution(holds, a1r_holds=...)` gives "unfolding: scale normalisation" when A1 is the first failing arm
     and A1r holds.
   - `characterise_a1_scale.py` was run, on synthetic data only. The table is 40 conditions × 15 repeats, 2 s
     presentations with 1 s gaps. 16 trains per case, seed base 20261050. The output is
     `reread/results/H1/a1_scale_characterisation.json`. Each row below is the mean over trains (sd over trains in
     parentheses):

   | case | mean unfolded spacing (sd) [min, max] | KS→GUE literal | KS→GUE renormalised | shift (sd) | KS→true law literal / renormalised | A0b KS→GUE |
   |---|---|---|---|---|---|---|
   | Poisson, constant | 0.9598 (0.0012) [0.9575, 0.9619] | 0.3019 | 0.2892 | 0.0127 (0.0008) | 0.0220 / 0.0089 | 0.2830 |
   | Poisson, modulated | 0.9380 (0.0017) [0.9353, 0.9412] | 0.3240 | 0.3048 | 0.0192 (0.0007) | 0.0428 / 0.0251 | 0.4376 |
   | gamma(2), constant | 0.9711 (0.0005) [0.9700, 0.9723] | 0.1792 | 0.1667 | 0.0125 (0.0006) | 0.0225 / 0.0094 | 0.1603 |
   | gamma(2), modulated | 0.9478 (0.0015) [0.9447, 0.9496] | 0.2110 | 0.1889 | 0.0221 (0.0013) | 0.0529 / 0.0326 | 0.3896 |
   | gamma(4), constant | 0.9763 (0.0004) [0.9756, 0.9773] | 0.0749 | 0.0587 | 0.0161 (0.0009) | 0.0251 / 0.0103 | 0.0522 |
   | gamma(4), modulated | 0.9518 (0.0014) [0.9497, 0.9538] | 0.1183 | 0.0901 | 0.0282 (0.0017) | 0.0702 / 0.0460 | 0.3615 |

   - The offset is 2.4–6.2% low. It is larger under modulation, and very stable across trains (sd ≤ 0.002).
   - Renormalising brings the spacings closer to their generating law in every case.
   - Under modulation, a residual remains after renormalising: KS to the true law is 0.025–0.046 against about 0.01
     when the rate is constant. Twenty pooled events from 14 other trials do not track a 15 Hz TF modulation.
3. **Units.**
   - The legacy >= 20 units per session (`CROSSVAL_N_MIN`) now governs A2: its session set, the sign-agreement
     denominator, and the "underpowered" sessions. The decision needs >= 9 of those sessions.
   - >= 5 readable units is `sensitivity_ge5`, marked `descriptive: True`. Its crossval and meta-analysis minimum is 5,
     and the legacy partial's NaN below 10 units stays.
   - A0, A0b, A1 and A1r are also reported on the A2-readable subset under both session sets.
   - N_min = 4000 in both.
   - Tests use sessions with 4, 12 and 25 readable units. Six sessions govern and the decision fails because fewer than
     9 govern; the >= 5 arm reads 9 sessions.
4. **A2 calibration and validation.**
   - Per readable unit and template: 2,000 calibration replicates, radius at q 0.99, and 4,000 validation replicates.
   - Seed words are [20261049, crc32('H1.A2.<cal|val>.<template>'), session, unit, r], so calibration and validation are
     disjoint.
   - Validation passes iff acceptance >= 0.98 and its Wilson 99% lower bound >= 0.975. Otherwise the unit's A2 read is
     `VOID`: label VOID, d_GUE NaN (the unvalidated value is kept apart), excluded from readable, and counted.
   - **D23 (`arms.d23_check`, run before any A2 compute):** `power.p_acceptance_gate(2000, 0.99, 4000, 0.98, 0.975)` =
     **0.9947**, cubed = **0.9842**, which passes the >= 0.95 requirement. The test asserts it, and asserts that an
     underpowered validation set raises.
   - A2 runs only with `run_h1.py --with-a2`. Without that flag, A2 is recorded `not_run`, as Amendment 1 holds it for
     Will. A2 records are separate checkpoints (`units_a2/`).
   - **Cost (measured, `a2_cost.py`).** The structure is 600 segments of about 35 events (21,501 events). The figures
     are single-thread process CPU time per segmented-template replicate:

     | template | CPU s per replicate |
     |---|---|
     | Poisson | 1.03 |
     | GOE | 7.38 |
     | GUE | 7.36 |

     That gives (2,000 + 4,000) × 3 templates = **26.3 CPU-hours per readable unit**, about 7.5× the 3.5 h the
     amendment estimated.
   - Most of the GOE/GUE time is the β-Hermite tridiagonal eigensolve at N ≈ 27,000 (6.45 s; 1.65 s at 13,500; 0.35 s
     at 5,000, so roughly quadratic). `seg_binned` costs about 1 s. Sizes were not reduced; Will decides.
5. **Protocol-line accessor: a post-seal engine amendment.**
   - An ADDED function, `engine.unfold.psth_loo_rates(trials, conditions, k_p=20, n_seg_min=30)`. It returns, per kept
     trial, `{trial, grid, lam, Lam, bandwidth}`, the leave-one-out rate the unfold uses. No existing line of engine/
     changes.
   - **Why not an optional return on `psth_unfold`.** That was built first and was byte-identical, but it changes
     `psth_unfold`'s source. `gates/tests/test_uncomputed.py::test_harness_engine_is_rev` requires every engine
     function existing at 93ec735 to be source-identical in the live tree (only additions are allowed), and it failed.
   - **The cost of this design.** The accessor repeats the 8 rate-construction lines, which is a second copy of an
     estimator (F09). The test pins the copy to the original byte for byte, so any drift fails immediately.
   - Exact diff:
     ```diff
     diff --git a/engine/unfold.py b/engine/unfold.py
     index d0432ad..9c44a00 100644
     --- a/engine/unfold.py
     +++ b/engine/unfold.py
     @@ -100,3 +100,31 @@ def psth_unfold(trials, conditions, k_p=20, n_seg_min=30):
              tag = Unfolding("psth_loo", (("k_p", k_p),), "Gaussian kernel, width = time of k_p pooled events")
              out.append(Unfolded(x=x, tag=tag, f_min=0.0, drops={}))
          return out, {"trials_in": len(trials), "trials_dropped_short": dropped}
     +
     +
     +def psth_loo_rates(trials, conditions, k_p=20, n_seg_min=30):
     +    """Read-only accessor (H1 Amendment 1, post-seal): the leave-one-trial-out rate psth_unfold uses, per kept trial,
     +    as {trial, grid, lam, Lam}. psth_unfold itself is unchanged (source-identical to the seal); these lines repeat its
     +    rate construction operation for operation, and reread/h1/tests/test_engine_accessor.py pins them to it byte for
     +    byte (np.interp(ev, grid, Lam) == psth_unfold's x). Refuses exactly where psth_unfold refuses."""
     +    labels = np.asarray(conditions)
     +    rates = []
     +    for i, (ev, dur) in enumerate(trials):
     +        ev = np.asarray(ev, dtype=np.float64)
     +        if ev.size < n_seg_min:
     +            continue
     +        others = [np.asarray(trials[j][0], float) for j in range(len(trials)) if j != i and labels[j] == labels[i]]
     +        if not others:
     +            raise EngineRefusal(f"trial {i}: no other trial of condition {labels[i]} for the leave-one-out rate")
     +        pool = np.sort(np.concatenate(others))
     +        n_other = len(others)
     +        rate_pool = pool.size / (dur * n_other)
     +        if rate_pool <= 0:
     +            raise EngineRefusal(f"trial {i}: empty leave-one-out pool")
     +        bw = k_p / (rate_pool * n_other)
     +        grid = np.linspace(0.0, dur, int(np.ceil(dur / bw * 20)) + 1)
     +        z = (grid[:, None] - pool[None, :]) / bw
     +        lam = np.exp(-0.5 * z * z).sum(axis=1) / (np.sqrt(2 * np.pi) * bw * n_other)
     +        Lam = np.concatenate([[0.0], np.cumsum(0.5 * (lam[1:] + lam[:-1]) * np.diff(grid))])
     +        rates.append({"trial": i, "grid": grid, "lam": lam, "Lam": Lam, "bandwidth": bw})
     +    return rates
     ```
   - `tests/test_engine_accessor.py` loads the SEALED `engine/unfold.py` from tag `engine-v2-seal` and compares it with
     the live module, before and after the accessor has been called. On a synthetic modulated case it checks
     byte-equality (`.tobytes()`) of every segment x, the Unfolding tags, the drop counts, S per segment, binned S, the
     D16 distances and the decide_n label.
   - The same test also checks that:
     - `np.interp(ev, grid, Lam)` from the accessor reproduces each segment's x byte for byte;
     - every sealed function is source-identical, and `psth_loo_rates` is the only addition;
     - the accessor refuses where `psth_unfold` refuses.
   - **Consequence for the read:** `engine/unfold.py` no longer matches SEAL.json's sha256. `run_h1.preflight` (and
     therefore `a0_reproduce.py --run`) refuses unless a COMMITTED `gates/SEAL_AMENDMENTS.json` records the change:
     `{"amendments": [{"file": "engine/unfold.py", "sealed_sha256": <SEAL's>, "amended_sha256": <new>, "rule": ...}]}`.
     An uncommitted record counts as none, and any other edit still refuses. Tested on a temporary root. Writing that
     record is the caller's step.
     - sealed sha256: `python -c "import json;print(json.load(open('gates/SEAL.json'))['engine']['engine/unfold.py'])"`
     - amended sha256: `sha256sum engine/unfold.py`
- **Synthetic validation of the characterisation and cost scripts:** both run in about 2 min (the characterisation) and
  about 1 min (the cost, at 5 replicates per template).

**pytest summary lines (Amendment 1 build):**
- reread/h1/tests: `51 passed in 61.45s (0:01:01)`
- gates/tests: `56 passed, 4 xfailed in 194.44s (0:03:14)`. The xfails are pre-existing and strict.
- The first version of the accessor, an optional return on `psth_unfold`, failed
  `test_uncomputed.py::test_harness_engine_is_rev`. That is why the accessor is an added function.

## A2 per-segment template construction (Will 2026-10-29): code and equivalence check (NOT yet run)
- **`perseg.py`.** `seg_template_perseg(kind, counts, g, rec=None)` has the same interface as
  `gates/nmin.seg_template`.
  - GOE/GUE: each segment of c events gets its own β-Hermite matrix of size N_s = max(200, 6c). It is unfolded with
    `semicircle_unfold` (default central 80%), and the c levels centred in what is kept are taken and shifted to 0.
  - Poisson is exactly nmin's.
  - **Construction rule I had to add:** `semicircle_unfold` refuses a matrix with an eigenvalue beyond 1.05 R. That
    happens for 0.35% of GOE matrices at N_s = 210 (0.15% at 200; 0% for GUE; 2,000 draws each). Over 600 segments
    that would refuse about 88% of GOE replicates. A refused matrix is therefore redrawn from the same stream and
    counted (`rec["redraws"]`, recorded per cell by the check). This conditions on λ_max ≤ 1.05 R; the check decides
    whether that matters.
  - `seg_template_edge_witness` is the deliberately wrong construction: the first c unfolded levels of an
    N_s = c + 2 matrix, unfolded with bulk = 1.0 so the edge is kept.
- **`a2_equivalence.py`.** The criteria are copied verbatim into its docstring, followed by R1–R8, which state how the
  code reads them. The caller should review R1–R8 at commit.
  - Modes: `--selftest`, `--time`, `--null-surrogate`, `--power-pilot N`; with no mode it runs the check.
  - The check writes chunked, resumable output to `reread/results/H1/a2_equivalence/`. **It has not been run.**
  - Points of reading to review:
    - R1: f_lo comes from one dedicated exact-construction draw.
    - R3: criterion (a) is applied to binned S, not ln S.
    - R4: (b)/(c) use the distance A2 actually uses (`distances_d16` to the theoretical template, with v_b from
      `calibrate_d16` on the exact replicates). A mean-centred variant is reported but not graded.
    - R5: the bootstrap SE is of the q99 difference, with each construction resampled.
- **Selftest result** (tiny sizes: 20 × 35 and 10 × 60 segments, R = 40, B = 100, temporary directory):
  - Mechanics pass: shapes, start-at-0, unit mean spacing, (a) = 0 on identical inputs, end-to-end run.
  - The tiny outcome is VOID: the witness did not fire at R = 40. (c) failed in 3 of 4 tiny cells. Neither says
    anything at real sizes.
- **Timing at S1** (600 × 35; single-thread CPU per replicate, generation plus seg_binned):

  | construction | Poisson | GOE | GUE |
  |---|---|---|---|
  | exact | 0.98 s | 6.92 s (5.97 s of it generation) | 7.01 s |
  | per-segment | 0.99 s | 1.33 s (0.36 s generation) | 1.33 s |

  - **Projected A2 cost per readable unit at 6,000 × 3 templates: 6.1 CPU-hours per-segment, against 24.8 exact.**
    seg_binned's roughly 1 s is now the floor.
- **Power note (R7), from `--power-pilot 40`** on per-segment pilots with their own seeds, scaled to R = 400:
  - Median per-bin relative sd of binned S: 1.6% (S1) and 2.2% (S2).
  - A 2% shift sits at 17.8–18.2 SE (S1) and 12.6–12.9 SE (S2), against z* = 3.64.
  - Power is about 1.000 per bin and for a uniform shift, in all 4 cells.
  - Criterion (a) detects about a 0.5% (S1) / 0.7% (S2) single-bin shift at 80% power.
- **D23-style finding about the check itself (`--null-surrogate`).** The surrogate is Gaussian ln S with 37
  independent bins, R = 400, 400 simulations, and both constructions drawn from one law.
  - False-fail rates: (a) 1.75%, (b) 2.0%, (c) 3.5%, and **6.9% per cell**.
  - So **P(the check PASSES | the constructions are exactly equivalent) ≈ 0.93^4 ≈ 0.75**, below the 0.95 that D23 asks
    of a calibrated gate.
  - Causes: (c) at 2 SE alone is about a 5% two-sided test. (b) and (c) compare in-sample exact distances (v_b
    estimated on the same replicates) with out-of-sample per-segment ones. Bins are treated as independent.
  - This is not changed (the criteria are Will's); it is reported for Will before the run.

### Revision of the equivalence criteria (2026-10-29, before commit; nothing beyond --selftest has run)
- **Why.** The first version would fail an exactly equivalent construction about 25% of the time (P(PASS) ≈ 0.75; see
  above). The caller revised the criteria, which were the caller's own (Will required only that they be stated in
  advance). The docstring carries the revised criteria verbatim, the superseded first version, and a dated note.
- **Changes:**
  - (a) z* = Φ⁻¹(1 − 0.005/(n_bins × 4)), simultaneous over the bins and the 4 cells: 3.985 for 37 bins, 3.991 for 38.
  - (b) KS p ≥ 0.001.
  - (c) |q99_exact − q99_perseg| ≤ 3 × the bootstrap SE of the difference.
  - (d) the per-bin variances behind the distances in (b) and (c) come from a THIRD exact-construction set, V, with
    R = 400 replicates per cell and seed words [20261052, crc32('exactvar|<template>|<S>'), r]. The same V is used for
    both constructions' distances, and for the witness.
  - The witness, R = 400 and base 20261052 are unchanged.
  - The full check's cost rises by 1,600 exact replicates, about 3 CPU-hours.
- **P(PASS | exactly equivalent)** from `--null-surrogate` (Gaussian ln S, 37 independent bins, R = 400, B = 1000, all
  three sets from one law):

  | run | false-fail (a) | (b) | (c) | per cell | P(PASS), 4 cells |
  |---|---|---|---|---|---|
  | 400 simulations (the requested run, seed word 77) | 0.25% | 0.25% | 0.0% | 0.5% | **0.980** |
  | 2,000 simulations (supplementary, seed word 78) | 0.25% | 0.10% | 0.30% | 0.65% | **0.974** |

  - Per criterion over 4 cells (2,000-simulation run): (a) 0.990, (b) 0.996, (c) 0.988.
  - Both runs are above 0.95.
  - With 400 simulations the per-cell rate rests on 2 failures. Its 99% upper bound (about 2%) would allow
    0.98⁴ ≈ 0.92. That is why the 2,000-simulation run was added; its point estimate 0.974 has a 99% lower bound of
    about 0.96.
  - No criterion binds.
- **Power** (`--power-pilot 40`, revised z*): a 2% shift is still detected with power about 1.000 in every cell. The
  shift detectable at 80% power:

  | cell | single bin, median (range over bins) | uniform across all bins |
  |---|---|---|
  | GOE S1 | 0.54% (0.47–0.65%) | 0.25% |
  | GUE S1 | 0.53% (0.42–0.65%) | 0.24% |
  | GOE S2 | 0.76% (0.57–0.95%) | 0.35% |
  | GUE S2 | 0.75% (0.60–0.91%) | 0.34% |

- **Selftest (revised):** mechanics pass. At tiny sizes the outcome is VOID again: the witness does not fire, and power
  is about 2–5% at R = 40. All tiny cells pass.
  - **Open risk:** whether the edge witness fires at R = 400 is unknown until the full run. If it does not, the check is
    VOID by its own rule.

## A2 shared calibration (Amendment 3, commit 8597879): code, NOT run
- **Files.**
  - `strata.py`: unit structure, the 4 strata, medoids, split_once, the validation subset.
  - `a2_jobs.py`: prepare (real data), build, worker, status, verify.
  - `a2_assemble.py`: calibrations, validation, agreement, rounds, the calibration table and its hand-off.
  - `tests/test_a2_shared.py`: 15 tests.
  - Small hooks: `arms.arm_a2(..., f_lo_cal=)`, `arms.unit_record_a2(..., f_lo_cal=)`, and
    `run_h1.py --a2-calibrations FILE` (the A2 read uses the assembled calibration and never computes one).
  - Config: SUBSET_SEED 20261051, CHUNK_REPS 25, COST_MODEL_S, MACHINE_FACTOR, FIRST_WAVE_MAX_RATIO 1.25,
    SPLIT_FAIL_FRACTION 0.10, AGREE_MODES, AGREE_B 1000.
- **Readings I had to make** (in the docstrings of strata.py and a2_assemble.py; to review before it runs):
  - **S1 halves.** A value goes in the upper half iff it is strictly above the session median of the N_min-qualified
    units.
  - **S2 modulation depth.** The across-condition rate CV, with SD ddof 0, over the 40 (orientation, TF) conditions.
    The blank is excluded.
  - **S3 medoid.** The unit closest to the stratum median of qualifying events; ties go to the lowest unit id.
  - **S4 subset.** `default_rng([20261051, session]).choice(sorted ids, k, replace=False)`, then sorted.
  - **S5 structure.** The qualifying segment counts are taken in presentation order.
  - **S6 f_lo (a design point Amendment 3 does not state).** A shared calibration fixes the D16 bins, but each unit's
    floor 5 / median span differs. A (sub)stratum's f_lo is therefore the MAX over its units. All of its calibrations
    (stratum and per-unit) and all of its reads use those bins. This puts the shared and own radii on common bins and
    never reads below a unit's floor. A calibration f_lo below a unit's own floor makes that unit's read VOID.
  - **"More than 10% of the subset fails"** is counted over the whole subset (all sessions), as Amendment 3's D23
    computation does.
  - **Which calibration a unit uses.** Its OWN if it has one (a subset unit, or a member of a per-unit stratum),
    otherwise its (half-)stratum's.
  - **Strata that cannot fail.** A stratum or half holding no subset unit cannot fail the agreement. It is never split
    or sent per-unit.
  - **Job ids and seeds.** A unit job's id carries its f_lo hash, so a split that keeps the f_lo reuses the job. Seed
    words are [20261049, crc32('H1.A2.<cal|val>.<template>'), session, crc32(job id), r]. Stratum and own
    calibrations of the same medoid are therefore disjoint.
  - **The cost ratio.** It compares measured wall seconds with the fixed per-replicate model (Poisson 0.99 s,
    GOE/GUE 1.33 s, × machine factor) and is NOT scaled to the structure's size. A medoid larger than 600 × 35
    therefore raises the ratio, which is the budget the first-wave rule protects.
  - **The char factor** is 1.3 from Amendment 3 ("to be measured in the first wave"). The first wave's ratio is that
    measurement.
- **The agreement mode is a required parameter, with no default.** On exactly equivalent synthetic calibrations
  (Gaussian ln S × the GUE template, 10 bins, 600 calibration rows, B = 200; 400 simulations), the failure rate per
  template is 16.25% for `will_2se_unit` (Amendment 3: about 17%) and 0/400 for `diff_3se` (expected about 0.75%).
  The test asserts the ranges [8%, 28%] and ≤ 3% at 150 simulations.
- **Merge safety.**
  - `verify` refuses any chunk whose meta disagrees with the manifest. It checks the job, template, set, range, every
    seed word, the structure sha256, f_lo, machine, row shape, finite positive S, and that an environment is present.
  - It also refuses any duplicate: two files for one chunk, detected before content is read.
  - Chunks are byte-identical across machines for the same seeds (tested within one environment). Cross-environment
    identity is NOT guaranteed, and each chunk records its environment.
- **Test harness note.** `compute_chunk` caps its own process with RLIMIT_AS. The tests that call it directly
  neutralise the cap; without that, the pytest process itself was capped at 3 GB and a later test hit a MemoryError.
- **pytest:** reread/h1 `76 passed, 6 warnings in 77.58s`. The warnings are fork-in-a-multithreaded-process
  DeprecationWarnings from the worker test.

## Amendment 4 (72a53b4): code side
- **Agreement mode.** `diff_3se` is the default in `a2_assemble.assemble`, `power_check` and the CLI.
  `will_2se_unit` stays selectable, for the record only.
- **`--build` band loss and floor split** (`strata.band_loss`, `strata.split_by_floor`).
  - For each unit: stratum f_lo / unit f_lo. Also reported: the per-stratum max and median, and the fraction of units
    with a ratio above 2.
  - If that fraction is MORE than 0.25, every stratum holding such a unit is split once, at the stratum median of unit
    floors (f0 = floor ≤ median, f1 = above). Each sub-stratum gets a new medoid and f_lo, and empty halves are
    dropped. The validation subset is unchanged; its units go to their new sub-stratum.
  - `--build` writes the manifest plus `<out stem>_band_loss.json` (before and after the split, and whether it fired),
    and prints the job count and the cost projection in workstation-equivalent CPU-h.
- **Power check** (`a2_assemble.power_check`). It runs inside the assembly once the chunks exist, before any read, and
  writes `power.json` (round 1) and `power_round<r>.json`.
  - For each subset unit and template, 200 bootstrap re-draws of both calibrations (calibrate_d16 re-run each time).
  - The unit's radius and SE are scaled by (1 + δ) for δ in {0.5, 1, 2, 3, 5, 7.5, 10}%. Detection means diff_3se
    fails.
  - Reported: the detection rate per δ (plus a δ = 0 baseline), the smallest δ detected at ≥ 90% per unit, and the
    median over the subset per template (a unit with no δ reaching 90% counts as +∞).
- **A2 read** (`arms.arm_a2` with `f_lo_cal`).
  - Gated readouts use only the stratum-f_lo bins: binned S, distances, d_GUE and the label. The lattice detector reads
    its own fixed band [0.5, 2), as before.
  - `descriptive_spectrum` holds binned S down to the unit's own floor, with each bin labelled
    "uncalibrated below the stratum f_lo" or "calibrated", and the band-loss ratio.
  - The mechanistic report uses the descriptive spectrum where present.
- **Smoke run of `build()` on the committed structures.json** (in memory, nothing written):
  - 222 qualified units; 37 (16.7%) lose more than 2×, so the floor split does NOT fire.
  - 75 jobs (48 stratum, 27 subset-unit), projected at 456.3 workstation-CPU-h.
- **pytest:** reread/h1 `81 passed, 8 warnings in 77.61s`. The warnings are fork DeprecationWarnings from the worker test.

## A2 option (b): the verdict-level equivalence check (`a2_verdict_check.py`); built, NOT run
- **Criteria.** Will's criteria (verbatim) and the caller's operational reading (DECISIONS.md, 2026-10-30) are in the
  docstring. Constants: AGREE_MIN 0.98, B_FRACTION 0.25, D23 200 splits ≥ 0.95, power m ∈ {2.5, 5, 10, 20, 40}%,
  200 bootstrap re-draws, seed base 20261053.
- **Implementation.**
  - **Classification.** `classify` is the vectorised `verdict.decide(distances_d16(...), radii, lattice=False)`, tested
    equal to the engine call row by row.
  - **Integrity.** Every chunk is verified against the manifest. Each assembled calibration used (own and stratum) is
    recomputed from its chunks and must match to 1e-12, or the run refuses.
  - **D23.** For each split, a random half-split of the unit's own 2,000 calibration replicates gives two calibrations
    of 1,000 each, compared on the 12,000 validation replicates. This is conservative: the real comparison is 2,000
    against 2,000.
  - **Power.**
    - P1 scales every bin's variance by (1 + m); P2 multiplies bin b's variance by (1 + m s_b), with s_b = ±1 seeded
      per unit and template.
    - The planted change goes into the stratum calibration; its radii are unchanged.
    - "Detected at ≥ 90%" means the fraction of units whose check fails at the smallest m that flips ≥ 5% of verdicts
      (median over units) is ≥ 0.90. The median per-unit bootstrap detection is reported beside it.
- **Selftest** (`--selftest`: a tiny synthetic manifest with 60 calibration and 40 validation rows, its chunks and job
  calibrations, all in a temporary directory):
  - Mechanics pass, and all three files are written.
  - At these sizes the outcome is FAIL and D23 is 0. Halves of 30 calibration rows cannot reproduce a radius; this says
    nothing at real size.
  - On a synthetic surrogate at real size (2,000 calibration rows, 3 × 4,000 validation rows, 20 bins, ln S noise 0.03),
    the D23 pass rate over 200 splits is 1.00 for 3 of 3 seeds. Templates that well separated make that surrogate easy.
    The real number comes from the run.
- **Run:** `/home/combust/fmexplorer/bin/python3 reread/h1/a2_verdict_check.py`. It writes
  `reread/results/H1/A2_calibration/verdict_check/{result.json, power.json, d23.json}` and loads every chunk (about
  0.4 GB).
- **Tests:** `tests/test_verdict_check.py` has 7: classify equals decide; identical calibrations PASS; a large planted
  mismatch FAILS ((B) and (A)); D23 mechanics and determinism; power-sweep mechanics; the selftest end to end; the
  integrity refusal.
- **pytest:** reread/h1 `88 passed, 8 warnings in 110.88s`.

## Per-unit GUE calibration for the verdict statistic only (after the verdict check, 72ff89a): code, NOT run
- **`a2_jobs.py --build-verdict`** (`build_verdict`).
  - One `verdict_gue` job per member of the listed strata that has no own calibration in the parent JOBS.json. Each job
    is the GUE template only: 2,000 calibration replicates, no validation set, on THAT unit's own structure (actual
    order) at the stratum's f_lo.
  - Each job carries `seed_base` 20261054; `seed_words` takes the job's base. Old jobs carry no field and keep 20261049,
    so the existing chunks still verify (tested).
  - Units with an own calibration reuse it (`reused_own`). With `--assembled DIR`, a VOID own calibration is not reused:
    that unit gets a verdict job, recorded in `replaced_void_own`.
  - Chunk format, verify, worker, first-wave rule and status are unchanged. Use a SEPARATE chunks dir
    (`chunks_verdict/`), because verify refuses chunks of jobs that are not in the manifest it is given.
- **`a2_assemble.py --verdict-jobs`** (`assemble_verdict`).
  - Each verdict job's GUE calibration is calibrate_d16 on its 2,000 rows, giving v and r. A reused own calibration
    contributes its GUE template.
  - The output, `assembled/calibrations_final.json`, is calibrations.json plus, for every unit, `verdict` = `own` or
    `stratum`. An `own` entry also gets `verdict_gue` {v, radius, n, source_job} and a `labels_note`:
    - "labels: stratum calibration (verdict per-unit)" for non-subset units;
    - "labels: own calibration (subset unit)" for subset units, which keep their own calibration for everything, as
      before.
  - It refuses if a unit of a verdict stratum has no own GUE calibration, or if one is off the stratum-f_lo bins.
- **A2 read.** `arms.arm_a2(..., verdict_cal=)` reads d_GUE under the own GUE variances, while labels, distances and
  validity keep calibrate_fn's calibration; `d_GUE_labels_calibration` is recorded. `run_h1.py` passes `verdict_gue`
  when `verdict == 'own'` and records `verdict_assignment` and `labels_note`.
  - **Open point:** a unit whose OWN calibration is VOID keeps its VOID assignment for labels, so its whole A2 read stays
    VOID. Whether it should fall back to the stratum for labels is not decided here. In the real strata list no such
    unit occurs (`replaced_void_own` is empty).
- **In-memory projection on the committed JOBS.json, structures.json and assembled/** (nothing written):
  - the 5 strata hold 25 units, of which 6 are subset units (reused);
  - **19 verdict jobs, 1,520 chunks, 14.04 workstation-CPU-h**.
- **Tests:** `tests/test_verdict_jobs.py` has 4: build (members, reuse, VOID replacement, GUE-only cal tasks, cost);
  chunks verified under their own seed base, a manifest claiming the old seeds refused, parent chunks still verifying;
  calibrations_final.json (labels kept, verdict own, variances equal to calibrate_d16 on the chunks); arm_a2 honouring
  the split.
- **pytest:** reread/h1 `92 passed, 8 warnings in 114.51s`.

# reread/h1: build notes (code only; nothing has been read from real data)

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
- **I6, no renormalisation in A1.** A1's spacings are the PSTH-unfolded spacings as they come, with no extra global-mean
  step.
  - **Property to note:** within-window spacings are conditionally biased low, and the Gaussian kernel is not
    renormalised at the window edges. On synthetic trains with about 40 events per presentation the mean unfolded
    spacing is about 0.95.
  - So A1's KS to the unit-mean surmise carries a scale term. On a GUE-like synthetic train, A0b reads 0.009 and A1
    reads 0.041. Will may want this stated or changed before the real read.
- **I7, the A2 calibration (not sealed by the rule).**
  - 500 replicates per template (D18's size), on the unit's own segment counts and f_lo = 5 / median segment span (as
    `nmin.seg_spec`).
  - Seed words [20261023, crc32('H1.A2.cal.<template>'), session, unit, replicate]. The bootstrap uses
    [20261023, crc32('H1.boot'), session], so the streams are disjoint.
  - **Cost:** about 0.6–0.8 s per replicate at about 170 segments, so about 15–20 min per readable unit.
  - The calibration is computed only for units with >= N_min qualifying events. Below that the unit is UNDERPOWERED and
    d_GUE is nan. Binned S and the lattice detector are still computed, for the mechanistic report.
- **I8, A2's session rule vs the legacy aggregation.** The rule says "the pooled A2 result is reported only over sessions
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

**pytest summary line:** `40 passed, 270 warnings in 22.81s`. The warnings are scipy ConstantInputWarning from the
constant synthetic secondaries in one assembly test.

Run with: `cd reread/h1/tests && /home/combust/fmexplorer/bin/python3 -m pytest -q -p no:cacheprovider . --rootdir=.`

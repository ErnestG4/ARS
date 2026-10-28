# F34d import: Phase 34d half-sample and subsample-replicate flags (2026-10-28)

This import carries out request (1) of `inputs/handover/ARSV2_LEDGER_NOTE_34D.md` (specarith round 86), using the
claim list in `gates/SWEEP_34D_SIBLING.md` §C. Filed under the 2026-10-28 entry of `DECISIONS.md`.

The code is `ledger/f34d_import.py`. `ledger/build.py` calls it after the live-tree scan and before statuses are
derived from flags. Rebuild with `/home/combust/fmexplorer/bin/python3 ledger/build.py`.

## What was added

Five rows in the `flag` table. Nothing else in `ledger.db` changed.

| claim | flag | evidence | grade |
|---|---|---|---|
| GAUSS_EISENSTEIN_RW_VARIANCE | F34d_half_sample_mean | inputs/handover/ARSV2_LEDGER_NOTE_34D.md | SESSION |
| P34AD_ARITH_ORTHOGONAL_SURVEY | F34d_half_sample_mean | inputs/handover/ARSV2_LEDGER_NOTE_34D.md | SESSION |
| P34E_SARNAK_ANOMALY_REPLICATED | F34d_subsample_label_suspected | gates/SWEEP_34D_SIBLING.md | READER |
| GAUSS_EISENSTEIN_RW_VARIANCE | F34d_82fac631_retraction_suspected | gates/SWEEP_34D_SIBLING.md | READER |
| P34AD_ARITH_ORTHOGONAL_SURVEY | F34d_82fac631_retraction_suspected | gates/SWEEP_34D_SIBLING.md | READER |

**F34d_half_sample_mean.**
- Phase 34d reports σ²(K,X)/(N/K) as the mean over 50 random half-samples.
- A half-sample maps the full-sample ratio r to ½r + ½(1 − 1/K)·N/(N − 1).
- So the within-1σ RW verdicts are **not established**. These are RW_SHAPE_CONFIRMED and, at X = 10⁸, β = 0.65: Gaussian 0.984 ± 0.025 and Eisenstein 1.000 ± 0.022.
- The ± is the spread of the half-samples, not the sampling error.
- The qualitative X-trend survives.

**F34d_subsample_label_suspected.**
- The 34e "BL on all 6 in 20/20 subsample seeds" label uses the same construction: twenty 80% subsamples.
- Thinning biases the nearest-neighbour label toward Poisson, i.e. toward BL.
- This is suspected, not shown.

**F34d_82fac631_retraction_suspected.** This flag records the finding on legacy commit `82fac631`:
- That commit retracted the full-sample ℤ[i] bulk verdict TR (rep_med 0.101, just above the 0.10 cut) as a "threshold artifact".
- The retraction rested on "BL 20/20" from twenty 80% subsamples, and both substrates were relabelled BL-bulk.
- The retraction is biased in the direction of the thinning.
- Both claims cite the BL label through `phase34d/run_amendments.py:seed_replicate_nns`: "BL in 20/20 seeds" and "BL-bulk".

**Correction to the sweep record (`sweep/classified.jsonl:30`, `sweep/defect_commits.tsv:31`).**
- The ARSv2 defect-commit sweep catalogued `82fac631` as a *fix*, with pattern `single_shot_verdict_near_boundary`, fix_scope `guard_added`.
- Read with the thinning rule below, the "guard" is a subsample replicate. That is a different statistic, biased toward BL.
- So the commit is at best unresolved as a fix, and it may itself introduce a defect.
- The jsonl record is left as written, because the sweep files are inputs to other checks. This note and the flag carry the correction.

**No status changed.**
- None of the new flags is in `build.py`'s `BRIEF` tuple, and only `BRIEF` flags set `flagged` or `re-scoped`.
- The three claims were already `flagged` for unrelated reasons, and their status, status_reason and status_grade are byte-identical.
- The status enum is unchanged. It has no "not established" value; the flag's effect text carries that reading.

**Fail-closed checks.** Each row requires all of the following, and a duplicate row raises an IntegrityError (plain INSERT):
- the claim exists;
- the evidence file exists;
- the claim's text, legacy_status or verdict_statistic quotes the construction;
- the named legacy dep is on its traced path.

Each of these four checks was made to fire on a scratch copy of the db: duplicate row, dep removed, text changed, claim removed.

## Before / after

| | before (HEAD 9ec5ba8) | after |
|---|---|---|
| claims | 240 | 240 |
| flag rows | 1043 | 1048 |
| status tally | flagged 130, open 50, re-scoped 41, withdrawn · provenance-missing 14, withdrawn 4, non-evidence 1 | identical |

Checks on the result:
- Rebuilding before the change reproduced the committed `ledger.db` exactly: `iterdump` diff empty, `git diff` empty.
- After the change, the sorted `iterdump` diff is exactly five added `INSERT INTO "flag"` lines and no removed lines.
- A second rebuild is identical.
- In `CLAIM_LEDGER.md`, only the flags cell of the three claims' rows changed. The status tally lines are unchanged.

## The rule

- Thinning a point process with retention p maps any count-variance ratio r to p r + (1−p)(1−1/K)·N/(N−1). At p = ½ this is about (r+1)/2.
  - The exact hypergeometric expectation adds −(1−p) r/(N−1), which is O(r/N).
- More generally, thinning pushes repulsion and rigidity statistics toward Poisson.
- A subsample replicate is a different statistic, not an error bar.
- Valid error bars resample whole independent units: replicate trains, X-windows or sectors, sessions, units, or trials.

## Reproducing test

`gates/tests/test_thinning_rule.py` uses 400 Haar CUE(200) matrices from `engine/refs.cue`, with K = 10 arcs.

| reading | value | expected |
|---|---|---|
| full-sample ratio | 0.0327 ± 0.0009 | CUE number variance 0.0325 |
| half-sample mean (50 per matrix) | 0.4688 | mapping 0.4686 (diff 0.0002, SE 0.0015) |
| 80%-subsample mean | 0.2060 | mapping 0.2071 (diff −0.0011, SE 0.0007) |
| GREEN: bootstrap over whole matrices (4000 resamples), mean | 0.03270 | full sample 0.03270 |
| GREEN: same bootstrap, SD | 0.00087 | across-matrix SE 0.00088 |

The subsample means must match the mapping within 4 SE and within 0.01.

```
$ /home/combust/fmexplorer/bin/python3 -m pytest gates/tests/test_thinning_rule.py -p no:cacheprovider
gates/tests/test_thinning_rule.py ....                                   [100%]
============================== 4 passed in 13.20s ==============================
```

**2026-10-28 (later), Will:** 82fac631 is classified a 34d-type defect. The two READER rows
`F34d_82fac631_retraction_suspected` are replaced by `F34d_82fac631_subsample_retraction` (SESSION, evidence
`sweep/CORRECTIONS.jsonl`). The rebuild diff is exactly those two rows replaced; no status changed.

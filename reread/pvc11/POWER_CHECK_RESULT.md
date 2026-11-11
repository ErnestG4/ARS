<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# pvc-11 synthetic power check (brief C): result

**STATUS (Will 2026-11-11): stopped: criterion defect.** The stop stands and nothing is re-scored. The 10-20 ruling
is unchanged.
- **Defect 1.** EXPLAINED BY RATE is unreachable under the brief's covariate set, because rate variance across
  conditions is collinear with tuning (Spearman with OSI +1.000).
- **Defect 2.** The shuffled false-positive ceiling (0.05) sat at the rule's nominal rate: it was put on the sum of
  two one-sided 0.05 tests.

**Recorded separately: d_GUE's sensitivity to the planted structure was 1.000 with no wrong signs.** That holds in
W-struct CLUSTER and REGULAR, at δ = 0.5 and δ = 1, under both covariate sets.

Will (2026-11-09): "build a synthetic power check from trial structure and readme metadata only. No spike reads.
Plant both witnesses from brief C; report power for d_GUE, B and P under within-trial unfolding. If none reaches the
registered power, the 10-20 ruling stands and pvc-11 work stops there."

- **Code.** `reread/pvc11/power_check.py` at `b11558c` (sha256 `fac519d1…`). Spot checked the same sha before each stage.
  - The criterion was committed in `bb8a465`, before any pool ran.
  - Pilot and first-run fixes (`422cc57`, `b995fb5`, `b11558c`) are listed in the docstring's PILOT FIXES. None of
    them touches the outcome rules or the registered criterion.
- **Run.** Spot pueue tasks 4762–4765 (floors, calibrate, pools, evaluate), 2026-11-09 19:24 → 11-10 00:29.
  - 7 pools × 500 synthetic cells, 14 reads each: 49,000 reads, **all READ** (0 VOID, 0 REFUSED, 0 UNDERPOWERED).
  - 1,000 simulated held-out datasets (monkeys 1 + 3, 106 + 112 cells); 100 surrogate datasets each.
  - Outputs: `reread/results/pvc11_power/run/` (`evaluation.json`, `calibration.json`, per-cell pools and floors).
- **Shared calibration (S6).** U-cond f_lo = 0.169 (36 bins); U-global f_lo = 0.139 (37 bins). Each is over 24,500
  qualified reads.
- **Unfold check.** The closed form agrees with `engine.unfold.psth_unfold`: identical segments, max |dx| = 5.4e-5
  (`reread/results/pvc11_power/verify_unfold.json`).
- No pvc-11 spike was read at any point.

## Outcome under the registered criterion: no statistic reaches registered power

The criterion is BRIEF covariates, δ = 1. The thresholds are SURVIVES ≥ 0.90 in each planted direction with the
opposite sign ≤ 0.05, EXPLAINED | W-rate ≥ 0.90, and shuffled false SURVIVES ≤ 0.05 in each pool.

| statistic | SURVIVES, CLUSTER (up) | SURVIVES, REGULAR (down) | EXPLAINED, W-rate | shuffled false (W-rate, CLUSTER-1, REGULAR-1) | reaches |
|---|---|---|---|---|---|
| d_GUE (candidate) | **1.000** (opp. 0.000) | **1.000** (opp. 0.000) | 0.008 | 0.083, 0.076, 0.063 | **no** |
| P (candidate) | 0.052 (opp. 0.047) | 0.621 (opp. 0.000) | 0.007 | 0.084, 0.088, 0.082 | **no** |
| B (reported; not a candidate) | 1.000 (opp. 0.000) | 1.000 (opp. 0.000) | 0.007 | 0.083, 0.078, 0.040 | no |

`favoured` = none. **By Will's instruction, the 10-20 ruling stands and pvc-11 work stops here.** No hashes are
pinned, no loader is written and no Stage 1 is drafted.

## Why the clauses failed (for Will; this is not a re-scoring)
The two clauses d_GUE fails are failures of the criterion's construction, not of the statistic's sensitivity:

1. **EXPLAINED is unreachable under the brief's covariate set, for any statistic.**
   - In every tuned pool, Spearman(OSI, rate variance across conditions) = **+1.000**. At a fixed mean rate, rate
     variance *is* the tuning.
   - So partialling the BRIEF covariates removes OSI itself. W-rate's U-global partial ρ falls to +0.02, and
     EXPLAINED (which needs U-global significant) cannot fire.
   - This is the TOOLKIT §9.J case: a cell that is structurally unreachable on the real design, visible only once
     run.
   - Fano is also near-collinear with the planted structure (Spearman with the label +0.96 in W-struct-CLUSTER-1).
     d_GUE survived it all the same (median partial ρ +0.87).
2. **The shuffled ceiling was set at the rule's nominal rate (my design error).**
   - SURVIVES and OPPOSITE are each one-sided α = 0.05 tests, plus the surrogate and same-sign conditions.
   - Their sum under no correlation is about 0.06–0.09. The observed per-tail rates are 0.02–0.05, i.e. nominal.
   - A ceiling of 0.05 on the sum was failing for a correct test. This is the "gate pass rule at nominal rate"
     lesson, repeated: the D23 check P(PASS | exact) was not simulated on the null clause before commit.
3. **What d_GUE does show.** With either covariate set it detects the planted spacing structure in both directions
   at δ = 0.5 and δ = 1, with power 1.000 and the opposite sign at 0.000. Its per-tail false rate on shuffled labels
   is about nominal.
   - P is weak: 0.05 and 0.62 at δ = 1.
   - These are observations, not a pass. The criterion was registered and is not re-scored.

## Observed, unregistered (beside the criterion)
- **RATE covariates (mean rate, count) on W-rate, rate-only Poisson cells.**
  - U-global shows the confound: d_GUE partial ρ +0.24, S-psth surrogate +0.22.
  - But the U-cond read (−0.07) lies *below* the S-psth-refr surrogate (+0.14), so OPPOSITE fires on a rate-only
    population in 26% of datasets.
  - **The k_p = 20 PSTH surrogate does not reproduce a true rate-only cell under the within-trial unfold.** It is not
    validated as a rate-only null.
  - The Allen post-hoc rate-only surrogates (`58d2cf3`) use the same construction, read through A1's KS rather than
    d_GUE. Their gap from the real value (−0.341 against −0.267) should not be read as structure until the surrogate
    passes this known-answer check (caveat added in `reread/REREAD_FINDINGS.md`).
- **W-real (tuning and structure both tied to OSI), BRIEF covariates.** SURVIVES falls to 0.36 (CLUSTER) and 0.15
  (REGULAR, in its sign). Partialling rate variance removes most of the planted effect along with the tuning, the
  same collinearity as point 1.
- **Readability.** Every synthetic cell is readable at R0 = 30 Hz. The earlier `--readability` scan found that below
  about 17–20 Hz mean in-trial rate only selective cells qualify, so the readable set is selected on OSI.

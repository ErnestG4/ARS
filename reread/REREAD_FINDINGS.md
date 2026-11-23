# REREAD_FINDINGS (brief Task 3)

## H1: per-unit OSI ↔ ks_gue_med (Allen V1, 12 sessions). Read 2026-10-29 under reread/H1_RULE.md (+ Amendments 1, 2)

**Provenance.**
- Engine sealed: `engine-v2-seal`, gates/SEAL.json, plus gates/SEAL_AMENDMENTS.json (one read-only accessor).
- Rule committed at `ddd0145`, Amendment 1 at `addbb8f`, Amendment 2 at `4b372a6`.
- Pinned environment: python 3.12.3, numpy 2.4.4, scipy 1.17.1, on the workstation.
- **The double read is bit-identical** across 953 output files (`reread/results/H1/result.json`).
- A2 was **not run**: its calibration cost, about 3,150 CPU-h, waits for Will (Amendment 2).
- **Timestamp disclosure (Will 2026-11-04), A0:** “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.”
- **Timestamp disclosure (Will 2026-11-04), A0b:** “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.”
- **Timestamp disclosure (Will 2026-11-04), A1:** “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.”
- No verdict changes.

| arm | change from the previous arm | meta-fixed ρ(stat, OSI \| rate) | bootstrap 95% CI | sessions ρ > 0 | holds |
|---|---|---|---|---|---|
| A0 | — (legacy reproduction; 939/939 units exact) | **+0.363** | [+0.303, +0.425] | 12/12 | yes |
| A0b | data handling: within-presentation spacings only, no stitch, no stride | **+0.083** | [+0.022, +0.146] | 9/12 | yes (at the 9/12 minimum) |
| A1 | unfolding: PSTH leave-one-presentation-out, KS of the literal spacings | **−0.267** | [−0.324, −0.195] | 0/12 | **no** |
| A1r (declared diagnostic) | A1 renormalised to unit mean | −0.089 | [−0.149, −0.020] | 3/12 | no |

**Verdict under the committed rule.**
- The re-scoped H1 ("orientation selectivity ↔ local spacing shape") **stops holding at A1. Attribution: unfolding.**
- It is not "unfolding: scale normalisation" (Amendment 1): A1r does not hold either.

**What the arms show.**
- **About 77% of the legacy association is data handling.** Removing the stitched spacings and the stride
  decimation (A0 → A0b) takes ρ from +0.363 to +0.083. What survives holds only at the minimum sign agreement.
- **Under the PSTH unfold the association reverses sign** (−0.267; −0.089 renormalised), negative in 12/12 sessions.
- Secondary partial on CV2 (descriptive): +0.466 in A0, +0.023 in A0b, +0.015 in A1. The legacy statistic tracked
  CV2-type burstiness; the within-presentation statistics do not.

**Caveats that bound the A1 reading (stated before any successor rule).**
- **Scale.** PSTH-unfolded spacings average 2.4–6.2% below 1 on synthetic trains, more under modulation
  (`results/H1/a1_scale_characterisation.json`). A1r removes the scale and still reads negative, so the sign is not
  scale alone. The magnitude drops by about two thirds.
- **Residual modulation.** The PSTH kernel (20 pooled events) does not track the 15 Hz TF modulation. On synthetic
  modulated trains a KS residual of 0.025–0.046 remains, against about 0.01 at constant rate.
  - Residual rate modulation that scales with tuning strength could produce an OSI-dependent KS shift of either sign.
  - The negative A1 sign is therefore **not** read as "selective units are more GUE-like". It is read as: the legacy
    positive association does not survive removing the stimulus-driven rate structure.
- **A2** (spectra under the engine) is not read, so there is no engine-level statement yet.
- The mechanistic report (segment-averaged S per OSI tercile; protocol lines) waits for A2's calibration and the
  protocol-line accessor's display.

**Ledger (Will 2026-10-29): H1 → not supported** (`ledger/reread_import.py`, grade TEST). The wording is Will's: "legacy
ρ = +0.363 reproduces exactly (A0, 939/939); mostly data handling (A0b +0.083 without stitched spacings or stride);
does not survive the PSTH unfold (A1 −0.267, A1r −0.089). Sign under the unfold not interpreted: the unfold does not
track the 15 Hz modulation."

### H1 A2: per-segment template equivalence check (2026-10-29): PASS
`reread/results/H1/a2_equivalence/result.json`. The criteria were committed at 3457972 before the run; the witness
harness fix is at 7b72b83.
- All 4 cells pass (GOE and GUE × 600×35 and 300×60 segments, R = 400).
  - Worst-bin |z| ranges 1.74–3.09, against a simultaneous limit of 3.98.
  - Distance KS p ranges 0.52–0.94.
  - The q99 radius differences are well within 3 × SE.
- **The witness fires in all 4 cells.** The edge-of-matrix construction fails at |z| ≈ 26 and KS p ≈ 10⁻⁵⁴, so
  the check discriminates.
- 225 of about 240,000 GOE segment matrices at 600×35 were redrawn for the unfold's radius guard; this is disclosed.
- **The per-segment construction is equivalent to the exact one for A2's segment-averaged binned S.** A2 may use it
  (Will 2026-10-29). Its cost is 6.1 CPU-h per readable unit, so **A2 still waits for Will's budget call** (≈ 900
  CPU-h for the shared design, ≈ 610 with 4 strata per session).

### H1 A2 READ (2026-10-30): **UNPOWERED** (Will 2026-10-30)
**Label (Will):** A2 = UNPOWERED: 3 governing sessions; CI width ≈ 0.53; on the same 3 sessions A1 cannot be told
from 0 either. The committed result files keep holds = false; the label sits above them. **H1 stays "not supported",
resting on A1; A2 adds no evidence either way** (ledger reason updated, `ledger/reread_import.py`).

**Timestamp disclosure (Will 2026-11-04), A2:** “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.” No verdict changes.

Read under H1_RULE.md with Amendments 1–4 (rule commit 72a53b4; code 14e534c). The calibrations are the shared
session × stratum design: 26 subset units passed the radius check; 5 strata failed the verdict-level check, and
those strata got per-unit GUE calibration (`calibrations_final.json`). **The double read is bit-identical** across
1,892 files.

| arm | sessions | meta-fixed ρ(d_GUE, OSI \| rate) | bootstrap 95% CI | sessions ρ > 0 | holds |
|---|---|---|---|---|---|
| A2 (governing, ≥ 20 readable units) | 3 (732592105, 754829445, 797828357) | **−0.009** | [−0.277, +0.253] | 1/3 | **no** |
| A2, ≥ 5 readable (descriptive) | 12 | +0.031 | [−0.142, +0.192] | 6/12 | no |

**Attribution unchanged:** A1, unfolding. A2 comes after A1, so it cannot move the attribution.

**What limits the A2 reading (stated now, not interpreted away).**
- **Only 3 of 12 sessions reach the legacy ≥ 20 readable units.** The other 9 are underpowered for A2. 221 of 939
  units are readable (N_min 4,000); 717 read UNDERPOWERED and 1 is VOID (s757216464_u951802070, its own calibration).
- **The sign-agreement clause cannot pass on 3 sessions as coded.** `decide()` uses agree_min = 9 as an absolute
  count ("≥ 9 of the sessions readable in A2"). With 3 governing sessions, A2 could not have held, so that clause
  is inert for A2.
  - The verdict does not rest on it. A2 also fails on sign (−) and on the CI (it contains 0). A proportional reading
    (≥ 75%, i.e. 3/3) fails too, at 1/3.
  - The inert clause is recorded for Will. No amendment is made.
- **The same subset does not carry the earlier arms either.** On A2's 3 governing sessions (`on_A2_readable_subset`):

  | arm | ρ | CI |
  |---|---|---|
  | A0 | +0.289 | [+0.027, +0.545] (3/3 positive) |
  | A0b | +0.174 | [−0.101, +0.440] |
  | A1 | +0.053 | [−0.227, +0.339] |
  | A1r | +0.043 | [−0.238, +0.318] |

  A CI about 0.53 wide on 3 sessions cannot separate A2 from A1. **A2 adds no evidence beyond A1's.**
- **Labels (descriptive; Amendment 1).** Every readable unit reads REJECT: 221/221, of which 127 have the lattice
  NOT_EVALUATED and 94 have it computed. So d_GUE is a distance for units that no template accepts.
- **Secondary partials (descriptive, not deciding), A2 governing:**

  | partial on | ρ |
  |---|---|
  | mean rate (primary) | −0.009 |
  | CV2 | −0.302 |
  | rate variance across conditions | −0.433 (all 3 sessions negative; one at p = 0.006) |
  | all three | −0.216 |

  Not interpreted. The across-condition rate variance is the stimulus-driven structure that the A1 caveat says the
  unfold does not fully remove.

**Descriptive finding (Will 2026-10-30).** 221/221 readable units are rejected by every v2 template (Poisson, GOE,
GUE). **No class template describes these units at these lengths.** The −0.43 partial correlation controlling for
across-condition rate variance stays uninterpreted.

**Power limit (Will 2026-10-30).** 717/939 units are below N_min (4,000 qualifying events). Future neural reads need
longer recordings or a committed pooling design.

### H1 mechanistic report READ (2026-11-04): verdicts as sealed, then post-hoc observations
**Accepted as sealed (Will 2026-11-05; `b821c77`). No verdict changes.** F4 stays INAPPLICABLE. No successor rule is
read on these data; a successor is sealed for fresh data only. The full report, with Will's post-hoc follow-ups
(the period-two metadata check, the F2/F4 overlap, the oscillation units, the R2/R4 refusals), is
`reread/H1_MECH_REPORT.md`.

Read under `reread/H1_MECH_RULE.md` with Corrections M1–M10 (code `060bb59`, code sha `6fc7cd25…`; rule text
`62bea88`). Run 21:07–21:38 PST on the workstation via `runs/read_h1mech_2026-11-04.sh`, which calls the sealed
launcher's `assemble` and `read`. Outputs: `reread/results/H1/mech/assembled/`, `read/`.

**Seal and timestamp (Will's wording, 2026-11-04).** “Seal commit 1f948bc, git date 2026-10-31 14:59:04 −0700. The git
date is not externally verified. Externally timestamped at block 974615 (2026-11-05 03:00 UTC), five days after the git
date. The timestamp proves the seal’s content existed by that block, before the read. No gate statistic or verdict was
computed or viewed on the production replicates or on real spikes between the seal and the read. After the seal, gate
statistics and verdicts were computed only on synthetic inputs, by the M4 witness (eb8bca5) and the §9.F dry runs
(c168750, dryrun_M10) that the rule requires. The chunk store holds replicates only.”
- The pre-read stamp (HEAD `34bac43`, the production manifest, M5–M10, the chunk-store hash list `2a71529b…`) is in
  the same block. Both are verified on blockstream.info and mempool.space (`reread/timestamps/*_VERIFY.json`).
- Pre-read checklist `runs/preread_check.py`: (a)–(d) all PASS before the run.
- Every assembly and read output went to logs; nothing was viewed before the cmp passed.

**The double read: `cmp: 222 files, 222 identical, 0 differ, 0 unpaired`** (outcome READ). Read 1 took 996 s and
read 2 813 s; the timings are in sidecar files outside the compared trees.

#### Verdicts as sealed
**Gates (§1, §4).** Every one passed: 52,768 chunks, none missing.
- F1 and F2 null gates: 48/48 strata PASS. The largest validation exceedance was 1.275%, with Wilson 99% upper 0.018.
- F4 null gates: 24/24 groups PASS. The largest exceedance was 0.9%, with no refusals. The schedule-locked family sets
  c*_g in 19 groups.

**Member check (§2b).** 26 members. Six member × feature checks failed, so those structures read **VOID, "shared null not
valid for its members"**:

| feature | VOID structures | units VOID |
|---|---|---|
| F1 | s760693773_E0M0, s762120172_E1M0 | 9 |
| F2 | s757216464_E1M1, s760693773_E0M0, s762120172_E1M0 | 12 |
| F4 | s760693773_E0 (group) | (superseded by INAPPLICABLE) |

The failing members were u951788819 (F1, F2, F4), u951871481 (F1, F2) and u951801559 (F2), at exceedance 1.45%–9.2%.
Nothing is re-calibrated without Will.

**Power (§3, M1 Q3).**
- F1: 48/48 strata powered, with size₉₀ = ε 0.05 in all of them. APPLICABLE.
- F2: 48/48 strata powered, with size₉₀ = d 0.4 in 142 cells and 0.2 in 2. APPLICABLE.
- F4: 0/24 groups powered, and the witness does not fire. **F4 is INAPPLICABLE for the report: all 221 units.**

**Confounds (§2).**
- F1: every stratum carries "not separated from U". U1 fires in all 48 strata (rates 0.13–1.00), and U0.5 and G
  fire in some.
- F2: 26 of 48 strata carry a flag, mostly U1. The other 22 carry none.
- F4: no group flagged.

**Unit labels (221 A2-readable units; 717 below N_min and 1 VOID unit are listed, not read):**

| feature | fires | not detected | VOID | INAPPLICABLE | sealed reading of the positives |
|---|---|---|---|---|---|
| F1, broad low-f excess | 50 | 162 | 9 | – | **all 50 "not separated from U"** (4 also from G): no unit reads "bursts" |
| F2, peaks | 20 | 189 | 12 | – | **8 read "oscillation"** (no confound flagged); 12 not separated (10 from U1 only) |
| F4, locking | – | – | – | 221 | none |

- Non-firing units read "not detected; size₉₀ = x here".
- Proportions with Wilson 95% intervals per stratum, session and OSI tercile are in `read/read1/summary.json`.
  They are descriptive (§0), and no count clause decides anything.
- By OSI tercile:
  - F1 fires 22/69 (T1), 19/71 (T2) and 9/72 (T3).
  - F2 fires 6/67, 3/70 and 11/72.
- **F3** (protocol lines) and **F5** (run; "uncalibrated, not read for any verdict") are display only.

The eight F2 "oscillation" units:

| session | unit | stratum | P (c_P) | argmax bin centre (cycles/spacing) |
|---|---|---|---|---|
| 732592105 | 915960592 | E0M0 | 4.07 (3.83) | 1.575 |
| 754829445 | 951768340 | E0M1 | 4.65 (3.83) | 0.725 |
| 754829445 | 951768441 | E1M0 | 4.72 (4.02) | 0.775 |
| 754829445 | 951768830 | E1M0 | 5.55 (4.02) | 1.075 |
| 757216464 | 951801318 | E0M1 | 6.33 (3.94) | 1.175 |
| 760693773 | 951789104 | E1M0 | 9.15 (3.86) | 0.925 |
| 791319847 | 951062112 | E0M1 | 4.06 (3.88) | 1.125 |
| 797828357 | 951091771 | E0M1 | 4.84 (3.84) | 1.225 |

#### Post-hoc observations (not verdicts; nothing below changes a label)
1. **The F4 power grid holds a cell that cannot be read.**
   - The planted 2/5 fundamental is "fewer than M_MIN controls" in every group and every unit (2/5 is never in the
     testable set). It is therefore detected at 0/200 at every size in all 24 groups.
   - M1 Q3 makes a structure UNPOWERED if *any* cell at the largest size is under 90%. So this one cell makes F4
     UNPOWERED everywhere, and the §3 witness fails.
   - Without it: the 1/2 cell is detected at 1.00 in 24/24 groups, the 1/3 cell at ≥ 0.9 in 23/24 groups (range
     0.67–1.00), and 23/24 groups clear both.
   - This is a construction defect in the rule (a dead power arm), not evidence about the data. Whether a successor
     rule drops or replaces the 2/5 cell is Will's call. Nothing is re-read.
2. **The F4 statistic stays in the record (M1 Q9).**
   - 11/221 units have max_Ch > c*_g: 5.0%, Wilson 95% [2.8, 8.7]%. The mean schedule-family validation exceedance is
     0.51%.
   - Every family found sits at an odd multiple of f_base/2 (3/2, 5/2, 7/2, 9/2, 11/2), that is, at a period of two
     presentations.
   - Three of the 11 are in the VOID group s760693773_E0.
   - Uninterpreted. A candidate is presentation-to-presentation alternation that no F4 null contains. It is not
     checked here.
3. **Positives far above the nulls' nominal rate.**
   - F1: 50/212 = 23.6% [18.4, 29.7]. F2: 20/209 = 9.6% [6.3, 14.3]. F2 with no confound: 8/209 = 3.8% [2.0, 7.4].
   - The mean validation exceedance is about 0.5% for both.
   - This is a comparison with the nulls' nominal rate, not a test (§0).
4. **F1 is not separable from the unfold residue on these data.**
   - U1 fires F1 in every stratum, and at 1.00 in some.
   - So a broad low-f excess cannot be told from the stimulus-locked rate modulation that the unfold leaves behind.
     This is A1's attribution (unfolding), seen again from the F1 side.
5. **F1 by OSI tercile falls from 32% (T1) to 12.5% (T3).** The intervals barely overlap ([22, 44] vs [6.7, 22]).
   Descriptive only.
6. **Two units appear in both F2's eight and F4's eleven:** 754829445/951768340 and 757216464/951801318.
7. **F4 confound arms R2 and R4 refused about half their replicates**: 5,961 and 6,040 of 12,000 (219–270 of 500
   per group). They are reported, not gated, and no F4 group is flagged.

### H1 CLOSED (Will 2026-11-11)
**H1: not supported; the per-condition sign is reproduced by rate-only surrogates (post-hoc).**
- **Caveat, kept beside it.** The surrogate is not validated as a rate-only null (caveat 4 below). No fresh-session
  download.
- **Legacy values:** withdrawn as evidence (band-invariant engine).
- **pvc-11:** unread under v2 (power check stopped: criterion defect, `reread/pvc11/POWER_CHECK_RESULT.md`).
- **Reopen conditions, all three required:**
  - (a) a rate-only surrogate validated on planted rate-only cells under the same unfold, within a stated tolerance;
  - (b) a criterion with no covariate collinear with tuning, where "explained by rate" is decided by surrogate
    equivalence;
  - (c) false-positive ceilings set from a simulated null.
- Zoo item for (a): `gates/ZOO_ITEM_RATE_SURROGATE_COST.md`. **Run 2026-11-22: condition (a) is NOT met on the
  Allen route** (`gates/results/zoo_rate_surrogate/RESULT.md`).
  - On known rate-only cells, the post-hoc's own surrogate shifts A1's KS by about −3.3 within-cell sd and its OSI
    coupling by −0.11. Its refractory variant fails as well. Both witnesses failed, and the test was powered
    (EXACT 1.00).
  - Descriptive: the true rate-only process itself gives Spearman(OSI, KS_A1) = −0.41.
- **Recorded (Will 2026-11-23; zoo test accepted).** "The rate-only surrogate is biased on A1's statistic (KS −3.3
  within-cell SD, OSI correlation 0.11 more negative), larger than the post-hoc real-versus-surrogate gap of 0.074.
  So the post-hoc comparison is uninformative. Reopen condition (a) is not met. Descriptive: rate-only synthetic
  cells give Spearman(OSI, KS_A1) = −0.41 from the true process. A1's negative sign is therefore no evidence of
  structure. It isn't directly comparable to the real per-session partial −0.267."
  - H1 stays closed; the other reopen conditions are unchanged.
  - No new surrogate is built for H1 unless a separate question needs one.

### H1 POST-HOC (2026-11-09, Will): rate-only surrogates under the per-condition unfold, on the 12 read sessions
**POST-HOC. Not a verdict; no label changes.** Will asked whether this had already been run. It had not:
- `characterise_a1_scale` used synthetic trains, not per-cell surrogates, and computed no OSI correlation.
- The mech report's confound U is per medoid, read through F1/F2/F4, again with no OSI correlation.

It was run now with `runs/h1_allen_rate_surrogates_2026-11-09.py`; outputs are in
`reread/results/H1/posthoc_rate_surrogates/`.
- **Surrogate.** Per unit and per draw, an inhomogeneous Poisson train at the unit's own per-condition PSTH (the k_p = 20
  kernel rule), within presentations. Spike history and trial-to-trial gain are removed; tuning and stimulus-locked
  modulation are kept.
- **Read.** Each draw is read exactly as the real data were (`arms.arm_a0b` / `arm_a1`, then `stats.per_session` +
  `meta_fixed`).
- **Scale.** 939 units, 100 draws, 4.0 h.

| arm | real meta ρ (bootstrap 95%) | rate-only surrogate: mean (sd over draws) | surrogate 2.5–97.5% | draws ≤ real | sessions > 0 (surrogate median) |
|---|---|---|---|---|---|
| A0b (raw within-presentation) | +0.083 [+0.02, +0.15] | +0.509 (0.014) | [+0.484, +0.534] | 0.00 | 12 |
| **A1 (PSTH-LOO unfold)** | **−0.267 [−0.32, −0.20]** | **−0.341 (0.005)** | **[−0.350, −0.332]** | **1.00** | **0** |
| A1r (renormalised) | −0.089 [−0.15, −0.02] | −0.122 (0.018) | [−0.158, −0.090] | 0.98 | 2 |

Observed, not interpreted:
1. **A1.** A rate-only process gives A1's negative sign in every draw, and every session ≤ 0 (median), at a larger
   magnitude than the real data (−0.341 against −0.267). The real value lies above all 100 surrogate draws.
2. **The surrogate spread is draw noise on the same 939 units only.** It does not include unit sampling.
   - The real value's unit-bootstrap interval [−0.32, −0.20] excludes the surrogate mean, but only just.
   - The paired difference (real − surrogate, bootstrapped over units) was not computed, so no test is claimed.
3. **A0b.** Raw within-presentation spacings of the rate-only process correlate with OSI at +0.51 in all 12 sessions.
   The real data give +0.08. This is brief C's stated confound mechanism (rate modulation alone produces a
   spacing–selectivity correlation), seen on these units' own PSTHs.
4. **Caveat (2026-11-11), from the pvc-11 synthetic power check** (`reread/pvc11/POWER_CHECK_RESULT.md`).
   - On true rate-only Poisson cells, the same k_p = 20 PSTH surrogate did not reproduce the real cells' correlation
     under the within-trial unfold: d_GUE, RATE covariates, real −0.07 against surrogate +0.14.
   - So this surrogate is not validated as a rate-only null, and the A1 gap above (−0.267 against −0.341) is not read
     as structure.

## Standing lesson for future rules (Will 2026-10-30; H1_RULE.md is not amended)
Count clauses ("the sign agrees in ≥ k sessions", "≥ k units", and the like):
1. **are proportional** to the units actually readable, never fixed counts;
2. **carry a power precondition**, stated in the rule: below it the arm reads UNPOWERED, not "does not hold";
3. **get the D23 pass-probability check** (`gates/power.py` style: P(PASS | the effect is exactly as claimed) ≥ 0.95)
   at the readable count expected, before the rule is committed.

The case that taught it: H1's fixed "≥ 9 sessions" clause had pass probability 0 at 3 readable sessions. A2 could not
have held whatever its data said.

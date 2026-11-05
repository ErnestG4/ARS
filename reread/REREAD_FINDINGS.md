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

## Standing lesson for future rules (Will 2026-10-30; H1_RULE.md is not amended)
Count clauses ("the sign agrees in ≥ k sessions", "≥ k units", and the like):
1. **are proportional** to the units actually readable, never fixed counts;
2. **carry a power precondition**, stated in the rule: below it the arm reads UNPOWERED, not "does not hold";
3. **get the D23 pass-probability check** (`gates/power.py` style: P(PASS | the effect is exactly as claimed) ≥ 0.95)
   at the readable count expected, before the rule is committed.

The case that taught it: H1's fixed "≥ 9 sessions" clause had pass probability 0 at 3 readable sessions. A2 could not
have held whatever its data said.

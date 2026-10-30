# H1: open questions for Will (2026-10-29, from the pipeline build; reread/h1/BUILD_NOTES.md has the detail)

A0 (the reproduction gate) does not depend on any of these and runs now. **A0b, A1 and A2 wait for Will's calls.**

1. **The segmented lattice detector is inert at Allen segment lengths.**
   - `verdict.lattice_fires_segments` needs comparison frequencies ≥ 3·W_res from the integers. At a median segment
     span T ≤ 36 there are none, so the median is NaN and it returns False silently.
   - H1's PSTH segments are 30–40 events. Under D28 ("Silent may not be reported for an uncomputed state"), A2's
     label must carry **lattice: NOT_EVALUATED** wherever `lattice_inert`. That fix is required before A2 runs.
   - The sealed gates are not affected: their rate negatives have a median span of about 60 (f_lo = 5/60.5).
2. **A1 has a scale offset.** Literal to the rule (no renormalisation), the PSTH-unfolded within-presentation spacings
   average about 0.95, so KS to the GUE surmise moves for scale alone. On a synthetic GUE-like train, A0b reads 0.009
   and A1 0.041. The A0b → A1 attribution could name "unfolding" for a pure scale effect. Renormalise per unit, or keep
   it literal and record it?
3. **A2's "≥ 5 readable units per session" conflicts with the legacy aggregation:**
   - the legacy partial Spearman returns NaN below 10 units;
   - meta_analyse drops sessions with fewer than 20 units.
   - The build reads "≥ 9 of the sessions readable" as an absolute count. Which thresholds govern A2?
4. **A2's calibration size and seed are not in the rule.** The build uses 500 replicates per template, seed words
   [20261023, crc32(tag), session, unit, r]; about 15–20 CPU-minutes per readable unit. They must be committed before
   A2 computes.
5. **The protocol-line display** (mechanistic report, physical mode) needs an engine accessor for the LOO rate. It is
   not built.

## 2026-10-29: A2 cost with the per-segment construction (for Will)
- Measured per replicate at an Allen-like structure (600 × 35): Poisson 0.99 s, GOE and GUE 1.33 s (exact construction
  6.9–7.0 s). About 1 s of each replicate is the per-segment S itself (`seg_binned`), which is now the floor. Per
  readable unit, 6,000 × 3 templates comes to **6.1 CPU-h**.
- N_min-qualified units: **≤ 473 of 939**. This is an upper bound from in-presentation spike counts ≥ 4,000; qualifying
  events count only segments of ≥ 30, so the true number is lower.
- Projected totals:
  - **per-unit: ≤ ~2,900 CPU-h**;
  - **the Amendment 2 shared design: 96 strata × 6.1 ≈ 586 plus a validation subset of 52 units × 6.1 ≈ 317,
    ≈ 900 CPU-h** (about 45 h on the workstation and char).
- Your fallback cap (≤ 400 CPU-h) applies only if the equivalence check fails. The passing path has no cap, so A2
  does not start until you confirm a budget or reduce the design. Options: fewer strata (for example 4 per session:
  48 × 6.1 ≈ 293 plus the subset ≈ 610); a smaller validation subset; or fewer replicates, re-checked under D23.
- The equivalence check's criteria were revised before commit so that P(PASS | equivalent) ≥ 0.95 (D23). The first
  version's criteria, which were this session's, gave about 0.75.

## 2026-10-29: A2 shared calibration — built; two rulings needed before it runs
1. **The agreement mode** (Amendment 3's D23 check). As written, `will_2se_unit` gives P(design passes | exact) ≈ 0.000
   (synthetic null: 16.25% false-fail per template). The proposed `diff_3se`, within 3 × √(SE_unit² + SE_shared²),
   gives ≈ 0.999 (0/400 in the synthetic null). The code requires this as a parameter and has no default.
2. **Each stratum's f_lo** (a builder interpretation, S6 in `reread/h1/strata.py`).
   - A shared calibration fixes the D16 bins, but each unit's floor (5 / median span) differs.
   - The rule: a stratum's f_lo is the maximum over its units, used for all its calibrations and reads. No unit is
     read below its own floor, and the shared and own radii use the same bins.
   - A unit whose floor is above its calibration's f_lo is VOID.
   - Confirm or replace.

Launch commands, once both are ruled on: `reread/h1/BUILD_NOTES.md` (Amendment 3 section). The order is prepare →
build the manifest (commit it) → workers on the workstation, spot and char, sized by throughput, with the
first-wave rule → verify → assemble → A2 read (double read on the workstation).

## 2026-10-30: A2 assembly — ASSEMBLED; the power check is weak; A2's read is held for Will
- **The calibration is complete:** 75/75 jobs, 1,350,000 replicates, 54,000 chunks verified, no STOPs or crashes.
  Cost ratios 0.55–0.64× the model.
- **Assembly** (`reread/results/H1/A2_calibration/assembled/`): **ASSEMBLED**. The diff_3se agreement check finds
  **0/27** subset units disagreeing, so no split round is needed. One VOID calibration
  (s757216464_u951802070, a subset unit's own; about 1.2 expected under D23).
- **Power check (Amendment 4): the agreement criterion is weak.**
  - Median detection of a planted c\* shift, across the 27 subset units:

    | template | 5% shift | 10% shift | units reaching 90% by 10% |
    |---|---|---|---|
    | Poisson | 2.5% | 13% | 0/27 |
    | GOE | 2.5% | 15% | 0/27 |
    | GUE | 3% | 21% | 2/27 |

  - No template reaches 90% detection by δ = 10%. The criterion's tolerance is **14–16% of c\***: a q99 radius from
    2,000 replicates has a bootstrap SE of about 3.5%, and 3 × the SE of a difference is about 15%.
  - Observed |shared − own| / own: median 2.8% / 3.1% / 3.8% (Poisson / GOE / GUE), maximum about 10%. That is
    consistent with calibration noise alone, but the check resolves only mismatches of about 15–20%.
- **Scope:** A2's verdict statistic **d_GUE does not use the radius.** It uses the per-bin means and variances from
  calibrate_d16, which this check does not test. The radii (c\*) affect only the descriptive labels.
- **Options for Will** (A2's read is held):
  - (a) Read as is, recording that the shared calibration is validated only to about 15–20% in radius, and
    untested for d_GUE's per-bin variances.
  - (b) Add a committed d_GUE-specific check before reading: in each subset unit, d_GUE under its own calibration
    against the stratum's, with a stated tolerance and power. It is cheap, because the calibrations exist.
  - (c) Re-design for power (more calibration replicates). That is costly.

## 2026-10-30: A2 verdict-level check (option b): FAIL for 5 of 26 subset units, so 5 strata go to per-unit verdict calibration
`reread/results/H1/A2_calibration/verdict_check/`; the check was committed at 8ea8828 before it ran.
- **D23:** P(PASS | exactly right), from 200 independent half-splits, minimum 0.995 and median 1.0.
- **Power:**
  - A random-sign per-bin variance mismatch (P2) flips ≥ 5% of verdicts first at **m = 40%**, where 92% of units
    fail the check, so it is detected at ≥ 90%.
  - A uniform variance scale (P1) flips < 5% even at 40%.
- **21/26 pass**, most at ratio ≤ 0.16. **5 fail**, which means the real stratum-vs-unit differences exceed the
  planted 20% random mismatches:

  | stratum | failing unit | class agreement | median \|Δd\| / median distance to the boundary |
  |---|---|---|---|
  | 762120172:E1M0 | 951871481 | 72.0% | 1.19 |
  | 760693773:E0M0 | 951788819 | 92.2% | 0.50 |
  | 797828357:E1M0 | 951091707 | 98.9% | 0.45 |
  | 762120172:E0M1 | 951870297 | 98.9% | 0.45 |
  | 757216464:E1M1 | 951801559 | 96.4% | 0.34 |

- **Per Will's rule, those 5 strata (25 units) go to per-unit calibration for the verdict statistic only.**
  - Operational reading: d_GUE uses only the GUE template's per-bin means and variances, so "verdict statistic only"
    means a **GUE-only calibration of 2,000 replicates** per unit.
  - That is 20 new units (5 subset units already have own calibrations) at about 0.74 CPU-h each, **≈ 15 CPU-h**.
  - Those units' descriptive labels keep the stratum calibration and are flagged.
  - The other 43 strata read with their shared calibrations.

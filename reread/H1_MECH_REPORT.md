# H1 mechanistic report (Allen V1, 221 A2-readable units)

**Status.** Accepted as sealed (Will 2026-11-05; read at `b821c77`). No verdict changes.
- Part I gives the verdicts the sealed rule produced.
- Parts II and III are post-hoc, labelled, and not interpreted. Nothing in them changes a label.

**Rule.** `reread/H1_MECH_RULE.md`, with Corrections M1–M10 (code `060bb59`, code sha `6fc7cd25…`).

**Records.**
- Read record: `reread/REREAD_FINDINGS.md`, "H1 mechanistic report READ".
- Outputs: `reread/results/H1/mech/assembled/` and `read/`.
- Post-hoc files: `reread/results/H1/mech/posthoc/`.

**Seal and timestamp (Will's wording, 2026-11-04).** “Seal commit 1f948bc, git date 2026-10-31 14:59:04 −0700. The git
date is not externally verified. Externally timestamped at block 974615 (2026-11-05 03:00 UTC), five days after the git
date. The timestamp proves the seal’s content existed by that block, before the read. No gate statistic or verdict was
computed or viewed on the production replicates or on real spikes between the seal and the read. After the seal, gate
statistics and verdicts were computed only on synthetic inputs, by the M4 witness (eb8bca5) and the §9.F dry runs
(c168750, dryrun_M10) that the rule requires. The chunk store holds replicates only.”

**The double read:** `cmp: 222 files, 222 identical, 0 differ, 0 unpaired` (2026-11-04, 21:07–21:38 PST, workstation).

## What the report reads
- **Scope.** It is descriptive (§0): no hypothesis is decided and no count clause decides anything.
- **Units.** The 221 A2-readable units (N_min 4,000 qualifying events). The 717 units below N_min and the VOID unit
  s757216464_u951802070 are listed, not read.
- **Features.**
  - F1, broad low-f excess.
  - F2, peaks.
  - F3, protocol lines (display only).
  - F4, family-level locking.
  - F5, full spectrum (display only, uncalibrated).
- **How each is gated.**
  - F1 and F2 are read on A2's PSTH segments in unfolded units, with thresholds per session × stratum (48 strata).
  - F4 is read in physical time through λ̂_LOO (M4), with thresholds per session × event-count half (24 groups).
- **Checks on top of the gates.**
  - The member check (§2b) re-tests each shared null on 26 members.
  - The constructed confounds U, R and G (§2) label positives "not separated from ⟨arm⟩".
  - The power preconditions (§3) decide UNPOWERED and INAPPLICABLE.

## Part I. Verdicts as sealed

**Gates (§1, §4): all PASS.**
- F1 and F2 null gates: 48/48 strata. The largest validation exceedance was 1.275%, with Wilson 99% upper 0.018.
- F4 null gates: 24/24 groups. The largest exceedance was 0.9%, with no refusals.
- 52,768 chunks, none missing.

**Member check (§2b).** 6 of 78 member × feature checks failed. Those structures read **VOID ("shared null not valid for its
members")**:

| feature | VOID structures | units VOID | failing member(s), exceedance |
|---|---|---|---|
| F1 | s760693773_E0M0, s762120172_E1M0 | 9 | u951788819 2.2%; u951871481 5.7% |
| F2 | s757216464_E1M1, s760693773_E0M0, s762120172_E1M0 | 12 | u951801559 1.45%; u951788819 3.4%; u951871481 9.2% |
| F4 | group s760693773_E0 | (superseded by INAPPLICABLE) | u951788819 4.7% |

**Power (§3, M1 Q3).**
- F1 is powered in 48/48 strata, with size₉₀ = ε 0.05.
- F2 is powered in 48/48 strata, with size₉₀ = d 0.4 (142 cells) or 0.2 (2 cells).
- F4 is powered in 0/24 groups, and its witness does not fire. **F4 is INAPPLICABLE for the report.**

**Confounds (§2).**
- F1: every stratum carries "not separated from U".
- F2: 26 of 48 strata carry a flag, mostly U1.
- F4: no group is flagged.

**Unit labels.**

| feature | fires | not detected | VOID | INAPPLICABLE | sealed reading |
|---|---|---|---|---|---|
| F1 | 50 | 162 | 9 | – | all 50 positives are "not separated from U": **no unit reads "bursts"** |
| F2 | 20 | 189 | 12 | – | **8 read "oscillation"** (no confound flagged); 12 are not separated |
| F4 | – | – | – | 221 | none (**Will 2026-11-05: stays INAPPLICABLE**) |

- Proportions with Wilson 95% intervals per stratum, per session and per OSI tercile are in `read/read1/summary.json`.
- By OSI tercile:
  - F1 fires 22/69 (T1), 19/71 (T2) and 9/72 (T3).
  - F2 fires 6/67, 3/70 and 11/72.
- F3 and F5 are display only. F5 is labelled "uncalibrated, not read for any verdict".

## Part II. Post-hoc observations from the read (labelled; not verdicts)
1. **The F4 power grid holds a cell that cannot be read.**
   - The planted 2/5 fundamental is "fewer than M_MIN controls" in every group and every unit. It is detected 0/200 at
     every size.
   - Under M1 Q3 (UNPOWERED if any cell at the largest size is < 90%), this one cell makes all 24 groups UNPOWERED.
   - Without it, the 1/2 cell is detected at 1.00 in 24/24 groups and the 1/3 cell at ≥ 0.9 in 23/24, so 23/24
     groups would clear.
   - This is a construction defect, not evidence about the data. Will's ruling is in III.1.
2. **The F4 statistic stays in the record (M1 Q9).**
   - 11/221 units have max_Ch > c*_g: 5.0%, Wilson 95% [2.8, 8.7]%. The mean schedule-family validation exceedance
     is 0.51%.
   - Every family found is at an odd multiple of f_base/2 (3/2, 5/2, 7/2, 9/2, 11/2), that is, at a period of two
     presentations.
   - Three of the 11 are in the VOID group s760693773_E0.
   - Followed up in III.2.
3. **Positives exceed the nulls' nominal rate.**
   - F1: 50/212 = 23.6% [18.4, 29.7]. F2: 20/209 = 9.6% [6.3, 14.3]. F2 with no confound: 8/209 = 3.8% [2.0, 7.4].
   - The mean validation exceedance is about 0.5% for both.
   - This compares with nominal; it is not a test (§0). It is conditional on the null calibration (III.3).
4. **F1 is not separable from the unfold residue on these data.**
   - U1 fires F1 in every stratum (rates 0.13–1.00).
   - This is A1's attribution (unfolding), seen again from the F1 side.
5. **F1 by OSI tercile falls from 32% (T1) to 12.5% (T3).** The intervals barely overlap. Descriptive only.
6. **Two units are in both F2's eight and F4's eleven:** 754829445/951768340 and 757216464/951801318. See III.2(b).
7. **The F4 confound arms R2 and R4 refused about half their replicates** (5,961 and 6,040 of 12,000). The cause is in
   III.4.

## Part III. Post-hoc follow-ups (Will 2026-11-05; labelled, descriptive, not interpreted)

### III.1 F4: stays INAPPLICABLE (Will)
- No successor rule is read on these data, because the F4 statistic has been seen.
- Any successor (the 2/5 cell removed, or M_MIN changed) is sealed for fresh data only.
- TOOLKIT §9.J now carries the lesson (specarith branch `dbb511b6`): “Before sealing, check every power-grid cell for
  reachability on the real group metadata (group sizes, control counts). Synthetic stand-ins can’t show structural
  unreachability.”

### III.2 The period-two lead (descriptive)
**(a) Metadata check (`posthoc/period2_metadata.json`).** It uses the sha256-pinned drifting-grating presentation tables
only; no spike data. It covers the 5 sessions holding the 11 units (754829445, 757216464, 760693773, 762602078,
791319847) and all 15 of their DG blocks (stimulus blocks 2, 5 and 7). The other 7 sessions (21 blocks) are tabulated
alongside as context.

| series (per DG block) | 5 sessions with F4 units (15 blocks) | 7 other sessions (21 blocks) |
|---|---|---|
| conditions: same as next / same as next-but-one | 0.005–0.055 / 0.010–0.051 (unordered expectation 0.026–0.030) | 0.000–0.040 / 0.004–0.044 (0.027–0.031) |
| orientation, TF: alternating component / null SD | ≤ 2.1, ≤ 1.8 | ≤ 2.1, ≤ 2.6 |
| blanks: alternating component / null SD | ≤ 2.3 | ≤ 1.9 |
| durations: alternating component / null SD | ≤ 2.0 | ≤ 3.4 (1 block > 3) |
| frame timing (start-to-start × 60 Hz) | 180 frames in 3,135/3,135 intervals | 180 in 4,382/4,387 (5 at 179 or 181) |
| start-to-start times: alternating component / null SD | 0.2–10.3 (9 blocks > 3); r1 −0.79 to −0.45, r2 −0.08 to +0.58 | 0.2–10.3 (10 blocks > 3); r1 −0.73 to 0.00, r2 −0.13 to +0.47 |
| the same, in seconds | alternating amplitude ≤ 18 µs (median 7 µs); SD of the intervals 19–28 µs | median 5 µs |
| inter-presentation gaps | alternate as the start times do (durations are constant) | the same |
| F3's named timing lines | all at integer multiples of f_base; none at an odd multiple of f_base/2 | the same |

**Per block, the 11 units' sessions (Will 2026-11-05: "Does the stimulus presentation table have period-two
structure … in the 11 F4 units' sessions and blocks?").**
- Each value is the alternating component ÷ its null SD, except where stated. The null SD is about 0.07; a pure
  period-two series would read about 14.
- "Unordered" is the probability that two presentations share a condition if the order were random.
- The amplitude is half the even-minus-odd difference of the start-to-start intervals.

| session (F4 units) | DG block | n | conditions: same as next / next-but-one (unordered) | orientation | TF | blanks (n) | durations | frames ×60 Hz | start-to-start | onset alternation amplitude |
|---|---|---|---|---|---|---|---|---|---|---|
| 754829445 (3) | 2 | 200 | 0.055 / 0.020 (0.028) | 0.0 | 1.8 | 1.9 (10) | 0.4 | 180 in all | 6.8 | 13 µs |
| 754829445 (3) | 5 | 200 | 0.015 / 0.015 (0.027) | 1.1 | 1.1 | 1.0 (9) | 0.1 | 180 in all | 4.4 | 7 µs |
| 754829445 (3) | 7 | 230 | 0.009 / 0.018 (0.027) | 0.8 | 0.1 | 0.3 (11) | 0.7 | 180 in all | 0.2 | 0 µs |
| 757216464 (1) | 2 | 200 | 0.030 / 0.020 (0.030) | 1.1 | 0.8 | 0.6 (12) | 0.7 | 180 in all | 1.5 | 2 µs |
| 757216464 (1) | 5 | 200 | 0.020 / 0.010 (0.029) | 0.7 | 0.7 | 0.0 (12) | 0.2 | 180 in all | 6.6 | 11 µs |
| 757216464 (1) | 7 | 230 | 0.035 / 0.013 (0.027) | 0.6 | 1.2 | 0.0 (6) | 1.0 | 180 in all | 7.6 | 12 µs |
| 760693773 (3) | 2 | 200 | 0.040 / 0.015 (0.029) | 2.1 | 0.0 | 0.3 (9) | 0.6 | 180 in all | 5.7 | 9 µs |
| 760693773 (3) | 5 | 200 | 0.040 / 0.030 (0.027) | 0.4 | 0.1 | 0.7 (8) | 0.2 | 180 in all | 2.1 | 3 µs |
| 760693773 (3) | 7 | 230 | 0.035 / 0.022 (0.029) | 1.2 | 0.6 | 0.3 (13) | 0.3 | 180 in all | 9.3 | 17 µs |
| 762602078 (3) | 2 | 200 | 0.020 / 0.030 (0.029) | 1.0 | 0.5 | 2.3 (5) | 0.2 | 180 in all | 4.0 | 6 µs |
| 762602078 (3) | 5 | 200 | 0.015 / 0.030 (0.029) | 1.1 | 0.4 | 0.0 (10) | 0.2 | 180 in all | 6.5 | 12 µs |
| 762602078 (3) | 7 | 230 | 0.017 / 0.031 (0.030) | 0.2 | 0.7 | 0.8 (15) | 0.9 | 180 in all | 0.8 | 1 µs |
| 791319847 (1) | 2 | 200 | 0.015 / 0.051 (0.026) | 1.4 | 0.3 | 0.0 (6) | 2.0 | 180 in all | 1.5 | 2 µs |
| 791319847 (1) | 5 | 200 | 0.005 / 0.020 (0.029) | 0.5 | 1.0 | 0.3 (15) | 0.5 | 180 in all | 2.5 | 3 µs |
| 791319847 (1) | 7 | 230 | 0.022 / 0.026 (0.027) | 2.0 | 1.6 | 0.3 (9) | 0.9 | 180 in all | 10.3 | 18 µs |

What this finds:
- **No period-two structure in conditions, orientation, TF, blanks, durations or frame counts.** All are within about
  2–3 null SDs of an unordered sequence.
- **The start times alternate at the microsecond level.** The start-to-start intervals take two values, 3.0025 and
  3.0026 s. Their alternating component is up to 10 null SDs, with an amplitude of at most 18 µs.
  - **Confirmed in the sessions with no F4 units (Will 2026-11-05).** Every one of the 12 sessions has the same two
    interval values, 3.0025 and 3.0026 s.
    - Without F4 units: 10 of 21 blocks are above 3 null SDs, the largest 10.3 SDs (17 µs, 755434585 block 7).
    - With F4 units: 9 of 15 blocks, the largest 10.3 SDs (18 µs, 791319847 block 7).
    - Two blocks of 732592105 each hold one 3.0192 s interval (181 frames). That inflates their amplitude figure
      (87 and 148 µs), though they alternate at only 1.0 SD.
  - Method note: for independent jitter on onset times, the interval series has r1 = −0.5 exactly.
- Not interpreted.
- **Recorded (Will 2026-11-05):** “stimulus tables ruled out; unit-level alternation (e.g. adaptation) remains,
  untested, fresh data only.”

**(b) The two units in both lists: not comparable (Will 2026-11-05).**
- F2 peaks are in unfolded coordinates (cycles per mean spacing).
- F4 families are in physical time (fractions of f_base).
- There is no common axis. The rule's descriptive Hz (bin centre × rate) is warped by the unfold and is not a
  physical frequency.
- The units are 754829445/951768340 (F2 argmax 0.725; F4 family 11/2) and 757216464/951801318 (F2 1.175; F4 5/2).
  The values are kept in `posthoc/f2_f4_overlap.json`, marked not comparable.

### III.3 The 8 "oscillation" units (descriptive; `posthoc/oscillation_units.json`)

| session | unit | stratum | P (c_P) | argmax (cycles/mean spacing) | descriptive Hz | area | OSI | OSI tercile |
|---|---|---|---|---|---|---|---|---|
| 732592105 | 915960592 | E0M0 | 4.07 (3.83) | 1.575 | 18.4 | VISp | 0.076 | T1 |
| 754829445 | 951768340 | E0M1 | 4.65 (3.83) | 0.725 | 4.8 | VISp | 0.677 | T3 |
| 754829445 | 951768441 | E1M0 | 4.72 (4.02) | 0.775 | 17.3 | VISp | 0.079 | T1 |
| 754829445 | 951768830 | E1M0 | 5.55 (4.02) | 1.075 | 22.7 | VISp | 0.049 | T1 |
| 757216464 | 951801318 | E0M1 | 6.33 (3.94) | 1.175 | 6.9 | VISp | 0.810 | T3 |
| 760693773 | 951789104 | E1M0 | 9.15 (3.86) | 0.925 | 24.0 | VISp | 0.029 | T1 |
| 791319847 | 951062112 | E0M1 | 4.06 (3.88) | 1.125 | 9.6 | VISp | 0.387 | T3 |
| 797828357 | 951091771 | E0M1 | 4.84 (3.84) | 1.225 | 11.8 | VISp | 0.203 | T3 |

- **Area** comes from the Allen cache's `units.csv` → `channels.csv` (ecephys_structure_acronym); both sha256s are
  recorded. **No cortical layer** is in the cache. The probe's vertical position is recorded, but it is not a layer.
- **The OSI terciles** use the read's own edges (`summary.json`). The split is 4 T1 and 4 T3.
- **Descriptive Hz** is the bin centre × the in-presentation mean rate, warped by the unfold.
- **The population excess is conditional on the null calibration.**
  - The member check failed for 3 of 26 members on F2 and VOIDed 3 strata, so the shared nulls are not valid for
    every member.
  - The strata that passed are validated on their medoid and on the members checked, not on every unit.

### III.4 Why R2 and R4 refuse about half their replicates (`posthoc/R_refusals.json`)
Recorded before those arms are reused anywhere. Only synthetic trains were used (the R arms' gamma renewals).

- **Where.** Every refusal is `engine/sf.py:180 structure_factor_rate`, "rate grid does not cover the record", reached
  through `stats.profile_loo` → `contrast.contrast_profile`.
  - On a sample of 96 replicates from 8 of the 48 R jobs, the reproduction matches the committed refused flags 96/96.
- **Why.** `gen.span_gamma` draws a fixed count, n = round(span_rate × span), of gamma intervals (dead time 0.1) from
  t0. The train's last event therefore lands at random about the epoch's end t1 (5–95%: −29 to +30 s).
  - When the train runs past the end of the λ̂_LOO grid, the engine refuses.
  - Over all 4,000 replicates of the sampled jobs: refused and ending after t1, 1,974; not refused and ending inside,
    2,023; ending after t1 but not refused, 3.
- **So it is the generator,** not a fit, a condition or a pool.
  - The F4 null family gamma4 uses the same generator, but it is read at a constant rate (`profile_const`), so it
    never refused.
- **What the reported R fire rates rest on.** Refused replicates are counted, never substituted (`blocks.f4_rep`). The
  R2 and R4 F4 fire rates therefore rest on the replicates whose train ended inside the epoch.
- **Before reuse (Will 2026-11-05).** The generator is fixed first: it stops at the epoch end. Then the arm is
  re-sealed. Only then may it be used again.
- **Survivors are a biased null sample.** Refusal depends on the drawn train (it happens on overrun), so the
  replicates that survive are those whose total span fell short of the epoch.

**Reach: every use of `gen.span_gamma` in ARSv2's sealed reads, A0–A2 included (Will 2026-11-05).**

| read | use | gated? | read path | refused |
|---|---|---|---|---|
| H1 A0, A0b, A1, A2 | none: `reread/h1` (outside `mech/`) has no `span_gamma` and no gamma generator in any read path | – | – | – |
| H1 mech F4null, `F4.cal.gamma4` | D22 stationary family, calibration | **yes** (sets c*_g) | constant rate (`profile_const`), record = the train's own span | **0 / 48,000** |
| H1 mech F4null, `F4.val.gamma4` | the same, validation | **yes** (the gate) | the same | **0 / 96,000** |
| H1 mech F4conf, `F4.conf.R2` | confound R, shape 2 | no (§2: reported, not gated) | λ̂_LOO (`profile_loo`), grid = the epoch | 5,961 / 12,000 |
| H1 mech F4conf, `F4.conf.R4` | confound R, shape 4 | no | the same | 6,040 / 12,000 |

The same construction (a fixed count from t0 at a rate) is also in three sealed engine gates. None of them uses
`span_gamma`.
- **The gates.** `gates/g2_lock.py` (schedcal gamma4), `g2_lock_d21.py` and `g2_lock_d22.py` (gamma4).
- **How they read.** Each reads at a constant rate with no external rate grid, so the record is the train's own span.
  None can refuse on overrun. None catches EngineRefusal, so a refusal would have stopped the gate, not dropped a
  replicate.
- **The related per-segment generator.** `gen.renewal_segments`, used by the F1/F2 confound R, starts each segment at
  0 and is read per segment. It refused 0 of 24,000 (R2) and 0 of 24,000 (R4).

**So no gated arm in any sealed read had a refusal from this generator, and no read needs a disclosure.**
- The refusals fall only in the F4 confound arms R2 and R4. Those are reported, not gated, and they feed only the
  "not separated from R" label.
- No F4 group carries that label, and F4 is INAPPLICABLE for every unit, so no label rests on them.
- No verdict changes.

## Files
- **Rule and corrections:** `reread/H1_MECH_RULE.md`.
- **Timestamps:**
  - receipts: `reread/timestamps/H1MECH_{SEAL,PREREAD}_STAMP_2026-11-04.txt(.ots)`;
  - verification: `…_VERIFY.json`.
- **Read:**
  - launcher: `runs/read_h1mech_2026-11-04.sh`;
  - outputs: `reread/results/H1/mech/{assembled,read,read_logs}/`.
- **Post-hoc:**
  - scripts: `runs/h1mech_posthoc_2026-11-05.py` and `runs/h1mech_r_refusals_2026-11-05.py`;
  - outputs: `reread/results/H1/mech/posthoc/`.
- **Run logs:** `runs/RUN_2026-11-04_preread.md`.

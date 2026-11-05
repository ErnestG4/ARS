# H1 mechanistic report: RULE (2026-10-31). Committed before any computation

This is `reread/H1_MECH_PLAN.md` (37d6973) with Will's choices filed (DECISIONS.md 2026-10-31). There is one
addition, made at this commit and before any compute, flagged **[ADDED]** in §2b. Every number below is fixed now.

**Sequence.** Code is written next. Its known-answer tests must pass before any synthetic replicate runs. No real spike
is read until every gate in §4 has passed or been filed.

## 0. Scope
- **It is descriptive.** No hypothesis is decided, so no count clause decides anything. Every cross-unit summary is a
  proportion with a Wilson 95% interval: per stratum, per session and per OSI tercile. A test would need its own rule,
  written under the standing count-clause lesson (REREAD_FINDINGS).
- **Units: the 221 A2-readable units only** (Will). ≥ N_min = 4,000 qualifying events, on A2's session × stratum
  structures (`reread/results/H1/A2_calibration/structures.json`, JOBS.json `strata`).
  - The 717 units below N_min and the VOID unit (s757216464_u951802070) are listed, not read: the power limit.
- **Data.**
  - Unfolded features (F1, F2): A2's PSTH segments (per presentation, ≥ 30 events), read on the stratum's D16 bins
    [f_lo, 2] in cycles per mean spacing, exactly as A2 read them.
  - Physical features (F3, F4, F5): the unit's spike times over the drifting-grating epoch, plus the session's
    presentation table, read in physical mode with λ̂_LOO (D14, D19, D20).
- **Engine.** As sealed (`engine-v2-seal`), plus the read-only `psth_loo_rates` accessor (SEAL_AMENDMENTS.json).
  - New code lives in `reread/h1/mech/`, not in `engine/`.
  - Pinned environment as in H1_RULE.
- **Labels.** LATTICE/REJECT are not evaluated (Amendment 1). Families are named by members; fundamentals are
  UNVALIDATED (D20).

## 1. Features
- **Gated thresholds** are the **q99.5 of 2,000 calibration replicates**.
- **Validation** uses **4,000 replicates** on disjoint seeds. It passes iff the exceedance rate is ≤ 1.5% with Wilson
  99% upper ≤ 0.02 (the D22/D25 rule; k ≤ 57).

### F1. Broad low-f excess ("bursts")
- **Object.** The unit's segment-averaged ln S̄_b on the stratum's D16 bins (A2's object, before the distance).
- **Statistic.**
  - z_b = (ln S̄_b − m_b) / s_b, with m_b and s_b the per-bin mean and SD (ddof 1) of the stratum's Poisson
    **calibration** replicates.
  - B = the mean of z_b over the **low band**: the stratum's lowest 6 bins.
  - F1 fires iff B > c_B **and** z_b > 0 in ≥ 5 of the 6 low-band bins.
- **Null.** Per-segment Poisson on the stratum medoid's segment structure (`gates/nmin.seg_template('Poisson', …)`;
  A2's construction).
- **Name.** "Broad low-f excess". "Bursts" is the reading only where no constructed confound (§2) also fires.

### F2. Peaks ("oscillation")
- **Object.** As F1.
- **Statistic.**
  - Let W be the stratum's median-segment W = 6 / T_seg (T_seg = the medoid's median segment count), and
    j = round(2W / 0.05) bins.
  - p_b = min(z_b − z_{b−j}, z_b − z_{b+j}).
  - P = the max of p_b over the testable bins: those b with both b − j and b + j inside the band.
  - F2 fires iff P > c_P. It reports the argmax bin.
- **Testable bins** are published per stratum. A peak outside them is **unreadable, not absent** (D18(4)).
- **Physical coverage, descriptive only.** The bin centre × the unit's in-presentation mean rate, warped by the
  unfold. Each unit's covered Hz range is published.
- **Null.** As F1. c_B and c_P come from the same calibration replicates.

### F3. Protocol lines (named; display only)
- **Lines.**
  - The D20 timing lines of the session's drifting-grating table (`engine.protocol.timing_lines`, timing only), at
    f_max = 2 Hz.
  - ∪ D17's k·f_base and m·TF in band.
  - f_base = 1 / (median start-to-start interval).
- **Per unit.** The physical-mode contrast C(f) at every named line, under the λ̂_LOO Jarvis–Mitra subtraction (arm
  (ii), as `gates/g2_lock_d22.py` reads arm (ii)). Arm (i) is not permitted (D19).
- **Above 2 Hz.** The TF lines above 2 Hz are listed and marked "outside the gated band; λ̂_LOO cannot carry
  modulation above about half its grid rate (D21(a))". They are not read.
- No threshold.

### F4. Locking (family level, D18)
- **Read.** `contrast.contrast_profile(mode="physical", f_base, f_max=2, rate=λ̂_LOO, protocol_lines=F3's list)`, then
  `lock_readout(cp, c*_g)`.
  - It publishes the families, the testable set and the unreadable fractions with their reasons.
  - The fundamental is UNVALIDATED.
- **Calibration groups: 24 = session × event-count half** (Will). The halves are A2's E0 and E1: E0M0 ∪ E0M1, and
  E1M0 ∪ E1M1.
  - **Group medoid:** the member whose qualifying-event count is nearest the group median (ties: the lower unit_id).
  - The VOID unit is not a member.
- **Threshold c*_g.** The D22 design on the group:
  - three families: Poisson and gamma(4) (dead time 0.1) at the session's drifting-grating span and the medoid's mean
    rate over that span; and **schedule-locked** trains on the session's **actual** table, read through λ̂_LOO exactly
    as the data are;
  - schedule-locked train = inhomogeneous Poisson whose rate is the medoid's per-(orientation, TF) mean in-presentation
    rate × (1 + 0.5 cos 2π·TF·(t − start)) during presentations (blank = its blank rate), and the medoid's mean
    between-presentation rate outside them;
  - q99.5 over the 3 families, 2,000 calibration per family, **one calibration set**, 4,000 validation per family.

### F5. Full-frequency spectrum (gamma; **display only**, Will 2026-10-31)
- Per unit: the segment-averaged physical S(f), with one segment per presentation and K = 5 (W = 3 Hz at 2 s).
- Read under the per-presentation λ̂_LOO Jarvis–Mitra subtraction, at f = 1, 2, …, 100 Hz. The m·TF lines are marked.
- **Every figure and table is labelled "uncalibrated, not read for any verdict".**
- **Cost gate.** The first wave times it on 10 units. If 221 units project to > 5 CPU-h, F5 is skipped and recorded
  as skipped.

## 2. Constructed confounds (reported, not gated; each must be able to fire)
Each confound is built and read through F1, F2 and F4 at their thresholds: 500 replicates per arm per stratum for F1
and F2, and per group for F4.
- **U, unfold residue.**
  - Inhomogeneous Poisson with the medoid's per-condition mean rates and a within-presentation TF modulation of depth
    m ∈ {0.5, 1.0}, on the session's actual table.
  - For F1/F2 it is read through `psth_unfold` (k_p = 20) and segmented as in A2. For F4 it is read through λ̂_LOO.
- **R, renewal regularity.** Gamma renewal of shape 2 and 4 per segment, with dead time 0.1.
  - F1/F2: per-segment, on the medoid's counts.
  - F4: whole-train, at the group span and rate.
- **G, trial gain.** As U at m = 0, with a per-presentation gain ~ Gamma(shape 1/0.3², mean 1).
- **Labelling.** Where a confound's fire rate has Wilson 95% lower bound > 0.015, that stratum's (or group's)
  positives carry **"not separated from ⟨arm⟩"**.

## 2b. [ADDED at rule commit] Member check of the shared nulls
- **Why.** A2's verdict-level check failed for 5 of 26 strata under a shared calibration (72ff89a). A stratum or group
  threshold is validated on its medoid's structure only, so this checks it on the members.
- **Who.** A2's validation subset: the 26 units, max(2, ⌈0.1 n_s⌉) per session (JOBS.json `subsets`). Each is checked
  against its own stratum (F1, F2) and its own group (F4).
- **What.** 4,000 replicates on the member's **own** structure:
  - Poisson segments on its own segment counts, for F1 and F2;
  - the schedule-locked family with its own per-condition rates, for F4.
  - Same pass rule: exceedance of the stratum's c_B / c_P (or the group's c*_g) ≤ 1.5%, with Wilson 99% upper ≤ 0.02.
- **If a member fails,** that feature reads **VOID for every unit of that stratum (or group)**: "shared null not valid
  for its members". It is reported, and nothing is re-calibrated per unit without Will.

## 3. Power preconditions
200 replicates per cell per stratum (F1, F2) or group (F4). Reported: detection per cell with Wilson intervals, and
size₉₀ (the smallest planted size detected at ≥ 90%).
- **F1.** Each event of a Poisson segment, with probability ε, gains 2 children at independent Exp(mean 0.05) offsets
  (in mean spacings). Segment counts are restored by uniform thinning. ε ∈ {0.05, 0.1, 0.2, 0.4}.
- **F2.** Within-segment rate 1 + d·cos(2π f_p x) in unfolded time (thinning from a rate-(1 + d) Poisson), with segment
  counts restored by thinning.
  - f_p is the testable bin centre nearest to 0.8, 1.1 and 1.4.
  - d ∈ {0.1, 0.2, 0.4, 0.8}.
- **F4.** G4.family's planting on the group's schedule-locked train.
  - Fractions {1/2, 1/3, 2/5}, κ = 4, ε ∈ {0.02, 0.05, 0.1, 0.2}.
  - Detection at family level: some family contains a member of {n·f0}.
- **Precondition.**
  - Where the largest planted size is detected < 90%, the feature reads **UNPOWERED** for that structure.
  - Otherwise, a non-firing unit reads "not detected; size₉₀ = x here".
- **Witness.** The largest planted size of each feature must fire at ≥ 90% in at least one structure. If not, the
  feature is INAPPLICABLE for the report.

## 4. D23 (simulated 2026-10-31, `gates/power.py`, 20,000 simulations, seed (20261028, 1))
Each gate below is one calibrated gate in D23's sense, and each meets ≥ 0.95.

| gate | structure | P(PASS \| exact) |
|---|---|---|
| F1+F2 null gates, all strata jointly (≤ 48 × 2) | per stratum: q99.5 of 2,000, 1 family, 1 set, 4,000 validation | 0.9997 each; **0.972 jointly** |
| F4 null gates, all 24 groups jointly | per group: max of 3 families, 1 set, 4,000 each (dominant case) | 0.9997 each; **0.993 jointly** |
| member check, all jointly (26 × F1, F2, F4) | a member's 4,000 against a 2,000-calibrated threshold | 0.9997 each; **0.977 jointly** |
| (disclosed) every gate together | product | 0.942 |

- At 2,000 member replicates the member check would be 0.986 each and **0.34 jointly**: it fails D23 and is not used.
- **A failed gate** is "FAIL as sealed" for that structure. The feature reads VOID there, with attribution. Nothing is
  re-run without Will.

## 5. Order, seeds, machines, cost
**Order.**
0. **§9.F dry run.** The exact launcher on a cheap input (2 strata, 2 groups, 20 replicates per block), then both
   reads and the `cmp`. The read runs on **4 synthetic stand-in units**: Poisson trains placed on real session tables,
   through the real data path. **No real spikes are used** (corrected at fd7543d+1, before any compute; the first text
   said "4 units", which would have read real spikes before the gates). Its `cmp` line is committed before step 1.
1. **First wave** (both machines). One chunk of each block, timed. F5 is timed on 10 units, synthetic λ̂ inputs only.
2. F1/F2 nulls and gates.
3. F4 nulls and gates.
4. Member check, confounds and power.
5. **Data read** (real spikes), only after every gate has passed or been filed.
   - **The double read:** two separate processes, then `cmp` of every output file.
   - Timings go to `*.timing.json` sidecars, never into a cmp'd file.
   - No verdict line is printed before the cmp passes.
6. Report.

**Seed bases** (unused at 37d6973):

| base | use |
|---|---|
| 20261060 | F1/F2 calibration |
| 20261061 | F1/F2 validation |
| 20261062 | F4 calibration |
| 20261063 | F4 validation |
| 20261064 | confound arms |
| 20261065 | power arms |
| 20261066 | member check |

Seed words are [base, crc32(block tag), session, stratum or group index, replicate].

**Machines (Will 2026-10-31): the workstation (12 workers) and char (4 workers). Spot is not used.**
- Chunks are self-describing .npz files: seed words, structure sha256, code sha256, machine. They are merged by rsync,
  as in A2.

**Cost model** (committed; the F4 entry is the D22-derived estimate, to be replaced by the first-wave measurement):

| block | replicates | s per replicate (workstation) | CPU-h |
|---|---|---|---|
| F1/F2 null | ≤ 48 × 6,000 | 0.99 (A2, measured) | 79 |
| F1/F2 member check | 26 × 4,000 | 0.99 | 29 |
| F1/F2 confounds U, R, G | 48 × 500 × 5 | 1.35 (U unmeasured) | 45 |
| F1/F2 power | 48 × 200 × 16 | 0.99 | 43 |
| F4 null | 24 × 18,000 | 3.6 (D22-derived) | 432 |
| F4 member check | 26 × 4,000 | 3.6 | 104 |
| F4 confounds | 24 × 500 × 5 | 3.6 | 60 |
| F4 power | 24 × 2,400 | 3.6 | 58 |
| F5 + data reads | 221 × 2 | — | ≤ 7 |
| **total** | | | **≈ 857** |

- char's factor is 1.3.

**First-wave rule (round 84's).**
- If any block's measured s per replicate is > 1.25× its model, **stop that block and report**. The block's model is
  the F4 entry once measured.
- **The F4 model is replaced** by the first-wave measurement. If F4 then projects above 1.25 × 654 CPU-h (its four
  rows), stop and report before step 3.
- Checks at the first wave and at 25%, 50% and 75% of each block.

## 6. Choices filed (Will 2026-10-31)
1. Units: the 221 readable only.
2. Seeds: fresh for the F1/F2 baselines.
3. Locking: 24 calibration groups (session × event count).
4. Gamma: F5, display only, ≤ ~5 CPU-h, or skipped.
5. Machines: the workstation and char.

## Correction M1 (2026-10-31, at build review; before any replicate or any spectral statistic of real spikes)
Labelled a correction: it resolves a contradiction in this rule's own text, and nothing has computed. Will is
informed and may overrule it before the data read.

- **Q1, rates before the gates.**
  - §1 F4 and §2 build the nulls from **the medoid's** per-condition, blank, between-presentation and span rates (and
    each member's, §2b). These can only come from the real trains, so §0's "no real spike is read until every gate
    has passed" contradicts the rule's own construction.
  - **Resolved, following A2's `--prepare` precedent:** `structures.py --prepare-rates` reads the 222 qualified
    units' trains for **window counts only**. It is checked against A2's structures.json.
  - No spike time enters a spacing, spectral or contrast statistic before the gates. §0's clause is read as **"no
    spectral, spacing or contrast statistic of real spikes is computed before the gates"**.
- **Q2.** The validation and member gates count threshold exceedance (B > c_B; P > c_P), which is what the threshold
  is the quantile of. F1's full fire rate (with the ≥ 5/6 clause) is reported beside it.
- **Q3.** UNPOWERED iff **any** cell at the largest planted size is detected < 90% (conservative). size₉₀ is reported
  per cell.
- **Q4.** "Nearest testable bin centre" ties in every stratum (the targets sit on bin edges). Take the **lower** centre:
  0.775, 1.075, 1.375.
- **Q5.** F2 power detection = F2 fires at any testable bin. Whether the argmax lies within one bin of f_p is reported.
- **Q6.**
  - For F4, U at m = 0.5 **is** the schedule-locked null family by construction, so it cannot fire above nominal. It is
    reported **INAPPLICABLE** (a dead arm), not as "does not fire".
  - R is read through λ̂_LOO, as the data are.
- **Q7.** G's gain applies to every presentation, blanks included, and not to the gaps.
- **Q8.** Each F4 member uses its own blank, between-presentation and per-condition rates.
- **Q9.** UNPOWERED wins over a firing unit. The statistic stays in the record.
- **Q10.** `invalid_times` intervals inside the epoch are ignored, as in A2. They are listed in the output.
- **Q12.** "Oscillation" is the reading for an F2 positive only where no confound is flagged, as with F1. F4 has no
  reading name: it reports families.
- **F5.** The sealed `structure_factor_rate` refuses 1–100 Hz on the accessor's own λ̂ grid (steps of about 7 ms). F5
  therefore uses a declared linear resampling of λ̂_LOO.
  - It is display only and stays labelled "uncalibrated, not read for any verdict".
  - The resampled λ̂ still cannot carry modulation above about 18 Hz, so the m·TF lines remain marked.
- **Q11, open for Will (it does not block the gates; it governs how F3/F4 are labelled at the read).**
  - The drifting-grating epoch (about 3,812 s) holds 1,261 s of presentations. Its two ~992 s inter-block gaps carry
    other stimuli.
  - λ̂_LOO, and every F4 null family, treat all gaps as **one constant rate**. Real between-block rate changes are
    therefore **not in any F4 null**.
  - Until Will rules, every F3 and F4 output carries the label **"gaps (≈ 2/3 of the record) hold other stimuli, read
    at one constant rate; not in the null"**.

## Correction M2 (2026-10-31, at the first wave; before any F4 replicate counts and before any real read)
- **Found.** The first wave crashed in the F4 null.
  - The sealed builder `gates/negatives.lam_loo_grid` (D22's arm (ii)) **refuses** any presentation whose
    condition-mates hold no event: its kernel width divides by the pool size.
  - D22's rate model is ≥ 4 Hz everywhere, so its gate never met this case.
  - Real units are selective. 13 of the 222 have a condition, or the blank, with **zero** events. Example: group
    732592105_E0's medoid has 0 Hz in 12 conditions and a blank rate of 0. 26 have a condition expecting < 3 pooled
    events.
  - So the rule as written could calibrate neither those groups' nulls nor those units' F4 reads.
- **Correction.** `reread/h1/mech/stats.lam_loo_grid_m2`, used for **every** λ̂_LOO in F3/F4: the nulls, confounds,
  power, member check and data read.
  - Where a presentation's condition pool is empty, its leave-one-out rate is **0** (the PSTH of an empty pool).
  - Otherwise it is the sealed function, operation for operation. `tests/test_m2.py` pins byte identity when no pool
    is empty, and shows the sealed function refusing where M2 returns 0.
  - Each unit's read records `lambda_empty_pool_presentations`.
- **What certifies it.** The F4 gates (§1, §2b) calibrate and validate the construction **as used**. D22's sealed
  validation does not cover the empty-pool branch, and that is recorded.
- **Consequence.** The first-wave chunks computed before M2 carry the old code sha. They are deleted and recomputed,
  and the §9.F dry run is re-run on the new code.
- Will is informed and may overrule before the data read. The fail-closed alternative is F4 REFUSED for those units,
  but the calibration crash would still need a fix.

## Correction M3 (2026-10-31, at the first wave; to the cost measurement only, no statistic)
- **Found.** §5's "one chunk of each block" mis-measures the F4 blocks, which mix job kinds of very different cost.
  - F4null's first job is the constant-rate Poisson family, at 0.36 s per replicate. Its schedule-locked third is read
    through λ̂_LOO at about 2.5 s.
  - So the first wave projected F4 at 208 CPU-h. The 1.25× rule would then have stopped F4null spuriously once its
    λ̂_LOO jobs ran.
- **Correction.** Per F4 block, the first wave times the first chunk of **every cell**: F4null 6, F4member 1, F4conf 5,
  F4power 12. The block's model is the **replicate-weighted mean**.
- The F1/F2 blocks are unchanged: one chunk each, with ratios 0.29–0.39.
- `firstwave.py` is not in the chunk code hash, so no chunk is invalidated.

## Correction M4 (Will 2026-10-31, after the reboot; before any real read and before any M4 replicate)
Closes Q11 (M1) for everything M4 covers. Will's decisions (a)–(d), verbatim in substance:
(a) `lam_loo_grid_m4` changes λ̂ **in the read** as well as in the generators;
(b) one rate per DG block for the ~1 s inter-presentation gaps;
(c) a leave-one-out PSTH across movie repeats, and the witness has a movie-locked arm. Fallback, only if the witness
fails: excise the movie blocks (M4b) and re-check N_min per unit after excision;
(d) leave one repeat out within each movie (NM1: 10 repeats in its one epoch block; NM3: 5 per block, pooled across
its two blocks). No spike outside the epoch is read.
Spontaneous pieces are each at their own constant rate.

**Gap model** (`reread/h1/mech/gaps.py`; timing only, from the stimulus CSVs, sha256-checked against the MANIFEST).
The epoch minus its presentations is partitioned, the same way in all 12 sessions:
`DG[2] | const 31 s | NM3[3] 5×120.1 s | const 30 s | NM1[4] 10×30.0 s | const 30 s | DG[5] | const 301 s | NM3[6] 5×120.1 s | const 30 s | DG[7]`.
The partition covers the gap time exactly (`tests/test_m4.py`).
- `dg_isi`: a DG block's inter-presentation gaps, one constant rate per block = events / seconds over those gaps.
- `const`: each other maximal interval between DG blocks, at its own constant rate.
- `movie`: each repeat (NM1 900 frames, NM3 3,600 frames). λ̂ is the sealed kernel (width k_p × median repeat duration
  / pool size, k_p = 20) over the other repeats of the same movie, normalised by their number. It is summed within
  8 widths (each omitted term is < e⁻³²). An empty pool gives 0, as in M2.

**λ̂ (read side).** `stats.lam_loo_grid_m4`. Inside presentations it is `lam_loo_grid_m2` byte for byte. Outside them
it follows the gap model above. With no gap model it returns M2's output, which is byte-identical to the sealed
function wherever no pool is empty; `tests/test_m4.py` pins both. **Interpretation recorded:** "byte-identical to
sealed when every gap rate is equal" is implemented as these two pins. Per-piece in-sample rates equal to the pooled
one cannot be byte-equal in floating point. Every F3 and F4 read uses it: nulls, confounds, power, member check and the
data read (`stats.m4_read_inputs`, model `CF.M4_MODEL`).

**Generators.** `gen.table_train_m4`. Presentations are drawn exactly as `table_train` draws them, in the same order;
then each gap segment at its rate unit's rate: one per DG block's gaps, per const piece and per movie block. These
rates are counts only, the M1 reading. **Production nulls carry no movie-locked profile:** the read's leave-one-out
PSTH is what removes movie-locked structure, and W2 tests exactly that. The F1/F2 paths are unchanged; they keep
`table_train`.

**Witness** (`reread/h1/mech/witness_m4.py`). Every number below is fixed here, before the witness runs.
- **Inputs.** Synthetic trains on session 754312389's table. Condition rate 5 (1 + 0.5 cos ori) Hz, blank 5 Hz,
  schedule depth 0.5.
- **Arms.**
  - W1a: DG gaps × (1, 0.5, 2); const pieces × 2, × 0.5, … in time order.
  - W1b: NM3[3] × 0.5, NM1[4] × 2, NM3[6] × 2.
  - W2: uniform 5 Hz plus a movie-locked profile per movie: Gaussian-smoothed white noise, σ = 0.05 s, w = clip(x / 3 SD,
    ±1), depth 1.
- **Nulls.** Each arm has its matched-constant null: one pooled gap rate equal to the arm's time-weighted mean, so the
  expected event counts match. This is the pre-M4 pipeline's null for such data.
- **Reads.** max_Ch under λ̂ `m2` (pre-M4), `m4` and `m4b` (movie repeats excised: their events removed and λ̂ = 0
  there), on the same trains. 800 per arm.
- **Rule.**
  - The threshold is the q95 of the matched null's reads under the same model.
  - FIRES (m2): Wilson 99% lower bound > 0.10. CLEAN: Wilson 99% upper bound ≤ 0.125.
  - Verdicts: PASS = FIRES and CLEAN; INERT = CLEAN without FIRES (the old model shows nothing to remove); FAIL = not
    CLEAN.
  - P(all three arms CLEAN | exact) = 0.9995 (10,000 simulations); P(FIRES | exact) = 0.
- **W0, F1/F2 gap immunity.** 20 completed F1/F2 null chunks (picked by seed [20261072, 0]) are recomputed under the M4
  code. Their rows and aux must match byte for byte. The test `test_f12_reads_are_gap_independent` is its unit form:
  changing the gap rate changes nothing, while changing the presentation rate does.
- **Decision.**
  - Every arm PASS or INERT under m4: production uses m4.
  - A movie arm (W1b or W2) FAIL under m4: M4b, provided all three arms are PASS or INERT under m4b. N_min is then
    re-checked per unit after excision.
  - Otherwise, stop and report to Will.

**What is redone.** F1/F2 read only in-presentation spikes (the U and G arms generate gaps and discard them), so every
F1/F2 block is gap-independent.
- Completed F1/F2 chunks under the pre-M4 code sha are **kept** (manifest `kept_code_sha256`), provided W0 passes.
- **Every F4 block is redone on fresh seed bases:** 20261067 (F4 cal), 20261068 (F4 val), 20261069 (conf), 20261070
  (power), 20261071 (member).
- The witness uses seed base 20261072.
- The pre-M4 F4 chunks (F4null 8,275 replicates, plus the first-wave chunks) are archived, never merged.
- The §2b member check is F1/F2 plus F4. Its F4 part is redone; its F1/F2 part is unaffected.

**D23.** The F4 gate structure is unchanged (q99.5 of 2,000, 3 families, one set, 4,000 validation), and `gates/power.py`
simulates the rule from order statistics without the generator. So §4's figures stand: 0.9997 each, 0.993 jointly. The
re-run is recorded at the first wave.

**Labels.** `GAP_LABEL_M4` replaces the Q11 label on every F3 and F4 output. It keeps only what M4 cannot cover: rate
changes inside a piece, and movie-locked structure finer than the PSTH kernel. Under M4b the movie part reads
"excised".

**Cost (supersedes M3's sampling; TOOLKIT §9.H).**
- Per F4 block and cell, the first wave times the cheapest, median and most expensive job, by the medoid's (or member's)
  mean rate over the span (counts only).
- Each job's model is interpolated in that rate, flat outside the measured range. The worker checks every chunk
  against its own job's model.
- The F4 projection (workstation-equivalent) is compared with 1.25 × 654 = 817.5 CPU-h. Above it: stop and report.

**Machines (Will 2026-10-31).** The workstation, spot and char, char once Will confirms it is up and its chunks are
merged and verified.
- Spot's factor is measured by its own first wave.
- Any machine can be drained gracefully (`chunks/DRAIN_<machine>`): in-flight chunks finish and nothing new starts.
- Shares are residues mod 60, so work can be reassigned without recomputing anything.

**Order.**
1. This commit seals M4.
2. Witness and W0.
3. The decision above.
4. Real gap counts (`structures.py --prepare-gap-rates`, counts only).
5. The M4 manifest.
6. The stratified first wave on each machine.
7. Production.
8. The double read and `cmp` (as rehearsed in §9.F), then the report.

Nothing is pushed without Will.

## Correction M5 (Will 2026-11-03, during M4 production; before any real read)
Raises the per-worker memory limit. No statistic, seed, replicate or read changes.

**The change.** `reread/h1/mech/config.py`: `WORKER_GB` 3.0 → 4.5 (commit `cc2b43f`). `jobs.compute_chunk` sets it as each
pool worker's soft RLIMIT_AS (`gates.common.cap_memory`).

**Reason.** On 11-03, F4member chunks in residues 0-23 failed with `_ArrayMemoryError` (an 802–806 MiB float128 array in
`engine/sf.py:frac_phase`) on the workstation (19:53) and on spot (21:20), at 10 and 24 workers. The cause is the 3 GB
cap, not machine memory. A probe of the first 20 to-do workstation chunks, each in a fresh spawned process under 3 GB
(`reread/results/H1/mech/diag/probe_f4member_2026-11-03.py` → `probe_f4member_cap3gb_2026-11-03.jsonl`), passed 20/20,
with VmPeak 1.32–2.89 GB. The maximum was `F4.member__s797828357_u951091707` r0=100, the first chunk in the workstation's
queue. Production workers fork from a parent that already holds the manifest and imports, and each runs several
chunks, so they start from a higher baseline. That baseline pushes the heaviest chunks past 3 GB. The F4member chunks in
residues 24-59 had all completed under the same cap.

**Effect.** The limit only decides whether a chunk runs. It does not enter any computed value: rows, aux and meta are
unchanged apart from the code sha the chunk is stamped with.

**Diff guard** (before the hash was recorded). The pinned code is commit `1f948bc` (Correction M4 sealed), whose
`CODE_FILES` hash to the M4 sha `9bae28c6be77…` that every M4 chunk carries. The manifest records only `rule_commit`
`123395d`, which predates the mech code, so 1f948bc is the base. `git diff 1f948bc cc2b43f -- <CODE_FILES>`:
```
diff --git a/reread/h1/mech/config.py b/reread/h1/mech/config.py
index a7f4a97..893a2ed 100644
--- a/reread/h1/mech/config.py
+++ b/reread/h1/mech/config.py
@@ -111,7 +111,7 @@ F4_BLOCKS = ("F4null", "F4member", "F4conf", "F4power")
 F4_MODEL_CPU_H = 654                                      # "1.25 × 654 CPU-h (its four rows)"
 FIRST_WAVE_MAX_RATIO = 1.25
 CHECKPOINTS = (0.25, 0.5, 0.75)
-WORKER_GB = 3.0
+WORKER_GB = 4.5
 
 BLOCKS = ("F12null", "F12member", "F12conf", "F12power", "F4null", "F4member", "F4conf", "F4power")
 
```
- numstat: `1 1 reread/h1/mech/config.py`, the only hashed file changed.
- The only `.py` changed anywhere in the repo between the two commits is `config.py`. The other changes since 1f948bc
  are monitoring shell scripts and run logs, none hashed.
- `git status --porcelain -- <CODE_FILES>` is empty.
- The sha from cc2b43f's blobs equals the live `code_sha()`, which is
  `970214c6860b6861f6b3022973e67d0bbbc8aac6d78265fbe14631e6c98e9756`.

**Hashes.** `MECH_JOBS.json` `kept_code_sha256` holds, for every block, the M4 sha (`9bae28c6…`) and the M5 sha (`970214c6…`),
with F1/F2 keeping the pre-M4 `ee7ac40e…`. The worker stamps chunks with the live sha, and `verify()` accepts only the
live sha or a kept one, so the M4 entry is what keeps every completed M4 chunk valid under the M5 code. The new key
`correction_m5` records both shas and commits. The manifest sha changes from `8fd909c7…` to `aeabda30…`. Writing the
manifest with `write_manifest` round-trips the old file byte for byte, so the kept lists and `correction_m5` are the
whole change.

**Witness** (before the main F4member run; `reread/results/H1/mech/diag/witness_m5/`).
- Will's text compares against the probe's outputs in `diag/`, but the probe kept no outputs: it recorded memory only.
  So, before the edit and under the M4 tree, `m5_ref.py` computed the same 20 chunks: fresh spawned processes, the old
  3.0 GB cap, the production writer (`save_npz`, `chunk_path`, machine `workstation`, `versions()`), meta labelled with
  the M5 sha. Output: `ref/`.
- `m5_witness.py` then computes them with the production path under M5. That is `jobs.compute_chunk` in a fork pool
  like `jobs.worker`'s, the 4.5 GB cap from config, the live sha, writing into the production store.
- Each chunk is compared whole-file against `ref/` (`filecmp` without shallow, and `cmp`). All 20 must be byte-identical.
  The store must verify before and after against the M5 manifest. Any mismatch stops F4member and is reported to Will.

**Memory budget.** Workers × 4.5 GB plus the parent must fit in RAM with headroom; the worker count is lowered where it
does not fit.
- Workstation: 38 GB visible to WSL. 6 × 4.5 + ~1 = 28 GB, leaving about 10 GB, so 6 workers.
- Spot: the pq-fill MemoryMax of its task is the RAM bound.
- Char: its F4member share (42-59) is complete.

**Leak watch.** `diag/witness_m5/leakwatch.py` logs each pool worker's peak RSS per chunk (VmHWM, reset at each chunk
boundary) and the largest sampled VmSize. A steady rise from chunk to chunk within a worker is flagged in the morning
report. It does not block the run.

## Correction M6 (Will 2026-11-04, during M4 production; before any real read)
Resumes F12conf, which has been held since its cost STOP on 11-02 (ratio 1.319 at the workstation's 25% checkpoint).

**The change.** Only the per-replicate cost constant of F12conf, 1.35 → **1.785 s**:
- in the manifest's `cost_model.per_replicate_s`, the value the worker's cost check reads (`jobs.model_s_per_rep`);
- in its hashed source, `config.COST_MODEL_S` (commit `7c14a75`). `build_manifest` and `firstwave.py` read it; neither
  runs again in this production.

Replicate counts, `max_ratio` 1.25, the checkpoints and the verdict code are unchanged. `COST_MODEL_CPU_H` is unchanged:
no code reads it.

**Basis.** 1.785 s is the workstation's measured mean over the 1,199 F12conf chunks of its run that stopped, all five
arms in round-robin order. By arm: G 2.38, U0.5 2.66, U1 2.78, R2 0.56, R4 0.55. The 1.35 came from a first wave that
timed one job (TOOLKIT §9.H; M4 fixed this for F4 only).

**Diff guard** (M5 treatment). `git diff cc2b43f 7c14a75 -- <CODE_FILES>`:
```
diff --git a/reread/h1/mech/config.py b/reread/h1/mech/config.py
index 893a2ed..abd3581 100644
--- a/reread/h1/mech/config.py
+++ b/reread/h1/mech/config.py
@@ -103,7 +103,7 @@ MACHINE_FACTOR = {"workstation": 1.0, "char": 1.3, "spot": None}   # to its free
                                                           # by its own first wave (firstwave.py, F1/F2 chunks)
 CHUNK = 25                                                # replicates per chunk (A2's CHUNK_REPS)
 # s per replicate, workstation (the committed cost model; F4 = the D22-derived estimate until measured)
-COST_MODEL_S = {"F12null": 0.99, "F12member": 0.99, "F12conf": 1.35, "F12power": 0.99,
+COST_MODEL_S = {"F12null": 0.99, "F12member": 0.99, "F12conf": 1.785, "F12power": 0.99,
                 "F4null": 3.6, "F4member": 3.6, "F4conf": 3.6, "F4power": 3.6}
 COST_MODEL_CPU_H = {"F12null": 79, "F12member": 29, "F12conf": 45, "F12power": 43, "F4null": 432, "F4member": 104,
                     "F4conf": 60, "F4power": 58, "F5+reads": 7}
```
- numstat: `1 1 reread/h1/mech/config.py`.
- The other `.py` files changed since cc2b43f are M5's diagnostic scripts under `diag/`: not hashed, never imported
  by the computation.
- Hashed files are clean.
- The sha from 7c14a75's blobs equals the live sha, `8f34652a6e49b9ce1bbb88de363c7854fb1fa116f0fc8f93fa089742d8d2a1d5`.
- `kept_code_sha256` holds M4 `9bae28c6…`, M5 `970214c6…` and M6 `8f34652a…` for every block, plus pre-M4 `ee7ac40e…`
  for F1/F2. The new key `correction_m6` records the change.
- The manifest sha changes from `aeabda30…` to `f88a69e4…`.

**Core-hours and finish** (stated before resuming).
- F12conf total at 1.785 s: 120,000 × 1.785 s = **59.5 workstation core-hours** (45.0 at 1.35).
- Done and verified: 1,211 chunks, 30,275 replicates.
- Remaining: 89,725 replicates = **44.5 core-hours**.
- It runs on the workstation, where the machine factor is exactly 1.0, so the new estimate is the measurement itself.
  On spot the estimate would carry spot's stored factor 0.7355. That factor was computed against the old 1.35, and
  recomputed against 1.785 it would be about 0.675; running there would bring in a second, derived change.
- The run starts at 6 workers (M5 budget) after the workstation's F4member 18-23/60 (about 05:00 on 11-04). About
  20 core-hours fit before the 08:28 drain; the remaining ~24 take about 4 h the next night.
- **Projected finish: about 03:00 on 11-05**, if the workstation runs that night.

**First-wave rule.** It restarts against the new estimate. The worker's accumulator is per run, and its first-wave
check falls at the run's first `workers` chunks. Then come the 50% and 75% checkpoints of the share; 25% has passed.
Above 1.25 × the new estimate, the run stops again and writes a new STOP record.

**STOP record.** `chunks/STOP_workstation_F12conf.json` has moved to `stop_records_resolved/` under Will's approval
to resume. It is unchanged.

## Correction M7 (Will 2026-11-04, during M4 production; before any real read)
Will: "since we're sharing spot we need to relax our timing stuff especially when it costs us time", after spot's
F4member 6-17/60 stopped at its first wave (01:52; wall ratio 1.943). Spot's load average was ~70 on 56 cores, and our
pq-fill scope runs at CPUWeight=idle.

**The change.** On machines in `config.CPU_TIMED_MACHINES` (spot only), the worker's first-wave and checkpoint cost
check sums each chunk's CPU time (`timing["cpu_s"]`, the pool worker's process time) instead of its wall time. Every
other machine still uses wall time. The model, `max_ratio` 1.25, the checkpoints, the STOP mechanism and every
computed value are unchanged. Chunk contents do not depend on it: timing is a sidecar.

**Why CPU time, not a higher limit.** CPU time still catches a real cost overrun, while contention from other users
cannot trigger it. Spot's first-wave model is its own wall-time measurement, taken when spot was nearly idle (e.g.
291 s wall against 289 s CPU for one F4member chunk), so CPU time compares like with like. On the stopped run's 6
chunks, CPU time gives a ratio of **1.11** (1,687 s against 1,518 s), inside the limit. Shared cores still inflate
CPU time somewhat (~23% on one job), so a check by CPU time stays conservative.

**Diff guard.** `git diff 7c14a75 eb250a2 -- <CODE_FILES>`:
```
--- a/reread/h1/mech/config.py
+++ b/reread/h1/mech/config.py
@@ -112,6 +112,7 @@
 WORKER_GB = 4.5
+CPU_TIMED_MACHINES = ("spot",)                           # M7: cost checks on shared machines use CPU time
--- a/reread/h1/mech/jobs.py
+++ b/reread/h1/mech/jobs.py
@@ -402,7 +402,7 @@ def worker(...)
-                a[0] += timing["wall_s"]
+                a[0] += timing["cpu_s" if machine in CF.CPU_TIMED_MACHINES else "wall_s"]
```
- numstat: `1 0 config.py`, `1 1 jobs.py`. Those are the only `.py` changes since 7c14a75.
- Hashed files are clean.
- The blob sha equals the live sha, `2f11bdcef1888158561d206734622ef3beddf978197e47bbb4ec7a4a516682cf`.
- `kept_code_sha256` holds M4, M5, M6 and M7 for every block.
- The manifest sha changes from `f88a69e4…` to `5d49a456…`.

**STOP record.** `STOP_spot_F4member.json` moves, unchanged, to `stop_records_resolved/` on spot and on the
workstation (the sync had copied it) under this ruling. Spot's 6-17/60 F4member is requeued under M7 at 6 workers in
32 GB. The rule restarts with that run.

## Correction M8 (Will 2026-11-04, during M4 production; before any real read)
Moves F4member residues 12-17/60 from spot to char. Spot was running at ~33 chunks/h under load 60–93 at idle priority.
No code or manifest change: code sha `2f11bdce…` (M7), manifest `5d49a456…`.

**Drain.** DRAIN_spot was set at 10:36:55. Spot's in-flight chunks (5) finished and F4member exited 7 at
**10:46:56**: the handoff time. No 12-17 chunk was started after it. The DRAIN file drains a whole machine, not one
residue range, so spot stopped entirely and is relaunched on 6-11/60.

**Lists** (`reread/results/H1/mech/m8_handoff/M8_F4member_12-17_handoff.json`). After a manual pull of spot's chunks
into the workstation store (10:47:22) and a full verify (51,020 chunks), at 10:48:01:
- 12-17/60 holds 420 chunks.
- **186 completed:** 185 by spot, 1 by the workstation. Listed by job and r0.
- **234 missing:** listed, assigned to char.
- Spot keeps 6-11/60: 233 of 420 to do.

**Char.**
- Code: M5–M7 deployed (config.py, jobs.py) with the manifest; sha checked on char, and by its wrapper
  `runs/remote/char_f4member_m8.sh`.
- Store: seeded with the 186 completed chunks. Char's own worker logic over its own verified store (10,375 chunks)
  lists exactly the 234 missing chunks.
- Workers: 22 GB RAM, so 3 workers (3 × 4.5 + 1 = 14.5 GB, 7.5 GB headroom); 4 would leave 3 GB.
- Cost check: wall time against char's own first-wave per-chunk estimate, as on the workstation. Char is not in
  `CPU_TIMED_MACHINES`.
- Leak watch on.
- **Stability:** char is native Ubuntu, not Windows. `/var/run/reboot-required` is set by an installed kernel
  (7.0.0-42, since 11-03 06:36), but unattended-upgrades has no `Automatic-Reboot` set (default off) and no shutdown
  is scheduled. Char reboots only if someone reboots it, which would lose only in-flight chunks.

**Duplicates.** If any (job, r0) ends up computed on two machines, the two copies are cmp'd. Byte-identical: one is
kept and the other is archived, both recorded. Any mismatch stops F4member and is reported to Will. `verify()` raises on
a duplicate key, so none can pass unnoticed into a read.

**Tonight.** F12conf resumes on the workstation at 22:37. When it finishes, the workstation takes whatever F4member
chunks remain on spot and char, by the same drain-and-list step.

## Correction M9 (Will 2026-11-04, during M4 production; before any real read)
Splits the rest of F12conf between the workstation and char, starting now instead of at the nightly start.

**Nightly start disabled.** The session cron that would have relaunched F12conf on the workstation at 22:20
(`04a5bf8d`) was deleted at 14:2x on 11-04. Only the 08:28 morning drain remains; it does nothing without a running
workstation launcher.

**Cross-machine witness** (`reread/results/H1/mech/diag/witness_m9/`, `W_m9_cross.json`). Two missing chunks,
`F12.conf.G__s732592105_E0M0` and `F12.conf.R2__s732592105_E0M0`, both r0=375, were run with the production
`compute_chunk` (M7 code, sha 2f11bdce) on both machines.
- The workstation is Python 3.12.3, numpy 2.4.4. Its copies went into the production store.
- Char is Python 3.14.4, numpy 2.5.3. It ran twice into diag dirs outside its store: (a) with its own labels, and (b)
  with the workstation's machine and environment labels.
- Every chunk's meta records its machine and environment, so whole-file identity across machines is possible only
  with equal labels.
- Results:
  - (b) is **byte-identical, whole file (`cmp`)**, to the workstation's copy, for both chunks.
  - (a) has byte-identical `rows.npy` and `aux.npy`. Its meta differs only in `machine` and `environment`.
- **Kept:** the workstation's copies, in the store. Char's copies stay in diag and are never merged.
- Timing: the workstation took 10.1 / 6.9 s; char took 14.5 / 9.2 s (2 workers each, otherwise idle).

**Split** (`reread/results/H1/mech/m9_split/M9_F12conf_split.json`, listed 2026-11-04T14:48:29-0800 after a full
verify of 51,489 chunks). 1,279 chunks are missing, in two fixed sets with no overlap:
- **Workstation:** residues 0-43/60, **928 chunks** (23,200 replicates).
- **Char:** residues 44-59/60, **351 chunks** (8,775 replicates).

Char's store was seeded with the 929 completed chunks of 44-59. Each machine's worker, run over its own verified
store, lists exactly its set.

**Cost.**
- The workstation keeps 1.785 s per replicate (factor 1.0).
- Char gets its own baseline. Its F4-measured rate is the median per-job wall-per-replicate ratio char/workstation over
  the 314 F4 jobs both ran (r0 > 0): **0.896** (IQR 0.872–0.931). So its F12conf baseline is 1.785 × 0.896 = **1.60 s**.
- Char's factor changes, 1.3 → 0.896, in the manifest's `cost_model.machine_factor` and in its hashed source
  `config.MACHINE_FACTOR` (commit `decf553`). It affects only F1/F2 blocks on char, and F12conf is the only one with
  work left.
- The usual stop: above 1.25 × baseline at the first wave or the 25/50/75% checkpoints. Wall time, since char is not
  shared.

**Diff guard.** `git diff eb250a2 decf553 -- <CODE_FILES>`:
```
-MACHINE_FACTOR = {"workstation": 1.0, "char": 1.3, "spot": None}   # to its free cores; spot's factor (None) is measured
+MACHINE_FACTOR = {"workstation": 1.0, "char": 0.896, "spot": None}   # to its free cores; spot's factor (None) is measured
```
- numstat: `1 1 reread/h1/mech/config.py`. The only other `.py` changed since eb250a2 is `runs/mech_dupcheck.py`,
  which is not hashed and not imported.
- Hashed files are clean.
- The blob sha equals the live sha, `027543d417280e6e35085110cf6e5b8149458021b6263ae3e6eb5256a7ba7e63`.
- Kept for every block: M4, M5, M6, M7, M9.
- The manifest sha changes from `5d49a456…` to `0205d14c…`.

**Workers and leak watch.**
- Workstation: 6 workers (6 × 4.5 + 1 = 28 of 38 GB).
- Char: 3 workers (14.5 of 22 GB).
- The leak watch runs on both, now taking a chunk-dir prefix (`F12.conf`).

**Finish.** When both sets are done:
1. A final pull and a full verify.
2. `runs/mech_dupcheck.py`.
3. Confirmation that no chunk is missing in any block.
4. A report to Will before the gate assembly and the double read with cmp.

## Correction M10 (Will 2026-11-04, after M4 production; before any real read)
The cost checkpoints count only the current launch. No statistic, seed, replicate or read changes, and no chunk is
recomputed: production is complete, so M10 governs any future launch.

**The change** (`reread/h1/mech/jobs.py`, `worker`, commit `060bb59`). The 25%, 50% and 75% checkpoints are fractions
of the chunks left at launch, and count only chunks completed in this launch.

**Reason.** Before M10 the fraction was (chunks done before the launch + this launch's) / the share. The M9 shares were
74% (workstation) and 73% (char) done at launch. So each fired its 75% checkpoint after 48 and about 31 chunks, and
nothing checked the remaining 880 and 320. The overall M9 ratios were 0.747 and 0.872, so nothing was missed.

**Diff guard.** `git diff decf553 060bb59 -- <CODE_FILES>`:
```
-    cps = {b: sorted(q for q in CF.CHECKPOINTS if before[b] / max(share_n[b], 1) < q) for b in blocks}
+    cps = {b: list(CF.CHECKPOINTS) for b in blocks}   # M10: checkpoints are fractions of this launch's to-do
-                frac = (before[b] + a[2]) / max(share_n[b], 1)
+                frac = a[2] / max(share_n[b] - before[b], 1)
```
- Exactly these two lines, in `jobs.py`. Hashed files are clean.
- The live sha is `6fc7cd25a7bf05723622e4dc3a63ac5cd16627dd29286d0c123611a448ff8b43`, kept for every block alongside
  M4, M5, M6, M7 and M9.
- The manifest sha changes from `0205d14c…` to `64bb194e…`. The full verify under the M10 sha: 52,768 chunks, none
  missing.
- `tests/test_m10.py` resumes a 4-chunk remainder and requires checkpoints at 1, 2 and 3 chunks of the launch. It
  passes on M10 and fails on the pre-M10 code. Mech tests: 48 passed.

**Specarith's queue.** It does not share this logic. FN1-h2's checks are queue tasks placed after fixed parts of the
current launch's to-do, so they cannot bunch up at the start. A related weakness is reported to Will, not changed
here: its check ratio is cumulative over every completed segment, the earlier launch's included, so a relaunch's own
overrun is diluted.

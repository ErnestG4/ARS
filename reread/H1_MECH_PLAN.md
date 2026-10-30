# H1 mechanistic report: PLAN (2026-10-30). Committed as a plan; nothing computes until Will releases compute

Will 2026-10-30 (DECISIONS.md): "Mechanistic report: go, with detector thresholds committed and the D23 check passed
before computing. Locking at family level (D18); LATTICE/REJECT not evaluated. Plan but hold off for now as we're using
spot. Char is available."

This file is the design. When Will releases compute, the choices in §6 are filed and the plan is re-committed as
`reread/H1_MECH_RULE.md`, unchanged except for those choices. Then the code is written, and its known-answer tests
pass before any synthetic replicate runs. No real spike is read until every gate in §4 has passed.

## 0. Scope
- **It is descriptive.** No hypothesis is decided, so no count clause decides anything. Every cross-unit summary is a
  proportion with a Wilson 95% interval: per stratum, per session and per OSI tercile. A test (for example "features
  differ by OSI tercile") would need its own rule, written under the standing count-clause lesson.
- **Units.** The **221 A2-readable units**: ≥ N_min = 4,000 qualifying events, on A2's ≤ 48 session × stratum
  structures.
  - The 717 units below N_min and the VOID unit (s757216464_u951802070) are listed, not read. That is the power limit
    (Will 2026-10-30).
  - Locking on all 939 units is option §6.1.
- **Data.**
  - Unfolded features (F1, F2): A2's PSTH segments (per presentation, ≥ 30 events), read on the stratum's D16 bins
    [f_lo, 2] in cycles per mean spacing (f_lo 0.25–0.3).
  - Physical features (F3, F4): the unit's spike times over the drifting-grating epoch, plus the session's
    presentation table, read in physical mode with λ̂_LOO (D14, D19, D20).
- **Engine.** As sealed (`engine-v2-seal`), plus the read-only `psth_loo_rates` accessor (SEAL_AMENDMENTS.json).
  - New code lives in `reread/h1/mech/`, not in `engine/`.
  - The pinned environment and the double read are as in H1_RULE: two separate processes must be bit-identical, or the
    read is void.
- **Labels.** LATTICE/REJECT are not evaluated (Amendment 1). Families are named by members; fundamentals are
  UNVALIDATED (D20).

## 1. The four features
Each feature has a statistic, a null and threshold, constructed confounds, a power precondition and a witness.
- A gated threshold is the **q99.5 of 2,000 calibration replicates**.
- Validation uses **4,000 replicates** on disjoint seeds. It passes iff the exceedance rate is ≤ 1.5% with Wilson 99%
  upper ≤ 0.02 (the D22/D25 rule).

### F1. Broad low-f excess ("bursts")
- **Object.** The unit's segment-averaged ln S̄_b on the stratum's D16 bins (A2's object, before the distance).
- **Statistic.**
  - z_b = (ln S̄_b − m_b) / s_b, with m_b and s_b the Poisson null's per-bin mean and SD from the calibration set.
  - B = the mean of z_b over the **low band**: the stratum's lowest 6 bins, about [0.3, 0.6) cycles per mean spacing,
    about 2 resolution widths.
  - F1 fires iff B > c_B **and** z_b > 0 in ≥ 5 of the 6 bins. The second clause makes it broad, not one bin.
- **Null.** Per-segment Poisson on the stratum medoid's segment structure: A2's template construction, unchanged
  (`gates/nmin.seg_template('Poisson', …)`).
- **Name.** The feature is "broad low-f excess". "Bursts" is the reading only where the constructed confounds (§2) do
  not also fire.

### F2. Peaks ("oscillation")
- **Object.** Same as F1.
- **Statistic.**
  - p_b = min(z_b − z_{b−2W}, z_b − z_{b+2W}): the excess over both neighbours one segment-resolution ring away. W is
    the stratum's median-segment W = 6 / T_seg, about 0.17–0.27.
  - P = the max of p_b over the testable bins. F2 fires iff P > c_P, and it reports the bin.
- **Testable bins.** Those with both neighbours inside the band, about [f_lo + 2W, 2 − 2W] ≈ [0.65, 1.6] cycles per
  mean spacing. They are published per stratum. A peak outside them is **unreadable, not absent** (D18(4)).
- **Physical coverage, descriptive only.** f × the unit's in-presentation rate, warped by the unfold. At the median
  readable rate (11.3 Hz) the testable range is about 7–18 Hz. **Gamma (30–80 Hz) is outside the readable range for
  most units.** Each unit's covered Hz range is published.
- **Null.** As F1.

### F3. Protocol lines (named; display only, as in H1_RULE's mechanistic section)
- **Lines.**
  - The D20 timing lines of the session's drifting-grating table (timing only, `engine.protocol.timing_lines`), within
    f_max = 2 Hz.
  - Plus D17's k·f_base and m·TF in band.
  - f_base = 1 / (median start-to-start interval).
- **Per unit.**
  - The physical-mode contrast C(f) = ln S(f) − median of ln S over the controls, at every named line, under the
    λ̂_LOO Jarvis–Mitra subtraction (arm (ii)). Arm (i) is not permitted (D19).
  - This shows how much protocol structure λ̂_LOO leaves at each line.
- **Above 2 Hz.** The TF lines above 2 Hz (4, 8 and 15 Hz and their harmonics) are listed and marked "outside the gated
  band; λ̂_LOO cannot carry modulation above about half its grid rate (D21(a))". They are not read.
- **No threshold**, so no D23 check: it is a display.

### F4. Locking (family level, D18)
- **Read.** `contrast.contrast_profile(mode="physical", f_base, f_max=2, rate=λ̂_LOO, protocol_lines=F3's list)`, then
  `lock_readout(cp, c*_sched)`.
  - It publishes the families, the testable set and the unreadable fractions with their reasons. An unreadable
    fraction is never reported as a null.
  - The fundamental is UNVALIDATED.
- **Threshold.** The D22 design on each calibration structure (§3):
  - three families: Poisson and gamma(4) at the session's span and the structure's mean rate, and schedule-locked
    trains through λ̂_LOO on the session's **actual** table, with the structure medoid's per-condition rates;
  - q99.5, 2,000 calibration and 4,000 validation per family;
  - **one calibration set** (D22 used two; see §4).

## 2. Constructed confounds (reported, not gated; each must be able to fire)
A null excludes only its own confound, so each confound below is **built** and read through F1, F2 and F4 at their
thresholds. 500 replicates per arm per structure.
- **U, unfold residue (the A1 caveat as a null).**
  - Inhomogeneous Poisson with the medoid's per-condition mean rates and a within-presentation TF modulation of depth
    m ∈ {0.5, 1.0}, on the session's actual table.
  - Read through `psth_unfold` (k_p = 20) and segmented as in A2.
- **R, renewal regularity.** Gamma renewal of shape 2 and 4 per segment, with dead time 0.1. It gives a regularity
  peak near one cycle per mean spacing.
- **G, trial gain.** Poisson with a per-presentation gain drawn from a gamma distribution of CV 0.3.
- **Labelling.**
  - Where a confound arm's fire rate has Wilson 95% lower bound > 0.015 (above the nominal tail), that stratum's
    positives carry **"not separated from ⟨arm⟩"**.
  - An arm that fires nowhere is reported as such. That is informative only together with the power arm (§3), which
    shows the detector can fire.

## 3. Power preconditions (stated now; a non-firing unit is never read as an absence)
200 replicates per cell, per calibration structure. Reported: the detection rate per cell with Wilson intervals, and
the smallest planted size detected at ≥ 90% ("size₉₀").
- **F1.** Planted clustering into Poisson segments.
  - Each event, with probability ε, gains 2 children at Exp(mean 0.05 spacing) offsets. The segment counts are
    restored by uniform thinning, so the structure is unchanged.
  - ε ∈ {0.05, 0.1, 0.2, 0.4}.
- **F2.** A planted within-segment sinusoidal modulation at f_p ∈ {0.8, 1.1, 1.4} cycles per mean spacing (inside the
  testable bins), depth ∈ {0.1, 0.2, 0.4, 0.8}.
- **F4.** G4.family's planted locks on the structure's schedule-locked train.
  - Fractions {1/2, 1/3, 2/5}, κ = 4, ε ∈ {0.02, 0.05, 0.1, 0.2}.
  - Detection at family level: some family contains a member of {n·f0}.
- **Precondition.**
  - Where the largest planted size is detected < 90%, the feature reads **UNPOWERED** for that structure.
  - Elsewhere, a non-firing unit reads "not detected; size₉₀ = x here".
- **Witness.** The largest planted size of each feature must fire at ≥ 90% in at least one structure. If it does not,
  the detector is inert, and the feature reads INAPPLICABLE for the whole report.

## 4. D23 (simulated 2026-10-30, `gates/power.py`, 20,000 simulations, seed (20261028, 1))

| gate | structure | P(PASS \| exact) |
|---|---|---|
| F1 per structure | q99.5 of 2,000, 1 family, 1 set, 4,000 validation (k ≤ 57) | 0.99970 |
| F2 per structure | same | 0.99970 |
| F4 per structure | q99.5 of 2,000, max of 3 families, 1 set, 4,000 each | 1.00000 (exchangeable), **0.99970 (dominant)** |
| F4 per structure, D22's 2 sets | same, 2 sets | 0.99950 |
| all F1 + F2 gates (≤ 48 structures × 2) | product | 0.972 |
| all F4 gates (24 structures, §6.3) | product | 0.993 |
| **every gate in the report** | product | **0.965 ≥ 0.95: meets D23** |

- The smaller design, 1,000 / 2,000, gives 0.954 per structure, so 0.10 over 48 structures. It fails D23 and is not
  used.
- **A gate that fails** is filed "FAIL as sealed" for that structure. The feature reads VOID there, with attribution.
  Nothing is re-run without Will.

## 5. Order, seeds, compute
**Order.**
1. Timing measurement (§5 cost; synthetic, a committed script, about 30 min on char).
2. F3's named lists (timing only).
3. The F1/F2 calibration and validation gates.
4. The F4 calibration and validation gates.
5. The confound and power arms.
6. Then, and only if every gate has passed or been filed: the data read (double read), then the report.

**Seed bases (unused in the repo at 2026-10-30):**

| base | use |
|---|---|
| 20261060 | F1/F2 calibration |
| 20261061 | F1/F2 validation |
| 20261062 | F4 calibration |
| 20261063 | F4 validation |
| 20261064 | confound arms |
| 20261065 | power arms |

**Compute** (estimates; **the F4 read time is not measured** on Allen structures):

| block | replicates | CPU-h |
|---|---|---|
| F1/F2 null, ≤ 48 structures × 6,000 Poisson at 0.99 s (measured, A2) | 288,000 | 79 |
| confounds U, R, G, 500 × (2 + 2 + 1) arms × 48 | 120,000 | ~45 (U's psth_unfold step unmeasured) |
| F1 and F2 power | 4 × 200 × 48 + 12 × 200 × 48 | 43 |
| F4 null, 24 structures × 18,000 reads | 432,000 | 145–430 (0.6× to 1.8× the D22 run's ≈ 3.6 s per read) |
| F4 power, 24 × 2,400 reads | 57,600 | 20–60 |
| data reads, 221 units × 2 reads | — | < 2 |
| **total** | | **≈ 330–660** |

- On char alone (4 cores, factor 1.3), that is 110–210 h. Char plus the workstation (16 cores) is 25–50 h.
- **A lean variant** brings the total to about 220–550 CPU-h. It makes two changes:
  - the F1/F2 null reuses A2's existing Poisson replicates (§6.2), saving 79 CPU-h;
  - confounds run on 12 per-session structures, not 48, saving about 34 CPU-h.
- **Stage 1 fits char now:** steps 1–3 plus the F1/F2 confound and power arms, about 170 CPU-h, or about 55 h on char
  alone. F4 waits for spot or the workstation.

## 6. Choices for Will
1. **Units.** The 221 readable units only (recommended: the A2 set, consistent strata). Or F4 on all 939, with
   per-structure F4 power deciding UNPOWERED. That needs new structures for the 717, and roughly doubles F4's cost.
2. **F1/F2 null seeds.**
   - **Fresh seeds (recommended):** the detectors were designed after A2's data were seen.
   - Or A2's stored Poisson replicates: the same construction, seed base 20261049, committed before any real spike
     was read, and never used for these statistics. That saves 79 CPU-h.
3. **F4 calibration structures.**
   - **Per session × event-count half, 24 (recommended):** the null tail moves with trials (D21(c)).
   - Or per session (12) with a rate-equivalence validation at both halves' medoids: about the same cost, and weaker.
4. **Oscillation coverage.** F2 reads only about 0.65–1.6 cycles per mean spacing (about 7–18 Hz at the median rate).
   A physical-domain dense-grid S (to 100 Hz, λ̂_LOO subtraction) would cover gamma. It is not covered by any gate, so
   it could only be an uncalibrated display. Not proposed unless asked.
5. **Compute.** Stage 1 on char now, or everything once spot frees.

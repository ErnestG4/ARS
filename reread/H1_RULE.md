# H1 reading rule (COMMITTED 2026-10-29, after the ENGINE_V2_SPEC seal; tag engine-v2-seal, gates/SEAL.json)

**Claim** (ledger H1, `EPISTEMIC_STATE.md:106,112`). Per-unit OSI correlates with `ks_gue_med`.
- pvc-11: partial ρ = +0.720 (n = 210, controlling for mean rate).
- Allen awake mouse V1: meta-fixed ρ = +0.363 over 12 sessions, all 12 positive (`RESULTS.md:5989`).
- **Status:** re-scoped (brief amendment) to "orientation selectivity ↔ local spacing shape".
- **What the number is** (ledger trace): one KS distance of the global-mean-normalised, trial-stitched,
  stride-decimated ISI marginal to the GUE surmise. Band collapse means the q index carries nothing.

**Scope: Allen only** (Will 2026-10-20; `inputs/stimulus/pvc11/TIMING.md`).
- The pvc-11 files carry only EVENTS, CHANNELS, MAP and SNR, with no onset or blank timing, so H1 on pvc-11 is
  **unreadable under engine v2**.
- The +0.720 is not re-read. It stays as the ledger has it (flagged, re-scoped).

**What this rule may and may not read.**
- Allen spikes have been seen before as spacings, never as spectra.
- Nothing below is computed before this file is committed after the spec seal.
- Internal seal only (brief Task 3: the data are not new). The read is pinned to one environment and runs twice
  in separate processes; the two runs must be bit-identical, or the read is void.

## Data (fixed before reading)
- **Sessions:** the 12 candidate sessions of `allen_cache/phase24_candidate_sessions.csv`. The NWB sha256 values
  are already pinned in `inputs/stimulus/MANIFEST.json`.
- **Units:** the legacy per-session H1 unit set, `data/phase24_results/per_session_h1_ars.parquet` and
  `per_session_h1_functional.parquet` (sha256 recorded at open). No re-selection.
- **OSI and mean rate:** as banked in the functional parquet.
- **Stimulus:** the drifting-grating presentations (`inputs/stimulus/allen/<session>/drifting_gratings_presentations.csv`,
  each pinned). The window is each presentation's [start, stop], about 2.0 s.

## Arms (one change at a time; data constant)

| arm | spacings | unfold | statistic | the change from the previous arm is attributed to |
|---|---|---|---|---|
| A0 | legacy (`phase24/run_per_session_h1.py` at the pin) | legacy | legacy `ks_gue_med`, then `run_meta_analysis.py` meta-fixed ρ | — (reproduction) |
| A0b | within-presentation only (no stitch spacing), all of them (no stride) | global mean per unit | KS(spacings, GUE surmise) | data handling |
| A1 | within-presentation | PSTH leave-one-presentation-out per (orientation, TF) condition (§3.2) | KS(PSTH-unfolded spacings, GUE surmise) | unfolding |
| A2 | per-presentation segments | PSTH (as A1) | **d_GUE**: the v2 D16 distance to the GUE template on segment-averaged S (the scalar entering ρ); the D18 class label is reported, descriptive only | engine |

- **A0 is a gate.** Per-unit `ks_gue_med` must equal the banked parquet to 1e−12, and the meta-fixed ρ must
  equal +0.363 (to its printed precision). If not, stop and attribute.
  - **Known obstacle, stated now.** The pinned blob of `run_per_session_h1.py` fails loudly on its unexpanded
    `'$HOME/...'` paths (tier-B F17, `sweep/tierB/H6.jsonl`). So the banked parquets were produced by an earlier
    blob.
  - A0 runs the pin's functions with the data location passed explicitly. The path constant is the only
    substitution, and it is recorded.
  - This is valid only after checking that the H1 functions' bodies are AST-identical between the pin and the
    last pre-de-identification blob, as was done for the pulsar function. If they differ, A0 runs the earlier
    blob, and that is recorded.
- **A2 readability, stated before reading.**
  - A segment needs ≥ 30 events (§3.2), and a class label needs N_min = 4,000 qualifying events (D18); below
    that the unit reads UNDERPOWERED.
  - At Allen V1 rates, a 2 s presentation holds about 10–40 spikes. So many units are expected to read
    **UNDERPOWERED** in A2.
  - A0, A0b and A1 are also reported on A2's readable subset, so that selection is not confused with attribution.
  - If fewer than 5 units per session are readable in A2, A2 is reported as underpowered for that session, and
    the pooled A2 result is reported only over sessions with ≥ 5 readable units.
- **Locking readout.** Allen gratings have declared temporal frequencies and a presentation period, so a
  physical-mode locking read (D14/D17) is possible. It is **not** part of H1 and is not read here. A locking
  question would need its own rule. Any such rule uses the D20 protocol lines, never the constant-rate arm (D19),
  and names families, not fundamentals.

## Labels in H1 output (D30 fallback; Will 2026-10-28)
- No arm's verdict uses a class label: the verdict statistic is a scalar per arm (A0 ks_gue_med, A0b/A1 KS to the GUE
  surmise, A2 d_GUE).
- The D18 class label in A2 is descriptive only. If the D30 fallback is in force at the seal (G0.Fibonacci
  uncertified), any LATTICE label in H1 output is marked **uncertified (quasicrystal pure-point readout not
  certified)**.

## Statistic and decision (per arm)
- **Primary:** Spearman partial ρ(statistic, OSI | mean rate), per session, Fisher-z meta-fixed across sessions
  (the legacy aggregation).
  - The 95% CI is a bootstrap over units within session (B = 10,000, seed 20261023), combined across sessions.
  - Sessions are the unit of replication.
- **The re-scoped H1 holds in an arm iff** the meta-fixed ρ has the banked sign (+), its CI excludes 0, and the
  sign agrees in ≥ 9 of 12 sessions (≥ 9 of the sessions readable in A2, for A2).
- **Attribution:** the first arm in A0 → A0b → A1 → A2 where H1 stops holding names the cause.
- **Secondary** (the review's controls; reported, not deciding): the partial on mean rate, CV2 and
  across-condition rate variance.

## Mechanistic report (brief Task 3)
- Segment-averaged S(f) under the PSTH unfold for each OSI tercile, with its K(τ) view.
- Named features: broad low-f excess (bursts), peaks (oscillation), lines at the protocol frequencies (the TFs and
  the presentation rate, in physical mode, display only).

## Sealed with the rule (2026-10-29)
- **N_min = 4,000** qualifying events (`gates/results/Nmin/result.json`; D18; unchanged by the D28 A6 re-run).
- **Bootstrap:** B = 10,000 over units within session, seed 20261023, combined across sessions as above.
- **Pinned environment:** python 3.12.3, numpy 2.4.4, scipy 1.17.1, on the workstation (DESKTOP-VTRRUTO), the venv
  `/home/combust/fmexplorer/bin/python3`.
  - The double read runs twice, in separate processes, in this environment on this machine. The two runs must be
    bit-identical, or the read is void.
- **Engine:** as sealed in `gates/SEAL.json` (spec sha256 6102d3fb…; tag `engine-v2-seal`).
- **Labels:** the D30 fallback was not needed (G0.Fibonacci certified by D30), so no LATTICE label is marked
  uncertified. Labels stay descriptive only.
- **Order of computation:**
  - A0 first, as a gate. If A0 fails, stop and attribute before any other arm.
  - Then A0b, A1 and A2, on the sessions and units fixed above.

## Amendment 1 (2026-10-29, Will; labelled POST HOC: after the rule commit ddd0145, before A0b, A1 and A2 compute anything)
- **Labels.** At Allen segment lengths the segmented lattice detector is inert: a median segment span ≤ 36 leaves
  no comparison frequency ≥ 3·W_res from the integers.
  - Wherever it is inert, the A2 label's lattice component reads **NOT_EVALUATED** (D28: a silent detector is never
    reported for an uncomputed state).
  - **H1's verdict may not rest on LATTICE or REJECT templates at Allen segment lengths.** It does not: the verdict
    statistic is a scalar per arm, and A2's is d_GUE.
- **A1 scale.**
  - Before A1 reads, the PSTH unfold's ≈ 0.95 within-presentation spacing offset is characterised on synthetic
    Poisson and gamma trains (`reread/h1/characterise_a1_scale.py`; seeds base 20261050).
  - A1 runs **literal (primary)** and **A1r, renormalised to unit mean per unit (a declared diagnostic)**.
  - Attribution: if the literal A0b → A1 step blames unfolding and the renormalised step does not, the attribution
    reads **"unfolding: scale normalisation"**.
- **Units (post-hoc change to the committed text "fewer than 5 units per session … ≥ 5 readable units").**
  - The legacy **≥ 20 units per session governs the v1/v2 comparison** (data held fixed).
  - **≥ 5 readable units** is a **descriptive sensitivity arm**, reported and not deciding.
  - N_min = 4,000 in both.
- **A2 calibration**, per readable unit and per template:
  - **2,000 calibration and 4,000 validation replicates**, seed base **20261049** (disjoint from every earlier base);
  - validation: each template's acceptance on its 4,000 replicates must be ≥ 0.98 with Wilson 99% lower ≥ 0.975, or
    the unit's A2 read is VOID;
  - the D23 pass probability, `power.p_acceptance_gate(2000, 0.99, 4000, 0.98, 0.975)³`, must be ≥ 0.95, checked
    before A2 computes.
  - **Cost flagged for Will:** at about 0.7 s per segmented template replicate (build estimate; to be measured),
    18,000 replicates per unit is about 3.5 CPU-hours per readable unit. Over all readable units that is beyond this
    night's compute, so **A2 does not run until Will confirms the cost or a shared-calibration design**.
- **Protocol-line accessor.** A read-only accessor for the PSTH unfold's leave-one-out rate (a post-seal engine
  amendment, recorded with its exact diff). Its test: every existing engine output is byte-identical with and
  without it.
- **If A0 fails:** stop and write the attribution record, as planned.

## Amendment 2 (2026-10-29, Will): A2 calibration design — committed before A2 computes; A2 does not run yet
- **Measured cost** (`reread/h1/a2_cost.py`; an Allen-like structure of 600 segments × about 35 events, 21,501
  events, single thread):
  - per template replicate: Poisson 1.03 s, GOE 7.38 s, GUE 7.36 s (the β-Hermite eigensolve at N ≈ 27,000);
  - so (2,000 + 4,000) × 3 templates is **26.3 CPU-h per readable unit**.
- **Per-unit design:** the total is 26.3 × the number of N_min-qualified units. That exceeds 500 CPU-h above 19 units,
  and Allen's qualified count is far above that, so **the shared design applies (Will's rule).**
- **Shared design (strata committed now):**
  - One calibration per **session × stratum**.
  - Strata are the **event-count quartiles** (qualifying events, over the session's N_min-qualified units) ×
    **modulation-depth halves**. Modulation depth is the unit's across-condition firing-rate CV, the SD over the
    mean of its per-(orientation, TF) mean rates, split at the session median.
  - That is 8 strata per session.
  - Each stratum's calibration trains use the segment structure of the stratum's **medoid unit** (median qualifying
    events) on the session's **actual stimulus order** (D22). Sizes: 2,000 + 4,000 per template, seed base 20261049.
  - **Validation subset:** max(2, ⌈0.1 n_s⌉) units per session, drawn from the sorted qualified unit ids with seed
    base 20261051. Each gets a full per-unit calibration.
    - The shared radius must agree with each subset unit's own within 2 × that unit's calibration SE (bootstrap
      over its 2,000 calibration distances, B = 1,000).
    - If more than 10% of the subset fails, the failing strata are split once (event-count halves). Strata that
      still fail go to per-unit calibration.
  - **D23:** the validation rule's P(PASS | exact) is 0.9842 ≥ 0.95 for one stratum's three templates. This is
    re-checked for the number of strata before running.
- **Projected cost of the shared design:** 96 calibrations × 26.3 ≈ **2,525 CPU-h**, plus the validation subset's
  per-unit calibrations (≥ 24 units × 26.3 ≈ 630 CPU-h). Total **≈ 3,150 CPU-h, beyond the available compute.**
- **A2 does not read until Will chooses.** Proposal, not adopted: a per-segment template construction. The
  segment-averaged S uses only within-segment statistics, so each segment's template could be the central bulk of
  its own small β-Hermite matrix (N ≈ 200, about 1 ms per segment) instead of consecutive slices of one
  N ≈ 27,000 spectrum. That is about 10× faster per replicate. It would need a known-answer equivalence check (binned S
  of both constructions within their SE) committed before use.

## Amendment 3 (2026-10-29, Will): the A2 budget design — committed before A2 runs; A2 waits on the D23 result below
- **Strata (committed now):** per session, **event-count halves × modulation-depth halves**, so 4 strata. The
  halves split at the session median of qualifying events and at the median modulation depth (the unit's
  across-condition rate CV, as Amendment 2) among the session's N_min-qualified units.
  - Each stratum is calibrated once, on its medoid unit's segment structure in the session's actual stimulus order
    (D22).
  - Per-segment templates (equivalence PASS, 99c54e6); 2,000 + 4,000 per template, seed base 20261049.
- **Validation subset:** max(2, ⌈0.1 n_s⌉) qualified units per session, drawn from the sorted unit ids with seed base
  20261051, each with a full per-unit calibration.
  - Will's agreement rule: the shared c\* within 2 × the subset unit's calibration SE.
  - More than 10% failing → split those strata once (event-count halves again). Still failing → per-unit calibration
    for those strata.
- **Cost model:** the per-replicate times measured at an Allen-like structure (Poisson 0.99 s; GOE/GUE per-segment
  1.33 s; workstation, single thread) give 6.08 CPU-h per calibration.
  - 48 strata × 6.08 = 292 CPU-h, plus about 52 subset units × 6.08 = 316 CPU-h, so **≈ 608 CPU-h**.
  - Spot runs at 2.2× per process at 48 processes; char at about 1.3× (to be measured in the first wave).
- **First-wave rule (round 84, as in the specarith cost model):** if the first wave's mean task time exceeds the
  model by more than 25%, stop and report before the second wave. The estimate is within 2× of the cap, so the
  running ratio is also checked at 25%, 50% and 75% (stop at 1.25×).
- **Environments:** calibration chunks are computed once, across the workstation, char and spot, with each chunk's
  environment recorded. A2's read then runs twice on the workstation in the pinned environment, from those
  calibration files, and must be bit-identical. Recomputing the calibration per read would double the budget. This
  reading of the rule's double read is flagged for Will.
- **D23 check (simulated before running; ≥ 0.95 required): FAILS for the agreement rule as written.**
  - Both the shared c\* and the unit's own c\* are q99 estimates from 2,000 replicates with similar SE. Under exact
    equivalence their difference has SD ≈ √2 × SE.
  - So "within 2 × the unit's SE" false-fails **17.2% per template** (simulated; the normal approximation gives
    15.7%) and **43% per unit** (3 templates).
  - **P(≤ 10% of the 52 subset units fail | exact) ≈ 0.000.** Nearly every stratum would split and then go to
    per-unit calibration.
- **A compliant variant, proposed and not adopted:** agree within **3 × the SE of the difference**,
  √(SE_unit² + SE_shared²), per template. That false-fails 0.75% per template and 2.2% per unit, so
  **P(≤ 10% fail | exact) ≈ 0.999**.
- **A2 does not run until Will rules on the agreement criterion.**

## Amendment 4 (2026-10-30, Will): A2 agreement criterion, its power check, and the f_lo rules — committed before A2 reads
- **Agreement:** |c\*_shared − c\*_unit| ≤ **3 × √(SE_unit² + SE_shared²)** per template (bootstrap SEs, B = 1,000 over
  each calibration's 2,000 distances).
  - P(design passes | exactly equivalent) ≈ 0.999 (D23).
  - The earlier "2 × the unit's SE" rule had P ≈ 0 when exactly right: a D23 failure in the design brief.
- **Power (committed before A2 reads):** in each validation-subset unit, plant known threshold shifts. Each subset
  unit's own calibration distances are scaled so its c\* moves by δ · c\*, with δ on a committed grid of 0.5%, 1%, 2%,
  3%, 5%, 7.5% and 10%. Apply the agreement criterion, with 200 bootstrap re-draws per δ.
  - Reported: the smallest δ detected at ≥ 90% (per template, median over the subset). This runs after the
    calibration chunks exist and before any A2 read.
- **f_lo:**
  - **Gated (calibrated) readouts** use the **stratum maximum** of its units' floors.
  - **Descriptive per-unit spectra** go down to each unit's own floor and are labelled **"uncalibrated below the
    stratum f_lo"**.
  - The **band lost per unit** is reported as stratum f_lo / unit f_lo.
  - **If more than a quarter of the units lose more than a factor of 2** (ratio > 2), the strata containing those
    units are **split by floor once** (at the stratum median of unit floors), before the manifest is built and
    before reading.
- **Compute (Will):** the workstation (12) and char (4) carry it. Spot starts extremely low (it is in heavy use by
  others) and is scaled up only after its other load has eased and a 5-minute re-check confirms it.

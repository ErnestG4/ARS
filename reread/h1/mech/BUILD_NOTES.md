# reread/h1/mech: build notes (code only; no real spike was read, no calibration or production replicate was run)

This directory builds what `reread/H1_MECH_RULE.md` (committed 123395d) specifies. The rule is binding. Where it was
ambiguous or infeasible, the most literal reading is implemented and listed below. **Open questions** (Q) are items
that would change a number, a construction or a label the rule fixes; they are not resolved here. **Interpretations**
(I) are readings that change no gated number.

## What was and was not opened
- **Opened:**
  - the 12 drifting-grating presentation tables (timing only);
  - A2's `structures.json`, `JOBS.json` and `assembled/calibrations_final.json` (derived structures);
  - the data loader's code;
  - the NWB files' HDF5 *schema*: dataset names, shapes and dtypes. Also the `intervals/invalid_times` start/stop
    times, which are timing metadata, not spikes.
- **Not opened:** no spike time, spike count or unit value. `structures.py --prepare-rates` and `read.py --mode real`
  read real spikes. Both are written and neither was run.
- **Compute spent:** about 5 CPU-minutes, on the workstation only: tests, smoke checks and a tiny stand-in pipeline.
  No ssh.
- **Commits:** nothing was committed. Nothing under `engine/`, `gates/`, the rules, `DECISIONS.md`, the ledger or any
  committed result was modified.

## Modules
| file | what it does |
|---|---|
| `config.py` | The rule's numbers, each quoted with its section: N 2,000 / 4,000 / 500 / 200 / 4,000; q99.5; 1.5% and Wilson 99% ≤ 0.02 (k ≤ 57); seed bases 20261060–66; the cost model; machine factors |
| `tables.py` | A session table opened two ways: `pres` (A2's pandas path) and `sc` (the D22 csv path). Also the gaps, F3's named lines (`negatives.named_lines_d20`, f_max 2) and the TF lines above 2 Hz |
| `gen.py` | The generators: the Poisson null (`nmin.seg_template`); F1 clustering + thinning; F2 sinusoid + thinning; R per segment; the table train (U / G / schedule-locked); D22's span Poisson and gamma; G4's planting (`negatives.plant`) |
| `stats.py` | F1 (z, B, the 5/6 clause), F2 (j, p_b, testable bins, argmax, f_p choice), the gate row, the q99.5 threshold, Wilson intervals, size₉₀. F4: `profile_loo` is g2_lock_d22's arm (ii), `profile_const` is its stationary families. Also `f4_row`, F3 contrasts and the F5 spectrum |
| `structures.py` | The 48 F1/F2 strata, the 24 F4 groups, the 26 members, the 221 read units and the VOID check. `--prepare-rates` (REAL, not run). `build_standin` (the dry-run's synthetic units) |
| `blocks.py` | One replicate of one job (pure). The seed words are [base, crc32(tag), session, idx, r] |
| `jobs.py` | The manifest; the deterministic `.npz` chunks; the worker (block, job range, workers, machine, share; first-wave rule); verify (seed words, structure and code sha256, duplicates, gaps); status |
| `assemble.py` | Thresholds, the F1/F2 and F4 gates, the member check, the confounds, power and `ASSEMBLED.json` |
| `read.py` | One data read (real or stand-in), clock-free. The gate check fails closed |
| `doubleread.py` | Two `read.py` processes, then `cmp` of every output file. The timing sidecars sit outside the compared trees |
| `firstwave.py` | One chunk of each block, timed, plus the projection, the 1.25× rule and the F4 / 654 CPU-h check. F5 is timed on 10 synthetic units, which gives `F5_decision.json` |
| `dryrun.py` | §9.F step 0's inputs: 4 stand-ins on session 754312389's real table → 2 strata, 2 groups, 2 members. 20 replicates per job, tag prefix `H1.MECH.DRYRUN.` |
| `../../runs/run_mech_local.sh` | Workstation launcher (12 workers, nice 10). Modes: `dryrun`, `firstwave`, `block B [A:B]`, `verify`, `status`, `assemble`, `read` |
| `../../runs/remote/mech_worker.sh` | Char launcher (4 workers; `~/tmp/claude/ARSv2`, `~/tmp/claude/venv/bin/python`). Modes: `firstwave`, `block`. Written, not run |

**Blocks** (the cost model's rows): F12null (cal + val), F12member, F12conf, F12power, F4null, F4member, F4conf,
F4power.
- The manifest's replicate counts equal the rule's cost model: 288,000 / 104,000 / 120,000 / 153,600 / 432,000 /
  104,000 / 60,000 / 57,600.
- That is checked with synthetic rates standing in for the rates file.

## The whole-epoch spike question (answered from code and schema only)
**Yes: the cached data hold every spike of the session, between presentations included.**
- `reread/h1/data.load_spikes` returns `np.asarray(units['spike_times'][row])`, the unit's whole ragged-array train.
  `presentation_trials` only windows it afterwards, to [start, stop).
- In the NWB schema (session 754312389), `units/spike_times` is (77,014,768,) float64 and `spike_times_index` is
  (1,891,).
  - That is about 40,000 spikes per unit, i.e. whole-session trains, not presentation-clipped ones.
- So F3, F4 and F5 can read the drifting-grating epoch [first start, last stop] as the rule says.
- Two facts about that epoch go to Will (Q10, Q11).

## Open questions (each would change a number, a construction or a label; not resolved)
- **Q1. The F4 families and the U/G arms need rates that only real spikes give, and §0 forbids reading real spikes
  before the gates.**
  - What they need:
    - the medoid's blank rate (U, G, schedule-locked);
    - its between-presentation rate (schedule-locked, U and G on the whole epoch);
    - its mean rate over the drifting-grating span (D22's Poisson and gamma(4) families);
    - and, for the F4 member check, the same for each member.
  - `structures.json` holds only the (orientation, TF) rates, and its counts are of qualifying presentations only.
  - Built: `structures.py --prepare-rates --ruling "<text>"`.
    - It reads the 222 qualified units' trains for counts only: through `unit_summary`, the same function as A2's
      `strata.unit_structure` plus the three rates.
    - It checks the recomputed counts and condition rates against `structures.json`, and records the ruling.
    - It refuses without a ruling. It was **not run**.
  - Until a rates file exists, `jobs.py --build` omits the 722 jobs that need rates (F12 U/G and every F4 job) and
    lists them.
  - Precedent: A2's `structures.json` was itself computed from real spikes (`a2_jobs.py --prepare`) before A2's gates.
  - Will's options:
    - (a) permit the counts-only prepare (A2's precedent);
    - (b) substitute declared synthetic values, which changes the rule's construction;
    - (c) something else.
- **Q2. What a validation row counts as exceeding.**
  - F1: the gate counts **B > c_B**, i.e. exceedance of the threshold, without the ≥ 5/6 clause. F2 counts
    P > c_P, which is its whole fire rule. The member check counts the same way.
  - The full F1 fire rate (both clauses) is reported beside the gate.
  - Alternative: gate on the fire rule. That gives fewer exceedances, so it is easier to pass.
- **Q3. UNPOWERED where the largest size has several cells** (F2: 3 f_p; F4: 3 fractions).
  - Implemented: UNPOWERED iff **any** cell at the largest size is detected < 90%. size₉₀ is per cell.
  - The witness passes iff at least one structure is powered in every largest-size cell.
  - Alternatives: UNPOWERED per cell; or pooled over cells.
- **Q4. f_p is a tie in every stratum.**
  - The D16 bins are 0.05-aligned, so every bin centre is k·0.05 + 0.025. Each target 0.8, 1.1 and 1.4 is therefore
    exactly equidistant from two centres (0.775 and 0.825; 1.075 and 1.125; 1.375 and 1.425).
  - Implemented: the **lower** centre, by exact decimal comparison.
  - This decides the planted frequencies 0.775, 1.075 and 1.375 for all 48 strata.
- **Q5. What counts as F2 detection in the power arms.**
  - Implemented: F2 fires (P > c_P) at any testable bin.
  - "argmax within 1 bin of f_p" is reported descriptively.
  - Alternative: require the argmax at f_p.
- **Q6. How the F4 confounds are read.**
  - R (whole-train gamma 2 and 4) is read through λ̂_LOO: the F4 "Read" of §1, which is also how the data are read.
    - If it were read at a constant rate like D22's gamma(4) family, R4 would be the null family itself and could
      not fire above nominal.
  - Also, by construction, F4's U at m = 0.5 *is* the schedule-locked null family (on fresh seeds). It can fire only
    at about the nominal rate.
  - U and G on F4 use the medoid's blank and between rates unmodulated, as the schedule-locked family does. The rule
    states only the per-condition rates and the TF modulation.
- **Q7. G's gain** multiplies every presentation's rate, blanks included, and not the gaps. Alternative: non-blank
  presentations only.
- **Q8. The F4 member check "with its own per-condition rates"** uses the member's own blank, between-presentation
  and (orientation, TF) rates. Alternative: its own (orientation, TF) rates with the group medoid's blank and between
  rates.
- **Q9. Label precedence.** UNPOWERED overrides a firing unit: "the feature reads UNPOWERED for that structure". The
  statistic stays in the record. Alternative: a firing unit reads "fires" even in an unpowered structure.
- **Q10. `invalid_times` overlap the drifting-grating epoch in two sessions.**
  - 732592105 (probeE): one interval, 4148.4–4214.9 s.
  - 797828357 (probeE): three intervals, 3391.2–3447.5 s, 3579.5–3609.9 s and 4051.4–4105.8 s.
  - None of the other ten sessions has an interval overlapping the epoch.
  - A2 ignored `invalid_times`, and this build does the same.
- **Q11. The epoch's two inter-block gaps hold other stimuli.**
  - The drifting-grating table has stimulus blocks 2, 5 and 7. [first start, last stop] is about 3,812 s, of which
    1,261 s are in presentations.
  - The two ~992 s gaps contain the session's other stimuli, not a baseline.
  - λ̂_LOO (and the schedule-locked family) treat all non-presentation time as one constant rate. So the data's F3, F4
    and F5 read whatever the unit does during the other stimuli against a constant rate. The gates model it as
    constant.
  - This follows the rule's definition and D22. Whether the gaps should be excluded is Will's call.
- **Q12. Reading names for F2 and F4.**
  - F2's positives carry the reading "oscillation" only where no confound arm is flagged, by analogy with F1's
    "bursts" sentence. The rule gives "oscillation" only in the heading.
  - F4 gets no reading name.

## Interpretations (no gated number changes)
- **I1. Seed words.**
  - The 4th word is the stratum index 2E + M (E0M0 = 0 … E1M1 = 3) for F1/F2 jobs, and the group index E for F4 jobs.
  - A split stratum label (`E0M0.f0`) is refused; A2 has none (rounds = [1], 48 strata).
  - A member job uses its own stratum or group index, with `.u<unit>` appended to the tag. The tag's crc32 then
    separates members of one stratum.
  - Tags are `H1.MECH.<cell>`, e.g. `H1.MECH.F4.power.1-3.e0.05`.
  - The dry run uses the prefix `H1.MECH.DRYRUN.`, so no dry-run seed word equals a production one.
- **I2. The VOID unit and the 26 members.**
  - The VOID unit s757216464_u951802070 is the only invalid A2 calibration; `check_void` fails closed otherwise.
  - It is in the validation subset (27 units) but is not a medoid. The member check therefore has 26 units, as the
    rule says.
  - It stays a member of A2's stratum 757216464 E1M0 for F1/F2, whose medoid is 951801604. It is not a member of any
    F4 group, and it is not read.
- **I3. Two parsers for one table.**
  - pandas' default parser (A2's `load_presentations`) and the csv module (`negatives.schedule`, D22's path) differ
    by ≤ 1 ulp in 85 of 630 start times (754312389). With `float_precision='round_trip'` pandas matches csv exactly.
  - F1, F2 and F5 use A2's path, so their objects are A2's exactly. F3 and F4 use D22's, so the read is
    byte-identical to `g2_lock_d22`'s arm (ii).
  - `tables.load_table` checks that both read the same sha256-pinned file.
- **I4. `j = round(2W / 0.05)`** is rounded half up.
  - No stratum sits on a half: 240 / T_seg ranges over 3.87–7.06, so j ∈ {4, 5, 6, 7}.
  - Testable bins: 20–30 per stratum.
- **I5. The F2 planted construction.**
  - Batches of a rate-(1 + d) Poisson on [0, c) are each thinned by (1 + d cos 2π f_p x) / (1 + d). Batches are
    superposed until ≥ c points are kept, then uniformly thinned to c.
  - That gives c iid points from the normalised intensity, with mean spacing 1.
- **I6. F1 children** can fall beyond the segment's last parent. Thinning keeps them, so the span grows slightly.
- **I7. F1/F2 renewal R** is `negatives.gamma_renewal(c, shape, d=0.1)` at unit mean spacing. The convention is the
  Poisson template's.
- **I8. F3 controls.**
  - The engine's `farey.controls` on the read's own Farey set, exactly as `contrast_profile` builds them. Other named
    lines are not excluded.
  - Lines with < M_MIN controls are listed as untestable, and lines below 5/T as out of range. D17's declared lines
    are flagged.
- **I9. F3's list of TF lines above 2 Hz** runs to 100 Hz (F5's range). These lines are not read.
- **I10. F5 at 1–100 Hz under λ̂_LOO is refused by the engine on the accessor's own grid.**
  - `structure_factor_rate` requires ≥ 8 grid points per period. `psth_loo_rates`' grid step is bandwidth / 20,
    about 7 ms at Allen rates, which supports only about 18 Hz.
  - So λ̂ is **linearly interpolated** from its own grid onto a grid with 8.5 points per period at 100 Hz. That is the
    same function, finer quadrature. Display only.
  - Segments are the presentations with ≥ 30 events (psth_loo_rates' n_seg_min), per condition, on the record
    [0, duration].
- **I11. F2 physical coverage** = the testable bin centres × the in-presentation mean rate (all in-window events / all
  presentation time). It is labelled "warped by the unfold".
- **I12. Label precedence:** INAPPLICABLE (report-level witness) > VOID (gate FAIL as sealed; member check) >
  unreadable (F2, no testable bin) > UNPOWERED (Q9) > fires / not detected.
- **I13. Summaries.**
  - Proportions are "fires" among the units labelled fires or not detected, with Wilson 95%.
  - They are reported per stratum (per group for F4), per session, and per OSI tercile.
  - The terciles pool the 221 read units' banked OSI (q1/3 and q2/3; ties go to the lower tercile).
  - The stand-ins carry a synthetic OSI only so that the code path runs.
- **I14. A threshold over values that include −inf.**
  - Values are −inf where nothing is testable: `max_Ch` None, as D22 stores it.
  - numpy's interpolation would return NaN there, so the upper order statistic is used instead.
  - Finite inputs always get numpy's q99.5, so the thresholds are the same as `g2_lock_d22`'s.
  - A NaN (refused) calibration value raises.
  - Non-finite values are stored in JSON as strings ("-inf") and parsed back by the read.
- **I15. What the real read requires (fail closed).**
  - `ASSEMBLED.json`, complete, belonging to this manifest.
  - All six assembled files, unchanged since assembly. That includes `confounds.json` and `power.json`: they are not
    gates, but the labels need them.
  - A filed outcome for every stratum, group and member.
  - The first wave's `F5_decision.json`.
  - A preflight: `run_h1.preflight`, plus the mech rule tracked and clean, with 123395d an ancestor of HEAD.
- **I16. What the double read compares.**
  - The compared outputs are the trees `read1/` and `read2/`: per-unit JSON and `summary.json`. Their writers
    (read, assemble, stats, gen, blocks, tables, structures, config) use no clock; an AST test enforces this.
  - The summary records the preflight environment, as A2's did. That includes the machine name, which is constant
    within one double read on one machine.
  - **Chunks are not double-read outputs.** Their meta holds no timing: wall/CPU seconds go to
    `<chunk>.timing.json`. They are written with fixed zip timestamps, so the same seed words give the same bytes
    (tested).
  - The first-wave numbers live in `firstwave/<machine>.timing.json`. `F5_decision.json` carries only run/skip and a
    reason without numbers, because the read records it.
- **I17. First wave.**
  - "One chunk of each block" = the first chunk of the block's first job, sorted by id. For F12conf and F4conf that
    job is the G arm, which runs the same table-train path as U.
  - The worker's later checkpoints use the first-wave measurement as the F4 model, when the record exists.
  - F4's projection is workstation-equivalent (measured / machine factor × the four F4 rows' replicates) against
    1.25 × 654 CPU-h. That equals the 4.5 s/replicate line.
  - The F5 units are Poisson trains on a real table, at 10 A2 medoids' (orientation, TF) rates. The blank rate is the
    mean of those rates; the between-presentation rate is half of it.
- **I18. F4 power detection** is literal: m_f0 > c*, i.e. some family holds a member of {n·f0}.
  - G4's convention (a cell is UNREADABLE when f0 is untestable in more than half its replicates) is not applied.
    The f0-testable fraction is reported per cell.
- **I19. Refusals in the U/G arms.** A replicate with no qualifying segment, or an EngineRefusal, is counted
  (`n_refused`) and left out of that arm's denominator. The null blocks raise instead: a refused calibration or
  validation replicate stops the assembly.
- **I20. The stand-ins** (dry run): on session 754312389, rates of base · (1 + a cos 2(θ − pref)) with
  (base, a) = (14, 0.10), (15, 0.15), (24, 0.50), (26, 0.60); blank = base; gaps = base / 2. They form 2 strata
  (E0M0, E1M1) and 2 groups. The subset draw is A2's own (`strata.subsets`).

## Tests (`reread/h1/mech/tests/`, 36 tests, all pass; about 40 s on the workstation)
- **Generators** (`test_gen.py`):
  - the Poisson null equals `nmin.seg_template` byte for byte, with exact counts;
  - thinning restores counts exactly;
  - clustering raises the low-band S (> 1.3× Poisson);
  - the sinusoid peaks at f_p (> 3× the median S);
  - gamma renewal S(f→0) is within 30% of (1 − d)²/k, and decreases with the shape;
  - the schedule-locked train matches its rate integral per presentation, per gap and per condition within 4 SE, and
    its in-presentation phase has E cos = m/2;
  - the gains have mean 1 and CV 0.3;
  - the span families and the planting behave.
- **Statistics** (`test_stats.py`):
  - F1/F2 on hand-built z, including both F1 clauses, fewer than 6 bins → unreadable, and an empty testable range →
    (None, None), never absent;
  - j rounding; the f_p tie rule; k ≤ 57; numpy's q99.5 and the −inf case; size₉₀;
  - the **F4 read is byte-identical to `g2_lock_d22`'s arm (ii)** on one synthetic train on session 754312389's full
    table (repr of the whole profile, with 24 testable fractions), and the test asserts the source line in
    `g2_lock_d22.task`;
  - lock_readout's passthrough: fundamental UNVALIDATED; m_lock and m_f0 consistent with the families.
- **Witnesses** (`test_witness.py`):
  - a 200-replicate calibration: planted clustering (eps 0.4) fires F1 ≥ 90% and a planted sinusoid (d 0.8) fires F2
    ≥ 90% at f_p, while Poisson fires ≤ 10%;
  - the red path: `assemble` on verify-passing chunks reports PASS for exact-instrument validation rows and **FAIL**
    for a validation set whose low band is shifted by 0.25 in ln S.
- **Pipeline** (`test_pipeline.py`):
  - the stand-ins give 2 strata and 2 groups;
  - the same seed words give byte-identical chunks (recomputed in-process = the worker's file);
  - verify refuses a duplicate or a changed seed word, and reports a gap;
  - **the dry-run double read is `cmp`-identical** (5 files), with no timing key in the compared tree;
  - the AST clock test over the eight writers;
  - **the real read refuses without gate files**: no spike source is touched and no output is written. It also
    refuses changed, incomplete or foreign gate files, and a missing F5 decision.

## Measured per-replicate times (smoke checks)
Workstation DESKTOP-VTRRUTO (Ryzen 9 5900X), one process, process CPU seconds. The rates were synthetic: real
(orientation, TF) rates from `structures.json`, with a synthetic blank / between / span rate.

| replicate | s | rule's model |
|---|---|---|
| F12 Poisson null, 444-segment medoid (s732592105_E1M0) | 0.82 | 0.99 |
| F12 Poisson null / R2 / F1 power / F2 power, 128–140 segments | 0.22–0.25 | 0.99 |
| F12 U1 / G (table train → psth_unfold), 140 segments | 0.46 / 0.45 | 1.35 |
| F4 Poisson / gamma(4), constant-rate read, ~20,000 events | 0.45 / 0.60 | 3.6 |
| F4 schedule-locked / U1 / R4 / G / planted, λ̂_LOO read, 20–23 k events | 2.4–2.6 | 3.6 |
| F3 named lines, per session and process (cached) | 1.2 | — |
| F5, one synthetic unit on a full table (150 segments) | 3.05 | — |

- F4 cost grows with a unit's spike count. A real high-rate medoid will cost more than these 20 k-event trains, so
  the first wave's measurement decides.
- F5 at about 3–10 s per unit projects to about 0.2–0.6 CPU-h for 221 units, well under the 5 CPU-h gate.
- The rule's §5-step-0 dry run on the full table (20 replicates per job, 2 strata, 2 groups; stand-ins at 14–26 Hz,
  about 50 k epoch events) should take on the order of 1.5–2 CPU-h, about 10 min on 12 workers. Not run.

## Things in the rule believed wrong or infeasible
1. **Q1:** the sequence "no real spike before the gates" cannot hold as written. The F4 families need the medoid's
   blank, between-presentation and span rates, which only the spikes give.
2. **Q4:** f_p as "the testable bin centre nearest 0.8, 1.1, 1.4" is a tie in every stratum.
3. **I10:** F5 at 1–100 Hz is refused by the sealed `structure_factor_rate` on λ̂_LOO's own grid above about 18 Hz.
   It needs a resampling, which is implemented and declared.
4. **Q6:** two F4 confound arms are inert by construction if read literally. F4's U at m = 0.5 is the schedule-locked
   null family itself. R at shape 4, if read at a constant rate like D22's family, would be the gamma(4) null itself.
5. **Q11:** the "drifting-grating epoch" contains about 2,000 s of other stimuli between its three blocks, all read
   against one constant rate.

## Correction M4 (2026-10-31; H1_MECH_RULE "Correction M4")
- **New modules.** `gaps.py` (the gap model, timing only) and `witness_m4.py` (the synthetic witness and the F1/F2
  recompute W0).
- **New functions.** `stats.lam_loo_grid_m4`, `stats.m4_read_inputs` (models m2, m4, m4b), `gen.table_train_m4`,
  `gen.f4_table_train`, and `structures.prepare_gap_rates` (real data, counts only).
- **F4 paths.** Every F4 path refuses a rates dict without `gap_rates`. The F1/F2 paths are untouched: they keep
  `gen.table_train` and their job dicts are unchanged, so their structure shas are too.
- **I15 (interpretation).** "Byte-identical to sealed when every gap rate is equal" is implemented as two pins in
  `tests/test_m4.py`:
  - gap model None gives M2's output, which is the sealed function's;
  - inside presentations, M4 is always the sealed function's.
  Per-piece in-sample rates cannot be byte-equal to the pooled constant in floating point.
- **I16 (the witness's nulls).** The first witness draft compared every arm with one 5 Hz null. Its smoke run (n = 50)
  showed the arms' max_Ch medians shifted under m2 and m4 alike. The W1 arms change the expected gap event count as well
  as how it is distributed, and max_Ch depends on the count. Each arm now has a matched-constant null (one pooled gap
  rate at the arm's time-weighted mean), which is the pre-M4 pipeline's null for such data. This was fixed before the
  witness was sealed; the smoke outputs are not used.
- **I17 (movie kernel).** The sealed k_p = 20 rule applies with dur = the median repeat duration. It is summed within 8
  kernel widths for cost (each omitted term is < e⁻³²). M4 costs about the same per read as M2 (2.7 s against 2.5–4.0 s
  on a witness train).
- **Cost (TOOLKIT §9.H).** `firstwave.f4_strata_chunks` and `cell_model`. The worker's 1.25× check uses each job's
  interpolated model. Spot's factor is measured by its own first wave, which runs into a separate chunks directory
  (timing only, never merged), so it computes no duplicate of a production chunk.
- **Continuity.**
  - `chunks/DRAIN_<machine>` drains a worker gracefully (exit 7).
  - `runs/mech_run.sh` is the resumable launcher for all three machines, with shares as residues mod 60.
  - `runs/mech_sync.sh` pulls remote chunks every 20 min.

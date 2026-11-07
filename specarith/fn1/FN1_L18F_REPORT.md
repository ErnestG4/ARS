# L18f report: the D′ test re-keyed to the end of the positive part, fresh D′ = 29 and 41

**Outcome:** the first launch STOPPED on cost (below). The relaunch approved by Will (2026-11-06) ran to DONE.
**Readings as committed: BETWEEN-CONDUCTORS for D′ = 29 and for D′ = 41.** Sections at the end.

## First launch: STOPPED by its cost rule after one field (no reading)

**Lead:** L18 (`OPEN_LEADS.md`, L18f). Brief (Will, 2026-11-05 evening) filed verbatim in
`ph2/PH2_DECISIONS_2026-10-07.md`. Design committed before computing: 20098f57 (`fn1_l18f_run.py` 3153e8b9…,
`lead/fn1_l18f_analyse.py`).

**Run:** pueue task 2802, `specarith-scored`, rc 3, **STOPPED**.
- The committed stop rule fired after the first field (−7): 335 CPU-s, projected 0.84 core-h > 1.25 × 0.55 = 0.69.
  The run ended as designed, with the record written and status STOPPED.
- −7's D′ = 5 anchor held (L18e's quarter-decade bins bit for bit).
- **No reading.** The analysis's rule for a STOPPED run is INCOMPLETE, and it was not run.

**The fresh characters stay unviewed.** The stopped record holds −7's D′ = 29 / 41 c(k). It is kept on spot, unopened
and not copied here, with sha256 05d47895f678fe78949fc246f11c96d5d1b1aa7aee377c6b25781be28f3f0c24
(`results/l18f/STOPPED_RECORD.sha256`). Committed: run.log, status, timing. Checker: `verify_fn1_l18f_stop.py` (red
path: status tampered to rc 0 is rejected).

**Why the price was low (my error).**
- I priced L18f at L18e's measured cost (0.51 core-h for the same loads and FFTs).
- −7 took 335 CPU-s here against 224 in L18e, +50%.
- The added binning is not the cause: measured locally, the eighth-decade binning costs 0.3 s per D′.
- The cause is not identified. Spot's load average was about 15 at the time, but CPU-time inflation from contention is
  not verified.

**Relaunch: Will's call.**
- At the observed rate, a full run is about 0.84 core-h.
- A relaunch at a new price would recompute −7 identically (the same deterministic pass) and needs no change to the
  committed code.

## Spot's load at both runs (Will, 2026-11-06: "note spot's load at both runs as a possible cause")

- **No load history exists.** Spot has no sysstat, so the load during L18e (2026-11-05 17:47–18:18) and the stopped
  L18f (2026-11-06 00:01–00:07) was not recorded.
- **What exists:**
  - the load average right after the stop (00:08): 14.6 / 15.6 / 16.6 (1 / 5 / 15 min) on 56 cores;
  - pueue concurrency from `pueue status`: 18 other tasks overlapped L18e (groups de10, filler, scored, viz-units),
    and 10 overlapped the stopped L18f.
- **Reading:** load is recorded as a possible cause of the +50%. Task counts are not a load measure (tasks differ in
  threads and memory traffic), and L18e had more overlapping tasks yet ran faster, so this evidence does not support
  load as the cause. The cause stays unidentified.
- The relaunch samples /proc/loadavg every 60 s (`l18f_r2/load.txt`).

## Relaunch (Will, 2026-11-06): DONE

**Run:** pueue task 3150, rc 0, **DONE**.
- `fn1_l18f_run.py` ran byte-identical (3153e8b9); the launcher set PRICE_CORE_H = 0.84 (`run_fn1_l18f_r2.sh`, 8a4d41b6).
- Cost: 2,559 CPU-s = **0.71 core-h, 0.85× the 0.84 price** (this launch only), under the 1.05 stop. maxrss 19.9 GB.
- **Record** `results/l18f/FN1_L18F_RUN.json`, sha256 9e88b25e2d18cccdd337dcbaf4a04bec5a7d9957c58b7431a56926117fcbc87d. Analysis `results/l18f/FN1_L18F_ANALYSIS.json` (461aad05…),
  by the committed `lead/fn1_l18f_analyse.py` (98646d85…). Logs in `results/l18f_r2/`. Checker `verify_fn1_l18f.py`.

**Before anything was opened** (`results/l18f_r2/cmp_minus7.txt`; `cmp_l18f_minus7.py`, python -I, no values printed):
- **File-level cmp: DIFFER, by construction only.** The differing top-level keys are exactly status, price_core_h and
  fields (one field against nine).
- **The −7 field object is BYTE-IDENTICAL** in both (canonical serialisation, 23,288 bytes each, sha256 4c54274e…).
  The relaunch reproduced the stopped launch's −7 exactly.
- **Quoted back:** you asked for a byte-identical cmp. The whole files cannot match, so the byte comparison is of the
  −7 object.

**Anchor:** D′ = 5 reproduces L18e's quarter-decade bins bit for bit in all nine fields.

### Readings as committed

| D′ | Reading | x_end (k* units) | r = x_end/x_end(5) | Between interval | Prediction (between / untwisted) |
|---|---|---|---|---|---|
| 5 (reference) | — | 0.100 | — | — | — |
| 29 | **BETWEEN-CONDUCTORS** | 0.0178 | 0.178 | [0.086, 0.345] | 0.172 / 1 |
| 41 | **BETWEEN-CONDUCTORS** | 0.0133 | 0.133 | [0.061, 0.244] | 0.122 / 1 |

- **Where the end falls.** The positive part of the pooled c(k) ends at 0.018 k* (D′ 29) and 0.013 k* (D′ 41),
  against 0.10 k* for D′ 5. That is within 4% and 9% of the between-conductors values 5/D′ × 0.1, and a factor 6–8
  from the untwisted prediction.
- **29 against 41.** They differ by one eighth-decade bin (×1.33, against 41/29 = 1.41). That is consistent with ∝ 1/D′,
  but one bin is the quantisation, so 29 and 41 are not separated by this estimator.
- **Pooled z per eighth-decade bin** (lower edges in k* units):
  - D′ 29: positive from 0.0013 (z 1.3–6.0) through [0.0133, 0.0178) (z 1.4); then 0.4, −4.8, −1.3;
  - D′ 41: positive from 0.0013 (z 1.4–3.8) through [0.01, 0.0133) (z 1.4); then 0.3, −2.6;
  - D′ 5: positive from 0.0032 (z 2.1–8.4) through [0.075, 0.1) (z 2.6); then −8.4, −14.8, −11.0.
- **Size of the positive part** (pooled mean c over each run): 0.035 (29), 0.034 (41), 0.030 (5). The size does not
  fall with D′; its extent does.
- **The negative lobe** is weak and irregular for the fresh characters, as for 13 and 17 in L18e:
  - D′ 29: −4.8 at [0.0237, 0.0316) and −4.4 at [0.056, 0.075);
  - D′ 41: −2.6 at [0.0178, 0.0237), then +3.2 in the next bin.
  - Descriptive only; the lobe enters nothing.

### Post hoc (labelled; computed after the readings)
- **Run threshold.** With +1.5 or +2 in place of the committed +1, both ends move to 0.01 k* (r = 0.10). Both
  readings stay BETWEEN-CONDUCTORS, so the reading does not hang on the threshold choice.
- **Per-field ends** (single fields; z of about 1–2 per bin, so weak; descriptive only):
  - D′ 5: 0.1 in six fields, 0.03–0.075 in three;
  - D′ 29: defined in six fields, three at 0.010–0.018 (−7, ℤ[i], −67) and three far above (−163 0.075, −8 0.18,
    ℤ[ω] 0.75);
  - D′ 41: defined in four, three at 0.0075–0.013 (−19, −163, −43) and −8 at 0.056.
  - Single fields are too noisy to carry the reading. The pooled estimate is the committed one.

### Spot's load and the slowdown (relaunch)
- **Load.** The relaunch sampled /proc/loadavg every 60 s: 47 samples, 1-minute load from 0.04 at the start to a
  median of 10.1, max 19.7, on 56 cores.
- **Speed.** −7 again took 350 CPU-s (the stopped launch 335; L18e 224). Every field ran 278–358 s, against L18e's
  183–225: about +45% throughout, including the first field, which started with spot nearly idle.
- **Not the code.**
  - The added eighth-decade binning costs 0.3 s per D′ (measured).
  - chi() for D′ 29 / 41 costs about 1 s more per field than for 13 / 17 (measured, scaled to 441M rows).
- **Cause not identified.** The near-idle start argues against load at the moment −7 ran. A machine-side difference
  (VM CPU allocation or frequency, or memory-bandwidth neighbours) is possible but not measured.

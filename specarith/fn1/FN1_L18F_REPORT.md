# L18f report: STOPPED by its cost rule after one field (no reading)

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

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

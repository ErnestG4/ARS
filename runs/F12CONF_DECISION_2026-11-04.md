# F12conf: decision for Will (2026-11-04)

## State
- STOP at the workstation's 25% checkpoint (11-02 03:44): ratio **1.319**, measured 53,378 s against a 40,466 s model.
  The record is `chunks/STOP_workstation_F12conf.json`, left in place.
- Done and verified: 1,200 chunks plus the first wave, 30,275 of 120,000 replicates. Resuming skips them.
- Cause: the F1/F2 first wave timed one job per block, the TOOLKIT §9.H defect. M4 fixed it for F4 only.
  - Measured s/rep per arm: G 2.38, U0.5 2.66, U1 2.78, R2 0.56, R4 0.55. Mean **1.785** against the 1.35 model.
  - The run is round-robin across jobs, so the arm mix of the remainder matches what was measured.
- Remaining: 89,725 replicates × 1.785 s ≈ **44.5 workstation CPU-h**. Total about 59.5 against the 45 model (+14.5).

## Options
1. **Resume after a cost-only amendment (an "M6", like M3).** Recommended.
   - Set `MECH_JOBS.json` `cost_model.per_replicate_s.F12conf` from 1.35 to the measured 1.785, recorded with its
     basis. No code change; the code sha stays 970214c6.
   - You remove the STOP record, or authorise me to.
   - The 25/50/75% checkpoints then judge the remainder against 1.25 × the measured cost, so a further real overrun
     still stops it.
2. **Resume after extending the F4-style first-wave per-cell model to F12conf.** This changes pinned code: another
   correction, with a diff guard and a witness. More work for the same result.
3. **Hold until F4 is finished, then decide.** Costs nothing now. The overrun is already understood.

## Where to run it (if 1)
- **Spot, after its F4power finishes (about 01:15 on 11-04):** about 2 h at its rate. Steps:
  - Seed spot's store with the workstation's F12conf chunks first (the lesson of 11-02).
  - Deploy M5 to spot (config `cc2b43f`, manifest `aeabda30`) and check its code sha is 970214c6.
  - The M5 memory budget applies: spot's pq-fill MemoryMax is 32 GB, which allows 6 workers (about 6 h). A 56 GB
    request allows 12 workers (about 3 h). The request size is your call, since spot is shared.
- **Char, after its F4power finishes (about 04:00):** about 9 h at 4 workers (4 × 4.5 + 1 = 19 GB; fits).
- **Workstation, after F4member:** about 7 h at 6 workers, overnight only.

## Caveat
A STOP record is per machine (`STOP_<machine>_<block>`); the worker checks only its own machine's. Launching F12conf on
spot or char would therefore not be blocked by the workstation's record. I will not run F12conf anywhere until you rule.

## Related item for your plan
Spot's F4member share (6-23/60, about 1,230 chunks) failed under the old cap and needs M5 on spot, with the same
deploy and budget question. Alternatively it can go to the workstation once the workstation's 0-5 share is done
(about 02:30): about 5.7 h at 6 workers, which would cross the 08:28 drain. That moves residues off spot, so it waits
for your go.

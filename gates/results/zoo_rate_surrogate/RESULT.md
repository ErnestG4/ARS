<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Zoo item: rate-only surrogate known-answer test: result (2026-11-22)

- **Gate:** `gates/zoo_rate_surrogate.py` at `b833976`. The rules were committed before any pool ran; the code sha256
  was checked at every launch.
- **Run:** on the workstation, 4 workers at nice 19, 2026-11-21 16:45 → 11-22 23:42, with a clean STOP and relaunch
  around a reboot (no cell lost or duplicated).
- **Size:** 5,000 synthetic cells and 155,500 reads. pvc route: 33 VOID reads (0.02%, floor above the shared f_lo).
  Allen route: 0 bad reads.
- **Outputs:** `evaluation.json` (all intervals), per-cell `*.jsonl`, `run.log`.

## Verdicts as registered

| route / statistic | S-psth | S-psth-refr |
|---|---|---|
| pvc log d_GUE | **UNDERPOWERED** (EXACT 0.72) | **NOT VALIDATED** |
| pvc B | **UNDERPOWERED** (EXACT 0.69) | **NOT VALIDATED** |
| pvc P | **VALIDATED** | **VALIDATED** |
| Allen KS_A1 (A1's statistic) | **NOT VALIDATED** | **NOT VALIDATED** |
| Allen KS_A1r | **NOT VALIDATED** | **NOT VALIDATED** |

**Both witnesses failed for every statistic, as they must:**
- the wrong surrogate with a forced 3 ms dead time: L between −2.5 and −47 within-cell sd;
- the planted-structure cells: L between +1.9 and −63, with |drho| up to 0.98.

So every gate cell could fire. The EXACT arm is 1.00 everywhere except the pvc RATE pool.

## Detail (L in within-cell sd units, tolerance ±0.15; drho tolerance ±0.12; 90% intervals)

**pvc, S-psth (RATE pool).**
- **Observed values:** equivalent on all three statistics. log d_GUE: L +0.003 [−0.02, +0.03], drho −0.003
  [−0.08, +0.07]. B: L +0.025, drho +0.016. P: L −0.020, drho +0.012.
- **Why d_GUE and B are not VALIDATED.** Oracle-against-oracle splits reached equivalence only 72% and 69% of the
  time. The drho clause's null spread at N = 1000 is wider than the precommit simulation predicted (see the
  lesson below). As registered, they read **UNDERPOWERED**.

**pvc, S-psth-refr (REFR pool, planted dead time 1–3 ms).**
- **Location bias:** log d_GUE L −0.81 [−0.84, −0.78]; B L −1.25 [−1.29, −1.22]. The surrogate is more regular than the
  truth.
- **PIT of the cell within its surrogates:** 0.70 and 0.79.
- **OSI coupling is reproduced:** drho +0.006.
- **P passes:** L −0.11 [−0.13, −0.08].
- **Likely cause (not tested).** The dead-time estimator (0.5th percentile ISI) runs slightly above the true d: the
  pilot read 2.4 ms against a true 2.24 ms.

**Allen, A1's route (the H1 post-hoc's own surrogate function).**
- **KS_A1, S-psth:** L −3.26 [−3.37, −3.14] and drho −0.111 [−0.136, −0.086]. PIT of the cell 0.92: the cell's KS lies
  above 92% of its own surrogate draws. S-psth-refr: L −3.55, drho −0.076.
- **KS_A1r, S-psth:** L −3.07, drho +0.165 [+0.12, +0.21].
- **So the rate-only surrogate does not reproduce a rate-only cell's A1 statistic.**
  - It shifts KS by about 3 within-cell sd.
  - It changes its OSI coupling by −0.11: the surrogate's correlation is more negative than the truth's.

## Descriptive (post-hoc, synthetic only; not a verdict)
On rate-only Allen-like cells, the **true** process gives Spearman(OSI, KS_A1) = **−0.41**, with no structure at all.
The S-psth surrogate gives −0.52. With a planted dead time, the true process gives −0.55 and the surrogate −0.63.

**This is not commensurate with the real A1 value.** That value, −0.267, is a per-session partial ρ given mean rate,
meta-analysed, on real cells. This is a pooled raw ρ on a synthetic cell model.

Two things follow, both descriptive:
- A1's negative sign arises from rate-only processes under the PSTH-LOO unfold, with no surrogate involved.
- The surrogate's own OSI-coupling bias (−0.11 here) is of the size and sign of the real gap (−0.267 against −0.341).

## What it settles
- **H1 reopen condition (a) is NOT met on the Allen route.** The rate-only surrogate is not valid under A1's unfold. The
  caveat beside the H1 closure is confirmed: the post-hoc surrogate comparison cannot be read as structure.
- **The pvc route's S-psth is validated for P only.** For d_GUE and B it is unpowered at this size. Its refractory
  variant is biased for d_GUE and B.

## Lesson (process)
The precommit simulation took its "exact" stand-in from the power check's surrogate draws. Those draws share their
cell's estimated PSTH, so they vary less between draws than independent draws of the true process. That made it
predict P(PASS | exact) of 0.99, where the real figure was 0.69–0.72 on pvc RATE. The in-gate EXACT arm (oracle splits)
caught it and reported UNDERPOWERED instead of a verdict. A precommit null needs independent draws of the known
process, never surrogates of one cell.

<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Zoo item (proposed, Will 2026-11-11): rate-only surrogate known-answer test. COST ESTIMATE ONLY

Will: "a known-answer test that the rate-only surrogate of a synthetic rate-only cell reproduces that cell's statistic,
with a witness that must fail." This is cost first: nothing is built or run until Will releases it. It is H1 reopen
condition (a).

## What it would test
- **The question.** Does the k_p = 20 PSTH surrogate (`reread/pvc11/power_check.py surrogate`, the same construction
  as `runs/h1_allen_rate_surrogates_2026-11-09.py`) reproduce a rate-only cell's statistic, under the same unfold, within a
  tolerance stated before the run?
- **Why it is needed.** In the pvc-11 power check it did not (W-rate, d_GUE, RATE covariates: U-cond −0.07 against the
  surrogate's +0.14; `reread/pvc11/POWER_CHECK_RESULT.md`).
- **Known-answer cells.** Synthetic rate-only cells: inhomogeneous Poisson at a known r(c, t), with tuning and an
  onset transient, in two trial structures:
  - pvc-11-like: 12 conditions × 200 trials × 1.28 s;
  - Allen-like: 40 conditions × 15 trials × 2 s.
- **Statistics.**
  - d_GUE, B and P under U-cond (engine v2 bins, the S6 shared calibration);
  - A1's KS under the PSTH-LOO unfold (the Allen route).
- **Pass.** Per cell, the cell's statistic lies inside its own surrogate distribution at the nominal rate. At the
  population level, the cell-minus-surrogate difference is within the stated tolerance, both per cell and as a
  correlation with OSI. The tolerance and the D23 pass probability are simulated before commit.
- **Refractory variant (Will 2026-11-14).** The S-psth-refr surrogate is tested the same way, on rate-only cells with
  a planted dead time. This doubles the main row below (about +35 worker-h, about +0.9 h on spot). The test comes
  before any pvc-11 successor.
- **Witnesses that must fail** (one is enough; both proposed):
  - planted-structure cells (gamma k = 1/2, as W-struct-CLUSTER-1), whose rate-only surrogate must NOT reproduce
    the statistic;
  - a deliberately wrong surrogate (the per-condition mean rate with no time course) on the rate-only cells, which
    must fail.

## Cost estimate (from the 2026-11-09/10 power-check run on spot)
Measured: about 12 worker-seconds per d_GUE/B/P read, generation and unfold included. The S6 floors pass adds about
25%. At 40 workers on spot, a half core each, the filler group runs at idle priority.

| part | reads | worker-h | spot wall (40 workers) |
|---|---|---|---|
| pvc-11-like rate-only cells: 500 cells × (1 + 20 surrogate draws), U-cond | 10,500 | 35 | ~0.9 h |
| witness 1 (planted structure): 500 cells × 21 reads | 10,500 | 35 | ~0.9 h |
| witness 2 (wrong surrogate): 500 cells × 20 reads (cells reused) | 10,000 | 33 | ~0.8 h |
| S6 floors pass (about 25%) | — | 26 | ~0.7 h |
| Allen-like route (A1 KS, about 0.3 s per cell-draw): 500 cells × 21 × 2 arms | 21,000 | ~2 | ~0.05 h |
| pre-commit null and D23 simulation (evaluate-only on the pools) | — | ~1 | ~0.1 h |
| **total** | | **~130 worker-h** | **~3.5 h on spot** |

- Building it would take one session: a generator, a gate script on the `gates/` pattern and a red-path witness.
- Halving the draws (to 10) cuts the cost about in half, at the price of a coarser per-cell surrogate quantile.
- No real data is needed.

## Measured on the workstation, 2026-11-21 (Intel Core Ultra 7 270K Plus, 16 cores; fk2d running beside it)
Benchmark: the same `power_check.py` pieces on synthetic W-rate cells, nice 19, one thread per worker. No statistic
values were kept.

| route | 1 worker | 14 workers (wall per read) | scaling |
|---|---|---|---|
| pvc-11-like d_GUE/B/P read (generate, unfold, surrogate, read) | 3.0 worker-s | 0.31 s | 9.7× |
| Allen-like A1 KS read | 0.9 worker-s | 0.19 s | 4.8× |

- **The workstation is about 4× faster per worker than spot** (3.0 against about 12 worker-s per pvc-like read).
- **The full item at 14 workers:**
  - 41,500 pvc-like reads (main, refractory variant, two witnesses) ≈ 3.5 h;
  - the S6 floors pass ≈ +0.95 h;
  - the Allen route (21,000 reads) ≈ 1.1 h;
  - the null/D23 simulation: minutes.
- **Total ≈ 5.5–6 h wall here**, against about 4.5 h on spot at 40 workers. Halving the draws to 10 gives about 3 h.

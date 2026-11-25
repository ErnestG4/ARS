<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Zoo rerun b: pvc S-psth at the sized N (Will 2026-11-23, pvc item (b)): result (2026-11-24)

- **Sizes:** from `SIZING.json` (`c30055f`): the independent oracle-draw power simulation, validated at the first
  run's size (0.699/0.698 against the measured 0.72/0.69) and committed before the run.
- **The rule:** unchanged. The gate is `gates/zoo_rate_surrogate.py` at `fb1a8c2`, which reproduces the first run's
  evaluation byte for byte. The code sha256 was checked at launch and still matches.
- **Seeds:** fresh base 20261124, so no cell overlaps the first run.
- **Run:** on the workstation, 4 workers at nice 19, 2026-11-23 12:17 → 11-24 16:06.
- **Size:** pvc RATE, 3,000 cells × 41 reads; pvc STRUCT witness, 500 cells × 11 reads. Of 128,500 reads, 60 are VOID
  (0.05%) and none are refused.

## Verdicts as registered (pvc route, S-psth, U-cond unfold)

| statistic | EXACT (oracle splits) | VALID-psth: L [90%] (±0.15) | drho [90%] (±0.12) | verdict |
|---|---|---|---|---|
| log d_GUE | 1.00 | −0.003 [−0.018, +0.011] | −0.009 [−0.052, +0.035] | **VALIDATED** |
| B | 1.00 | −0.002 [−0.015, +0.013] | +0.010 [−0.031, +0.053] | **VALIDATED** |
| P | 1.00 | −0.005 [−0.019, +0.009] | −0.017 [−0.041, +0.005] | **VALIDATED** |

**Both witnesses failed for every statistic, as they must:**
- wrong surrogate: L −29.1, −47.3 and −2.5;
- planted structure: L −42.4, −63.1 and +1.9.

The PIT of the cell within its own surrogates is 0.495–0.512, against 0.5 for an exact surrogate.

## What it settles
- **S-psth reproduces a rate-only cell's d_GUE, B and P** under the within-trial PSTH-LOO unfold on pvc-11-like
  trials. The tolerance is ±0.15 within-cell sd on location and ±0.12 on OSI coupling.
- **This replaces the first run's UNDERPOWERED** for d_GUE and B. P was already VALIDATED and is confirmed at the
  larger N.
- **Not covered:**
  - S-psth-refr, which item (c) found biased through its dead-time estimator;
  - the U-global reads;
  - the Allen route, where A1 is NOT VALIDATED (first run).
- Which pvc-11 inputs this releases is Will's call: `reread/pvc11/ZOO_DEPENDENCIES.md`.

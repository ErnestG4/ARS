<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# pvc-11 inputs and the zoo rate-surrogate result (Will 2026-11-23, item (d))

The zoo test is `gates/results/zoo_rate_surrogate/RESULT.md` (a1f8c65, accepted). Will's rulings:
- (a) P is validated and usable for both surrogates.
- (b) d_GUE and B under S-psth are UNDERPOWERED: rerun at a size from an independent-draw power simulation.
- (c) the refractory variant is NOT VALIDATED and not usable: test the dead-time estimator.
- (d) list what depends on (b) or (c). Those wait; anything resting on P alone may proceed.

The zoo tested the **U-cond** (PSTH-LOO, within-trial) unfold only, on pvc-11-like trials (12 × 200 × 1.28 s), with the
shared S6 calibration of the power check.

| pvc-11 input (brief C design / `reread/pvc11/power_check.py`) | depends on | status |
|---|---|---|
| P under U-cond, against S-psth | — (validated) | **may proceed** |
| P under U-cond, against S-psth-refr | — (validated for P, per (a)) | **may proceed** |
| d_GUE and B under U-cond, against S-psth | **(b)** | **(b) done 2026-11-24: VALIDATED at N = 3000** (`gates/results/zoo_rate_surrogate_b/RESULT.md`); release is Will's call |
| d_GUE and B under U-cond, against S-psth-refr | **(c)** (estimator bias), then revalidation if the estimator changes | waits |
| the refractory-period estimate itself (`power_check.refractory`; the S-psth-refr dead time; any covariate built on it) | **(c)** | waits |
| brief C's SURVIVES clause ("exceeds the S-psth-refr surrogate") on d_GUE or B | **(c)** | waits |
| brief C's SURVIVES clause on P | — | may proceed |

**Not covered by the zoo (neither (b) nor (c)), so not "resting on P alone" either.**
- **The U-global reads.** That is brief C's EXPLAINED BY RATE arm: S-psth read under U-global against the cell's
  U-global read. The zoo did not test U-global for any statistic, so these are untested, P included.
  **Will 2026-12-01: U-global zoo validation comes before any pvc-11 successor rule.**
- **Independent of the zoo.** The two standing conditions on any successor criterion are separate from these results:
  - reopen condition (b): no covariate collinear with tuning, with "explained by rate" decided by surrogate
    equivalence;
  - reopen condition (c): false-positive ceilings from a simulated null.
- **P's sensitivity in the power check was low.** SURVIVES was 0.052 for CLUSTER and 0.621 for REGULAR at δ = 1 (BRIEF
  covariates). A design resting on P alone would need its own power check before registration.
- **Unchanged:** the 10-20 ruling and pvc-11's unread status. Nothing here reads pvc-11 spikes.

<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
# Dead-time estimator bias on zoo cells with a known dead time (Will 2026-11-23, pvc item (c)): DESCRIPTIVE

- **Method:** `gates/zoo_deadtime_estimator.py`, committed before running (`13d0df9`). It uses the zoo run's recorded
  true d and estimate per cell; no new simulation.
- **Estimator:** `power_check.refractory`, d̂ = clip(0.5th percentile of pooled within-trial ISIs, 0, 3 ms).
- **Full numbers:** `result.json`.

| route / pool | true d | bias d̂ − d: mean (median; sd) | relative | at the 3 ms clip |
|---|---|---|---|---|
| pvc REFR | U[1, 3] ms | **+0.063 ms** (+0.050; 0.037) | **+3.6%** | 1.9% |
| pvc RATE | 0 | +0.080 ms (+0.069; 0.034) | — | 0 |
| Allen REFR | U[1, 3] ms | **+0.179 ms** (+0.133; 0.148) | **+10.2%** | 9.6% |
| Allen RATE | 0 | +0.209 ms (+0.164; 0.157) | — | 0 |

- **Sign and size.** The bias is positive, as expected before the run: the 0.5th percentile sits at d plus the ISI
  tail term. It is smaller near the clip, which censors the top (pvc +0.069 → +0.054 ms; Allen +0.213 → +0.139 ms
  across terciles of true d).
- **Rate and tuning.** The bias is larger at low rates and low tuning, where fewer short ISIs come from high-rate
  stretches:
  - pvc, by κ tercile: +0.109, +0.051, +0.029 ms;
  - Allen, by κ tercile: +0.295, +0.141, +0.102 ms;
  - Allen, by R0 tercile: +0.286, +0.158, +0.094 ms.

## Post-hoc (beyond the committed method; synthetic; not a verdict): does this bias account for the refr failure?
- **Method.** On the pvc REFR pool, I took each statistic's sensitivity to the true dead time: the slope of the oracle
  mean on d, across cells. That slope, times each cell's estimator error and divided by the within-cell sd, gives the
  shift the estimator alone would cause.

| statistic | slope per ms of d | predicted L (estimator bias only) | observed L (zoo VALID-refr) | per-cell corr(predicted, observed) |
|---|---|---|---|---|
| log d_GUE | −0.216 | −0.83 | −0.81 | +0.42 |
| B | −14.7 | −1.20 | −1.25 | +0.61 |
| P | −1.85 | −0.12 | −0.11 | −0.15 |

- **What it shows.** The zoo's S-psth-refr failure on d_GUE and B is about the size the estimator's +3.6%
  overestimate alone predicts.
  - The surrogate is generated with a slightly too-long dead time, so it reads more regular.
  - d_GUE and B are sensitive enough that 0.06 ms is about 1 within-cell sd.
  - P is insensitive, which is why it passed.
- **What it does not show.** The attribution is descriptive. A corrected estimator would need its own zoo
  revalidation before S-psth-refr could be used for d_GUE or B. That is not proposed here.

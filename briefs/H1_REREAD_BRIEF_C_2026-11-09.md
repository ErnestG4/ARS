# CC brief C: re-read of H1 (orientation selectivity) through engine v2

Filed verbatim, 2026-11-09. The rebuild session's mapping onto the repo is `reread/H1C_MAPPING_2026-11-09.md`.

---

For: the ARSv2 rebuild session, which is the only writer in that repo.
Drafted 2026-11-09 in chat, without a repo read. Names and numbers are
proposals to map onto the repo.

## Why this one
H1 is the oldest cross-substrate claim: a per-cell spacing statistic
correlates with orientation selectivity (recorded legacy values: partial
rho about +0.72 on pvc-11; meta-analytic about +0.36 over 12 Allen
sessions). The independent review found the legacy classifier was
band-invariant by construction and that H1 has an unaddressed rate-variance
confound. Legacy numbers are therefore not evidence. This re-read decides
whether anything survives.

## Preconditions (hard gates)
1. Engine v2 spec is sealed and its calibrator zoo passes.
2. No legacy script is imported or run. Data loaders are rewritten or
   audited line by line, with input files pinned by hash.
3. If gate 1 is not met, this session produces the registration draft only
   and stops.

## The confound, stated as a mechanism
A strongly tuned cell fires at very different rates across orientations.
Pooling its spikes across conditions gives a mixture of rates, and a mixture
of Poisson processes already has a non-exponential spacing distribution.
So a spacing statistic computed on pooled or globally unfolded spikes can
track selectivity with no structure beyond rate modulation.
(Derived, unchecked; the surrogate arm below tests it directly.)

## Design
Split first: divide recordings (not cells) into a calibration half and a
held-out half. All choices are frozen on the calibration half.

Primary statistic: one statistic from engine v2, named in the registration,
computed three ways:
- **U-global:** unfolded with one rate per cell (the legacy-like reading).
- **U-cond:** unfolded per stimulus condition and time window, so that
  stimulus-driven rate changes are removed.
- **U-spont:** spontaneous or blank periods only, where the dataset has them.

Surrogates, per cell, many draws:
- **S-psth:** inhomogeneous Poisson with the cell's own per-condition
  time-varying rate. Keeps tuning and rate modulation, removes everything else.
- **S-psth-refr:** the same with the cell's estimated refractory period.

Covariates for partial correlation, all named in advance: mean rate, rate
variance across conditions, across-trial Fano factor, spike count, isolation
quality, recording identity (as a blocking factor).

## Sealed outcomes (all three are acceptable results)
- **SURVIVES:** the correlation with selectivity is present under U-cond on
  the held-out half, exceeds the S-psth-refr surrogate distribution, and
  holds after partialling the covariates. State the minimum effect size that
  counts, chosen from a power calculation on the calibration half.
- **EXPLAINED BY RATE:** U-global shows the correlation, S-psth reproduces
  it within its own spread, and U-cond does not exceed the surrogate.
- **UNPOWERED:** the held-out half cannot distinguish the two at the
  registered effect size. Report the sample that would.
Register the expected sign. A significant effect of the opposite sign is
reported as its own outcome, not folded into SURVIVES.

U-spont is secondary: if H1 is a property of the cell and not of the
stimulus drive, it should appear there too. Register it as supporting
evidence only, with its own power statement.

## Witnesses that must fail
- A planted population of S-psth surrogate cells with real tuning curves:
  the pipeline must return EXPLAINED BY RATE.
- A planted population where spacing structure is built in and tied to a
  selectivity label with tuning removed: the pipeline must return SURVIVES.
- Shuffled selectivity labels: no correlation.

## Order of datasets
pvc-11 first (largest legacy effect), then Allen sessions as a separate
registration. Do not pool across datasets. The legacy F1/F0 sign flip and
the "p = 7" finding are out of scope; p = 7 is already withdrawn as a
units artifact.

## Send back
Registration and scored-run commit hashes; the outcome under the registered
criterion; effect sizes with intervals for U-global, U-cond, U-spont and
both surrogates; the covariate table; anything seen outside the criteria,
marked Observed, unregistered; and a ledger row for the legacy claim
(survives, explained, or unpowered) with a pointer to this run.

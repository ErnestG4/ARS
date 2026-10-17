# Reader-trace agreement (plan: TRACE_INSTRUCTIONS.md, committed 566b5f9)

- **Sample.** `traces/reader/SAMPLE.json`: seed 20261017, n = 158 TRACED/PARTIAL reader traces, k = 24. It was
  drawn and committed (`62f72ec`) before any sampled trace was checked.
- **Checker.** The main session: SESSION grade, a model check, not a human one.
  - For each sampled claim, the flag-trigger tokens on its traced path were listed mechanically
    (`traces/check/triggers.py`).
  - The session then read the producing code and judged three things: the producing script, the statistic,
    and the set of the five flags under the committed definitions.

## Result: 21 of 24 agree (Wilson 95% [0.69, 0.96])

| claim | disagreement | correction |
|---|---|---|
| PRIMES_SIGMA_HAT | `calibrator` set on hard-coded uniform-jitter anchors (`bulk_recovery.py:243`). These are not the signal_gen β-ensemble or a Phase 9 reference. | relabelled `calibrator_other` |
| RECON_NEURAL_PERUNIT_MARGINAL | `spacing_only` set, but the claim's Allen leg rests on long-range Σ² (`longrange_discriminator.longrange_verdict`) | flag removed |
| ESTIMAND_OWN_ARM_TWO_DEFECTS | `spacing_only` missed: the arm certifies Brody/Berry–Robnik fitters on surmise-sampled spacings only | flag added |

All three disagreements are about flags. On the producing script and the statistic, the session agreed on all
24 claims.

## Definition deviations the readers reported themselves
- Two readers said they set `calibrator` on references outside the committed definition:
  - `instrument_confound.gue_positions`;
  - `phase34c/rmt_sampler`;
  - the uniform-jitter anchors.
- They also said they set `rf_physical_time` on integer or token grids.
- These were relabelled (`calibrator_other`, `rf_integer_grid`) on every claim where they occur, sampled or
  not (`traces/check/CORRECTIONS.json`). They are kept as information, but do not count as the brief's
  flags.

## A finding from the check (queued for the fail-open pass on reader-traced paths)
- **The reference itself is correct.** `cross_substrate/instrument_confound.py:gue_positions` uses the scaled
  Dumitriu–Edelman model (diagonal N(0,1), off-diagonal χ_{βk}/√2) with R = √(2βn). That is the right radius
  for that scaling.
- **But its `except Exception:` silently returns a Matérn-style hard-core train in place of GUE** (lines
  235–244). That is a FAIL_OPEN shape on the canonical long-range reference. A MemoryError at large n would
  take this path.

## What the grades mean after the check
- The 24 sampled claims' script, function, statistic and flag rows are re-graded **SESSION**.
- The other 134 reader traces stay **READER** and cannot clear.
- The per-claim error rate is bounded only to ≲ 31% at 95%, and every disagreement found was a flag call. So
  an unsampled reader flag set should be read as approximate.

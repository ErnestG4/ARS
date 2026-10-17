# Tracing the census claims (reader instructions + check plan, committed before any reader trace)

The session traced the brief's named claims itself (`traces/named_claims.json`, SESSION grade). The other
standing census claims are traced by readers (READER grade), and a seeded sample is re-checked by the session.

## What a reader produces per claim
One JSON object, in the same shape as `traces/named_claims.json` entries:
- `id`, `deps`, `flags`, `verdict_statistic`, `trace_status`.
- **`deps`** is a list of `[kind, ref, note, "READER"]`, for kind in
  script / function / unfolding / data / engine / statistic / calibrator / threshold.
  - Function refs are `path:function` (or `path:Class.method`) **as they exist at the pin** `fe9176617e13`,
    read in `/home/combust/fmexplorer/ARS_legacy_main` (read-only). Use `git -C … grep` or read the files.
  - Data refs are paths relative to the legacy root, with no hashing (the builder hashes them).
- **Producing script.** Find it from the claim's `cites`. Failing that, find the artifact the claim's
  numbers come from, and the script that writes that artifact.
- **Call path.** Follow from the script to the function computing the statistic the verdict rests on,
  listing every function that transforms the data on the way: extraction, unfolding, normalisation,
  banding, the estimator, the reference or calibrator, and the threshold.
- **`trace_status`:**
  - TRACED: the path reaches the statistic.
  - PARTIAL: a gap, stated in the note.
  - NO_CODE: the number has no producing code at the pin; quote where it appears.
  - NOT_APPLICABLE: a method or discipline statement with no single statistic.
- **`verdict_statistic`.** What the verdict actually rests on, from the code, not from the prose. Where the
  two disagree, say so.

## Flags a reader must set, with the code line that triggers each
- `joint_q_profile`: `arithmetic_toolkit.joint_q_profile` (or `ars_classify.classify`, which calls it) is on
  the path.
- `rf_physical_time`: `ramanujan_fourier` or `padic_amplitude_v4` runs on times in physical units.
  `normalize=False` bins `floor(t - t.min())`.
- `global_mean_nonstationary`: spacings are divided by one global mean (for example `unfold_unit_mean`, or
  `sp / sp.mean()` over a whole recording) on data whose rate changes (stimulus, trials, state).
- `spacing_only`: the verdict rests only on nearest-neighbour spacing statistics. This feeds the brief's
  scope rule.
- `calibrator`: the path reads `signal_gen.make_beta_ensemble_eigenvalues` or a Phase 9 reference, directly
  or through a threshold derived from them (the Phase 15 quadrant cuts 0.10 / 0.55 in
  `joint_quadrant_diagnostic`).

A reader **does not** judge whether the claim is right, and does not mark anything cleared.

## Session check of the reader traces
- **Sample.** Seed 20261017. The sample is k = max(10, ceil(0.15 · n)) of the TRACED or PARTIAL claims,
  drawn with `random.Random(20261017).sample(sorted(ids), k)` once every trace file is in.
- **Agreement criterion, per sampled claim.** Same producing script, same statistic, and the same set of the
  five flags above.
- **Report.** The agreement rate with a Wilson 95% interval goes in `ledger/TRACE_AGREEMENT.md`.
- **Effect on grades.** A disagreement is corrected in the trace, and the claim is re-graded SESSION. Unsampled
  traces stay READER and cannot clear.

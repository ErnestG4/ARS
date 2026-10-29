# H1: open questions for Will (2026-10-29, from the pipeline build; reread/h1/BUILD_NOTES.md has the detail)

A0 (the reproduction gate) does not depend on any of these and runs now. **A0b, A1 and A2 wait for Will's calls.**

1. **The segmented lattice detector is inert at Allen segment lengths.**
   - `verdict.lattice_fires_segments` needs comparison frequencies ≥ 3·W_res from the integers. At a median segment
     span T ≤ 36 there are none, so the median is NaN and it returns False silently.
   - H1's PSTH segments are 30–40 events. Under D28 ("Silent may not be reported for an uncomputed state"), A2's
     label must carry **lattice: NOT_EVALUATED** wherever `lattice_inert`. That fix is required before A2 runs.
   - The sealed gates are not affected: their rate negatives have a median span of about 60 (f_lo = 5/60.5).
2. **A1 has a scale offset.** Literal to the rule (no renormalisation), the PSTH-unfolded within-presentation spacings
   average about 0.95, so KS to the GUE surmise moves for scale alone. On a synthetic GUE-like train, A0b reads 0.009
   and A1 0.041. The A0b → A1 attribution could name "unfolding" for a pure scale effect. Renormalise per unit, or keep
   it literal and record it?
3. **A2's "≥ 5 readable units per session" conflicts with the legacy aggregation:**
   - the legacy partial Spearman returns NaN below 10 units;
   - meta_analyse drops sessions with fewer than 20 units.
   - The build reads "≥ 9 of the sessions readable" as an absolute count. Which thresholds govern A2?
4. **A2's calibration size and seed are not in the rule.** The build uses 500 replicates per template, seed words
   [20261023, crc32(tag), session, unit, r]; about 15–20 CPU-minutes per readable unit. They must be committed before
   A2 computes.
5. **The protocol-line display** (mechanistic report, physical mode) needs an engine accessor for the LOO rate. It is
   not built.

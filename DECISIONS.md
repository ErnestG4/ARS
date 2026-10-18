# Decisions (Will), in order

## 2026-10-16 — after the Task 0b checkpoint (ARSv2 `54afcbd`)

Filed verbatim, then the operational reading CC applies.

> Order agreed: 0b items 1, 2 and 4 → Task 2 ledger → rest of tier B. Adjustments:
>
> Item 2 priority. The β-ensemble and Phase 9 GOE semicircle-radius errors come first. Find every verdict
> calibrated against those calibrators and flag it in the ledger.
> Tier B split. Fail-open lookups on a ledger claim's call path (from the Task 2 trace) are checked before the
> ledger is closed. Hard-coded paths and off-path fail-open sites come after.
> Evidence grade column. Each ledger row records whether its supporting evidence is test-confirmed,
> hand-verified or model-read. Claims resting on model-read evidence can't be marked cleared. For each family,
> hand-verify a random sample of model-read sites (seeded, sample size committed first) and report the
> agreement rate.
> F10. Its test never fails on the defective code, so record the family as UNTESTED (test defective). The
> stride-decimation hypothesis is an open lead, not a finding.
> Open lead. The 0.13 KS E0 "PLL bias" comparison was confounded by the 2π window mismatch, so the stated
> reason for abandoning the real PLL is unverified. Revisit it after the v2 gates pass.
> The 909 Hz QPO result is re-labelled from "substantive fail" to non-evidence in the ledger.

**Operational reading:**
- **Sequence:** 0b item 2 (calibrator trace first) → item 1 (tests at importable SHAPE sites) → item 4
  (step 3b) → Task 2 ledger, including tier-B fail-open checks on ledger call paths → the rest of tier B.
- **Evidence grades.** Three values, stated exactly:
  - `TEST` — a sealed red-path test ran on the site's code and the result is banked.
  - `SESSION` — "hand-verified": re-checked by the main CC session directly against the pinned source, with
    the check recorded (`sweep/VERIFIED.md`). It is a model check, not a human one, and is labelled as such.
  - `READER` — a subagent reader's disposition only.
  - A claim whose supporting evidence includes only READER rows cannot be marked cleared.
- **Agreement sample.** The plan is committed in `sweep/agreement_sample.py` before any sampled site is
  re-checked. It is seeded and its sizes are fixed in that file.
- **F10** is recorded UNTESTED (test defective) wherever its result appears. The stride-decimation reading of
  the legacy q = K artefact is filed under `OPEN_LEADS.md`.
- **E0 PLL bias.** The stated reason for abandoning the real PLL (§6.5, "adds ~0.13 KS toward GOE") is
  UNVERIFIED, because the comparison used different zero sets per band (the 2π window mismatch, Task 0). Filed
  under `OPEN_LEADS.md`, to revisit after the v2 gates pass.
- **909 Hz QPO** (`EPISTEMIC_STATE.md`, "GRB 230307A 909 Hz QPO (Chen 2025) — substantive fail"): in the
  ledger it is NON-EVIDENCE, not a fail (`sweep/VERIFIED.md` V6).

## 2026-10-17: after the tier-B close-out (ARSv2 `b148044`)

Filed verbatim:

> Apply the linking amendment, then start Task 1.

**Operational reading:**
- The amendment proposed in `sweep/tierB/RESULTS.md` is PATTERNS.md **A8**. Under it, a tier-B F17 SHAPE site
  whose enclosing scope is `<module>` (an import-path or root change at file level) links to **every** traced
  function, unfolding or script dep in that file at the pinned blob, not only to script-level deps.
- Scope is F17 only, which is what was proposed. The other unlinked tier-B pairs (F08 2, F13 4, F16 2,
  F09 17) are function-level mismatches, not file-level shapes, and stay under the sealed rule.
- Then Task 1.

## 2026-10-18: round 56 (grid anchoring)

Filed verbatim:

> Grid-anchoring sibling sweep. Add an "anchoring/origin" defect family to Task 0b. Grep for windowed or gridded
> statistics whose window origin is tied to the data: specarith Stage 1/2 block pair sums, legacy Σ²/Fano/count
> statistics, and any floor((x − x0)/L) patterns. Test each with an origin-shift red path: the same data at grid
> offsets u ∈ [0, 1) must give the same statistic within SE. Failures are flagged in the ledger.
>
> Engine v2 spec. Add G1b, an origin/translation-invariance gate: outputs must not depend on the grid origin or
> the window phase unless declared, in the same way G1 tests units. The calibrator for any windowed statistic
> must reproduce the real data's anchoring, or the estimator must average over it.

**Operational reading:** family F22 (PATTERNS.md A9), legacy sweep in `sweep/anchoring/` (the specarith items are
handled in the specarith session); ledger flag `F22_anchoring`; gate G1b in ENGINE_V2_SPEC §10 (D9).


## 2026-10-18: round 57 (the five untestable Σ² sites; recalibrated offset test)

Filed verbatim:

> The five untestable Σ² sites.
> Ledger: flag every claim traced through rigidgate and lcap as "F22-suspected (untestable at the frozen
> commit)". The flag stays until a test clears it.
> Make them testable: load the imported live-tree modules at their frozen-commit versions inside the test
> harness, without editing the live tree, then rerun the origin-shift test.
> Recalibrate the offset test.
> RED means the maximum shift across offsets exceeds the 99th percentile of that maximum under
> translation-invariant nulls (Poisson, and CUE with random rotation). Match each site's window length and
> sample size.
> Re-grade all 36 testable sites under this rule, including the 7 marginal ones.
> Record that the witness move to L = 10 was post-hoc, made on synthetic controls only.
> The G1b requirement to average over phase for L ≤ 3 stays.

**Operational reading:**
- **Ledger first.** `ledger/f22_suspected.py` raises the flag `F22_suspected` ("F22-suspected (untestable at the
  frozen commit)", SESSION grade) on every claim with a traced code dependency under `rigidgate/` or `lcap/`,
  before any new test runs. It is lifted only by the clearing rule in that file, read from the T22 summary: every
  F22 SHAPE site at the pin under `rigidgate/` or `lcap/` must have a result under the recalibrated rule (A9.4)
  that is not RED, with a clean frozen-commit import audit.
- **Frozen imports.** T22 serves every legacy module a site imports from the blobs of the pin `fe9176617e13`
  (a meta-path finder), whatever directory the site puts on `sys.path`; the import audit checks every loaded
  legacy module's path and blob sha against the pin and fails closed. The live tree is not read for code and
  not edited.
- **Recalibrated rule** (PATTERNS.md A9.4, ENGINE_V2_SPEC D10), committed before the re-grade: the statistic is
  the per-realization maximum shift over the offsets; the threshold is the larger of the two nulls' 99th
  percentiles of that maximum (Poisson, CUE with a random rotation per sample), at the site's own window lengths
  and n = 1,600. All testable sites are re-graded under it, old grade → new grade.
- **Records.** PATTERNS.md A9.4 and ENGINE_V2_SPEC D10 state that the L = 10 witness move (A9.3) was post hoc,
  made after seeing the L = 3 void, on synthetic controls only. G1b keeps its requirement that windows of
  L ≤ 3 average over the phase.

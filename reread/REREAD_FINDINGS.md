# REREAD_FINDINGS (brief Task 3)

## H1: per-unit OSI ↔ ks_gue_med (Allen V1, 12 sessions). Read 2026-10-29 under reread/H1_RULE.md (+ Amendments 1, 2)

**Provenance.**
- Engine sealed: `engine-v2-seal`, gates/SEAL.json, plus gates/SEAL_AMENDMENTS.json (one read-only accessor).
- Rule committed at `ddd0145`, Amendment 1 at `addbb8f`, Amendment 2 at `4b372a6`.
- Pinned environment: python 3.12.3, numpy 2.4.4, scipy 1.17.1, on the workstation.
- **The double read is bit-identical** across 953 output files (`reread/results/H1/result.json`).
- A2 was **not run**: its calibration cost, about 3,150 CPU-h, waits for Will (Amendment 2).

| arm | change from the previous arm | meta-fixed ρ(stat, OSI \| rate) | bootstrap 95% CI | sessions ρ > 0 | holds |
|---|---|---|---|---|---|
| A0 | — (legacy reproduction; 939/939 units exact) | **+0.363** | [+0.303, +0.425] | 12/12 | yes |
| A0b | data handling: within-presentation spacings only, no stitch, no stride | **+0.083** | [+0.022, +0.146] | 9/12 | yes (at the 9/12 minimum) |
| A1 | unfolding: PSTH leave-one-presentation-out, KS of the literal spacings | **−0.267** | [−0.324, −0.195] | 0/12 | **no** |
| A1r (declared diagnostic) | A1 renormalised to unit mean | −0.089 | [−0.149, −0.020] | 3/12 | no |

**Verdict under the committed rule.**
- The re-scoped H1 ("orientation selectivity ↔ local spacing shape") **stops holding at A1. Attribution: unfolding.**
- It is not "unfolding: scale normalisation" (Amendment 1): A1r does not hold either.

**What the arms show.**
- **About 77% of the legacy association is data handling.** Removing the stitched spacings and the stride
  decimation (A0 → A0b) takes ρ from +0.363 to +0.083. What survives holds only at the minimum sign agreement.
- **Under the PSTH unfold the association reverses sign** (−0.267; −0.089 renormalised), negative in 12/12 sessions.
- Secondary partial on CV2 (descriptive): +0.466 in A0, +0.023 in A0b, +0.015 in A1. The legacy statistic tracked
  CV2-type burstiness; the within-presentation statistics do not.

**Caveats that bound the A1 reading (stated before any successor rule).**
- **Scale.** PSTH-unfolded spacings average 2.4–6.2% below 1 on synthetic trains, more under modulation
  (`results/H1/a1_scale_characterisation.json`). A1r removes the scale and still reads negative, so the sign is not
  scale alone. The magnitude drops by about two thirds.
- **Residual modulation.** The PSTH kernel (20 pooled events) does not track the 15 Hz TF modulation. On synthetic
  modulated trains a KS residual of 0.025–0.046 remains, against about 0.01 at constant rate.
  - Residual rate modulation that scales with tuning strength could produce an OSI-dependent KS shift of either sign.
  - The negative A1 sign is therefore **not** read as "selective units are more GUE-like". It is read as: the legacy
    positive association does not survive removing the stimulus-driven rate structure.
- **A2** (spectra under the engine) is not read, so there is no engine-level statement yet.
- The mechanistic report (segment-averaged S per OSI tercile; protocol lines) waits for A2's calibration and the
  protocol-line accessor's display.

**Ledger (Will 2026-10-29): H1 → not supported** (`ledger/reread_import.py`, grade TEST). The wording is Will's: "legacy
ρ = +0.363 reproduces exactly (A0, 939/939); mostly data handling (A0b +0.083 without stitched spacings or stride);
does not survive the PSTH unfold (A1 −0.267, A1r −0.089). Sign under the unfold not interpreted: the unfold does not
track the 15 Hz modulation."

### H1 A2: per-segment template equivalence check (2026-10-29): PASS
`reread/results/H1/a2_equivalence/result.json`. The criteria were committed at 3457972 before the run; the witness
harness fix is at 7b72b83.
- All 4 cells pass (GOE and GUE × 600×35 and 300×60 segments, R = 400).
  - Worst-bin |z| ranges 1.74–3.09, against a simultaneous limit of 3.98.
  - Distance KS p ranges 0.52–0.94.
  - The q99 radius differences are well within 3 × SE.
- **The witness fires in all 4 cells.** The edge-of-matrix construction fails at |z| ≈ 26 and KS p ≈ 10⁻⁵⁴, so
  the check discriminates.
- 225 of about 240,000 GOE segment matrices at 600×35 were redrawn for the unfold's radius guard; this is disclosed.
- **The per-segment construction is equivalent to the exact one for A2's segment-averaged binned S.** A2 may use it
  (Will 2026-10-29). Its cost is 6.1 CPU-h per readable unit, so **A2 still waits for Will's budget call** (≈ 900
  CPU-h for the shared design, ≈ 610 with 4 strata per session).

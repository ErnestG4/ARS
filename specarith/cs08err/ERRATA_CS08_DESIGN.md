# CS08 errata packet: design (committed before any support is computed)

**Brief.** Will's "CC brief B: Conrey–Snaith errata packet" (2026-11-09), filed verbatim in
`../ph2/PH2_DECISIONS_2026-10-07.md`. Nothing is sent by this session.

**The repo's record** (`../cs4/CS08_ERRATUM.md`), used as the starting point:
- **E1, A*'s local factor.** Printed p^{−Σ}(1 + T₁ + T₂); derived p^{−Σ}(1 − T₁ − T₂).
- **E2, the sign of J*({a},{b₁,b₂,b₃})'s prime-sum term.** Printed −Σ_p; derived +Σ_p.
- (B₄'s parenthesis is a typo, partly fixed in the journal, and is not part of the packet.)

## Status labels (provisional)

No "map doc" with a status-label vocabulary exists in the repo. I searched specarith, the ARS tree and `audit/00-map.md`;
none matches the brief's "Derived, unchecked". Until Will supplies the map doc, the packet uses these labels. They are
taken from the brief's own wording and will be renamed to the map doc's on receipt.

| Label | Meaning |
|---|---|
| **Derived, unchecked** | Rests only on the repo's own derivation. |
| **Supported (k/3)** | k of the three Step 2 supports hold, and the blind re-derivation is one of them. |
| **ESTABLISHED** | Supported (≥ 2/3), with the blind re-derivation among them, and Step 1.4 shown (inconsistent with another equation of the paper under its own conventions). |
| **Convention-dependent (C)** | "Sign differs from our derivation under convention C". |
| **NOT ESTABLISHED** | Fewer than 2 of 3 supports hold. Left out of the note. |
| **Already corrected in X** | A later source already prints the corrected sign. |
| **Located (checked)** | A fact about the printed text, checked in the named file. |
| **Search (negative)** | Searched and nothing found. Not proof of absence. |

## Step 1 (what is claimed)

1. **Versions and equation numbers.** arXiv 0803.2795 v1 (PDF sha256 02611191…, e-print 4f627757…) and the journal
   CNTP 2(3) 477–536 (PDF decd4a26…). Located this session with pypdf (the scoping step), and to be re-quoted in the
   packet:
   - E2: v1 eq. (202), p. 41; journal eq. (5.36), printed p. 531.
   - E1: v1 eqs. (206), p. 42 (§5.6) and (211), p. 43 (§5.7); journal eqs. (5.40), p. 532 and (5.45), p. 533.
   - arXiv versions are re-checked on the abstract page, and the absence of v2 is recorded.
2. **Quotes.** The smallest fragments, taken from `CS08_ERRATUM.md` §1.1 and §4.0, re-checked against both PDFs.
3. **Existing correction.** A literature agent, fresh context, web access. It searches:
   - later arXiv versions;
   - a CNTP erratum or corrigendum;
   - the authors' later papers (cs14 "In support of n-correlation", arXiv:1212.5537, is cached);
   - papers that restate the n = 4 ζ formula or A*, through CS08's citations (43 by title in NEXT_ORDER_LIT §(c)).
   - For each source it reports whether it restates either term, and with which sign.
4. **Convention.** A table per erratum of every definition the sign depends on, with the paper's line or equation:
   z_p, Z_p, 𝒜_{p,θ} and e(θ); the ratios formula ℛ and the sets S, T; the definition of J as mixed derivatives and
   J = J* in the stated region; the X_t → e^{−ℓ(…)} approximation; how R_n is assembled from J* with the signs of the
   arguments ±ix; and the indexing of the prime sum.
   - **E1.** The printed factor's large-p limit is computed under each of the 16 sign relabelings of (a₁, a₂, b₁, b₂). If
     no relabeling makes it tend to 1, convention is ruled out for E1.
   - **E2.** The other parts of J*({a},{b₁,b₂,b₃}) (the three W₁ terms), and J₁₁, J₁₂ and J₂₂, all match the paper's
     definition under one set of conventions (check_ratios_j). No convention flips a single term inside one J*.

## Step 2 (three supports per erratum)

### S1. Blind re-derivation (two fresh-context agents, one per erratum)
- **Input.** A scratch directory holding only:
  - the paper's general theory, LaTeX lines 1380–2372 of the v1 source (sha256 2a883ed0…);
  - a task file.
  - The examples sections (lines 2372 onward) are left out. They contain the printed J₁₃ and A* and the §5.7 list,
    and the n = 2, 3 examples whose signs could anchor a guess.
- **Tasks.**
  - E1: derive, in closed form, the local factor at p of the arithmetic factor in the S = A, T = B term of
    ℛ_ζ(A, B; A, B) for |A| = |B| = 2.
  - E2: derive J_{ζ,t}({a},{b₁,b₂,b₃}) completely.
  - Neither task names a sign or a term, or says what the repo believes. Each agent also evaluates its own closed form
    at fixed test points that I set, for p ≤ 7.
- **Isolation.** By instruction: do not read anything outside the scratch directory, and no web. The isolation is an
  instruction, not enforced.
- **Recording.** Each report is committed verbatim before any comparison. Then, and only then, its numbers are compared
  with the printed and corrected forms at the same points.
- **Holds** iff the agent's form agrees with the proposed sign and disagrees with the printed one (relative 1e-8).
- **Fails** if it agrees with the printed sign. **Inconclusive** if it agrees with neither, which counts as not holding.

### S2. Numerical discrimination against zero data (E2), with a model-only power stage first

**Data.** Odlyzko `zeros6` (sha256 2ef7b752…, 2,001,052 zeros), restricted to γ ≥ 10⁴ (ℓ from 7.4 to 12.1,
about 1.99M zeros). Unfolded with the smooth Riemann–von Mangoldt count. The model is evaluated at the zero-weighted ℓ
of 8 ℓ-bands, as in route (a). The model is CS08's ρ₄ through `route_a_zeta.rho` on `cs4fast.FastZeta` (p ≤ 10⁵),
corrected; the printed variant flips S13.

**Scoping** (model only, already run, no zeros read). Δρ₄ = ρ₄(printed) − ρ₄(corrected) is about 1e-4 everywhere
(ℓ = 9 and 11.5). Near a coincidence, ρ₄(corrected) ≈ 1e-6 while ρ₄(printed) ≈ −1.6e-4 (y = 0.1, (a, b) = (0.45, 0.9),
ℓ = 9). Elsewhere Δρ₄/ρ₄ ≈ 1e-3. Power is therefore not assumed.

**Statistics** (both evaluated on the model first):
- **R-coinc.** Counts of ordered quadruples with x₂ − x₁ ∈ (0, δ] and x₃ − x₁, x₄ − x₁ in boxes.
  - Candidate grid: δ ∈ {0.05, 0.1, 0.2, 0.3}; boxes of side 0.2 tiling [0.2, 3.0]²; cells with Δ < 0 in every band are
    merged into one region per δ.
  - Expected counts: E_M = Σ_bands N_band ∫ρ₄^M, by Gauss–Legendre quadrature (6³ nodes per cell).
- **R-match.** Σ over cells of sign(∫Δ)·count, over all cells of side 0.1 in [0, W]³ (ordered, W = 4). Expectation as
  above.

**Noise model for power.** Unfolded CUE spectra (N = 2000, 1000 matrices, seeded) run through the same statistic give
the variance inflation over Poisson, κ. SE = max(1, √(κ·E_c)).

**Power gate.** Separation = |E_p − E_c|/SE, model only. Data are opened only for the single statistic with the largest
separation, and only if that separation is ≥ 3. If no candidate reaches 3, S2 for E2 is recorded **FAILED
(underpowered)** without reading the zeros. The choice is fixed by this rule before the data are read.

**Readout** (data read once). z_c = (O − E_c)/SE_obs and z_p = (O − E_p)/SE_obs, where SE_obs comes from 20 contiguous
blocks of zeros. **Holds** iff |z_c| < 3 and |z_p| ≥ 3. **Fails** if |z_p| < 3, or if |z_c| ≥ 3 (the corrected form is
also rejected).

**E_c < 0.** If the corrected expectation of a candidate is negative (the caveat under S3), that candidate is dropped
from the gate.

**Control.** The same statistic family restricted to cells with |E_p − E_c| < 0.1·SE (the forms agree there). The data
must match both, |z| < 3. If the control fails, the model is not accurate at these heights and S2 is void.

**Band error.** The model is also evaluated at each band's edges. If the band approximation moves E by more than SE/3,
the band count is doubled before the gate.

### S2 for E1
- The printed A* product has no finite value: log|∏_{p≤P}| = +26.6, +97.6, +1095.9 and +7059.1 at P = 10², 10³, 10⁴ and
  10⁵ (scoping, one configuration). The corrected product is 1.384 at every P.
- A data comparison would be degenerate. S2 for E1 is recorded as **degenerate (printed form has no value)** and is not
  counted as a support. E1 then needs S1 and S3 to hold.

### S3. Internal consistency
- **E1: the Euler factor.**
  - In its statement of the ratios conjecture, the paper requires 𝒜 to be an absolutely convergent Euler product near
    the origin.
  - The printed local factor tends to 2p^{−Σ} − 1, of modulus ≠ 1 for generic imaginary shifts, so the product diverges.
    The corrected factor tends to 1.
  - This is shown analytically and numerically under all 16 sign relabelings (Step 1.4).
- **E2: positivity.**
  - The paper defines R_{ζ,t,4} through Σ over distinct zeros of f(γ₁…γ₄) = ∫R f + O(T^{1/2+ε}). For f ≥ 0, the left
    side is ≥ 0.
  - If R_{ζ,t,4} < 0 on an open set at every large ℓ, then for f ≥ 0 supported there the main term is about
    −T/poly(log T), which exceeds the error term: a contradiction.
  - The probe evaluates printed and corrected ρ₄ on a near-coincidence grid at ℓ = 8, 12, 16, 20 and 30.
  - **Scoping caveat** (model only). The *corrected* ρ₄ is also slightly negative near coincidence at ℓ = 9: −1.6e-6
    at y = 0.1, against −1.6e-4 printed. The value is stable from p ≤ 10⁴ to 10⁵, and the evaluator's error there is
    ≤ 3e-10 (diag_coinc). CS08's formula is asymptotic, so this alone settles nothing.
  - **Holds** iff:
    - the printed minimum is < −10·floor at every ℓ ∈ {12, 16, 20, 30}; and
    - the corrected minimum is ≥ −floor at ℓ ∈ {16, 20, 30};
    - where floor is the evaluator's error on the grid, measured against cs4ref (30 digits) at its worst 10 nodes.
  - If the corrected form is also negative at large ℓ, positivity does not discriminate, and S3 for E2 **fails**.
  - The vanishing at coincidence is reported beside this, but is not used as the argument: distinctness alone does not
    force it.

## Step 3 (witness that must fail)
- **Plant.** One sign flip in a term the paper prints correctly. The candidates, fixed now (each confirmed against the
  definition by check_ratios_j):
  - B₂ inside W₁ of J₁₃;
  - Q in J₁₂;
  - B₄ in J₂₂;
  - B₃ inside W of J₂₂.
- **Rule.** On the statistic the power gate picked, the candidate whose model-only separation is closest to E2's, within
  [0.5×, 3×]. If none falls in that range, the smallest above 0.5×.
- **Read** with the same data pass. **Holds** iff the data reject the planted model (|z| ≥ 3). If not, S2 is void (the
  check has no power), as the brief says.
- If the power gate fails, the witness is not run: the check is already declared to have no power.

## Step 4 (deliverables, in `cs08err/`)
- `ERRATA_CS08.md`: one page, labelled.
- `cs08err_support2.py`. It reads zeros6 (pinned hash) and the model table produced on spot (pinned hash), counts the
  chosen statistic and prints the z's in about a minute. Only numpy and the repo's code.
- `NOTE_DRAFT.md`: ≤ 150 words. Nothing is sent.
- `SIGN_USES.md`: every place in the repo where either sign is used (code, docs, results), for one-pass propagation.

## Cost
- Agents: three, fresh context (one literature, two blind), each about 30–60 min.
- Model tables for the power gate:
  - R-coinc: 4 δ × 196 cells × 216 nodes × 8 bands ≈ 1.4M ρ₄ evaluations.
  - R-match at W = 4: 40³/6 ≈ 10.7k cells × 8 nodes × 8 bands ≈ 0.7M.
  - At about 2 ms per evaluation, ≈ 1.2 core-h. Run on spot through pueue (specarith-scored), 20 workers.
- CUE surrogates: a few core-minutes. Data pass: minutes.
- Stop rule: a run stops if its CPU exceeds 1.5× its estimate. That launch is reported and not resumed without Will.

## Correction (2026-11-09, after the S3-E1 run; wording only, the computation is unchanged)
- S3 for E1 above says the paper requires 𝒜 to be an absolutely convergent Euler product. **It does not say so.** The
  v1 source contains no "converg".
- The argument is restated on a limit inside the paper. By eqs. (Azeta) and (Aptheta), the local factor is
  Z_p(B⁻, A⁻; A, B)·∫₀¹ 𝒜_{p,θ} dθ.
  - Every factor of it, z_p(1 + x + y)^{±1} and z_{p,±θ}(½ + x)^{±1}, tends to 1 as p → ∞, uniformly in θ, for
    small shifts. So the paper's own definition tends to 1.
  - The printed closed form tends to 2p^{−Σ} − 1, which is the limit the run checked.
- The pass rule and the computation (`s3_internal.py e1`) are as committed. The statement about convergence is replaced
  by this limit.

## Amendment 1 (2026-11-09, before any power-stage or S3-E2 computation): cost

**The cost estimate was wrong.**
- The committed estimate assumed about 2 ms per ρ₄ evaluation. A timing-only smoke test (no values printed) measured
  **1.1 s per point** at p ≤ 10⁵ (200 points in 225 s), and 48 s per cs4ref node at p ≤ 10⁴.
- As committed, the power stage would cost about 640 core-h rather than 1.2, and the S3-E2 grid about 8 core-h.
- Neither has been run. They are changed as follows. The logic of the gate and the pass rules are unchanged.

**Δρ₄ is computed directly** (`deltalib.py`).
- In `cs4fast.FastZeta.J13p` the S13 piece has zero phase. So Δρ₄ = −2·Σ S13(singleton; triple)/ℓ⁴ over the eight
  (1,3) and (3,1) index terms.
- It agrees with the full printed-minus-corrected difference to 6e-13 relative (3 points, ℓ = 9, p ≤ 10⁴), at about
  2 ms per point. It is used at p ≤ 10⁵.

**Power gate.**
- E_p − E_c = Σ N_band ∫Δρ₄ is exact (deltalib).
- For the SE only, E_c is replaced by the sine-kernel ρ₄ (`route_a_zeta.sine_rho`) as a proxy. This is a design-time
  approximation.
- Bands: 8 equal-count bands of t ∈ [10⁴, 1 132 490.66], from the smooth count N(t) = (t/2π)·log(t/2πe) + 7/8. Model
  at each band's zero-weighted t. No zero is read.
- **R-coinc** cells:
  - offsets u, v ∈ [0.4, 3.0] in boxes of side 0.2: 13 boxes, 91 cells with i < j and 13 diagonal cells (u < v, by
    halving the symmetric square);
  - y = x₂ − x₁ ∈ (0, δ], δ ∈ {0.05, 0.1, 0.2, 0.3};
  - 6³ Gauss–Legendre nodes per cell.
  - Candidates: R⁻(δ) (cells with ΔE < 0 in every band) and R⁺(δ) (> 0 in every band). That makes 8 candidates.
- **R-match** as committed (W = 4, cells of side 0.1, 8 nodes per cell, the weight sign(ΣΔE)).
- **κ** from CUE_500, 4000 Haar matrices, seeded (2·10⁶ points, matching the data size): κ = var/mean of each
  candidate's count over matrices. This replaces CUE_2000 × 1000 at the same total size.
- If the best separation is ≥ 3, the corrected E_c is computed exactly for that statistic only, by the full model at
  p ≤ 10⁴ with the truncation check below, together with its control and witness. The data are read after that.

**S3-E2.** Corrected ρ₄ by the full model at p ≤ 10⁴. Printed = corrected + Δρ₄ (deltalib, same p). The floor is the
larger of:
- the evaluator error (fast vs cs4ref at the 10 smallest-|ρ| nodes per ℓ, as committed);
- the truncation change (corrected at p ≤ 10⁵ vs p ≤ 10⁴, at 50 seeded grid nodes per ℓ).

**Cost now.**
- S3-E2: 2527 points × 5 ℓ × 0.12 s ≈ 25 min, plus 50 references × 48 s ≈ 40 min, plus truncation 250 × 1.1 s ≈ 5 min:
  about 1.2 core-h, on spot.
- Power gate: Δ on about 0.8M nodes × 2 ms ≈ 0.45 core-h; sine proxy negligible; CUE 4000 × 0.15 s ≈ 10 min.
- Stop rule as committed: 1.5× each estimate.
- **Count correction to Amendment 1** (before the run). 13 boxes give 91 R-coinc cells in all: 78 with i < j and 13
  diagonal. Amendment 1 wrote "91 cells with i < j and 13 diagonal"; the code uses 91 in all.
- The CUE timing is 1.1 s per CUE_500 matrix on spot, single-threaded, so 4000 matrices on 8 processes take about
  10 min.

## Stage 1 outcome (2026-11-09): halted by the stop rule; S3-E2 run defective

Pueue 4702 ran on spot from 14:41 to 17:33 PST. The record is in `results/stage1_halted/`.

**Power model: stopped by the stop rule; not resumed without Will.**
- At 17:33 the model stage had used about 15 core-h (4 workers at 2 h 51 m of CPU, 4 at 1 h 0 m). The estimate was
  0.45 core-h, so the rule's limit was 0.7.
- The rule was not enforced at 0.7 core-h. The completion watcher read status.txt only, never CPU; that is this
  session's lapse. The run was killed (`pueue kill 4702`, our task only) when the overrun was seen.
- **Cause of the overrun.**
  - Amendment 1's 2 ms per Δρ₄ point was timed at p ≤ 10⁴, and the gate uses p ≤ 10⁵.
  - A timing-only check (2000 points, local, no values printed) gives 3.2 ms per point at p ≤ 10⁴ and 31 ms at 10⁵.
  - The node count is 1.26M (R-coinc 4 δ × 8 bands × 91 × 216, plus R-match 8 × 9880 × 8), not 0.8M.
  - That gives about 11 core-h locally, and more on the loaded spot VM.
- No model.json, CUE or gate output exists. **S2-E2 is not evaluated**: the gate was not computed, no zero was read,
  and the witness was not run.
- A full rerun is about 15 core-h at p ≤ 10⁵, or about 1 core-h at p ≤ 10⁴. The second would need an amendment and a
  check that truncating at 10⁴ does not move the separations. This is Will's call.

**S3-E2: completed, but defective; the committed rule is not evaluated.**
- All five ℓ finished. Each took about 2600 s, about 3.6 core-h in all against 1.2 estimated. This is also over the
  stop rule, though it finished before the overrun was seen.
- **Defect 1, coincident nodes.**
  - The grid (0, y, a, b) includes y = a = 0.2, which puts two nodes at the same place. ζ(s) is then evaluated at
    s = 1 (zeta_em.py divide warnings), giving NaN.
  - `np.min` returns NaN, so printed_min and corrected_min are NaN at every ℓ. The NaN is in the corrected ρ₄; Δρ₄ is
    finite at those points.
  - The local check at ℓ = 12 (`nan_locations.json`) finds the non-finite points to be exactly the y = a points. The
    set depends only on the grid, but only ℓ = 12 was checked.
- **Defect 2, the floor.** At ℓ = 16 and 20 the truncation sample hit a NaN point. Python's `max(x, nan)` returns x, so
  the floor silently omitted the truncation term there.
- **Read after the fact, not counted.** These numbers were seen when the JSONs were opened.
  - Printed ρ₄ < −10·floor on a fraction 0.07, 0.14, 0.19, 0.19 and 0.00 of the grid at ℓ = 8, 12, 16, 20 and 30.
  - Corrected ρ₄ < −floor on 0.075 at ℓ = 8, and 0 at the other ℓ.
  - At ℓ = 30 no finite point meets the committed printed clause (printed min < −10·floor). A rerun that only removes
    the coincident points would therefore very probably fail the rule as committed, at ℓ = 30.
  - Changing the ℓ set or the factor 10 now would be post hoc, since these fractions have been seen.
- S3-E2 is recorded as **not evaluated (run defective)**. It is not FAILED, because the rule could not be applied as
  committed. It is not a support.

**Consequence for the packet.**
- E2 has 1 of 3 supports (S1). By the brief it is **NOT ESTABLISHED** and is left out of the note.
- E1 is unaffected (S1 and S3 hold; S2 is degenerate).

## S2-E2 rerun (Will 2026-11-14): prepared, not launched; the measured cost exceeds the approved one

- **Will:** "run the 15 core-h version, unamended, with the CPU watcher." The computation is the committed one,
  unchanged (`s2_power.py`, the same hashes). S3-E2 is not rerun.
- **New launcher** `run_cs08err_s2_spot.sh LIMIT_CORE_H` (model → cue → gate only) and `queue_cs08err_s2_pueue.sh`.
- **`cpu_watch.py`** executes the stop rule: Σ(utime + stime + cutime + cstime) over the launcher's live tree every
  30 s; above the limit it writes STOPPED to status.txt and kills that tree only. `--selftest` is its red path.
- **Cost, measured on spot before launching** (timing only): Δρ₄ at p ≤ 10⁵ costs 123 ms of CPU per point (1000
  points, spot load ≈ 10 with the PLL viz sweeper running), against 31 ms on the workstation.
  - At 1.26M nodes that is about 43 core-h for the model, plus about 1.2 core-h for CUE.
  - So "the 15 core-h version" is about 44 core-h on spot. It is not launched; the limit is Will's to set.
  - A pinned re-time on a quiet spot runs after the L18 benchmark (fn1/run_l18_bench.sh), in the same window.

## S3-E2 ruled FAILED (Will 2026-11-14)
- Will: "no patch. Send its definition and the ℓ = 30 failure. Report it as failed unless the check itself is shown to
  be wrong." Recorded in `results/s3_e2.json` by `s3e2_record.py`, from the stage-1 files with nothing recomputed.
- The failing clause: printed min < −10·floor at ℓ = 30. The floor there is 1.85e-6 (the truncation term; the
  evaluator error is 2.3e-10). No finite point of 2499 is below −1.85e-5.
- Not shown wrong: the two known defects (NaN at the 28 coincident points; the floor at ℓ = 16 and 20) do not touch the
  ℓ = 30 clause on the finite points.
- E2 now has S1 holding and S3 failed; S2 is pending. It can reach 2/3 only if S2 holds.

## S2-E2 cost re-measured on a quiet spot (2026-11-14 21:2x PST; fn1/results/l18bench/delta_retime.txt)
- Δρ₄ at p ≤ 10⁵ costs 24.7 ms CPU per point on a quiet spot (pinned, 1000 points), against 123 ms under load ≈ 10.
- At 1.26M nodes that is about 8.6 core-h for the model, plus about 1 core-h for CUE. With 8 workers the critical path
  is the R-match chunks (2 jobs × 79k nodes), about 1.8 h wall, if spot stays quiet.
- Under load the cost can be up to 5× higher (about 44 core-h at load ≈ 10). Will's limit of 66 core-h covers that.
  The committed stop rule at the quiet estimate would be 1.5 × 9.6 ≈ 14 core-h. Which limit applies is Will's call.

## S2-E2 rerun outcome (pueue 6248, 2026-11-14 23:17 → 2026-11-15 01:11 PST): gate FAILED (underpowered)
- Launched at Will's limit of 66 core-h, on a spot Will had cleared. All stages rc 0. It used 10.2 core-h (user 471 min
  + system 143 min) in 6787 s wall: 1.06× the quiet estimate of 9.6. cpu_watch.py counted all 11 processes throughout.
- Gate: the best of the nine committed statistics is R-coinc⁺(δ = 0.05) with separation 1.42 (|ΔE| 31.6 against SE
  22.2, κ 1.70). The others are 0.32–1.02. The threshold is 3.
- As committed: **S2 for E2 is FAILED (underpowered)**. The zeros were not read, and the witness is not run.
- E2 ends with S1 holding and S2 and S3 failed: 1 of 3, NOT ESTABLISHED, left out of the note.
- Note: system time was 23% of the CPU here too (see fn1/L18_BENCH_NOTES.md).

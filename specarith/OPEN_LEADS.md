# specarith — open leads (descriptive; no verdicts)

Listed together at Will's instruction (2026-10-08), **not merged**: each was found on its own data with its own
statistic, and any connection between them is a hypothesis for a future sealed test, not a finding.

## L1 — low-height excess of the gap ratio ⟨r̃⟩ above GUE
- First 3·10⁴ zeros: ⟨r̃⟩ = 0.6129 (thirds 0.6147 / 0.6121 / 0.6120), **+8.5 SD** above the matched-size GUE band
  (W = 3·10⁴, mean 0.59991, SD 0.00153; `ph6/results/preread61/redpaths61.json`).
- Earlier, independently: ARS-RH Phase 1 resolved the same excess and its fall with height (+0.012 at γ ≈ 5·10³,
  +0.008 at 3.7·10⁴, +0.006 at 1.4·10⁵ against the surmise reference; +0.003 more against large N —
  `arsrh/PHASE1_FINDINGS.md` and its 2026-10-08 erratum).
- Context: Nishigaki (2025) finds the ⟨r̃⟩ CUE_N correction O(N⁻⁴) (the O(N⁻²) term cancels) and the ζ deviation
  ∝ N_e^{−3.08} (fitted) — `ph2/lit/NEXT_ORDER_LIT.md` §2.4.

## L2 — Phase 2: the zeros' spacing law sits closer to the sine kernel than CUE(N_eff) predicts
- κ̂ > 1 in all 8 resolvable bins, falling with height (SECONDARY 1.21 → 1.045 for N_eff 2.3 → 5.1); post hoc,
  (κ̂ − 1)·N_eff² ≈ const (SECONDARY 1.14–1.33); κ̂ depends on the fit window; against exact CUE(N_eff) the zeros move
  the other way from CUE's own higher-order terms (PRIMARY) — `ph2/PH2_FINDINGS.md` §3–§4,
  `ph2/results/run/CUE_EXACT_COMPARE.md`. Below N_eff = 2 (descriptive): κ̂ keeps rising as N_eff falls
  (`ph2/results/lowheight/LOWHEIGHT.md`).

## L3 — CS08's long-range four-point connected function does not decay (descriptive; twenty-fourth round)
- The assembled non-oscillating long-range C(r) of the Stage 2 statistic (pair bump (0.5, 0.3)) is almost periodic,
  with RMS 0.053 constant from r ≈ 20 to 4.8·10⁴ spacings at ℓ = 16.50. Its 2000-spacing block means are ±5·10⁻⁵. Only
  the sine-kernel part decays. Source: `cs4/diag_wincov_edge.py`, `cs4/GS_ZETA_RESULTS.md` §5.
- **Unchanged by CS08's J₁₃ sign erratum** (`cs4/CS08_ERRATUM.md` §4.1), which was in the code that computed C(r).
  - The correction has Bohr mean 0, so C(r)'s constant part c∞ is untouched.
  - **Recomputed with the fix** (2026-10-12, `cs4/results/gs_zeta_fix4/`): the RMS of the assembled C(r) on
    [4.7·10⁴, 4.8·10⁴] moves by +1.5e-6 to +5.4e-6 across the five F2 heights, about 1e-4 of its value. At
    ℓ = 16.50 it goes from 0.052643 to 0.052648.
  - Pointwise bound: ≤ 2.8e-4. The statement above (almost periodic, RMS constant out to 4.8·10⁴) stands.

## L4 — neighbouring windows of the zeros are anti-correlated; GUE's are not (seen data; descriptive)
- Lag-1 correlation of the tapered window sums (b = 100, centres 3b apart):
  - F1, all six bins: −0.03 to −0.04 (n ≈ 2·10⁴ each; about 5σ per bin);
  - Stage 1 GUE: ≈ 0;
  - CS08's prediction: −0.031 to −0.034.
- Source: `cs4/diag_f1_wincorr.py`, `cs4/results/diag_wincov/`. Not a test: F1 is seen data.

## L5 — does CS08 explain Coram–Diaconis's lag-1 anti-correlation (−0.2)?
- CD (2000 report; `ph2s/lit/PAIRSUM_VARIANCE_LIT.md` §1.8) found −0.2 between consecutive blocks' values of
  |Σ_j e^{iθ_j}|². Their blocks are n = 42 zeros, sharp and adjacent, each rescaled to its own length.
- To do: the theory's ρ₁ in their configuration, with the per-block-rescaling effect measured separately on GUE
  (Will's caution: rescaling alone anti-correlates neighbours in any rigid sequence). If the GUE part accounts for
  −0.2, CS08's arithmetic part is what is left to compare.
- **First step done (2026-10-10, descriptive; F1 is seen data): `ph2s2/cd_lag1.py`, `ph2s2/results/cd_lag1/`.**
  - **GUE does not do it.** On the Stage 1 GUE sequences (16 × 10⁶ unfolded levels, a long rigid sine-kernel
    sequence), CD's construction with own-length wrapping gives ρ₁ = +0.00 to +0.04 for every n = 4…64 (SE ≈ 0.002).
    Unit-length wrapping gives +0.01. So per-block rescaling plus rigidity does **not** produce −0.2.
  - **The zeros do.** On F1 with CD's rule n = ⌊ℓ⌋, ρ₁ = −0.23 to −0.27 in all six bins (SE 0.0017), against CD's
    −0.2 ± 0.03 at ℓ ≈ 42.
  - **ρ₁ is a function of u = ℓ/n alone.** u is the frequency, in t, that the block-scale mode e^{2πiΔ/n} probes; the
    block is one period, 2π/u in t. F1b (ℓ = 15.47) and F1x (ℓ = 22.10) fall on one curve:

    | u | ≈ 1.0 | ≈ 0.7 | ≈ 0.55 | ≈ 0.45 | ≈ 0.38 | ≈ 0.35 |
    |---|---|---|---|---|---|---|
    | ρ₁ | −0.24 to −0.26 | −0.32 to −0.37 (minimum) | ≈ 0 | +0.55 (peak) | ≈ 0 | +0.2 (second peak) |

    At n = 42 on F1 (u ≈ 0.35–0.53) it therefore swings from +0.10 to +0.54.
  - **Bearing on the twenty-second-round novelty wording:** it said CD's −0.2 "may be a generic rigidity effect".
    **Revised (Will, twenty-fifth round; recorded as a correction):** "not explained by GUE-level rigidity (GUE gives
    ≈ 0 under the same construction); an arithmetic origin is conjectured (possibly prime 2) and not yet tested."
  - **Still to do:** the theory curve ρ₁(u) from CS08 (or the explicit formula) in CD's configuration.
  - **Scoping the theory curve (not started; for Will to prioritise).** Three obstacles:
    - **CS08's theorem does not cover CD's statistic as it stands.** It needs test functions holomorphic in a strip.
      CD's blocks are sharp, indexed by zero count (each starts at a zero, a Palm-type conditioning), and own-length
      wrapping makes W nonlinear in the zeros.
    - **The tractable neighbour:** blocks at fixed positions, unit wrapping, and a smooth taper w,
      Z_k = Σ_γ w(x_γ − kn) e^{2πi x_γ/n}. Its lag-1 Cov(|Z_k|², |Z_{k+1}|²) is a four-point integral of the same
      kind as Stage 2's (`cs4lr`), with the pair bump F replaced by e^{2πi(x₁ − x₂)/n}.
    - **Comparing the two needs the bridge.** That variant would first be measured on F1 next to CD's own
      construction, to check that it keeps the u-curve.
  - **Reading of the mechanism (a conjecture, not a check).** The mode e^{2πiΔ/n} probes frequency u in t. By the
    explicit formula, the prime powers m with log m near u contribute terms that are deterministic in the block position
    and rotate by 2π·log m/u from one block to the next. Their beats then set the sign of ρ₁. The minimum near
    u ≈ 0.7 sits at log 2 = 0.693. GUE has no such terms, which fits its ρ₁ ≈ 0.

## L6 — number-variance saturation from the existing bootstrap outputs (round 64; descriptive first)
- **Observation (`cs4/ROUTE_A_FINDINGS.md` §11).** In four places the zeros fluctuate less than the CUE null predicts:
  - route (a)'s GoF χ² is at the 18.5th percentile of its CUE calibration;
  - (A)'s between-file χ² is 0.6 on 2;
  - in the R₂ bins check the drift-removed bootstrap SD shrinks with block length;
  - the corrected (B)'s between-file χ² is at the 4th percentile of its CUE replicates.

  The CUE-floor SEs are therefore conservative for the zeros.
- **Lead:** compute Var_zeros/Var_CUE of block statistics as a function of block length, from bootstrap outputs that
  already exist. Examples are the per-segment SE_boot at 300/1000/3000/10000 in `cs4/results/b2_read/` against the
  calibration's mean SE_boot and SD, route (a)'s and (A)'s block-length SEs, and the R₂ bins series. This would be a
  direct measure of number-variance saturation at fresh heights.
- **Candidate cause (untested):** Berry-type saturation of Σ² beyond L_max ≈ ln(E/2π)/(2π ln 2), driven by the shortest
  primes.
- **What it needs to mean anything:** a single long CUE_N (or sine-kernel) baseline of ≥ 10⁵ levels, run through the
  same block statistics. The CUE_1000 calibration blocks have no correlation beyond one block, so they cannot separate
  generic long-sequence rigidity from arithmetic.
  - **Correction (round 65):** for the pair statistic this already exists. A 10⁶-level DE GUE baseline was run
    (`ph2r2/PH2R2_FINDINGS.md` §6; levels saved on spot), then confirmed on fresh heights (Stage 1) and matched to
    CS08's n ≤ 4 prediction in size (Stage 2).
  - The first version of this lead wrongly called it "the same missing baseline". What is missing is the long baseline
    for the spacing and κ₃ statistics.
- **Descriptive pass (round 65; `l6/l6_table.py`, `l6/results/L6_TABLE.md`, 3fa5a4d0).** Var_zeros/Var_baseline of the
  block statistics against block length G, from outputs that already exist.

  | test (set) | baseline | G ≈ 100 | G = 300 | G ≥ 1,000 |
  |---|---|---|---|---|
  | route (a) (F3) | CUE_1000 calibration | — | 0.78 (0.63–0.91) | baseline invalid: stitched CUE_1000 |
  | (A) (F4) | CUE_1000 calibration | — | 0.69 (0.57–0.85) | baseline invalid: stitched CUE_1000 |
  | corrected (B) (F6) | CUE_1000 calibration | — | 0.31 (0.24–0.43) | baseline invalid: stitched CUE_1000 |
  | R₂ bins (seen) | 10⁶-level GUE, unstitched | 0.56–0.82 | — | 0.37–0.67 at 10³; 0.30–0.47 at 10⁴ |

  - **Descriptive reading of the short blocks only.** At 300 levels, all three statistics fluctuate less than CUE_1000
    on every file.
  - Within each test the ratio rises with height:
    - route (a): 0.63 → 0.91;
    - (A): 0.57 → 0.85;
    - corrected (B): 0.25 → 0.43.

    That matches Stage 1's finding that the shrink weakens with height.
  - The κ₃ statistic shows the largest deficit.
  - **Caveat at 300 levels:** a block can straddle a seam between two independent CUE_1000 matrices, where the baseline
    has no rigidity. That could inflate the baseline's variance and push the ratio down, so the long baseline is needed
    even here to be sure.
    (Round 70: it does not. Against the long baseline the ratio at 300 levels is 0.98–1.00.)
  - **The R₂ row is valid at every G**, because its baseline is one long sequence. Those bins are seen data
    (exploratory), and its ratios are absolute SDs at matched heights, not the growth ratio of §6.
  - **The long CUE_N baseline is what unblocks the long-block comparison** for the three cs4 statistics. Its design
    and pre-registration were drafted for Will in round 65. It has since been run (next item).
- **Long CUE baseline (rounds 66–70; `l6/L6_BASELINE_DESIGN.md` §11–§13).** 50 CMV CUE sequences of 10⁵ levels each.
  - **Gate 1 passed:** the exact CUE number variance matches, and three witnesses fail as required. The two halves
    agree.
  - **Gate 2's stitched witness did not fire.** Will ruled it mis-specified (round 70).
  - **Stitching does not affect these statistics' block variance** within ±14% at G = 1,000 and ±30% at G = 10,000. So
    the "baseline invalid" marks above are revised to "valid within stated sensitivity" (L6 table, †).
  - **Zeros/long** (descriptive; gate-2 stitched witness did not fire):

    | test | G = 300 | 1,000 | 3,000 | 10,000 |
    |---|---|---|---|---|
    | route (a) | 0.77 | 0.68 | 0.54 | 0.40 |
    | (A) | 0.69 | 0.56 | 0.53 | 0.44 |
    | corrected (B) | 0.31 | 0.21 | 0.18 | 0.16 |

    The G ≥ 3,000 values are revised in round 73: a long-baseline estimator free of the short-segment bootstrap's
    mean-subtraction bias (`l6/L6_BIAS_CORRECTION.md`). They were 0.58 / 0.43, 0.56 / 0.51 and 0.19 / 0.18.

  - **The zeros' lower variance is therefore not a calibration artifact.** Its cause for these local statistics is
    untested. The arithmetic suppression established for the pair statistic is a candidate.
  - **Pair cross-check:** the CMV and 10⁶-level DE GUE baselines agree to 0.97–1.08 across the five R₂ bins.
- **Rounds 71–72 (descriptive / exploratory; `l6/OWNBOOT_SE_CHECK.md`, `l6/CUE_SCATTER_CONTROL.md`,
  `l6/PAIR_APPROX.md`):**
  - **The zeros scatter less than their own bootstrap SEs predict:** pooled χ² 1.65 on 9 dof at G = 300.
  - **The identical pipeline on CUE gives χ²/dof ≈ 1** (1.14, 0.97, 1.06). So the zeros' low scatter is a property of
    the zeros (long-range rigidity).
  - **No bootstrap calibration rule (round 72):** the zeros' SE falls with block length and never levels off below
    file scale.
  - **The pair-connected approximation is not validated:** its known answer was contaminated by short-segment block
    bias (round 73). Within the approximation only, and with an unvalidated implementation, the pair channel carries
    ≤ 0.2% of CUE's block variance. It was not applied to ζ.
  - **Hypothesis (not a finding):** the deficit travels through connected terms of order > 2. That would match
    Stage 2, where the shrink came through the long-range four-point term. The cause stays open.
- **Round 75 (n = 6 stage (a); `l6/N6_STAGE_A.md`):**
  - For corrected (B), the exact U(N) block variance is flat in G, to 0.05%. The CUE covariance is gone by r ≈ 10.
  - The zeros' halving of block variance between G = 300 and 10,000 is therefore entirely arithmetic long-range in
    origin.
  - The rounds 72–73 CUE "fall" was estimator bias: +10% at G = 300 and +5% at G = 1,000.
  - Next: stage (b), the 3+3 long-range extraction under three gates; stage (c), the n = 6 short-range bound.
- **Round 77, the beat-term finding (n = 6 stage (b), G-b3).** At ζ PMAX 10³, beat terms carry 1–30% of the 3 + 3
  long-range piece at r ≤ 500, and more at lower height. These are slow components from products of primes near e^ℓ
  mixing with the carrier.
  - The phase filter ("non-oscillating class") misses them. It is exact for U(N), but not the right object for ζ at
    3 + 3.
  - The fix is the full function on the estimator's 1/8 grid, through the session-2 expansion.
  - Stage 2, the only banked result using the filter, computed (one pair) and carried its dropped part.
- **Round 77, stage (c) bound: NOT ESTABLISHED** (`l6/N6_STAGE_C.md`). E₈/E₆ = 0.12 at r = 6, outside [0.5, 2]. The
  cutoff trend is flat (≤ 0.3%).
  - Six nodes do not resolve the ζ − U difference.
  - The amendment also bounded the full (3, 3) piece rather than the declared ρ₆ᶜ-only part. That overstates it with
    lower-order products that cancel through ψ's coefficients.
  - With Will.
- **Rounds 79–84: the n = 6 work is paused (`l6/N6_CLOSEOUT.md`).**
  - **Status (round 85):** n = 6 stopped at the time box: “stopped; resumption needs a ≥10-node evaluator or L7, as a new arc.” G-b3 is reclassified VOID: the
    sealed quadrature branch was never computed, and measured now it exceeds the 4-node values.
  - **Stop wording (round 84, kept):** “Paused. No stage (b) ζ measurement at resolved quadrature exists. U(N) needs 8–10 nodes; ζ needs ≥ 10 (≥ 14,400 configurations per point). Resumption requires a faster evaluator and is a new arc, Will’s call.”
  - **Banked:**
    - the exact four-term covariance form, verified against Fredholm;
    - the stage (c) pilot record (null passes; 8-vs-10 convergence FAIL as sealed);
    - the in-window repeated-node defect;
    - the U(N) node-convergence known answer (4 nodes 72% off, 6 nodes 26%, 8 nodes 0.19%, 10 nodes 10⁻⁴).
  - **Node audit (close-out §0):** every stage (b) ζ result ran at 4 nodes and is unresolved; its reading is not
    established. That covers the G-b3 FAIL's attribution (beat or leak), the averaging test, the class-content
    attributions and the settling test.
    - The sealed G-b3 FAIL stays.
    - The settling pass is a 4-node artifact (round 83 node diagnostic).
    - The round-80/81 "the G-b3 FAIL was the proxy average's leak" is struck.
  - **The cause of the deficit at 6-point order stays open.** Successor route: L7, or a faster evaluator.
- **Status:** descriptive first. Any confirmatory version gets its own pre-registration. It is a candidate for the
  engine v2 gallery.

## L7 — the spectral route to the n = 6 long-range term (round 79; sketch only, no design or costing)
**Round 84 note (supersedes round 80's).**
- The settling pass round 80 cited was a 4-node artifact.
- No stage (b) ζ measurement at resolved quadrature exists. ζ needs ≥ 10 in-window nodes, i.e. ≥ 14,400
  configurations per point at ~25 s each locally.
- **L7 is the candidate if a faster brute-force evaluator** (e.g. a GPU port of the class-resolved jets) **proves
  infeasible.** It is also a candidate in its own right, since it avoids the in-window quadrature over prime phases
  altogether.

**Rationale.**
- Corrected (B)'s block-variance estimator is a Bartlett sum of C(r) on the window-start grid of step 1/8:
  W(G) = Δ[C(0) + 2Σ_k (1 − kΔ/G)C(kΔ)]. In frequency this is ∫ Ĉ(f)·F_G(f) df, with F_G the Fejér kernel (width
  ~1/G, period 8 cycles per unit).
- The ratios construction's phase classes carry integer carriers (k ≤ 3 cycles per unit, below the grid's Nyquist of
  4), and the arithmetic factors add prime frequencies log n/ℓ.
- So for G ≥ 300 the estimator sees only the part of Ĉ within ~1/G of zero (plus aliases at multiples of 8). What
  matters is the spectral content near f = 0, not C(r) pointwise.

**The idea.**
- For a fixed in-window configuration, the r-dependence of each ratios term is a carrier times a function of the prime
  angles θ_p = 2πr·log p/ℓ.
- Where that function is an Euler product, its Fourier modes factor over primes. A mode is indexed by a
  multiplicative combination n = Π p^{a_p} and sits at frequency k − log n/ℓ (signs per class).
- **The near-zero modes are an enumerable set:** carrier and prime frequencies cancelling to within ~1/G. Each comes
  with an amplitude from the local factors. Their in-window integrals are integrals of exact plane waves, in closed
  form.
- Summing the kept modes with F_G gives the estimator's long-range content prime product by prime product, with no
  r grid at all. The pointwise route needed 10⁵–10⁶ core-h per configuration (`l6/N6_STAGE_B.md` S2.3).

**Why it might work.**
- The estimator's kernel is narrow, so the kept set should be sparse at large G.
- The amplitudes come from local factors already in the construction.
- U(N) has no primes and reduces to the non-oscillating class, which G-b1 (i) already shows is exact for U(N).

**What it would need.**
- **ζ(1 + it) on Re s = 1,** where the Euler product does not converge absolutely. That needs a smoothed or truncated
  Dirichlet form with a controlled error.
- **The jets' derivatives** of the ratios construction, carried mode by mode.
- **𝒜's θ-coupling** across up to 9 cross factors.
- **A truncation rule in the size of n,** with an error bound.
- **Validation:**
  - against brute force at low prime cutoff, under the estimator's own kernel (not a period average; see
    `l6/N6_CLOSEOUT.md` §3.2);
  - and against cs4lr at 2 + 2, where the same decomposition must reproduce the validated term.

**Why it is new analysis.**
- No existing code computes the Fejér-weighted near-zero content of an n = 6 ratios term mode by mode.
- cs4lr's NUFFT handles single prime sums at 2 + 2, not products of up to 9 cross factors with jets.
- The non-absolutely-convergent factors need an analytic treatment before any code.
- Its cost cannot be estimated until it is designed.

## L8 — the field dependence of the sector variance peaks at the rigidity–randomness crossover (RQ1, round 94)

**What is seen.** In RQ1 (`rq1/RQ1_FINDINGS.md`), D(β) = R_ℤ[√2] − R_ℤ[i] at matched N peaks near β ≈ 0.55 at 10¹⁰ and
10¹¹ (D/SE 8.7 and 13.1), on both our unweighted statistic and Chen et al.'s weighted one (λ ≈ 0.50–0.525).

**Why it is open.** No available formula applies there. The RW-type heuristic and Chen et al.'s Conjecture 1.2 put all
field dependence in a flat offset below λ = ½ and none above, and Chen's two-regime form is not uniform at λ = ½. The
conductor rescaling a = e^{ΔC/2} tracks the crossover only to 0–30%.

**What would address it.** A uniform evaluation through λ = ½: Chen et al.'s Conjecture 5.1 integrals at finite X,
including the residues at the zeros of ζ_F, with the general-field substitutions verified; or the derivation for the
unweighted split-only count. RQ1-c's P3 (crossover location at 10¹²) is a theory-light measurement of the same region.

## L9 — an N-dependent anomaly in the non-fold bounded keys of prime squares (GEO-TOT2, 2026-10-28)

**What is seen.** For q = p² against the 4 nearest primes, the count of keys a/q with all partial quotients ≤ N, scaled
by (q/φ(q))/q^(2δ_N − 1), exceeds the primes' by an amount R_N times the Niederreiter fold count (`geotot2/GEOTOT2_READ.md`,
sealed read; `geotot2/GEOTOT2_FOLLOWUP.md`, descriptive, post hoc). Every fold key is a counted key, so the deviations
from R = 1 sit in the non-fold keys:
- **N = 3: surplus.** R₃ = 1.49 ± 0.10 on 1,061 fresh prime squares in (10⁶, 10⁸] (non-fold excess +0.0118 ± 0.0025);
  R₃ grows with q, ≈ +0.67 ± 0.20 per decade over 4 bins (a constant rejected, χ² 13/3); not seen at q ≤ 10⁶
  (R₃ 0.87 ± 0.29).
- **N = 4: deficit.** R₄ = 0.59 ± 0.08 fresh (non-fold −0.0035 ± 0.0007), 0.27 ± 0.23 seen (−0.019 ± 0.006).
- **N = 5: nothing.** R₅ = 1.04 ± 0.07; non-fold +0.0002 ± 0.0003.
- Alongside, unattributed: the squares of 2^k (2²⁰ … 2²⁶) carry 5–25 times their m = 1 fold count, with only two fold
  representations (q = m·r², m = 1, 4).
- Non-foldable odd prime powers show no excess at any N (sealed (A), PASS), as the exponent-independent
  Bourgain–Kontorovich local factor predicts.

**Why it is open.** The local factor predicts zero excess at every p^k; Niederreiter's folding explains part of the
excess at squares but not the N-dependent remainder or its growth with q. No source found states per-q counts at prime
powers (`geotot1/GEOTOT1_PP_STEP0.md`).

**What would address it.** A census of the non-fold keys of prime squares (other near-palindromic families, the
generalized folds q = m·r²) against primes, by N; or a statement from those who know the semigroup counting (A.
Kontorovich, M. Magee). No further compute at Will's instruction (2026-10-28).

## L10 — the crossover location drifts upward with X (RQ1-c, 2026-10-29)
**Parked (Will, 2026-11-14).**

**What is seen.** The first β where R_ℤ[√2](K) − R_ℤ[i](aK) turns positive (a = 2.5204) was 0.525 ± 0.009 (10¹⁰),
0.529 ± 0.005 (10¹¹) and 0.538 ± 0.006 (10¹²) (`rq1/RQ1C_READ_REPORT.md`, P3, PASS-under-ruling). It rose at every
step; the 10¹¹ → 10¹² step is 0.009 ± 0.008 (1.2σ), so no single step is significant. At 10¹² it sits 0.3 resolution
units inside the upper edge of the sealed window [0.51, 0.54].

**Why it is open.** The PASS reads "pinned near β ≈ ½", but the trend makes that less secure than the PASS suggests. If
the drift continues, the next decade could leave the window. No formula fixes the location (L8).

**What would address it.** Another decade of X (10¹³) with the same estimator: about 5,000+ spot core-hours of archives
(Will). Recorded only, unless spot is committed for about a week.

## L11 — the field difference may decay as a power of X (RQ1-c P2, 2026-10-29; one cell)
**Parked (Will, 2026-11-14).**

**What is seen.** At β = 0.60, D(10¹²) = 0.0181 ± 0.0015 falls below the consistency windows of both logarithmic laws
(1/log X: [0.0228, 0.0337]; 1/log² X: [0.0203, 0.0304]) and inside only the X^{−δ} window ([0.0124, 0.0353]); at β 0.40,
0.45 and 0.55 all three laws are consistent (`rq1/RQ1C_READ_REPORT.md`, P2, descriptive).

**Why it is open.** If the power law holds, the field difference shrinks like a power of X and vanishes in the limit:
all fields look alike at this scale eventually. It rests on one cell of a descriptive comparison, fitted on two X; it is
a lead, not a finding.

**What would address it.** D at a further decade (10¹³), at β 0.55–0.60 especially: the same ≈ 5,000+ core-hours as
L10. Recorded only.

## L12 — the Picard stage of GEO1 (2026-10-31; recorded only)

**What it is.** PSL(2, ℤ[i]): complex lengths, multiplicities and holonomy angles of the closed geodesics of the Picard
orbifold. It is the next stage of the GEO1 arc after the modular surface (`geo1/GEO1_CLOSEOUT.md`).

**What is in hand.** Literature only (`geo1/GEO1_STEP0.md` §7). Sarnak 1983 (Acta 151) for the complex-length counting,
VERIFIED. Marklof 1996 for mean multiplicities. Margulis–Mohammadi–Oh (GAFA 2014) for holonomy equidistribution,
VERIFIED at leading order, through a torsion-free finite-index subgroup.

**What would address it.** Will's call: a Step 0 refresh, a pricing note (class numbers over ℤ[i] in place of ℤ), then
gates on the GEO1 Step 1 pattern.

**Related arc (2026-11-14, pointer only).** fk2d (`~/fmexplorer/fk2d`, a standalone repository) works on the cusp side of
the same group: the Ford spheres of PSL(2, ℤ[i]) as candidate lock regions of a 2D Frenkel–Kontorova sheet. It reads no
specarith data.

## L13 — does RQ1's sector-variance SE model overstate noise on the arithmetic angle sets? (2026-10-31; recorded only)

**What is seen elsewhere.** On GEO1's Peter seal, the block-jackknife SE overstated the error on the arithmetic sequence
about 10×: fresh-window z RMS 0.07 for γ and 0.13 for the ratios; development range 0.59 (`geo1/GEO1_PETER_READ.md`,
TOOLKIT §9.G).

**Why RQ1 may share it.** RQ1-c's block SE (1,000 arcs in 500 mirror pairs) was validated against the replicate SD on
the witness families. Those were the mixture and the jittered lattice: ratios 0.874–1.004 at N = 10⁹, and 0.944–1.037
at full N (`rq1/RQ1C_SEAL.md`, pre-seal item 3). It was not validated on the arithmetic angle sets themselves, whose
long-period structure could inflate arc-to-arc variation in the same way.

**If it does.** RQ1's passes are conservative: the tolerances certify less than the data show. A FAIL would not be
affected in that direction.

**What would address it.** The z RMS of RQ1-c's read deviations against their block SEs, on the archives already read.
Also a replicate-type comparison, if a resampling of the arithmetic angle sets that keeps their structure exists.
Recorded only.

**Run 2026-10-31 (descriptive; `rq1/L13_REPORT.md`).** The result is the opposite of the hypothesis. Both empirical
methods put the noise above the sealed model (31 of 32 method-cell readings; the other is consistent), and neither
puts it below anywhere. The two methods disagree at all 16 cells (block arcs 1.6–5× the residue subsets), so, by
Will's rule, no conclusion. If either empirical SE were right, B2's T would be 1.6–3.6 against t = 5.24. **Still open,
and more pressing:** what the correct noise model is for a deterministic arithmetic set.

**FN1 stage 2 addendum (2026-11-03; Will: "log it as a lead next to L13"; descriptive).** FN1's sealed read-time
rule measured **4.40×** the same sealed SE model, R·√(2/(cK)) with c = 0.627, at β 0.55 on the fresh slice
(10¹⁰, 10¹¹]. Stage 1 measured 3.37×.
- **The rule:** 8 consecutive prime-order segments per field; each segment's relSD scaled to the full K by √(K_seg/K);
  RMS-pooled over the nine fields (`fn1/FN1_STAGE2_READ_REPORT.md` §1).
- It includes the within-field drift along prime order. Detrended, it gives 2.25× (stage 1 1.71×).
- **Reading (Will, 2026-11-03, verbatim):** "The segment-by-prime-order method includes the drift by construction.
  Differencing the two stages cancels it, and the noise is then consistent with the SE model at all three β (90%
  intervals include 1). The segment-based 3.37× and 4.40× are drift-contaminated and are not noise measurements."
- The differenced figures (L16): 0.69× the model at β 0.55 (90% 0.49–1.24), 1.33× at β 0.45 (0.94–2.38) and 0.86× at
  β 0.40 (0.60–1.54).
- **Upper-bound caveat (kept):** if the field-specific part μ_F itself changes between the two slices, that change
  stays in the difference, so these figures bound the pure noise from above under the model.
- FN1's rank verdicts are exact permutation tests and do not depend on any of these figures.

**L13 check (Will, 2026-11-03): does L13's "empirical noise above the SE model" use segments by prime order? No.**
Desk check of `rq1/rq1_l13.py` and the committed `rq1/results/l13/L13.json`; nothing recomputed.
- **Method A (block arcs)** splits the variance integral of the θ-sorted, mirror-symmetrised set over M equal arcs of
  *angle* (`var_stream_blocks`). Every arc holds primes from the whole range [2, X], so the drift along prime order is
  common to all arcs.
- **Method B (residue classes p mod m, m = 5, 7, 13)** splits the split primes by residue class. Every class spans the
  whole prime range. The one prime-order element: each class is cut to its first n_min rows (archive order, by p) so
  that N matches.
  - That cut drops at most 0.022% of any class (largest gap, from the committed `class_counts`).
  - Bound: even a drift as large as FN1's largest |drift_total_rel| (0.143, stage 2) over that sliver moves a class's R
    by at most ~3 × 10⁻⁵, about 0.5% of the smallest class spread L13 measured (relSD 0.0065).
- So Will's condition ("if yes, recompute with the drift removed") is not met, and nothing was run. L13's result
  stands as reported: both methods above the model, disagreeing with each other, no conclusion. RQ1 and RQ1-c are not
  relabelled.
- L13's own "What would settle it" named a matched disjoint-X-range method. That is L16's design, applied to FN1. Doing
  the same for ℤ[√2] / ℤ[i] would be a new run, and Will's call.

**L13 slices (Will, 2026-11-03; descriptive; method 55fe5b23; `rq1/L13_REPORT.md`, last section).** Nine disjoint
matched-N slices below 10¹¹ give second differences R₁ − 2R₂ + R₃ that cancel linear drift.
- Model/empirical is consistent with 1 at 6 of 8 cells: both fields at β 0.40–0.55, e.g. ℤ[i] β 0.55: 0.95 [0.43, 1.47].
- It is above the model at β 0.60 for both fields (0.32, 0.49).
- It disagrees with L13 method A at all 8 cells, and with method B at 3.
- No relabelling, and no conclusion under Will's L13 rule.
- **Will's record (2026-11-03, verbatim):** "Disjoint-slice second differences and the FN1 L16 stage difference are both
  drift-cancelled and independent of each other. Both put the noise consistent with the SE model at β 0.40–0.55, with
  wide intervals (nine slices). At β 0.60 both fields sit at 2–3× the model. Method A disagrees at 8/8 cells and method
  B at 3/8." The L13 rule stands: no conclusion yet.
- **The β of each verdict** is tabled in `rq1/L13_REPORT.md`. No sealed RQ1, RQ1-c or FN1 verdict rests on a β 0.60
  cell.
- **OPEN ITEM, β 0.60:** recorded only, no action. Two candidate causes (Will): the SE model breaking down at large
  blocks, and deterministic oscillation between ranges that second differences don't cancel.
  - **Leading candidate since 2026-11-05 (Will; recorded only, no test): lattice-scale resolution**, replacing those
    two. β 0.60 is the finest window (most sectors), not a large block.
  - For ℤ[i] and ℤ[ω], β 0.60 is the only β whose slices reach K/k* ≈ 1 (slice 0 → 8: 1.43 → 0.33 and 1.86 → 0.42).
  - Caveat: ℤ[√2] by analogy already reaches 0.93–1.33 at β 0.55, where its slices were consistent.
  - Table in `rq1/L13_REPORT.md`.
  - **β-grid test, committed before computing (Will, 2026-11-05):** ℤ[i] slices at β 0.55 / 0.5625 / 0.575 / 0.5875 /
    0.60 (`rq1/rq1_l13_betagrid.py`; anchor: β 0.55 and 0.60 slice R equal L13_SLICES bit for bit).
    - K/k* at slice 0's median norm: 0.53 / 0.68 / 0.87 / 1.12 / 1.43.
    - LATTICE-SWITCH iff the readings go consistent → above at a β whose slice-0 K/k* is in [0.7, 1.5], monotone;
      NOT-LATTICE if "above" first appears below 0.7 or the readings are not monotone.
    - Low power disclosed: nine slices, so "above" needs empirical/model ≳ 1.5–2.
    - Counter-evidence recorded (Will): ℤ[√2]'s β 0.55 slices are consistent at analogy K/k* 0.93–1.33.
    - Price 0.35 core-h; runs after L18e.
    - **Result (pueue 2718; 0.25 core-h): LATTICE-SWITCH as committed.**
      - Readings consistent / consistent / above / above / above; empirical/model 1.05 / 1.12 / 2.06 / 1.67 / 2.04.
      - The switch is at β 0.575, where K/k* at slice 0 is 0.87, monotone.
      - Post hoc: slices 0–2 carry 74–78% of Σd² at β ≥ 0.575 (early slices, largest K/k*); slice 1 is the most
        displaced.
      - Cautions: nine slices; correlated neighbouring β.
      - Counter-evidence: ℤ[√2] consistent at β 0.55, analogy K/k* 0.93–1.33.
      - `rq1/L13_REPORT.md`.
    - **Accepted (Will, 2026-11-05 evening): the leading candidate for the β 0.60 excess is lattice-scale
      resolution (ℤ[i] LATTICE-SWITCH).** Its limits are recorded with it:
      - one field, nine slices, and the readings share slices;
      - slice 1 is more displaced than slice 0, though slice 0 is the most resolved;
      - ℤ[√2]'s β 0.55 slices are consistent at K/k* 1.33 (slice 0, median norm). That K/k* is now derived, not by
        analogy (`rq1/L13_REALQ_KSTAR_DESK.md`): k*_ℝ = log(1 + √2)·√(X/2), equal to the analogy value.
  - **ℤ[ω] β grid, committed before computing (Will, 2026-11-05 evening):** `rq1/rq1_l13_betagrid_zw.py`.
    - ℤ[ω] slices at β 0.5375–0.575 in steps of 0.00625; anchor: β 0.55 equals L13_SLICES_ZW bit for bit.
    - K/k*_ω at slice 0: 0.54 / 0.61 / 0.69 / 0.78 / 0.88 / 1.00 / 1.13.
    - **Predicted switch β, stated before running:**
      - lattice: β_on ∈ {0.55625, 0.5625} (K/k*_ω first above ℤ[i]'s switch interval (0.68, 0.87]; about 0.013 below
        ℤ[i]'s 0.575);
      - alternative (tied to K or β alone): β_on ∈ {0.56875, 0.575}, ℤ[i]'s.
    - Readings LATTICE / SAME-BETA / NEITHER, all requiring monotone readings.
    - Power: a 2× excess reads "above" with probability 0.66 at a single β.
    - Price 0.40 core-h.
    - **Result (pueue 2801; 0.24 core-h): NEITHER as committed.** No β reads "above" through 0.575; empirical/model
      0.79 / 1.13 / 1.03 / 1.02 / 0.73 / 0.89 / 1.22, all consistent.
      - Both predictions fail. At matched K/k*, ℤ[i] vs ℤ[ω]: 0.87 / 0.88 gives 2.06 vs 0.73, and 1.12 / 1.13 gives
        1.67 vs 1.22. The fields do not collapse.
      - Post hoc: ℤ[ω]'s switch lies between β 0.575 and 0.60, later than ℤ[i], the opposite of the lattice
        direction.
      - Consequence, recorded: with ℤ[√2]'s derived counter-evidence, two of three fields contradict a K/k* switch.
        Lattice-scale resolution is not supported as the common cause of the β 0.60 excess, and its source is not
        identified. ℤ[i]'s step at K/k* 0.87 stands as a ℤ[i] measurement.
      - `rq1/L13_REPORT.md`.
- **§9.G method calibration (done 2026-11-03; 88ec5207; `rq1/L13_REPORT.md`, last section; 160 replicates per case).**
  Estimate ÷ true SE:
  - **A** inflates under smooth angular modulation (ii) at all four cells (1.15–1.69), failing the declared band at 2.
    Recorded as invalid for L13 (Will's rule). Will's hypothesis is supported.
  - **B** fails angle–residue coupling (iv) at 8 of 8 cells (2.2–4.8×). Recorded as invalid for L13.
  - **Slices** fail no witness (worst 1.15).
  - The SE model is accurate on iid angles (truth ÷ model 0.93–1.02).
  - No relabelling. Whether L13 is resolved is Will's reading.
- **L13 reading (Will, 2026-11-04, verbatim; replaces "no conclusion"):** "Slices are the only noise estimator that
  passed every §9.G witness (36/36). Method A inflates under angular modulation and method B under angle–residue
  coupling, so both are invalid as noise estimators for this statistic. By slices, the noise is consistent with the SE
  model at β 0.40–0.55 for ℤ[√2] and ℤ[i], with 2–3× excess at β 0.60. Open: the planted modulation explains only
  1.15–1.69× of A's 3–23× excess, and coupling in the real data is untested."
- **ℤ[ω] slices (2026-11-04; fe4dcd54; pueue 1391, 0.91× the model).** The same pattern: consistent at β 0.40–0.55
  (model/empirical 1.005, 0.866, 0.968), above at β 0.60 (0.437 [0.198, 0.677]).
- **Label check (2026-11-04; `rq1/L13_REPORT.md`):** no upgrade; all three labels kept, verdicts unchanged.
  - B2: flip factor 1.42 against a slice upper bound of 2.31.
  - P1: 1.12 against 2.31.
  - P4: the ℤ[ω] > ℤ[i] inequality at 10¹⁰ (1.40) and 10¹¹ (1.86), against 2.33.
- **β 0.60: PARKED (Will, 2026-11-06), recorded verbatim:** “The excess is real in all three fields at β 0.60.
  Lattice-scale resolution is not supported as the common cause (ℤ[ω] NEITHER, ℤ[√2] against). Switch locations are
  not resolved with nine slices. Source unidentified. ℤ[i]’s step stands as a ℤ[i] measurement only.” No post-hoc
  lattice variants.
  - No RQ1 or RQ1-c verdict cell that uses the SE model sits above β 0.55. RQ1-c P3's fine grid reaches β 0.65, but
    its verdict is the first crossing (0.538), location only, with no SE (`rq1/L13_REPORT.md`, "Which β").
  - Side facts: the ℤ[√2] k* derivation (log(1 + √2)·√(X/2), `rq1/L13_REALQ_KSTAR_DESK.md`) and the lattice-point
    spectral check (`rq1/results/l13/L13_REALK_CHECK.json`).
- **Still open (parked items aside):** the rest of A's excess; angle–residue coupling in the real
  data.

## L14 — the four-point factorisation assumption in GEO1's A2 (2026-10-31; recorded only)

**What is seen.** The derived window-average error passes the planted-witness check for α itself, on both witnesses.
α rests on Peter's theorem alone. The same evaluator over-predicts the products α̃(n) α̃(n + r) by 10–40%: at lags 0,
2 and 4 on both witnesses, and at lag 1 on the new one (`geo1/GEO1_BRIDGE_A2_DERIVATION.md` §6). Exact
small-denominator weights barely changed this, so flat weighting is not the cause.

**The suspect (Will).** The four-point factorisation: treating the product's spectrum as a product of local
four-point densities.

**What would address it.** Check the product's spectrum directly on a small exactly periodic planted series against
the factorised one, before any new evaluator. A2 itself is closed: no further rebuild.

## L15 — FN1 stage-1 residuals beyond C_F: −7's displacement and L′/L (2026-11-02; post hoc, descriptive)

**STATUS: TESTED, NOT SUPPORTED (Will, 2026-11-02).**
- L′/L(1) is collinear with C_F (r 0.86).
- The residuals are U-shaped, consistent with curvature.
- Chen's L-term enters at s = 2.
- The printed-versus-code sign discrepancy is recorded and unresolved.
- −7's displacement goes on as a stated stage-2 prediction (`fn1/FN1_STAGE2_SEAL.md`). Curvature alone (monotone in
  C_F) predicts a FAIL there.
- **Stage 2 (2026-11-03):** the −7 arm read "FAIL (one-way arm: FAIL not informative)" (T 0.0137 < m 0.0212). Will
  closed it with no conclusion and no relabelling from the alternative margins. Its excess is part of the L16
  pattern, not a separate claim.

**What is seen.** At the sealed FN1 stage-1 read (10¹⁰, β 0.55; primary PASS) the linear residuals of R on C_F are
U-shaped: −7 +0.035, −163 +0.029, the middle fields negative. −7 alone carries 16 of Σd² = 22. Within every field, R
falls 6–15% along prime order.

**Checked (Will's brief).** Neither candidate explains the residuals (`fn1/lead/FN1_LEAD_LPRIME.md`):
- L′/L(1,χ_D): |r| ≤ 0.44, p > 0.25 on the linear residual;
- Chen et al.'s C_Φ,L piece. For Φ = 1_(0,1] it is −8π²·L′/L(2,χ_D) by a Poisson-kernel identity, verified against
  RQ1-b's contours. That gives a field offset of −2·L′/L(2)/log X below λ = ½: |r| ≤ 0.16. It moves −7 the right way
  (2 split) but by about 0.005 against +0.035.
- The C_Φ,L sign in Chen et al.'s Appendix-A code is the opposite of (9.26).

**What would address it.** The stage-2 fresh slice (10¹⁰, 10¹¹]: −7's displacement is a stated prediction there
(`fn1/FN1_STAGE2_SEAL.md`, proposed). If it persists, the cause is open. −7 is the only field with 2 split.

## L16 — FN1: the offsets from the β 0.55 C_F line are field-specific (2026-11-03; post hoc, labelled, descriptive)

**What is seen (Will, amended 2026-11-03).** “The offsets are systematic and field-specific: curvature in C_F (K0) or a second variable. Repeating at +0.977 doesn’t tell these apart.” −7's excess is part of this pattern, not
a separate claim (Will, 2026-11-03).
- The nine OLS residuals of R on C_F at stage 1 (rows [0, n₁₀)) and stage 2 (the disjoint fresh slice, 8.05× larger)
  correlate +0.977. That is the sealed descriptive in `fn1/FN1_STAGE2_READ_REPORT.md` §2.
- The largest residuals at stage 2: −7 +0.0335, −163 +0.0272, −19 −0.0228, ℤ[ω] −0.0191.
- At β 0.45 and 0.40 the offsets do not reproduce (r −0.55 and −0.18).

**Done, descriptive only (Will's brief):** estimate the real noise from the stage-1/stage-2 offset differences, scaling
for the 8× size, and compare it with the SE model.
- Script: `fn1/lead/fn1_l16_offset_noise.py`, method committed before running (27708918). Output:
  `fn1/results/stage2/FN1_L16_OFFSET_NOISE.json`.
- **Model:** e_s,F = μ_F + ε_s,F, in relative units. Then d_F = e₂ − e₁ has variance σ₁² + σ₂²; σ̂_d² = Σd²/7.
- **Scaling, primary:** the SE model's own, σ_s = r·√(2/(cK_s)) with K₁ = 57,801 and K₂ = 182,016 at β 0.55.
- **Cross-check:** the script recomputes corr(e₁, e₂) independently and matches the sealed +0.9774510 exactly.

| β | r̂ (SE-model scaling) | χ²₇ 90% | 1/√n scaling: r₁, implied r₂ | Absolute units r̂ | Field-specific SD (rel.) | Share of offset variance (stage 1 / 2) |
|---|---|---|---|---|---|---|
| 0.55 | **0.69** | 0.49–1.24 | 0.75, 0.47 | 0.65 | 0.0252 | 0.89 / 1.07 |
| 0.45 | 1.33 | 0.94–2.38 | 1.48, 0.83 | 1.32 | — (negative cross-moment) | — |
| 0.40 | 0.86 | 0.60–1.54 | 0.97, 0.52 | 0.85 | — (negative cross-moment) | — |

**Reading (descriptive).**
- At all three β, the replicate-type noise is consistent with the sealed SE model: every interval contains 1.
- That is far below the segment rule's 3.37× / 4.40×, and below its detrended 1.71× / 2.25×. Will (2026-11-03): the
  segment-by-prime-order method includes the drift by construction, differencing the two stages cancels it, and "the
  segment-based 3.37× and 4.40× are drift-contaminated and are not noise measurements."
- At β 0.55 the field-specific part is about 3.4× the stage-1 model SE and 6× the stage-2 one. It accounts for
  essentially all of the offset variance.
- **Caveats, stated in the method before running:**
  - nine fields only;
  - normal-theory interval;
  - if μ_F itself changes between the slices (R drifts along prime order in every field), that change raises r̂, so
    r̂ bounds the pure noise from above under this model;
  - the β 0.45 / 0.40 rows were added beyond Will's β 0.55 request (labelled extra).

**What would address it.** Whether it is curvature in C_F or a second variable is open. An out-of-sample test (fit on h = 1, predict h = 2)
is proposed in `fn1/lead/FN1_L17_PREREQS.md` §(c), for Will's review. No design.

**L16 candidate: where splitting starts (Will, 2026-11-04, verbatim; RECORDED ONLY).** "L16 candidate (recorded
only): where splitting starts. No prime < 41 splits for −163 (x² + x + 41), none < 17 for −67, none < 11 for −43, none
< 5 for −19. Define a covariate from field arithmetic alone (the first split prime, or Σ log p/p over small split
primes). Any test on the 18 fields already read is post-hoc, so record it now and keep it for a fresh field set."
- **Covariates, defined now from field arithmetic alone:**
  - **p₁(D):** the smallest prime p with Kronecker (D/p) = +1;
  - **S₁₀₀(D):** Σ log p / p over primes p < 100 with (D/p) = +1.
  - Both are fixed before any use.
- **Values for the nine h = 1 fields** (arithmetic only; no comparison with any R was made):

| Field | −7 | −8 | −11 | ℤ[i] | −19 | ℤ[ω] | −43 | −67 | −163 |
|---|---|---|---|---|---|---|---|---|---|
| p₁ | 2 | 3 | 3 | 5 | 5 | 7 | 11 | 17 | 41 |
| S₁₀₀ | 1.255 | 1.425 | 1.479 | 1.289 | 1.470 | 1.218 | 1.364 | 1.045 | 0.563 |

- **Use:** any test on the nine h = 1 or 18 h = 2 fields already read is post hoc. The covariate is kept for a fresh
  field set; no test is run on these fields.
- **L18b, recorded here (Will, 2026-11-05):** the sum excess that −163 and −67 carry at β 0.40 / 0.45 stays recorded
  under this candidate, kept for a fresh field set.
- **−163 against k*(D):** −163 has the smallest k* of the nine (69,599). Its β 0.55 cell (K/k* = 0.83) is the only
  L18 cell near the lattice scale, and it is where −163's β 0.55 anomalies sit (negative χ′ ΔR for every D′; R_X > R_N
  against the other eight). Post hoc, not tested.

## L17 — FN1: separating the conductor from the L-value with h = 2 fields (2026-11-03; RECORDED ONLY, not computed)

**Will (verbatim, 2026-11-03).** "Separating the conductor from the L-value. At h = 1, C_F = log(1/L(1,χ)²) + 2 log π
exactly, so stages 1–2 can't tell them apart. Within h = 2 they're tied again (w = 2 throughout). Pool the h = 1 and
h = 2 fields instead: the conductor hypothesis puts the h = 2 fields on the h = 1 line, and the L-value hypothesis
shifts them by log 4. Use principal prime ideals only. Before any design: confirm the 18 h = 2 discriminants on LMFDB
and rederive the C_F term for h > 1."

**Prerequisites before any design (not started):**
1. Confirm the 18 class-number-2 imaginary quadratic discriminants on LMFDB.
2. Rederive the C_F term for h > 1, including what "principal prime ideals only" does to the angle set and to the
   matched-N rule.

**Prerequisites done (desk work, 2026-11-03): `fn1/lead/FN1_L17_PREREQS.md`, for Will's review before any seal draft.**
(a) the 18 fields; (b) the C_F term for h > 1 and both hypotheses' predictions; (c) the L16 out-of-sample proposal. No
data computed and no design.

## L18 — character-projection excess at β 0.45 / 0.40 (FN1-h2 read, 2026-11-04; seen data, then a confirmatory descriptive run)

**Characterised open lead (summary, 2026-11-05; Will's brief: "write it up as a characterised open lead").** Details,
runs and rulings follow below in order.
- **Phenomenon.**
  - Projecting the h = 1 angle sets by a real character χ′ = (D′/·) (D′ = 5, 13, 17) splits them into halves whose
    R differ.
  - Relative to the full-set reference, **the halves shift by ΔR★_N·(1 ± ρ)**. ΔR★_N is (★)'s "runs in N" value for
    a χ′-thinned set, ½[R★(C) + R★(C + 2 log D′)] − R★(C).
  - **ρ ≈ 0.4 in the coarse windows** (β 0.40 / 0.45; ρ = 0.38–0.53, stable across D′) and **ρ → 0 past saturation**
    (β 0.55: 0.01–0.06).
  - The sum of the halves agrees with (★) (near-agreement, e_sum −0.013 to +0.010). The excess is the cross term
    ΔR⁺ − ΔR⁻.
- **Where it lives in frequency.**
  - c(k) = S_k S_k^χ′/N is positive up to about 0.03–0.1 k*, changes sign at about 0.12 k* (0.75 k_sat), has a
    compensating negative lobe over [0.1, 0.3)·k*, and is about 0 above k*.
  - **The crossing is tied to k* = 4π√X/(w√|D|)** (stable in k* units across nine fields and three X; it spreads 5×
    in √N units).
  - Sum rule (Will's wording, 2026-11-06): The negative lobe is attributed to R⁺ − R⁻ → 0 past saturation, by
    argument. The data check is underpowered (SE ≈ 1,800 against a positive part of +200 to +960) and neither confirms
    nor refutes it. **The open item is the positive low-k part.**
- **Three named mechanisms excluded:**
  1. **Chebyshev-type diagonal:** |Σχ′|/N ≤ 1.8·10⁻⁵, 3,000× too small.
  2. **Prime squares:** π(√X)/N = 1.5·10⁻⁵, 3,000× too small.
  3. **Bogomolny–Keating cross-correlation at this order:** it reduces to the Chebyshev diagonal; wrong magnitude,
     sign, β and D′ dependence.
  - Also excluded: root numbers (W = +1 throughout) and the mirror (an exact identity, checked).
  - Withdrawn: the lattice explanation (the cross term is at K ≪ k*).
- **Status:** the measured cross term is inconsistent with the derivation's independence assumption at this order;
  the source isn't identified.
- **Does not affect:** the sealed FN1-h2 CONDUCTOR read, which is at β 0.55, where ρ → 0.
- **L18e (D′ discriminator):** UNDETERMINED as committed. Post hoc, the end of the positive part moves from about
  0.1 k* (D′ 5) to about 0.032 k* (13, 17), roughly ∝ 1/D′. These stand as committed (Will). The re-keyed test runs
  on fresh characters D′ = 29 and 41 (L18f).
- **L18f (fresh D′ 29, 41; re-keyed to the end of the positive part):** BETWEEN-CONDUCTORS for both, as committed.
  The positive low-k part ends at about 0.1 k* × 5/D′ (0.018 and 0.013 k*), with a size independent of D′.

**Will (verbatim, 2026-11-04).** "Lead L18, character-projection excess at β 0.45/0.40. Record it. Then a confirmatory
descriptive run on h = 1, fresh characters only, all committed before computing: (a) D′ = 13 and D′ = 17 (both ≡ 1 mod
4, coprime to every h = 1 discriminant). (b) The prediction: at β 0.45 and 0.40, ΔR exceeds (★)'s prediction under
both X and N. Use a one-sided sign test over the 9 fields per D′ and β; report magnitudes descriptively. (c) The
control: matched halving by prime cutoff at the same N. (d) Candidate mechanisms listed before the run: lower-order
cross terms between the twisted families, Chebyshev-type bias, small-prime Euler factors, and an interaction with the
mirror symmetrisation. Note −15 (K2, s_j = +0.83) under L18 too. (e) Cost first. Run it tonight if spot is free."

**What was seen** (`fn1/FN1H2_READ_REPORT.md` §3 (b); seen data, descriptive):
- **Character halving:** the χ′ control (D′ = 5) raised R by mean ΔR +0.122 (β 0.45) and +0.114 (β 0.40), against
  (★)'s +0.062 / +0.066 ("runs in X") and +0.085 / +0.088 ("runs in N"). 8 of 9 fields are above both at each β.
- **The h = 2 principal sets** (also a character projection) sit +0.070 / +0.077 above the h = 1 line.
- **Cutoff halving:** the matched-N prefixes raised mean R by +0.023 / +0.024, against (★)'s prefix prediction +0.023 /
  +0.021, which agrees.
- **At β 0.55** none of this stands out: the χ′ mean ΔR is +0.038, between (★)'s X and N, and the h = 2 offset is
  −0.022.

**Confirmatory run, committed before computing** (this entry plus the files named):
- **(a) Characters:** D′ = 13 and 17, both ≡ 1 mod 4 and coprime to every h = 1 discriminant (asserted in code). Keep p
  with (D′/p) = +1, i.e. p mod D′ a nonzero square. Nine h = 1 sets, all split primes p ≤ X* = 2·10¹⁰ (the archives and
  manifests pinned in `fn1h2_pins.json`), K_P as sealed, mirrored and normalised as in the read.
- **(b) Predictions and test:** `lead/fn1_l18_pred.py` → `lead/FN1_L18_PRED.json` (sha256 b3f6957c…). It is the
  sealed D5 construction with D′ in place of 5, and it reproduces the committed D5 values exactly.
  - Mean (★) ΔR over the nine (X / N): D′ 13: +0.091 / +0.109 (β 0.45), +0.102 / +0.124 (β 0.40). D′ 17: +0.096 /
    +0.113, +0.111 / +0.132. These are larger than for D′ = 5, because the twisted conductor is larger.
  - Test (`lead/fn1_l18_analyse.py`): per D′ and β, k = fields with ΔR above both predictions; one-sided exact sign
    test; "EXCEEDS (★) under X and N" iff k ≥ 8 (p = 0.0195), else "NOT SHOWN" (k = 7 gives p = 0.0898).
  - There are four cells and no combined reading (Will's call). Under the null, the chance that at least one cell
    reads EXCEEDS is ≤ 0.076.
  - Selftest on synthetic inputs (k = 9 / 0 / 8 / 7, anchor mismatch, stopped run): every branch comes out as
    constructed (`lead/FN1_L18_ANALYSE_SELFTEST.json`).
- **Power, disclosed:** P(k ≥ 8) = 0.20 / 0.44 / 0.60 / 0.74 / 0.93 at a per-field rate of 0.70 / 0.80 / 0.85 / 0.889
  / 0.95. D′ = 5's seen rate was 8/9 = 0.889. So a cell can read NOT SHOWN about one time in four even if the effect
  is as strong as at D′ = 5.
- **(c) Control:** for each D′ and field, the first n rows in prime order, with n = the thinned count. Reported
  beside (★) at log X_N and at the prefix's own largest norm. Also reported: the character excess ΔR_thin − ΔR_prefix
  beside (★)'s excess, with its count above both (descriptive, no reading).
- **Anchor:** the run also builds the D′ = 5 thinned sets in the same pass. Their R must equal the sealed READ1 χ′
  control bit for bit in every field; otherwise the run is VOID.
- **(e) Cost:** price 1.5 core-h. The sealed read's χ′ + matched-N step took 1,198–1,888 CPU-s for nine × two sets;
  here it is nine × five sets with one load each. Stop rule: after each field, projected CPU above 1.25 × price
  (1.9 core-h) stops the run (STOPPED, no reading). The run goes through pueue `specarith-scored` (pq-scored, 40 GB).
  `fn1/fn1_l18_run.py`.

**(d) Candidate mechanisms, listed before the run** (Will's list). The signatures are notes only; none is computed in
this run, which keeps (D′/p) = +1 and the mirrored construction, as briefed.
1. **Lower-order cross terms between the twisted families** (ξ̃_k and ξ̃_kχ′). (★) keeps the Rudnick–Waxman leading
   form plus the conductor constant for each family. A lower-order cross term would appear under any character
   projection and not under cutoff halving. Signature: an excess over the prefix control at every D′.
2. **Chebyshev-type bias:** at finite X the primes are not split evenly between (D′/p) = +1 and −1. Signature: the
   complementary half (D′/p) = −1 would show a different excess.
3. **Small-prime Euler factors:** the projection changes which of the smallest primes are present. Signature: the
   excess would shrink if both sets dropped p below a fixed bound, and would vary with which small primes D′ excludes
   (2 is kept for D′ = 17 and dropped for D′ = 13 and 5).
4. **An interaction with the mirror symmetrisation** (θ and 1 − θ). Signature: R computed without the mirror.
- **−15 (K2) under L18:** −15 is the smallest-C h = 2 field (C 2.71). Its s_j is +0.83 at β 0.55, one of three large positive
  values (with −403 +0.81 and −427 +0.90) against a primary mean of −0.39. At β 0.45 / 0.40 its s_j (+6.08 / +7.82) is in line with the other h = 2 fields'
  common offset. Noted, not tested (this run is h = 1 only).

**Process disclosure (before the commit).**
- A smoke test of `fn1_l18_run.field_pass` ran on spot at a cutoff of 2·10⁸: −7 and ℤ[i], the first two segments,
  about 1.3% of each field's rows. It was meant to check that the code runs (3–4 s per field). It printed R for the
  thinned and prefix sets, including D′ = 13 and 17, before this design was committed.
- Those values were not compared with the predictions.
- The predictions, analysis rule, run script and this entry were all written before the smoke test and are unchanged
  by it.
- The smoke values are not part of the run and are not reported.
- Lesson: a smoke test on a fresh statistic should print shapes and timings only.

**Will (2026-11-04, verbatim):** "L18: design accepted. Add to the report: “4 cells at p = 0.0195 each; family-wise
false-EXCEEDS rate up to about 8%.” The smoke-test lapse is contained: D′, β and the test direction were fixed in the
brief, and k ≥ 8 is forced at n = 9."
- **Family-wise rate (for the report):** 4 cells at p = 0.0195 each; family-wise false-EXCEEDS rate up to about 8%
  (1 − (1 − 0.0195)⁴ = 0.076 for independent cells).

**Status:** run done (pueue 2289, 21:14 → 22:03 PST 11-04; 0.80 core-h, 0.53× price). Report `fn1/FN1_L18_REPORT.md`.
- **D′ = 5 anchor:** the sealed READ1 χ′ control is reproduced bit for bit in all nine fields.
- **All four cells EXCEED (★) under X and N,** with k = 9 of 9 (p = 0.0020 each): D′ 13 and 17 at β 0.45 and 0.40.
  Mean ΔR is about 1.4 × (★)_N.
- **The cutoff-halving control matches (★)** (+0.023 / +0.024 against +0.023 / +0.021). The excess is in the
  character projection.
- **β 0.55:** no excess (k 5 and 6; mean ΔR equals (★)_N).
- The mechanism is open.
- **Accepted (Will, 2026-11-04, verbatim record):** "Projecting by a ramified real character raises R at β 0.45 and
  0.40 by about 1.4× (★)'s 'runs in N' value, constant across D′ = 5, 13 and 17. There's no excess at β 0.55, so the
  sealed CONDUCTOR read is unaffected."
- **Next (L18b, Will):** the complementary half (χ′(p) = −1) and unmirrored R, with the root-number covariate
  committed first.

### L18b — complementary half and unmirrored R (design committed before computing; Will, 2026-11-04)

**Brief:** filed verbatim in `ph2/PH2_DECISIONS_2026-10-07.md` (2026-11-04, "L18 accepted; complementary-half and
unmirrored run …").

**Root-number covariate, committed before the run** (`fn1/lead/fn1_l18b_rootno.py` → `fn1/lead/FN1_L18B_ROOTNO.json`,
sha256 c7d98fcd…; PARI 2.17.2 gchar).
- Computed for L(s, λ_k ⊗ χ′∘N): the nine h = 1 fields × D′ ∈ {1, 5, 13, 17} × k = 1–40, 50, 100, 200, 400, 800.
  - λ₁ was matched in each modulus-D′ group by its values at primes; χ′∘N by (N𝔭 / D′).
  - Conductors |D|·D′², as expected.
- **Every root number is +1**, and the central order is 0 at every k ≤ 8.
- **Closed form, written after exploratory probes had already shown +1:** W = i^{−ℓ}·λ_k((√D)) = 1, and the twist
  factor is 1 by reciprocity. So W = +1 for all k.
- The sample covers 3.1% / 1.1% / 0.16% of the β 0.40 / 0.45 / 0.55 window weight. The rest rests on the closed form.
- **Consequence:** the window-weighted fraction of k with W = −1 is 0 for every field, D′ and β. The root-number
  version of the twisted-family candidate has no variation to correlate with. Even-order central zeros are not
  excluded beyond k ≤ 8.
- lfunrootres is numerical (about 11 s at k = 1000; out of stack near k = 10⁴), so PARI cannot cover whole windows.

**"Unmirrored": my reading, quoted back to Will before the run.**
- The archives store one angle per split p:
  - for eight fields, the folded angle in (0, ½);
  - for ℤ[ω], a representative fixed by the (u, v) convention.
- The mirrored set {θ, 1 − θ} is the set of all split prime ideals (𝔭 at θ, 𝔭′ at −θ).
- Taken literally, an unmirrored folded set leaves half the windows empty, which is degenerate.
- **Operationalised:** one ideal per p, θ or 1 − θ by a seeded fair coin (one coin per p per field, shared by all of
  that field's subsets).
- **Exact consequence.** The mirrored windows pair up, j ↔ K − 1 − j (for odd K the middle window pairs with itself,
  an O(1/K) term). Any choice between 𝔭 and 𝔭′ only redistributes points within a pair. Conditional on the data:
  - E[R_unm] = ½·R_mir + ½;
  - the binomial noise has SD 1/√K: 0.0042 / 0.0113 / 0.0186 at β 0.55 / 0.45 / 0.40.
- **So the mirror candidate is excluded by construction.** The mirrored statistic is a function of the pair counts
  alone, and it is applied identically to the reference, both halves and the prefix.
- The run still computes unmirrored R, as asked, as a check of the identity: z = (R_unm − ½R_mir − ½)·√K,
  "identity holds" iff max |z| ≤ 4.5 over the 189 values.
- A failure would mean a code error or a misread archive, not a mirror mechanism.

**The run** (`fn1/fn1_l18b_run.py`, launcher `run_fn1_l18b.sh`, queue `queue_fn1_l18b_pueue.sh`):
- **Sets:** one pass per h = 1 field at X*. For D′ = 5, 13, 17: plus half (χ′ = +1) and minus half (χ′ = −1),
  mirrored and coin-unmirrored, plus the full set coin-unmirrored. β 0.40, 0.45, 0.55.
- **Anchor:** the plus halves must equal L18's thin R bit for bit, so the D′ = 5 case also equals the sealed READ1 χ′
  control. Otherwise the run is VOID.
- **Cost:** price 2.0 core-h, about 10 set-equivalents per field against L18's 5 at 64 s each, so about 1.6 core-h.
  Stop above 2.5 (1.25×).

**The analysis** (`fn1/lead/fn1_l18b_analyse.py`; selftest `FN1_L18B_ANALYSE_SELFTEST.json` passes every branch:
twisted-family, cross-term, neither, a broken mirror identity, anchor mismatch, stopped).
- **Quantities:** ΔR⁺ − ΔR⁻ (cross term; (★) predicts 0) and ΔR⁺ + ΔR⁻ (twisted family's own variance; (★) predicts
  2ΔR★), reported separately, with e_sum and e_diff and the share of the excess in the sum.
- **Will's signatures, verbatim:** "cross-term mechanisms (Chebyshev-type, prime squares, since χ′² = 1) put the excess
  in the difference, with a deficit in the − half; twisted-family mechanisms (central zeros or root numbers) put it
  in the sum, with both halves in excess; the mirror candidate shows as a difference between mirrored and unmirrored
  R."
- **Cell readings** (β 0.40 and 0.45; k ≥ 8 of 9):
  - TWISTED-FAMILY iff both halves exceed (★) in ≥ 8 fields;
  - CROSS-TERM iff ΔR⁺ > ΔR⁻ in ≥ 8 fields and the minus half is below (★) in ≥ 8;
  - otherwise MIXED or NEITHER.
  - β 0.55 is descriptive.
- **Counts:** n⁺ − n⁻ per field and D′, descriptive (the Chebyshev-type candidate's own signature).

**L18b result (pueue 2366, 00:07 → 01:22 PST 11-05; 1.24 core-h, 0.62× price; report `fn1/FN1_L18B_REPORT.md`).**
- **Validity:** the plus-half anchor holds (L18 bit for bit), and the mirror identity holds (max |z| 2.22 over 189).
- **All six cells (D′ 5 / 13 / 17 × β 0.45 / 0.40) read CROSS-TERM pattern:**
  - the excess is in ΔR⁺ − ΔR⁻ (e_diff +0.039 to +0.054);
  - the minus half is below (★) in 8 of 9 fields in every cell;
  - the sum stays on (★) (e_sum −0.013 to +0.010; sum/2 between (★)'s X and N).
- **β 0.55:** no cross term.
- **Counts:** n⁺ − n⁻ < 0 in 25 of 27 cases, but |z| ≤ 0.75.
- **Post hoc, labelled:** −163 (and −67), the latest-splitting fields, carry a sum excess. That touches the L16
  candidate and is not tested, by Will's rule.
- Which cross-term mechanism (Chebyshev-type or prime squares) is open; Will's call.
- **Accepted (Will, 2026-11-05):** six cells CROSS-TERM; the sum in near-agreement with (★) (slightly above N in two
  cells, +0.007 and +0.010); root numbers and the mirror candidate excluded.

### L18c — magnitudes, the lattice scale, and a lattice-scale test (Will, 2026-11-05)

**Desk** (`fn1/lead/FN1_L18C_DESK.md`, numbers `fn1/lead/FN1_L18C_DESK.json`):
- **Magnitudes:** the Chebyshev diagonal |Σχ′|/N ≤ 1.8·10⁻⁵ and prime squares π(√X)/N = 1.5·10⁻⁵, both about 3,000×
  below the measured 0.04–0.05. **Both recorded as too small.**
- **Lattice scale:** k*(X, D) = 4π√X/(w√|D|), set by line spacing √|D|/2, units w and arc 2π√X/(wK); the mirror
  leaves it unchanged. It agrees with RW's x^{−1/2} sector remark for ℤ[i] (K = (π/2)√x), and k* = 2π·k_sat.
- **K = round(N₁^β), not N^(1−β);** N/K = N^(1−β).
- **K/k* in the L18 / L18b cells:** 0.009–0.042 (β 0.40), 0.023–0.113 (0.45) and 0.17–0.83 (0.55). So the cross
  term is seen only at K ≪ k*, where the lattice reading predicts none (a desk reading of seen data). It follows RW's
  K = N^½ crossover instead.
- **RW's stated range:** Conjecture 1.2 for 1 ≪ K ≪ N^{1−o(1)}, crossover at K = N^{1/2} (verbatim). All our K are
  inside it.

**RQ1 / RQ1-c, recorded only (no relabelling):** K/√X, K/N^½ and K/k* tabulated for every verdict cell.
- Only the RQ1-c P3 grid at β ≥ 0.55 (ℤ[√2] by analogy, and ℤ[i] at aK) and P4's ℤ[√2] at 10¹⁰–10¹² reach the
  lattice scale (K/k* 0.93–1.05 for P4; up to 12 on the P3 grid).
- The P3 window [0.51, 0.54] lies below it (0.40–0.82), and B2 and P1 are ≤ 0.13.

**Test, committed before computing** (`fn1/fn1_l18c_run.py`, `fn1/lead/fn1_l18c_analyse.py` with selftest, launcher
`run_fn1_l18c.sh`):
- **Sets:** D′ = 5; X prefixes 2·10⁹, 6.3·10⁹, 2·10¹⁰ × β 0.40 / 0.45 / 0.50 / 0.55, with K(X, β) = round((N₁·n(X)/n(X*))^β)
  (equal to K_P at X*). At each: R for the full set and both halves (e_diff).
- **Harmonics:** c(k) = S_k S_k^χ′/N to k = 4·10⁶ by histogram FFT, binned in k/k* and in absolute k, with the
  Parseval reconstruction of e_diff as a pipeline check.
- **Anchors at X*:** the references (D2 (b)) and L18b's halves, bit for bit.
- **Signatures:**
  - Will's lattice signatures, verbatim in the analysis;
  - the zero-correlation alternative, stated before computing: c > 0 below k_sat = k*/2π and ≈ 0 above k*;
    e_diff decreasing in K/k*; a cutoff (not an onset) following k*(D).
- **Cost:** price 1.5 core-h, about 1.05 expected; stop at 1.9.
- **Desk accepted; the lattice explanation for L18 is WITHDRAWN (Will, 2026-11-05, verbatim):** "With K = N^β, the
  cross term appears at K ≪ k* and is absent nearest k*." Task 2493 is read against the zero-correlation alternative.
  The lattice signatures stay in the analysis as committed.
- **L18c result** (pueue 2493; 1.48 core-h, 0.99× price; report `fn1/FN1_L18C_REPORT.md`).
  - **Validity:** anchors bit for bit; the Parseval reconstruction agrees in all 108 cells.
  - **Readings as committed:** (a) ZERO-CORRELATION (ρ(e_diff, K/k*) −0.61; 84% of the K/k* < 0.05 cells above
    2 SE); (b) MIXED (6 zero-correlation, 3 neither, 0 lattice); (c) NEITHER (the onset/cutoff detector was driven by
    single noisy bins).
  - **Where c(k) lives:** > 0 from the smallest k to about 0.03–0.1 k* (0.2–0.7 √N). Sign change at 0.06–0.18 k*
    (median about 0.12 k*, about 0.75 k_sat; 0.26–1.36 √N). Negative lobe over about [0.1, 0.3)·k*. About 0 above
    k*, except −67 and −163 (+0.007, +0.010 at [1, 3)·k*).
  - The scale follows k* ∝ 1/(w√|D|), not √N. e_diff falls with K/k* and vanishes at β 0.55 at all three X.
- **L18d desk** (`fn1/lead/FN1_L18D_BK_DESK.md`; derivation and predictions committed first, af0d3c85).
  - The BK-type cross-correlation reduces to the Chebyshev diagonal: the Rankin–Selberg L_K(s, χ′∘N) has no pole,
    and the off-diagonal HL local factor σ_{D′}(m) vanishes for every m.
  - Predicted: about 2–4·10⁻⁵, negative, flat in β, no tie to ΔR★.
  - Measured: +0.04–0.05, positive, β-dependent, and ρ = e_diff/ΔR★_N = 0.38–0.53 stable across D′ (the "1.4×").
  - **Excluded at this order.** The open constraint is R^± − R_ref ≈ ΔR★_N(1 ± ρ), ρ ≈ 0.4 in the coarse windows and
    → 0 past saturation. The measured cross term is inconsistent with the derivation's independence assumption at
    this order; the source isn't identified.
- **L18c accepted (Will, 2026-11-05):** (a) ZERO-CORRELATION shape, (b) MIXED, (c) failed as designed, with the c(k)
  profile as the usable result. The BK cross term is excluded at this order.
- **Sum-rule check** (`fn1/lead/fn1_l18c_sumrule.py` → `fn1/results/l18c/FN1_L18C_SUMRULE.json`; from the existing
  binned c(k), no new compute):
  - Σ_k c(k), flat weights over k = 1 … 4·10⁶, is within 2 SE of 0 in 26 of 27 field × X cells (max |z| 2.15).
  - **Power caveat:** the flat sum's SE (about 1,800, from 4·10⁶ terms of per-k noise about 0.9) exceeds the
    positive low-k part it would have to cancel (+200 to +960, at most 0.53 SE). So the flat sum cannot by itself
    tell compensation from no compensation.
  - The sharp form is the window-weighted one: e_diff at β 0.55 (K/k* 0.17–0.83) is +0.001 ± 0.004, against +0.04
    in the coarse windows. The low-k part is cancelled to about 10% by K ≈ k*.
  - **Recorded (Will's wording, 2026-11-06; replaces "forced"):** The negative lobe is attributed to R⁺ − R⁻ → 0
    past saturation, by argument. The data check is underpowered (SE ≈ 1,800 against a positive part of +200 to
    +960) and neither confirms nor refutes it. The open item is the positive low-k part.

### L18e — D′ discriminator (design committed before computing; Will, 2026-11-05)
- **What:** harmonic-resolved c(k) for D′ = 5, 13, 17 on the h = 1 sets at X* (`fn1/fn1_l18e_run.py`; analysis
  `fn1/lead/fn1_l18e_analyse.py`; selftest passes every branch).
- **Anchor:** D′ = 5 must reproduce L18c's k/k* bins bit for bit.
- **Predictions (Will, verbatim):** "Untwisted-structure prediction: the crossing stays at about 0.12 k* for every
  D′. Between-conductors prediction: the crossing moves down about ∝ 1/D′."
- **Estimator:** quarter-decade k/k* bins, coarser than L18c (c). The crossing is the lower edge of the first bin at
  x ≥ 0.01 with z ≤ −3, after a bin with z ≥ +3.
- **Reading,** on the median over fields of x_c(D′)/x_c(5): UNTWISTED iff it is in [0.67, 1.5]; BETWEEN-CONDUCTORS
  iff it is in [0.256, 0.577] (13) or [0.196, 0.441] (17); else NEITHER.
- **Cost:** price 0.5 core-h, about 0.3 expected; stop at 0.63.
- **Result** (pueue 2704; 0.51 core-h; report `fn1/FN1_L18E_REPORT.md`):
  - **Anchor:** D′ = 5 equals L18c bit for bit.
  - **Readings as committed: UNDETERMINED** for D′ = 13 and 17. The crossing estimator found too few fields (3 and
    4 of 9): the strong negative bin present for D′ = 5 at [0.1, 0.178)·k* is weak and spread for the larger D′.
  - **Post hoc (labelled):** pooled over fields, the positive region ends at about 0.1 k* (D′ 5) and about 0.032 k*
    (13 and 17). The ratio 0.32 is near between-conductors (0.29–0.38) and far from untwisted (1). The negative lobe
    is placed inconsistently.
  - A re-test keyed on the end of the positive region, with finer bins over 0.01–0.1 k*, is Will's call.
  - **Ruling (Will, 2026-11-05 evening):** the D′ = 13 / 17 c(k) have been viewed, so they stand as committed
    (UNDETERMINED). Any re-keyed test runs on fresh characters only (D′ = 29, 41), committed first: L18f.

### L18f — the D′ test re-keyed to the end of the positive part, fresh characters D′ = 29, 41 (committed before computing; Will, 2026-11-05 evening)
- **What:** c(k) for D′ = 5 (the reference, already viewed), 29 and 41 on the h = 1 sets at X*, binned in eighth-decade
  k/k* bins (`fn1/fn1_l18f_run.py`; analysis `fn1/lead/fn1_l18f_analyse.py`).
- **Anchor:** D′ = 5 must reproduce L18e's quarter-decade bins bit for bit.
- **Why re-keyed:** L18e keyed on the first strong negative bin, but that lobe is attributed, by argument, to
  R⁺ − R⁻ → 0 past saturation (Σ_k c ≈ 0), so its place partly reflects the bookkeeping. The rationale stands on the
  argument; the data check neither confirms nor refutes it (Will, 2026-11-06). The code docstrings (hash-pinned) still
  say "forced"; this wording supersedes them. The open item is the positive part, so
  L18f reads where that part ends.
- **Estimator,** pooled over the nine fields in k* units:
  - the run starts at the first bin with z ≥ +3;
  - it ends at the first bin with z ≤ −2, or at the first of two consecutive bins with z < +1;
  - x_end is that bin's lower edge.
- **Readings,** on r = x_end(D′)/x_end(5):
  - UNTWISTED iff r ∈ [0.5, 2];
  - BETWEEN-CONDUCTORS iff r ∈ [0.086, 0.345] (29) or [0.061, 0.244] (41);
  - else NEITHER; UNDETERMINED if an end is undefined.
- **Predictions:** untwisted, an end at about 0.1 k*; between conductors, about 0.017 k* (29) and 0.012 k* (41).
- **Power (synthetic, committed):**
  - P(correct) is 0.92–0.999 with a negative lobe present, and 0.87–0.94 without one;
  - misreading as the other signature: up to 3% (a between-conductors truth with no lobe).
- **Cost:** price 0.55 core-h (L18e measured 0.51 for the same work); stop at 0.69.
- **Result (pueue 2802): STOPPED by its cost rule after one field** (−7: 335 CPU-s, projected 0.84 core-h > 0.69).
  No reading. The stopped record is unopened on spot (sha256 05d47895…), so D′ = 29 / 41 remain unviewed. The price
  was mine and was low (−7 took +50% over L18e; the cause is not identified). Relaunching at a new price is Will's
  call. `fn1/FN1_L18F_REPORT.md`.
- **Relaunch approved (Will, 2026-11-06)** at the measured ~0.84 core-h, stop above 1.25× (~1.05), per-launch ratio, no
  code change. `fn1_l18f_run.py` runs byte-identical (3153e8b9). Its module constant PRICE_CORE_H is set to 0.84 by
  the launcher (`run_fn1_l18f_r2.sh`), which is the only way to move the stop without editing the hashed file.
  - Before anything is opened, `cmp_l18f_minus7.py` (python -I, prints no values) compares the relaunch's −7 with the
    stopped record. File-level cmp must differ by construction (status, price, field count). The check is that the
    −7 field object, serialized canonically, is byte-identical. Otherwise: report.
  - Load: no load history exists on spot (no sysstat). The relaunch samples /proc/loadavg every 60 s. For the
    earlier runs, see `fn1/FN1_L18F_REPORT.md`.
- **Relaunch result (pueue 3150; 0.71 core-h, 0.85× the 0.84 price): BETWEEN-CONDUCTORS for D′ = 29 and for
  D′ = 41, as committed.**
  - Checked before opening: −7 byte-identical to the stopped launch; the files differ only in status, price and field
    count.
  - The positive part of pooled c(k) ends at 0.018 k* (29) and 0.013 k* (41), against 0.10 k* for D′ 5. Ratios
    0.178 / 0.133, against between-conductors 0.172 / 0.122 and untwisted 1.
  - The positive part's size is the same across D′ (pooled mean c 0.030–0.035); its extent falls about ∝ 1/D′.
  - 29 and 41 are one bin apart (the quantisation), so they are not separated from each other.
  - Post hoc: the reading holds at run thresholds +1.5 and +2 (both ends at 0.01 k*).
  - The negative lobe is weak and irregular for the fresh characters, as in L18e.
  - The slowdown recurred (+45% per field, including −7 at a near-idle start). Binning and chi() are measured
    negligible; the cause is not identified.
  - `fn1/FN1_L18F_REPORT.md`; checker `verify_fn1_l18f.py` (red path: reading tampered, rejected).

## Status
L1 and L2 have no theory-fixed prediction yet. The routes in progress: the R₂ phase (`ph2r2/`, pair correlation with
the arithmetic lower-order terms, fresh heights) and the Conrey–Snaith next-order spacing project
(`ph2/SCOPE_CS_SPACING.md`, GO after the R₂ seal).

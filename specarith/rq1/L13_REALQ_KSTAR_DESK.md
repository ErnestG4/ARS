# ℤ[√2]: the lattice-resolution scale in the log|α/α′| coordinate (desk)

**Brief (Will, 2026-11-05 evening, verbatim):** "ℤ[√2] (desk only): derive the lattice-resolution scale for a real
quadratic field in its log|α/α′| coordinate. Then restate its K/k* for the β 0.55 cells."

Desk only. The numeric check uses lattice points, not primes (`rq1_l13_realk_check.py` →
`results/l13/L13_REALK_CHECK.json`, sha256 12f7bd41…).

## Set-up

- Embed α ↦ (x, y) = (α, α′) ∈ ℝ². O_K = ℤ[√2] is a lattice of covolume √D = √8, with D = 8.
- The norm band 0 < |xy| ≤ X is a hyperbolic region.
- Write |x| = √n·e^u and |y| = √n·e^(−u), so n = |N α| and u = ½ log|α/α′|. Then dx dy = dn du.
- The archive's angle (`rq1_angles.py`) is θ = log|α/α′|/(2 log ε) = u / log ε mod 1, with ε = 1 + √2.
- The unit ε acts as the hyperbolic rotation u → u + log ε. It is a lattice automorphism, so θ mod 1 is one unit orbit.
- A θ-window of width 1/K is a u-interval Δu = log ε / K. In the plane that is a sector between two lines through 0.

## Fourier form (as FN1_L18C_DESK.md (b), with the circle replaced by the hyperbola)

**The dual lattice.** Under the plane's dot product (x, y)·(x′, y′) = Tr(α β), the dual lattice is the embedded
codifferent 𝔡⁻¹ = (1/√8)·O_K. A dual vector ξ = (β, β′) with β ∈ 𝔡⁻¹ labels the family of lattice lines
perpendicular to ξ.

**Where a family enters harmonic k.**
- The phase of e(kθ)·e(−ξ·(x, y)) along the norm curve |xy| = n is 2π[k u / log ε − √n(β e^u + β′ e^(−u))].
- It is stationary where k / log ε = √n (β e^u − β′ e^(−u)).

**When N(β) < 0** (β and β′ of opposite sign: lines that are radial somewhere in the band):
- the right side is at least 2√n·√|N β|, with the minimum where the lines are radial;
- so the family reaches harmonic k from the norms n ≤ (k / (2 log ε √|N β|))², and reaches the outer norm X at the
  turning point k = 2 log ε · √X · √|N β|.

**When N(β) > 0** (lines tangent to the norm curve somewhere): a stationary point exists at every k. These are the
counting-boundary terms. For the disc they are the ℓ ≈ 0 end of each family.

**The widest radial family.** β ∈ 𝔡⁻¹ with N(β) < 0 means β = γ/√8 with N(γ) > 0, so |N β| = N(γ)/8 ≥ 1/8, with
equality at γ = 1, i.e. β = 1/√8 = √2/4. That is the family of lines parallel to α = 1, the direction (1, 1), radial at
u = 0 (θ = 0), with spacing |ξ|⁻¹ = 2.

**Result.**

  **k*_ℝ(X) = 2 log ε · √X / √D = log(1 + √2) · √(X/2) ≈ 0.6232 √X** for ℤ[√2].

- **Sector form (cross-check).** At u = 0 the sector's transverse width at norm X is √(2X)·Δu. It drops below the
  family's spacing 2 when K > log ε · √(X/2). That is the same k*.
- **Equality with the analogy.** This is exactly the analogy value used so far (k* = 2R√X/√8, R = log ε, from the
  conductor scale k_sat = R√X/(π√8) times 2π). The analogy and the derivation coincide.
- **The general real quadratic form.** k*_ℝ = 2 log ε · √(m/D) · √X, with m the least positive norm of an element.
  So m = 1 always (γ = 1). θ is defined with the fundamental unit ε as above, whether N(ε) = +1 or −1.
- **Comparison with the imaginary case.** There k* = 4π√X/(w√|D|) = 2π|ξ|√X/w with |ξ| = 2/√|D|, and the factor
  2π/w is the unit circle's period over the unit group. Here the period in u is log ε, so the same construction gives
  2 log ε √X/√D.

## Numeric check (lattice points of norm ≤ X; desk; not primes)

Median |S_k|²/n over k in bins of k/k*, k* derived:

| k/k* | 0.3–0.6 | 0.6–0.7 | 0.7–0.8 | 0.8–0.9 | **0.9–1.0** | 1.0–1.1 | 1.1–1.2 | 1.2–1.35 | 1.35–1.5 | 1.5–2.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| ℤ[√2], X 10⁶ | 4.3 | 9.5 | 7.5 | 10.6 | **17.3** | 4.1 | 11.1 | 8.9 | 10.0 | 7.8 |
| ℤ[√2], X 4·10⁶ | 4.8 | 6.3 | 8.4 | 8.9 | **16.4** | 9.6 | 7.4 | 8.6 | 10.1 | 17.0 |
| ℤ[i], X 10⁶ | 0.36 | 0.69 | 1.9 | 2.0 | **2.2** | 0.34 | 0.92 | 0.17 | 1.05 | 0.49 |
| ℤ[i], X 4·10⁶ | 0.40 | 0.99 | 2.8 | 1.0 | **3.9** | 0.22 | 0.27 | 3.2 | 0.56 | 0.35 |

- **Both fields peak in the bin just below k*,** at both X, so the scale moves with √X as derived. For ℤ[i] this is the
  Airy turning point of J_ℓ, and the drop above 1.0 is the known edge.
- **The shapes differ.**
  - ℤ[i] falls by 6–18× just above k*.
  - ℤ[√2] has no comparable drop: its |S_k|²/n stays at 7–17 above 1.1 k*, against 0.2–3 for ℤ[i]. That fits the
    hyperbolic picture, where radial families are fully present above their turning points rather than cut off.
- **The levels differ.** ℤ[√2]'s lattice sums are 4–12× larger at every k/k* shown.
- **Caveat.** These are sums over all lattice points with a sharp norm cutoff. Primes thin the lattice, and the L13
  slices are annuli of primes, so this checks the scale, not the size of any effect on R.

## K/k* for the β 0.55 cells, restated (now derived, no longer "by analogy")

The numbers are unchanged, because the derived k* equals the analogy value.
- **L13 slices, β 0.55, K = 57,801** (`results/l13/L13_KSTAR.json`). K/k* at the median norm, with the outer norm in
  brackets:
  - slice 0: **1.33 (0.93)**
  - slice 1: 0.75 (0.65)
  - slice 2: 0.57 (0.52)
  - down to slice 8: 0.30 (0.29)
  - The earlier "0.93–1.33 (slices 0–1)" was slice 0's outer-to-median range. Slice 1 is at 0.65–0.75.
- **RQ1-c P4 at β 0.55:** 0.93 / 0.99 / 1.05 at 10¹⁰ / 10¹¹ / 10¹², unchanged.
- **Against the ℤ[i] switch** (between slice-0 K/k* 0.68 and 0.87; 3b429e7d): ℤ[√2]'s β 0.55 slices sit at 1.33 at
  slice 0, past the ℤ[i] switch on the derived scale. They read "consistent" (model/empirical 1.94 [0.88, 3.01]).
- **The counter-evidence therefore stands, on a derived scale.** If the excess were set by K/k* alone, ℤ[√2]'s β 0.55
  slices should have read "above".
- **What remains open is the shape.** The check shows the real field's lattice structure has no sharp edge at k* (the
  table above). A mechanism tied to the ℤ[i]-type edge, rather than to the scale alone, need not appear in ℤ[√2]. That
  is a possibility, not a result.

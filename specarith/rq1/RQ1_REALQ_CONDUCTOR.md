# The analytic conductor of the angle characters of a real quadratic field, and where ℤ[√2] sits

**Brief (Will, 2026-11-04, verbatim):** "Desk only, no compute, optional when idle: derive the analytic conductor of
the angle characters for real quadratic fields, including how the regulator enters. State what it predicts for
ℤ[√2]'s position in RQ1 relative to ℤ[i] and ℤ[ω]."

**Status:** desk derivation. No data computed. It generalises `RQ1_STEP0.md` §3, which did ℤ[√2] alone (constant
4.62). The numbers below are arithmetic on closed forms.

## 1. Set-up

K = ℚ(√d), discriminant d_K > 0, ring of integers O_K. Let ε > 1 be the fundamental unit, so that O_K^× = ±ε^ℤ, and
let R = log ε be the regulator. For π ∈ O_K, π′ is its conjugate.

**The angle** (RQ1's definition, `RQ1_SEAL.md`): θ(π) = log|π/π′| / (2R) mod 1.

**It is well defined on principal ideals for either sign of N(ε).**
- εε′ = N(ε) = ±1, so |ε′| = ε⁻¹.
- For u = ±εⁿ, |u/u′| = ε²ⁿ, so θ(uπ) = θ(π) + n.
- When N(ε) = −1, nothing changes: the absolute values remove the sign.
- With h_K = 1, θ is defined on every ideal. With h_K > 1 it is defined on principal ideals only. That is FN1-h2's
  situation, where the class group enters through the genus character (§4).

## 2. The characters and their conductor

**The characters.** λ_k(𝔞) = e(kθ(𝔞)) = |π/π′|^{iν_k}, with ν_k = πk / R.
- Each is a unitary Größencharakter with trivial finite modulus.
- Its infinity type is x ↦ |x₁|^{iν_k} |x₂|^{−iν_k}, one factor per real place. It is unit-invariant, because
  |εⁿ/ε′ⁿ|^{iν_k} = ε^{2niν_k} = e^{2πikn} = 1.
- Its gamma factor is Γ_ℝ(s + iν_k) Γ_ℝ(s − iν_k).
- Since λ_k(𝔭′) = λ_{−k}(𝔭), the split-prime coefficients 2 cos 2πkθ are real, and L(s, λ_k) = L(s, λ_{−k}).

**The analytic conductor** (Iwaniec–Sarnak, at s = ½): q(λ_k) ≍ d_K · Π_v (3 + |μ_v|), with |μ_v| = ν_k at both real
places. So:

  **log q(λ_k) = 2 log|k| + C_F + o(1),  C_F(real) = log(d_K · π² / R²).**

**How the regulator enters.** Only through the spectral parameter ν_k = πk/R.
- The unit lattice fixes the period 2R of log|π/π′|.
- Frequency k on the unit circle is therefore frequency πk/R in the archimedean variable.
- A smaller regulator means a larger conductor for the same k.

**The dictionary with the imaginary case.**
- In an imaginary quadratic field, λ_k = (π/|π|)^{wk}, with gamma factor Γ_ℂ(s + w|k|/2), so q ≍ |D|(wk/2)² and
  C_F = log(|D|(w/2)²): FN1's C_F.
- The torsion w sets the period 2π/w of arg π. In the real case, the regulator sets the period 2R of log|π/π′|.
- The two spectral parameters correspond as **w/2 ↔ π/R**.

## 3. The same identity as FN1: C_F is an L-value expression at h = 1

The class-number formulae are:
- real: L(1, χ_d) = 2hR/√d;
- imaginary: L(1, χ_D) = 2πh/(w√|D|).

Substituting them into C_F gives:
- **real:** C_F = log(d π²/R²) = log(1/L(1, χ_d)²) + 2 log 2π + 2 log h;
- **imaginary:** C_F = log(|D|(w/2)²) = log(1/L(1, χ_D)²) + 2 log π + 2 log h.

Consequences:
1. At h = 1 a real field's conductor constant equals an L(1) expression exactly, as for FN1's h = 1 fields. So RQ1
   and FN1 stages 1–2 cannot tell the conductor from L(1) on ℤ[√2] either. FN1-h2's CONDUCTOR (accepted as sealed)
   is the only separation, and it is on imaginary fields.
2. The regulator never appears separately from L(1)·√d/h, so C_F is set by h and L(1), not by d alone. For fields
   whose regulator is large (R ~ √d), C_F stays bounded as d grows. For imaginary fields it grows like log|D|.
   (Desk remark; nothing here tests it.)

**Two cautions.**
- **Narrow class.** When N(ε) = −1 there are also characters sgn(N𝔞)·|π/π′|^{iπ(k+½)/R}: half-integer frequencies,
  twisted by the sign of the norm. RQ1's θ (mod 1, absolute values) does not see them. A statistic on the signed
  angle would, and its conductor constant would be the same expression at k + ½.
- **h > 1.** The angle is defined on principal ideals. The principal projection (1 + ψ)/2 adds the twisted family, as
  at FN1-h2. By §3 that family shifts C_F by 2 log h relative to an L(1) reading. That is the FN1-h2 contrast,
  available in real fields too (for example ℚ(√10), h = 2).

## 4. Prediction for ℤ[√2] in RQ1, against ℤ[i] and ℤ[ω]

ℤ[√2]: d_K = 8, ε = 1 + √2, N(ε) = −1, R = log(1 + √2) = 0.88137, π/R = 3.5644.

| Field | Conductor constant C_F | Same via L(1) | ΔC from ℤ[√2] | Scale a = e^{ΔC/2} |
|---|---|---|---|---|
| ℤ[i] (D = −4, w = 4) | log 16 = 2.773 | L(1, χ₋₄) = π/4 | 1.849 | 2.520 |
| ℤ[ω] (D = −3, w = 6) | log 27 = 3.296 | L(1, χ₋₃) = π/(3√3) | 1.326 | 1.940 |
| **ℤ[√2]** (d = 8) | **log(8π²/R²) = 4.621** | L(1, χ₈) = 2R/√8 = 0.6232; log(1/L²) + 2 log 2π = 4.621 | 0 | 1 |

**What (★) predicts** (leading order; Rudnick–Waxman's form plus the conductor constant, as in FN1 and RQ1 Step 0):
- **Order:** at matched X and K, R_ℤ[i] < R_ℤ[ω] < R_ℤ[√2] wherever R rises with C (the rigidity range up to the
  crossover). ℤ[√2] is the least rigid of the three.
- **Scale:** in the continuum, R_ℤ[√2](K) = R_ℤ[i](2.520·K) = R_ℤ[ω](1.940·K). A plot against log K shifts ℤ[√2] by
  log a: 0.924 relative to ℤ[i] (RQ1's collapse constant) and 0.663 relative to ℤ[ω].
- **On FN1's C axis:** ℤ[√2] sits at 4.621, between −67 (4.205) and −163 (5.094), nearly midway (0.42 above, 0.47
  below).
- **The crossover** (K ≈ √N up to the conductor) moves by ΔC/2 in log K: earliest for ℤ[√2], then ℤ[ω], then ℤ[i].

**What the record already shows (seen data; quoted, not recomputed):**
- **RQ1 collapse (`RQ1_FINDINGS.md` §5, post hoc):** against ℤ[i], the shift by log 2.520 accounts for the field
  difference at the crossover (D / prediction 1.01–1.30). In the rigidity range it accounts for only a quarter to
  three quarters of it, with the shortfall larger at 10¹¹.
- **FN1 stage 1:** placement PASS, R_−67 < R_ℤ[√2] < R_−163 at β 0.55.
- **FN1 stage 2:** between −67 and −163 at β 0.45 only (descriptive).
- So the ordering prediction agrees with the record where it was tested. The scale holds near the crossover but not
  in the rigidity range.
- FN1-h2's §3 (e) found (★)'s X-dependence off in level on the same statistic, and L18 is open at β 0.45 / 0.40. Any
  quantitative use of a here inherits both.

**Not derived here:** lower-order terms (Chen et al.'s route; the Euler factor at 2 and the inert primes differ
between the fields), and the ℤ[ω] scale against data. RQ1's ℤ[ω] cells (RQ1-c, L13) are seen data and were not
re-examined for this note.

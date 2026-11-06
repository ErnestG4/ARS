# L18d desk: the lower-order cross-correlation between L(s, f_k) and L(s, f_k ⊗ χ′), Bogomolny–Keating type

**Brief (Will, 2026-11-05, verbatim):** "Desk, after the test: derive the lower-order cross-correlation term between
L(s, f_k) and L(s, f_k ⊗ χ′) (Bogomolny–Keating-type arithmetic factor). State its predicted dependence on D′ and β
before comparing with the measured roughly 1.4× ratio, constant across D′ = 5, 13 and 17."

**Order kept.** §1–§3 (derivation and predictions) are committed on their own, before §4 (comparison) is written.
This is a sketch at the level of the BK heuristic and the ratios conjecture, not a proof.

## 1. Set-up

- **The two families.** f_k is the CM form of λ_k (weight wk + 1, level |D|), so L(s, f_k) = L(s, λ_k). The twist is
  L(s, f_k ⊗ χ′) = L(s, λ_k ⊗ χ′∘N), with conductor |D|·D′² and root number +1 (L18b covariate).
- **The prime sums,** over the mirrored set of split prime ideals 𝔭 with N𝔭 ≤ X:
  - S_k = Σ_𝔭 (λ_k(𝔭) + λ̄_k(𝔭));
  - S_k^χ′ = Σ_𝔭 χ′(N𝔭)(λ_k(𝔭) + λ̄_k(𝔭)).
- **The measured cross term** is c(k) = S_k S_k^χ′/N, and e_diff(K) = 2Σ_{k ≥ 1} w_K(k) c(k) (Parseval; L18c).
- **Expanded:** S_k S_k^χ′ = Σ_{𝔭, 𝔮} χ′(N𝔮)·(λ_k(𝔭) + λ̄_k(𝔭))(λ_k(𝔮) + λ̄_k(𝔮)). Through the explicit formula this is
  the cross-correlation of the zeros of L(s, f_k) and L(s, f_k ⊗ χ′).
- **BK's decomposition.** For a single L-function, Bogomolny–Keating write the two-point function as the
  mean-density product plus two arithmetic terms: a diagonal term (𝔭 = 𝔮) and an off-diagonal term (𝔭 ≠ 𝔮). The
  off-diagonal term is fed by Hardy–Littlewood pair correlations with a singular series. The same split applies to the
  cross-correlation of two L-functions.

## 2. The two terms

**(i) Diagonal, 𝔭 = 𝔮.**
- It contributes Σ_𝔭 χ′(N𝔭)(2 + λ_{2k}(𝔭) + λ̄_{2k}(𝔭)).
- As a Dirichlet series this is the Rankin–Selberg product L(s, f_k ⊗ f̄_k ⊗ χ′) = L_K(s, χ′∘N)·L(s, λ_{2k} ⊗ χ′∘N),
  with L_K(s, χ′∘N) = L(s, χ′) L(s, χ′χ_D).
- χ′∘N is a nontrivial character, so **there is no pole at s = 1 and no main term.** That is BK's arithmetic factor
  with no polar part: the cross-correlation analogue of the (log ζ)'' term reduces to the regular function
  (log L(s, χ′)L(s, χ′χ_D))'' at s = 1.
- In the prime sum it is the **Chebyshev diagonal** 2Σ_𝔭 χ′(N𝔭) (independent of k), plus Σ_𝔭 χ′(N𝔭)(λ_{2k} + λ̄_{2k})
  (oscillating in k, size about √N, averaging to 0 over a window of k).

**(ii) Off-diagonal, 𝔭 ≠ 𝔮.**
- Two prime ideals α, β at angle separation Δφ satisfy Im(βᾱ) = |α||β| sin Δφ, with Im(βᾱ) ∈ (√|D|/2)·ℤ. The
  integer m = Im(βᾱ)/(√|D|/2) plays the role of HL's shift h.
- The HL-type density of pairs with a given m carries a singular series S(m) = Π_ℓ σ_ℓ(m) over the prime ideals ℓ.
- The weight χ′(N𝔮) only changes the local factors at primes dividing D′. With residues independent at different
  primes (the HL / BK assumption):

  σ_{D′}(m) ∝ Σ_{a, b ∈ (O/D′O)^×, Im(b ā) ≡ m} χ′(N b).

- Substituting c = b ā (so b = c a / N a, and χ′(N b) = χ′(N c)·χ′(N a)⁻¹):

  σ_{D′}(m) ∝ [Σ_{c : Im c ≡ m} χ′(N c)] · [Σ_{a ∈ (O/D′)^×} χ′(N a)⁻¹] = 0,

  because a runs freely over the units mod D′ and χ′∘N is a nontrivial character of (O/D′O)^×.
- **So the off-diagonal BK term vanishes identically,** for every m, at the HL level of approximation.
  - The weight sits on one member of the pair only, and the other member's residue class is free.
  - For the same reason the ratios conjecture's cross terms for two distinct families give no polar contribution:
    there is no ζ_K-type pole in L(s, f_k ⊗ f̄_k ⊗ χ′).

**Result.** At this order the cross term is the Chebyshev diagonal alone:

  **c_BK(k) ≈ 2Σ_𝔭 χ′(N𝔭)/N + (a term averaging to 0 over k),**  so  **e_diff_BK(K) ≈ 2·Σ_𝔭 χ′(N𝔭)/N · Σ_k 2w_K(k) ≈ 2(n⁺ − n⁻)/N.**

## 3. Predictions (stated before comparing)

- **Magnitude:** |e_diff_BK| ≈ 2|n⁺ − n⁻|/N ≈ 2·10⁻⁵ to 4·10⁻⁵ (the L18c desk (a) value 1.8·10⁻⁵ at most, doubled
  for the mirror), plus O(N^{−½}) ≈ 3·10⁻⁵ of oscillating remainder.
- **Sign:** that of n⁺ − n⁻, i.e. the Chebyshev bias of χ′∘N on split primes, which favours non-residues. So mostly
  **negative**: n⁺ < n⁻ in 25 of 27 L18b cases.
- **β (K) dependence: none.** The diagonal is the same at every k, so e_diff_BK is flat in K (Σ_k 2w_K(k) ≈ 1 at every
  K). It predicts no difference between β 0.40, 0.45 and 0.55, and no sign change in c(k).
- **D′ dependence:** only through the size of the Chebyshev bias of χ′∘N. That is set by the low zeros of L(s, χ′) and
  L(s, χ′χ_D) near s = ½, of size about X^{−½}·log, and varies irregularly with D′ and D. **No proportionality to
  (★)'s ΔR★** (the twisted-family conductor term ½[R★(C + 2 log D′) − R★(C)]) is predicted: BK's diagonal does not
  know the twisted conductor.

## 4. Comparison with the measured cross term (written after §1–§3 were committed, af0d3c85)

**Measured** (L18b; e_diff = mean over the nine fields; ρ = e_diff/ΔR★_N). The BK column is the field mean of
2(n⁺ − n⁻)/N from the L18b counts (per field −3.6·10⁻⁵ to +1.0·10⁻⁵; the same at every β):

| D′, β | e_diff | ΔR★_N | ρ | ΔR⁺/ΔR★_N | ΔR⁻/ΔR★_N | BK prediction 2(n⁺ − n⁻)/N |
|---|---|---|---|---|---|---|
| 5, 0.45 | +0.045 | +0.085 | 0.53 | 1.44 | 0.38 | −2.0·10⁻⁵ |
| 5, 0.40 | +0.039 | +0.088 | 0.44 | 1.29 | 0.41 | −2.0·10⁻⁵ |
| 13, 0.45 | +0.043 | +0.109 | 0.40 | 1.41 | 0.61 | −1.7·10⁻⁵ |
| 13, 0.40 | +0.049 | +0.124 | 0.40 | 1.37 | 0.58 | −1.7·10⁻⁵ |
| 17, 0.45 | +0.043 | +0.113 | 0.38 | 1.44 | 0.68 | −1.5·10⁻⁵ |
| 17, 0.40 | +0.054 | +0.132 | 0.41 | 1.48 | 0.66 | −1.5·10⁻⁵ |
| 5 / 13 / 17, 0.55 | +0.001 / +0.003 / +0.001 | +0.044–0.048 | 0.01–0.06 | 0.88–1.01 | 0.83–0.97 | −2.0 / −1.7 / −1.5·10⁻⁵ |

**Prediction by prediction:**
- **Magnitude:** predicted about 2–4·10⁻⁵; measured +0.039 to +0.054. About 10³ times too small.
- **Sign:** predicted negative (n⁺ < n⁻ in 25 of 27 cases); measured positive in every cell.
- **β:** predicted flat in K. Measured: present in the coarse windows and absent at β 0.55. L18c's c(k) is positive
  below about 0.1 k* and changes sign into a negative lobe; the BK diagonal is the same at every k.
- **D′:** predicted irregular Chebyshev constants, with no tie to the twisted conductor. Measured: the cross term is a
  stable fraction of the twisted-family term, ρ = 0.38–0.53 (mean about 0.43) across D′ = 5, 13 and 17 while ΔR★_N
  itself grows from 0.085 to 0.132. Will's "about 1.4×" is ΔR⁺/ΔR★_N = 1 + ρ (1.29–1.48).

**Reading.** The BK-type lower-order cross-correlation, at the HL / ratios level derived here, does not account for
the cross term: it fails on magnitude, sign, β and D′. It is recorded as excluded at this order, with the Chebyshev
diagonal and prime squares (L18c desk (a)), which it contains.

**What the data require instead (descriptive):**
- **The constraint any mechanism must meet:** R^± − R_ref ≈ ΔR★_N·(1 ± ρ) + e_sum, with ρ ≈ 0.4 independent of D′
  in the coarse windows, ρ → 0 past saturation, and e_sum ≈ 0.
- **Equivalently:** Re⟨S_k S̄_k^χ′⟩ is positive at k ≲ 0.1 k*, and its window average is about 0.4 of the
  twisted-minus-base rigidity difference that (★) assigns through the conductor C + 2 log D′.
- **The measured cross term is inconsistent with the derivation's independence assumption at this order; the source
  isn't identified** (wording: Will, 2026-11-05). The assumption is the one used in §2 (ii): that a prime's residue
  class mod D′ (through χ′(N𝔭)) is independent of the angular pair structure around it.
- Descriptively, the + half (primes splitting further in K(√D′)) carries more coarse-scale angular rigidity structure
  than the − half, by an amount tied to the twisted conductor.
- A derivation without that assumption is not attempted here.

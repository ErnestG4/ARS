# CS08 errata packet, Step 1: what is claimed

**Paper.** J. B. Conrey and N. C. Snaith, "Correlations of eigenvalues and Riemann zeros", Commun. Number Theory Phys.
2(3) (2008) 477–536, doi:10.4310/CNTP.2008.v2.n3.a1; arXiv:0803.2795.

**Files** (cached in `~/specarith_lit_cache/ph2_next_order/`, not committed):
- v1 PDF `0803.2795.pdf`, sha256 02611191…;
- v1 e-print, sha256 4f627757…, with `n_correlation_10.tex` = `cs08_ncorr.tex`, sha256 2a883ed0…;
- journal PDF `cs08_cntp_journal.pdf`, sha256 decd4a26….

Labels are as in ERRATA_CS08_DESIGN.md (provisional).

## 1. Versions and equation numbers

**Versions.** arXiv v1 only (19 Mar 2008) and the journal version. See CS08_ERRATUM §1.1 and §4.0, checked 2026-10-14
and 2026-10-29. The literature agent re-checks this on 2026-11-09. *Located (checked).*

| | arXiv v1 (PDF p.) | journal (printed p.) | source line (v1) |
|---|---|---|---|
| E2: J*_{ζ,t}({a},{b₁,b₂,b₃}) | eq. (202), p. 41 | eq. (5.36), p. 531 | 2701 |
| E1: A*, §5.6 | eq. (206), p. 42 | eq. (5.40), p. 532 | 2729–2734 |
| E1: A*, §5.7 (auxiliary list) | eq. (211), p. 43 | eq. (5.45), p. 533 | 2781–2786 |

- The v1 numbers come from text extracted with pypdf on 2026-11-09. Equation tags in the extracted text: "(202)" after
  the J₁₃ line; "(206)" and "(211)" at the A* lines.
- **The sign is the same in both versions,** and in both copies of A*. *Located (checked)*, CS08_ERRATUM §1.1, §4.0.

## 2. Printed and proposed forms (smallest fragments)

**E2.** Journal eq. (5.36), p. 531, and v1 eq. (202), p. 41:

> J*_{ζ,t}({a},{b₁,b₂,b₃}) = **−** Σ_p z_p(1+a+b₁) z_p(1+a+b₂) z_p(1+a+b₃) log⁴p / p^{3+3a+b₁+b₂+b₃} + W₁(a,b₁;b₂,b₃) + …

- **Printed:** −Σ_p. **Proposed:** **+**Σ_p, with the rest unchanged.

**E1.** Journal eqs. (5.40) and (5.45), and v1 eqs. (206) and (211):

> A*(a₁,a₂,b₁,b₂) = Π_p [Z_p-ratio] × p^{−a₁−a₂−b₁−b₂} ( 1 **+** T₁ **+** T₂ )

- Here T₁ = z_p(1−a₁−b₁) z_p(1−a₂−b₁) z_p(b₂−b₁) / [z_p(1) z_p(−a₁−b₁) z_p(−a₂−b₁) z_p(1+b₂−b₁)], and T₂ is the same with
  b₁ ↔ b₂.
- **Printed:** (1 + T₁ + T₂). **Proposed:** (1 **−** T₁ **−** T₂), with T₁, T₂ and the prefactor unchanged.

## 3. Existing correction

**Already claimed in a third-party preprint; no author or journal erratum** (LIT_SEARCH.md).
- L. Monteiro de Carvalho, Zenodo 10.5281/zenodo.23653491 (25 Oct 2026; not peer-reviewed) states both corrections, with
  the same equation numbers and the same proposed forms.
- No restatement in the authors' later papers, and none among the citing papers checked.
- *Search (negative)* for an erratum: Crossref, zbMATH, MR Lookup.
- The journal page was not reachable, and the MathSciNet review was not read.

Earlier negative searches (CS08_ERRATUM §1.1):
- no later arXiv version;
- no corrigendum found on Snaith's publication list or the Bristol portal;
- arXiv:1212.5537 shows none;
- MathSciNet not checked.

## 4. The definitions each sign depends on (v1 source lines)

| Definition | Where | Used by |
|---|---|---|
| z_p(x) = (1 − p^{−x})^{−1} | l. 1406; restated l. 2359 | E1, E2 |
| Z_p(A,B) = Π z_p(1+α+β)^{−1}; Z_p(A,B;C,D) = Z_p(A,B)Z_p(C,D)/(Z_p(A,D)Z_p(B,C)) | l. 1406–1411 | E1 (the prefactor) |
| 𝒜_ζ = Π_p Z_p(A,B;C,D) ∫₀¹ 𝒜_{p,θ} dθ (eq. Azeta) | l. 1402–1404 | E1 |
| 𝒜_{p,θ}, with z_{p,θ}(x) = (1 − e(θ)p^{−x})^{−1}; e(θ) = exp(2πiθ) | l. 1412–1418 (eq. Aptheta) | E1 |
| ℛ_{ζ,t} = Σ_{S⊂A, T⊂B, \|S\|=\|T\|} X_t Z_ζ 𝒜_ζ(S̄+T⁻, T̄+S⁻; C, D); T⁻ = negatives | l. 1395–1440 (Conj. ratiozeta) | E1 (S = A, T = B gives A*'s arguments (B⁻, A⁻; A, B)), E2 |
| X_t(S,T) → e^{−ℓ(ΣS + ΣT)}, ℓ = log(t/2π) | l. 1450 (eq. chiapprox) | E2 |
| J_{ζ,t}(A;B) = mixed derivatives of ℛ at C = A, D = B (Theorem Jzeta); J = J* in the stated region | l. 1495–1500 (eq. defJzeta) | E2 |
| R_{ζ,t,n} through Σ over **distinct** zeros of f = (2π)^{−n} ∫ (1/T)∫ R dt f + O(T^{1/2+ε}) | l. 2234–2241 (Thm. mainzeta); restated l. 2341 | S3-E2 (positivity) |
| The prime sum is indexed over primes p, one term per p; no prime powers enter (it comes from log 𝒜 at first order in each shift) | the form of (5.36) | E2 |

**Contour orientation.** The θ-integral is over [0, 1] (real). The only contour is the residue evaluation of the
θ-integral as (1/2πi)∮_{|x|=1} with x = e(θ), which is fixed by e(θ) = exp(2πiθ). No other orientation choice enters
either sign.

**Ruling out convention.**
- **E1.** *Shown* (results/s3_e1.json). Under all 32 relabelings of the shifts (16 sign patterns, with and without
  swapping A and B), at three points:
  - the printed factor stays ≥ 0.83 away from 1 (median, p > 10⁹; minimum over the 96 cases 0.8399, written "≥ 0.84" until 2026-11-09), and tends to 2p^{−Σ} − 1;
  - the paper's own definition (eqs. Azeta, Aptheta) tends to 1.
  - So no relabeling of the paper's conventions makes the printed bracket consistent with its definition.
  - The remaining conventions (z_p, e(θ)) are stated explicitly in the paper.
  - *Status: inconsistent with eqs. (Azeta)/(Aptheta) under the paper's own conventions.*
- **E2.** *Shown* (check_ratios_j.py, results/check_ratios_j.json).
  - At p ≤ 7 and 12 points, J₁₁, J₁₂ and J₂₂ equal the paper's definition (Theorem Jzeta) under one set of
    conventions, to ≤ 3.5e-16 relative.
  - J₁₃ misses by exactly −2 × its prime-sum term. With only that term's sign flipped it matches to ≤ 3.5e-15, so the
    three W₁ terms are right as printed.
  - A convention change (the sign of the shifts, of the log-derivative, or the orientation of ℛ's sets) acts on whole
    J*'s, so it cannot flip one term inside J₁₃ while leaving the W₁ terms and the other J*'s matching.
  - *Status: inconsistent with eq. (defJzeta) under the paper's own conventions.*

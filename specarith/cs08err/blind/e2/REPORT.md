# E2 blind re-derivation: the agent's report, verbatim

Recorded 2026-11-09, before any comparison with the printed or corrected form.

**Agent and input.** A fresh-context general-purpose agent. It was given only:
- `TASK.md` (sha256 ef46b03c…);
- `paper_general_theory.tex`: CS08 v1 source lines 1380–2371, sha256 38728193…; no examples sections.

**Process.**
- The agent's Write tool refused to save REPORT.md: "Subagents should return findings as text, not write report files".
- The agent returned the content as text instead. It is copied below unedited (its first paragraph is about that
  refusal).
- Its `j13.py` and `check_output.txt` are kept beside this file.
- The agent states that it used only the excerpt, and no other file or the web. This was not enforced.
- **Note on blinding.** The task file did not name E2 or a sign. The agent's closing paragraph refers to "the E2
  question", presumably taken from its directory name `e2/`, and it discusses the effect of reversing the sign. Its
  derivation and numbers come before that paragraph.

---

## E2 blind derivation: J_{ζ,t}({a};{b1,b2,b3})

**REPORT.md was not written.** The harness blocked my Write call ("Subagents should return findings as text, not write report files"), and I did not get around the block. Everything REPORT.md should hold is below, so please save it to /home/combust/tmp/claude/cs08blind/e2/REPORT.md. Files that are on disk:
- /home/combust/tmp/claude/cs08blind/e2/j13.py — closed form; `--check` runs both independent checks.
- /home/combust/tmp/claude/cs08blind/e2/check_output.txt — check results.

I used only paper_general_theory.tex, and no other files or the web. U = ∅. X_t(S,T) is replaced by exp(−ℓ(Σ_S α̂ + Σ_T β̂)), with ℓ = log(t/2π) = 14.762027259244472 at t = 16 190 000.

### 1. Closed form
Write x_k = a + b_k, and for each k let {i,j} = {1,2,3}∖{k}.

```
J = P0 + Σ_{k=1}^{3} Q_k · 𝒜(x_k) · [ 𝓗_k(b_i)·𝓗_k(b_j) + 𝓗_k(b_i,b_j) ]

P0           = + Σ_p (log p)^4 · Π_{m=1}^{3} 1/(p^{1+a+b_m} − 1)        ← the only term that is a single prime sum with no ζ
Q_k          = e^{−ℓ x_k} ζ(1+x_k) ζ(1−x_k)
𝒜(x)         = Π_p (1−p^{−1−x})(1−2/p+p^{−1−x})/(1−1/p)^2 = Π_p [1 − ((1−p^{−x})/(p−1))^2]
𝓗_k(b_m)     = (ζ'/ζ)(1+b_m−b_k) − (ζ'/ζ)(1+a+b_m) + Σ_p log p·[λ_p(x_k) g_p(b_m−b_k) − g_p(a+b_m)]    (m = i, j)
𝓗_k(b_i,b_j) = Σ_p (log p)^2 · λ_p(x_k)(1−λ_p(x_k)) · g_p(b_i−b_k) g_p(b_j−b_k)
g_p(y)       = 1/(p^{1+y} − 1)
λ_p(x)       = (p^{−x} − 1/p)/(1 − 2/p + p^{−1−x})
1−λ_p(x)     = (1−1/p)(1−p^{−x})/(1 − 2/p + p^{−1−x})
```

- Every prime sum or product comes from 𝒜_ζ; in the numbers below they run over p ∈ {2,3,5,7}. ζ and ζ'/ζ are exact.
- No (ζ'/ζ)' term survives at |A| = 1, |B| = 3.
- Over all primes everything converges. In 𝓗_k(b_m) the leading p^{−1−a−b_m} pieces cancel, leaving O(p^{−2+ε}); the pair sum is O(p^{−3+ε}); and 𝒜_p = 1 + O(p^{−2+ε}).

There are seven pieces, all with coefficient +1:

| Piece | Origin | How it arises |
|---|---|---|
| +P0 | S = T = ∅ | The only non-zero set partition of {a,b1,b2,b3} is the single block (reasons below). |
| +Q_k 𝒜 𝓗_k(b_i) 𝓗_k(b_j), k = 1,2,3 | S = {a}, T = {b_k} | Partition {b_i} \| {b_j}. |
| +Q_k 𝒜 𝓗_k(b_i,b_j), k = 1,2,3 | S = {a}, T = {b_k} | Partition {b_i,b_j}; only H_{p,2} is non-zero on this block. |

### 2. Derivation
I differentiated R_{ζ,t}(A,B;C,D) directly, by ∂_a ∂_{b1} ∂_{b2} ∂_{b3} at C = A, D = B. I did not just take the theorem's formula on trust. |S| = |T| leaves four (S,T) pairs: (∅,∅) and ({a},{b_k}) for k = 1,2,3.

**(∅,∅).** Here F = Z_ζ(A,B;C,D)·𝒜 equals 1 at the point, so the fourth derivative is a sum over set partitions of products of mixed log-derivatives of F.
- **ζ part.** Each ζ factor depends on two variables. Singletons cancel against the D/C factors, and only the pairs {a,b_j} survive, giving (ζ'/ζ)' − Σ_p (z_p'/z_p)'.
- **θ part.** With e = e(θ), each log-derivative is a θ-variable:
  - X = z'_{p,−θ}/z_{p,−θ}(½+a) = −log p Σ_m e^{−m} p^{−m(½+a)}
  - Y_j = z'_{p,θ}/z_{p,θ}(½+b_j) = −log p Σ_m e^{m} p^{−m(½+b_j)}
  - log ∫𝒜_{p,θ} produces their joint cumulants under uniform θ.
- **Which cumulants vanish.** Any moment of Y's alone is 0, because every frequency is positive. So every cumulant without X vanishes, and a cumulant with X equals the plain moment. Blocks without a are therefore all zero. Since a can sit in only one block, the only surviving partition is the full block.
- **Result.** E[X Y1 Y2 Y3] = (−log p)^4 Σ_{m=m1+m2+m3} p^{−m(½+a)−Σ m_j(½+b_j)} = (log p)^4 Π_j 1/(p^{1+a+b_j}−1). This is P0, with sign +, because four derivatives each bring −log p.
- **Cross-check of the sign.** This is also the diagonal m = n1 n2 n3 term of (−ΣΛ n^{−s})^4.

**({a},{b_k}).** Here Ā = {−b_k} and B̄ = {b_i, b_j, −a}.
- **Vanishing factors.** Z_ζ(Ā,D) contains ζ(1−b_k+δ_k), and Z_ζ(B̄,C) contains ζ(1−a+γ). Both sit in the denominator and become 1/ζ(1+ε) = ε + O(ε²).
- **Effect on the derivatives.** ∂_a and ∂_{b_k} must each land on one of these zeros, giving (−1)(−1) = +1. Any term where they do not vanishes, so X_t is never differentiated.
- **Leading factor.** What remains at the point is G0 = e^{−ℓx_k} ζ(1+x_k) ζ(1−x_k) 𝒜_ζ(T^−,S^−;S,T). This is exactly the theorem's Q/(Z†Z†) factor.
- **𝒜_ζ(T^−,S^−;S,T).** The θ-integral, done by residues, is (1−2/p+p^{−1−x})/(1−p^{−1+x}). Multiplying by z_p(1)^2/(z_p(1−x) z_p(1+x)) gives 𝒜(x) above, which equals 1 at x = 0.
- **Remaining ∂_{b_i} ∂_{b_j}.** These act on G. The ζ part gives H_ζ({b_m}) = ζ'/ζ(1+b_m−b_k) − ζ'/ζ(1+a+b_m). The Z_p part gives −H_{p,1}, using z_p'/z_p(1+y) = −log p·g_p(y).
- **θ-weighted cumulants.** The weight is w(θ) = 𝒜_{p,θ}(S,T)/∫. Its Fourier moments are E_w[e^N] = p^{(N−1)(−½+b_k)}·κ·p^{−½+b_k}, with κ = 1−λ_p(x_k). This gives:
  - c({b_m}) = −log p·(1−λ)·g_p(b_m−b_k)
  - c({b_i,b_j}) = (log p)^2 (1−λ) g g
  - H_{p,2}(b_i,b_j) = c(b_i,b_j) − c(b_i) c(b_j) = (log p)^2 λ(1−λ) g g
- **Combining.** −H_{p,1} + H_{p,2} in the singleton gives the λ g − g bracket shown in 𝓗_k(b_m). The pair block has no ζ or H_{p,1} part.

The structure matches Theorem Jzeta term by term. I found no discrepancy with the theorem as stated.

### 3. Numbers
Primes p ≤ 7 in 𝒜_ζ, ζ exact. Values are (Re, Im) to 12 significant digits.

| Point | J | P0 (single prime sum, no ζ) |
|---|---|---|
| Q1 | (−20.8001529378, −30.0620409204) | (0.332711622932, −0.00462381720291) |
| Q2 | (−2.40204280699, 9.19542034758) | (−0.162772759211, −0.194295463423) |
| Q3 | (−14.1615932979, −30.7108269999) | (0.283069451083, 0.125244402199) |

P0 is the only term of the closed form that is a single prime sum with no ζ factor. The other prime sums are multiplied by Q_k·𝒜; their values are printed by j13.py.

Per-k pieces D_k = Q_k 𝒜(x_k)[…]:

| Point | D_1 | D_2 | D_3 |
|---|---|---|---|
| Q1 | −4.50235446509 − 14.2266564168i | −5.97990643138 + 14.5016777094i | −10.6506036643 − 30.3324383958i |
| Q2 | 8.81480049914 − 1.91568644563i | 0.791519358398 + 0.62873213844i | −11.8455899053 + 10.6766701182i |
| Q3 | 10.2386893444 − 52.7448520884i | −44.6554722506 + 24.9831409614i | 19.9721201572 − 3.07436027516i |

### 4. Independent numerical checks (all agree)
- **(a) Finite differences of the definition.** I took 4-variable central differences of the ratios-conjecture R_{ζ,t}(A,B;C,D) at fixed C = {a}, D = {b}. 𝒜_ζ was truncated at p ≤ 7, and its θ-integral was done by 700-node trapezoid quadrature, not in closed form; mpmath ran at 90 digits.
  - h = 1e−7: |ΔJ| = 3.05e−11, 2.17e−11, 4.4e−11 for Q1, Q2, Q3.
  - h = 5e−8: |ΔJ| = 7.63e−12, 5.42e−12, 1.1e−11.
  - Halving h cuts the error by a factor of 4, as expected for O(h²) finite-difference error, so the closed form agrees with the definition to better than 1e−11.
- **(b) Theorem Jzeta's J* evaluated directly.** All set partitions were included, and the c_{S,T} moments and cumulants were computed by θ-quadrature. It agrees with the closed form to |Δ| ≤ 4.5e−89 at all three points. The S = T = ∅ part matches P0 to about 1e−89.

On the E2 question: the S = T = ∅ prime sum enters with sign +, as (−log p)^4 = +(log p)^4. Reversing that sign would move J by 2·P0, which is about 0.67 at Q1, 0.51 at Q2 and 0.62 at Q3. That is roughly 10^10 times the agreement tolerance in check (a).

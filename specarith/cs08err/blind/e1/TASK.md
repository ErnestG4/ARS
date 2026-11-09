# Task (closed-form derivation)

`paper_general_theory.tex` is an excerpt (the general-theory sections) of J. B. Conrey and N. C. Snaith, "Correlations of
eigenvalues and Riemann zeros" (2008). Use only its definitions: Conjecture `ratiozeta` and equations `Azeta` and `Aptheta`
(z_p(x) = (1 − p^{−x})^{−1}, z_{p,θ}(x) = (1 − e(θ) p^{−x})^{−1}, e(θ) = exp(2πiθ), Z_p(A,B) = Π_{α∈A,β∈B} z_p(1+α+β)^{−1},
Z_p(A,B;C,D) = Z_p(A,B) Z_p(C,D) / (Z_p(A,D) Z_p(B,C))). X⁻ means {−x : x ∈ X}.

For A = {a₁, a₂} and B = {b₁, b₂}, derive in closed form (a finite expression in p and the shifts, no integral) the local
factor

  F_p(a₁, a₂, b₁, b₂) := Z_p(B⁻, A⁻; A, B) · ∫₀¹ 𝒜_{p,θ}(B⁻, A⁻; A, B) dθ.

Show the derivation (state how you evaluate the θ-integral). Then:
1. Evaluate your closed form numerically, and separately the θ-integral definition by direct numerical quadrature, at
   p ∈ {2, 3, 5, 7, 101, 1009} and the three points
   P1 = (0.05+0.13i, 0.04−0.21i, 0.06+0.31i, 0.03−0.17i),
   P2 = (0.03+0.40i, 0.07+0.05i, 0.05−0.25i, 0.04+0.33i),
   P3 = (0.06−0.11i, 0.05+0.27i, 0.03+0.19i, 0.07−0.42i)   [order (a₁, a₂, b₁, b₂)].
2. State what F_p tends to as p → ∞ (shifts fixed, small).

Write everything to REPORT.md in this directory: the closed form (LaTeX or plain text), the derivation, and a table of
both evaluations (real and imaginary parts, 15 significant digits).

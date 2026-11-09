# Task (closed-form derivation)

`paper_general_theory.tex` is an excerpt (the general-theory sections) of J. B. Conrey and N. C. Snaith, "Correlations of
eigenvalues and Riemann zeros" (2008). Use only its definitions: Conjecture `ratiozeta` (with equations `Azeta`,
`Aptheta`), Theorem `Jzeta` (equation `defJzeta`), and the approximation `chiapprox` (replace X_t by the exponential in ℓ
it gives, with ℓ = log(t/2π)).

For A = {a} and B = {b₁, b₂, b₃}, derive J_{ζ,t}(A; B) as defined in Theorem `Jzeta` (Re a, Re b_j small and positive, so
that J equals the expression the theorem gives). Write the result in closed form in terms of ζ(1+x), (ζ′/ζ)(1+x) and
its derivatives, and convergent sums and products over primes. Give every term with its coefficient and sign, and say
how each arises.

Then evaluate your closed form numerically, with these conventions: in the arithmetic factor 𝒜_ζ keep only the primes
p ≤ 7 (so every sum or product over primes in your closed form runs over p ≤ 7); ζ itself is exact (not truncated);
t = 16 190 000. Points [order (a, b₁, b₂, b₃)]:
   Q1 = (0.05+0.13i, 0.04−0.21i, 0.06+0.31i, 0.03−0.47i),
   Q2 = (0.03+0.40i, 0.07+0.05i, 0.05−0.25i, 0.04+0.53i),
   Q3 = (0.06−0.11i, 0.05+0.27i, 0.03+0.19i, 0.07−0.42i).
Report J at each point (real and imaginary parts, 12 significant digits). Also report, separately, the numerical value at
each point of every term of your closed form that is a single sum over primes (no ζ factors), if there is any.

Write everything to REPORT.md in this directory: the closed form, the derivation, and the numbers.

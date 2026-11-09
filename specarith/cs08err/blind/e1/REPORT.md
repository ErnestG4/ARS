# E1 blind re-derivation: the agent's report, verbatim

Recorded 2026-11-09, before any comparison with the printed or corrected form.

**Agent and input.** A fresh-context general-purpose agent. It was given only:
- `TASK.md` (sha256 5e51380d…);
- `paper_general_theory.tex`: CS08 v1 source lines 1380–2371, sha256 38728193…; no examples sections.

**Process.**
- The agent's Write tool refused to save REPORT.md: "Subagents should return findings as text, not write report files".
- The agent returned the content as text instead. It is copied below unedited (the opening line is the agent's).
- The agent's scripts and table are kept beside this file.
- The agent states that it read and wrote only inside its directory and used no web. This is the agent's statement; it
  was not enforced.

---

I derived the closed form by residues, and it agrees with direct quadrature of the definition at all 18 (point, p) combinations, to a relative difference of at most 8e-40 at 40-digit precision. REPORT.md was not written: the Write tool refused it ("Subagents should return findings as text, not write report files"), and I did not work around that refusal. Its full intended content is below, ready to save as /home/combust/tmp/claude/cs08blind/e1/REPORT.md. Apart from that, I read and wrote only inside /home/combust/tmp/claude/cs08blind/e1/ and used no web.

## Closed form

Write q = 1/p, α_i = p^{-a_i}, β_j = p^{-b_j}, and
- S₋ = Σ_{i,j} p^{-a_i-b_j} = (α1+α2)(β1+β2)
- S₊ = Σ_{i,j} p^{a_i+b_j}
- ρ = 4 + p^{a1-a2} + p^{a2-a1} + p^{b1-b2} + p^{b2-b1}
- σ = p^{-(a1+a2+b1+b2)}

$$F_p=\frac{\prod_{i,j}(1-p^{-1-a_i-b_j})\;Q}{(1-p^{-1})^4\prod_{i\ne j}(1-p^{-1+a_i-a_j})(1-p^{-1+b_i-b_j})}$$

$$Q = 1 + q(S₋-ρ) + q^2(σ - 1/σ - 2S₋ + 2S₊ + ρ - 2) + q^3(ρ - 3S₊) + q^4(2/σ - 1).$$

It is regular at a1 = a2 and at b1 = b2.

**p → ∞:** F_p → 1, with the 1/p terms cancelling exactly, so F_p = 1 + O(p^{-2}). The p^{-2} coefficient factorises:
- F_p = 1 − p^{-2}·[1 − S₋ + α1α2(β1²+β1β2+β2²)]·[1 − S₋ + β1β2(α1²+α1α2+α2²)] / (α1α2β1β2) + O(p^{-3}).
- Numerically, at P1, p²|F_p − 1| stays between about 2.4 and 4.8 for p from 10³ to 10⁶. It is bounded but oscillates, because p^{-a} oscillates with p when the shifts are complex.

## Derivation

1. **Prefactor.** Z_p(X,Y) = Π(1 − p^{-1-x-y}), so Z_p(B⁻,A⁻;A,B) = Z_p(B⁻,A⁻)·Z_p(A,B) / (Z_p(B⁻,B)·Z_p(A⁻,A)), with:
   - Z_p(B⁻,A⁻) = Π_{i,j}(1 − q p^{a_i+b_j})
   - Z_p(A,B) = Π_{i,j}(1 − q p^{-a_i-b_j})
   - Z_p(B⁻,B) = (1−q)²(1 − q p^{b1-b2})(1 − q p^{b2-b1})
   - Z_p(A⁻,A) = (1−q)²(1 − q p^{a1-a2})(1 − q p^{a2-a1})

2. **Integrand.** Put x = e(θ), u_c = p^{-1/2-c} and v_c = p^{-1/2+c}. Then 𝒜_{p,θ}(B⁻,A⁻;A,B) = Π_a(1 − u_a/x)·Π_b(1 − x u_b) / [Π_b(1 − v_b/x)·Π_a(1 − x v_a)].

3. **The θ-integral.** I evaluated it as (1/2πi)∮_{|x|=1} 𝒜(x) dx/x by residues.
   - Since |Re shift| < 1/2, the poles at x = v_{b1}, v_{b2} lie inside the unit circle and those at 1/v_a lie outside. There is also a simple pole at x = 0.
   - Res at x = 0 is u_{a1}u_{a2}/(v_{b1}v_{b2}) = σ.
   - Res at x = v_{b1} is (1−α1β1)(1−α2β1)(1−q)(1−qβ2/β1)β2 / [β1(β2−β1)(1 − q/(α1β1))(1 − q/(α2β1))], and the same with b1 ↔ b2.
   - Check: the residue at ∞ is also σ, so the inside and outside sums are consistent.

4. **Combining.** Summing the three residues, the (β2−β1) denominators cancel and the integral equals Q / Π_{i,j}(1 − q p^{a_i+b_j}). That denominator cancels Z_p(B⁻,A⁻) exactly, which leaves F_p as stated. Sympy confirms that the symmetric-function form of Q equals the raw residue sum identically (the difference simplifies to 0).

5. **Large p.** The O(q) term of Q is S₋ − ρ. The rest of the prefactor contributes −(S₋ − ρ) at O(q), so the two cancel.

## Numerical check

- **Closed:** the formula above.
- **Quadrature:** Z_p · ∫₀¹ 𝒜_{p,θ} dθ, built straight from the z_p and z_{p,±θ} definitions with mpmath.quad on [0,1] split into 8 pieces, at 40 digits. It uses none of the derivation.
- **Rel. diff:** |closed − quadrature| / |closed|.

Shifts are in the order (a1, a2, b1, b2). Closed form and quadrature agree to 15 significant digits in every row, so each Re/Im pair is shown once.

| pt | p | Re | Im | rel. diff |
|---|---|---|---|---|
| P1 | 2 | 0.994032291380153 | -0.00699240649441477 | 1.62e-40 |
| P1 | 3 | 0.997552935077057 | -0.00371552569081179 | 4.63e-41 |
| P1 | 5 | 0.999597721170330 | -0.00158507608761514 | 6.89e-41 |
| P1 | 7 | 1.00011080465940 | -0.000878985616667628 | 7.61e-42 |
| P1 | 101 | 0.999987728025724 | -1.53740241829381e-5 | 1.12e-42 |
| P1 | 1009 | 0.999997604496362 | -1.00757499676962e-6 | 1.15e-41 |
| P2 | 2 | 1.03981299135796 | -0.0923445393941668 | 7.89e-40 |
| P2 | 3 | 1.00741807776505 | -0.0519267869572951 | 1.86e-40 |
| P2 | 5 | 0.995116876361368 | -0.0205535135923379 | 2.63e-41 |
| P2 | 7 | 0.994570282012676 | -0.00949325554639739 | 3.47e-41 |
| P2 | 101 | 1.00019109410200 | 5.24129365730525e-5 | 4.59e-41 |
| P2 | 1009 | 1.00000361509970 | -4.26096762119571e-7 | 4.59e-41 |
| P3 | 2 | 0.998757580519165 | 0.00998744549033332 | 3.55e-41 |
| P3 | 3 | 1.00158421403694 | 0.00550278046740134 | 7.25e-41 |
| P3 | 5 | 1.00234172588583 | 0.00254180597971166 | 1.83e-42 |
| P3 | 7 | 1.00201559480200 | 0.00151724597173499 | 9.2e-41 |
| P3 | 101 | 0.999898197157543 | 2.99209004852273e-5 | 1.15e-41 |
| P3 | 1009 | 0.999994693689819 | 1.83660689808650e-6 | 5.74e-41 |

`table.md` has the full two-column version, with closed and quadrature values side by side.

Files are in /home/combust/tmp/claude/cs08blind/e1/:
- derive.py
- derive2.py
- derive3.py
- numerics.py
- table.md
- F.pkl
- Q.pkl

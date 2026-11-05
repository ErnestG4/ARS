# L18 report: the character-projection excess at β 0.45 / 0.40, on fresh characters

**Lead:** L18 (`OPEN_LEADS.md`). Will's brief (2026-11-04) and his acceptance of the design are filed verbatim in
`ph2/PH2_DECISIONS_2026-10-07.md`. This is a descriptive lead run, not a sealed test.

**Design committed before computing:** 4feebe59.
- Predictions: `lead/FN1_L18_PRED.json`, b3f6957c….
- Analysis: `lead/fn1_l18_analyse.py`; its selftest passes every branch.
- Run: `fn1_l18_run.py`, e3e8b0af….
- The smoke-test lapse before that commit is disclosed in L18. Will ruled it contained: "D′, β and the test direction
  were fixed in the brief, and k ≥ 8 is forced at n = 9."

**Run:** pueue task 2289, `specarith-scored`, 21:14:43 → 22:03:16 PST 2026-11-04, rc 0, status DONE.
- Record `results/l18/FN1_L18_RUN.json`, sha256 d68a511d492a8653dc3b7bee73fda1a04a086ef5bcef6e6d3c3d5cfde111d266.
- Analysis `results/l18/FN1_L18_ANALYSIS.json` (121a08bf…).
- Record checker: `verify_fn1_l18.py`.

**Window convention (Will, 2026-11-05):** K = round(N₁^β), so β 0.40 / 0.45 are the coarser windows (fewer
sectors: K = 2,906 / 7,873, about N^0.6 and N^0.55 points per window) and β 0.55 the finer (K = 57,801).

**Family-wise rate (Will):** 4 cells at p = 0.0195 each; family-wise false-EXCEEDS rate up to about 8%.

**Accepted (Will, 2026-11-04):** the four cells EXCEEDS (9/9, p = 0.0020 each), the D′ = 5 anchor bit for bit, and the
prime-cutoff control matching (★). Record (verbatim): "Projecting by a ramified real character raises R at β 0.45
and 0.40 by about 1.4× (★)'s 'runs in N' value, constant across D′ = 5, 13 and 17. There's no excess at β 0.55, so
the sealed CONDUCTOR read is unaffected."

## 0. Validity

| Check | Result |
|---|---|
| Launch guards | sha256 of the run script, pins (e591fc3f…), safeio and the sealed READ1.json matched; the pins file's code block matched; mount present; MemAvailable 109 GB |
| **D′ = 5 anchor** | thin5's R and n equal the sealed READ1 χ′ control **bit for bit in all nine fields**. The run's loader and R reproduce the sealed read. |
| Cost | 2,885 CPU-s = **0.80 core-h**, 0.53× the 1.5 core-h price; the per-field projection stayed at 0.80–0.93 core-h, below the 1.9 stop; maxrss 25.1 GB |
| Sets | thinned n ≈ 2.2054·10⁸ per field and D′ (half the split primes, as for D′ = 5); each prefix has the same n, with largest norm ≈ 9.679·10⁹ = X_N, the cutoff (★)'s "runs in N" uses |

## 1. The prediction (b): the four cells

Per field, ΔR = R_thin − R_ref (R_ref is the committed h = 1 reference at X*). "Above both" means above (★)'s
"runs in X" and "runs in N" values. The rule is EXCEEDS iff k ≥ 8 of 9 (one-sided sign test).

| D′ | β | k above both | One-sided sign p | Mean ΔR | (★) X | (★) N | Mean excess over (★) N | Reading |
|---|---|---|---|---|---|---|---|---|
| 13 | 0.45 | 9 of 9 | 0.0020 | +0.153 | +0.091 | +0.109 | +0.044 | **EXCEEDS (★) under X and N** |
| 13 | 0.4 | 9 of 9 | 0.0020 | +0.169 | +0.102 | +0.124 | +0.046 | **EXCEEDS (★) under X and N** |
| 17 | 0.45 | 9 of 9 | 0.0020 | +0.163 | +0.096 | +0.113 | +0.050 | **EXCEEDS (★) under X and N** |
| 17 | 0.4 | 9 of 9 | 0.0020 | +0.196 | +0.111 | +0.132 | +0.064 | **EXCEEDS (★) under X and N** |

All four cells read EXCEEDS with every field above both predictions. Even with Bonferroni over the four cells, each
p = 0.0020 is below 0.0125.

**Per field, ΔR minus (★)_N** (the smaller margin):

| D′, β | −7 | −8 | −11 | ℤ[i] | −19 | ℤ[ω] | −43 | −67 | −163 |
|---|---|---|---|---|---|---|---|---|---|
| 13, 0.45 | +0.026 | +0.023 | +0.007 | +0.027 | +0.015 | +0.063 | +0.084 | +0.073 | +0.080 |
| 13, 0.40 | +0.017 | +0.033 | +0.017 | +0.032 | +0.020 | +0.058 | +0.039 | +0.057 | +0.139 |
| 17, 0.45 | +0.049 | +0.030 | +0.011 | +0.034 | +0.058 | +0.057 | +0.069 | +0.093 | +0.050 |
| 17, 0.40 | +0.051 | +0.049 | +0.024 | +0.045 | +0.052 | +0.043 | +0.049 | +0.124 | +0.139 |

**β 0.55 (descriptive, outside the prediction).** There is no excess at β 0.55. For D′ = 13 the mean ΔR is +0.048
against (★)_N +0.048, with k = 5. For D′ = 17 it is +0.048 against +0.048, with k = 6. −163 is negative for both
characters (−0.072 and −0.064 against (★)_N), as it was for D′ = 5 (−0.074).

## 2. The control (c): halving by prime cutoff at the same N (descriptive, no reading)

| D′, β | Prefix: mean ΔR | (★) at log X_N | (★) at the prefix's largest norm | Character excess ΔR_thin − ΔR_prefix | (★) excess X / N | Fields with excess above both |
|---|---|---|---|---|---|---|
| 13, 0.45 | +0.023 | +0.023 | +0.023 | +0.130 | +0.068 / +0.086 | 8 of 9 |
| 13, 0.40 | +0.024 | +0.021 | +0.021 | +0.145 | +0.081 / +0.102 | 9 of 9 |
| 17, 0.45 | +0.023 | +0.023 | +0.023 | +0.140 | +0.073 / +0.090 | 9 of 9 |
| 17, 0.40 | +0.024 | +0.021 | +0.021 | +0.172 | +0.090 / +0.111 | 9 of 9 |
| 13, 0.55 | +0.015 | +0.019 | +0.019 | +0.033 | +0.018 / +0.029 | 6 of 9 |
| 17, 0.55 | +0.015 | +0.019 | +0.019 | +0.033 | +0.019 / +0.029 | 6 of 9 |

- **Halving by cutoff behaves as (★) says:** +0.023 / +0.024 against +0.023 / +0.021, as at the sealed matched-N
  reference.
- **Halving by a character does not.** At β 0.45 and 0.40 the excess over (★) is in the character projection, not in
  the halving of N.

## 3. Descriptive observations (post hoc; labelled; no reading)

**(a) The size of the excess across the three characters.** Measured mean ΔR divided by (★)_N:

| D′ | β 0.45 | β 0.40 | β 0.55 |
|---|---|---|---|
| 5 (seen; the origin of L18) | 1.44 | 1.29 | 0.88 |
| 13 | 1.41 | 1.37 | 1.01 |
| 17 | 1.44 | 1.48 | 0.99 |

- At β 0.45 / 0.40 the measured ΔR is about 1.3–1.5 × (★)'s "runs in N" value for all three characters.
- The absolute excess grows with D′ (+0.037 / +0.026 at D′ = 5; +0.044 / +0.046 at 13; +0.050 / +0.064 at 17),
  roughly in step with (★)'s own ΔR, which rises with D′ through the twisted conductor C + 2 log D′.
- Three characters is not enough to fix a form; this is a description.

**(b) The candidate mechanisms (d).** What this run bears on, as signatures only:
- **Lower-order cross terms (1):** the excess appears over the prefix control at every D′. That is the listed
  signature, but other mechanisms could produce it too.
- **Small-prime Euler factors (3):** p = 2 is kept for D′ = 17 and dropped for D′ = 13 and 5. All three show the
  excess, with similar ratios to (★), so p = 2 alone does not carry it.
- **Chebyshev-type bias (2) and the mirror (4):** this run does not touch them; it keeps (D′/p) = +1 and the mirrored
  construction, as briefed.

**(c) −163.** It has the largest excess at β 0.40 for both D′ (+0.139), and a negative ΔR at β 0.55 for all three
characters. It is also the field that carries the X* / matched-N slope difference (FN1H2_READ_REPORT §3 (e)).

**(d) −15 (K2)** is an h = 2 field and is not in this h = 1 run; it is noted under L18 as briefed.

## 4. Summary

- **On two fresh characters, at both β 0.45 and 0.40, the character-projected h = 1 sets exceed (★)'s ΔR under both
  "runs in X" and "runs in N" in every field** (four cells, k = 9 of 9, p = 0.0020 each; family-wise false-EXCEEDS
  rate up to about 8% at the k ≥ 8 rule).
- Halving by prime cutoff at the same N matches (★). At β 0.55 there is no excess.
- The mechanism is open. The run is descriptive and changes no sealed verdict. FN1-h2's CONDUCTOR is at β 0.55, where
  no excess appears.

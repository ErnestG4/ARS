# L18b report: the character-projection excess is a cross term

**Accepted (Will, 2026-11-05):** six cells CROSS-TERM. The sum is in near-agreement with (★): slightly above the N
value in two cells (e_sum +0.007 at D′ 17, β 0.45; +0.010 at D′ 17, β 0.40). Root numbers and the mirror candidate
are excluded.

**Window convention (Will, 2026-11-05):** K = round(N₁^β), so β 0.40 / 0.45 are the coarser windows (fewer
sectors: K = 2,906 / 7,873, about N^0.6 and N^0.55 points per window) and β 0.55 the finer (K = 57,801).

**Lead:** L18 / L18b (`OPEN_LEADS.md`). Brief (Will, 2026-11-04) filed verbatim in `ph2/PH2_DECISIONS_2026-10-07.md`.
Descriptive lead run, not a sealed test.

**Committed before computing:** 5399577f.
- Run: `fn1_l18b_run.py`, 0d80bd63….
- Analysis with Will's signatures: `lead/fn1_l18b_analyse.py`; its selftest passes every branch.
- Root-number covariate: `lead/FN1_L18B_ROOTNO.json`, c7d98fcd….
- The smoke test ran after that commit and printed set sizes and finiteness only.

**Run:** pueue task 2366, `specarith-scored`, 00:06:59 → 01:22:02 PST 2026-11-05, rc 0, DONE.
- Record `results/l18b/FN1_L18B_RUN.json`, sha256 4a14b7bb44f232de077ba4cb11168ebe7e11552455a0cdcf7254c0a683c6188c.
- Analysis `results/l18b/FN1_L18B_ANALYSIS.json` (639c6a39…).
- Record checker: `verify_fn1_l18b.py`.

## 0. Validity

| Check | Result |
|---|---|
| Launch guards | run script, pins, safeio and the L18 run record matched their committed sha256; pins code block matched; MemAvailable ≥ 45 GB |
| **Anchor** | every plus half equals L18's thin R and n bit for bit (D′ = 5, 13, 17; all nine fields), so the D′ = 5 plus half also equals the sealed READ1 χ′ control |
| **Mirror identity** | E[R_unm] = ½R_mir + ½ holds: max \|z\| = 2.22 over 189 values (rms 0.75, mean −0.08), below the committed 4.5 |
| Cost | 4,469 CPU-s = **1.24 core-h**, 0.62× the 2.0 core-h price; the per-field projection stayed at 1.24–1.34 core-h, below the 2.5 stop; maxrss 23.3 GB |

## 1. The cells (β 0.45 and 0.40; committed signatures)

ΔR± = R(half, mirrored) − R_ref. (★) predicts ΔR⁺ = ΔR⁻ = ΔR★, so the difference should be 0 and the sum 2ΔR★. hi and lo
are the larger and smaller of (★)'s X and N values. Will's signatures were fixed before the run (verbatim in the brief).

| D′ | β | Reading | k⁺ above hi | k⁻ above hi | k⁻ below lo | k with ΔR⁺ > ΔR⁻ | Mean ΔR⁺ | Mean ΔR⁻ | (★) X / N | e_sum | e_diff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0.45 | **CROSS-TERM pattern** | 8 | 1 | 8 | 9 | +0.122 | +0.032 | +0.062 / +0.085 | −0.008 | +0.045 |
| 5 | 0.4 | **CROSS-TERM pattern** | 8 | 0 | 8 | 9 | +0.114 | +0.036 | +0.066 / +0.088 | −0.013 | +0.039 |
| 13 | 0.45 | **CROSS-TERM pattern** | 9 | 1 | 8 | 9 | +0.153 | +0.067 | +0.091 / +0.109 | +0.001 | +0.043 |
| 13 | 0.4 | **CROSS-TERM pattern** | 9 | 1 | 8 | 9 | +0.169 | +0.071 | +0.102 / +0.124 | −0.003 | +0.049 |
| 17 | 0.45 | **CROSS-TERM pattern** | 9 | 1 | 8 | 8 | +0.163 | +0.077 | +0.096 / +0.113 | +0.007 | +0.043 |
| 17 | 0.4 | **CROSS-TERM pattern** | 9 | 1 | 8 | 9 | +0.196 | +0.088 | +0.111 / +0.132 | +0.010 | +0.054 |

Here e_sum = mean[(ΔR⁺ + ΔR⁻)/2 − (★)N] and e_diff = mean[(ΔR⁺ − ΔR⁻)/2]. The plus half's excess over (★)N is
e_sum + e_diff, and the minus half's is e_sum − e_diff.

- **All six cells read CROSS-TERM.** The minus half is below both (★) values in 8 of 9 fields in every cell, while the
  plus half is above both in 8–9.
- The excess lives in the difference: e_diff is +0.039 to +0.054, about the size of the L18 excess.
- **The sum is in near-agreement with (★).** e_sum is −0.013 to +0.010 (above the N value in two cells: +0.007,
  +0.010). sum/2 lies between (★)'s X and N values in every cell (above X
  by +0.009 to +0.031, within ±0.013 of N).
- So the twisted family's own variance agrees with (★), conductor C + 2 log D′ included. The excess at β 0.45 / 0.40
  is the cross term between λ_k and λ_k ⊗ χ′∘N.

**β 0.55 (descriptive).** There is no cross term: mean ΔR⁺ − ΔR⁻ is +0.002 (D′ 5), +0.005 (13) and +0.001 (17); e_sum
is −0.006 to −0.001; k⁻ below lo is 1–3 of 9. This is consistent with L18's "no excess at β 0.55".

**Per field, ΔR∓ − (★)N** (minus half top, plus half below, for D′ = 13, β 0.40; the other cells show the same shape;
all are in the analysis record):

| | −7 | −8 | −11 | ℤ[i] | −19 | ℤ[ω] | −43 | −67 | −163 |
|---|---|---|---|---|---|---|---|---|---|
| minus | −0.060 | −0.083 | −0.074 | −0.044 | −0.066 | −0.081 | −0.070 | −0.026 | +0.031 |
| plus | +0.017 | +0.033 | +0.017 | +0.032 | +0.020 | +0.058 | +0.039 | +0.057 | +0.139 |

## 2. The other committed items

- **Mirror candidate:** excluded by construction (identity; L18b record), and the run's check agrees (max |z| 2.22).
- **Root numbers:** +1 throughout the sample, W = 1 by the closed form. So the root-number version of the
  twisted-family mechanism has no variation to act through, and the data put no excess in the sum anyway.
- **Counts (the Chebyshev-type candidate's count signature):** n⁺ − n⁻ is negative in 25 of 27 field × D′ cases. That
  is the usual bias toward non-residues. Its size is |z| ≤ 0.75 (z = (n⁺ − n⁻)/√(n⁺ + n⁻)). Each half's R is normalised
  by its own N, so a count imbalance below one SD cannot by itself move ΔR⁺ − ΔR⁻ by 0.08–0.11 (descriptive).

## 3. Descriptive observations (post hoc; labelled; no reading)

**(a) −163, and to a lesser degree −67.**
- These two fields have the largest plus-half excess. −163 has a minus half in excess for D′ = 13 and 17 (+0.031 to +0.077 over (★)N; for D′ = 5 it is +0.003 and
  −0.011)
  and a sum in excess (sum/2 − (★)N +0.04 to +0.11).
- Leaving −163 out, sum/2 − (★)N is −0.020 to +0.001 over the six cells.
- −163 and −67 are the latest-splitting h = 1 fields (p₁ = 41 and 17, L16 candidate). By Will's rule any test of that
  covariate on these fields is post hoc, so this is recorded and not tested. It is kept for a fresh field set.

**(b) What the cross term is, by the decomposition** (S_k^± = ½(S_k ± S_k^{χ′}), each half normalised by its own N):
- R⁺ − R⁻ ≈ (2/N) Σ_k w_K(k)·Re(S_k · conj S_k^{χ′}): a positive correlation between the prime sums of λ_k and of
  λ_k ⊗ χ′∘N.
- It is present at β 0.45 / 0.40 and absent at β 0.55.
- Among Will's cross-term candidates this run does not separate a Chebyshev-type origin from prime squares (χ′² = 1).
  It only shows that the count imbalance is too small to be the whole story.

## 4. Summary

- At β 0.45 and 0.40, for D′ = 5, 13 and 17, all six cells show Will's cross-term signature.
  - The excess is in ΔR⁺ − ΔR⁻ (k = 8–9 of 9).
  - The minus half sits below (★) (8 of 9 fields in every cell).
  - The sum stays on (★).
- The twisted family's own variance agrees with (★).
- The mirror identity holds. Root numbers are +1 throughout.
- There is no cross term at β 0.55, so the sealed CONDUCTOR read is unaffected.
- Which cross-term mechanism (Chebyshev-type or prime squares) is open; the next step is Will's call.

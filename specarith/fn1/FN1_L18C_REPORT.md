# L18c report: the cross term against the zero-correlation alternative, and where c(k) lives

**Lead:** L18c (`OPEN_LEADS.md`). Briefs (Will, 2026-11-05) filed verbatim in `ph2/PH2_DECISIONS_2026-10-07.md`.
- The lattice explanation was withdrawn after the desk (Will, 2026-11-05). This run is read against the
  zero-correlation alternative, which was stated before computing.
- Descriptive lead run, not a sealed test.
- Window convention: K = round(N₁^β). β 0.40 / 0.45 are the coarser windows (fewer sectors); β 0.55 is the finest
  here.

**Committed before computing:** b0676f0e.
- Run: `fn1_l18c_run.py`, 34604d92….
- Analysis: `lead/fn1_l18c_analyse.py`; its selftest passes every branch.
- Desk: `lead/FN1_L18C_DESK.md`.
- The smoke test ran after that commit and printed sizes and finiteness only.

**Run:** pueue task 2493, `specarith-scored`, 06:31:35 → 08:01:12 PST 2026-11-05, rc 0, DONE.
- Record `results/l18c/FN1_L18C_RUN.json`, sha256 9cb1631fdfc5c22988be8a739548e6288ef21a47afc4c2299b0e742abedaf6b6.
- Analysis `results/l18c/FN1_L18C_ANALYSIS.json` (b8765fe5…).
- Record checker: `verify_fn1_l18c.py`.

## 0. Validity

| Check | Result |
|---|---|
| Anchors at X* | the full-set R equals the committed D2 (b) references, and both halves equal L18b's plus5 / minus5, at β 0.40 / 0.45 / 0.55, bit for bit, in all nine fields |
| Reconstruction | e_diff rebuilt from c(k) by Parseval, 2Σ_{k ≤ 4·10⁶} w_K(k)c(k), agrees with the exact (R⁺ − R⁻)/2 within 0.003 + 5% in all 108 cells |
| Cost | 5,329 CPU-s = **1.48 core-h**, 0.99× the 1.5 price, under the 1.9 stop. My estimate (1.05) was low by 41%: the four K per set and the 2²⁷ FFTs cost more than modelled. maxrss 26.6 GB |

## 1. The committed readings

- **(a) ZERO-CORRELATION**.
  - Over the 108 cells, Spearman ρ(e_diff, K/k*) = −0.61 (against K/N^½: −0.63).
  - Among the 43 cells with K/k* < 0.05, 84% have e_diff > 2 SE (the zero-correlation signature) and 16% are within
    2 SE of 0 (the lattice reading needed ≥ 80%).
- **(b) MIXED**. Six fields have the zero-correlation shape (−7, −8, −11, ℤ[i], −19, ℤ[ω]) and three have neither
  (−43, −67, −163); no field has the lattice shape.
  - The three fail the zero-correlation shape only because c is not ≈ 0 above k*. −67 and −163 show a small positive
    c at [1, 3)·k* (+0.007 and +0.010, z 3.5 and 4.1); −43 shows one at [3, 10)·k* (z 2.1).
- **(c) NEITHER**. The committed onset and cutoff are the lowest and highest absolute-k bins with c̄ > 2 SE. Over 48
  bins per field, about one false bin above 2 SE is expected, and those single bins decide the result: the cutoffs
  fall at 2·10⁴–1.8·10⁶ with no relation to k* (ρ −0.15). The detector was not robust; §2 gives the profile.

## 2. Where c(k) is non-zero (descriptive; Will asked for units of √N and of k*)

At X* (√N = 29,702 for the mirrored full sets), mean c ×10³ (z) in k/k* bins:

| Field | k* (√N units) | [10⁻⁴, 3·10⁻⁴) | [3·10⁻⁴, 10⁻³) | [10⁻³, 3·10⁻³) | [3·10⁻³, 0.01) | [0.01, 0.03) | [0.03, 0.1) | [0.1, 0.3) | [0.3, 1) | [1, 3) | [3, 10) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| −7 | 335,850 (11.3) | 83 (1.8) | 59 (1.9) | 21 (0.9) | 66 (4.8) | 47 (4.9) | −32 (−5.7) | 2 (0.5) | −2 (−0.9) | 0 (−0.1) | 1 (1.0) |
| −8 | 314,159 (10.6) | 61 (1.6) | 42 (1.5) | −4 (−0.2) | 29 (2.1) | 41 (4.4) | −3 (−0.4) | −2 (−0.5) | −6 (−3.3) | 0 (−0.2) | −1 (−1.3) |
| −11 | 267,916 (9.0) | 63 (1.4) | 9 (0.3) | 24 (1.0) | 88 (5.7) | 78 (7.5) | 19 (3.1) | −13 (−3.4) | 1 (0.6) | 1 (0.8) | 1 (1.1) |
| ℤ[i] | 222,144 (7.5) | 35 (0.8) | 21 (0.6) | 32 (1.3) | 19 (1.2) | 62 (5.5) | 26 (3.8) | −31 (−7.2) | 13 (5.8) | 1 (0.6) | 0 (0.4) |
| −19 | 203,853 (6.9) | 66 (1.3) | 6 (0.2) | 38 (1.4) | 59 (3.4) | 45 (4.2) | 42 (6.0) | −13 (−3.0) | −6 (−2.4) | 0 (0.2) | 0 (0.1) |
| ℤ[ω] | 171,007 (5.8) | 39 (1.1) | 64 (1.3) | 1 (0.0) | 33 (1.8) | 50 (4.0) | 47 (6.1) | −53 (−10.8) | 3 (1.0) | 2 (1.5) | 0 (−0.2) |
| −43 | 135,507 (4.6) | 68 (1.2) | −22 (−0.5) | 6 (0.2) | 43 (2.0) | 39 (2.8) | 33 (3.9) | −25 (−4.5) | −3 (−1.1) | −1 (−0.7) | 2 (2.1) |
| −67 | 108,557 (3.7) | 41 (0.6) | 1 (0.0) | −1 (0.0) | 45 (2.0) | 59 (3.9) | 67 (7.1) | −55 (−8.6) | −20 (−6.1) | 7 (3.5) | 0 (−0.2) |
| −163 | 69,599 (2.3) | −17 (−0.3) | 204 (3.2) | −14 (−0.3) | 85 (2.8) | 44 (2.3) | 162 (14.4) | −113 (−13.0) | −58 (−14.7) | 10 (4.1) | 3 (2.4) |

**The shape is the same in every field:**
- c > 0 (about +0.02 to +0.09; up to +0.16 for −163) from the smallest k up to a few hundredths of k*;
- a sign change at about 0.1 k*;
- a negative lobe over roughly [0.1, 0.3)·k*, reaching to 0.4–0.9 k* in some fields, at z −3 to −15;
- about 0 above k*, apart from −67 and −163's small positive excess at [1, 3)·k*.
- **ℤ[ω]** also has one isolated negative bin near k ≈ 135 at two X, noted as such.

**The sign change in both units** (fine absolute-k bins; the first bin with z < −2 above k = 100):

| | In k* units | In √N units |
|---|---|---|
| X* = 2·10¹⁰ | 0.064–0.159 (median ≈ 0.12) | 0.28–1.36 |
| 6.3·10⁹ | 0.083–0.137 | 0.26–1.26 |
| 2·10⁹ | 0.078–0.177 | 0.33–1.15 |

- In k* units the crossing is stable across fields and X, within a factor 2–2.5.
- In √N units it spreads by a factor of about 5, following k*/√N = 2.3 (−163) to 11.3 (−7).
- So the scale c(k) responds to is k* ∝ 1/(w√|D|), the same as the conductor scale k_sat = k*/2π. The crossing sits
  at about 0.75 k_sat. It does not respond to √N.
- The positive part ends at 0.03–0.1 k* (0.2–0.7 √N).

**The scaling (arm (a)), mean e_diff over the nine fields:**

| β | X = 2·10⁹ | 6.3·10⁹ | 2·10¹⁰ | K/k* range |
|---|---|---|---|---|
| 0.40 | +0.055 (8/9 > 2 SE) | +0.045 (6/9) | +0.039 (7/9) | 0.009–0.055 |
| 0.45 | +0.055 (8/9) | +0.046 (9/9) | +0.045 (9/9) | 0.023–0.133 |
| 0.50 | +0.038 (8/9) | +0.033 (7/9) | +0.034 (8/9) | 0.064–0.323 |
| 0.55 | +0.003 (4/9) | −0.001 (3/9) | +0.001 (3/9) | 0.163–0.830 |

- e_diff is largest in the coarsest windows, smaller at β 0.50, and about 0 at β 0.55 at every X. It collapses
  against K/k* with no visible X shift.
- At β 0.40 it drifts down with X (0.055 → 0.045 → 0.039; 1/log X alone would give about a 10% fall).
- −163 goes negative at β 0.55 (−0.046 to −0.052): its window there (K/k* 0.78–0.83) reaches deep into the
  negative lobe.

## 3. Reading against the zero-correlation alternative (descriptive)

**What it predicted** (stated before computing): c > 0 below about k_sat = k*/2π, about 0 above k*; e_diff
decreasing in K/k*; a cutoff following k*(D), with no onset.

**Matches:**
- c is positive from the smallest k;
- it changes sign at about 0.75 k_sat and is about 0 above k*, apart from two small exceptions;
- the crossing follows k*(D), not √N;
- e_diff falls with K/k* and vanishes by β 0.55.

**Not predicted:** the strong negative lobe just above the crossing, [0.1, 0.3)·k*.

**A desk remark (post hoc, labelled).** The lobe is what one expects if the halves must agree in the saturated regime.
- For K well past saturation, each half's R tends to the Poisson-like value whatever its low-k structure. So
  R⁺ − R⁻ → 0, which needs Σ_{k ≲ K} c(k) to return to about 0.
- A positive low-k cross term must therefore be paid back near the saturation scale. That is where the lobe sits.
- This explains "absent at β 0.55" without a separate mechanism. It does not explain the positive part.

## 4. Summary

- The cross term is a low-k effect: c(k) > 0 for k up to about 0.1 k*, then a compensating negative lobe across about
  0.1–0.3 k*, and about 0 above k*.
- Its scale follows the conductor / lattice scale k* ∝ 1/(w√|D|), not √N.
- Readings as committed: (a) ZERO-CORRELATION, (b) MIXED (6 zero-correlation, 3 neither), (c) NEITHER (the
  onset/cutoff detector was dominated by single noisy bins).
- The lattice explanation stays withdrawn: no field has the lattice shape.
- The mechanism of the positive low-k part is the subject of the cross-correlation desk that follows.

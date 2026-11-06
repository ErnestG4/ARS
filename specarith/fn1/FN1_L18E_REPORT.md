# L18e report: the D′ discriminator for the cross term's crossing

**Lead:** L18 (`OPEN_LEADS.md`, L18e). Brief (Will, 2026-11-05) filed verbatim in `ph2/PH2_DECISIONS_2026-10-07.md`.
Descriptive.

**Committed before computing:** b713547c.
- Run: `fn1_l18e_run.py`, 85d1312d….
- Analysis: `lead/fn1_l18e_analyse.py`; its selftest passes every branch.
- The smoke test ran after the commit and printed set sizes only.

**Run:** pueue task 2704, `specarith-scored`, rc 0, DONE.
- Record `results/l18e/FN1_L18E_RUN.json`, sha256 da09e3b6cb685222aa48e6e0ca2f181a1b250b53657aea4fd1d36f116c2b834c.
- Analysis `results/l18e/FN1_L18E_ANALYSIS.json` (97192500…).
- Checker: `verify_fn1_l18e.py`.

## 0. Validity

| Check | Result |
|---|---|
| Anchor | the D′ = 5 c(k) bins equal L18c's X* bins bit for bit in all nine fields |
| Cost | 1,827 CPU-s = 0.51 core-h. That is 1.02× the 0.5 price, below the 0.63 stop; my 0.3 estimate was low. maxrss 19.9 GB |

## 1. The committed readings

The crossing is the lower edge of the first quarter-decade k/k* bin at x ≥ 0.01 with z ≤ −3 after one with z ≥ +3,
read on the median over fields of x_c(D′)/x_c(5).

| D′ | Reading | Fields with both crossings | Crossings found (k* units) |
|---|---|---|---|
| 5 (reference) | — | 8 of 9 | 0.1 in seven fields, 0.056 for −7, none for −19; median **0.10** (L18c: about 0.12) |
| 13 | **UNDETERMINED** (fewer than 7 fields) | 3 | 0.178 (−67, ℤ[ω], −163); none in six |
| 17 | **UNDETERMINED** (fewer than 7 fields) | 4 | 0.032 (−7, ℤ[ω], −163), 0.1 (−19, −67); none in four |

- The discriminator did not decide.
- **Why:** for D′ = 5 every field has one strong negative bin at [0.1, 0.178)·k* (z −2.4 to −17.7). For D′ = 13 and 17
  the negative part is weak and spread out, and in most fields no bin reaches z ≤ −3 after the positive part.
- The estimator keyed on the first strong negative bin, which exists for D′ = 5 but not reliably for 13 and 17.

## 2. Descriptive (post hoc, labelled; computed after the readings)

**Pooling the nine fields bin by bin** (count-weighted mean c, SE = √(Σ count·SD²)/Σ count), z per quarter-decade
bin (lower edges in k* units):

| D′ | 0.001 | 0.0018 | 0.0032 | 0.0056 | 0.01 | 0.018 | **0.032** | 0.056 | **0.1** | **0.178** | 0.316 | 0.562 | 1 | 1.78 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0.8 | 2.0 | 6.8 | 5.8 | 7.9 | 11.6 | 7.4 | 5.3 | **−16.8** | −5.2 | −1.7 | −4.2 | 3.1 | 0.7 |
| 13 | 2.7 | 4.5 | 5.5 | 6.9 | 7.9 | 6.9 | −1.5 | −1.4 | −0.8 | **−7.0** | −2.1 | −1.1 | −1.0 | 1.3 |
| 17 | 4.6 | 2.5 | 8.3 | 6.0 | 7.8 | 4.6 | **−6.5** | 0.7 | −3.5 | 1.7 | −1.2 | −3.3 | 0.5 | 1.2 |

Pooled mean c (×10³) in the positive part (bins 0.0032–0.018): D′ 5: 44–63; 13: 34–55; 17: 23–80. The size is similar
across D′.

**Two features separate:**
- **The end of the positive region moves with D′.**
  - D′ = 5: positive through [0.056, 0.1), ending at 0.1 k*.
  - D′ = 13 and 17: positive through [0.018, 0.032), ending at about 0.032 k*.
  - The ratio is 0.32 for both. Between-conductors predicted 5/13 = 0.38 and 5/17 = 0.29; the untwisted structure
    predicted 1. At quarter-decade resolution (a factor 1.78) 13 and 17 cannot be told apart.
- **The negative lobe does not move consistently.**
  - D′ = 5: one strong lobe at [0.1, 0.178).
  - D′ = 13: about 0 over [0.032, 0.178), then the lobe at [0.178, 0.316).
  - D′ = 17: negative at [0.032, 0.056) and again at [0.1, 0.178).
  - The negative part is weaker and more spread for the larger D′.
- **Read descriptively:**
  - the positive low-k part (the open item after the sum rule) ends at a scale that falls with D′, roughly as 1/D′:
    the between-conductors pattern;
  - the compensating lobe does not follow a single rule;
  - this is post hoc, on bins and a pooling chosen after the committed estimator failed, so it is not a reading.

## 3. Summary

- **As committed:** UNDETERMINED for D′ = 13 and 17, because the crossing estimator found too few fields.
- **Post hoc:** the positive part ends at about 0.1 k* for D′ = 5 and about 0.032 k* for 13 and 17 (ratio 0.32, near
  the between-conductors 0.29–0.38, far from the untwisted 1). The negative lobe is weaker and inconsistently placed
  for the larger D′.
- A committed re-test would key on the end of the positive region, not on the first strong negative bin, and would
  need finer bins between 0.01 and 0.1 k* to separate D′ = 13 from 17. That is Will's call.

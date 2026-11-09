# The fixed ars-bridge words.py (2026-11-08)

**Authority.** Will's 2026-11-01 ruling, verbatim: "words.py. No staging copy. Write the needed fixes as review
findings now. Commit the fixed file as the first commit of ars-bridge once Will creates the repo, and send the findings
to the fabric session too." On 2026-11-08 the pll-fabric session relayed two further decisions from Will (not received
directly here):
- the fixed file can go ahead as its own commit, since ars-bridge exists and its history is kept;
- the agreement-length pins go into WORDS_FIXES as acceptance tests.

**Where it is.**
- Branch `words-fixed` in the local clone `~/tmp/claude/ars-bridge-words`: one commit, ed42587, on top of `init`
  939b612.
- A bundle of it is at `spot:~/tmp/claude/arsb-words-fixed.bundle` (sha256 2daace41…; verified against the spot
  clone).
- Nothing is pushed. Merging and pushing to Forgejo are Will's.

**Files** (ed42587):
- `ars_bridge/words.py`: sha256 951d2afd…; seed 77e7e601… at 939b612;
- `tests/test_words_fixes.py`: the acceptance tests, one block per finding, and the pins;
- `tests/test_words.py`: the known answers kept, plus the review's test items;
- `docs/WORDS.md`, plus a README state line and a HISTORY note.

## What changed (against WORDS_FIXES)

| Finding | Fix | Acceptance (reference) |
|---|---|---|
| B1 | trailing 1 folded; `complete` (≥ 2 periods of a rational word: exact CF) | 3000 windows each of golden, silver, ∛2 − 1: all terms but the last exact; 600 rational words at ≥ 2 periods: complete, exact CF |
| B2 | `balanced` = the exact test | every binary word of length ≤ 18 against vectorised brute force |
| B3 | `is_sturmian_factor` = `is_balanced` (integer DSS recognition, O(N)), no cap | kinked √2 − 1 words: first unbalanced windows 408 / 985 / 2378 (the review's numbers, reproduced); balanced prefix confirmed by brute force and by the polygon; last-letter flips rejected; every B1 window accepted |
| B4 | `farey_neighbours` + exact midpoint test, no term cap | `best_rational(INV_PHI, 2⁶⁴)` is F₉₂/F₉₃ (64-bit denominator); 20 targets × 12 bounds ≤ 2000 against Decimal brute force |
| B5 | canonical Quadratic / Cubic (square- or cube-free radicand, gcd 1, c > 0) | equal pairs in several forms return at once (alarm-guarded); 2000 random pairs against Decimal at 200 digits |
| C1 | `prefix_agreement(r, x, ρ, upper)`: exact lattice-point counting (floor_sum) with rational brackets; `factor_agreement` | 400 random cases (ρ, word, rational/irrational target) against direct letter comparison; factor agreement on ≥ 40 cases against factor sets |
| C2 | `longest_agreement_rational(x, N, kind, ρ, upper)`: a Farey neighbour, by monotonicity on each side | every p/q with q ≤ 60 (ρ = 0 and ρ ≠ 0, both words) and q ≤ 5000 at ρ = 0 (restriction justified in the test); the pins |
| C3 | `slope_set` (exact polygon), `is_balanced`, `is_mechanical` (fixed or free intercept) | all words ≤ 18; interval contains the slope; cross-checked against `is_mechanical` |
| C4 | `convention=` on every slope function; `crc32_bits_with_length` | signature and docstring check; line = density words |
| S | floats refused; letters validated; b = 0 refused; constant words; proposition numbers removed | one test each |

**Test run** (local, numba present): 122 passed. `tests/test_words.py` also passes with numba hidden and with
`NUMBA_DISABLE_JIT=1`. Checker: `verify_arsb_words_fixed.py` runs the suite on a clean export of ed42587, and runs the
red path described next.

**Red path.** The B1–B5 tests, run against the seed, fail 25 of 32:
- B1 fails for silver and ∛2 − 1. Golden passes on the seed: all its terms are 1, so the misfold cannot show.
- B2 fails at every length from 6 on (`000101` is the smallest counterexample).
- B3, B4 and B5 fail throughout.

## Corrections to WORDS_FIXES

These are recorded in WORDS_FIXES.md under "Corrections found while implementing":
- B1's "the last term is a lower bound" is false. The last term is neither exact nor a bound.
- `complete` can be set on an irrational word's window.
- C3's "endpoints are the neighbouring Farey fractions" is false. They are Farey fractions of order ≤ N, and in most
  random windows not neighbours.

## Noted, not done

- The fast irrational generator builds the word from a rational stand-in, and proves the stand-in's agreement exactly
  first. A failed proof falls back to the term-by-term path. That makes hardware-length words (10⁹ letters) feasible.
  It is an addition, not a WORDS_FIXES item.
- `slope_set` uses Fraction clipping, so it is O(N) but slow: 0.27 s for 5000 letters of the ∛2 − 1 word, against
  0.8 ms for `is_balanced`, which is the fast exact test.

**Checker red path.** With one digit of the ∛2 − 1 pin changed in a scratch copy of WORDS_FIXES.md (5,967,806,873),
the checker failed only the pin-table check ("FAIL pin table equals the tests' PINS") and exited 1.

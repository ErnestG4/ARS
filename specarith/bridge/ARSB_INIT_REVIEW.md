# Review of ars-bridge `init` (Forgejo Combust/ars-bridge, head edf033e), 2026-11-07

Requested by the pll-fabric session (Part C of the bridge brief). This is a read-only review: a clone on spot
(`~/tmp/claude/ars-bridge-review`) and probes run with `python -I` against a copy. Nothing was pushed, merged or
edited on the branch. Merges and pushes are Will's.

## words.py: not fit to own as committed

- `ars_bridge/words.py` at 639a619 has sha256 77e7e601…, **byte-identical to the handoff copy**
  (`~/fpgafun/handoff/ars-bridge-c2/ars_bridge/words.py`). None of the required fixes in `WORDS_FIXES.md` are in it.
- Two of them, re-checked on this copy:
  - **B2:** `sb_path([0,0,0,1,0,1])` returns `balanced: True`, but 000101 is unbalanced.
  - **B4:** `best_rational(INV_PHI, 2**64)` returns a 55-bit denominator.
- The rest (B1, B3, B5, C1–C4, S) are unaddressed by construction: the file is the reviewed seed with numba made
  optional.
- **Will's ruling (2026-11-01, verbatim):** "words.py. No staging copy. Write the needed fixes as review findings now.
  Commit the fixed file as the first commit of ars-bridge once Will creates the repo, and send the findings to the
  fabric session too."
  - The repo now has the unfixed seed in its history (639a619), not the fixed file as its first commit.
  - That is a deviation for Will to rule on: keep the history and land the fixes as the next commit, or re-initialise.
  - This session owns words.py under that ruling, and writes the fixed file against `WORDS_FIXES.md`'s acceptance
    tests when Will schedules it.

## manifest.py (C1 draft): findings

1. **A hardware "Sturmian" claim is checked for key presence only.**
   - `{"rational": null, "intercept": null, "target": null, "agreement_length": 0}` is accepted.
   - So is `"rational": "banana"` with `"target": 7`.
   - Required:
     - `rational` parses as an exact p/q in lowest terms;
     - `intercept` is exact;
     - `target` names an exact irrational in a declared form (quadratic or cubic, as words.py's `Quadratic` / `Cubic`);
     - `agreement_length` is an int ≥ 1.
   - Ingest should recompute the length with words.py rather than trust it.
2. **The hardware rule keys on `bitstream_sha256` alone.**
   - A golden-model word (bitstream null, `golden_model_sha256` set) can claim "Sturmian" with none of the four
     fields. It was accepted in the probe.
   - The amendment's reason ("hardware words are rational, 32-bit NCO") applies to the golden model of the NCO too.
   - Key the rule on the word being rational (an explicit field, e.g. `generator.kind: "nco"`), or require the four
     fields whenever either hash is set.
3. **Missing `slope_convention`** (`"density"` | `"line"`), WORDS_FIXES C4. The fabric session adopted it (7d4540d5).
4. **Missing the agreement kind.**
   - Prefix agreement at intercept ρ and factor (intercept-free) agreement differ (C1). For F45/F47 against F44/F46 they
     pick different "best" rationals (C2).
   - The fabric session agreed to explicit prefix-at-intercept-0 agreement. The manifest should carry
     `agreement_kind: "prefix" | "factor"` and, for prefix, the intercept used.
5. **`known_answer.slope` is not validated.** `{p, q}` or `{cf, sb_path}` is accepted in any shape.
6. **The CRC carries no length** (C4: `[0,1,0]` and `[0,1,0,0]` collide).
   - `words[*].length` exists, which is right.
   - SPEC acceptance 1 compares CRCs over ≥ 10⁹ letters. Any CRC field should sit beside the length or be
     length-prefixed.
7. **`verify()` follows symlinks.** A listed path that is a symlink can point outside the bundle. Use realpath
   containment, or refuse symlinks.
8. **Smaller items:**
   - the version check correctly refuses `False`/`True`;
   - paths like `a/./b` and `a//b` aren't normalised, so one file can be listed twice under different keys.

The field names otherwise read reasonably against SPEC C1. These are review findings, not a ruling; the names are Will's
to settle.

## The proposed plan

- "You merge to a main" is a push to Forgejo, and that is Will's. This session does not push.
- The fabric copy and the ars-bridge copy are identical today. Keeping them identical until fabric imports
  `ars_bridge.words` is right.
- That import should wait for the fixed file, not take the seed.

## Addendum (2026-11-07, later): ars-bridge `init` at 939b612

- **Reported by the pll-fabric session, not received from Will by this session:** Will decided on 2026-11-07 to keep
  the history and document the seed rather than re-initialise, and 939b612 was pushed at Will's direction. Recorded
  here as the peer's report; Will's confirmation is pending in this session.
- **Checked read-only** (fetch into the spot clone; nothing pushed or edited):
  - 939b612 touches only `README.md` (a known-issue line) and a new `docs/HISTORY.md`.
  - `ars_bridge/words.py` at 939b612 is still the seed, sha256 77e7e601….
  - `docs/HISTORY.md` describes B1–B5 consistently with `WORDS_FIXES.md`, lists C1–C4 and S, says not to use the
    seed for results, and lists the eight manifest points above as open with field names left to Will.
  - It names this session as writer of the fixed file, landing as its own commit when Will schedules it.
- Nothing in this session changes. The fixed `words.py` still waits on Will's scheduling.

## Addendum (2026-11-08): pll-fabric's caller audit and proposed acceptance pins

- **Reported by pll-fabric** (its `results/exploratory/words-bug-audit/`, not read here): no number cited in its
  FINDINGS or Part B docs changes under B1–B5. B2 gave wrong `balanced: true` on 4 stored, uncited entries; B1 gave
  trailing-1 last terms in some stored, unquoted `line_cf` prefixes; B3–B5 cannot bite on its inputs.
- **Proposed pins, recomputed here** (prefix agreement at intercept 0, density convention, exact simplest-fraction
  bound; all five reproduce):

  | Target (density) | Rational | Side | L |
  |---|---|---|---|
  | 1/φ² | 1134903170/2971215073 (F₄₅/F₄₇) | above | 2,971,215,072 |
  | 1/φ² | 701408733/1836311903 (F₄₄/F₄₆) | below | 4,807,526,975 |
  | 1 − 1/√2 | 543339720/1855077841 | below | 6,333,631,923 |
  | √2 − 1 | 543339720/1311738121 | below | 4,478,554,082 (WORDS_REVIEW's 4.48·10⁹) |
  | ∛2 − 1 | 636453391/2448641198 | below | 5,967,806,872 |

- **Convention note.** pll-fabric's "silver" is density 1 − 1/√2, i.e. line slope √2 − 1. WORDS_REVIEW's silver row is
  density √2 − 1. Different targets, both correct. Any pin must carry `slope_convention` (C4).
- Candidates for the fixed file's acceptance tests, not added to WORDS_FIXES.md: that file is the specification under
  Will's ruling, and adding pins is Will's call.

## Addendum (2026-11-08, later): pins need the mechanical word stated

- **Pasted by Will from a third check (own code, exact search):** the four pll-fabric pins reproduce. It adds that a pin
  must also state the lower (⌊⌋) or upper (⌈⌉) mechanical word and the intercept, and that length counts letters from
  index 0 (n* − 1). Its script (`/tmp/claude-0/…/agree.py`) is not on this machine and was not read.
- **Confirmed here** (exact simplest-fraction bound, brute-checked against the mechanical words directly on small
  Fibonacci rationals):

  | Target (density), intercept 0 | Rational | Lower word L | Upper word L |
  |---|---|---|---|
  | 1/φ² | F₄₅/F₄₇ (above) | 2,971,215,072 = F₄₇ − 1 | 7,778,742,048 = F₄₉ − 1 |
  | 1/φ² | F₄₄/F₄₆ (below) | 4,807,526,975 = F₄₈ − 1 | 1,836,311,902 = F₄₆ − 1 |
  | 1 − 1/√2 | 543339720/1855077841 (below) | 6,333,631,923 | 1,855,077,840 = q − 1 |
  | ∛2 − 1 | 636453391/2448641198 (below) | 5,967,806,872 | 2,448,641,197 = q − 1 |

- Under the upper word the sides swap: a rational counts itself (L = q − 1) when it is below the target. The golden
  ranking reverses, so WORDS_REVIEW finding 5's "longer from below" holds for the lower word only. This is C1's
  missing upper-word variant, with numbers.
- **Pin form:** "1/φ², density, lower mechanical word, intercept 0: F₄₅/F₄₇ agrees for 2,971,215,072 letters (n* − 1)."
  Candidates only; adding them to WORDS_FIXES.md is Will's call.

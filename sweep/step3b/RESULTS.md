# Task 0b step 3b: results, as sealed, with attribution

**Plan and runner:** `sweep/step3b_prefix.py`, committed `8cfda64` before the first run.
**Population:** 47 tier-A fix claims that name a test (status TEST_PRESENT).

## Sealed outcome

| outcome | n |
|---|---|
| INERT (passes before and after the fix) | 32 |
| UNRUNNABLE (fails after the fix: data or environment missing) | 13 |
| FIX_VERIFIED | 1 (`85b4c1e4` F14, `derivflow/readjudicate_v151.py`) |
| NO_TEST_AT_C | 1 (`9920d048`, the test was added later) |

## Attribution: the INERT count is mostly a property of this instrument, not of the legacy tests
Reading the output behind the passes, as `redpath/SITE_RESULTS.md` requires, found two defects in step 3b.

**D1. Pass = exit status 0.** Legacy scripts print their own verdict and exit 0 whatever it says. Two rows
printed a failure on the pre-fix code that the sealed rule scored as a pass:
- `cd68cc1e` (F19, Berry–Robnik ρ swap), `phase34f/run_pipeline_validation.py`. After: `PIPELINE_VALIDATED_READY_TO_FIRE`.
  Before: `poisson_rho_near_0: False`, `br_rho_near_0p3: False`, `PIPELINE_VALIDATION_PARTIAL`.
- `ee4b9be3` (F19), `specarith/cs4/check_ratios_j.py`. After: `=> PASS`. Before: `red path fails as it must False
  … => FAIL`.

Three rows name `tests/test_known_defects.py`, a pytest file with no `__main__`. Run as `python T`, it executes
nothing and exits 0 in 0.1 s. So the three INERTs (`4cb23b65`, `5b146e51`, and `a2d27d61`, the F10 claim) are
vacuous. Several other 0.0 s runs (`railed.py`, `commensurable.py`, `propagation_watch.py`,
`holonomy/verify_holonomy.py`) also print nothing or only a registry summary, so their INERT says nothing either.

**D2. Self-fix overlay.** For 12 INERT rows, the fix commit changes no `.py` file outside the overlaid set
(the test plus files it adds in the test's directory). The fix lives inside the "test" file, so overlaying
it onto the parent commit put the fix into the "before" tree. Those rows are INERT by construction:

`131042fb 2f7f175b 3adcd5af 521a4eac 58057c6c 67ae8c00 814d60d9 89d892b2 9e73970a b21ebaf3 b7191a4c d76ecac8`

(2f7f175b and 89d892b2 also differ between their before and after tails, which only says the 800-character
tail is not a stable fingerprint of a long run.)

## What stands
- The sealed tallies above stand as the step 3b record. They are not re-cut.
- **No INERT from step 3b is used as evidence that a legacy test is blind.**
- UNRUNNABLE (13) and NO_TEST_AT_C (1) are unaffected by D1 and D2. Fixes that rest on those tests stay
  unconfirmed by any test.
- **F10 stays UNTESTED (test defective)** per DECISIONS. Step 3b adds nothing either way, since its F10 run was
  vacuous (D1).

## Successor
`sweep/step3c_successor.py` is committed before its first run. It:
- does not run the 12 self-fix rows, but labels them OVERLAY_SELF_FIX;
- runs pytest-style files under pytest;
- compares full normalised output, with AFTER run twice as an identical-tree (determinism) control;
- has two sealed visibility witnesses (`cd68cc1e`, `ee4b9be3`) and an INERT-reachability witness.

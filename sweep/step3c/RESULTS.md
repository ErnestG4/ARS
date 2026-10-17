# Task 0b step 3c: results (successor to step 3b)

- **Plan and runner:** `sweep/step3c_successor.py`, committed `abddf52` before the first run.
- **Population:** the 33 step-3b rows that came out INERT or FIX_VERIFIED.
- **Raw output:** per-row JSON plus the full `after1` / `after2` / `before` output, in this directory.

## Sealed outcome. Witnesses held, so the run is not void.

| outcome | n |
|---|---|
| OVERLAY_SELF_FIX (the fix sits inside the test file; this design cannot test it) | 12 |
| INERT (output and exit byte-identical on the pre-fix code) | 14 |
| FIX_VISIBLE, SIGNALLED (fails before the fix, passes after) | 4 |
| FIX_VISIBLE, PRINTED_ONLY (exit 0 both times, output differs) | 2 |
| NONDETERMINISTIC | 1 |

The witnesses:
- `cd68cc1e` came out FIX_VISIBLE, as required.
- `ee4b9be3` came out FIX_VISIBLE, as required.
- INERT was reachable.

## Reading the evidence behind each FIX_VISIBLE
This is the session reading the raw output. It does not re-cut the tallies above. The sealed rule already says
FIX_VISIBLE is only an upper bound.

| row | family | what differs before the fix | sees the defect's behaviour? |
|---|---|---|---|
| `a2d27d61` (the F10 claim) | F10 | `ImportError: cannot import name 'gl2z_orbit_reps'`. The tested helper did not exist yet. | **no** (existence) |
| `4cb23b65` | F14 | `AssertionError: … must exist` (4 names) | **no** (existence) |
| `5b146e51` | F01 | 3 ImportErrors for the repaired functions, and one assertion that a new *warning* fires | **no** (existence, or a new guard) |
| `85b4c1e4` | F14 | `KeyError: 'mean_epsraw'`, a field the fix adds | **no** (existence) |
| `cd68cc1e` | F19 | Before: `poisson_rho_near_0: False`, `br_rho_near_0p3: False`, `PIPELINE_VALIDATION_PARTIAL` | **yes**, printed but not signalled |
| `ee4b9be3` | F19 | Before: `red path fails as it must False … => FAIL` | **yes**, printed but not signalled |

`16eb53cf` (`propagation_watch.py`) is NONDETERMINISTIC because the script is stateful. Its high-water ratchet
moved between the two identical-tree runs, from 5 to 0, so it cannot be read.

## What this establishes
- **Of the 21 cited tests this design can test, 2 see the defect they are cited for (both F19), and neither
  sets its exit status.** 14 are byte-identical on the pre-fix code. The 4 SIGNALLED tests fail only because
  the repaired name, field or warning did not exist yet. That is a test of the fix's presence, not of the
  defect.
- **Consequence for the ledger.** No legacy "fixed, test added" claim in tier A is confirmed by its own test
  as a detector. A claim that rests on "the defect is fixed and tested" keeps only the evidence that 0b
  produced independently: the site tests in `redpath/`.
- **F10 stays UNTESTED (test defective)**, consistent with DECISIONS. Its one pre-fix failure is an
  ImportError, not a detection.
- **Not shown here:** whether the 12 self-fix rows' checks can detect anything. The overlay design cannot
  separate a fix from its test when both live in one file.

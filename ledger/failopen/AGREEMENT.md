# Tier-B fail-open on the ledger's traced paths: results and session check

**Plan:** `ledger/failopen_on_path.py`, with the rule and amendment 1 committed before any hit was disposed.

## Population
- **Session-traced paths:** 36 hits, all disposed by the session (`DISPOSITIONS.tsv`).
- **Reader-traced paths (amendment 1):** 640 further hits over 255 functions. Five were refs that are not
  functions: external brocot code, and `path:line` refs.
  - The remaining 635 were disposed by four readers (`reader/F1..F4.tsv`): BENIGN 437, COUNTED 164,
    FAIL_OPEN 34.
- **One off-pattern site**, reported by a reader and confirmed by the session:
  `phase33a/pilot_direct_stats.py:normalize_unit_mean:69`.

## Session check (amendment 1)
- **Every reader FAIL_OPEN was re-read against the pinned code.** All 34 were confirmed (34/34).
- **A seeded sample was re-read.** Seed 20261018, k = 96 of the 635 rows (`reader/SAMPLE.json`, committed
  `077b592` before any re-read). The session agreed on 95 of 96 (Wilson 95% [0.94, 1.00]).
- **The one disagreement, and the fix.** At `agreement_check.regress:74`, the reader called a reachable
  fail-open shape BENIGN because it did not fire on the banked run.
  - The committed rule labels the shape, not whether it fired. So the row is FAIL_OPEN, marked not fired.
    The claim on its path is KSGUEMED_UNBIASED_PROXY; the reader had listed none.
  - The same reader applied the same convention, in its own words, to `brocot_horizon_resolution.cv_max:83`
    and `chialvo_calibrate.run_nfp:173–174`. Those were relabelled for consistency (`check/CORRECTIONS.tsv`).
  - Other BENIGN rows that give a **structural** reason the branch cannot run on the claim's data stay BENIGN.
    This matches the session precedent at `pair_correlation_full`.

## FAIL_OPEN that fired on the claim's own data
Each row below is SESSION grade: read by the session in the pinned code.

| site | claim(s) | what happens | size |
|---|---|---|---|
| `phase33a/pilot_direct_stats.py:normalize_unit_mean:69` | CROSSDOMAIN_PULSAR_33A, NANOGRAV_STRUCTURAL_MISMATCH | Zero inter-TOA spacings are dropped before the unit-mean step, and the output row carries no interval count | **~35–60% of spacings per pulsar** (J1909-3744: 20,879 of 35,036). "Raw TOA" mode is effectively duplicate-collapsed. The field named `rep_med` there is the fraction of spacings > 0.3, not a repulsion integral. |
| `longrange_allen_audit.collect:67` and `longrange_allen_psth_audit.main:73` | IC_H1_STRUCTURAL_READING_WALKED_BACK, RECON_NEURAL_PERUNIT_MARGINAL | Units below 200 gratings spikes are dropped, and no output records it | 11 of 111 OSI-target units. "0/100 RIGID", "96/100 survive" and ρ +0.135 → −0.077 are all over the survivors. |
| `axes.I8_brody_q:154` via `brocot_perAlpha` | BROCOT_PER_ALPHA_RESOLVED (+ two more) | An α with < 50 spacings is dropped, and only the kept n is written | 1 of 256: a near-resonant α (≈ 1/2), so the drop is correlated with the D_Q axis |
| `phase26/per_cell_surrogate.py:104` | NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN | NaN surrogate seeds are skipped by a pandas median | 10 cells (3 in the 83-cell comparison) |
| `phase34b/run_survey.py:181` | LIOUVILLE_NULL_ORTHO, P34AD | Skipped random-walk surrogates stay at amplitude 0 inside the 1000-seed denominator | 8 of 1000. p moves 0.663 → 0.668, and "p = 2 in 99.0%" becomes 99.8% |

## FAIL_OPEN not shown to fire
29 rows, listed in `reader/F*.tsv` and `check/CORRECTIONS.tsv`. The ones that matter most:
- **`instrument_confound.gue_positions:235`.** The canonical GUE reference for the long-range lens silently
  becomes a hard-core train on any exception. It is on the path of 7 claims. No output could show that it
  fired; RIGIDGATE's reference means match Mehta, so it did not fire there.
- **`phase36/kaneko_gcm.py:98`.** A bare `except: pass` over snapshots. Whether it fired was not established;
  the reader's probe timed out.
- **`survey/mask_kag.py:61`.** Low-pair separation bins are left out of the D1 gate's z, uncounted. It is
  reachable at the smallest separations, and whether it fired was not established.

## Effect on the ledger
Every FAIL_OPEN row becomes an `F16_fail_open` flag on its claims (SESSION grade). The flag's effect field
says **fired** or **not shown to fire**. A fired FAIL_OPEN's effect on the claim's number is measured in
the table above where the reader measured it, and is otherwise unmeasured.

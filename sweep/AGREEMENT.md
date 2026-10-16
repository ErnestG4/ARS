# Reader-agreement sample — results (DECISIONS.md 2026-10-16)

- **Plan and draw:** `agreement_sample.py` and `agreement_sample.tsv`, committed `e9483a0`, before any sampled
  site was re-checked. Seed 20261016, k = min(5, N) per family × disposition stratum, 113 groups.
- **Checker:** the main CC session (grade `SESSION`, a model re-check against the pinned source; not a human
  one). Each group was read in its blob with ±2–4 lines of context next to the reader's reason.
- **Row-level results:** `agreement_results.tsv`.

## Disposition (FP vs SHAPE): the session agreed on 113 of 113

| family | n | agree | Wilson 95% |
|---|---|---|---|
| F01 | 10 | 10 | [0.72, 1.00] |
| F02 | 10 | 10 | [0.72, 1.00] |
| F03 | 10 | 10 | [0.72, 1.00] |
| F04 | 10 | 10 | [0.72, 1.00] |
| F05 | 10 | 10 | [0.72, 1.00] |
| F06 | 10 | 10 | [0.72, 1.00] |
| F10 | 6 | 6 | [0.61, 1.00] |
| F11 | 10 | 10 | [0.72, 1.00] |
| F12 | 10 | 10 | [0.72, 1.00] |
| F14 | 7 | 7 | [0.65, 1.00] |
| F19 | 10 | 10 | [0.72, 1.00] |
| F20 | 10 | 10 | [0.72, 1.00] |
| **pooled** | **113** | **113** | **[0.967, 1.000]** |

**Per family, n = 10 bounds the error rate only to ≲ 28%.** The pooled interval is the informative one.

**The independent check is not the session's agreement.** It is the site tests, which are a different
instrument. Of the SHAPE sites with a callable, the sealed test came out RED at 56 entries. Where a SHAPE site
came out not-RED, the recorded concern was outside what the test probes (`redpath/SITE_RESULTS.md`), with
one partial exception: `holonomy.transitions.unfold_poly` has the SHAPE, but passes GUE flatness at
degree 5.

## Record field (REPORTED vs MISSED): not measurable by this check
A mechanical path-level check gave 28 of 53 SHAPE groups agreeing. The disagreements are almost all artefacts
of the check, not reader errors:
- **21 REPORTED rows** cite a commit that names the defective **construction** but not this file's path. The
  reader instructions allowed exactly that. A path-level check cannot confirm or refute them.
- **4 MISSED rows** sit in files that a same-family commit does name, but for a **different defect**. All three
  commits were read:
  - `954839d` is the positional-trim fix; the site is `V1_lyapunov`'s stride.
  - `cd68cc1e` is the ρ ↔ (1 − ρ) swap; the site is the ρ² term.
  - `4cb23b65` is a propagation-backlog sweep naming `universality.py`.
  The MISSED labels stand in substance.

**Consequence for the ledger.** REPORTED/MISSED is READER grade and is not used to clear anything. It says
only whether the legacy record already knew about a site, which bears on how the record is written, not on
whether a claim stands.

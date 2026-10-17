# Ledger claim census: what counts as a claim (committed before any row is extracted)

**Source.** The pin `fe9176617e13`, read from the read-only worktree `ARS_legacy_main`. These are the three
documents the brief names.

## Claim units
- **EPISTEMIC_STATE.md.** One unit per `###` heading. A `##` arc section with no `###` children (lines 1788
  onward) yields one unit per separately stated result in it (a bold verdict word, a named verdict label, or
  a numbered result). Methodological and negative-elimination sections are claims too: `kind = method` or
  `negative`.
- **RESULTS.md.** Only §8 (line 9957 onward) and the TL;DR (lines 14–43). The document says its body is "left
  as written (traceability)" and that §8 is the per-claim accounting. One unit per top-level bullet of §8
  "Validated outputs", per downgrade or survivor in "Reconciliation (2026-06-05)", per failure mode, and per
  LLM-section statement. "Claims not made" and "Limitations" yield no claims.
- **README.md.** One unit per bullet or bold-led paragraph in:
  - "What has been validated";
  - "Cross-substrate universality-class landscape";
  - "Negative-elimination findings";
  - "Known failure modes";
  - "Application to LLM internal states".

## Standing
- A unit is **standing** unless the pin's own text marks it withdrawn, retracted, falsified, superseded or
  halted.
- Non-standing units still get a ledger row, with `status = withdrawn`, so the record is complete. They are
  not traced.
- A downgrade (for example "marginal, not class") is still standing, at its downgraded scope.

## Identity
Units that state the same result in more than one document merge into one claim. The merge rule:
- same substrate,
- same statistic,
- same verdict direction.

Merges are done by the session, and each merge is recorded with every source line. A reader never merges
across documents.

## Grade
- Census rows, and the producing script a reader cites, are **READER** grade.
- A dependency becomes **SESSION** grade only when the session has traced it in the pinned source (the
  call path from script to statistic).
- It becomes **TEST** grade when a sealed test in this repo has exercised it.

## The brief's named claims, traced first by the session
H1, DSI ↔ ks_gue, F1/F0 ↔ rep_med, H2, Brody-q clustering, the cross-substrate fingerprints, the LLM
residual-stream "Wigner GUE" result, AM ≡ Fibonacci, p = 7 (withdrawn). Plus the 909 Hz QPO, re-labelled
**non-evidence** (DECISIONS 2026-10-16).

# Task 2 claim ledger: close-out (2026-10-16)

- **Database:** `ledger/ledger.db`, rebuilt deterministically by `ledger/build.py` from committed sources.
- **Export:** `ledger/CLAIM_LEDGER.md`.
- **Pin:** `fe9176617e13`.

## What the brief and DECISIONS asked for, and where it is

| requirement | state |
|---|---|
| A row for every claim standing in README, EPISTEMIC_STATE and RESULTS | **Done.** 282 census units (`census/`, rule `CENSUS_RULE.md`), with 52 cross-document merges (`census/MERGES.json`) and 10 session-traced claims: 240 ledger claims in all |
| The named claims (H1, DSI, F1/F0, H2, Brody-q, fingerprints, LLM residual, AM ≡ Fibonacci, p = 7) | Traced by the session (`traces/named_claims.json`) |
| Columns: script → functions → data → engine → unfolding → statistic | `dep` table. 140 claims TRACED, 28 PARTIAL, 55 NOT_APPLICABLE (method or discipline statements), 1 NO_CODE. The 16 without a trace status are withdrawn rows, which are not traced. |
| Flags: `joint_q_profile`, RF / p-adic on physical time, global-mean on nonstationary data | `flag` table, with an evidence path and a grade on every row |
| Calibrator radius (item 2) | `calibrator_radius` (from `sweep/calibrators/consumers.jsonl`) and `calibrator` (reader-traced) |
| 0b sites on each claim's path | `claim_site`: 328 links, on 100 claims; **66 claims have at least one RED site on their traced path** |
| Evidence-grade column; claims resting on model-read evidence cannot clear | `grade` on every dep and flag, and `status_grade` on every claim. The `no_reader_only_clear` trigger is red-pathed. **No claim is cleared.** |
| Reader agreement per family (sites) | `sweep/AGREEMENT.md`: 113/113 |
| Reader agreement on traces | `TRACE_AGREEMENT.md`: 21/24 (all three disagreements were flag calls) |
| 909 Hz QPO as non-evidence | QPO_909HZ: `non-evidence`, per DECISIONS |
| Scope rule (verdicts resting only on spacings are re-scoped) | 41 claims re-scoped: 13 at SESSION grade, 28 at READER grade. The LLM residual-stream claim is already withdrawn at the pin, and 0b adds a TEST-grade mechanism for it. |
| Tier-B fail-open on ledger call paths, before close | **Done** (`failopen/`): 36 + 635 hits disposed; 34/34 reader FAIL_OPEN confirmed; sample 95/96. **5 FAIL_OPEN fired on the claims' own data.** 71 `F16_fail_open` flags on 38 claims. |

## Status tally

| status | n | of which SESSION or TEST grade |
|---|---|---|
| open | 124 | 0 (55 of these are NOT_APPLICABLE method statements) |
| flagged | 56 | 28 |
| re-scoped | 41 | 13 |
| withdrawn | 18 | 2 |
| non-evidence | 1 | 1 |

## What the ledger does not establish
- **No claim is shown wrong by the ledger alone.** A flag or a RED site on the path means the claim's number
  rests on a construction with a known defect. How far the number moves is Task 3's question (re-reads, with
  attribution to engine, unfolding or data).
- **READER-grade rows are approximate.** The trace sample bounds the per-claim error only to ≲ 31%, and every
  error it found was a flag call.
- **Gitignored data is hashed from the live legacy tree at build time.** That tree is not pinned by git, so a
  data hash is a fingerprint of what is there now.

## Leads this pass surfaced, for Task 3 and the queues

**Mechanisms that produce the claimed direction by construction (session reasoning, direction only):**
- **Rate mixture → Brody q < 0.** A unit-mean mixture has P(0) = E[λ²]/E[λ]² > 1. This bears on pvc-11
  "99.4% clustered".
- **H1.** OSI-aligned rate change across the concatenated conditions, under a global-mean unfold. This is the
  confound the PSTH re-read targets.

**Readers found more p = 7-type physical-time readings.** In three further claims, p-adic v4 on times in
seconds (q = 7 is a 7 s period):
- CROSS_ENGINE_INDEP_AXES;
- P7_MONKEY1_SPONT_COHERENCE;
- KURAMOTO_PERWINDOW_PADIC_NULL.

**A conflation.** P7_MONKEY1_SPONT_COHERENCE quotes z = +9.77, which is monkey1_gratings. Monkey1_spontaneous
reads +1.91.

**Many headline numbers have no generator at the pin.** These are prose-only numbers (see the PARTIAL rows),
for example:
- the Chialvo verdict numbers;
- the fungal / solar exact-zero counts;
- the 2.6e-14 and 4,492× derivability figures;
- the Brent-terminal xatol test.

## Next, per the agreed order
- **The rest of tier B.**
  - Hard-coded paths (F17): a reader found `rigidgate/run_gate.py` importing from the live tree.
  - Off-path fail-open sites, plus the latent shapes queued here (for example `pair_correlation_full`'s
    0.0-on-insufficient branch).
- **Then Task 1** (ENGINE_V2_SPEC and the gates).

## Addendum 2026-10-17: the rest of tier B
- Tier B is imported (`sweep/tierB/RESULTS.md`, `ledger/tierb_import.py`).
- Statuses: flagged 104 (was 56), open 76 (was 124) under A7; flagged 117, open 63 after A8 (module-level F17 linking, Will 10-17). The other statuses are unchanged. No claim is cleared.
- One 0b site test lost its TEST grade: `calibration_anchors:_fingerprint` is UNTESTABLE, because it needs the
  unpinned `riemann_explorer`.
- Module-level LIVE_TREE shapes do not link to traced functions under the sealed rule: 30 more claims,
  BRODY_PVC11_CLUSTERED among them. Will approved the amendment (A8); applied, and the live-tree flag is now on 68 claims.

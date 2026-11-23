"""Task 3 re-read verdicts for the ledger (Will's rulings on each re-read). Imported by build.py as the last status step.

Each entry sets a claim's status to the verdict Will ruled after its sealed re-read, with his wording as the reason and
the re-read's committed result as evidence. It checks that the claim exists and that the evidence file is committed in
the repo; a missing claim or evidence raises (fail closed).
"""
from pathlib import Path

VERDICTS = [
    dict(claim="H1", status="not supported", grade="TEST",
         reason=("LEGACY VALUES: withdrawn as evidence (band-invariant engine). "
                 "ALLEN: not supported; the per-condition sign is reproduced by rate-only surrogates (post-hoc). "
                 "Caveat beside it: that surrogate is not validated as a rate-only null (it failed a rate-only "
                 "known-answer check in the pvc-11 synthetic power check), so the gap from the real value is not read as "
                 "structure. Basis: legacy rho = +0.363 reproduces exactly (A0, 939/939); mostly data handling (A0b "
                 "+0.083 without stitched spacings or stride); does not survive the PSTH unfold (A1 -0.267, 0/12 "
                 "sessions > 0; A1r -0.089); rate-only surrogates under the same unfold give A1 -0.341 (post-hoc, "
                 "58d2cf3). A2 (engine d_GUE) is UNPOWERED and adds no evidence. "
                 "PVC-11: unread under v2. The 2026-10-20 ruling is unchanged; the brief-C power check stopped: "
                 "criterion defect (371f708). "
                 "REOPEN only if all three hold: (a) a rate-only surrogate validated on planted rate-only cells under the "
                 "same unfold, within a stated tolerance; (b) a criterion with no covariate collinear with tuning, where "
                 "'explained by rate' is decided by surrogate equivalence; (c) false-positive ceilings set from a "
                 "simulated null (Will 2026-11-11). "
                 "ZOO TEST (Will 2026-11-23, accepted a1f8c65): The rate-only surrogate is biased on A1's statistic (KS −3.3 within-cell SD, OSI correlation 0.11 more negative), larger than the post-hoc real-versus-surrogate gap of 0.074. So the post-hoc comparison is uninformative. Reopen condition (a) is not met. Descriptive: rate-only synthetic cells give Spearman(OSI, KS_A1) = −0.41 from the true process. A1's negative sign is therefore no evidence of structure. It isn't directly comparable to the real per-session partial −0.267."),
         evidence="reread/results/H1/result.json",
         decided_in=("Will 2026-10-29, 2026-10-30, 2026-11-11, 2026-11-23 (DECISIONS.md); reread/REREAD_FINDINGS.md; "
                     "reread/pvc11/POWER_CHECK_RESULT.md")),
]

# Process flags on a claim (Will's rulings): a flag table row pointing at the committed evidence; no status change.
PROCESS_FLAGS = [
    dict(claim="H1", flag="process_miss_brief_C", grade="SESSION", evidence="reread/H1C_MAPPING_2026-11-09.md",
         effect=("none on any verdict: brief C (a 2026-11-09 planning session) was drafted without reading the Allen "
                 "re-read (A0-A2, the mechanistic report) or the 2026-10-20 pvc-11 ruling. Caught at mapping (6810ed9), "
                 "before any registration or compute (Will 2026-11-09: record it as a process miss).")),
    dict(claim="H1", flag="pvc11_stopped_criterion_defect", grade="TEST", evidence="reread/pvc11/POWER_CHECK_RESULT.md",
         effect=("none on any verdict; pvc-11 stays unread under v2. The brief-C synthetic power check stopped: criterion "
                 "defect. (1) EXPLAINED BY RATE unreachable under the brief's covariates: rate variance across conditions "
                 "is collinear with tuning (Spearman with OSI +1.000). (2) The shuffled false-positive ceiling (0.05) sat "
                 "at the rule's nominal rate (sum of two one-sided 0.05 tests). Recorded separately: d_GUE's sensitivity "
                 "to the planted structure was 1.000 with no wrong signs. No re-scoring (Will 2026-11-11).")),
    dict(claim="H1", flag="rate_surrogate_unvalidated", grade="TEST", evidence="reread/pvc11/POWER_CHECK_RESULT.md",
         effect=("bounds the Allen post-hoc surrogate comparison: on synthetic rate-only Poisson cells the k_p = 20 PSTH "
                 "surrogate did not reproduce the cells' own statistic under the within-trial unfold (d_GUE, RATE "
                 "covariates: -0.07 real vs +0.14 surrogate). Reopen condition (a) (Will 2026-11-11).")),
    dict(claim="H1", flag="rate_surrogate_not_validated_A1", grade="TEST",
         evidence="gates/results/zoo_rate_surrogate/RESULT.md",
         effect=("zoo known-answer test (a1f8c65, accepted 2026-11-23): S-psth and S-psth-refr NOT VALIDATED on A1's KS "
                 "(shift -3.3 within-cell sd, OSI coupling 0.11 more negative), larger than the post-hoc gap of 0.074, so "
                 "the post-hoc comparison is uninformative and reopen condition (a) is not met. No new surrogate is built "
                 "for H1 unless a separate question needs one (Will 2026-11-23).")),
]


def apply(con, root):
    cur = con.cursor()
    for v in VERDICTS:
        if not cur.execute("SELECT 1 FROM claim WHERE id = ?", (v["claim"],)).fetchone():
            raise ValueError(f"reread verdict for unknown claim {v['claim']}")
        if not (Path(root) / v["evidence"]).exists():
            raise ValueError(f"reread evidence missing: {v['evidence']}")
        cur.execute("UPDATE claim SET status = ?, status_reason = ?, status_grade = ?, decided_in = ? WHERE id = ?",
                    (v["status"], v["reason"], v["grade"], v["decided_in"], v["claim"]))
    for f in PROCESS_FLAGS:
        if not cur.execute("SELECT 1 FROM claim WHERE id = ?", (f["claim"],)).fetchone():
            raise ValueError(f"process flag for unknown claim {f['claim']}")
        if not (Path(root) / f["evidence"]).exists():
            raise ValueError(f"process-flag evidence missing: {f['evidence']}")
        cur.execute("INSERT INTO flag (claim_id, flag, evidence, grade, effect) VALUES (?, ?, ?, ?, ?)",
                    (f["claim"], f["flag"], f["evidence"], f["grade"], f["effect"]))
    return len(VERDICTS) + len(PROCESS_FLAGS)

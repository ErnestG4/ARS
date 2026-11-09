"""Task 3 re-read verdicts for the ledger (Will's rulings on each re-read). Imported by build.py as the last status step.

Each entry sets a claim's status to the verdict Will ruled after its sealed re-read, with his wording as the reason and
the re-read's committed result as evidence. It checks that the claim exists and that the evidence file is committed in
the repo; a missing claim or evidence raises (fail closed).
"""
from pathlib import Path

VERDICTS = [
    dict(claim="H1", status="not supported", grade="TEST",
         reason=("legacy rho = +0.363 reproduces exactly (A0, 939/939); mostly data handling (A0b +0.083 without "
                 "stitched spacings or stride); does not survive the PSTH unfold (A1 -0.267, A1r -0.089). Sign under the "
                 "unfold not interpreted: the unfold does not track the 15 Hz modulation. The verdict rests on A1. A2 (engine d_GUE) "
                 "is UNPOWERED: 3 governing sessions, CI width about 0.53, and on the same 3 sessions A1 cannot be told from "
                 "0 either; A2 adds no evidence either way (Will 2026-10-30)."),
         evidence="reread/results/H1/result.json", decided_in="Will 2026-10-29, 2026-10-30 (DECISIONS.md); reread/REREAD_FINDINGS.md"),
]

# Process flags on a claim (Will's rulings): a flag table row pointing at the committed evidence; no status change.
PROCESS_FLAGS = [
    dict(claim="H1", flag="process_miss_brief_C", grade="SESSION", evidence="reread/H1C_MAPPING_2026-11-09.md",
         effect=("none on any verdict: brief C (a 2026-11-09 planning session) was drafted without reading the Allen "
                 "re-read (A0-A2, the mechanistic report) or the 2026-10-20 pvc-11 ruling. Caught at mapping (6810ed9), "
                 "before any registration or compute (Will 2026-11-09: record it as a process miss).")),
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

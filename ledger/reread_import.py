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


def apply(con, root):
    cur = con.cursor()
    for v in VERDICTS:
        if not cur.execute("SELECT 1 FROM claim WHERE id = ?", (v["claim"],)).fetchone():
            raise ValueError(f"reread verdict for unknown claim {v['claim']}")
        if not (Path(root) / v["evidence"]).exists():
            raise ValueError(f"reread evidence missing: {v['evidence']}")
        cur.execute("UPDATE claim SET status = ?, status_reason = ?, status_grade = ?, decided_in = ? WHERE id = ?",
                    (v["status"], v["reason"], v["grade"], v["decided_in"], v["claim"]))
    return len(VERDICTS)

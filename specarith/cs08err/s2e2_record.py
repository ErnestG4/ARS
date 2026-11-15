#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write results/s2_e2.json: S2-E2 (zero data) from the gate of the 2026-11-14 rerun (pueue 6248), as the committed
design rules: "If no candidate reaches 3, S2 for E2 is recorded FAILED (underpowered) without reading the zeros."
Every number is copied from results/s2run/gate.json; nothing is recomputed.
  s2e2_record.py OUT
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(out):
    assert not os.path.exists(out), "output exists"
    g = json.load(open(os.path.join(HERE, "results", "s2run", "gate.json")))
    best = g["best_separation"]
    opened = best >= 3.0
    assert g["gate"] == ("OPEN DATA" if opened else "FAILED (underpowered)"), "gate label disagrees with its number"
    rec = dict(
        support="S2-E2", holds=False if not opened else None,
        verdict="FAILED (underpowered)" if not opened else "GATE OPEN (stage 2 pending)",
        rule="data opened only for the single statistic with the largest separation, and only if it is >= 3",
        best=g["best"], best_separation=best, threshold=3.0,
        separations={k: v["separation"] for k, v in g["rows"].items()},
        zeros_read=False, witness_run=False,
        run=dict(pueue=6248, limit_core_h=66, source="results/s2run/"))
    with open(out, "w") as fh:
        json.dump(rec, fh, indent=1)
    print("S2-E2 %s: best %s at %.2f SE (threshold 3)" % (rec["verdict"], g["best"], best))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

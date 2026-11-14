#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write results/s3_e2.json: S3-E2 (positivity) as FAILED under Will's 2026-11-14 ruling ("no patch ... report it as
failed unless the check itself is shown to be wrong"). Every number is copied from results/stage1_halted/; nothing is
recomputed. The committed rule is in ERRATA_CS08_DESIGN.md ("E2: positivity", with Amendment 1's floor).
  s3e2_record.py OUT
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
H = os.path.join(HERE, "results", "stage1_halted")


def main(out):
    assert not os.path.exists(out), "output exists"
    st = {e: json.load(open(os.path.join(H, "s3_e2_%s.json" % e))) for e in ("8.0", "12.0", "16.0", "20.0", "30.0")}
    nl = json.load(open(os.path.join(H, "nan_locations.json")))
    r30 = st["30.0"]
    finite = r30["n"] - nl["nonfinite"]
    met_30 = r30["printed_neg_frac"] > 0.0
    rec = dict(
        support="S3-E2", holds=False, verdict="FAILED",
        ruling="Will 2026-11-14: no patch; report as failed unless the check itself is shown to be wrong",
        rule="holds iff printed min < -10*floor at every ell in {12,16,20,30} and corrected min >= -floor at "
             "ell in {16,20,30}; floor = max(evaluator error vs cs4ref at the 10 smallest-|rho| nodes, "
             "truncation change p<=1e5 vs 1e4 at 50 seeded nodes)",
        failing_clause="printed min < -10*floor at ell = 30",
        ell30=dict(floor=r30["floor"], eval_err=r30["eval_err"], trunc=r30["trunc"], threshold=-10 * r30["floor"],
                   n_grid=r30["n"], n_finite=finite, n_nonfinite=nl["nonfinite"],
                   printed_frac_below_threshold=r30["printed_neg_frac"], clause_met_on_finite_points=met_30),
        known_defects=["28 coincident grid points (y = a = 0.2) are NaN in the corrected rho4 (located at ell = 12)",
                       "at ell = 16 and 20 the floor omits a NaN truncation term (max(x, nan) = x)"],
        why_not_shown_wrong="neither defect touches the ell = 30 clause on the finite points: the ell = 30 floor "
                            "includes its truncation term, and the failure holds on all finite points; a coincident "
                            "point could reverse it only if its limit were below -10*floor, which is not shown",
        source=dict(stage1="results/stage1_halted/s3_e2_*.json", nan="results/stage1_halted/nan_locations.json"))
    assert not met_30, "the ell = 30 clause is met on some finite point; this record does not apply"
    with open(out, "w") as fh:
        json.dump(rec, fh, indent=1)
    print("S3-E2 FAILED: ell = 30, 0 of %d finite points below -10*floor = %.3g" % (finite, -10 * r30["floor"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

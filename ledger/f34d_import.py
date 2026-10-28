"""Phase 34d half-sample / subsample-replicate flags for the ledger (specarith round 86). Imported by build.py.

Sources: inputs/handover/ARSV2_LEDGER_NOTE_34D.md (the specarith note, request (1)) and gates/SWEEP_34D_SIBLING.md
(the ARSv2 sibling sweep, sections B and C). Write-up: ledger/F34D_IMPORT.md.

Phase 34d reports sigma^2(K, X)/(N/K) as the mean over 50 random half-samples of the prime angles. Thinning with
retention p maps a count-variance ratio r to p r + (1-p)(1-1/K) N/(N-1), about (r+1)/2 at p = 1/2, so each reading
sits halfway toward 1 and the quoted +- is the half-sample spread. The "within 1 sigma of RW" verdicts are therefore
NOT ESTABLISHED. The 20 x 80% subsample-seed NNS labels are built the same way, and thinning biases them toward
Poisson, i.e. toward BL.

None of these flags is a brief flag (build.py BRIEF), so no claim's status moves. The three claims are already
'flagged' for other reasons. Each row fails closed: the claim must exist, the evidence file must exist, the claim
must cite the construction (text and dep witnesses below), and a duplicate row raises (plain INSERT).
"""
from pathlib import Path

NOTE = "inputs/handover/ARSV2_LEDGER_NOTE_34D.md"
SWEEP = "gates/SWEEP_34D_SIBLING.md"

HALF = ("Phase 34d's sigma^2(K,X)/(N/K) values are means over 50 random half-samples (rng.choice(N, N/2, "
        "replace=False) in phase34d/run_amendments.py:bootstrap_variance and run_x_rate_scan.py). Retention p maps "
        "the full-sample ratio r to p r + (1-p)(1-1/K) N/(N-1), about (r+1)/2 at p = 1/2, so every reading is pulled "
        "halfway toward 1 (the RW saturation value and the Poisson value), and the quoted +- is the half-sample "
        "spread, not the full-sample sampling error. The within-1-sigma RW verdicts (RW_SHAPE_CONFIRMED; X = 1e8, "
        "beta = 0.65: Gaussian 0.984 +- 0.025, Eisenstein 1.000 +- 0.022) are NOT ESTABLISHED (specarith round 86). "
        "For scale, the full-sample Z[i] value at x = 1e8, beta = 0.66 is 0.88. The qualitative X-trend survives. "
        "Not a brief flag: no status change.")

LABEL_34E = ("Same construction as Phase 34d's seed_replicate_nns: the modal NNS quadrant label over 20 random 80% "
             "subsamples (phase34e/run_nns_classification.py:run_level), here 'BL on all 6 in 20/20 subsample "
             "seeds'. Thinning to 80% pushes the nearest-neighbour statistic toward Poisson, i.e. toward BL, so the "
             "20/20 BL robustness reading is biased in the direction it reports. A subsample replicate is a "
             "different statistic, not a robustness check. Suspected, not shown (sibling sweep class UNCLEAR, "
             "leaning DEFECT-LIKE; the full sample is also classified). Not a brief flag: no status change.")

R82 = ("Legacy commit 82fac631 (Phase 34d s7.ter.51 amendment) retracted the full-sample Z[i] bulk verdict TR "
       "(rep_med 0.101, just above the 0.10 TR/BL cut) as a 'threshold artifact', on the strength of 'BL 20/20' "
       "from twenty 80% point subsamples (seed_replicate_nns), and relabelled both substrates BL-bulk. CLASSIFIED a "
       "34d-type defect (Will 2026-10-28; sweep/CORRECTIONS.jsonl): a point-subsample replicate overrode a "
       "full-sample verdict, and thinning biases the NNS label toward Poisson, i.e. toward BL. The ARSv2 sweep had "
       "catalogued the commit as a fix (sweep/fixed_claims.tsv:8 guard_added; sweep/classified.jsonl:30; "
       "sweep/defect_commits.tsv:31); those rows are left as written and superseded by the correction record. The "
       "classification does not re-establish the full-sample TR; how far the label moves is a Task 3 question. Not a "
       "brief flag: no status change.")

# (claim_id, flag, evidence, grade, effect, text witnesses (any must occur), dep witnesses (all must exist))
ROWS = [
    ("GAUSS_EISENSTEIN_RW_VARIANCE", "F34d_half_sample_mean", NOTE, "SESSION", HALF,
     ("RW_SHAPE_CONFIRMED",), ("phase34d/run_amendments.py:bootstrap_variance",)),
    ("P34AD_ARITH_ORTHOGONAL_SURVEY", "F34d_half_sample_mean", NOTE, "SESSION", HALF,
     ("RW_SHAPE_CONFIRMED",), ("phase34d/run_rw_variance_direct.py:variance_in_arcs",
                               "phase34d/run_x_rate_scan.py:main")),
    ("P34E_SARNAK_ANOMALY_REPLICATED", "F34d_subsample_label_suspected", SWEEP, "READER", LABEL_34E,
     ("20/20 subsample seeds",), ("phase34e/run_nns_classification.py:run_level",)),
    ("GAUSS_EISENSTEIN_RW_VARIANCE", "F34d_82fac631_subsample_retraction", "sweep/CORRECTIONS.jsonl", "SESSION", R82,
     ("BL in 20/20 seeds",), ("phase34d/run_amendments.py:seed_replicate_nns",)),
    ("P34AD_ARITH_ORTHOGONAL_SURVEY", "F34d_82fac631_subsample_retraction", "sweep/CORRECTIONS.jsonl", "SESSION", R82,
     ("BL-bulk",), ("phase34d/run_amendments.py:seed_replicate_nns",)),
]


def apply(con, root):
    """Insert the rows; return them as (claim_id, flag). Raises on any failed witness or a duplicate."""
    out = []
    for cid, flag, ev, grade, effect, texts, deps in ROWS:
        if not (Path(root) / ev).exists():
            raise FileNotFoundError(f"F34d evidence missing: {ev}")
        row = con.execute("SELECT text || ' ' || legacy_status || ' ' || COALESCE(verdict_statistic, '') "
                          "FROM claim WHERE id = ?", (cid,)).fetchone()
        if row is None:
            raise ValueError(f"F34d flag targets a claim that does not exist: {cid}")
        if not any(t in row[0] for t in texts):
            raise ValueError(f"F34d witness: {cid} no longer cites {texts}")
        for d in deps:
            if not con.execute("SELECT 1 FROM dep WHERE claim_id = ? AND ref = ?", (cid, d)).fetchone():
                raise ValueError(f"F34d witness: {cid} has no dep {d}")
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)", (cid, flag, ev, grade, effect))
        out.append((cid, flag))
    return out

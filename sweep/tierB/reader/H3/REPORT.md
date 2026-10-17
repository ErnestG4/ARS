# Reader H3 final report (verbatim summary, model-written; READER grade)

Wrote sweep/tierB/H3.jsonl (77 lines, all F16, valid JSON, required keys, input order). Helpers reader/H3/
(dump_ctx.py: git + ast; write_h3.py). No legacy Python, no writes in legacy repos, no commits.

F16: 62 FP (51 BENIGN, 11 COUNTED), 15 SHAPE (all FAIL_OPEN). fired: 1 fired, 4 not_shown, 10 unknown.
Records: 14 MISSED, 1 REPORTED (86b89a941b12); none known_unfixed. 13 prior-labelled hits copied (kaneko
FAIL_OPEN -> SHAPE; BENIGN/COUNTED -> FP).

Five most consequential:
1. phase35a/test3_sub_L_extend.py:116: if the N=100k substrate file cannot be read, each cell is compared with its
   own top value; every cell reads converged and the terminal is SUB_L_CONVERGED. Banked run loaded it: not_shown.
2. ring/stage3_lift.py:117-119 (not on main): with no standard-range class the fallback still emits a winding
   count on a row marked readable; 86b89a941b12 records it firing wrong in 14/15 rows (never read); guard went
   into detectors.py, this generator unchanged.
3. phase36/kuramoto_snapshot_repulsion.py:68, kuramoto_clustering_recheck.py:47, falsification_calibrator.py:59:
   same shape as the ledger's kaneko_gcm.py:98 -- failed snapshots/seeds dropped, rep_med and modal quad over the
   survivors uncounted; feed the BL / INSENSITIVE readings.
4. phase35a/zoo_gap_recheck.py:57: unreadable certified file -> verdict_changed_vs_certified False with nothing
   compared (not_shown).
5. overnight_2026_07_12/run_overnight.py:455: job_C bare except: pass drops cells before the CLUSTERED
   consistency gate; VERDICT_C shows 400/400/325 cells, so not_shown; a brody-only failure would not show there.

Lower confidence SHAPE: svds fallback in h2_surrogates; Hawkes initial guesses returned as the fit in
surrogates.py; propagation_watch.py and check_publish_safe.py gates skipping unreadable files; substrate drop in
reaudit_summary.py.
Convention: BENIGN where the guarded call cannot raise on its inputs (e.g. lstsq on finite data); FAIL_OPEN where
failure depends on data or I/O.
Noted in passing (not disposed): a z-score against 5 surrogates in phase31b; verify_guard_usage d52cfe walking
.claude worktrees.

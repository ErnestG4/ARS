# Reader H2 final report (verbatim summary, model-written; READER grade)

Wrote sweep/tierB/H2.jsonl (76 lines, input order, valid JSON, required keys, family/path/blob matched). No
commits, no legacy Python, no writes in legacy repos. Helpers: reader/H2/ (dump.py, badjsonl.py, nonutf8.py,
write_output.py).

F16: 55 FP (30 BENIGN, 25 COUNTED), 21 SHAPE (all FAIL_OPEN). FAIL_OPEN by fired: 0 fired, 17 not_shown,
4 unknown. For many not_shown rows there is banked evidence the branch did NOT fire: all 46,687 coordinate JSONL
lines at the pin parse; stage3b/3c/3d surfaces bank all 15/45/45 cells; no IBL record has region '?'.

Most consequential:
1. cross_substrate/instrument_confound.py:235 (prior FAIL_OPEN): on eigensolve failure an unflagged Matern-II
   surrogate replaces the canonical GUE reference of the long-range lens.
2. overnight_2026_07_12/loaders.py:60/85/118/137/157: any exception drops a whole session/file/monkey uncounted
   (load_buzsaki and load_ibl also drop the rest of a file); feeds ladder_extended / ladder_n6 inputs, whose driver
   is not committed. Job A logs hc3 at 875 cells vs 923 banked; gap not attributable to this branch -> unknown.
3. derivflow/stage3b_window_surface.py:157 and stage3d_error_model.py:140: as stage3c, a fit failing everywhere
   silently drops a window cell from the spread / swing / percentile statistics (the C bars).
4. cross_substrate/ibl_port.py:84 (two blobs): a failed electrode-location read marks the whole session
   non-visual; its units leave the PILLAR-2 visual-cell test uncounted.
5. derivflow/verify_declared_params.py:86/87 (three blobs): an unreadable .py is skipped, which can only lower the
   count and so pass the BASELINE ratchet.

Calls for the session:
- guard_usage_census: two blobs without prior (5c1f4e098296, 76aba2483924) labelled FAIL_OPEN, low confidence,
  against the copied prior BENIGN on near-identical 0171fdb4215e.
- llmspec/armb/train.py GatePuller (both blobs): SHAPE low confidence, record_ref c9b96740aa5b (same
  gate_not_fail_closed construction fixed only in queue_runner.py) so record MISSED; fails open only on the early
  stop.

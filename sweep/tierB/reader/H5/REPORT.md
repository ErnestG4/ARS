# Reader H5 final report (verbatim summary, model-written; READER grade)

Wrote sweep/tierB/H5.jsonl (142 lines, valid JSON, required keys, input order; checked against the input). No
hit had a `prior`. Dispositions from a table written by reading each blob; helpers reader/H5/ (build_H5.py --
checks path/blob, computes on_main and enclosing -- and ctx.py). No legacy Python run; no writes in legacy
repos; no commits.

Counts (F17): 29 FP, 113 SHAPE. LIVE_TREE 74 (51 REPORTED, 23 MISSED); SILENT 24 (21 REPORTED, 3 MISSED);
LOUD 15.

Judgement calls:
- Hard-coded main checkout ROOT placed on sys.path or read as code (source inventories, seal freeze hashes):
  LIVE_TREE, REPORTED against 497a61f ("hardcoded the main checkout root") -- the match is the reader's reading
  of the record's wording. ROOT used only to open data files: LOUD against a0df412.
  [SESSION NOTE: H4 and H6 mark every LIVE_TREE MISSED; 497a61f is a tree-walker fix. Reconciled in the session
  check.]
- Absolute venv interpreter path PY=/home/combust/fmexplorer/bin/python3: LOUD.
- brocot_tie_lemma.py: SHAPE, low confidence (brocot path on sys.path, nothing imported from it today).

Five most consequential:
1. cross_substrate/brocot_*.py, 19 generators on main (e.g. brocot_truncated_butterfly.py:163): import
   phase3.partial_prediction from the live $HOME/fmexplorer/brocot checkout; banked brocot numbers depend on
   brocot's code at run time; 2d47a14 pinned the graph data, not the code. MISSED.
2. cross_substrate/graph_staleness_census.py:93: re-runs generators with PYTHONPATH=ROOT:BROCOT, so a brocot code
   change shows up as graph staleness. MISSED.
3. gate_census/rail_census.py:53 (+ rail_concentration, sweep_rejected_fits, run_b3_keys): recursively glob every
   JSON/JSONL under the hard-coded root, untracked files included; read main's files from a worktree; empty census
   without error on another machine.
4. guard_usage_census.py:74/81 and negative_space_audit/sweep.py:37 (on main): tree walks with no .claude prune
   (497a61f not on main). Off-main copy 3d9c4a83c8ea applies the /.claude/ filter to the absolute path, so inside
   a worktree it excludes every file.
5. lcap/verify_lcap.py:109 (on main): imports boundary_rate from the hard-coded main checkout (survived a0df412).
   fix_gue_generator.py:29: live-tree shape, scanner from the unversioned riemann_explorer.

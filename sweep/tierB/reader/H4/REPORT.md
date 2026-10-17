# Reader H4 final report (verbatim summary, model-written; READER grade)

Wrote sweep/tierB/H4.jsonl (142 lines, valid JSON, every required key, input order). Helpers: reader/H4/
(dump.py, ctx.py, enclose.py, build_output.py). No legacy Python run; nothing written in the legacy repos.

Counts (F17): 59 FP, 83 SHAPE. SHAPE by severity: 69 LIVE_TREE, 3 SILENT, 11 LOUD. Every LIVE_TREE is MISSED;
the SILENT and LOUD sites are all REPORTED.

Judgement calls:
- riemann_explorer is FP everywhere it appears (14 sys.path.insert groups, medium confidence): unversioned,
  unchanged since 2026-05-06, and none of its modules is imported by these scripts. Docstring
  `PYTHONPATH=riemann_explorer` run lines (20 groups, incl. audit/phase5_runtime.py) FP likewise.
  [SESSION NOTE: H6 graded the same no-import case LIVE_TREE (medium, latent); reconciled in the session check.]
- An expandvars-ed path is still LIVE_TREE when it puts a code tree on sys.path.
- Five unexpanded allen_cache sites look SILENT by their own glob but were graded LOUD: a read_csv / dropna on
  the same unexpanded path raises first.

Five most consequential:
1. cross_substrate/brocot_*.py (~40 groups, e.g. brocot_above_horizon.py:110): the live brocot git checkout on
   sys.path; phase3.partial_prediction imported from it; no brocot commit is pinned.
2. calibrator_panel.py:229,255: a shared module imports bridge/ginibre_sampler and comb/exact_offsets from the
   hard-coded main checkout.
3. bridge/*.py and comb/*.py (e.g. bridge/run_bridge_a.py:18-21, comb/singular_series.py:35): the main
   checkout's observer_b and phase34d code runs instead of the blob's.
4. approximability/farey_class_certify.py:22 and task3_d3_*.py: refsuite d3_farey and d1_fibonacci imported
   from the unversioned mathtest tree.
5. bounded_census/measure_rails.py:13 and discriminator_redpath.py:21 (SILENT): main-checkout root hard-coded;
   497a61f84fd1 fixed it but is not an ancestor of the pinned main, so both are unfixed there.

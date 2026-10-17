# Reader H6 final report (verbatim, model-written; READER grade)

Wrote sweep/tierB/H6.jsonl (140 lines, input order; every line checked for valid JSON, the 13 required keys,
and matching family/path/blob). No input hit carried `prior`. Helpers: reader/H6/ (ctx.py, scanner_closure.py,
compile_check.py, dispose.py); git cat-file / rev-parse / grep plus ast.parse / compile() only.

Counts (F17): FP 45, SHAPE 95. SHAPE by severity: LIVE_TREE 52 (44 on main), SILENT 10 (4 on main), LOUD 33.
Record: 25 REPORTED (63e42f, 0857399, 7a6355, a3c7ff1, 497a61f), 70 MISSED; no classifier row covers the
live-tree imports, so all 52 LIVE_TREE are MISSED.

Judgement calls: riemann_explorer is a sibling directory with no git history and nothing pinned; only
`scanner` resolves from it. Files that reach `scanner` (directly or via signal_gen / field_generator):
LIVE_TREE, high confidence. Path on sys.path[0] but nothing imported from it: LIVE_TREE, medium, latent.
Unexpanded '$HOME' on sys.path: LOUD where an ImportError follows, FP where nothing needs the directory.

Five most consequential:
1. signal_gen.py:16 and run_zeta_phase2.py:32 (main): `import scanner` from the live riemann_explorer; ~20
   drivers and calibrators reach it through signal_gen.
2. verify/tier2_longrange_unfold.py:30 (main): the live brocot checkout at sys.path[0]; phase3.partial_prediction
   resolves only there and feeds the tier-2 brocot rows.
3. specarith/ph1/rf_fwer_conv.py:6 (main): another branch's nested worktree (.claude/worktrees/ph6-xp) on
   sys.path, so `rfwire` comes from that worktree.
4. survey/run_d2_gates.py:22, run_d3_measure.py:12, run_mask_kag.py:21 and the rigidgate gate scripts (main):
   import from the main checkout's absolute path; survey/seal_prereg.py and rigidgate/seal_prereg.py also hash
   the main checkout's code into their seals.
5. verify_all.py:51 and verify_guard_usage.py:37/140 (main): the walk does not skip .claude, so the board and
   guard counts include worktree copies; the 497a61f fix is on other branches but not on the pinned main.

Aside: the 63e42f rewrite left three on-main blobs that do not compile (`import os` before
`from __future__`): phase33a/pilot_ars_runs.py, phase33a/pilot_direct_stats.py, phase33b/pilot_mass_spectrum.py.

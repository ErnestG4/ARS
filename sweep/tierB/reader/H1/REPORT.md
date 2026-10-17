# Reader H1 final report (verbatim summary, model-written; READER grade)

Wrote sweep/tierB/H1.jsonl (119 lines, valid JSON, required keys, input order; family/path/blob matched and every
record_ref present in family_map.tsv, checked by script). No commits, no legacy writes, no legacy Python. Helpers
reader/H1/ (dump, show, encl, gen).

| family | FP | SHAPE | SHAPE breakdown |
|---|---|---|---|
| F08 | 49 | 44 | 35 z, 9 empirical_p; 1 REPORTED, 43 MISSED |
| F09 | 11 | 5 | 4 REPORTED (02329af9068e, pre-fix blobs), 1 MISSED |
| F13 | 5 | 5 | all REPORTED |

Five most consequential:
1. derivflow/science_rate_question.py:204-210: sealed shape-z behind RATE-SEED-DEPENDENT from an absolute_sigma
   covariance whose per-k SEMs share the 16 replicates. REPORTED (65949b492865), known unfixed.
2. phase32b/per_cell_decomposition.py:174/179: RNG reseeded default_rng(seed+98765) inside the window loop; z read
   at z>2 against 3 draws; 0f1b4e29c288's repair went to phase38 files only.
3. phase31b, 13 sites (e.g. pvc11_per_window_padic_all.py:111/139, allen_per_window_padic.py:80/128): z against 5
   (or 3) draws, ddof 0, read at z>2, default_rng(seed+12345) re-created per window/unit; feed the p=7 stationarity
   verdicts; phase32a/extract_natural_movie_comparison.py re-reads those z>2. All MISSED.
4. arsrh/phase2_dbn_flow.py:85: surmise 0.60266 hard-coded as the "GUE ref" for flowed zeta zeros; gap to large-N
   ~half the jitter floor; on main, not among the tables 02329af9068e fixed.
5. Phase 22b/24/25 survival tests count real > 95th percentile of 5-7 surrogates as passing at 5%, but 5-7 draws
   cannot give an empirical p below 1/6-1/8 (e.g. phase22b/pass_e_tighten_seeds.py:135, phase24/run_h2.py:257,
   phase22b/pass_d_glm_surrogate.py:487).

Judgement calls: 12 longrange_verdict callers + its definition SHAPE (z against 8-16 draws, ddof 0, |z|<=2.5),
T08 not run (reader guessed GREEN). z computed but never thresholded in code -> FP (phase33a/pilot_ars_runs.py
2 draws low conf, phase33b, comcat_port.py). Low confidence: phase26/per_cell_surrogate.py, lcap/misclass_rate.py,
verify_paper_numbers.py, stage3e_identifiability.py. enclosing null for FP; for 25 off-main groups the
longrange_verdict callee's sidedness was not determinable (sided null).

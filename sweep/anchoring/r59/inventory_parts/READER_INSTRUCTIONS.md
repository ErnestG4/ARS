# Round-59 inventory: reader instructions (PATTERNS.md A9.5, step 3)

You read; you do not compute statistics and you do not run legacy code. Read-only everywhere except your one
output file.

- Legacy code: `/home/combust/fmexplorer/ARS_legacy_main` is a git worktree checked out at the pin
  `fe9176617e13f422d28e849532be0a61dc8a918b` (read files directly, or `git -C ... show fe9176617e13:<path>`).
  Never edit it. Never run its scripts or import its modules.
- Data files are gitignored in the legacy repo and live in the LIVE tree `/home/combust/fmexplorer/criticality_tool/`
  (same relative path). You may `ls -la`, `wc -l` or `head -3` a data file to establish how many events it holds;
  do not compute anything else from data. Never download anything. Never touch `specarith/ph2r2/data/platt_fresh/`.
- Your batch: `sweep/anchoring/r59/inventory_parts/input_<B>.json` in `/home/combust/fmexplorer/ARSv2` (claims,
  their ledger text and deps, and for each claim the T22 entries it depends on, with `site` = [file, function]
  and `refs` = the claim's dependency rows through which the static closure reaches that function).

## Task, per claim and per entry it depends on
Find what the site function actually received in the claim's own run, by reading the claim's producing scripts,
configs, drivers and the RESULTS / FINDINGS / EPISTEMIC_STATE text the claim cites, at the pin:
1. the call path from the claim's script to the site function (script:function -> ... -> site);
2. the input sequence the site receives: its source (data file path, or generator file:function and arguments),
   any preprocessing / unfolding between the source and the site call;
3. n = number of events in ONE call of the site, as the claim ran it. If the site is called many times with
   different n (per unit, per band q, per window, per seed), give the distinct values or the range, and say what
   varies. Read n from the record (a RESULTS line, a config constant, a docstring with the run's numbers, or the
   data file's size combined with the code's slicing). If it cannot be established, n = null and say why;
4. the window lengths / bin widths / T-grid at that call, in the input's units and in mean spacings if derivable;
5. the rigidity class of that input:
   - `ZETA`: zeros of zeta or of any L-function;
   - `RMT`: GUE / GOE / CUE / COE / beta-ensemble or other random-matrix calibrators or surrogates;
   - `LATTICE`: clocks, periodic trains, jittered lattices (incl. synthetic "clock" or "periodic" classes);
   - `CHAIN`: metallic-mean / Fibonacci chains, Sturmian sequences;
   - `SUBPOISSON:<reason>`: another input known to be sub-Poissonian (Farey fractions, quasicrystal,
     quasi-periodic operator spectra, ...), with the reason;
   - `NONRIGID:<reason>`: ONLY with a recorded reason that it has no lattice to lock to: a Poisson surrogate or
     generator, or a substrate the legacy record itself measured as super-Poissonian / clustered (cite the
     file:line of that measurement). Neural spike trains without such a citation are UNCLEAR;
   - `UNCLEAR`: anything else (it will be treated as rigid). When in doubt, UNCLEAR.
   If a claim's run feeds several inputs (e.g. data plus surrogate classes, or a synthetic zoo), give one row per
   input.
6. `on_verdict_path`: does the site's output feed the statistic the claim's verdict rests on (yes / no / unclear)?
   (Example: `arithmetic_toolkit.fano_curve` is computed inside `joint_q_profile` on a synthetic cumsum of pooled
   band spacings, `t_synth`, for every band q; a verdict reading only ks_gue_q does not use it: "no".) This is
   informative only; it does not remove a row.

If a claim's dependency reaches the site only through a path the claim never runs (dead branch, a helper in the
same file not used by the claim's driver), still write the row, with input "not run on the claim's path" and a
note with the evidence.

## Output
Write JSON Lines to `sweep/anchoring/r59/inventory_parts/<B>.jsonl` (one object per line; overwrite the file as a
whole at the end). Every claim in your batch gets at least one row per entry it depends on (a claim with no
entries, e.g. one in scope only by rule, gets one row with entry null and a note on what its code runs). Fields:

    {"claim": "...", "entry": "<T22 key>", "call_path": "...", "input": "<short name>",
     "source": "<data path in the live tree | generator file:function(args) | ...>",
     "source_kind": "data" | "generator" | "derived" | "none",
     "preprocessing": "...", "n": <int or null>, "n_values": [<ints>] or null, "n_range": [lo, hi] or null,
     "n_varies_over": "<per unit / per q band / ...>" or null, "n_evidence": ["path:line", ...],
     "windows": "<as the code has it>", "windows_mean_spacings": [<numbers>] or null,
     "rigidity": "ZETA" | "RMT" | "LATTICE" | "CHAIN" | "SUBPOISSON:<reason>" | "NONRIGID:<reason>" | "UNCLEAR",
     "rigidity_evidence": ["path:line", ...], "on_verdict_path": "yes" | "no" | "unclear",
     "evidence": ["path:line", ...], "notes": "...", "grade": "READER"}

Paths in evidence are pinned-tree paths with line numbers at the pin. Be concrete: a later step reruns the
site on exactly this input at exactly this n, so a wrong n or a wrong source is worse than null with a reason.
Do not stop to ask questions. When finished, reply with: the file path, the number of rows, a count by
rigidity class, and the rows where n is null or the class is UNCLEAR (claim, entry, one line why).

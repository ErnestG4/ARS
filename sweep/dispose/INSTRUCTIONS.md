# Site disposition — instructions given to each reader (Task 0b, tier A)

These instructions are committed with the outputs because the dispositions are model-written. Each reader
handles one group file `input_<G>.jsonl` and writes exactly one output file `<G>.jsonl`.

## Read-only rules
- **Legacy repo:** `/home/combust/fmexplorer/criticality_tool`. Read it only with `git -C <repo> cat-file -p <blob>`,
  `git show <rev>:<path>`, `git log`, `git grep` and `git ls-tree`.
  - Never checkout, commit, stash, reset, or write anything in it or its worktrees.
  - Never run its Python.
- **Scratch:** use ONLY your own private directory,
  `/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/scratchpad/dispose_<G>/`
  (create it). An earlier run lost work when parallel agents wrote the same generic filename in a shared
  scratch folder.
- **Context files (ARSv2, read-only):** `sweep/PATTERNS.md` (families, disposition rule, red-path tests),
  `sweep/family_map.tsv` (which commits belong to which family) and `sweep/classified.jsonl` (per-commit
  mechanism, code_signature, files_fixed, fix_scope).

## Input
Each line of `input_<G>.jsonl` is one group:
`{family, path, blob, n_revs, hits:[{sig, line, text}]}`.
- `blob` is a 12-hex abbreviation; read it with `git cat-file -p <blob>`.
- Hits are candidate lines from a recall-oriented regex. Most groups are false positives for the family's
  *defect*: a regex match is not a defect.

## Disposition (one output line per input group, in input order)
```
{"family","path","blob",
 "disposition": "FP" | "SHAPE",
 "reason": one sentence -- for FP why the hit is not the defect; for SHAPE what the defective computation is,
 "shape_lines": [line numbers that instantiate the shape],
 "record": "REPORTED" | "MISSED"   (SHAPE only; null for FP),
 "record_ref": commit hash(es) from family_map.tsv/classified.jsonl that name this path or this exact
               construction, or null,
 "known_unfixed": true if a referencing commit says not_fixed, else false,
 "enclosing": function name containing the shape, or "<module>",
 "importable": true only if importing the file has no side effects beyond defs, imports and constants (or all
               top-level work sits under `if __name__ == "__main__":`), and its imports resolve in-repo or to
               standard scientific packages,
 "callable": "dotted.module.path:function" when importable and the shape is reached by calling one function,
             else null,
 "call_hint": how to call it on a sorted event-time array or a spacing array (argument names and units), or null,
 "computes": a few words on what the code produces (e.g. "ks_gue per cell for H1"),
 "on_main": true if `git -C <repo> rev-parse fe9176617e13:<path>` equals this blob's full sha, else false,
 "confidence": "high" | "medium" | "low"}
```

Rules:
- **SHAPE means the hit instantiates the family's defective shape as PATTERNS.md defines it,** not merely the
  same function name. Examples:
  - F01: a clip at 0 of a quantity that is legitimately negative (e.g. 1 − R₂), or bounds (0, 1) on a parameter
    whose data can sit beyond them. `np.maximum(0, x)` on a count or a variance is FP.
  - F02: global unit-mean normalisation of spacings from a process that is NOT known to be stationary at unit
    density (spike trains, pooled conditions, a raw eigenvalue spectrum), or a self-unfold across concatenated
    conditions. Normalising spacings that were already locally unfolded, or a stationary synthetic, is FP.
  - F03: the passage-time map `t*f − 1` (or `t/f − 1`) followed by per-band mean normalisation; any call of
    `joint_q_profile` / `_analytical_passage` / `padic_per_band` whose band axis is read as frequency-resolved.
  - F04: an output that changes with the unit of t (1-unit binning of physical time, `fc_ref = 1.0` in the file's
    unit, absolute-seconds thresholds compared across substrates, fixed windows in physical units).
  - F05: polynomial counting-function unfolds (degree, conditioning, curvature), L-function counting functions of
    the wrong degree, unfolding against a fixed reference N while N varies.
  - F06: a classifier that returns a class label by argmin over KS distances with no reject option, **or** a
    consumer that reads `best` and ignores `fit_rejected` / `fit_poor`.
  - F10: pooling or superposing trains/objects before a spacing or RF statistic read as per-unit or per-object.
  - F11: events extracted from a continuous trace (find_peaks, crossings, minimum-separation filters, integer
    positions) whose spacing statistic is then read as level repulsion.
  - F12: stride decimation `[::k]`, the `JPF_CAP` cap, positional slices of sorted spacings, or parity splits,
    applied before a statistic that depends on adjacency.
  - F14 (tier A part): float64 `np.exp(1j…)` / `np.exp(2j*np.pi…)` whose argument can reach |x| ≥ 1e9 rad on
    the site's real inputs. Small arguments are FP.
  - F19: RMT/arithmetic generators and reference formulas whose variance, normalisation, sign, constant or
    convention is wrong. A correct generator is FP.
  - F20: zero/eigenvalue lists loaded without a completeness or pin check (path + hash); remote catalogues trusted
    without client-side checks.
- **When unsure,** say so in "reason" and set confidence "low". Never guess a commit reference. Never mark
  REPORTED without a hash.
- **Archived and duplicate copies** (the same code on several branches) are separate input groups. Dispose each
  on its own content.

When done, reply in under 300 words: counts of FP and SHAPE per family; how many SHAPE are MISSED vs REPORTED;
how many SHAPE are importable with a callable; and the five most consequential MISSED sites (path:line, one line
each on why).

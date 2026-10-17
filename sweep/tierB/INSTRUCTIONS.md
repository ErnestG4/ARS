# Tier-B site disposition: instructions given to each reader (PATTERNS.md A7)

These instructions are committed with the outputs because the dispositions are model-written. Each reader
handles one file `sweep/tierB/input_<H>.jsonl` and writes exactly one output file `sweep/tierB/<H>.jsonl`.

## Read-only rules
- **Legacy repo:** `/home/combust/fmexplorer/criticality_tool`, and the pinned worktree
  `/home/combust/fmexplorer/ARS_legacy_main` (at `fe9176617e13`).
  - Read them only with `git -C <repo> cat-file -p <blob>`, `git show <rev>:<path>`, `git log`,
    `git grep` and `git ls-tree`.
  - Never checkout, commit, stash, reset, or write anything in them or their worktrees.
  - **Never run legacy Python.**
- **Scratch:** use only your own private directory,
  `/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/scratchpad/tierB_<H>/`
  (create it).
- **ARSv2:** write only your one output file, plus helper scripts under `sweep/tierB/reader/<H>/`. Never
  commit.
- **Context (read-only):**
  - `sweep/PATTERNS.md`: read the "Disposition rule" section and amendment **A7**, which defines SHAPE for
    each tier-B family;
  - `sweep/family_map.tsv` and `sweep/classified.jsonl`: per-commit mechanism, and the record of earlier
    fixes;
  - `ledger/failopen_on_path.py` (docstring): the FAIL_OPEN / COUNTED / BENIGN rule that F16 uses.

## Input
Each line of the input is one group, `{family, path, blob, n_revs, hits:[{sig, line, text, prior?}]}`.
- `blob` is a 12-hex abbreviation of a legacy blob; read it with `git -C <repo> cat-file -p <blob>`.
- A hit with `prior` was already disposed on the ledger's traced paths. Copy its label (FAIL_OPEN → SHAPE,
  COUNTED or BENIGN → FP) and do not re-dispose it.
- Hits come from a recall-oriented regex. A match is not a defect; most groups are FP.

## Output: one line per input group, in input order
```
{"family","path","blob",
 "disposition": "FP" | "SHAPE",
 "reason": one sentence -- for FP, why the hit is not the defect; for SHAPE, what the defective computation is
           and what it feeds,
 "shape_lines": [line numbers that instantiate the shape],
 "enclosing": the function containing the shape, or "<module>" (for several, "a; b"),
 "record": "REPORTED" | "MISSED" | null   (SHAPE only),
 "record_ref": a commit hash from family_map.tsv / classified.jsonl that names this path or construction, or null,
 "known_unfixed": true | false,
 "on_main": true if `git -C <repo> rev-parse fe9176617e13:<path>` gives this blob, else false,
 "confidence": "high" | "medium" | "low",
 "detail": a family-specific object (below)}
```

The `detail` object, by family:
- **F08:**
  - `{"form": "z" | "empirical_p" | "extrapolation" | "reseed" | null,`
  - `"n_draws": int|null, "ddof": 0|1|null, "threshold": float|null, "sided": "one" | "two" | null,`
  - `"reading_line": int|null}`
  - Fill in what the code shows. A z computed with `np.std` with no ddof argument is ddof 0. Write null
    where the code does not determine a value. Never guess.
- **F09 (constants):** `{"value": "...", "label_in_code": "...", "used_as": "surmise" | "large_N" | "other"}`.
  - The reference values are not given to you. Judge mislabelling and use from the code and its comments.
    The session scores the digits.
- **F13:** `{"sigma_source": "measured" | "estimated" | "nominal" | "unknown"}`.
- **F16:**
  - `{"fo_label": "FAIL_OPEN" | "COUNTED" | "BENIGN",`
  - `"fired": "fired" | "not_shown" | "unknown" | null}`
  - `fired` is set only for FAIL_OPEN. "fired" requires banked evidence in the repo that the branch ran on
    a real input (cite it in the reason).
- **F17:**
  - `{"severity": "LIVE_TREE" | "SILENT" | "LOUD" | null,`
  - `"mechanism": "unexpanded_home" | "abs_path" | "sys_path_live" | "tree_walk" | "pipe_status" | "pgrep" | "other"}`
  - Severity is null for FP.

## Rules
- **SHAPE means the hit instantiates the family's defective shape as A7 defines it.** The same function name
  or pattern is not enough.
- **When unsure,** say so in the reason and set confidence "low". Never guess a commit reference. Never mark
  REPORTED without a hash.
- **Archived and duplicate copies** (the same code on several branches) are separate groups. Dispose each one
  on its own content.
- **F17:** `'$HOME/...'` inside a Python string is not expanded unless `os.path.expandvars` or
  `os.path.expanduser` (or an `arspaths` helper) is applied on the way to use.
  - Check the use: does it reach a glob, `exists()`, or a try/skip (SILENT), or a direct `open` /
    `np.load` (LOUD)?
  - In shell, `$HOME/` unquoted or in double quotes is expanded (FP); in single quotes it is not.
  - A hard-coded path to a legacy checkout placed on `sys.path` (`sys.path.insert`, `PYTHONPATH`) is
    LIVE_TREE.

When done, reply in under 300 words:
- FP and SHAPE counts per family;
- for F17, SHAPE counts by severity;
- for F16, FAIL_OPEN counts by `fired`;
- the five most consequential SHAPE sites (path:line, one line each on why).

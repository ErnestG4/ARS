# T17-self: did ARSv2's own 0b site tests import legacy code from outside the pinned archive?

- **Rule:** PATTERNS.md A7.
- **Scripts:** `t17_self.py` (committed `30c8c48` before its run) and `t17_rerun_blocked.py` (committed
  before its run, plus one harness fix, below).
- **Raw output:** `t17_self.json`, `t17_rerun.json`, `t17_rerun/`.

## Sealed outcome. Witnesses held: the decoy came out RED, a plain numpy import GREEN.

| tree | entries replayed | RED |
|---|---|---|
| main (`fe91766`) | 53 | 26 |
| tip (`0d17e0d`) | 21 | 1 |

## Attribution
- **The replay's own artefact.** `cross_substrate.allen_hpf` is RED on both trees, with one offender:
  `__mp_main__`. That is multiprocessing's alias of the replay script itself, not legacy code. It was not
  re-run. Separately, the `baseline_offenders` field in `t17_self.json` is wrong: it was printed after
  being mutated. The per-entry results are unaffected.
- **25 main entries loaded legacy modules from the live checkout `/home/combust/fmexplorer/criticality_tool`.**
  36 modules in all.
  - **Mechanism.** Legacy modules put the live root (or subdirectories of it) at `sys.path[0]`, so later
    imports in the same worker resolved there, ahead of the scratch archive.
  - **The code was still the pinned code.** All 36 files are byte-identical to their blob at the pin
    (`git hash-object` = `rev-parse fe91766:<path>`). All mtimes predate the 10-16 site tests. No `.py`
    is modified in the live worktree, and the live HEAD (`67734198`) is unchanged since 09-30. No
    function-level import in a tested module resolves to any of the 241 `.py` files that differ between
    the pin and the live HEAD. (The pin is not an ancestor of the live HEAD, after the 09-21 history
    rewrite.)
- **One entry loaded an unpinned external module.** `cross_substrate.calibration_anchors:_fingerprint`
  imported `scanner` from `/home/combust/fmexplorer/riemann_explorer`.
  - That directory has no git history, so nothing pins it.
  - Its `scanner.py` is 33,185 bytes, mtime 05-06, sha256 `e5ffeb280bcc3add12b7c36074f73c4b61bbf2b69b637e21a7a690b5176c2f52`
    (recorded 10-17).

## Re-run with the live checkout and riemann_explorer blocked (the sealed remedy)
- 25 entries were re-run, with no module leaking from a blocked root.
- **24 of 25 are equal to the banked site JSON** on every field except `seconds` and `via`. Their TEST
  grade is restored.
- **`calibration_anchors:_fingerprint` gives ERROR** (`NameError: name 'classify' is not defined`). Without
  riemann_explorer, the module's `scanner` import fails and the function cannot run.
  - Its TEST grade stays void, and the site (`F02:cross_substrate/calibration_anchors.py:a73c9ac43a53`,
    banked RED) is re-graded **UNTESTABLE: needs an unpinned external module**.
  - The banked RED is kept as an observation at the sha256 above.
- **Harness defect (mine).** The first re-run's post-run leak scan crashed: it iterated `sys.modules`
  while the dict was changing. So that run never formed a summary.
  - Its per-entry RED/GREEN lines were printed and seen. The comparison criterion was fixed before the
    run.
  - The fix snapshots the dict. The outputs were deleted and everything re-run, so the leak scan ran in
    the same process as the tests. (The fix commit's message says the first outputs were discarded
    "unread". Correction: their printed result lines had been seen.)

## What this establishes
- **0b's TEST grades stand for 24 of the 25 affected entries,** by re-run with the paths blocked, not only
  by the byte-identity argument.
- **One TEST-grade site is void** (calibration_anchors).
- **The same mechanism is a live finding in the legacy code itself** (F17 LIVE_TREE, reader results). A
  banked legacy number is computed by whatever the live checkout and riemann_explorer held at run time,
  not by the blob that is cited for it.

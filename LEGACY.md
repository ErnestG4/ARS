# The legacy tree, and how ARSv2 reads it

The legacy ARS repository (`criticality_tool`, GitHub `ErnestG4/ARS`, Forgejo `Combust/ARS`) is **frozen**.
ARSv2 never writes to it and never imports from a live checkout of it.

## The pin

| | |
|---|---|
| legacy repo | `/home/combust/fmexplorer/criticality_tool` |
| read-only worktree | `/home/combust/fmexplorer/ARS_legacy_main` |
| pinned commit | `fe9176617e13f422d28e849532be0a61dc8a918b` (`origin/main`, 2026-10-12, "Merge pull request #3 from ErnestG4/specarith") — the public `main` the independent review read |
| HEAD | detached; files `chmod a-w` |

Created 2026-10-16 at `79a79208` (the local `main` ref, which is STALE: 190 commits behind `origin/main`), then
re-pinned the same day to `fe91766` when the review named it. Created with
`git -C criticality_tool worktree add --detach ../ARS_legacy_main 79a79208…`.

A path is not a pin. Any ARSv2 code or document that cites legacy content cites **this commit hash**, and
any tool that reads the worktree checks `git -C ARS_legacy_main rev-parse HEAD` equals it before reading
(fail closed).

## What the pin does not cover

- **Other legacy branches.** `main` does not contain the later arcs (`derivflow-modes`, `specarith`,
  `ring`, `llm-spectra`, `demod-ret1`, …). Where a task needs one of them (Task 0b's commit sweep and the
  Task 2 claim trace do), it reads that branch **by commit hash** (`git show <hash>:<path>`), and the hash is
  recorded with the result.
- **Gitignored data.** Raw data, caches and banked artifacts that were never committed are not in the
  worktree. Any read of them names the path and its sha256.
- **Pre-git history.** None exists before ~2026-05-05; the legacy history starts 2026-05-07. The pre-scrub
  bundle `criticality_tool/internaldocs/ARS-prescrub-20260603-010118.bundle` holds history from before the
  2026-06-03 de-identification scrub.

Running legacy Python from the worktree: use `PYTHONDONTWRITEBYTECODE=1` (the tree is read-only) and the
shared venv `/home/combust/fmexplorer/bin/python3`.

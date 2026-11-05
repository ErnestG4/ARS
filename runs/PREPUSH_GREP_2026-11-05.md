# Pre-push grep, 2026-11-05 (Will: before any push)

`git grep -I -i "claude\|anthropic"` over tracked files, plus `grep -i` over the metadata files.

- **Metadata** (`.zenodo.json`, `CITATION.cff`, `ZENODO_RECORD_NOTES.md`, `README.md`, `LICENSE`): **0 matches**.
- **Tracked files (before this file was added): 112 match "claude", 0 match "anthropic".**
  - Nearly all are paths: the session scratch `/tmp/claude-1000/…` in results and logs, the remote scratch
    `~/tmp/claude/`, `.claude/worktrees`, and tmux session `claude`.
  - The word-level uses are in `runs/MECH_MONITOR_M4.md` and `runs/mech_watch.sh` ("what Claude watches"), and in
    `sweep/list_defect_commits.py` (the trailer-stripping regex).
- **Commit messages:** no co-author, session or "Generated with" trailers. One message describes the dedupe key that
  strips them.
- The 2026-10-30 switch check ruled that the scratch-path mentions stay (Will). The word-level ones are for Will to
  rule on.


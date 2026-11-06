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


## Resolved (Will 2026-11-05)
None of the three files is in a sealed hash set. That was checked against the mech `CODE_FILES`, `gates/SEAL.json`,
the stamp manifests and every tracked record (by path and by sha256).
- `runs/MECH_MONITOR_M4.md`: "what the monitor watches", plus the three other word-level uses ("does about each
  event", "never removed by", "a background watch raises an event on").
- `runs/mech_watch.sh`: "event stream for the monitor".
- `sweep/list_defect_commits.py`: the trailer regex is now generic (`Co-Authored-By:`, any `<tool>-Session:`, any
  "Generated with [tool]" line).
  - On all 4,973 legacy commit messages it strips exactly what the old pattern did (1,889 messages, 0 differ), so
    the banked step-1 output is unchanged.
  - Its docstring is reworded to match.
- Path and tmux strings stay in logs, records and sealed files.
- The only word-level mentions left are the quotations in this file's list above.

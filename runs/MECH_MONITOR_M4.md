# H1 mech M4 production: monitoring plan

Written 2026-11-01, before launch. The run follows H1_MECH_RULE "Correction M4"; this file says how it is watched,
what stops it, and what the monitor does about each event. Nothing here changes a hashed file.

## 1. Shape of the run
- **Work:** about 870 workstation-equivalent CPU-h: F4 828 (first-wave projection) plus about 41 for the remaining
  F1/F2 blocks. 52,768 chunks of 25 replicates in all (9,291 already on disk), about 1 GB of chunks at about 20 KB each.
- **Machines and roles.**

  | machine | workers | blocks | hours |
  |---|---|---|---|
  | workstation | 12 (nice 10) | F12member, F12conf, F12power at share 0-59/60, then its F4 share | overnight only (Will's daytime machine) |
  | spot | 24 or the re-probed figure (nice 19) | F4 only: its F4 per-job models are its own measurements, so its mis-defined F1/F2 factor never applies | as Will books it |
  | char | 4 (nice 10) | F4 share | around the clock, once on Ethernet and its F12null chunks are merged and verified |

- **Shares** are residues mod 60, split by each machine's expected worker-hours at launch and written into the run log.
  Reassigning means draining the machine and relaunching with new residues. Two machines never run the same residue.
- **Launch:** `bash runs/mech_run.sh MACHINE WORKERS SHARE [BLOCKS]` (the scripts are not executable in git) on each machine, in tmux session `claude` (window
  `m4prod`), plus `runs/mech_sync.sh 1200 spot char` on the workstation (window `m4sync`).

## 2. Guards in the code (no one has to watch for these)
- **Cost stop.** Each worker compares measured time with its own job's model at the first chunk per worker of every
  run and at 25%, 50% and 75% of its share of each block. Above 1.25x it writes `chunks/STOP_<machine>_<block>.json`,
  cancels that block's pending chunks and exits 5. A STOP is never removed by the monitor: removing one is Will's decision.
- **Graceful drain.** `touch chunks/DRAIN_<machine>`: in-flight chunks finish (at most one per worker), the worker
  exits 7 and the launcher stops. Delete the file and rerun the same command to resume.
- **Crash or reboot.** Chunks are written atomically, so a kill loses only in-flight work. Verified chunks are skipped
  on resume.
- **Integrity.** Every chunk is verified against the manifest and the code sha (or the kept pre-M4 F1/F2 sha) when a
  worker starts and when status runs. A chunk that fails verification is not counted and gets recomputed.

## 3. What the monitor watches
Liveness is read from processes and chunk counts, never from the last line of a log.

| check | how | healthy |
|---|---|---|
| workers alive | the launcher and worker PIDs on each machine (recorded at launch; no `pgrep -f` loops) | worker count = WORKERS |
| progress | new chunk files per machine since the last check | from the first-wave times: spot 5-12 per min at 24 workers, workstation 4-8 per min at 12 (F4null fastest, F4member slowest) |
| cost | `jobs.py --status`: s per replicate against each machine's model | ratio ≤ 1.0 typical; 1.25 is the stop line |
| stops | `chunks/STOP_*.json`, exit lines in `<machine>_m4_blocks.log` | none |
| sync | `mech/sync.log`: rsync exit codes and chunks pulled per host | exit 0 every 20 min |
| reachability | ssh with a 10 s timeout (BatchMode) to spot and char | answers |
| other users on spot | `uptime` and load only, never touching others' processes | room for our workers |
| disk | free space where chunks/ lives (the Windows host disk; `df /` understates the risk) and on each remote | > 20 GB |
| memory | `free -g` on each machine | no swapping |

**Cadence.**
- A background watch raises an event on: a STOP file appearing, an `exit=` line in any blocks log, a sync failure,
  or chunk count unchanged for 30 min on a machine that should be running.
- A check-in every 2 h runs the full table above and appends one line per machine to the run log.
- Will gets a push notification on any STOP, on any machine lost for more than 1 h, and on completion. Otherwise a short
  summary each morning when the workstation drains.

## 4. Events and responses

| event | response |
|---|---|
| STOP record (cost) | leave the block stopped on that machine; other blocks continue. Report the block, checkpoint and ratio to Will and wait for his ruling. |
| a worker dies, or exit is not 0, 5 or 7 | read the log tail, record it, and rerun the same command once if the cause is understood. A second failure: drain the machine and report. |
| progress stalls 30 min, workers alive | check load and memory; if another user's job has taken the cores, lower our workers by draining and relaunching, and report. Never touch their processes. |
| machine unreachable | wait 1 h (its in-flight chunks may still land). Then report, and once Will agrees, move its residues to the others. If it returns, it drains first, so no residue runs twice. |
| char's Wi-Fi fault recurs | not expected on Ethernet. If it does: the same as unreachable, plus a journal capture into runs/CHAR_DIAG. |
| disk below 20 GB | drain all machines and report. |
| morning (workstation) | touch DRAIN_workstation at Will's time; record its exit 7 and the overnight progress. |
| evening (workstation) | delete DRAIN_workstation, rerun its launcher, and confirm its workers are alive. |
| a machine finishes its share | if another machine is behind, propose moving residues (drain, relaunch) so the run ends on time. |
| spot time ends | DRAIN_spot by the booked end, so it stops cleanly; its residues wait for the next slot or move to char or the workstation. |

## 5. Finish
1. Final sync, then `jobs.py --verify` and `--status` on the merged chunks/: every block complete, no STOP records,
   every chunk verified.
2. Assemble the gates, then the double read and `cmp` as rehearsed (§9.F).
3. Report to Will. Commit locally; nothing is pushed without Will.

## 6. Open before launch
- Will's go on the 828 CPU-h projection (first-wave stop, `b0142cc`).
- Spot's booked hours (sets the share split and spot's drain time).
- The workstation's night window (the times for the drain and the relaunch).
- char: Ethernet, then merge and verify its F12null chunks and archive its pre-M4 F4 chunks.

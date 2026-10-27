# Overnight 2026-10-26 → 08:30: D21 queue (workstation + char; spot is in use)

Governing text: ENGINE_V2_SPEC D21 (commit 2532c3a) and DECISIONS.md 2026-10-26. Nothing is pushed. No co-author
trailers. Check-ins run every 30 min (cron, session-only), with a final summary at 08:29.

## Queue and branch logic (committed; check-ins follow it, never improvise past it)
1. **Workstation:** `runs/overnight_1026_local.sh`:
   - `d21_oracle_check.py` (PASS at 4231238);
   - `diagnostics/d21_diag.py` pass 1 (12 workers, all but C_loo_k4), then pass 2 (C_loo_k4, 6 workers; 4.8 GB per
     worker at 4×), then the reading → `gates/results/D21.diag/result.json`.
2. **char** (tmux `claude:g2rate`, `~/tmp/claude/ARSv2`): `g2_rate_row.py 4`.
   - On exit: rsync `gates/results/G2.rate.row/` back into ARSv2, commit, update RESULTS.md.
3. **When D21.diag lands:** commit it with its branch. Then:
   - **adopt_D21 = true** (INTRINSIC or ESTIMATION_VARIANCE): run `g2_lock_d21.py 12` on the workstation.
     - If it PASSES, run `g4_sched_d21.py 12` (char may take a share only if the workstation is busy). Commit each
       result.
     - If G2.lock.D21 FAILS: file it in `sealed_fail/`, attribute it (reported only), and stop the D21 path.
   - **LEAKAGE:** no gate. Diagnose the leakage source (the oracle on λ̂_LOO's grid row separates grid from
     estimation) and draft a λ̂_LOO repair as a proposal. Reported only; report to Will.
   - **NO_BRANCH / INAPPLICABLE:** stop the D21 path and report to Will.
4. **The seal is NOT done tonight.** The §7 [S] convergence clause (sealed size and 2×) has never been run for
   G1–G4: nine scripts hard-code `convergence_agrees=True` (audit at 5a0ce5d). Will decides how to close it. A
   proposal goes in `runs/CONVERGENCE_PROPOSAL.md`.
   - So no H1 rule commit and no H1 run tonight. Both follow the seal.

## Log
- 23:4x: D21 committed (2532c3a). Oracle check PASS. Diagnostic pass 1 running locally (12 workers). Rate row
  running on char (4 workers). Convergence audit committed (5a0ce5d).
- 23:42: diagnostic pass 1 writing chunks (12 workers, all alive). Estimates: pass 1 ~95 min, pass 2 (C_loo_k4, 6
  workers) ~2 h, so the reading at ~03:15. Then G2.lock.D21 (~30 min) and G4.sched.D21 (~35 min) if allowed. char's
  rate row is past its segment calibration (60/60), on its negatives. Convergence proposal at bd5da93 (§7 suite ~14 h
  local: not tonight).
- 23:48: all alive. Local d21_diag pass 1 (13 procs), A_loo_k1 24/80 chunks, 31 GB free. char rate row negatives 16/40, 20 GB free. No crashes.
- 00:18: **G2.rate.row PASS** on char (0 UNDERPOWERED, 0 GUE/GOE of 1,000; min 4,597 qualifying), committed at 49a90cc.
  **d21_diag pass 1 crashed** after its 1× families (A 80/80, k=1 calibrators 40+40). Cause: a harness bug,
  `cap_memory` set the hard RLIMIT_AS, so a worker capped at 4 GB could not take a 6 GB task. Fixed at 7da0b42 (soft
  limit only). Pass 2 (C_loo_k4, 6 workers) unaffected, PID 910492. The first launcher's shell was stopped so its
  unfiltered read step can't recompute missing families on 1 worker. k=2 families now on char (tmux claude:d21k2,
  4 workers). `runs/overnight_1026_local_b.sh` waits on 910492, then runs the k=4 calibrators on 12 workers. The
  reading runs by hand once char's k=2 chunks are rsynced back.
- 00:48: all alive. Pass 2 (PID 910492) C_loo_k4 6/40 (~30 min per 6-chunk wave, so ~03:50), 26 GB free. char k=2: poisson 40/40, gamma4 16/40, loo 0/40, 18 GB free. Follow-on waiting. No crashes.
- 01:18: all alive. Pass 2 C_loo_k4 12/40 (PID 910492), 29 GB free. char k=2: calibrators 80/80, loo 12/40. No crashes.
- 01:48: all alive. Pass 2 C_loo_k4 24/40, 28 GB free. char C_loo_k2 28/40. No crashes.
- 02:18: char's k=2 families done (exit 0) and rsynced: C_loo_k2 40, C_poisson_k2 40, C_gamma4_k2 40. Pass 2 C_loo_k4 30/40, 23 GB free; follow-on then the k=4 calibrators. char idle.
- 02:48: pass 2 C_loo_k4 39/40 (last chunk running, PID 910492), 33 GB free; follow-on waiting to run the k=4 calibrators. No crashes.
- 03:18: pass 2 done (C_loo_k4 40/40, clean log). Pass 3 (the k=4 calibrators, 12 workers) C_poisson_k4 25/40, C_gamma4_k4 0/40, 23 GB free. Reading ~03:50.
- 03:48: pass 3 alive, C_poisson_k4 40/40, C_gamma4_k4 32/40, 28 GB free. Reading ~04:05.
- 04:0x: D21.diag read **INTRINSIC** (c06ddb6), so D21 is adopted per its committed rule. Location arm structurally empty (recorded); tail shrinks with trials. G2.lock.D21 launched on 12 workers.
- 04:18: G2.lock.D21 alive (13 procs), both calibration sets done (6 x 40), validation poisson 66/80; gamma4 and loo to go (~20 min). 32 GB free. No crashes.
- 04:3x: **G2.lock.D21 FAIL** under calibration 0 (gamma(4) 31, λ̂_LOO 33/2,000 at c* 1.325); passes under calibration 1 (c* 1.369). Attribution (reported only): when exactly right, the committed design passes only 55.6% of the time; a q99.5 threshold passes ≥ 99.2%. Filed in sealed_fail/. **D21 path stopped per the plan: no G4 re-run.** Nothing further queued tonight (the §7 runs need Will's choices).
- 04:48: queue complete; nothing running on either machine (char load 0.1). Diagnostic pass logs committed for the record.
- 05:18: idle on both machines; nothing queued.
- 05:48: idle on both machines; nothing queued.
- 06:18: idle on both machines; nothing queued.
- 06:48: idle on both machines; nothing queued.
- 07:18: idle on both machines; nothing queued.
- 07:48: idle on both machines; nothing queued.
- 08:18: idle on both machines; nothing queued.
- 08:29: final check. Both machines idle; nothing unfinished; recurring check-in cron deleted. Morning summary sent.

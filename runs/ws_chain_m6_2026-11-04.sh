#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, Corrections M5/M6 (Will 2026-11-04), workstation chain for the night of 11-03/04:
#   wait for the running 0-5/60 F4member launcher (pid $1) to end ALL DONE, then
#   F4member 18-23/60 at 6 workers (with the M5 leak watch), then F12conf 0-59/60 at 6 workers (M6 resume).
# Stops at any drain (mech_run exits 7) or when the 0-5 run did not end ALL DONE.
#   nohup setsid bash runs/ws_chain_m6_2026-11-04.sh PID_0_5 OLD_LEAKWATCH_PID &
R=/home/combust/fmexplorer/ARSv2; M=$R/reread/results/H1/mech; D=$M/diag/witness_m5; PY=/home/combust/fmexplorer/bin/python3
while kill -0 "$1" 2>/dev/null; do sleep 30; done
cd $R || exit 1
tail -1 $M/workstation_m4_blocks.log | grep -q 'ALL DONE' || { echo "$(date -Is) chain: 0-5 run did not end ALL DONE; stopping" >> $M/workstation_m4_blocks.log; exit 1; }
[ -e $M/chunks/DRAIN_workstation ] && exit 7
[ -n "$2" ] && kill "$2" 2>/dev/null
$PY $D/leakwatch.py '--block F4member' $D/leakwatch_workstation_F4member.jsonl $M/chunks workstation >> $D/leakwatch_workstation.err 2>&1 &
bash runs/mech_run.sh workstation 6 18-23/60 F4member || exit $?
exec bash runs/mech_run.sh workstation 6 0-59/60 F12conf

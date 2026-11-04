#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, Corrections M5/M6 (Will 2026-11-04): spot's F4member share 6-17/60 at 6 workers in a 32 GB pq-fill scope
# (memory budget 6 x 4.5 GB + parent; 48 GB was not free after reservations). The M5 leak watch logs each worker's peak
# memory per chunk alongside. Queued via pueue (group arsv2-filler), e.g.
#   pueue add -g arsv2-filler -l arsv2:h1mech-m5-spot-f4member -w ~/tmp/claude/ARSv2 -- \
#     pq-fill --no-viz arsv2-batch arsv2-h1mech-m5 32 bash runs/remote/spot_f4member_m5.sh
cd "$HOME/tmp/claude/ARSv2" || exit 1
PY=$HOME/tmp/claude/venv_arsv2/bin/python
D=reread/results/H1/mech/diag/witness_m5
want=8f34652a6e49b9ce1bbb88de363c7854fb1fa116f0fc8f93fa089742d8d2a1d5
got=$($PY -c 'import sys; sys.path.insert(0, "."); from reread.h1.mech import jobs as J; print(J.code_sha())')
[ "$got" = "$want" ] || { echo "code sha $got is not M6 $want: refusing" >&2; exit 3; }
$PY $D/leakwatch.py '--block F4member' $D/leakwatch_spot_F4member.jsonl reread/results/H1/mech/chunks spot \
    > $D/leakwatch_spot.err 2>&1 &
bash runs/mech_run.sh spot 6 6-17/60 F4member
rc=$?
wait
exit $rc

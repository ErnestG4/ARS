#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, Correction M8 (Will 2026-11-04): spot's F4member share after the handoff of 12-17/60 to char.
#   pueue add -g arsv2-filler -l arsv2:h1mech-m8-spot-f4member -w ~/tmp/claude/ARSv2 -- \
#     pq-fill --no-viz arsv2-batch arsv2-h1mech-m8 32 bash runs/remote/spot_f4member_m8.sh 6-11/60
# 6 workers in a 32 GB pq-fill scope (M5 budget); cost check by CPU time (M7); M5 leak watch alongside.
SHARE=${1:?share}
cd "$HOME/tmp/claude/ARSv2" || exit 1
PY=$HOME/tmp/claude/venv_arsv2/bin/python
D=reread/results/H1/mech/diag/witness_m5
want=2f11bdcef1888158561d206734622ef3beddf978197e47bbb4ec7a4a516682cf
got=$($PY -c 'import sys; sys.path.insert(0, "."); from reread.h1.mech import jobs as J; print(J.code_sha())')
[ "$got" = "$want" ] || { echo "code sha $got is not M7 $want: refusing" >&2; exit 3; }
$PY $D/leakwatch.py '--block F4member' $D/leakwatch_spot_F4member.jsonl reread/results/H1/mech/chunks spot \
    >> $D/leakwatch_spot.err 2>&1 &
bash runs/mech_run.sh spot 6 "$SHARE" F4member
rc=$?
wait
exit $rc

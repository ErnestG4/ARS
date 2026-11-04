#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, Correction M8 (Will 2026-11-04): char takes F4member 12-17/60 from spot. Only the chunks missing from the
# store at the handoff remain to be done: char's store is seeded with every completed 12-17 chunk first, and the worker
# skips verified chunks. 3 workers (M5 budget: 3 x 4.5 + 1 = 14.5 of 22 GB); cost check by wall time against char's
# own first-wave per-chunk estimate; M5 leak watch alongside. Run in tmux session `claude`:
#   tmux new-window -t claude -n m8 'bash ~/tmp/claude/ARSv2/runs/remote/char_f4member_m8.sh 12-17/60 3'
SHARE=${1:?share}; W=${2:?workers}
cd "$HOME/tmp/claude/ARSv2" || exit 1
PY=$HOME/tmp/claude/venv/bin/python
D=reread/results/H1/mech/diag/witness_m5
want=2f11bdcef1888158561d206734622ef3beddf978197e47bbb4ec7a4a516682cf
got=$($PY -c 'import sys; sys.path.insert(0, "."); from reread.h1.mech import jobs as J; print(J.code_sha())')
[ "$got" = "$want" ] || { echo "code sha $got is not M7 $want: refusing" >&2; exit 3; }
$PY $D/leakwatch.py '--block F4member' $D/leakwatch_char_F4member.jsonl reread/results/H1/mech/chunks char \
    >> $D/leakwatch_char.err 2>&1 &
bash runs/mech_run.sh char "$W" "$SHARE" F4member
rc=$?
wait
exit $rc

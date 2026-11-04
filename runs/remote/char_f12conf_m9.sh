#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, Correction M9 (Will 2026-11-04): char takes F12conf 44-59/60 (351 chunks listed in m9_split/). 3 workers
# (3 x 4.5 + 1 = 14.5 of 22 GB); cost check by wall time against char's own baseline 1.785 x 0.896 = 1.60 s/rep;
# M5 leak watch on the F12.conf chunk dirs. Run in tmux session `claude`:
#   tmux new-window -t claude -n m9 'bash ~/tmp/claude/ARSv2/runs/remote/char_f12conf_m9.sh 44-59/60 3'
SHARE=${1:?share}; W=${2:?workers}
cd "$HOME/tmp/claude/ARSv2" || exit 1
PY=$HOME/tmp/claude/venv/bin/python
D=reread/results/H1/mech/diag/witness_m5
want=027543d417280e6e35085110cf6e5b8149458021b6263ae3e6eb5256a7ba7e63
got=$($PY -c 'import sys; sys.path.insert(0, "."); from reread.h1.mech import jobs as J; print(J.code_sha())')
[ "$got" = "$want" ] || { echo "code sha $got is not M9 $want: refusing" >&2; exit 3; }
$PY $D/leakwatch.py '--block F12conf' $D/leakwatch_char_F12conf.jsonl reread/results/H1/mech/chunks char F12.conf \
    >> $D/leakwatch_char.err 2>&1 &
bash runs/mech_run.sh char "$W" "$SHARE" F12conf
rc=$?
wait
exit $rc

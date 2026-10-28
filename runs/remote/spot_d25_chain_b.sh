#!/bin/bash
# ARSv2 D25 2x on spot, restarted at 36 workers (05:4x; 12 workers would take ~9 h, spot load was 13/56). Chunks resume.
cd ~/tmp/claude/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 $HOME/tmp/claude/venv_arsv2/bin/python"
step() { n=$1; shift; $PY "$@" > ../d25_$n.log 2>&1; echo "$n exit=$? $(date +%H:%M)" >> ../d25_chain.log; }
step battery_x2 g2_lock.py --d25 --x2 36
step g4_x2 g4_family.py --d25 --x2 36

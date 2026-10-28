#!/bin/bash
# ARSv2 D25 on spot (venv_arsv2): battery -> G4 stationary -> battery 2x -> G4 stationary 2x. Do not edit while running.
cd ~/tmp/claude/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 $HOME/tmp/claude/venv_arsv2/bin/python"
step() { n=$1; shift; $PY "$@" > ../d25_$n.log 2>&1; echo "$n exit=$? $(date +%H:%M)" >> ../d25_chain.log; }
step battery g2_lock.py --d25 12
step g4 g4_family.py --d25 12
step battery_x2 g2_lock.py --d25 --x2 12
step g4_x2 g4_family.py --d25 --x2 12

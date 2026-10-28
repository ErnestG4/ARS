#!/bin/bash
# 2026-10-28 04:5x follow-on. run_1028_local.sh's shell was stopped so its serial G3 x2 (~25 min per GUE chunk,
# single-threaded) no longer blocks the queue; G3 x2's python keeps running on its own. This waits for the early D22
# run (PID 1055898), then runs the rest of the committed queue. Do not edit while running.
while kill -0 1055898 2>/dev/null; do sleep 60; done
cd /home/combust/fmexplorer/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 /home/combust/fmexplorer/bin/python3"
step() { name=$1; shift; $PY "$@" > ../runs/log_1028_$name.txt 2>&1; echo "$name exit=$? $(date +%H:%M)"; }
step g4d22 g4_sched_d22.py 11
step d22x2 g2_lock_d22.py 11 --x2
step g4d22x2 g4_sched_d22.py 11 --x2
step conv convergence.py

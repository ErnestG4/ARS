#!/bin/bash
# 2026-10-28 workstation queue (D22-D24). Do not edit while running. Each step logs to runs/log_1028_<step>.txt.
cd /home/combust/fmexplorer/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 /home/combust/fmexplorer/bin/python3"
step() { name=$1; shift; $PY "$@" > ../runs/log_1028_$name.txt 2>&1; echo "$name exit=$? $(date +%H:%M)"; }
step g1x2 g1_units.py --x2
step g1bx2 g1b_origin.py --x2
step g3x2 g3_regression.py --x2
step d22 g2_lock_d22.py 12
step g4d22 g4_sched_d22.py 12
step d22x2 g2_lock_d22.py 12 --x2
step g4d22x2 g4_sched_d22.py 12 --x2
step conv convergence.py

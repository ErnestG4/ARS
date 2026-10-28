#!/bin/bash
# ARSv2 D25/D24: the six sweep-hit G0 rows at 1x with the fixed code, plus zeta-rigidity at 2x with its witness (spot,
# venv_arsv2, the same environment as their 2x runs). One process each. Do not edit while running.
cd ~/tmp/claude/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 $HOME/tmp/claude/venv_arsv2/bin/python"
$PY g0_spectral.py picket > ../g0fix1x_picket.log 2>&1 &
$PY g0_known.py fibonacci > ../g0fix1x_fibonacci.log 2>&1 &
$PY g0_known.py circle > ../g0fix1x_circle.log 2>&1 &
$PY g0_d14.py lock > ../g0fix1x_lock.log 2>&1 &
$PY g0_d14.py zeta > ../g0fix1x_zeta.log 2>&1 &
$PY g0_d14.py fibonacci > ../g0fix1x_fibrig.log 2>&1 &
$PY g0_d14.py zeta --x2 > ../g0x2_d14_zeta_witness.log 2>&1 &
wait; echo "g0 fixed 1x done $(date)" >> ../g0fix1x_done.log

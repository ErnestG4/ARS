#!/bin/bash
# ARSv2 D24: the 8 non-RMT G0 rows at 2x train length, one process each, in parallel (spot).
cd ~/tmp/claude/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 10 $HOME/tmp/claude/venv_arsv2/bin/python"
for r in poisson picket jitter; do $PY g0_spectral.py $r --x2 > ../g0x2_$r.log 2>&1 & done
for r in fibonacci circle; do $PY g0_known.py $r --x2 > ../g0x2_k_$r.log 2>&1 & done
for r in lock zeta fibonacci; do $PY g0_d14.py $r --x2 > ../g0x2_d14_$r.log 2>&1 & done
wait; echo "g0x2 all done $(date)" >> ../g0x2_done.log

#!/bin/bash
# Follow-on (2026-10-27 00:2x): after pass 1 crashed on the cap_memory bug (fixed 7da0b42). Waits for the first launcher
# (its shell was stopped at 00:2x so its final unfiltered read step, which would compute the missing families on 1 worker, never runs; this waits on pass 2's main python PID 910492), then runs the k=4 calibrators.
# The k=2 families run on char and are rsynced back; the reading is run once all chunks are present. Do not edit while running.
while kill -0 910492 2>/dev/null; do sleep 60; done
cd /home/combust/fmexplorer/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
nice -n 10 /home/combust/fmexplorer/bin/python3 diagnostics/d21_diag.py 12 --only C_poisson_k4,C_gamma4_k4 > ../runs/log_d21_pass3.txt 2>&1; echo "pass3_exit=$?"

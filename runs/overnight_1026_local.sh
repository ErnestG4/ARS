#!/bin/bash
# Overnight 2026-10-26, workstation: D21 known-answer check -> diagnostic (2 memory passes) -> reading. Do not edit while running.
cd /home/combust/fmexplorer/ARSv2/gates || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/home/combust/fmexplorer/bin/python3
nice -n 10 $PY d21_oracle_check.py > ../runs/log_d21_check.txt 2>&1; echo "check_exit=$?"
grep -q '"outcome": "PASS"' results/D21.oracle.check/result.json || { echo "CHECK NOT PASS: stop"; exit 2; }
nice -n 10 $PY diagnostics/d21_diag.py 12 --except C_loo_k4 > ../runs/log_d21_pass1.txt 2>&1; echo "pass1_exit=$?"
nice -n 10 $PY diagnostics/d21_diag.py 6 --only C_loo_k4 > ../runs/log_d21_pass2.txt 2>&1; echo "pass2_exit=$?"
nice -n 10 $PY diagnostics/d21_diag.py 1 > ../runs/log_d21_read.txt 2>&1; echo "read_exit=$?"
tail -3 ../runs/log_d21_read.txt | cut -c1-300

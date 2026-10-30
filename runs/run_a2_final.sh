#!/bin/bash
# A2 final chain (2026-10-30): verdict-only calibrations -> verify -> assemble calibrations_final.json -> H1 double read
# with A2. Workstation only. Do not edit while running.
cd /home/combust/fmexplorer/ARSv2 || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/home/combust/fmexplorer/bin/python3
C=reread/results/H1/A2_calibration
ulimit -v 14000000
nice -n 10 $PY reread/h1/a2_jobs.py --worker --machine workstation --workers 12 --jobs $C/JOBS_verdict.json --chunks $C/chunks_verdict > $C/verdict_worker.log 2>&1; echo "worker exit=$?"
[ -n "$(ls $C/chunks_verdict | grep -i stop)" ] && { echo "STOP record: halt for Will"; exit 5; }
$PY reread/h1/a2_jobs.py --verify --jobs $C/JOBS_verdict.json --chunks $C/chunks_verdict | tail -1 || exit 6
$PY reread/h1/a2_assemble.py --verdict-jobs $C/JOBS_verdict.json --verdict-chunks $C/chunks_verdict --out $C/assembled > $C/verdict_assemble.log 2>&1; echo "assemble exit=$?"
[ -f $C/assembled/calibrations_final.json ] || { echo "no calibrations_final.json"; exit 7; }
nice -n 10 $PY reread/h1/run_h1.py --workers 12 --with-a2 --a2-calibrations $C/assembled/calibrations_final.json > reread/results/H1/run_h1_a2.log 2>&1; echo "run_h1 exit=$?"
tail -20 reread/results/H1/run_h1_a2.log | cut -c1-250

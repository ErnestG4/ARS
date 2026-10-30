#!/bin/bash
# A2 calibration worker launcher. Usage: a2_worker.sh <python> <machine> <workers> <share>. Run from the ARSv2 root.
PY=$1; M=$2; W=$3; S=$4
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
exec nice -n 10 $PY reread/h1/a2_jobs.py --worker --machine $M --workers $W --share $S \
    --jobs reread/results/H1/A2_calibration/JOBS.json --chunks reread/results/H1/A2_calibration/chunks

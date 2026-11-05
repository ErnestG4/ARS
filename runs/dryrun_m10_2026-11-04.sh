#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech pre-read checklist (c) (Will 2026-11-04): the §9.F dry run, exactly as runs/run_mech_local.sh dryrun, on the
# current code (M10) into dryrun_M10/, so the sealed dry run (dryrun/, c168750) is untouched. Synthetic stand-ins only.
cd /home/combust/fmexplorer/ARSv2 || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
PY=/home/combust/fmexplorer/bin/python3; M=reread/results/H1/mech; W=6; D=$M/dryrun_M10
[ -e $D ] && { echo "$D exists"; exit 2; }
$PY reread/h1/mech/dryrun.py --out $D --n 20 --chunk 10 > $D.prepare.log 2>&1 || { cat $D.prepare.log; exit 3; }
nice -n 10 $PY reread/h1/mech/jobs.py --worker --machine workstation --workers $W --jobs $D/MECH_JOBS.json \
    --chunks $D/chunks > $D/worker.log 2>&1; echo "worker exit=$?"
$PY reread/h1/mech/jobs.py --verify --jobs $D/MECH_JOBS.json --chunks $D/chunks || exit 4
$PY reread/h1/mech/assemble.py --jobs $D/MECH_JOBS.json --chunks $D/chunks --out $D/assembled || exit 5
nice -n 10 $PY reread/h1/mech/doubleread.py --mode standin --jobs $D/MECH_JOBS.json --assembled $D/assembled \
    --out-root $D/read --standin $D --workers $W --f5 run; echo "doubleread exit=$?"

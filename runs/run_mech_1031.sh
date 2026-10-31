#!/bin/bash
# H1 mechanistic report, production replicates (H1_MECH_RULE §5 steps 2-4; RUN_2026-10-31.md). Do not edit while it runs.
# Workstation share 0-11/15 of every block (char runs 12-14/15 with runs/remote/mech_worker.sh-equivalent flags).
# Blocks in rule order; the worker resumes (verified chunks are skipped) and applies the 1.25x rule per block.
cd /home/combust/fmexplorer/ARSv2 || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
M=reread/results/H1/mech
for B in F12null F4null F12member F4member F12conf F4conf F12power F4power; do
  nice -n 10 /home/combust/fmexplorer/bin/python3 reread/h1/mech/jobs.py --worker --machine workstation --workers 12 \
      --block $B --share 0-11/15 --jobs $M/MECH_JOBS.json --chunks $M/chunks >> $M/workstation_blocks.log 2>&1
  echo "block $B exit=$?" >> $M/workstation_blocks.log
done
echo "ALL DONE" >> $M/workstation_blocks.log

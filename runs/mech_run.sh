#!/bin/bash
# H1 mechanistic report, production after Correction M4 (H1_MECH_RULE M4; runs/RUN_2026-10-31.md). Do not edit while it
# runs (bash reads it incrementally). Resumable: rerun the same command after any outage; verified chunks are skipped.
#
#   runs/mech_run.sh MACHINE WORKERS SHARE [BLOCKS]
#     MACHINE   workstation | spot | char      (sets the repo root, python and log)
#     SHARE     residues mod 60, e.g. 0-33/60  (reassign by draining, never by running two machines on one residue)
#     BLOCKS    default: F4null F12member F4member F12conf F4conf F12power F4power (F12null is complete or in hand)
#
# Graceful stop (compute needed elsewhere): touch $ROOT/reread/results/H1/mech/chunks/DRAIN_<MACHINE>. In-flight chunks
# finish (at most one per worker), the worker exits 7 and this loop stops. Remove the file and rerun to resume.
# A kill (or a reboot) loses at most the in-flight chunks: each chunk (25 replicates) is written atomically.
M_=$1; W=$2; SHARE=$3; shift 3
BLOCKS=${*:-F4null F12member F4member F12conf F4conf F12power F4power}
case "$M_" in
  workstation) ROOT=/home/combust/fmexplorer/ARSv2; PY=/home/combust/fmexplorer/bin/python3; NICE=10 ;;
  spot)        ROOT=$HOME/tmp/claude/ARSv2; PY=$HOME/tmp/claude/venv_arsv2/bin/python; NICE=19 ;;
  char)        ROOT=$HOME/tmp/claude/ARSv2; PY=$HOME/tmp/claude/venv/bin/python; NICE=10 ;;
  *) sed -n 2,13p "$0"; exit 2 ;;
esac
[ -n "$W" ] && [ -n "$SHARE" ] || { sed -n 2,13p "$0"; exit 2; }
cd "$ROOT" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
M=reread/results/H1/mech
LOG=$M/${M_}_m4_blocks.log
echo "$(date -Is) start machine=$M_ workers=$W share=$SHARE blocks=[$BLOCKS] pid=$$" >> $LOG
for B in $BLOCKS; do
  if [ -e $M/chunks/DRAIN_$M_ ]; then echo "$(date -Is) DRAIN present before block $B: stopping" >> $LOG; exit 7; fi
  nice -n $NICE $PY reread/h1/mech/jobs.py --worker --machine $M_ --workers $W --block $B --share $SHARE \
      --jobs $M/MECH_JOBS.json --chunks $M/chunks >> $LOG 2>&1
  rc=$?
  echo "$(date -Is) block $B exit=$rc" >> $LOG
  [ $rc -eq 7 ] && { echo "$(date -Is) drained: stopping" >> $LOG; exit 7; }
done
echo "$(date -Is) ALL DONE" >> $LOG

#!/bin/bash
# char, H1 mech M4 (runs/MECH_MONITOR_M4.md): own stratified first wave (timing only, fw_char/, never merged), then its
# F4 share 42-59/60 against its own per-job models. Do not edit while it runs.
cd ~/tmp/claude/ARSv2 || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
M=reread/results/H1/mech
if [ ! -s $M/firstwave/char.timing.json ]; then
  mkdir -p $M/fw_char/chunks $M/firstwave
  echo "$(date -Is) firstwave start" >> $M/firstwave_char.log
  nice -n 10 ~/tmp/claude/venv/bin/python reread/h1/mech/firstwave.py --jobs $M/MECH_JOBS.json --machine char --workers 4 \
      --chunks $M/fw_char/chunks >> $M/firstwave_char.log 2>&1
  echo "$(date -Is) firstwave exit=$?" >> $M/firstwave_char.log
  [ -s $M/fw_char/firstwave/char.timing.json ] || { echo "no timing file: stopping" >> $M/firstwave_char.log; exit 1; }
  cp $M/fw_char/firstwave/char.timing.json $M/firstwave/char.timing.json
fi
exec bash runs/mech_run.sh char 4 42-59/60 F4null F4member F4conf F4power

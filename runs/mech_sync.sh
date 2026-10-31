#!/bin/bash
# H1 mechanistic report: pull the remote machines' chunks into the workstation's chunks/ every INTERVAL seconds
# (default 1200), so a remote that disappears costs only its in-flight work, and status is current. Pull only: never
# deletes, never pushes; chunk names carry the machine, so nothing is overwritten. In-progress .tmp files are skipped.
#   runs/mech_sync.sh [INTERVAL] [HOSTS...]      default hosts: spot (char added once Will confirms it is up)
# Rerun after a workstation reboot. Do not edit while it runs.
INT=${1:-1200}; shift
HOSTS=${*:-spot}
CH=/home/combust/fmexplorer/ARSv2/reread/results/H1/mech/chunks
LOG=/home/combust/fmexplorer/ARSv2/reread/results/H1/mech/sync.log
while true; do
  for H in $HOSTS; do
    case $H in
      char) SSH="ssh -o BatchMode=yes -o ConnectTimeout=10 -i $HOME/.ssh/id_ed25519_char3080"; SRC=char@10.0.0.31 ;;
      *)    SSH="ssh -o BatchMode=yes -o ConnectTimeout=10"; SRC=$H ;;
    esac
    out=$(timeout 900 rsync -a --exclude '*.tmp' --exclude 'DRAIN_*' -e "$SSH" \
          "$SRC:tmp/claude/ARSv2/reread/results/H1/mech/chunks/" "$CH/" 2>&1); rc=$?
    n=$(find $CH -name "*__${H}.npz" | wc -l)
    echo "$(date -Is) $H rsync exit=$rc chunks_from_$H=$n ${out:0:200}" >> $LOG
  done
  sleep $INT
done

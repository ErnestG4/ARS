#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech M4: event stream for the monitor (runs/MECH_MONITOR_M4.md §3). Read-only. One stdout line per event:
# a STOP record, an exit/stop/error line in a blocks or first-wave log, a sync failure, a launcher gone, a stall
# (no new workstation chunk for 30 min while its launcher runs), char unreachable for 15 min. State lives in $S so
# a re-armed watch reports only new events.
#   bash runs/mech_watch.sh STATE_DIR
S=${1:?state dir}; mkdir -p $S
R=/home/combust/fmexplorer/ARSv2; M=$R/reread/results/H1/mech
CK="ssh -o BatchMode=yes -o ConnectTimeout=10 -i $HOME/.ssh/id_ed25519_char3080 char@10.0.0.31"
PAT='exit=|STOP|Traceback|Error|DRAIN|ALL DONE|REFUSED|drained'
newlines() {   # $1 = name, stdin = full text; print lines past the stored count
  local f=$S/$1.n; local n; n=$(cat $f 2>/dev/null || echo 0)
  local txt; txt=$(cat); local tot; tot=$(printf '%s' "$txt" | grep -c '' )
  [ "$tot" -gt "$n" ] && printf '%s\n' "$txt" | tail -n +$((n + 1)) | grep -E "$PAT" | sed "s/^/[$1] /"
  echo $tot > $f
}
i=0
while true; do
  for p in $M/chunks/STOP_*.json; do
    [ -e "$p" ] || continue; b=$(basename $p)
    [ -e $S/seen_$b ] || { echo "[STOP] $b: $(tr -d '\n' < $p | cut -c1-300)"; touch $S/seen_$b; }
  done
  cat $M/workstation_m4_blocks.log 2>/dev/null | newlines ws
  b=$(grep -c 'exit=[^0]' $M/sync.log 2>/dev/null); ob=$(cat $S/syncbad 2>/dev/null || echo 0)
  [ "$b" -gt "$ob" ] && echo "[sync] $(grep 'exit=[^0]' $M/sync.log | tail -1 | cut -c1-200)"; echo $b > $S/syncbad
  L=$(ps -eo args | grep -c '^bash runs/[m]ech_run.sh')
  if [ "$L" -eq 0 ] && [ "$(cat $S/wsL 2>/dev/null)" != 0 ]; then echo "[ws] no launcher running ($(tail -1 $M/workstation_m4_blocks.log))"; fi
  echo $L > $S/wsL
  c=$(find $M/chunks -name '*__workstation.npz' | wc -l)
  if [ "$c" != "$(cat $S/wsc 2>/dev/null)" ]; then echo $c > $S/wsc; date +%s > $S/wst
  elif [ "$L" -gt 0 ] && [ $(( $(date +%s) - $(cat $S/wst) )) -gt 1800 ] && [ ! -e $S/stall_$c ]; then
    echo "[ws] stall: no new chunk for 30 min (count $c, launcher alive)"; touch $S/stall_$c; fi
  if [ $((i % 5)) -eq 0 ]; then
    out=$(timeout 60 $CK 'M=~/tmp/claude/ARSv2/reread/results/H1/mech; echo "##fw"; cat $M/firstwave_char.log 2>/dev/null; echo "##blk"; cat $M/char_m4_blocks.log 2>/dev/null; echo "##stop"; ls $M/chunks/STOP_* 2>/dev/null; echo "##L $(ps -u char -o args | grep -c "[c]har_m4.sh\|[m]ech_run.sh")"')
    if [ $? -ne 0 ]; then
      u=$(( $(cat $S/char_down 2>/dev/null || echo 0) + 1 )); echo $u > $S/char_down
      [ $u -eq 3 ] && echo "[char] unreachable for 15 min"
    else
      [ "$(cat $S/char_down 2>/dev/null || echo 0)" -ge 3 ] && echo "[char] reachable again"; echo 0 > $S/char_down
      printf '%s\n' "$out" | sed -n '/^##fw/,/^##blk/p' | grep -v '^##' | newlines char_fw
      printf '%s\n' "$out" | sed -n '/^##blk/,/^##stop/p' | grep -v '^##' | newlines char
      for b in $(printf '%s\n' "$out" | sed -n '/^##stop/,/^##L/p' | grep STOP_); do
        n=$(basename $b); [ -e $S/seen_char_$n ] || { echo "[char STOP] $n"; touch $S/seen_char_$n; }; done
      cl=$(printf '%s\n' "$out" | sed -n 's/^##L //p')
      [ "$cl" = 0 ] && [ "$(cat $S/charL 2>/dev/null)" != 0 ] && echo "[char] no launcher running"
      echo $cl > $S/charL
    fi
    if [ -n "$WATCH_SPOT" ]; then                  # spot (added 2026-11-03): its blocks log, STOP records, launcher
      out=$(timeout 60 ssh -o BatchMode=yes -o ConnectTimeout=10 spot 'M=~/tmp/claude/ARSv2/reread/results/H1/mech; echo "##blk"; cat $M/spot_m4_blocks.log 2>/dev/null; echo "##stop"; ls $M/chunks/STOP_* 2>/dev/null; echo "##L $(ps -u combust -o args | grep -c "bash runs/[m]ech_run.sh spot")"')
      if [ $? -ne 0 ]; then
        u=$(( $(cat $S/spot_down 2>/dev/null || echo 0) + 1 )); echo $u > $S/spot_down
        [ $u -eq 3 ] && echo "[spot] unreachable for 15 min"
      else
        [ "$(cat $S/spot_down 2>/dev/null || echo 0)" -ge 3 ] && echo "[spot] reachable again"; echo 0 > $S/spot_down
        printf '%s\n' "$out" | sed -n '/^##blk/,/^##stop/p' | grep -v '^##' | newlines spot
        for b in $(printf '%s\n' "$out" | sed -n '/^##stop/,/^##L/p' | grep STOP_); do
          n=$(basename $b); [ -e $S/seen_spot_$n ] || { echo "[spot STOP] $n"; touch $S/seen_spot_$n; }; done
        sl=$(printf '%s\n' "$out" | sed -n 's/^##L //p')
        [ "$sl" = 0 ] && [ "$(cat $S/spotL 2>/dev/null)" != 0 ] && echo "[spot] no launcher running"
        echo $sl > $S/spotL
      fi
    fi
  fi
  i=$((i + 1)); sleep 60
done

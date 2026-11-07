#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18f RELAUNCH (Will 2026-11-06: "L18f relaunch approved at the measured ~0.84 core-h, stopping at more than 1.25×
# (~1.05 core-h), per-launch ratio, no code change"). fn1_l18f_run.py is run byte-identical (hash 3153e8b9 below); its
# module constant PRICE_CORE_H is set to 0.84 by this launcher before main() runs, so the committed stop rule fires at
# projected CPU > 1.25 × 0.84 = 1.05 core-h. The projection counts this launch's CPU only (main() starts its own clock).
# Output to l18f_r2/ (the stopped record in l18f/ is untouched). Samples /proc/loadavg every 60 s during the run
# (Will: note spot's load). Guards as run_fn1_l18f.sh. Queued by queue_fn1_l18f_r2_pueue.sh.
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18f_r2
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18f_r2 $1" >> $O/status.txt; }
[ -e $O/FN1_L18F_RUN.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
3153e8b9ae27c7201101b96a6c805ab38f2dd8d5fe9cc21a1a51503a663eadac  fn1_l18f_run.py
85d1312dbd717d796df9ebb7306187028f7d7efdef762d768481af67029b5f46  fn1_l18e_run.py
34604d92df809b57e05364e7145034ae3145eb5c4ec68f932d16074607b32de5  fn1_l18c_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
da09e3b6cb685222aa48e6e0ca2f181a1b250b53657aea4fd1d36f116c2b834c  l18e/FN1_L18E_RUN.json
05d47895f678fe78949fc246f11c96d5d1b1aa7aee377c6b25781be28f3f0c24  l18f/FN1_L18F_RUN.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 45 ] || { st "REFUSED MemAvailable ${MA} GB < 45"; exit 1; }
echo "$(date -Is) [CC specarith] fn1 L18f relaunch start (MemAvailable ${MA} GB)" >> ~/claude-work.log
echo "$(date -Is) start $(cat /proc/loadavg)" >> $O/load.txt
$PY -c 'import sys; import fn1_l18f_run as F; F.PRICE_CORE_H = 0.84; sys.exit(F.main(*sys.argv[1:4]))' \
    fn1h2_pins.json l18e/FN1_L18E_RUN.json $O/FN1_L18F_RUN.json > $O/run.log 2>&1 &
P=$!
while kill -0 $P 2>/dev/null; do echo "$(date -Is) $(cat /proc/loadavg)" >> $O/load.txt; sleep 60; done
wait $P; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] fn1 L18f relaunch end rc $rc" >> ~/claude-work.log
exit $rc

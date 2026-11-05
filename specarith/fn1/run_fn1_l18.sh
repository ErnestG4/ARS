#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18 confirmatory descriptive run (Will 2026-11-04; OPEN_LEADS.md L18): fresh characters D′ = 13, 17 on the nine h = 1
# sets at X*, with the D′ = 5 anchor and the cutoff-halving control. Queued by queue_fn1_l18_pueue.sh in
# specarith-scored through pq-scored. Guards (any failure: exit nonzero, no run):
#  - sha256 of fn1_l18_run.py, the pins file and safeio.py equal the committed values below, and every code file in
#    the pins file's "code" block matches (the sealed read's helpers, imported);
#  - /mnt/data mounted; MemAvailable ≥ 30 GB; the output does not exist yet.
#   bash run_fn1_l18.sh
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18 $1" >> $O/status.txt; }
[ -e $O/FN1_L18_RUN.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
e3e8b0af966d94a29a5c502f97cded5a0b5bb53ecbe5975bf3afe9fcde1966d6  fn1_l18_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
4ab297584208ea5084718c9f99e25421aaece688d526a621b3029360e033fa71  h2_read/READ1.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 30 ] || { st "REFUSED MemAvailable ${MA} GB < 30"; exit 1; }
echo "$(date -Is) [CC specarith] fn1 L18 run start (MemAvailable ${MA} GB)" >> ~/claude-work.log
$PY fn1_l18_run.py fn1h2_pins.json h2_read/READ1.json $O/FN1_L18_RUN.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] fn1 L18 run end rc $rc" >> ~/claude-work.log
exit $rc

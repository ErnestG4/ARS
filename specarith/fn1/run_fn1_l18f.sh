#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18f re-keyed D′ test (Will 2026-11-05 evening; OPEN_LEADS.md L18f): c(k) for D′ = 5, 29, 41 at X*, on the nine h = 1
# sets, D′ = 5 anchored to L18e's quarter-decade bins. Queued by queue_fn1_l18f_pueue.sh in
# specarith-scored through pq-scored. Guards (any failure: exit nonzero, no run):
#  - sha256 of fn1_l18f_run.py, fn1_l18e_run.py and fn1_l18c_run.py (imported), the pins file, safeio.py and the L18e run record equal the committed values below, and every code file in
#    the pins file's "code" block matches (the sealed read's helpers, imported);
#  - /mnt/data mounted; MemAvailable ≥ 45 GB; the output does not exist yet.
#   bash run_fn1_l18f.sh
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18f
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18f $1" >> $O/status.txt; }
[ -e $O/FN1_L18F_RUN.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
3153e8b9ae27c7201101b96a6c805ab38f2dd8d5fe9cc21a1a51503a663eadac  fn1_l18f_run.py
85d1312dbd717d796df9ebb7306187028f7d7efdef762d768481af67029b5f46  fn1_l18e_run.py
34604d92df809b57e05364e7145034ae3145eb5c4ec68f932d16074607b32de5  fn1_l18c_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
da09e3b6cb685222aa48e6e0ca2f181a1b250b53657aea4fd1d36f116c2b834c  l18e/FN1_L18E_RUN.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 45 ] || { st "REFUSED MemAvailable ${MA} GB < 45"; exit 1; }
echo "$(date -Is) [CC specarith] fn1 L18f run start (MemAvailable ${MA} GB)" >> ~/claude-work.log
$PY fn1_l18f_run.py fn1h2_pins.json l18e/FN1_L18E_RUN.json $O/FN1_L18F_RUN.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] fn1 L18f run end rc $rc" >> ~/claude-work.log
exit $rc

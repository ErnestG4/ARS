#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18c lattice-scale test (Will 2026-11-05; OPEN_LEADS.md L18c): D′ = 5 halves, R at three X prefixes, harmonics, on the nine h = 1
# sets, anchored at X* to the references and L18b's halves. Queued by queue_fn1_l18c_pueue.sh in
# specarith-scored through pq-scored. Guards (any failure: exit nonzero, no run):
#  - sha256 of fn1_l18c_run.py, the pins file, safeio.py and the L18b run record equal the committed values below, and every code file in
#    the pins file's "code" block matches (the sealed read's helpers, imported);
#  - /mnt/data mounted; MemAvailable ≥ 45 GB; the output does not exist yet.
#   bash run_fn1_l18c.sh
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18c
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18c $1" >> $O/status.txt; }
[ -e $O/FN1_L18C_RUN.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
34604d92df809b57e05364e7145034ae3145eb5c4ec68f932d16074607b32de5  fn1_l18c_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
4a14b7bb44f232de077ba4cb11168ebe7e11552455a0cdcf7254c0a683c6188c  l18b/FN1_L18B_RUN.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 45 ] || { st "REFUSED MemAvailable ${MA} GB < 45"; exit 1; }
echo "$(date -Is) [CC specarith] fn1 L18c run start (MemAvailable ${MA} GB)" >> ~/claude-work.log
$PY fn1_l18c_run.py fn1h2_pins.json l18b/FN1_L18B_RUN.json $O/FN1_L18C_RUN.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] fn1 L18c run end rc $rc" >> ~/claude-work.log
exit $rc

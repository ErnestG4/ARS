#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18e D′ discriminator (Will 2026-11-05; OPEN_LEADS.md L18e): c(k) for D′ = 5, 13, 17 at X*, on the nine h = 1
# sets, anchored to L18c's D′ = 5 bins. Queued by queue_fn1_l18e_pueue.sh in
# specarith-scored through pq-scored. Guards (any failure: exit nonzero, no run):
#  - sha256 of fn1_l18e_run.py and fn1_l18c_run.py (imported), the pins file, safeio.py and the L18c run record equal the committed values below, and every code file in
#    the pins file's "code" block matches (the sealed read's helpers, imported);
#  - /mnt/data mounted; MemAvailable ≥ 45 GB; the output does not exist yet.
#   bash run_fn1_l18e.sh
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18e
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18e $1" >> $O/status.txt; }
[ -e $O/FN1_L18E_RUN.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
85d1312dbd717d796df9ebb7306187028f7d7efdef762d768481af67029b5f46  fn1_l18e_run.py
34604d92df809b57e05364e7145034ae3145eb5c4ec68f932d16074607b32de5  fn1_l18c_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
9cb1631fdfc5c22988be8a739548e6288ef21a47afc4c2299b0e742abedaf6b6  l18c/FN1_L18C_RUN.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 45 ] || { st "REFUSED MemAvailable ${MA} GB < 45"; exit 1; }
echo "$(date -Is) [CC specarith] fn1 L18e run start (MemAvailable ${MA} GB)" >> ~/claude-work.log
$PY fn1_l18e_run.py fn1h2_pins.json l18c/FN1_L18C_RUN.json $O/FN1_L18E_RUN.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] fn1 L18e run end rc $rc" >> ~/claude-work.log
exit $rc

#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18 slowdown benchmark, UNDER LOAD (Will 2026-11-14: "run one pass now under load, recording load, and keep the
# quiet-spot pass queued"). Same unit as run_l18_bench.sh (L18e field pass for -7, pinned to one core, every thread
# pool at 1, timing and process facts only), with no quiet wait. Load is recorded at the start (load_at_start.txt:
# loadavg + the running pueue tasks) and every 30 s (load.txt). Output l18bench_load/.
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18bench_load
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 GOTO_NUM_THREADS=1
CORE=55
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18bench_load $1" >> $O/status.txt; }
[ -e $O/L18_BENCH.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
446f529be8ec025eea9205a266279ed69414571d16e3c7d6a6a75c0b3c2b7749  l18_bench.py
85d1312dbd717d796df9ebb7306187028f7d7efdef762d768481af67029b5f46  fn1_l18e_run.py
34604d92df809b57e05364e7145034ae3145eb5c4ec68f932d16074607b32de5  fn1_l18c_run.py
e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96  fn1h2_pins.json
36fdc6d35deb45e58bd6a45bf1b5f4d4e619c1f0bcdc76af8cbd79876368bbed  fn1h2_read.py
9cb1631fdfc5c22988be8a739548e6288ef21a47afc4c2299b0e742abedaf6b6  l18c/FN1_L18C_RUN.json
SUMS
$PY -I -c 'import json; [print(v + "  " + k) for k, v in json.load(open("fn1h2_pins.json"))["code"].items()]' | sha256sum -c --quiet - || { st "REFUSED code hash"; exit 1; }
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 45 ] || { st "REFUSED MemAvailable ${MA} GB < 45"; exit 1; }
{ date -Is; cat /proc/loadavg; ~/.local/bin/pueue status 2>/dev/null | grep -E "Running|Queued"; } > $O/load_at_start.txt
( while sleep 30; do echo "$(date +%s) $(cut -d' ' -f1-3 /proc/loadavg)"; done ) > $O/load.txt & LP=$!
echo "$(date -Is) [CC specarith] fn1 L18 bench (under load) start (core $CORE)" >> ~/claude-work.log
taskset -c $CORE $PY l18_bench.py fn1h2_pins.json l18c/FN1_L18C_RUN.json $O/L18_BENCH.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
kill $LP 2>/dev/null
echo "$(date -Is) [CC specarith] fn1 L18 bench (under load) end rc $rc" >> ~/claude-work.log
exit $rc

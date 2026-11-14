#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18 slowdown benchmark (Will 2026-11-14): one pinned single-thread run of L18e's field pass for -7, while the PLL
# queue is quiet. Queued by queue_l18_bench_pueue.sh (specarith-scored, pq-scored). Timing and process facts only.
# Quiet rule: start only after 3 consecutive 20 s samples with the 1-minute load < 2.0 and no pll-fabric python above
# 5% CPU; give up (REFUSED not quiet) after 3 h. Guards: hashes below and the pins "code" block; MemAvailable >= 45 GB.
# After it, a timing-only Δρ₄ re-time for the CS08 E2 cost estimate (1000 points, p <= 1e5, same pin), no values.
set -u
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18bench
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 GOTO_NUM_THREADS=1
CORE=55
cd $CODE || exit 1
mkdir -p $O
st() { echo "l18bench $1" >> $O/status.txt; }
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
ok=0
for i in $(seq 1 540); do
  l=$(cut -d' ' -f1 /proc/loadavg)
  pll=$(ps -eo pcpu,args | awk '/[p]llfab\/bin\/python/ && $1 > 5 {n++} END {print n+0}')
  if awk -v l="$l" 'BEGIN {exit !(l < 2.0)}' && [ "$pll" -eq 0 ]; then ok=$((ok + 1)); else ok=0; fi
  [ $ok -ge 3 ] && break
  sleep 20
done
[ $ok -ge 3 ] || { st "REFUSED not quiet after 3 h"; exit 3; }
{ date -Is; cat /proc/loadavg; ~/.local/bin/pueue status 2>/dev/null | grep -E "Running|Queued"; } > $O/quiet_at_start.txt
( while sleep 30; do echo "$(date +%s) $(cut -d' ' -f1-3 /proc/loadavg)"; done ) > $O/load.txt & LP=$!
echo "$(date -Is) [CC specarith] fn1 L18 bench start (core $CORE)" >> ~/claude-work.log
taskset -c $CORE $PY l18_bench.py fn1h2_pins.json l18c/FN1_L18C_RUN.json $O/L18_BENCH.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
cd ~/tmp/claude/specarith/cs08err && taskset -c $CORE $PY - > $O/delta_retime.txt 2>/dev/null <<'PYEOF'
import sys, time, resource, numpy as np
sys.path[:0] = ["../cs4", "."]
import cs4fast as F, deltalib as D
rng = np.random.default_rng(1); n = 1000
pts = [np.zeros(n), rng.uniform(0.01, 0.3, n), rng.uniform(0.4, 3, n), rng.uniform(0.4, 3, n)]
Z = F.FastZeta(1e5, 100_000)
r0 = resource.getrusage(resource.RUSAGE_SELF); t = time.time(); D.delta_rho4(Z, pts); w = time.time() - t
r1 = resource.getrusage(resource.RUSAGE_SELF)
c = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
print("delta_rho4 pmax 1e5, 1000 pts, pinned: wall %.1f ms/pt, cpu %.1f ms/pt" % (1e3 * w / n, 1e3 * c / n))
PYEOF
st "retime rc $?"
kill $LP 2>/dev/null
echo "$(date -Is) [CC specarith] fn1 L18 bench end rc $rc" >> ~/claude-work.log
exit $rc

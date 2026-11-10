#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# pvc-11 synthetic power check (reread/pvc11/power_check.py; Will 2026-11-09). SYNTHETIC ONLY: no pvc-11 data on spot.
#   pueue add -g arsv2-filler -l arsv2:pvc11-power-<mode> -w ~/tmp/claude/ARSv2 -- \
#     pq-fill --no-viz arsv2-batch arsv2-pvc11-<mode> 32 bash runs/remote/spot_pvc11_power.sh <mode> [WORKERS] [POOL]
# modes, in order: floors [W] [POOL] | calibrate | pools [W] [POOL] | evaluate; pilot = all four on 4 cells per pool.
# Results under reread/results/pvc11_power/. 2026-11-09: pinned to the 1-us resolution version (pilot fixes 422cc57).
MODE=${1:?mode}; W=${2:-24}; ONLY=${3:-}
cd "$HOME/tmp/claude/ARSv2" || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
PY=$HOME/tmp/claude/venv_arsv2/bin/python
D=reread/results/pvc11_power
mkdir -p $D/run
want=fac519d1002d0705e4933cf2421c4c906ec30fb56e3abb82364b8ebfc0e72a5a
got=$(sha256sum reread/pvc11/power_check.py | cut -d' ' -f1)
[ "$got" = "$want" ] || { echo "power_check.py sha $got is not the committed $want: refusing" >&2; exit 3; }
POOLS="W-rate W-struct-CLUSTER-1 W-struct-REGULAR-1 W-struct-CLUSTER-0.5 W-struct-REGULAR-0.5 W-real-CLUSTER-1 W-real-REGULAR-1"
[ -n "$ONLY" ] && POOLS="$ONLY"
case "$MODE" in
  pilot)     $PY reread/pvc11/power_check.py --pilot $D/pilot2 ;;
  floors)    for p in $POOLS; do $PY reread/pvc11/power_check.py --floors "$p" "$D/run/floors_$p.jsonl" "$W" || exit 4; done ;;
  calibrate) $PY reread/pvc11/power_check.py --calibrate $D/run 24 ;;
  pools)     for p in $POOLS; do $PY reread/pvc11/power_check.py --pool "$p" "$D/run/pool_$p.jsonl" "$W" || exit 4; done ;;
  evaluate)  $PY reread/pvc11/power_check.py --evaluate $D/run ;;
  *) echo "unknown mode $MODE"; exit 2 ;;
esac
rc=$?
echo "mode=$MODE exit=$rc"
exit $rc

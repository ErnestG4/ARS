#!/bin/bash
# D28 (A6) re-run of the segmented rate negatives with the lattice detector computed. Usage: a6_rerun.sh <python> <workers> <gate-script> [args]
# Moves the gate's rate-negative chunk dir(s) to chunks_superseded_A6/ (kept for the record), then re-runs the gate:
# every other chunk is reused, only the rate negatives recompute (same seeds: a corrected re-read of the same trains).
PY=$1; W=$2; S=$3; shift 3
H=$(cd "$(dirname "$0")" && pwd)
for r in "$H" "$H/../.."; do [ -d "$r/gates" ] && { cd "$r/gates"; break; }; done
[ "$(basename "$PWD")" = gates ] || { echo "a6_rerun: gates/ not found from $H"; exit 1; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
G=$($PY -c "import sys; sys.argv=['x']+sys.argv[1:]; sys.path.insert(0,'.'); import importlib; m=importlib.import_module('${S%.py}'); print(m.GATE)" "$@")
for d in results/$G/chunks/*neg_rate*; do [ -d "$d" ] || continue; mkdir -p results/$G/chunks_superseded_A6; mv "$d" results/$G/chunks_superseded_A6/; done
nice -n 10 $PY $S $W "$@"

#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# CS08 errata, S2 for E2 rerun on spot (Will 2026-11-14: "run the 15 core-h version, unamended, with the CPU watcher").
# The committed computation, unchanged: s2_power.py model (8 procs) -> cue (8 procs) -> gate, the same hashes as stage 1.
# S3-E2 is not rerun (Will: no patch). No zero is read here; a gate at separation >= 3 needs a committed stage-2 method.
# The stop rule is executed: cpu_watch.py kills this tree when its CPU passes LIMIT_CORE_H (1.5x the approved estimate).
#   run_cs08err_s2_spot.sh LIMIT_CORE_H
set -u
LIMIT=${1:?usage: run_cs08err_s2_spot.sh LIMIT_CORE_H}
CODE=~/tmp/claude/specarith/cs08err; O=$CODE/s2run
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_CACHE_DIR=$O/nb PYTHONDONTWRITEBYTECODE=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "s2run $1" >> $O/status.txt; }
[ -e $O/gate.json ] || [ -e $O/model.json ] && { st "REFUSED output exists"; exit 1; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
1c094014dbb709211e9feedc8e7473bb66c64a9202ebc65e081a477d9844338d  cpu_watch.py
5a3537906a8beb609e6bf9b8caaf35b3d21f3637e877cbd0d20ebf15b7784b55  s2_power.py
911b636425b964337e281b54d2637d9dc6db6bc0a8925a7b2241b31a3cc3829a  deltalib.py
055b129451a6cf3717501b47a4706eca5a5a5d3d3022180138aa2d74081341ea  ../cs4/cs4fast.py
9e7d96812fcc200e2ad66058ab92c05689aed0b7be851a88b3510ad663656304  ../cs4/cs4lib.py
1e07160ee5d4cdd65703d122b49ba4c2405451f4e19b9d1e23f615a199dea809  ../cs4/cs4ref.py
78076ab5eb036dfdcc06de1b2ee69aa33ff1e755f5c1e6c93a12e2c8745d00b4  ../cs4/cs4split.py
e8218f76fafdd39be0cd52772dcfd761beaad6504a0fc9c6b0778e18f9afc533  ../cs4/route_a_zeta.py
91fc109fccbe7c4ae0aac6d11dd3dbbeec085243aae22def6f9d670a5d4e5235  ../cs4/zeta_em.py
SUMS
echo "$(date -Is) [CC specarith] cs08err s2run start (limit $LIMIT core-h)" >> ~/claude-work.log
st "start limit $LIMIT core-h"
$PY cpu_watch.py $$ $LIMIT $O/status.txt $O/cpu.log 30 & WP=$!
T0=$(date +%s)
$PY s2_power.py model $O/model.json 8 > $O/model.log 2>&1; rc_m=$?
[ $rc_m -eq 0 ] && { $PY s2_power.py cue $O/model.json $O/cue.json 8 > $O/cue.log 2>&1; rc_c=$?; } || rc_c=-1
[ $rc_c -eq 0 ] && { $PY s2_power.py gate $O/model.json $O/cue.json $O/gate.json > $O/gate.log 2>&1; rc_g=$?; } || rc_g=-1
echo "wall $(( $(date +%s) - T0 )) s" > $O/timing.txt
times >> $O/timing.txt
tail -1 $O/cpu.log >> $O/timing.txt
kill $WP 2>/dev/null
st "rc model $rc_m cue $rc_c gate $rc_g"
echo "$(date -Is) [CC specarith] cs08err s2run end" >> ~/claude-work.log
[ $rc_m -eq 0 ] && [ $rc_c -eq 0 ] && [ $rc_g -eq 0 ]

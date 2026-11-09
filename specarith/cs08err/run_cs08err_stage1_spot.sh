#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# CS08 errata packet, stage 1 on spot (ERRATA_CS08_DESIGN.md + Amendment 1). Model and CUE only; no zero is read.
#   (a) S3-E2 positivity: one process per ℓ (5), then merge.
#   (b) S2 power gate: model integrals (8 procs), CUE_500 × 4000 (8 procs), gate.
# Estimates (Amendment 1): (a) ~1.2 core-h, (b) ~0.6 core-h. The stop rule (1.5x) is checked by the reader from timing.txt.
set -u
CODE=~/tmp/claude/specarith/cs08err; O=$CODE/stage1
PY=~/miniforge3/envs/ph6c/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_CACHE_DIR=$O/nb PYTHONDONTWRITEBYTECODE=1
cd $CODE || exit 1
mkdir -p $O
st() { echo "stage1 $1" >> $O/status.txt; }
[ -e $O/gate.json ] && { st "REFUSED output exists"; exit 1; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
5a3537906a8beb609e6bf9b8caaf35b3d21f3637e877cbd0d20ebf15b7784b55  s2_power.py
ecdc46be6a66748c9a3eef0e2f8bf89d3d809b498152aeb6b9dbf4f4b567cf14  s3_internal.py
911b636425b964337e281b54d2637d9dc6db6bc0a8925a7b2241b31a3cc3829a  deltalib.py
055b129451a6cf3717501b47a4706eca5a5a5d3d3022180138aa2d74081341ea  ../cs4/cs4fast.py
9e7d96812fcc200e2ad66058ab92c05689aed0b7be851a88b3510ad663656304  ../cs4/cs4lib.py
1e07160ee5d4cdd65703d122b49ba4c2405451f4e19b9d1e23f615a199dea809  ../cs4/cs4ref.py
78076ab5eb036dfdcc06de1b2ee69aa33ff1e755f5c1e6c93a12e2c8745d00b4  ../cs4/cs4split.py
e8218f76fafdd39be0cd52772dcfd761beaad6504a0fc9c6b0778e18f9afc533  ../cs4/route_a_zeta.py
91fc109fccbe7c4ae0aac6d11dd3dbbeec085243aae22def6f9d670a5d4e5235  ../cs4/zeta_em.py
SUMS
echo "$(date -Is) [CC specarith] cs08err stage1 start" >> ~/claude-work.log
T0=$(date +%s)
pids=()
for L in 8.0 12.0 16.0 20.0 30.0; do
  $PY s3_internal.py e2one $L $O/s3_e2_$L.json > $O/s3_e2_$L.log 2>&1 &
  pids+=($!)
done
$PY s2_power.py model $O/model.json 8 > $O/model.log 2>&1; rc_m=$?
$PY s2_power.py cue $O/model.json $O/cue.json 8 > $O/cue.log 2>&1; rc_c=$?
$PY s2_power.py gate $O/model.json $O/cue.json $O/gate.json > $O/gate.log 2>&1; rc_g=$?
rc_s=0; for p in "${pids[@]}"; do wait $p || rc_s=1; done
$PY s3_internal.py e2merge $O/s3_e2.json $O/s3_e2_8.0.json $O/s3_e2_12.0.json $O/s3_e2_16.0.json $O/s3_e2_20.0.json $O/s3_e2_30.0.json > $O/s3_merge.log 2>&1; rc_x=$?
echo "wall $(( $(date +%s) - T0 )) s; children cpu: $(awk '{print $14+$15+$16+$17}' /proc/$$/stat) ticks" > $O/timing.txt
times >> $O/timing.txt
st "rc model $rc_m cue $rc_c gate $rc_g s3 $rc_s merge $rc_x"
echo "$(date -Is) [CC specarith] cs08err stage1 end" >> ~/claude-work.log
[ $rc_m -eq 0 ] && [ $rc_c -eq 0 ] && [ $rc_g -eq 0 ] && [ $rc_s -eq 0 ] && [ $rc_x -eq 0 ]

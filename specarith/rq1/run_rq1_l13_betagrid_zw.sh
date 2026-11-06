#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L13 beta grid, Z[omega] (Will 2026-11-05 evening; OPEN_LEADS L13): Z[omega] slices at beta 0.5375-0.575, one pueue
# task in specarith-scored via pq-scored. Guards: sha256 of the run script, safeio and the imported rq1 modules equal
# the committed values; the L13_SLICES_ZW record equals its pin (checked again inside, with the Z[omega] manifest pin);
# mount present; MemAvailable >= 40 GB; output absent.
set -u
CODE=~/tmp/claude/specarith/rq1; O=$CODE/l13_grid_zw
PY=~/miniforge3/envs/ph6c/bin/python
cd $CODE || exit 1
mkdir -p $O
st() { echo "l13gridzw $1" >> $O/status.txt; }
[ -e $O/L13_BETAGRID_ZW.json ] && { st "REFUSED output exists"; exit 1; }
mountpoint -q /mnt/data || { st "REFUSED mount"; exit 2; }
sha256sum -c --quiet - <<SUMS || { st "REFUSED hash"; exit 1; }
3a5ac78968a5b2ac7c8d100440b1306929a515a772768b1c8f26c0f5fdbcbbe8  rq1_l13_betagrid_zw.py
122795d8a502a15c081210f06a9e7ace7aea5a1421824f335698c324892cf59f  safeio.py
8c63cd5e134b9654eaa99b75da127b38146d378ed3dce41faa28ef971967a081  rq1_l13_slices.py
6be825669c11af5bb2a53333524d1fdf798a51f025d7713d20b5c4312bd636cc  rq1_l13_slices_zw.py
98dd15825933b137bfea99b5f622c725634987d2a8a977efaece2957748366d1  rq1_zw.py
4dc300a88feef94267d069bb8e753a4d51f69fd02aab36de7671f621a1904b5b  rq1_l13.py
0e328302e974660ed3abd1316cac04aae1483cd1def13546952677bd845bc856  rq1_read.py
7764c23ef64c1f53efb1fb12bd1152d93f8956745cf623d40af93e108e7d1a0c  rq1_angles.py
913467bef76759ce1ca072ad467f27843000027c8b1360741337736681216c0b  rq1c_read_pins.sha256
5574c9eec3d5f1aa5fb50aa32f5b232fd8a2590edcbd6e5e7f21bfac8b123ce2  l13_slices_zw/L13_SLICES_ZW.json
SUMS
MA=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
[ "$MA" -ge 40 ] || { st "REFUSED MemAvailable ${MA} GB < 40"; exit 1; }
echo "$(date -Is) [CC specarith] rq1 L13 beta grid zw start (MemAvailable ${MA} GB)" >> ~/claude-work.log
READ_THREADS=8 $PY rq1_l13_betagrid_zw.py run /mnt/data/rq1/archive_1e12_zs2 /mnt/data/rq1/archive_1e12_zw l13_slices_zw/L13_SLICES_ZW.json $O/L13_BETAGRID_ZW.json > $O/run.log 2>&1; rc=$?
st "rc $rc"
echo "$(date -Is) [CC specarith] rq1 L13 beta grid zw end rc $rc" >> ~/claude-work.log
exit $rc

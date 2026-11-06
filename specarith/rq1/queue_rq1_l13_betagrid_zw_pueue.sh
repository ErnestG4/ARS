#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L13 Z[omega] beta grid: one task in specarith-scored via pq-scored at 40 GB, label specarith:rq1-l13-betagrid-zw.
# Run once.
set -euo pipefail
CODE=~/tmp/claude/specarith/rq1; O=$CODE/l13_grid_zw; PQ=~/.local/bin/pueue
mkdir -p $O
[ ! -e $O/ids.txt ] || { echo "REFUSED: already queued ($O/ids.txt)"; exit 1; }
ID=$($PQ add -p -g specarith-scored -o 10 -w $CODE -l specarith:rq1-l13-betagrid-zw -- pq-scored --no-viz descriptive-lead l13-betagrid-zw 40 bash $CODE/run_rq1_l13_betagrid_zw.sh)
echo "l13gridzw $ID" | tee $O/ids.txt
echo "$(date -Is) [CC specarith] rq1 L13 beta grid zw queued: pueue $ID (specarith-scored)" >> ~/claude-work.log

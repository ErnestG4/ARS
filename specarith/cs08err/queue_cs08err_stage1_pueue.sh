#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# CS08 errata stage 1: one task in specarith-scored via pq-scored at 16 GB, label specarith:cs08err-stage1. Run once.
set -euo pipefail
CODE=~/tmp/claude/specarith/cs08err; O=$CODE/stage1; PQ=~/.local/bin/pueue
mkdir -p $O
[ ! -e $O/ids.txt ] || { echo "REFUSED: already queued ($O/ids.txt)"; exit 1; }
$PQ parallel -g specarith-scored 1
ID=$($PQ add -p -g specarith-scored -o 10 -w $CODE -l specarith:cs08err-stage1 -- pq-scored --no-viz lead-run cs08err-stage1 16 bash $CODE/run_cs08err_stage1_spot.sh)
echo "stage1 $ID" | tee $O/ids.txt
echo "$(date -Is) [CC specarith] cs08err stage1 queued: pueue $ID (specarith-scored)" >> ~/claude-work.log

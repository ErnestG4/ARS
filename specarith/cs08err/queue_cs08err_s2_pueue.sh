#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# CS08 errata S2-E2 rerun: one task in specarith-scored via pq-scored at 16 GB, label specarith:cs08err-s2run. Run once,
# on spot, with the limit Will approves:   bash queue_cs08err_s2_pueue.sh LIMIT_CORE_H
set -euo pipefail
LIMIT=${1:?usage: queue_cs08err_s2_pueue.sh LIMIT_CORE_H}
CODE=~/tmp/claude/specarith/cs08err; O=$CODE/s2run; PQ=~/.local/bin/pueue
mkdir -p $O
[ ! -e $O/ids.txt ] || { echo "REFUSED: already queued ($O/ids.txt)"; exit 1; }
ID=$($PQ add -p -g specarith-scored -w $CODE -l specarith:cs08err-s2run -- pq-scored --no-viz lead-run cs08err-s2run 16 bash $CODE/run_cs08err_s2_spot.sh $LIMIT)
echo "s2run $ID limit $LIMIT" | tee $O/ids.txt
echo "$(date -Is) [CC specarith] cs08err s2run queued: pueue $ID (specarith-scored, limit $LIMIT core-h)" >> ~/claude-work.log

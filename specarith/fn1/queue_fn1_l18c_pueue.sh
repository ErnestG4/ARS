#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# L18c lattice-scale test: one task in specarith-scored (parallel 1) via pq-scored at 40 GB, label
# specarith:fn1-l18c. Run once.
set -euo pipefail
CODE=~/tmp/claude/specarith/fn1; O=$CODE/l18c; PQ=~/.local/bin/pueue
mkdir -p $O
[ ! -e $O/ids.txt ] || { echo "REFUSED: already queued ($O/ids.txt)"; exit 1; }
$PQ parallel -g specarith-scored 1
ID=$($PQ add -p -g specarith-scored -o 10 -w $CODE -l specarith:fn1-l18c -- pq-scored --no-viz lead-run fn1-l18c 40 bash $CODE/run_fn1_l18c.sh)
echo "l18c $ID" | tee $O/ids.txt
echo "$(date -Is) [CC specarith] fn1 L18c run queued: pueue $ID (specarith-scored)" >> ~/claude-work.log

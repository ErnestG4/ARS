#!/bin/bash
# Round 59 finalize (PATTERNS.md A9.5 step 5): run after the controls-all driver and zcells.sh have finished.
# Applies the clearing rule, writes RESULTS_R59.md, rebuilds the ledger twice (dumps must match). Commits nothing.
set -e
cd /home/combust/fmexplorer/ARSv2
PY=/home/combust/fmexplorer/bin/python3
$PY sweep/anchoring/r59_clear.py
$PY sweep/anchoring/r59_report.py
for i in 1 2; do $PY ledger/build.py > /dev/null; $PY -c "
import sqlite3; c=sqlite3.connect('ledger/ledger.db'); open('/tmp/r59_ledger_$i.sql','w').write('\n'.join(c.iterdump()))"; done
cmp /tmp/r59_ledger_1.sql /tmp/r59_ledger_2.sql && echo "ledger rebuild deterministic"
git status --short ledger sweep/anchoring

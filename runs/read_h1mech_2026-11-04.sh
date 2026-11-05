#!/bin/bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# H1 mech, the real read (Will 2026-11-04 "Go"; reread/H1_MECH_RULE.md order step 8). Runs the sealed launcher's
# `assemble` then `read` (sequential double read, read 1 then read 2, then cmp of every output file). Everything the two
# steps print goes to logs, not the terminal: no gate output or verdict is viewed before the cmp passes. This script
# prints only exit codes. Read compare.json first; a cmp failure is VOID.
cd /home/combust/fmexplorer/ARSv2 || exit 1
M=reread/results/H1/mech
[ -e $M/assembled ] || [ -e $M/read ] && { echo "assembled/ or read/ exists"; exit 2; }
L=$M/read_logs; mkdir -p $L
date -Is > $L/started.txt
runs/run_mech_local.sh assemble > $L/assemble.log 2>&1; ea=$?
echo "assemble exit=$ea"
[ $ea = 0 ] || exit 3
runs/run_mech_local.sh read > $L/read.log 2>&1
grep -o "doubleread exit=[0-9]*" $L/read.log
date -Is > $L/finished.txt

#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Queue the L18 slowdown benchmark on spot (specarith-scored via pq-scored; 24 GB; about 6 min once quiet).
ssh spot '~/.local/bin/pueue add -g specarith-scored -l specarith:l18-bench -w ~/tmp/claude/specarith/fn1 -- pq-scored --no-viz bench l18-bench 24 bash /home/combust/tmp/claude/specarith/fn1/run_l18_bench.sh'

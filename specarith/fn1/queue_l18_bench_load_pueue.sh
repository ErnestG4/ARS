#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Queue the under-load L18 benchmark on spot (specarith-scored via pq-scored, as L18f ran; 24 GB; about 6 min).
# specarith-scored is raised to 2 parallel so this runs beside the quiet-spot pass (pueue 6193), which keeps waiting.
ssh spot '~/.local/bin/pueue parallel -g specarith-scored 2 && ~/.local/bin/pueue add -g specarith-scored -l specarith:l18-bench-load -w ~/tmp/claude/specarith/fn1 -- pq-scored --no-viz bench l18-bench-load 24 bash /home/combust/tmp/claude/specarith/fn1/run_l18_bench_load.sh'

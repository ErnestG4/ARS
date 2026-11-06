# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check that the L18f run (pueue 2802) STOPPED under its committed cost rule, from the committed log files only
(results/l18f/run.log, status.txt, FN1_L18F_RUN.json.timing). Opens no c(k) values. Decides nothing.
1. status.txt ends "rc 3" (the run script's STOPPED exit code).
2. run.log's last line is "STOPPED (cost: projected P core-h > 0.69)" with P > 1.25 x 0.55 = 0.6875 (rounded 0.69).
3. Exactly one field completed (one "done" line), and its anchor flag printed True.
4. The timing file's CPU-s, extrapolated to nine fields, equals the printed projection to 0.01 core-h.
Exit 0 iff all hold.
"""
import json, os, re, sys

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "l18f")
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


st = open(os.path.join(H, "status.txt")).read().split("\n")
st = [l for l in st if l.strip()]
need(st[-1] == "l18f rc 3", "status ends rc 3 (STOPPED)")
log = [l for l in open(os.path.join(H, "run.log")).read().split("\n") if l.strip()]
m = re.fullmatch(r"STOPPED \(cost: projected ([0-9.]+) core-h > 0\.69\)", log[-1])
need(m is not None and float(m.group(1)) > 1.25 * 0.55, f"last line is the cost STOP ({log[-1]})")
done = [l for l in log if " done anchor " in l]
need(len(done) == 1 and "anchor True" in done[0], "one field completed, anchor True")
t = json.load(open(os.path.join(H, "FN1_L18F_RUN.json.timing")))
need(m is not None and abs(t["cpu_s"] * 9 / 3600 - float(m.group(1))) < 0.01, "projection = CPU x 9 fields")
print("L18f STOP RECORD", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

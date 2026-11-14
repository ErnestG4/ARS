#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""CPU stop-rule watcher (2026-11-14, after the stage-1 lapse: the old watcher read status only).

  cpu_watch.py ROOT_PID LIMIT_CORE_H STATUS_FILE LOG_FILE [INTERVAL_S]

The CPU of a process tree is counted as Σ over its live members of (utime + stime + cutime + cstime), from
/proc/<pid>/stat. A reaped child's time sits in its parent's cutime/cstime, and a live process's cutime covers only
reaped children, so nothing is counted twice. Children that ran and exited inside one interval are still counted.

Every INTERVAL_S (default 30 s) it appends "epoch core_h n_procs" to LOG_FILE. If the total exceeds LIMIT_CORE_H, it
writes "STOPPED cpu <x> core-h > limit <y>" to STATUS_FILE and kills the tree: SIGTERM, then SIGKILL after 15 s, to the
PIDs it found under ROOT_PID only. It exits 0 when ROOT_PID is gone, and 3 after a stop.
  cpu_watch.py --selftest     the red path: a busy child under a 0.0005 core-h limit must be stopped
"""
import os
import signal
import subprocess
import sys
import time

TICK = os.sysconf("SC_CLK_TCK")


def stat(pid):
    try:
        s = open("/proc/%d/stat" % pid).read()
    except OSError:
        return None
    rest = s[s.rindex(")") + 2:].split()
    # fields after the comm: state(3) ppid(4) ... utime(14) stime(15) cutime(16) cstime(17), 1-based in proc(5)
    ppid = int(rest[1])
    t = sum(int(rest[i]) for i in (11, 12, 13, 14))
    return ppid, t


def tree(root):
    kids = {}
    info = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            r = stat(int(d))
            if r:
                info[int(d)] = r
                kids.setdefault(r[0], []).append(int(d))
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        if p in info:
            out.append(p)
            todo.extend(kids.get(p, []))
    return out, sum(info[p][1] for p in out) / TICK / 3600.0


def kill_tree(pids):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for p in pids:
            try:
                os.kill(p, sig)
            except OSError:
                pass
        if sig == signal.SIGTERM:
            time.sleep(15)


def watch(root, limit, status, log, interval=30.0):
    while os.path.exists("/proc/%d" % root):
        pids, ch = tree(root)
        with open(log, "a") as fh:
            fh.write("%d %.4f %d\n" % (time.time(), ch, len(pids)))
        if ch > limit:
            with open(status, "a") as fh:
                fh.write("STOPPED cpu %.3f core-h > limit %.3f\n" % (ch, limit))
            kill_tree(sorted(pids, reverse=True))
            return 3
        time.sleep(interval)
    return 0


def selftest():
    import tempfile
    d = tempfile.mkdtemp(prefix="cpuwatch_")
    p = subprocess.Popen([sys.executable, "-c", "import subprocess,sys; subprocess.run([sys.executable,'-c','while 1: pass'])"])
    rc = watch(p.pid, 0.0005, os.path.join(d, "status"), os.path.join(d, "log"), interval=0.5)
    p.wait(timeout=30)
    stopped = open(os.path.join(d, "status")).read().startswith("STOPPED")
    print("selftest: rc %d, stopped %s, child returncode %s" % (rc, stopped, p.returncode))
    return 0 if (rc == 3 and stopped and p.returncode is not None) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    a = sys.argv[1:]
    sys.exit(watch(int(a[0]), float(a[1]), a[2], a[3], float(a[4]) if len(a) > 4 else 30.0))

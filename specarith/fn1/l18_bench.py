#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18 slowdown benchmark (Will, 2026-11-14): one pinned, single-thread run of L18e's field pass for -7.

Imports fn1_l18e_run unchanged (hash-checked by the launcher) and runs field_pass("-7", ...) once. It records only
timing and process facts, never a statistic:
- wall time;
- user and system CPU, separately;
- the peak thread count (sampled from /proc/self/status by a sampler thread, which is itself one of the threads);
- the shared maths libraries actually mapped (openblas, gomp, mkl, fftw);
- the bytes read from disk (/proc/self/io read_bytes);
- whether the D' = 5 anchor equals L18c's. This is a boolean equality check, not a value.

References: L18e -7 = 224 CPU-s, 225 s wall (results/l18e); L18f relaunch -7 = 350 CPU-s, 358 s wall (results/l18f_r2).
  l18_bench.py PINS L18C_RUN OUT
"""
import json
import os
import resource
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fn1h2_read as R  # noqa: E402
import fn1_l18e_run as E  # noqa: E402

FIELD = "-7"
LIBS = ("openblas", "gomp", "mkl", "iomp", "fftw", "blis")


def status_threads():
    for line in open("/proc/self/status"):
        if line.startswith("Threads:"):
            return int(line.split()[1])
    return -1


def io_read_bytes():
    for line in open("/proc/self/io"):
        if line.startswith("read_bytes:"):
            return int(line.split()[1])
    return -1


def mapped_libs():
    seen = set()
    for line in open("/proc/self/maps"):
        p = line.split()[-1] if line.strip() else ""
        if any(x in os.path.basename(p).lower() for x in LIBS):
            seen.add(p)
    return sorted(seen)


def main(pins_path, l18c_path, outp):
    assert not os.path.exists(outp), "output exists"
    pins = json.load(open(pins_path))
    l18c = json.load(open(l18c_path))["fields"]
    peak = [status_threads()]
    stop = threading.Event()

    def sampler():
        while not stop.wait(1.0):
            peak[0] = max(peak[0], status_threads())

    th = threading.Thread(target=sampler, daemon=True)
    th.start()
    io0 = io_read_bytes()
    r0 = resource.getrusage(resource.RUSAGE_SELF)
    t0 = time.time()
    o = E.field_pass(FIELD, pins["archives"][FIELD], l18c[FIELD]["X"][str(R.XSTAR)])
    wall = time.time() - t0
    r1 = resource.getrusage(resource.RUSAGE_SELF)
    stop.set()
    th.join()
    res = dict(
        what="L18 pinned single-thread benchmark: L18e field_pass for -7 (timing and process facts only)",
        field=FIELD, wall_s=round(wall, 1),
        user_s=round(r1.ru_utime - r0.ru_utime, 1), sys_s=round(r1.ru_stime - r0.ru_stime, 1),
        cpu_s=round((r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime), 1),
        peak_threads_incl_sampler=peak[0], read_bytes=io_read_bytes() - io0,
        maxrss_gb=round(r1.ru_maxrss / 1048576, 2), mapped_maths_libs=mapped_libs(),
        affinity=sorted(os.sched_getaffinity(0)),
        thread_env={k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                                                  "NUMEXPR_NUM_THREADS", "GOTO_NUM_THREADS")},
        anchor_equals_l18c=bool(o["D"]["5"]["anchor_l18c"]),
        reference=dict(l18e_cpu_s=224, l18e_wall_s=225.3, l18f_r2_cpu_s=350, l18f_r2_wall_s=358.2))
    with open(outp, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: res[k] for k in ("wall_s", "user_s", "sys_s", "cpu_s", "peak_threads_incl_sampler",
                                          "anchor_equals_l18c")}))
    return 0 if res["anchor_equals_l18c"] else 2


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

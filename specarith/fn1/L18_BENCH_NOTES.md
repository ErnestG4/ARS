# L18 slowdown benchmark (Will, 2026-11-14)

The unit is L18e's field pass for −7, imported unchanged and hash-guarded. It runs pinned to core 55 with every thread
pool at 1, and records timing and process facts only. References: L18e −7 took 224 CPU-s (225 s wall); the L18f
relaunch took 350 CPU-s (358 s wall). Both record user + system CPU together only.

## Pass 1: under load (pueue 6198, 2026-11-14 15:23 PST; results/l18bench_load/)
- Load: 1.42 at the start, then 21 samples at 30 s intervals with median 2.5 (1.8–3.3). The PLL board soaks and the
  viz sweeper were running (load_at_start.txt).
- **CPU 592 s = user 232.5 s + system 359.5 s.** Wall 631 s.
- Peak threads 2 (the main thread plus the sampler thread), so no hidden worker threads. The only maths library mapped
  is OpenBLAS (libopenblasp-r0.3.34), with its thread count at 1. The anchor equals L18c's.
- 3.56 GB read from disk (the archive segments; the page cache was cold for them). Peak RSS 19.9 GB.

**Reading (descriptive, after the fact).**
- The user time alone (232.5 s) is close to L18e's whole 224 CPU-s.
- The excess sits in system time: kernel work for reading and mapping about 20 GB (disk reads, page faults, memory
  allocation), not in the numerical code.
- Multithreaded maths libraries are ruled out for this unit.
- Not established: whether L18e's 224 s included a similar system share (it recorded only the sum), or which kernel
  path dominates (cold-cache I/O on the VM's disk, page faults, transparent-hugepage compaction). Telling these apart
  would need a second pass with a warm cache, or `perf`/`/proc/vmstat` deltas.

## Pass 2: quiet spot (pueue 6247, 2026-11-14 21:12 PST; results/l18bench/)
- History: 6193 and 6232 each waited the full 3 h and gave up ("not quiet"). A watcher bug queued a duplicate (6245),
  which was killed before it ran anything. 6247 started once Will cleared spot.
- Load: 19 samples, median 1.26 (0.83–1.46).
- **CPU 521.9 s = user 221.2 s + system 300.6 s.** Wall 563.8 s.
- Peak threads 2; only OpenBLAS mapped, at 1 thread; 3.54 GB read from disk; peak RSS 19.9 GB; anchor equals L18c's.

**Both passes (descriptive).**
- User time is 221 s quiet and 232.5 s under load, about L18e's whole 224 CPU-s. The numerical work has not slowed.
- System time is 300.6 s quiet and 359.5 s under load. **The excess is kernel time, and it is there on a quiet box**,
  so it is not contention.
- The candidates left are cold-cache reads of the 3.5 GB of segments (the page cache did not keep them between the
  passes 3 h apart), page faults in building about 20 GB of arrays, and transparent-hugepage compaction. These are not
  yet separated.
- A warm-cache repeat right after a pass, or `/proc/vmstat` and `perf` deltas, would separate them. L18e's user/system
  split was never recorded.
- Multithreaded maths libraries are ruled out.

**Δρ₄ re-time for CS08 E2** (same window, pinned, 1000 points, p ≤ 10⁵): **24.7 ms CPU per point** (25.0 ms wall),
against 123 ms under load ≈ 10 and 31 ms on the workstation. The 123 ms was contention.

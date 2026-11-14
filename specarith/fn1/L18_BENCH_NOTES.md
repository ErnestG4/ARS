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

## Pass 2: quiet spot (pueue 6193; queued)
It waits for 3 consecutive 20 s samples with load < 2 and no PLL python above 5% CPU, and gives up after 3 h.
specarith-scored was raised from 1 to 2 parallel on 2026-11-14 so this pass does not block the E2 S2 run.

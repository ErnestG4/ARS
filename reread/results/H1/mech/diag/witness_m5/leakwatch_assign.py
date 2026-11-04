"""Assign leak-watch chunks to workers and report per-worker peak-memory trends (see leakwatch.py).
  python leakwatch_assign.py LEAKWATCH.jsonl  ->  per worker: chunks in order with peak RSS / VmSize, and the slope."""
import sys, json, collections
import numpy as np
L = [json.loads(l) for l in open(sys.argv[1])]
segs = collections.defaultdict(list)
for r in L:
    if r['kind'] == 'seg': segs[r['pid']].append(r)
chunks = sorted((r for r in L if r['kind'] == 'chunk' and r['wall_s']), key=lambda r: r['t_end'])
t_start0 = min((s['t0'] for v in segs.values() for s in v), default=0)
last = {pid: None for pid in segs}          # end time of the worker's last assigned chunk
out, unassigned = collections.defaultdict(list), 0
for c in chunks:
    s0 = c['t_end'] - c['wall_s']
    cand = [pid for pid, v in segs.items() if any(abs(s['t1'] - c['t_end']) <= 3 for s in v)]
    def gap(pid): return abs((last[pid] if last[pid] is not None else s0) - s0)
    cand = sorted(cand, key=gap)
    if not cand or gap(cand[0]) > 5: unassigned += 1; continue
    pid = cand[0]; last[pid] = c['t_end']
    inside = [s for s in segs[pid] if s0 - 1 < s['t1'] <= c['t_end'] + 3]
    out[pid].append(dict(chunk=c['chunk'], t_end=c['t_end'], peak_rss_gb=max((s['hwm_gb'] for s in inside), default=None),
                         vmsize_max_gb=max((s['vmsize_max_gb'] for s in inside), default=None)))
print(f"chunks {len(chunks)}, assigned {sum(map(len, out.values()))}, unassigned {unassigned}")
for pid, v in sorted(out.items()):
    y = np.array([x['peak_rss_gb'] for x in v if x['peak_rss_gb'] is not None]); vs = np.array([x['vmsize_max_gb'] for x in v if x['vmsize_max_gb'] is not None])
    sl = np.polyfit(np.arange(len(y)), y, 1)[0] if len(y) > 2 else float('nan')
    sv = np.polyfit(np.arange(len(vs)), vs, 1)[0] if len(vs) > 2 else float('nan')
    print(f"pid {pid}: n={len(v)} peakRSS min/med/max {y.min():.2f}/{np.median(y):.2f}/{y.max():.2f} GB, slope {sl*1000:+.1f} MB/chunk; "
          f"VmSize max {vs.max():.2f} GB, slope {sv*1000:+.1f} MB/chunk; first5 {np.round(y[:5],2).tolist()} last5 {np.round(y[-5:],2).tolist()}")

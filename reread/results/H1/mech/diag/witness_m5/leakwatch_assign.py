"""Assign leak-watch chunks to workers and report per-worker peak-memory trends (see leakwatch.py).
  python leakwatch_assign.py LEAKWATCH.jsonl  ->  per worker: chunks in order with peak RSS / VmSize, and the slope."""
import sys, json, collections
import numpy as np
L = [json.loads(l) for l in open(sys.argv[1])]
segs = collections.defaultdict(list)
for r in L:
    if r['kind'] == 'seg': segs[r['pid']].append(r)
chunks = sorted((r for r in L if r['kind'] == 'chunk' and r['wall_s']), key=lambda r: r['t_end'])
first = {pid: min(x['t0'] for x in v) for pid, v in segs.items()}
out, unassigned, ambiguous = collections.defaultdict(list), 0, 0
for c in chunks:                             # a chunk belongs to the worker that blocked at both its start and its end
    s0, e = c['t_end'] - c['wall_s'], c['t_end']
    def d(pid, t): return min(abs(x['t1'] - t) for x in segs[pid])
    cand = [(d(pid, e) + (0 if s0 <= first[pid] + 3 else d(pid, s0)), pid) for pid in segs]
    cand = sorted(x for x in cand if x[0] <= 6)
    if not cand: unassigned += 1; continue
    ambiguous += len(cand) > 1 and cand[1][0] - cand[0][0] < 1
    pid = cand[0][1]
    inside = [x for x in segs[pid] if s0 + 0.5 < x['t1'] <= e + 3]
    out[pid].append(dict(chunk=c['chunk'], t_end=e, peak_rss_gb=max((x['hwm_gb'] for x in inside), default=None),
                         vmsize_max_gb=max((x['vmsize_max_gb'] for x in inside), default=None)))
print(f"chunks {len(chunks)}, assigned {sum(map(len, out.values()))}, unassigned {unassigned}, near-ties {ambiguous}")
for pid, v in sorted(out.items()):
    y = np.array([x['peak_rss_gb'] for x in v if x['peak_rss_gb'] is not None]); vs = np.array([x['vmsize_max_gb'] for x in v if x['vmsize_max_gb'] is not None])
    sl = np.polyfit(np.arange(len(y)), y, 1)[0] if len(y) > 2 else float('nan')
    sv = np.polyfit(np.arange(len(vs)), vs, 1)[0] if len(vs) > 2 else float('nan')
    print(f"pid {pid}: n={len(v)} peakRSS min/med/max {y.min():.2f}/{np.median(y):.2f}/{y.max():.2f} GB, slope {sl*1000:+.1f} MB/chunk; "
          f"VmSize max {vs.max():.2f} GB, slope {sv*1000:+.1f} MB/chunk; first5 {np.round(y[:5],2).tolist()} last5 {np.round(y[-5:],2).tolist()}")

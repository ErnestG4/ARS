"""Correction M5 leak watch, v2 (Will 2026-11-03): each F4member worker's peak memory per chunk, so a rise from chunk to
chunk within a worker can be flagged. Read-only on the computation.
  python leakwatch.py PATTERN OUT.jsonl CHUNKS_DIR MACHINE [DIR_PREFIX]
WSL has no /proc/PID/io, so chunk boundaries are not seen directly. Every 1 s this samples each pool worker (python
processes whose cmdline holds PATTERN, with a matched parent). At each rise in voluntary_ctxt_switches, i.e. when a
CPU-bound worker blocked (it does so when it hands back a result and waits for the next task, plus a few spurious ones),
it logs a segment {pid, t0, t1, hwm_gb (exact peak RSS over the segment), vmsize_max_gb (sampled; RLIMIT_AS bounds
VmSize)} and resets the high-water mark (/proc/PID/clear_refs '5'). It also logs every new <MACHINE> F4member chunk
{chunk, t_end (mtime), wall_s (sidecar)} (default prefix F4.member). leakwatch_assign.py matches chunks to workers by continuity: a worker's next
chunk starts where its previous one ended."""
import os, sys, time, json
from pathlib import Path
pat, out, chunks, mach = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
prefix = sys.argv[5] if len(sys.argv) > 5 else 'F4.member'   # M9: chunk-dir prefix (e.g. F12.conf)
dirs = [d for d in chunks.iterdir() if d.name.startswith(prefix)]
def procs():
    r = {}
    for p in os.listdir('/proc'):
        if not p.isdigit(): continue
        try:
            cmd = open(f'/proc/{p}/cmdline', 'rb').read().replace(b'\0', b' ').decode()
            if pat in cmd and 'leakwatch' not in cmd and open(f'/proc/{p}/comm').read().startswith('python'):
                r[int(p)] = int(open(f'/proc/{p}/stat').read().rsplit(')', 1)[1].split()[1])
        except OSError: pass
    return r
def st(pid):
    d = {}
    for l in open(f'/proc/{pid}/status'):
        k = l.split(':')[0]
        if k in ('VmHWM', 'VmSize', 'VmRSS'): d[k] = int(l.split()[1]) / 2**20
        elif k == 'voluntary_ctxt_switches': d['vcs'] = int(l.split()[1])
    return d
glob_ = lambda: {str(p) for d in dirs for p in d.glob(f'*__{mach}.npz')}
W, seen = {}, glob_()
with open(out, 'a') as f:
    idle, had, k = 0, False, 0
    while True:
        P = procs(); kids = [p for p, pp in P.items() if pp in P]; now = time.time()
        had = had or bool(kids); idle = idle + 1 if (had and not kids) else 0
        if idle > 180: break                                   # the pool was seen and has been gone for 3 min
        for pid in kids:
            try: s = st(pid)
            except OSError: continue
            w = W.get(pid)
            if w is None:
                W[pid] = dict(vcs=s['vcs'], t0=now, vmax=s['VmSize'])
                try: open(f'/proc/{pid}/clear_refs', 'w').write('5')
                except OSError: pass
                continue
            w['vmax'] = max(w['vmax'], s['VmSize'])
            if s['vcs'] > w['vcs']:
                f.write(json.dumps(dict(kind='seg', pid=pid, t0=round(w['t0'], 1), t1=round(now, 1), hwm_gb=round(s['VmHWM'], 3),
                                        vmsize_max_gb=round(w['vmax'], 3), dvcs=s['vcs'] - w['vcs'])) + '\n')
                try: open(f'/proc/{pid}/clear_refs', 'w').write('5')
                except OSError: pass
                w.update(vcs=s['vcs'], t0=now, vmax=s['VmSize'])
        k += 1
        if k % 5 == 0:
            for n in sorted(glob_() - seen):
                seen.add(n); p = Path(n)
                try: wall = json.loads(p.with_name(p.name[:-4] + '.timing.json').read_text())['wall_s']
                except (OSError, ValueError): wall = None
                f.write(json.dumps(dict(kind='chunk', chunk=str(p.relative_to(chunks)), t_end=round(p.stat().st_mtime, 1), wall_s=wall)) + '\n')
        f.flush(); time.sleep(1)

# Diagnostic only (writes nothing to the chunk store): compute the first N to-do F4member chunks of a share under the
# production 3 GB RLIMIT_AS soft cap, one chunk per process, and record per chunk: ok / MemoryError and peak VM/RSS.
import sys, json, time, resource
sys.path.insert(0, '/home/combust/fmexplorer/ARSv2')
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from reread.h1.mech import jobs as J, config as CF
M = Path('/home/combust/fmexplorer/ARSv2/reread/results/H1/mech')
share, n, W, cap = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
def peak():
    d = {}
    for l in open('/proc/self/status'):
        if l.startswith(('VmPeak', 'VmHWM')): d[l.split(':')[0]] = int(l.split()[1]) / 2**20
    return d
def one(a):
    job, r0, r1 = a
    from gates import common as C
    C.cap_memory(cap)
    t0 = time.time()
    try:
        J.chunk_arrays(job, r0, r1, 'probe', 'probe', {}); ok = 'ok'
    except MemoryError as e: ok = 'MemoryError ' + str(e)[:80]
    return dict(job=job['job_id'], r0=r0, res=ok, s=round(time.time() - t0), **peak())
if __name__ == '__main__':
    import multiprocessing as mp
    man = J.load_manifest(M / 'MECH_JOBS.json')
    done = {J.parse_name(p)[:2] for p in (M / 'chunks').glob('*/*.npz')}
    todo = [t for t in J.share_of(J.tasks(man, ['F4member']), share) if (t[0], t[1]) not in done][:n]
    with ProcessPoolExecutor(W, mp_context=mp.get_context('spawn'), max_tasks_per_child=1) as ex:
        for r in ex.map(one, [(man['jobs'][t[0]], t[1], t[2]) for t in todo]):
            print(json.dumps(r), flush=True)

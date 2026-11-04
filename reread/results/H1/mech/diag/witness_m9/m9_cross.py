"""Correction M9 cross-machine witness (Will 2026-11-04). Computes the named F12conf chunks with the production path
(jobs.compute_chunk: cap_memory(WORKER_GB), chunk_arrays, save_npz, timing sidecar) on the machine it runs on.
  python m9_cross.py OUT_CHUNKS_DIR MACHINE_LABEL ENV_JSON|own  JOB:R0 [JOB:R0 ...]
MACHINE_LABEL/ENV set the meta labels: 'own' environment = this machine's jobs.versions(). The workstation writes its
copies into the production store (they are kept). Char writes (a) with its own labels and (b) with the workstation's
labels, both into diag dirs outside its store, so (a) can be compared member by member and (b) whole-file with cmp."""
import sys, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parents[6]))   # the repo root (ARSv2)
from reread.h1.mech import jobs as J
out, label, envarg, items = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
if __name__ == '__main__':
    root = Path(J.__file__).resolve().parents[3]
    man = J.load_manifest(root / 'reread/results/H1/mech/MECH_JOBS.json')
    env = J.versions() if envarg == 'own' else json.loads(envarg)
    csha = J.code_sha()
    tasks = []
    for it in items:
        jid, r0 = it.rsplit(':', 1); r0 = int(r0); job = man['jobs'][jid]
        tasks.append((job, r0, min(job['n'], r0 + man['chunk']), label, str(out), env, csha))
    out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(tasks)) as ex:
        for meta, t in ex.map(J.compute_chunk, tasks):
            print(json.dumps(dict(job=meta['job_id'], r0=meta['r0'], machine=meta['machine'], env=meta['environment'],
                                  code_sha=meta['code_sha256'][:8], wall_s=round(t['wall_s'], 1))), flush=True)

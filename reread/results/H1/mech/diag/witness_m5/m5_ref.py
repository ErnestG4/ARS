"""Correction M5 witness, reference half (run BEFORE the WORKER_GB edit, under the M4 code tree, sha 9bae28c6...).
The 20 probed F4member chunks (diag/probe_f4member_cap3gb_2026-11-03.jsonl, in order), each computed in a fresh
spawned process under the old 3.0 GB RLIMIT_AS soft cap, written with the production writer (jobs.save_npz, jobs.chunk_path
naming, machine 'workstation', environment jobs.versions()) to diag/witness_m5/ref/. The meta is labelled with the M5
code sha (argv[1], precomputed from the edited config bytes) so that a whole-file cmp against the M5 production chunk is
the test: identical bytes <=> identical rows, aux and meta."""
import sys, json, multiprocessing as mp
sys.path.insert(0, '/home/combust/fmexplorer/ARSv2')
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from reread.h1.mech import jobs as J
D = Path('/home/combust/fmexplorer/ARSv2/reread/results/H1/mech/diag')
def one(a):
    job, r0, r1, csha, env = a
    from gates import common as C
    C.cap_memory(3.0)
    arr = J.chunk_arrays(job, r0, r1, 'workstation', csha, env)
    p = J.chunk_path(D / 'witness_m5' / 'ref', job['job_id'], r0, 'workstation')
    p.parent.mkdir(parents=True, exist_ok=True)
    J.save_npz(p, **arr)
    return str(p.relative_to(D / 'witness_m5' / 'ref'))
if __name__ == '__main__':
    m5sha = sys.argv[1]
    assert J.code_sha() == '9bae28c6be77b7d5509b30449e9b7a5f560166ff1c16afb1f9c574a54da32de2', 'not the M4 tree'
    man = J.load_manifest(D.parent / 'MECH_JOBS.json'); env = J.versions()
    probe = [json.loads(l) for l in open(D / 'probe_f4member_cap3gb_2026-11-03.jsonl')]
    args = []
    for q in probe:
        job = man['jobs'][q['job']]; args.append((job, q['r0'], min(job['n'], q['r0'] + man['chunk']), m5sha, env))
    with ProcessPoolExecutor(10, mp_context=mp.get_context('spawn'), max_tasks_per_child=1) as ex:
        for r in ex.map(one, args): print(r, flush=True)
    print(json.dumps(dict(m4_sha=J.code_sha(), m5_sha_label=m5sha, env=env, n=len(args))))

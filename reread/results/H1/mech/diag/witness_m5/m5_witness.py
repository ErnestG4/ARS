"""Correction M5 witness, production half (run AFTER the M5 commit, BEFORE the main F4member run).
Computes the same 20 chunks as m5_ref.py with the production path: jobs.compute_chunk (cap_memory(config.WORKER_GB) = 4.5,
chunk_arrays, save_npz, timing sidecar) in a fork pool like jobs.worker's, into the production store as machine
'workstation', stamped with the live code sha. Gates: live sha == the M5 sha and the hashed files are committed and
clean; the store verifies against the M5 manifest before and after; then each chunk is cmp'd against ref/. Any mismatch:
exit 1 (F4member stops)."""
import sys, json, subprocess, filecmp
sys.path.insert(0, '/home/combust/fmexplorer/ARSv2')
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from reread.h1.mech import jobs as J, config as CF
R = Path('/home/combust/fmexplorer/ARSv2'); D = R / 'reread/results/H1/mech/diag'; CH = R / 'reread/results/H1/mech/chunks'
M5 = sys.argv[1]; W = int(sys.argv[2])
if __name__ == '__main__':
    out = dict(m5_sha=M5, workers=W, worker_gb=CF.WORKER_GB)
    assert J.code_sha() == M5, f'live sha {J.code_sha()} != M5'
    dirty = subprocess.run(['git', '-C', str(R), 'status', '--porcelain', '--', *J.CODE_FILES], capture_output=True, text=True).stdout
    assert not dirty.strip(), f'uncommitted hashed files: {dirty}'
    man = J.load_manifest(R / 'reread/results/H1/mech/MECH_JOBS.json')
    man = dict(man, code_sha256=J.code_sha())
    before = J.verify(man, CH); out['verified_before'] = len(before)
    probe = [json.loads(l) for l in open(D / 'probe_f4member_cap3gb_2026-11-03.jsonl')]
    tasks = []
    for q in probe:
        job = man['jobs'][q['job']]
        assert (q['job'], q['r0']) not in before, f'already in store: {q}'
        tasks.append((job, q['r0'], min(job['n'], q['r0'] + man['chunk']), 'workstation', str(CH), J.versions(), man['code_sha256']))
    with ProcessPoolExecutor(W) as ex:
        res = list(ex.map(J.compute_chunk, tasks))
    rows = []
    for (job, r0, *_), (meta, timing) in zip(tasks, res):
        p = J.chunk_path(CH, job['job_id'], r0, 'workstation'); ref = J.chunk_path(D / 'witness_m5' / 'ref', job['job_id'], r0, 'workstation')
        same = filecmp.cmp(p, ref, shallow=False)
        rows.append(dict(job=job['job_id'], r0=r0, identical=same, wall_s=round(timing['wall_s'], 1)))
    out['chunks'] = rows; out['all_identical'] = all(r['identical'] for r in rows)
    out['cmp_tool'] = 'filecmp.cmp(shallow=False) + cmp(1) below'
    after = J.verify(man, CH); out['verified_after'] = len(after)
    print(json.dumps(out, indent=1))
    sys.exit(0 if out['all_identical'] and len(after) == len(before) + len(tasks) else 1)

"""Witnesses that must be able to fail.

1. A tiny calibration (200 Poisson replicates): a strongly planted feature fires (F1: clustering eps 0.4; F2: a
   sinusoid of depth 0.8) in >= 90% of replicates, and Poisson validation replicates mostly do not.
2. Red path: the gate assembly (assemble.assemble, on chunk files that pass verify) reports PASS when the validation
   rows come from the calibration's own distribution, and FAIL when they come from a shifted one.
"""
import json

import numpy as np
import pytest

from engine import verdict
from reread.h1.mech import assemble as AS, blocks as BK, config as CF, gen, jobs as J, stats as ST, structures as SS
from reread.h1.mech import dryrun as DR
import nmin

COUNTS = [40] * 12
F_LO = 0.2


def _rows(fn, n, w):
    return np.array([nmin.seg_binned(fn(np.random.default_rng([20261098, w, r])), F_LO)[1] for r in range(n)])


def test_tiny_calibration_planted_fires_poisson_mostly_not():
    cal = _rows(lambda g: gen.poisson_segments(COUNTS, g), 200, 1)
    m, s = ST.calibration_moments(cal)
    j = ST.f2_offset(np.median(COUNTS))
    zc = ST.zscores(cal, m, s)
    c_B = ST.threshold(ST.f1_stat(zc)[0])
    c_P = ST.threshold(ST.f2_stat(zc, j)[0])

    def rates(rows):
        z = ST.zscores(rows, m, s)
        B, npos = ST.f1_stat(z)
        P, arg = ST.f2_stat(z, j)
        return float(np.mean(ST.f1_fires(B, npos, c_B))), float(np.mean(P > c_P)), arg

    f1_0, f2_0, _ = rates(_rows(lambda g: gen.poisson_segments(COUNTS, g), 60, 2))
    assert f1_0 <= 0.1 and f2_0 <= 0.1
    f1_c, _, _ = rates(_rows(lambda g: gen.cluster_segments(COUNTS, g, 0.4), 20, 3))
    assert f1_c >= 0.9
    bins = verdict.band_bins_d16(F_LO)
    tb = ST.f2_testable(len(bins), j)
    b_p = ST.nearest_testable(bins, tb, 1.1)
    f_p = ST.bin_centres(bins)[b_p]
    _, f2_s, arg = rates(_rows(lambda g: gen.sinusoid_segments(COUNTS, g, 0.8, f_p), 20, 4))
    assert f2_s >= 0.9 and np.mean(np.abs(arg - b_p) <= 1) >= 0.9


# ------------------------------------------------------------------------------------------- red path (assembly)
@pytest.fixture(scope="module")
def standin(tmp_path_factory):
    d = tmp_path_factory.mktemp("standin_gate")
    SS.build_standin(d, first_n=200)
    return d


def _fabricate(man, chunks, shift_val):
    """Chunk files for the F12null jobs with rows drawn iid lognormal per bin (an exactly right instrument), the
    validation rows' low band optionally shifted. Meta as the worker writes it, so verify accepts them."""
    csha = J.code_sha()
    for jid, job in man["jobs"].items():
        if job["block"] != "F12null":
            continue
        g = np.random.default_rng([7, int(job["base"]), job["idx"]])
        rows = np.exp(g.normal(0.0, 0.1, (job["n"], job["n_bins"])))
        if job["cell"] == "F12.val" and shift_val:
            rows[:, :CF.LOW_BAND_BINS] *= np.exp(shift_val)
        meta = dict(job_id=jid, block=job["block"], cell=job["cell"], r0=0, r1=job["n"],
                    seed_words=[BK.seed_words(job, r) for r in range(job["n"])], structure_sha256=job["structure_sha256"],
                    code_sha256=csha, machine="test", environment=J.versions())
        J.save_npz(J.chunk_path(chunks, jid, 0, "test"), rows=rows, aux=np.zeros((job["n"], BK.N_AUX)),
                   meta=np.array(json.dumps(meta, sort_keys=True)))


@pytest.mark.parametrize("shift,want", [(0.0, "PASS"), (0.25, "FAIL")])
def test_gate_assembly_red_path(standin, tmp_path, shift, want):
    a2 = SS.load_a2(standin / "standin_structures.json", standin / "standin_jobs.json")
    man = J.build_manifest(a2, None, n=dict(cal=CF.N_CAL, val=CF.N_VAL), chunk=CF.N_VAL, tag_prefix=DR.DRY_PREFIX,
                           first_n=200, kind="test")
    _fabricate(man, tmp_path / "chunks", shift)
    r = AS.assemble(man, tmp_path / "chunks", tmp_path / "out")
    assert r["sections"]["F12null"] and not r["sections"]["F4null"]
    g = json.loads((tmp_path / "out" / "gates_F12.json").read_text())
    outs = {s: v["F1"]["outcome"] for s, v in g["strata"].items()}
    assert len(outs) == 2 and set(outs.values()) == {want}
    if want == "PASS":
        assert all(v["F2"]["outcome"] == "PASS" for v in g["strata"].values())
        assert all(v["F1"]["exceed"] <= CF.K_MAX_4000 for v in g["strata"].values())
    A = json.loads((tmp_path / "out" / "ASSEMBLED.json").read_text())
    assert A["complete"] is False                       # the other sections have no chunks: never complete

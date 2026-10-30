"""Per-unit GUE calibration for the verdict statistic only (after the verdict check): build, chunks, verify,
assembly into calibrations_final.json, and the A2 read honouring the split. Synthetic only."""
import json

import numpy as np
import pytest

import synth
from engine import verdict
from reread.h1 import a2_assemble as AS, a2_jobs as J, arms, config as CF, data


@pytest.fixture(autouse=True)
def _no_rlimit_in_pytest(monkeypatch):
    from gates import common as C
    monkeypatch.setattr(C, "cap_memory", lambda gb: None)


def _units():
    return [dict(session_id=1, unit_id=10 + i, n_qualifying=4000 + 100 * i, counts=[35] * 4, f_lo_unit=0.15,
                 cond_rates={"a": 10.0, "b": 10.0 + i, "c": 10.0 - i / 3}, conditions_refused=[]) for i in range(10)]


def _compute(man, d):
    from gates import common as C
    for jid, t, s, r0, r1 in J.tasks(man):
        J.compute_chunk((man["jobs"][jid], t, s, r0, r1, "workstation", str(d), C.environment(), "c"))


@pytest.fixture
def parent(tmp_path, monkeypatch):
    units = _units()
    man, _ = J.build(units, 4000, n_cal=12, n_val=8, chunk=4)
    _compute(man, tmp_path / "chunks")
    monkeypatch.setattr(AS, "agrees", lambda a, b, m: dict(templates={}, passed=True))
    code, _ = AS.assemble(man, tmp_path / "chunks", units, "diff_3se", tmp_path / "assembled", B=20, power_draws=5)
    assert code == 0
    return units, man, tmp_path


def _target_stratum(man):
    st = man["strata"][1]
    sub = set(man["subsets"][1])
    lab = next(l for l, d in st.items() if set(d["members"]) & sub and len(d["members"]) > 1)
    return lab, st[lab], sub


def test_build_verdict_jobs(parent):
    units, man, d = parent
    lab, st, sub = _target_stratum(man)
    v = J.build_verdict(units, man, [f"1:{lab}"], n_cal=12, chunk=4)
    members = set(st["members"])
    assert {j["unit_id"] for j in v["jobs"].values()} == members - sub
    assert set(v["reused_own"]) == {f"1:{u}" for u in members & sub}
    for j in v["jobs"].values():
        assert j["kind"] == "verdict_gue" and j["seed_base"] == 20261054 and j["f_lo"] == st["f_lo"]
        assert j["counts"] == next(u["counts"] for u in units if u["unit_id"] == j["unit_id"])
    assert v["templates"] == ["GUE"] and v["n_val"] == 0
    assert J.build_verdict(units, man, [f"1:{lab}"])["n_cal"] == 2000         # the default size
    assert {t[1:3] for t in J.tasks(v)} == {("GUE", "cal")}
    assert J.projected_cpu_h(v) == pytest.approx(len(v["jobs"]) * v["n_cal"] * 1.33 / 3600)
    with pytest.raises(ValueError):
        J.build_verdict(units, man, ["1:NOPE"])
    own = next(iter(v["reused_own"].values()))
    v2 = J.build_verdict(units, man, [f"1:{lab}"], n_cal=12, chunk=4, void_jobs={own})       # a VOID own calibration is not reused
    assert own in v2["replaced_void_own"].values() and len(v2["jobs"]) == len(v["jobs"]) + 1


def test_verdict_chunks_verify_with_their_own_seed_base(parent):
    units, man, d = parent
    lab, _, _ = _target_stratum(man)
    v = J.build_verdict(units, man, [f"1:{lab}"], n_cal=12, chunk=4)
    _compute(v, d / "chunks_verdict")
    idx = J.verify(v, d / "chunks_verdict")
    assert all(m["meta"]["seed_words"][0][0] == 20261054 for m in idx.values())
    assert len(J.verify(man, d / "chunks")) == len(J.tasks(man))            # the parent chunks still verify
    w = json.loads(json.dumps(v))
    for j in w["jobs"].values():
        j.pop("seed_base")                                                  # a manifest claiming the old seeds
    with pytest.raises(RuntimeError, match="seed_words"):
        J.verify(w, d / "chunks_verdict")


def test_assemble_verdict_writes_calibrations_final(parent):
    units, man, d = parent
    lab, st, sub = _target_stratum(man)
    v = J.build_verdict(units, man, [f"1:{lab}"], n_cal=12, chunk=4)
    code, rec = AS.assemble_verdict(v, d / "chunks_verdict", d / "assembled")
    assert code == 3                                                        # chunks not computed yet
    _compute(v, d / "chunks_verdict")
    code, rec = AS.assemble_verdict(v, d / "chunks_verdict", d / "assembled")
    assert code == 0 and rec["n_verdict_own"] == len(st["members"])
    final = json.loads((d / "assembled" / "calibrations_final.json").read_text())
    base = json.loads((d / "assembled" / "calibrations.json").read_text())
    assert set(final) == set(base)
    for k, e in final.items():
        uid = int(k.split(":")[1])
        if e["stratum"] == lab:
            assert e["verdict"] == "own" and len(e["verdict_gue"]["v"]) == len(e["bins"])
            if uid in sub:
                assert e["labels_note"] == "labels: own calibration (subset unit)"
                assert e["verdict_gue"]["source_job"] == e["source_job"]
            else:
                assert e["labels_note"] == AS.LABELS_STRATUM_VERDICT_OWN
                assert e["verdict_gue"]["source_job"].startswith("v1_u")
                assert e["templates"] == base[k]["templates"]               # labels keep the stratum calibration
            rows = np.concatenate([J.read_meta(p)[1] for p in sorted((d / "chunks_verdict" /
                                                                      e["verdict_gue"]["source_job"]).glob("*.npz"))]) \
                if uid not in sub else None
            if rows is not None:
                c = verdict.calibrate_d16(rows, [tuple(b) for b in e["bins"]], "GUE")
                assert np.allclose(c["v"], e["verdict_gue"]["v"], rtol=1e-15)
        else:
            assert e["verdict"] == "stratum" and "verdict_gue" not in e


def test_arm_a2_reads_the_verdict_under_its_own_gue_calibration():
    p = synth.presentation_table(n_rep=3, n_blank=4)
    tr, lab, _ = data.presentation_trials(synth.gue_unit(p, np.random.default_rng(3), per_pres=60), p)
    own = arms.arm_a2(tr, lab, 1, 2, n_min=10 ** 9, d30_fallback=False)["f_lo"]
    bins = verdict.band_bins_d16(own)
    entry = dict(source_job="s1_E0M0", f_lo=own, bins=[list(b) for b in bins],
                 templates={t: dict(v=[1.0] * len(bins), radius=1e9, n=10, validation=dict(passed=True))
                            for t in CF.CAL_TEMPLATES})
    fn = AS.calibrate_fn_from({"1:2": entry})
    a = arms.arm_a2(tr, lab, 1, 2, n_min=1000, d30_fallback=False, calibrate_fn=fn, f_lo_cal=own)
    vc = dict(v=[4.0] * len(bins), radius=3.0, source_job="v1_u2_fX")
    b = arms.arm_a2(tr, lab, 1, 2, n_min=1000, d30_fallback=False, calibrate_fn=fn, f_lo_cal=own, verdict_cal=vc)
    assert b["label"] == a["label"]                                         # labels: unchanged calibration
    assert b["d_GUE"] == pytest.approx(a["d_GUE"] / 4.0) and b["d_GUE_labels_calibration"] == a["d_GUE"]
    assert b["verdict_calibration"] == "own (verdict per-unit)" and b["verdict_source"] == "v1_u2_fX"
    with pytest.raises(RuntimeError, match="bins"):
        arms.arm_a2(tr, lab, 1, 2, n_min=1000, d30_fallback=False, calibrate_fn=fn, f_lo_cal=own,
                    verdict_cal=dict(v=[1.0], radius=1.0))

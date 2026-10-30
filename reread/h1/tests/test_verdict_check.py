"""A2 option (b) verdict-level equivalence check (a2_verdict_check.py), on synthetic calibrations only."""
import json

import numpy as np
import pytest

from engine import verdict
from reread.h1 import a2_assemble as AS, a2_jobs as J, a2_verdict_check as VC

BINS = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(20)]
TB = verdict.template_bins(BINS)


@pytest.fixture(autouse=True)
def _no_rlimit_in_pytest(monkeypatch):
    from gates import common as C
    monkeypatch.setattr(C, "cap_memory", lambda gb: None)


def _rows(g, n, sd=0.03):
    return {t: TB[t] * g.lognormal(0, sd, (n, len(BINS))) for t in VC.TEMPLATES}


def _setup(seed=0, n_cal=2000, n_val=1000):
    g = np.random.default_rng(seed)
    cal_rows = _rows(g, n_cal)
    val = np.log(np.concatenate([r for r in _rows(g, n_val).values()]))
    return cal_rows, val, VC.calib(cal_rows, BINS)


def test_classify_equals_verdict_decide():
    cal_rows, val, cal = _setup()
    lab, dg = VC.classify(val[::97], cal, BINS)
    for row, l, d in zip(np.exp(val[::97]), lab, dg):
        dist = verdict.distances_d16(BINS, row, cal)
        assert l == verdict.decide(dist, {t: cal[t]["radius"] for t in cal}, False)[0]
        assert d == pytest.approx(dist["GUE"], rel=1e-12)


def test_identical_calibrations_pass():
    _, val, cal = _setup()
    r = VC.check(val, cal, cal, BINS)
    assert r["passed"] and r["class_agreement"] == 1.0 and r["median_abs_dgue_diff"] == 0.0


def test_large_planted_mismatch_fails():
    _, val, cal = _setup()
    bad = VC.planted(cal, "P1", 1.0, "1:2", len(BINS))           # every bin's variance doubled
    r = VC.check(val, cal, bad, BINS)
    assert not r["passed"] and not r["B"]
    worse = {t: dict(v=cal[t]["v"], radius=cal[t]["radius"] * 0.5) for t in cal}
    assert not VC.check(val, cal, worse, BINS)["A"]


def test_d23_split_emulation():
    cal_rows, val, _ = _setup(seed=1)
    d = VC.d23(val, cal_rows, BINS, "1:2", splits=20)
    assert d["splits"] == 20 and 0.9 <= d["pass_rate"] <= 1.0
    assert VC.d23(val, cal_rows, BINS, "1:2", splits=5) == VC.d23(val, cal_rows, BINS, "1:2", splits=5)


def test_power_sweep_mechanics():
    _, val, cal = _setup(seed=2)
    p = VC.power(val, cal, cal, BINS, "1:2", grid=(0.025, 0.2, 0.4), boot=20)
    assert set(p) == {f"{P}|{m!r}" for P in ("P1", "P2") for m in (0.025, 0.2, 0.4)}
    assert p["P1|0.4"]["flip_fraction"] >= p["P1|0.025"]["flip_fraction"]
    assert p["P1|0.4"]["check_fails"] and p["P1|0.4"]["boot_detection"] >= 0.9
    a = VC.planted(cal, "P2", 0.1, "1:2", len(BINS))["GUE"]["v"] / cal["GUE"]["v"]
    assert set(np.round(a, 12)) <= {0.9, 1.1} and len(set(np.round(a, 12))) == 2
    assert np.array_equal(a, VC.planted(cal, "P2", 0.1, "1:2", len(BINS))["GUE"]["v"] / cal["GUE"]["v"])


def test_selftest_end_to_end_and_integrity_refusal(tmp_path):
    r = VC.selftest()
    assert r["ok"] and r["files"] == ["d23.json", "power.json", "result.json"] and r["n_units"] >= 2


def test_load_unit_refuses_an_assembled_calibration_that_differs_from_its_chunks(tmp_path):
    from gates import common as C
    units = [dict(session_id=1, unit_id=10 + i, n_qualifying=4000 + 100 * i, counts=[35] * 4, f_lo_unit=0.15,
                  cond_rates={"a": 10.0, "b": 10.0 + i}, conditions_refused=[]) for i in range(8)]
    man, _ = J.build(units, 4000, n_cal=20, n_val=20, chunk=10)
    for jid, t, s, r0, r1 in J.tasks(man):
        J.compute_chunk((man["jobs"][jid], t, s, r0, r1, "workstation", str(tmp_path), C.environment(), "c"))
    idx = J.verify(man, tmp_path, load_rows=True)
    cals = json.loads(json.dumps({jid: AS.job_calibrations(man, idx, jid, B=10) for jid in man["jobs"]}))
    sid, uid = 1, man["subsets"][1][0]
    VC.load_unit(man, idx, cals, sid, uid)                        # consistent: loads
    jid = next(iter(cals))
    for jid in cals:
        cals[jid]["templates"]["GUE"]["radius"] *= 1.001
    with pytest.raises(RuntimeError, match="differs from its chunks"):
        VC.load_unit(man, idx, cals, sid, uid)

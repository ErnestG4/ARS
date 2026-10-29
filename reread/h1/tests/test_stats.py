"""Partial Spearman, Fisher-z meta, bootstrap and decision: hand-computed cases, the pinned legacy functions on
synthetic arrays, and planted-correlation cases (no real data)."""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from reread.h1 import config as CF, stats as S

HERE = Path(__file__).resolve().parent


def _spearman_by_hand(a, b):
    """No ties: 1 - 6 sum d^2 / (n (n^2 - 1)) on integer ranks."""
    ra = np.argsort(np.argsort(a)) + 1
    rb = np.argsort(np.argsort(b)) + 1
    n = len(a)
    return 1 - 6 * np.sum((ra - rb) ** 2) / (n * (n * n - 1))


def test_partial_spearman_hand_case():
    x = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y = [2, 1, 4, 3, 6, 5, 8, 7, 10, 9]
    z = [10, 9, 1, 2, 8, 7, 3, 4, 6, 5]
    rxy, rxz, ryz = (_spearman_by_hand(*p) for p in ((x, y), (x, z), (y, z)))
    want = (rxy - rxz * ryz) / math.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))
    rho, p, n = S.partial_spearman(x, y, z)
    assert n == 10 and rho == pytest.approx(want, abs=1e-14)
    t = want * math.sqrt(7 / (1 - want ** 2))
    from scipy.stats import t as tdist
    assert p == pytest.approx(2 * (1 - tdist.cdf(abs(t), 7)), abs=1e-14)


def test_partial_spearman_below_ten_is_nan_and_drops_nan_rows():
    r, p, n = S.partial_spearman(range(9), range(9), range(9))
    assert math.isnan(r) and n == 9
    x = list(range(12)) + [np.nan]
    r, _, n = S.partial_spearman(x, list(range(13)), list(range(13))[::-1])
    assert n == 12


def test_meta_hand_case():
    m = S.meta_analyse([0.5, 0.3, np.nan, 0.9], [23, 43, 50, 19])     # nan and n < 20 dropped
    z = (20 * math.atanh(0.5) + 40 * math.atanh(0.3)) / 60
    assert m["n_studies"] == 2 and m["fixed_rho"] == pytest.approx(math.tanh(z), abs=1e-15)
    Q = 20 * (math.atanh(0.5) - z) ** 2 + 40 * (math.atanh(0.3) - z) ** 2
    assert m["Q"] == pytest.approx(Q, abs=1e-15)
    assert S.meta_analyse([1.0], [30])["fixed_rho"] == pytest.approx(0.999999, abs=1e-12)   # clip at +-0.999999


def test_against_the_pinned_legacy_functions():
    g = np.random.default_rng(11)
    cases = []
    for n in (10, 25, 80, 211):
        x = g.normal(size=n)
        y = 0.4 * x + g.normal(size=n)
        z = np.round(g.normal(size=n), 1)                 # ties in the control
        x[3] = np.nan
        cases.append([x.tolist(), y.tolist(), z.tolist()])
    metas = [[[0.3, 0.41, -0.05, 0.2], [80, 25, 60, 19]], [[0.12] * 12, list(range(20, 32))], [[np.nan, 0.5], [40, 40]]]
    req = json.dumps(dict(partial=cases, meta=metas))
    r = subprocess.run([sys.executable, str(HERE / "legacy_eval.py")], input=req, capture_output=True, text=True,
                       timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    leg = json.loads(r.stdout.strip().splitlines()[-1])
    assert "/legacy_run/h1_fe9176617e13/" in leg["files"]["run_h1"]
    for c, lp, lpa in zip(cases, leg["partial"], leg["partial_pa"]):
        mine = S.partial_spearman(*c)
        for a, b, d in zip(mine, lp, lpa):
            assert (math.isnan(a) and math.isnan(b)) or a == b == d
    for (rr, nn), lm in zip(metas, leg["meta"]):
        m = S.meta_analyse(rr, nn)
        for k, v in lm.items():
            assert (isinstance(v, float) and math.isnan(v) and math.isnan(m[k])) or m[k] == v, k


def test_vectorised_bootstrap_partial_equals_legacy_partial():
    g = np.random.default_rng(2)
    n = 40
    x, y, z = g.normal(size=n), g.normal(size=n), np.round(g.normal(size=n), 1)
    idx = g.integers(0, n, size=(5, n))
    v = S.partial_rows(x[idx], y[idx], z[idx])
    for i in range(5):
        assert v[i] == pytest.approx(S.partial_spearman(x[idx[i]], y[idx[i]], z[idx[i]])[0], abs=1e-12)


def _planted(rho_true, n_per=40, sessions=CF.SESSIONS, seed=0):
    g = np.random.default_rng(seed)
    rows = []
    for sid in sessions:
        rate = g.lognormal(1, 0.5, n_per)
        osi = g.uniform(0, 1, n_per)
        stat = rho_true * (osi - 0.5) + 0.2 * np.log(rate) + 0.15 * g.normal(size=n_per)
        rows.append(pd.DataFrame(dict(session_id=sid, unit_id=np.arange(n_per), osi=osi, mean_rate=rate, stat=stat)))
    return pd.concat(rows, ignore_index=True)


def test_bootstrap_ci_and_decision_on_planted_correlation():
    pos = S.read_arm(_planted(0.5), "stat", B=400)
    assert pos["decision"]["holds"] and pos["bootstrap"]["ci"][0] > 0 and pos["decision"]["n_agree"] >= 9
    null = S.read_arm(_planted(0.0, seed=1), "stat", B=400)
    assert not null["decision"]["holds"]
    again = S.read_arm(_planted(0.5), "stat", B=400)
    assert again["bootstrap"] == pos["bootstrap"]                         # seeded: bit-identical


def test_bootstrap_drops_small_sessions_like_meta():
    df = _planted(0.5, n_per=40)
    df = df[~((df["session_id"] == CF.SESSIONS[0]) & (df["unit_id"] >= 15))]   # session 0 keeps 15 units
    r = S.read_arm(df, "stat", B=200)
    assert CF.SESSIONS[0] not in r["bootstrap"]["sessions"]
    assert r["meta"]["n_studies"] == 11


def test_decide_sign_agreement_threshold_and_attribution():
    rows = [dict(session_id=i, spearman_partial=(0.2 if i < 8 else -0.1), present=True, n_units=30) for i in range(12)]
    d = S.decide(dict(fixed_rho=0.1), dict(ci=[0.01, 0.2]), rows)
    assert d["n_agree"] == 8 and not d["holds"]
    rows[8]["spearman_partial"] = 0.3
    assert S.decide(dict(fixed_rho=0.1), dict(ci=[0.01, 0.2]), rows)["holds"]
    assert not S.decide(dict(fixed_rho=0.1), dict(ci=[-0.01, 0.2]), rows)["holds"]
    assert S.attribution({"A0": True, "A0b": True, "A1": False, "A2": False})["first_failing_arm"] == "A1"
    assert S.attribution({"A0": True, "A0b": True, "A1": True, "A2": True})["first_failing_arm"] is None


def test_multi_partial_equals_first_order_for_one_control():
    g = np.random.default_rng(5)
    x, y, z = g.normal(size=50), g.normal(size=50), g.normal(size=50)
    assert S.partial_spearman_multi(x, y, z)[0] == pytest.approx(S.partial_spearman(x, y, z)[0], abs=1e-12)


def test_attribution_scale_normalisation():
    h = {"A0": True, "A0b": True, "A1": False, "A2": False}
    assert S.attribution(h, a1r_holds=True)["cause"] == "unfolding: scale normalisation"
    assert S.attribution(h, a1r_holds=False)["cause"] == "unfolding"
    assert S.attribution({"A0": True, "A0b": False, "A1": False}, a1r_holds=True)["cause"] == "data handling"

"""Input loaders on synthetic files: a tiny NWB written with pynwb, a synthetic MANIFEST and presentation CSV,
synthetic banked parquets. No real file is opened."""
import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from reread.h1 import config as CF, data as D


def _nwb(path, spikes):
    import pynwb
    f = pynwb.NWBFile(session_description="synthetic", identifier="h1-test",
                      session_start_time=datetime(2020, 1, 1, tzinfo=timezone.utc))
    for uid, sp in spikes.items():
        f.add_unit(id=uid, spike_times=sp)
    with pynwb.NWBHDF5IO(str(path), "w") as io:
        io.write(f)


def test_load_spikes_checks_sha_and_reads_by_unit_id(tmp_path):
    sp = {7: np.array([0.1, 0.5, 0.9]), 3: np.array([1.0, 2.0])}
    p = tmp_path / "s.nwb"
    _nwb(p, sp)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    got, rec = D.load_spikes(p, [3, 7], h)
    assert np.array_equal(got[3], sp[3]) and np.array_equal(got[7], sp[7]) and rec["sha256"] == h
    with pytest.raises(RuntimeError, match="sha256"):
        D.load_spikes(p, [3], "0" * 64)
    with pytest.raises(RuntimeError, match="not in the units table"):
        D.load_spikes(p, [99], h)


def test_load_presentations_verifies_the_pin(tmp_path):
    df = pd.DataFrame(dict(start_time=[1.0, 4.0, 7.0], stop_time=[3.0, 6.0, 9.0], orientation=[0.0, np.nan, 45.0],
                           temporal_frequency=[2.0, np.nan, 8.0]))
    (tmp_path / "allen" / "session_1").mkdir(parents=True)
    csv = tmp_path / "allen" / "session_1" / "drifting_gratings_presentations.csv"
    df.to_csv(csv, index=False)
    man = {"session_1": {"tables": {CF.STIM_TABLE: dict(n=3, csv="allen/session_1/drifting_gratings_presentations.csv",
                                                       csv_sha256=hashlib.sha256(csv.read_bytes()).hexdigest())}}}
    (tmp_path / "MANIFEST.json").write_text(json.dumps({"allen": man}))
    pres, rec = D.load_presentations(1, tmp_path)
    assert list(pres["condition"]) == ["ori=0|tf=2", "blank", "ori=45|tf=8"]
    trials, labels, lrec = D.presentation_trials(np.array([0.5, 1.0, 2.9, 3.0, 4.5, 8.0, 8.0]), pres)
    assert [t[0].tolist() for t in trials] == [[0.0, pytest.approx(1.9)], [0.5], [1.0]]   # [start, stop), ties counted
    assert lrec["ties_dropped"] == 1
    csv.write_text(csv.read_text() + "10,12,,0,0\n")
    with pytest.raises(RuntimeError, match="sha256"):
        D.load_presentations(1, tmp_path)


def test_load_banked_joins_like_the_legacy_crossval(tmp_path, monkeypatch):
    monkeypatch.setattr(CF, "SESSIONS", (1, 2))
    pd.DataFrame(dict(session_id=[1, 1, 2, 2], unit_id=[5, 6, 5, 9], condition=["drifting_pooled"] * 3 + ["x"],
                      ks_gue_med=[.1, .2, .3, .4])).to_parquet(tmp_path / CF.BANKED_ARS)
    pd.DataFrame(dict(session_id=[1, 1, 2], unit_id=[5, 6, 5], osi=[.5, .6, .7], mean_rate=[1., 2., 3.],
                      dsi=0.0)).to_parquet(tmp_path / CF.BANKED_FUNC)
    u, rec = D.load_banked(tmp_path)
    assert u[["session_id", "unit_id"]].values.tolist() == [[1, 5], [1, 6], [2, 5]]
    assert rec["n_units"] == 3 and len(rec[CF.BANKED_ARS]) == 64

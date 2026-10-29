"""H1 inputs, opened by path and verified (spec section 7, F17): the banked unit tables (sha256 recorded at open), the
pinned drifting-grating presentation tables (sha256 checked against inputs/stimulus/MANIFEST.json), and per-unit spike
times from the pinned NWB files (sha256 checked against the MANIFEST before any read).

Nothing here is called by the build or the tests on real data. The tests drive every function on synthetic files.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from reread.h1 import config as CF


def sha256(p, chunk=1 << 24):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def manifest(path=CF.STIMULUS_MANIFEST):
    return json.loads(Path(path).read_text())["allen"]


# --------------------------------------------------------------------------------------------- presentations
def condition_labels(pres):
    """(orientation, TF) condition per presentation; a blank (orientation or TF missing) is its own condition."""
    out = []
    for o, tf in zip(pres["orientation"].to_numpy(float), pres["temporal_frequency"].to_numpy(float)):
        out.append("blank" if (np.isnan(o) or np.isnan(tf)) else f"ori={o:g}|tf={tf:g}")
    return out


def load_presentations(session_id, stimulus_dir=CF.STIMULUS, man=None):
    """The pinned drifting-grating table of one session. Returns (DataFrame, record)."""
    man = manifest(Path(stimulus_dir) / "MANIFEST.json") if man is None else man
    ent = man[f"session_{session_id}"]["tables"][CF.STIM_TABLE]
    p = Path(stimulus_dir) / ent["csv"]
    got = sha256(p)
    if got != ent["csv_sha256"]:
        raise RuntimeError(f"{p}: sha256 {got} != pinned {ent['csv_sha256']}")
    df = pd.read_csv(p)
    if len(df) != ent["n"]:
        raise RuntimeError(f"{p}: {len(df)} rows, MANIFEST says {ent['n']}")
    if not df["start_time"].is_monotonic_increasing or np.any(df["stop_time"] <= df["start_time"]):
        raise RuntimeError(f"{p}: presentations not ordered or empty windows")
    df = df[["start_time", "stop_time", "orientation", "temporal_frequency"]].reset_index(drop=True)
    df["condition"] = condition_labels(df)
    return df, dict(path=str(p), sha256=got, n=len(df))


# ----------------------------------------------------------------------------------------------------- spikes
def load_spikes(nwb_path, unit_ids, pinned_sha256):
    """Spike times of the given NWB unit ids, read the way phase24/loader.py reads them
    (np.asarray(units['spike_times'][row], float64)). The file's sha256 is checked first."""
    import pynwb
    got = sha256(nwb_path)
    if got != pinned_sha256:
        raise RuntimeError(f"{nwb_path}: sha256 {got} != pinned {pinned_sha256}")
    out = {}
    with pynwb.NWBHDF5IO(str(nwb_path), "r", load_namespaces=True) as io:
        units = io.read().units
        row = {int(u): i for i, u in enumerate(units.id[:])}
        for u in unit_ids:
            if int(u) not in row:
                raise RuntimeError(f"{nwb_path}: unit {u} not in the units table")
            out[int(u)] = np.asarray(units["spike_times"][row[int(u)]], dtype=np.float64)
    return out, dict(path=str(nwb_path), sha256=got)


def presentation_trials(spikes, pres):
    """Per-presentation event arrays relative to the presentation start, window [start, stop) (the legacy mask),
    after the declared tie policy (exact duplicate spike times collapsed to one, counted; spec section 1).
    Returns (trials [(events, duration)], labels, record)."""
    from negatives import dedup                       # gates/negatives.py (one implementation)
    sp = np.sort(np.asarray(spikes, np.float64))
    u = dedup(sp)
    trials = []
    for s0, s1 in zip(pres["start_time"].to_numpy(float), pres["stop_time"].to_numpy(float)):
        ev = u[(u >= s0) & (u < s1)] - s0
        trials.append((ev, float(s1 - s0)))
    return trials, list(pres["condition"]), dict(n_spikes=int(sp.size), ties_dropped=int(sp.size - u.size),
                                                  n_in_windows=int(sum(t[0].size for t in trials)))


# ------------------------------------------------------------------------------------------------ banked tables
def load_banked(banked_dir=CF.BANKED_DIR):
    """The legacy per-session H1 unit set with its banked OSI and mean rate (no re-selection): the ARS rows of
    condition drifting_pooled inner-joined to the functional rows on (session_id, unit_id), as run_per_session_h1
    joins them within a session. Returns (units DataFrame, record of sha256)."""
    d = Path(banked_dir)
    rec = {n: sha256(d / n) for n in (CF.BANKED_ARS, CF.BANKED_FUNC)}
    ars = pd.read_parquet(d / CF.BANKED_ARS)
    func = pd.read_parquet(d / CF.BANKED_FUNC)
    ars = ars[ars["condition"] == CF.LEGACY_CONDITION]
    if ars.duplicated(["session_id", "unit_id"]).any() or func.duplicated(["session_id", "unit_id"]).any():
        raise RuntimeError("banked tables carry duplicate (session_id, unit_id) rows")
    j = ars[["session_id", "unit_id", "ks_gue_med"]].merge(
        func[["session_id", "unit_id", "osi", "mean_rate"]], on=["session_id", "unit_id"], how="inner")
    sess = sorted(j["session_id"].unique().tolist())
    if sorted(sess) != sorted(CF.SESSIONS):
        raise RuntimeError(f"banked sessions {sess} != the rule's 12")
    rec.update(n_units=len(j), n_ars_rows=len(ars), n_func_rows=len(func))
    return j.sort_values(["session_id", "unit_id"]).reset_index(drop=True), rec


def load_sessions_csv(path=CF.SESSIONS_CSV):
    df = pd.read_csv(path)
    ids = tuple(int(x) for x in df["ecephys_session_id"])
    if ids != CF.SESSIONS:
        raise RuntimeError(f"{path}: sessions {ids} != config {CF.SESSIONS}")
    return df, dict(path=str(path), sha256=sha256(path))

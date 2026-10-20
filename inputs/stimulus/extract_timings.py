"""Stimulus timing tables for G2.schedule (brief A5: timings only, never spikes). Committed before it runs.

Allen: for every session NWB in allen_cache, the file's sha256 is computed (bytes only) and only the
/intervals/*_presentations groups are read with h5py: start_time, stop_time, stimulus_name, stimulus_block,
orientation, temporal_frequency, spatial_frequency, contrast, phase. The code opens only f["intervals"] (there is no
access guard object; /units, /processing and /acquisition are simply never opened). One CSV per session + MANIFEST.json.
pvc-11: the dataset has no timing table (trial-aligned spike structs only). The protocol documents and stimulus
files that carry the timing are pinned by sha256; the protocol constants they state are recorded verbatim.
"""
import csv
import hashlib
import json
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
ALLEN = Path("/home/combust/fmexplorer/allen_cache")
PVC = Path("/home/combust/fmexplorer/criticality_tool/data/pvc-11/data_and_scripts")
COLS = ("start_time", "stop_time", "stimulus_name", "stimulus_block", "orientation", "temporal_frequency",
        "spatial_frequency", "contrast", "phase")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def col(g, name, n):
    if name not in g:
        return [""] * n
    v = g[name][()]
    if v.dtype.kind in "SO":
        return [x.decode() if isinstance(x, bytes) else str(x) for x in v]
    return [repr(float(x)) for x in v]


def main():
    man = {"allen": {}, "pvc11": {}}
    for nwb in sorted(ALLEN.glob("session_*/session_*.nwb")):
        sid = nwb.stem
        rec = dict(nwb=str(nwb), nwb_sha256=sha(nwb), tables={})
        with h5py.File(nwb, "r") as f:
            iv = f["intervals"]
            for tname in sorted(iv.keys()):
                if not tname.endswith("_presentations"):
                    continue
                g = iv[tname]
                n = g["start_time"].shape[0]
                rows = list(zip(*[col(g, c, n) for c in COLS]))
                out = HERE / "allen" / sid / f"{tname}.csv"
                out.parent.mkdir(parents=True, exist_ok=True)
                with open(out, "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(COLS)
                    w.writerows(rows)
                rec["tables"][tname] = dict(n=n, csv=str(out.relative_to(HERE)), csv_sha256=sha(out))
        man["allen"][sid] = rec
        print(sid, {k: v["n"] for k, v in rec["tables"].items()}, flush=True)
    for rel in ("spikes_gratings/readme.txt", "stimuli_movies/readme.txt", "stimuli_movies/theta_gratings_movie.mat",
                "stimuli_gratings/readme.txt", "script_mean_firing_rates_gratings.m", "script_mean_firing_rates_movies.m"):
        man["pvc11"][rel] = sha(PVC / rel)
    man["pvc11_protocol_stated"] = {
        "grating_presentation_s": "1.28 ('each gratings was shown for 1.28s, take the last 1s', script_mean_firing_rates_gratings.m)",
        "grating_directions": "12 (0..330 deg step 30; stimuli_gratings file names, legacy loader constant)",
        "gratings_movie": "100 gratings x 300 ms, two blanks (theta_gratings_movie.mat readme)",
        "inter_trial_blank_s": "UNVERIFIED: not stated in any local pvc-11 file",
    }
    (HERE / "MANIFEST.json").write_text(json.dumps(man, indent=1) + "\n")


if __name__ == "__main__":
    main()

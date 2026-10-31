"""Correction M4 (reread/H1_MECH_RULE.md, Will 2026-10-31): the gap model of a session's drifting-grating epoch.

Timing only: every number here comes from the session's stimulus CSVs (sha256-checked against
inputs/stimulus/MANIFEST.json). No spike is read in this module.

The epoch [t0, t1] (the sealed schedule's first start and last stop) minus its presentations is partitioned into:
  dg_isi   the ~1 s inter-presentation gaps INSIDE one drifting-grating stimulus block: one constant rate per DG block
           (Will M4 (b)), pooled over that block's gaps
  movie    one repeat of a natural movie (natural_movie_one: 900 frames, natural_movie_three: 3,600 frames per repeat):
           leave-one-repeat-out PSTH over the other repeats of the same movie inside the epoch (Will M4 (c), (d));
           NM1 has one block in the epoch (10 repeats), NM3 two (5 + 5), so NM3's pool spans both blocks
  const    every other maximal interval between DG blocks (the spontaneous pieces and any sliver between stimuli):
           its own constant rate (Will M4)
Nothing outside [t0, t1] is used (M4 (d): no spike outside the epoch is read).
"""
import csv
import hashlib
from functools import lru_cache
from pathlib import Path

import numpy as np

from reread.h1 import config as H1

MOVIES = {"natural_movie_one": 900, "natural_movie_three": 3600}     # frames per repeat (Allen Brain Observatory)


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _rows(sid, name, stimulus_dir):
    man = __import__("json").loads((Path(stimulus_dir) / "MANIFEST.json").read_text())["allen"][f"session_{sid}"]
    ent = man["tables"][f"{name}_presentations"]
    p = Path(stimulus_dir) / ent["csv"]
    if _sha(p) != ent["csv_sha256"]:
        raise RuntimeError(f"{p}: sha256 differs from inputs/stimulus/MANIFEST.json")
    rows = list(csv.DictReader(open(p)))
    if len(rows) != int(ent["n"]):
        raise RuntimeError(f"{p}: {len(rows)} rows, the MANIFEST says {ent['n']}")
    return rows, ent["csv_sha256"]


class GapModel:
    """segments: list of dicts, time-ordered, with kind, a, b (and block / movie / repeat / rel0)."""

    def __init__(self, session_id, segments, sources):
        self.session_id = int(session_id)
        self.segments = segments
        self.sources = sources

    def of_kind(self, kind):
        return [s for s in self.segments if s["kind"] == kind]

    def dg_blocks(self):
        return sorted({s["block"] for s in self.of_kind("dg_isi")})

    def movie_names(self):
        return sorted({s["movie"] for s in self.of_kind("movie")})

    def record(self):
        k = {}
        for s in self.segments:
            d = k.setdefault(s["kind"], [0, 0.0])
            d[0] += 1
            d[1] += s["b"] - s["a"]
        return dict(session_id=self.session_id, sources=self.sources,
                    kinds={kk: dict(n=v[0], seconds=v[1]) for kk, v in sorted(k.items())},
                    dg_blocks=self.dg_blocks(), movies={m: sum(s["movie"] == m for s in self.of_kind("movie"))
                                                        for m in self.movie_names()})


@lru_cache(maxsize=16)
def gap_model(session_id, first_n=None, stimulus_dir=str(H1.STIMULUS)):
    """The M4 partition of the epoch's out-of-presentation time (see the module docstring)."""
    sid = int(session_id)
    dg, dsha = _rows(sid, "drifting_gratings", stimulus_dir)
    if first_n is not None:
        dg = dg[:int(first_n)]
    st = np.array([float(r["start_time"]) for r in dg])
    sp = np.array([float(r["stop_time"]) for r in dg])
    blk = [r["stimulus_block"] for r in dg]
    t0, t1 = float(st[0]), float(sp[-1])
    sources = {"drifting_gratings": dsha}
    segs = []
    reps = []
    for name, F in MOVIES.items():
        rows, sha = _rows(sid, name, stimulus_dir)
        sources[name] = sha
        byb = {}
        for r in rows:
            byb.setdefault(r["stimulus_block"], []).append((float(r["start_time"]), float(r["stop_time"])))
        for b, v in byb.items():
            v.sort()
            if v[-1][1] <= t0 or v[0][0] >= t1:
                continue                                           # outside the epoch: never used
            if v[0][0] < t0 or v[-1][1] > t1:
                raise RuntimeError(f"session {sid}: {name} block {b} straddles the epoch edge")
            if len(v) % F:
                raise RuntimeError(f"session {sid}: {name} block {b} has {len(v)} frames, not a multiple of {F}")
            for i in range(len(v) // F):
                reps.append(dict(kind="movie", movie=name, block=b, repeat=i, a=v[i * F][0], b=v[(i + 1) * F - 1][1]))
    for i in range(len(st) - 1):
        a, b = float(sp[i]), float(st[i + 1])
        if b <= a:
            continue
        if blk[i] == blk[i + 1]:
            segs.append(dict(kind="dg_isi", block=blk[i], a=a, b=b))
            continue
        inside = sorted((r for r in reps if r["a"] >= a - 1e-9 and r["b"] <= b + 1e-9), key=lambda r: r["a"])
        cur = a
        for r in inside:
            ra, rb = max(r["a"], cur), min(r["b"], b)
            if ra > cur:
                segs.append(dict(kind="const", a=cur, b=ra, between=[blk[i], blk[i + 1]]))
            segs.append(dict(r, a=ra, b=rb, rel0=r["a"]))
            cur = rb
        if b > cur:
            segs.append(dict(kind="const", a=cur, b=b, between=[blk[i], blk[i + 1]]))
    placed = {(s["movie"], s["block"], s["repeat"]) for s in segs if s["kind"] == "movie"}
    lost = [r for r in reps if (r["movie"], r["block"], r["repeat"]) not in placed]
    if lost and first_n is None:
        raise RuntimeError(f"session {sid}: {len(lost)} movie repeats inside the epoch fall in no gap")
    segs.sort(key=lambda s: s["a"])
    for s, s2 in zip(segs, segs[1:]):
        if s2["a"] < s["b"] - 1e-9:
            raise RuntimeError(f"session {sid}: gap segments overlap at {s2['a']}")
    gm = GapModel(sid, segs, sources)
    gm.t0, gm.t1 = t0, t1
    return gm


def segment_index(gm, x):
    """For times x (outside presentations), the index of the segment holding each (-1 = none)."""
    x = np.asarray(x, float)
    a = np.array([s["a"] for s in gm.segments])
    b = np.array([s["b"] for s in gm.segments])
    i = np.searchsorted(a, x, side="right") - 1
    ok = (i >= 0) & (x < b[np.clip(i, 0, None)]) & (x >= a[np.clip(i, 0, None)])
    return np.where(ok, i, -1)


def counts(gm, t):
    """Event count and duration per rate unit of the model (COUNTS ONLY; the M1 reading): one entry per DG block's
    gaps, per const piece, per movie block. Returns {key: [n, seconds]}."""
    t = np.sort(np.asarray(t, float))
    out = {}
    for k, s in enumerate(gm.segments):
        n = int(np.searchsorted(t, s["b"], side="left") - np.searchsorted(t, s["a"], side="left"))
        key = rate_key(s, k)
        d = out.setdefault(key, [0, 0.0])
        d[0] += n
        d[1] += s["b"] - s["a"]
    return out


def rate_key(s, k):
    if s["kind"] == "dg_isi":
        return f"dg_isi:{s['block']}"
    if s["kind"] == "movie":
        return f"movie:{s['movie']}:{s['block']}"
    return f"const:{k}"

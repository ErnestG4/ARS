"""Tier-B session-check draw (PATTERNS.md A7). Committed with its draw, before any drawn row is re-read.

Strata: (family, reader disposition FP/SHAPE) over the reader outputs H*.jsonl. k = min(N, max(5, ceil(0.10 N))).
Each family draws from its own stream, default_rng([20261019, crc32(family)]), strata in sorted order and rows
ordered by (path, blob) within a stratum, so a family drawn later gets the same draw it would have got at once.
Re-read regardless of sampling ("must"): every F16 SHAPE, every F17 SHAPE with severity LIVE_TREE or SILENT, every
F08 SHAPE. Usage: sample.py F16 F17 [F08 F09] -> appends to sample.jsonl (refuses to redraw a family).
"""
import collections
import json
import math
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20261019


def rows():
    out = []
    for f in sorted(HERE.glob("H[1-6].jsonl")):
        for i, l in enumerate(open(f)):
            r = json.loads(l)
            r["_reader"], r["_idx"] = f.stem, i
            out.append(r)
    return out


def main(fams):
    path = HERE / "sample.jsonl"
    done = {json.loads(l)["family"] for l in open(path)} if path.exists() else set()
    if done & set(fams):
        sys.exit(f"REFUSED: already drawn {sorted(done & set(fams))}")
    R = rows()
    out = []
    for fam in fams:
        strata = collections.defaultdict(list)
        for r in R:
            if r["family"] == fam:
                strata[r["disposition"]].append(r)
        g = np.random.default_rng([SEED, zlib.crc32(fam.encode())])
        picked = set()
        for lab in sorted(strata):
            pop = sorted(strata[lab], key=lambda r: (r["path"], r["blob"]))
            k = min(len(pop), max(5, math.ceil(0.10 * len(pop))))
            for i in sorted(g.choice(len(pop), size=k, replace=False)):
                r = pop[i]
                picked.add((r["_reader"], r["_idx"]))
                out.append(dict(family=fam, why="sample", stratum=lab, stratum_N=len(pop), reader=r["_reader"],
                                idx=r["_idx"], path=r["path"], blob=r["blob"], disposition=r["disposition"],
                                detail=r.get("detail")))
        for r in R:
            if r["family"] != fam or r["disposition"] != "SHAPE" or (r["_reader"], r["_idx"]) in picked:
                continue
            sev = (r.get("detail") or {}).get("severity")
            if fam in ("F16", "F08") or (fam == "F17" and sev in ("LIVE_TREE", "SILENT")):
                out.append(dict(family=fam, why="must", stratum="SHAPE", stratum_N=None, reader=r["_reader"],
                                idx=r["_idx"], path=r["path"], blob=r["blob"], disposition=r["disposition"],
                                detail=r.get("detail")))
    with open(path, "a") as f:
        for o in out:
            f.write(json.dumps(o) + "\n")
    print(collections.Counter((o["family"], o["why"], o["stratum"]) for o in out))


if __name__ == "__main__":
    main(sys.argv[1:])

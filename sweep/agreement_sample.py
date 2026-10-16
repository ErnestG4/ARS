"""Reader-agreement sample (DECISIONS.md 2026-10-16). Plan AND draw are committed before any sampled site is
re-checked.

POPULATION: the 787 tier-A site groups in dispositions.jsonl (READER grade).
STRATA: family x reader disposition (FP / SHAPE).
SIZE: per stratum k = min(5, N_stratum). Fixed here, not adjusted after any re-check.
SEED: numpy default_rng(20261016); within a stratum, groups are ordered by (path, blob) before drawing, so the
draw is reproducible from this file and dispositions.jsonl alone.
SCORING (done later, in agreement_results.tsv, by the main session against the pinned source):
  agree_disposition -- the session's FP/SHAPE call equals the reader's;
  agree_record      -- for groups both call SHAPE: REPORTED/MISSED matches.
Reported per family and pooled, with Wilson 95% intervals. Sites already in VERIFIED.md may be drawn; they are
scored like any other.

Output: sweep/agreement_sample.tsv
"""
import collections
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED, K = 20261016, 5


def main():
    rows = [json.loads(l) for l in open(HERE / "dispositions.jsonl")]
    strata = collections.defaultdict(list)
    for r in rows:
        strata[(r["family"], r["disposition"])].append(r)
    g = np.random.default_rng(SEED)
    out = []
    for key in sorted(strata):
        pop = sorted(strata[key], key=lambda r: (r["path"], r["blob"]))
        k = min(K, len(pop))
        for i in sorted(g.choice(len(pop), size=k, replace=False)):
            r = pop[i]
            out.append((r["family"], r["disposition"], r["path"], r["blob"], r.get("record") or "-",
                        ",".join(map(str, r.get("shape_lines") or [])), len(pop)))
    with open(HERE / "agreement_sample.tsv", "w") as f:
        f.write("family\treader_disposition\tpath\tblob\treader_record\tshape_lines\tstratum_N\n")
        for row in out:
            f.write("\t".join(map(str, row)) + "\n")
    print(len(out), "sampled groups;", collections.Counter((a, b) for a, b, *_ in out))


if __name__ == "__main__":
    main()

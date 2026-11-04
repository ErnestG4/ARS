# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 mech, Correction M8 duplicate rule: find every (job, r0) stored under more than one machine name in a chunk
store, and cmp the copies. Byte-identical: keep one (preference order KEEP, default workstation > spot > char) and
move the others, with their timing sidecars, to DEST (default <mech>/archive_dupes_m8/). Each pair is recorded in
DEST/dupes.jsonl. Any mismatch: nothing is moved, the mismatching pairs are printed, and the exit status is 2
(F4member stops; report to Will).
  python runs/mech_dupcheck.py [--chunks DIR] [--dest DIR] [--apply]     (without --apply: report only)"""
import argparse, collections, filecmp, json, shutil, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]
M = R / "reread/results/H1/mech"
ap = argparse.ArgumentParser()
ap.add_argument("--chunks", default=str(M / "chunks"))
ap.add_argument("--dest", default=str(M / "archive_dupes_m8"))
ap.add_argument("--keep", default="workstation,spot,char")
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
pref = a.keep.split(",")
by = collections.defaultdict(list)
for p in Path(a.chunks).glob("*/*.npz"):
    r0, mach = p.stem.split("__")
    by[(p.parent.name, int(r0))].append((mach, p))
dups = {k: v for k, v in by.items() if len(v) > 1}
bad, plan = [], []
for (job, r0), v in sorted(dups.items()):
    v = sorted(v, key=lambda x: pref.index(x[0]) if x[0] in pref else 99)
    keep = v[0]
    for mach, p in v[1:]:
        same = filecmp.cmp(keep[1], p, shallow=False)
        (plan if same else bad).append(dict(job=job, r0=r0, kept=keep[0], other=mach, identical=same))
print(json.dumps(dict(duplicate_keys=len(dups), identical=len(plan), mismatched=len(bad))))
for b in bad:
    print("MISMATCH", json.dumps(b))
if bad:
    sys.exit(2)
if a.apply and plan:
    dest = Path(a.dest)
    for d in plan:
        src = Path(a.chunks) / d["job"] / f"{d['r0']:05d}__{d['other']}.npz"
        to = dest / d["job"]
        to.mkdir(parents=True, exist_ok=True)
        for f in (src, src.with_name(src.name[:-4] + ".timing.json")):
            if f.exists():
                shutil.move(str(f), str(to / f.name))
        with open(dest / "dupes.jsonl", "a") as fh:
            fh.write(json.dumps(dict(d, moved_at=time.strftime("%Y-%m-%dT%H:%M:%S%z"))) + "\n")
    print(f"moved {len(plan)} byte-identical duplicates to {dest}")

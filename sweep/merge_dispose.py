"""Task 0b — merge and validate the six tier-A disposition outputs (fails closed).

Checks per group file: one output line per input line, same (family, path, blob) in order, every schema key
present, disposition in {FP, SHAPE}, and REPORTED rows carry at least one commit hash that exists in the
legacy repo. Writes sweep/dispositions.jsonl and prints per-family counts.
"""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
D = HERE / "dispose"
LEGACY = "/home/combust/fmexplorer/criticality_tool"
KEYS = {"family", "path", "blob", "disposition", "reason", "shape_lines", "record", "record_ref", "known_unfixed",
        "enclosing", "importable", "callable", "call_hint", "computes", "on_main", "confidence"}


def commit_exists(h):
    return subprocess.run(["git", "-C", LEGACY, "cat-file", "-e", f"{h}^{{commit}}"],
                          capture_output=True).returncode == 0


def main():
    errors, merged = [], []
    for inp in sorted(D.glob("input_G*.jsonl")):
        g = inp.stem.split("_")[1]
        want = [json.loads(l) for l in inp.read_text().splitlines() if l.strip()]
        out = D / f"{g}.jsonl"
        got = [json.loads(l) for l in out.read_text().splitlines() if l.strip()] if out.exists() else []
        if len(got) != len(want):
            errors.append(f"{g}: {len(got)} rows, expected {len(want)}")
        for i, (w, r) in enumerate(zip(want, got)):
            tag = f"{g}:{i + 1}"
            if (w["family"], w["path"], w["blob"]) != (r.get("family"), r.get("path"), r.get("blob")):
                errors.append(f"{tag}: key mismatch")
            if KEYS - r.keys():
                errors.append(f"{tag}: missing {sorted(KEYS - r.keys())}")
            if r.get("disposition") not in ("FP", "SHAPE"):
                errors.append(f"{tag}: disposition {r.get('disposition')!r}")
            if r.get("disposition") == "SHAPE" and r.get("record") not in ("REPORTED", "MISSED"):
                errors.append(f"{tag}: SHAPE without record")
            if r.get("record") == "REPORTED":
                refs = re.findall(r"\b[0-9a-f]{7,40}\b", json.dumps(r.get("record_ref")))
                if not refs or not all(commit_exists(h) for h in refs):
                    errors.append(f"{tag}: REPORTED with no resolvable commit ({r.get('record_ref')})")
            r["group"] = g
            merged.append(r)
    if errors:
        print("REFUSED:", *errors[:50], sep="\n  ")
        sys.exit(1)
    with open(HERE / "dispositions.jsonl", "w") as f:
        for r in merged:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    c = collections.Counter()
    for r in merged:
        c[(r["family"], r["disposition"], r.get("record") or "-", bool(r.get("callable")))] += 1
    fams = sorted({k[0] for k in c})
    print("family   FP  SHAPE  REPORTED  MISSED  callable_shape")
    for fam in fams:
        fp = sum(n for k, n in c.items() if k[0] == fam and k[1] == "FP")
        sh = sum(n for k, n in c.items() if k[0] == fam and k[1] == "SHAPE")
        rep = sum(n for k, n in c.items() if k[0] == fam and k[2] == "REPORTED")
        mis = sum(n for k, n in c.items() if k[0] == fam and k[2] == "MISSED")
        cal = sum(n for k, n in c.items() if k[0] == fam and k[1] == "SHAPE" and k[3])
        print(f"{fam}   {fp:4d}  {sh:4d}  {rep:6d}  {mis:6d}  {cal:6d}")
    print("total groups", len(merged), "SHAPE", sum(1 for r in merged if r["disposition"] == "SHAPE"),
          "MISSED", sum(1 for r in merged if r.get("record") == "MISSED"))


if __name__ == "__main__":
    main()

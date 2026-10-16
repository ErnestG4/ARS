"""Task 0b step 2 — merge and validate the per-chunk classifications.

Fails closed: every chunk_NN.tsv row must have exactly one JSONL row, in order, with the same hash and a
valid `kind`. Writes sweep/classified.jsonl (all rows) and prints counts per kind and per raw pattern name.
Raw pattern names are free text from six independent classifiers; consolidating them into the catalogue
is step 2b (PATTERNS.md), committed before any site is tested.

Usage: /home/combust/fmexplorer/bin/python3 sweep/merge_classify.py
"""
import collections
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = Path("/home/combust/fmexplorer/criticality_tool")
KINDS = {"CODE_DEFECT", "DOC_DEFECT", "CLAIM_RETRACTION", "PROCESS_DEFECT", "NOT_DEFECT"}
KEYS = {"hash", "date", "kind", "pattern", "mechanism", "code_signature", "grep_hint", "files_fixed",
        "fix_scope", "test_added", "claims_affected", "confidence"}


def main():
    errors, merged = [], []
    for tsv in sorted((HERE / "classify").glob("chunk_*.tsv")):
        want = [line.split("\t")[0] for line in tsv.read_text().splitlines() if line.strip()]
        jl = tsv.with_suffix(".jsonl")
        if not jl.exists():
            errors.append(f"{jl.name}: missing")
            continue
        got = [json.loads(line) for line in jl.read_text().splitlines() if line.strip()]
        if len(got) != len(want):
            errors.append(f"{jl.name}: {len(got)} rows, expected {len(want)}")
        for i, (h, row) in enumerate(zip(want, got)):
            if row.get("hash") != h:
                errors.append(f"{jl.name}:{i + 1}: hash {row.get('hash')!r} != {h}")
            if row.get("kind") not in KINDS:
                errors.append(f"{jl.name}:{i + 1}: kind {row.get('kind')!r}")
            missing = KEYS - row.keys()
            if missing:
                errors.append(f"{jl.name}:{i + 1}: missing keys {sorted(missing)}")
            # Cross-contamination check: the six classifiers shared a scratch folder and at least one
            # overwrote another's dump file. A row built from the wrong commit's data names files that
            # commit never touched, so files_fixed must be a subset of the commit's changed paths.
            changed = set(subprocess.run(
                ["git", "-C", str(LEGACY), "show", "--format=", "--name-only", "-m", "--first-parent", h],
                capture_output=True, text=True, check=True).stdout.split())
            # A classifier may summarise many paths as a glob ("dir/*.jsonl (17 files)"); a glob passes only
            # if it matches at least one path the commit changed.
            def in_commit(p):
                p = re.sub(r"\s*\(.*\)$", "", p)
                return p in changed or ("*" in p and any(fnmatch.fnmatch(c, p) for c in changed))
            stray = [p for p in (row.get("files_fixed") or []) if not in_commit(p)]
            if stray:
                errors.append(f"{jl.name}:{i + 1}: files_fixed not in commit {h[:10]}: {stray[:3]}")
            row["chunk"] = tsv.stem
            merged.append(row)
    if errors:
        print("REFUSED:", *errors[:40], sep="\n  ")
        sys.exit(1)
    with open(HERE / "classified.jsonl", "w") as f:
        for row in merged:
            f.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    kinds = collections.Counter(r["kind"] for r in merged)
    pats = collections.Counter(r["pattern"] for r in merged if r["kind"] != "NOT_DEFECT")
    print(json.dumps({"rows": len(merged), "kinds": kinds, "distinct_patterns": len(pats)}, indent=1))
    for p, n in pats.most_common():
        print(f"{n:4d}  {p}")


if __name__ == "__main__":
    main()

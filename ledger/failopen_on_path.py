"""Tier-B F16 (fail-open) check on the ledger claims' traced call paths (DECISIONS 2026-10-16: before the ledger
closes). Committed before its first run.

Population: every SESSION/TEST-grade dep of kind function / unfolding / script with a 'path:function' ref in
ledger.db. The function's body is extracted from the pinned blob with ast. Hits are any line in the body
matching one of:
  EXC   an `except` clause (any)
  GETD  `.get(<key>, <default>)` with a default
  NANR  a NaN or None substituted on a failure branch: `return ... np.nan|None` or `= np.nan`
  SKIP  `continue` inside an `if` within a loop (an element silently dropped)
  NANAGG a NaN-skipping aggregate or filter: nanmedian / nanmean / nanpercentile / dropna / isnan-masking
Every hit is then disposed BY READING, by the session, under this rule (fixed here, before the hits are seen):
  FAIL_OPEN  a failure (exception, missing key, file or field, too little data) yields a substituted value
             that enters the claim's statistic as if measured, or removes a unit/band/event from the
             population the statistic is computed on without that removal being counted in the output.
  COUNTED    the same, but the removal is counted in an output field that the claim's report carries
             (e.g. n_well, underpowered flag), so the statistic is not silently changed.
  BENIGN     not a failure path (normal control flow, or the value never reaches the statistic).
Output: ledger/failopen/hits.tsv (mechanical), dispositions in ledger/failopen/DISPOSITIONS.tsv (session).

AMENDMENT 1 (2026-10-16, committed before any reader trace was read): the population is extended to READER-grade
deps (paths traced by reader agents), with `--all`. A (ref, line) already disposed carries its disposition.
New hits are disposed by reader agents under the same rule (written to ledger/failopen/DISPOSITIONS_reader.tsv,
READER grade), and the session re-checks a seeded sample: seed 20261018, k = max(15, ceil(0.15 n)) of the
reader-disposed hits, agreement on the FAIL_OPEN / COUNTED / BENIGN label, Wilson 95% reported in
ledger/failopen/AGREEMENT.md. Every FAIL_OPEN a reader reports is re-read by the session regardless of sampling.
"""
import ast
import re
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
TREE = "/home/combust/fmexplorer/ARS_legacy_main"
PATS = {
    "EXC": re.compile(r"^\s*except\b"),
    "GETD": re.compile(r"\.get\(\s*[^,()]+,\s*[^)]"),
    "NANR": re.compile(r"(return\b.*\b(np\.nan|None)\b|=\s*np\.nan\b|float\(['\"]nan['\"]\))"),
    "NANAGG": re.compile(r"\b(nanmedian|nanmean|nanpercentile|nanstd|dropna)\b|~np\.isnan|np\.isfinite\("),
}


def find_def(tree, name):
    parts = name.split(".")
    nodes = tree.body
    found = None
    for part in parts:
        found = next((n for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part), None)
        if found is None:
            return None
        nodes = found.body
    return found


def skip_lines(fn):
    out = set()
    for loop in ast.walk(fn):
        if isinstance(loop, (ast.For, ast.While)):
            for n in ast.walk(loop):
                if isinstance(n, ast.If) and any(isinstance(b, ast.Continue) for b in n.body):
                    out.add(n.lineno)
    return out


def main():
    con = sqlite3.connect(ROOT / "ledger/ledger.db")
    import sys
    grade_clause = "" if "--all" in sys.argv else "AND grade != 'READER' "
    refs = sorted({r for (r,) in con.execute(
        "SELECT ref FROM dep WHERE kind IN ('function','unfolding','script') " + grade_clause + "AND ref LIKE '%:%'")})
    outdir = ROOT / "ledger/failopen"
    outdir.mkdir(exist_ok=True)
    rows = ["ref\tline\tpattern\ttext"]
    for ref in refs:
        path, func = ref.split(":", 1)
        src = subprocess.run(["git", "-C", TREE, "show", f"{PIN}:{path}"], capture_output=True, text=True).stdout
        try:
            fn = find_def(ast.parse(src), func) if src else None
        except SyntaxError:
            fn = None
        if fn is None:
            rows.append(f"{ref}\t-\tNOT_FOUND\t")
            continue
        lines = src.splitlines()
        skips = skip_lines(fn)
        for ln in range(fn.lineno, fn.end_lineno + 1):
            text = lines[ln - 1]
            hit = [k for k, p in PATS.items() if p.search(text)] + (["SKIP"] if ln in skips else [])
            for k in hit:
                rows.append(f"{ref}\t{ln}\t{k}\t{text.strip()[:160]}")
    (outdir / ("hits_all.tsv" if "--all" in sys.argv else "hits.tsv")).write_text("\n".join(rows) + "\n")
    print(len(rows) - 1, "hits over", len(refs), "refs")


if __name__ == "__main__":
    main()

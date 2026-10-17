"""Tier-B reader inputs (PATTERNS.md A7). Committed with the inputs, before any tier-B hit is disposed.

Groups the tier-B hit lines of sites.tsv by (family, path, blob), exactly as tier A did. F09 hits from the
S09a estimator-definition signature are NOT given to readers: they go to the mechanical drift inventory
(t09_drift.py). F16 hits already disposed on the ledger's traced paths (ledger/failopen/, at the pinned blob)
carry their label and grade in the `prior` field and are not re-disposed.
Output: input_H1..H6.jsonl (one reader each) and inputs.meta.json.
"""
import collections
import csv
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LEGACY = "/home/combust/fmexplorer/ARS_legacy_main"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
FAMS = ("F08", "F09", "F13", "F16", "F17")
READERS = ("H1", "H2", "H3", "H4", "H5", "H6")


def pinned_blob(path, cache={}):
    if path not in cache:
        r = subprocess.run(["git", "-C", LEGACY, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
        cache[path] = r.stdout.strip()[:12] if r.returncode == 0 else None
    return cache[path]


def prior_failopen():
    """(path, line) -> (label, grade, source) for every fail-open disposition on the pinned blob."""
    fo = ROOT / "ledger/failopen"
    out = {}
    def add(f, grade, col):
        for r in csv.DictReader(open(f), delimiter="\t"):
            if not r["line"].isdigit():
                continue
            out[(r["ref"].split(":", 1)[0], int(r["line"]))] = (r[col], grade, str(f.relative_to(ROOT)))
    add(fo / "DISPOSITIONS.tsv", "SESSION", "disposition")
    for f in sorted((fo / "reader").glob("F*.tsv")):
        add(f, "READER", "disposition")
    add(fo / "check/CORRECTIONS.tsv", "SESSION", "new_disposition")
    return out


def main():
    rows = [r for r in csv.DictReader(open(ROOT / "sweep/sites.tsv"), delimiter="\t") if r["family"] in FAMS]
    prior = prior_failopen()
    groups = collections.OrderedDict()
    n_t09 = 0
    for r in sorted(rows, key=lambda r: (r["family"], r["path"], r["blob"], int(r["line"]))):
        if r["sig"].startswith("S09a"):
            n_t09 += 1
            continue
        key = (r["family"], r["path"], r["blob"])
        g = groups.setdefault(key, {"family": key[0], "path": key[1], "blob": key[2],
                                    "n_revs": int(r["n_revs"]), "hits": []})
        hit = {"sig": r["sig"], "line": int(r["line"]), "text": r["text"]}
        if r["family"] == "F16" and pinned_blob(r["path"]) == r["blob"] and (r["path"], int(r["line"])) in prior:
            lab, grade, src = prior[(r["path"], int(r["line"]))]
            hit["prior"] = {"label": lab, "grade": grade, "source": src}
        g["hits"].append(hit)
    # assign: whole families stay with one reader where they fit; F17 and F16 split by path order
    by_fam = collections.defaultdict(list)
    for g in groups.values():
        by_fam[g["family"]].append(g)
    plan = {"H1": by_fam["F08"] + by_fam["F09"] + by_fam["F13"]}
    f16 = by_fam["F16"]
    plan["H2"], plan["H3"] = f16[: len(f16) // 2], f16[len(f16) // 2:]
    f17 = by_fam["F17"]
    q = -(-len(f17) // 3)
    plan["H4"], plan["H5"], plan["H6"] = f17[:q], f17[q:2 * q], f17[2 * q:]
    meta = {"n_hits_total": len(rows), "n_hits_to_t09": n_t09, "groups": {}, "per_family_groups": {},
            "f16_hits_with_prior": sum(1 for g in groups.values() for h in g["hits"] if "prior" in h)}
    for fam in FAMS:
        meta["per_family_groups"][fam] = len(by_fam[fam])
    for name in READERS:
        with open(HERE / f"input_{name}.jsonl", "w") as f:
            for g in plan[name]:
                f.write(json.dumps(g) + "\n")
        meta["groups"][name] = len(plan[name])
    (HERE / "inputs.meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(json.dumps(meta))


if __name__ == "__main__":
    main()

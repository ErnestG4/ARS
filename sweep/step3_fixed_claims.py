"""Task 0b step 3 (first pass) — every fix the legacy commits claim, with its test or UNVERIFIED.

A row is a FIX CLAIM if its kind is CODE_DEFECT (or CLAIM_RETRACTION with a code_signature) and its
fix_scope is module, site_only or guard_added. For each claim:
  UNVERIFIED     -- no test_added named by the classifier;
  TEST_MISSING   -- a test is named but no file matching it exists at any legacy branch tip;
  TEST_PRESENT   -- a file matching the named test exists at some tip (path recorded).
TEST_PRESENT is NOT "verified": whether that test fails on the pre-fix code is a separate run (step 3b),
not done here. Doc-level "fixed" statements (README/RESULTS/EPISTEMIC_STATE/TOOLKIT) are counted as well,
and are linked to commits in step 3b.

Output: sweep/fixed_claims.tsv and a summary on stdout.
"""
import collections
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"


def git(*a):
    return subprocess.run(["git", "-C", LEGACY, *a], capture_output=True, text=True).stdout


def main():
    tips = sorted(set(git("for-each-ref", "--format=%(objectname)", "refs/heads", "refs/remotes/origin").split()))
    files_at = {t: set(git("ls-tree", "-r", "--name-only", t).split("\n")) for t in tips}
    fam = {l.split("\t")[0]: l.split("\t")[4] for l in open(HERE / "family_map.tsv").read().splitlines()[1:]}
    rows = [json.loads(l) for l in open(HERE / "classified.jsonl")]
    out, counts = [], collections.Counter()
    for r in rows:
        code = r["kind"] == "CODE_DEFECT" or (r["kind"] == "CLAIM_RETRACTION" and r.get("code_signature"))
        if not code or r.get("fix_scope") not in ("module", "site_only", "guard_added"):
            continue
        test = (r.get("test_added") or "").strip()
        status, where = "UNVERIFIED", ""
        if test:
            cands = re.findall(r"[\w./-]+\.(?:py|sh)", test)
            hit = sorted({p for t in tips for p in files_at[t] for c in cands if p == c or p.endswith("/" + c)})
            status, where = ("TEST_PRESENT", ",".join(hit[:3])) if hit else ("TEST_MISSING", "")
        counts[(fam.get(r["hash"], "?"), status)] += 1
        out.append((r["hash"][:12], r["date"][:10], fam.get(r["hash"], "?"), r["pattern"], r["fix_scope"], status,
                    test.replace("\t", " ")[:120], where))
    with open(HERE / "fixed_claims.tsv", "w") as f:
        f.write("hash\tdate\tfamily\tpattern\tfix_scope\tstatus\ttest_named\ttest_path\n")
        for row in out:
            f.write("\t".join(row) + "\n")
    tot = collections.Counter(s for (_, s), n in counts.items() for _ in range(n))
    print("fix claims:", len(out), dict(tot))
    docs = {}
    for d in ("README.md", "RESULTS.md", "EPISTEMIC_STATE.md", "TOOLKIT.md"):
        txt = git("show", f"{PIN}:{d}")
        docs[d] = len(re.findall(r"\b(fixed|repaired|corrected)\b", txt, re.I))
    print("doc 'fixed/repaired/corrected' mentions at the pin:", docs)


if __name__ == "__main__":
    main()

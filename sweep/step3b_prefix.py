"""Task 0b step 3b — does each named test actually fail on the pre-fix code? Committed before its first run.

Population: rows of fixed_claims.tsv with status TEST_PRESENT whose family is tier A (F01-F06, F10-F12, F14,
F19, F20); the tier-B/C remainder is a later pass. For each fix commit C and its named test T:
  AFTER  -- `git archive C` into scratch, run T there;
  BEFORE -- `git archive C^` into scratch, overlay T exactly as it is at C (and any file under the test's own
            directory that C adds), run T there.
A run is `python T` from the tree root with a 600 s timeout, PYTHONDONTWRITEBYTECODE=1, MPLBACKEND=Agg; pass =
exit status 0. Outcome per claim:
  FIX_VERIFIED  after passes, before fails   (the test would have caught the defect)
  INERT         both pass                     (the test cannot see the defect it is cited for)
  UNRUNNABLE    after fails                   (missing data or environment; says nothing about the fix)
  NO_TEST_AT_C  T does not exist at C         (the test was added later; reported, not run)
Gitignored data is NOT supplied, so data-dependent tests come out UNRUNNABLE by design.
Output: sweep/step3b/<hash>.json per claim (checkpoint) and sweep/step3b/SUMMARY.json.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "step3b"
LEGACY = "/home/combust/fmexplorer/criticality_tool"
SCR = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
           "scratchpad/step3b")
PY = "/home/combust/fmexplorer/bin/python3"
TIER_A = {"F01", "F02", "F03", "F04", "F05", "F06", "F10", "F11", "F12", "F14", "F19", "F20"}


def git(*a, **kw):
    return subprocess.run(["git", "-C", LEGACY, *a], capture_output=True, text=True, **kw)


def archive(rev, dest):
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    subprocess.run(f"git -C {LEGACY} archive {rev} | tar -x -C {dest}", shell=True, check=True)


def run_test(tree, test):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="4", HOME=os.environ["HOME"])
    t0 = time.time()
    try:
        p = subprocess.run([PY, test], cwd=tree, env=env, capture_output=True, text=True, timeout=600)
        return dict(exit=p.returncode, seconds=round(time.time() - t0, 1), tail=(p.stdout + p.stderr)[-800:])
    except subprocess.TimeoutExpired:
        return dict(exit="TIMEOUT", seconds=600.0, tail="")


def main():
    OUT.mkdir(exist_ok=True)
    rows = [r for r in csv.DictReader(open(HERE / "fixed_claims.tsv"), delimiter="\t")
            if r["status"] == "TEST_PRESENT" and r["family"] in TIER_A]
    print(len(rows), "tier-A TEST_PRESENT claims", flush=True)
    for r in rows:
        out = OUT / f"{r['hash']}.json"
        if out.exists():
            continue
        C = git("rev-parse", r["hash"]).stdout.strip()
        test = r["test_path"].split(",")[0]
        rec = dict(hash=C, family=r["family"], pattern=r["pattern"], test=test)
        if git("cat-file", "-e", f"{C}:{test}").returncode != 0:
            rec.update(outcome="NO_TEST_AT_C")
        else:
            after, before = SCR / "after", SCR / "before"
            archive(C, after)
            rec["after"] = run_test(after, test)
            archive(f"{C}^", before)
            # overlay the test as it is at C, plus anything C adds under the test's own directory
            added = git("show", "--format=", "--name-only", "--diff-filter=A", C).stdout.split()
            tdir = os.path.dirname(test)
            for f in {test, *[a for a in added if os.path.dirname(a) == tdir]}:
                (before / f).parent.mkdir(parents=True, exist_ok=True)
                (before / f).write_bytes(subprocess.run(["git", "-C", LEGACY, "show", f"{C}:{f}"],
                                                        capture_output=True, check=True).stdout)
            rec["before"] = run_test(before, test)
            a_ok, b_ok = rec["after"]["exit"] == 0, rec["before"]["exit"] == 0
            rec["outcome"] = ("UNRUNNABLE" if not a_ok else "INERT" if b_ok else "FIX_VERIFIED")
        out.write_text(json.dumps(rec, indent=1) + "\n")
        print(r["hash"][:10], r["family"], rec["outcome"], flush=True)
    summ = {}
    for p in sorted(OUT.glob("*.json")):
        if p.name == "SUMMARY.json":
            continue
        d = json.loads(p.read_text())
        summ[d["hash"][:12]] = dict(family=d["family"], test=d["test"], outcome=d["outcome"])
    (OUT / "SUMMARY.json").write_text(json.dumps(summ, indent=1) + "\n")
    import collections
    print(dict(collections.Counter(v["outcome"] for v in summ.values())))


if __name__ == "__main__":
    main()

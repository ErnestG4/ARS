"""Task 0b step 3c -- successor to step 3b, committed before its first run. Written after reading step 3b's
outcomes and output tails (sweep/step3b/RESULTS.md), which showed the step 3b instrument to be defective in two
ways; this file is the attribution-driven successor, not a re-cut of step 3b's verdict, which stands as sealed.

Defects of step 3b this addresses:
  D1  pass = exit status 0. Legacy scripts print their own verdict and exit 0 either way, and pytest-style files
      (test_* functions, no __main__) run as `python T` execute nothing and exit 0.
  D2  self-fix overlay. When the fix commit C changes no .py file outside the overlaid set (T plus files C adds
      in T's directory), the fix lives inside T, so overlaying T onto C^ installs the fix in BEFORE.

Population: the 33 step-3b rows with outcome INERT or FIX_VERIFIED. Per row:
  OVERLAY_SELF_FIX   C changes no .py outside the overlay set (mechanical, from git) -> not run; this design
                     cannot test the row.
  otherwise run AFTER (git archive C) twice and BEFORE (git archive C^ + overlay, as step 3b) once.
  Runner: pytest-style (a top-level `def test_` and no `__main__` in T at C) -> `python -m pytest -q -p
  no:cacheprovider T`; else `python T`. Timeout 900 s. Combined stdout+stderr kept in full.
  Normalisation (before any comparison): the tree root is replaced by <TREE>; durations matching
  `\\d+(\\.\\d+)?\\s?s\\b` and pytest's `in N.NNs` are replaced by <DUR>.
  Outcomes, first match wins:
    UNRUNNABLE        AFTER1 exit != 0
    NONDETERMINISTIC  normalised AFTER1 != AFTER2, or AFTER1 exit != AFTER2 exit (no reading)
    FIX_VISIBLE       BEFORE exit != AFTER exit, or normalised BEFORE != AFTER1
                      sub-label SIGNALLED (BEFORE exit != 0) or PRINTED_ONLY (exit 0, output differs)
    INERT             BEFORE's normalised output and exit are identical to AFTER's
  FIX_VISIBLE says T's output moved with C, which may include changes in C other than the cited defect: it is
  an upper bound on the test seeing the defect, not a confirmation. INERT is the informative outcome.
Witnesses (sealed): cd68cc1ee5 and ee4b9be39c must come out FIX_VISIBLE (their step-3b BEFORE tails printed
their own failure verdicts); at least one row must come out INERT or the instrument cannot say INERT (the
AFTER1 = AFTER2 comparison is its identical-tree control). A failed witness voids the run.
Output: sweep/step3c/<hash>.json (checkpoint), <hash>.{after1,after2,before}.txt, SUMMARY.json.
"""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IN = HERE / "step3b"
OUT = HERE / "step3c"
LEGACY = "/home/combust/fmexplorer/criticality_tool"
SCR = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
           "scratchpad/step3c")
PY = "/home/combust/fmexplorer/bin/python3"
WITNESS_VISIBLE = ("cd68cc1ee5", "ee4b9be39c")
DUR = re.compile(r"\bin \d+(\.\d+)?s\b|\b\d+(\.\d+)?\s?s\b")


def git(*a):
    return subprocess.run(["git", "-C", LEGACY, *a], capture_output=True, text=True)


def archive(rev, dest):
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    subprocess.run(f"git -C {LEGACY} archive {rev} | tar -x -C {dest}", shell=True, check=True)


def overlay_set(C, test):
    tdir = os.path.dirname(test)
    added = git("show", "--format=", "--name-only", "--diff-filter=A", C).stdout.split()
    return {test, *[a for a in added if os.path.dirname(a) == tdir]}


def run(tree, test, pytest_style):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="4")
    cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", test] if pytest_style else [PY, test]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, timeout=900)
        out, code = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "TIMEOUT"
    norm = DUR.sub("<DUR>", out.replace(str(tree), "<TREE>"))
    return dict(exit=code, seconds=round(time.time() - t0, 1)), out, norm


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for p in sorted(IN.glob("*.json")):
        if p.name == "SUMMARY.json":
            continue
        d = json.loads(p.read_text())
        if d["outcome"] in ("INERT", "FIX_VERIFIED"):
            rows.append(d)
    print(len(rows), "rows", flush=True)
    for d in rows:
        C, test = d["hash"], d["test"]
        out = OUT / f"{C[:10]}.json"
        if out.exists():
            continue
        over = overlay_set(C, test)
        changed = git("show", "--format=", "--name-only", C).stdout.split()
        other = [f for f in changed if f.endswith(".py") and f not in over]
        src = git("show", f"{C}:{test}").stdout
        pyt = bool(re.search(r"^def test_", src, re.M)) and "__main__" not in src
        rec = dict(hash=C, family=d["family"], test=test, step3b=d["outcome"], pytest_style=pyt,
                   other_py_changed=other)
        if not other:
            rec["outcome"] = "OVERLAY_SELF_FIX"
        else:
            after, before = SCR / "after", SCR / "before"
            archive(C, after)
            res = {}
            for k in ("after1", "after2"):
                meta, raw, norm = run(after, test, pyt)
                res[k] = (meta, norm)
                (OUT / f"{C[:10]}.{k}.txt").write_text(raw)
            archive(f"{C}^", before)
            for f in over:
                (before / f).parent.mkdir(parents=True, exist_ok=True)
                (before / f).write_bytes(subprocess.run(["git", "-C", LEGACY, "show", f"{C}:{f}"],
                                                        capture_output=True, check=True).stdout)
            meta, raw, norm = run(before, test, pyt)
            res["before"] = (meta, norm)
            (OUT / f"{C[:10]}.before.txt").write_text(raw)
            (a1, n1), (a2, n2), (b, nb) = res["after1"], res["after2"], res["before"]
            rec.update(after1=a1, after2=a2, before=b)
            if a1["exit"] != 0:
                rec["outcome"] = "UNRUNNABLE"
            elif a1["exit"] != a2["exit"] or n1 != n2:
                rec["outcome"] = "NONDETERMINISTIC"
            elif b["exit"] != a1["exit"] or nb != n1:
                rec["outcome"] = "FIX_VISIBLE"
                rec["sub"] = "SIGNALLED" if b["exit"] != 0 else "PRINTED_ONLY"
            else:
                rec["outcome"] = "INERT"
        out.write_text(json.dumps(rec, indent=1) + "\n")
        print(C[:10], d["family"], rec["outcome"], rec.get("sub", ""), flush=True)
    summ = {}
    for p in sorted(OUT.glob("*.json")):
        if p.name == "SUMMARY.json":
            continue
        r = json.loads(p.read_text())
        summ[r["hash"][:10]] = dict(family=r["family"], test=r["test"], outcome=r["outcome"], sub=r.get("sub"))
    wit = dict(visible={h: summ.get(h, {}).get("outcome") == "FIX_VISIBLE" for h in WITNESS_VISIBLE},
               some_inert=any(v["outcome"] == "INERT" for v in summ.values()))
    void = not (all(wit["visible"].values()) and wit["some_inert"])
    (OUT / "SUMMARY.json").write_text(json.dumps(dict(rows=summ, witnesses=wit, void=void), indent=1) + "\n")
    import collections
    print(dict(collections.Counter((v["outcome"], v["sub"]) for v in summ.values())), "witnesses", wit, "void", void)


if __name__ == "__main__":
    main()

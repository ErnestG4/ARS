# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the fixed ars-bridge words.py (branch words-fixed in the local clone ~/tmp/claude/ars-bridge-words). Decides
nothing.
1. words-fixed is one commit (HEAD below) on top of init 939b612; the seed at init is sha256 77e7e601…, and the fixed
   file at HEAD has the recorded sha256.
2. The full test suite, run on a clean export of HEAD (git archive), passes with 0 failures.
3. Red path: the B1-B5 acceptance tests, run against the seed words.py, fail (at least 20 of them).
4. The pin table in WORDS_FIXES.md has the same numbers as PINS in tests/test_words_fixes.py.
Exit 0 iff all hold.
"""
import hashlib, os, re, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.expanduser("~/tmp/claude/ars-bridge-words")
HEAD = "ed42587149f29744cde5914eafd059bac5b9eb8b"
INIT = "939b61225008182c1de6d5de922aa19fee72032d"
SEED_SHA = "77e7e60157633eeb76bf7bc00f2bd3e26e78a5738993c1aff57e0248902d7e60"
FIXED_SHA_PREFIX = "951d2afdfc1e1541"
PY = "/home/combust/fmexplorer/bin/python3"
bad = []


def need(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        bad.append(m)


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, check=True).stdout


def export(rev, dest):
    tar = git("archive", rev)
    subprocess.run(["tar", "-x", "-C", dest], input=tar, check=True)


def pytest(cwd, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", NUMBA_CACHE_DIR=os.path.join(cwd, ".nb"))
    p = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], cwd=cwd, env=env,
                       capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""


need(git("rev-parse", "words-fixed").decode().strip() == HEAD, f"words-fixed head is {HEAD[:7]}")
need(git("rev-parse", "words-fixed~1").decode().strip() == INIT, f"its parent is init {INIT[:7]}")
seed = git("show", f"{INIT}:ars_bridge/words.py")
fixed = git("show", f"{HEAD}:ars_bridge/words.py")
need(hashlib.sha256(seed).hexdigest() == SEED_SHA, "seed at init is sha256 77e7e601")
need(hashlib.sha256(fixed).hexdigest().startswith(FIXED_SHA_PREFIX), f"fixed file sha256 {FIXED_SHA_PREFIX}")

with tempfile.TemporaryDirectory(dir=os.path.expanduser("~/tmp/claude")) as d:
    export(HEAD, d)
    rc, last = pytest(d)
    need(rc == 0 and re.fullmatch(r"\d+ passed in .*", last) is not None, f"full suite on HEAD: {last}")
    with open(os.path.join(d, "ars_bridge", "words.py"), "wb") as f:
        f.write(seed)
    rc, last = pytest(d, "tests/test_words_fixes.py", "-k", "B1 or B2 or B3 or B4 or B5")
    m = re.match(r"(\d+) failed", last)
    need(rc != 0 and m is not None and int(m.group(1)) >= 20, f"red path, B1-B5 tests on the seed: {last}")

src = fixed.decode()
tests = git("show", f"{HEAD}:tests/test_words_fixes.py").decode()
pins_block = tests[tests.index("PINS = ["):tests.index("]\n", tests.index("PINS = ["))]
test_nums = [tuple(int(v) for v in row) for row in re.findall(r"(\d{9,}), (\d{9,}), (\d{9,})\)", pins_block)]
doc = open(os.path.join(H, "WORDS_FIXES.md"), encoding="utf-8").read()
table = doc[doc.index("## Agreement-length pins"):doc.index("## Corrections found")]
doc_nums = [tuple(int(v.replace(",", "")) for v in row)
            for row in re.findall(r"\| ([\d,]{11,}) \| ([\d,]{11,}) \| ([\d,]{11,}) \|", table)]
need(len(test_nums) == 6 and test_nums == doc_nums, f"pin table equals the tests' PINS ({len(doc_nums)} rows)")
need("2.2.24" not in src and "2.1.17" not in src, "no unverified proposition numbers in the fixed file")
print("ARSB WORDS FIXED", "OK" if not bad else f"BAD ({len(bad)})")
sys.exit(0 if not bad else 1)

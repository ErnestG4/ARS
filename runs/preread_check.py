# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 mech pre-read checklist (Will 2026-11-04; DECISIONS.md 2026-11-04). Read-only. Run before the gate assembly and
the read. Each item prints PASS or FAIL. Exit 0 only if every item passes. It reads no chunk content, no spikes and
no gate output.

  python runs/preread_check.py

(a) The gate-assembly and read code at HEAD equals the seal (tag h1-mech-seal) byte for byte. That is every module
    the assembly and the read import, except config.py and jobs.py. For those two the changed lines are listed, and
    each must be one of the recorded M5-M10 correction lines, none of which the assembly or the read executes.
(b) Every stamp manifest in reread/timestamps/ has a committed .ots receipt and a _VERIFY.json whose checks all hold,
    with at least one Bitcoin attestation verified on both explorers. Both the seal and the pre-read stamp must exist.
(c) The §9.F dry run on the current code (dryrun_M10/): its double read is identical by cmp, timings are only in
    sidecars, and its assembled and read outputs equal the sealed dry run's (dryrun/, c168750).
(d) The store backup record: the chunk-store hash list re-derives from the store and matches the backup record,
    which records sha256sum -c passing on spot.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
M = R / "reread/results/H1/mech"
TS = R / "reread/timestamps"
TAG = "h1-mech-seal"
sys.path.insert(0, str(R / "runs"))
import h1mech_stamp as ST  # noqa: E402

# M5-M10 correction lines (reread/H1_MECH_RULE.md): cost check and worker memory only
ALLOWED = {
    "reread/h1/mech/config.py": {
        'MACHINE_FACTOR = {"workstation": 1.0, "char": 1.3, "spot": None}   # to its free cores; spot\'s factor (None) is measured',
        'MACHINE_FACTOR = {"workstation": 1.0, "char": 0.896, "spot": None}   # to its free cores; spot\'s factor (None) is measured',
        'COST_MODEL_S = {"F12null": 0.99, "F12member": 0.99, "F12conf": 1.35, "F12power": 0.99,',
        'COST_MODEL_S = {"F12null": 0.99, "F12member": 0.99, "F12conf": 1.785, "F12power": 0.99,',
        "WORKER_GB = 3.0", "WORKER_GB = 4.5",
        'CPU_TIMED_MACHINES = ("spot",)                           # M7: cost checks on shared machines use CPU time'},
    "reread/h1/mech/jobs.py": {
        "    cps = {b: sorted(q for q in CF.CHECKPOINTS if before[b] / max(share_n[b], 1) < q) for b in blocks}",
        "    cps = {b: list(CF.CHECKPOINTS) for b in blocks}   # M10: checkpoints are fractions of this launch's to-do",
        '                a[0] += timing["wall_s"]',
        '                a[0] += timing["cpu_s" if machine in CF.CPU_TIMED_MACHINES else "wall_s"]',
        "                frac = (before[b] + a[2]) / max(share_n[b], 1)",
        "                frac = a[2] / max(share_n[b] - before[b], 1)"},
}
READ_FILES = ["reread/h1/mech/" + f for f in ("__init__.py", "assemble.py", "read.py", "doubleread.py", "dryrun.py",
                                             "stats.py", "structures.py", "tables.py")] + ST.READ_CLOSURE


def git(*a):
    return subprocess.run(["git", *a], cwd=R, capture_output=True, check=True).stdout.decode()


def item_a():
    if git("status", "--porcelain", "--", *READ_FILES, *ALLOWED):
        return False, "uncommitted changes in read-path files"
    diff = [f for f in READ_FILES if ST.blob_sha(TAG, f) != ST.blob_sha("HEAD", f)]
    extra = []
    for f, ok in ALLOWED.items():
        d = git("diff", "-U0", TAG, "HEAD", "--", f).splitlines()
        ch = [l[1:] for l in d if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        extra += [f"{f}: {l}" for l in ch if l not in ok]
    return not diff and not extra, (f"{len(READ_FILES)} read-path files identical to {TAG}; config.py/jobs.py differ "
                                    f"only in recorded M5-M10 lines" if not diff and not extra
                                    else f"changed: {diff}; unrecorded lines: {extra}")


def item_b():
    stamps = sorted(TS.glob("*_STAMP_*.txt"))
    kinds = {("pre-read" if "pre-read timestamp manifest" in p.read_text().splitlines()[0] else "seal") for p in stamps}
    notes, ok = [], kinds >= {"seal", "pre-read"}
    for p in stamps:
        rec, v = Path(str(p) + ".ots"), p.parent / (p.stem + "_VERIFY.json")
        tracked = bool(git("ls-files", str(rec.relative_to(R))).strip())
        good = rec.exists() and tracked and v.exists() and all(json.loads(v.read_text())["checks"].values())
        e = json.loads(v.read_text()).get("earliest") if v.exists() else None
        notes.append(f"{p.name}: receipt {'committed' if tracked else 'NOT committed'}, "
                     f"{'verified at block ' + str(e['height']) + ' ' + e['time_utc'] if good and e else 'NOT verified'}")
        ok = ok and good
    return ok, "; ".join(notes) + ("" if kinds >= {"seal", "pre-read"} else f"; stamps present: {sorted(kinds)}")


PROVENANCE = ("code_sha256", "manifest_sha256", "code_commit", "mech_rule_commit")


def _masked(p):
    """A dry-run output with its provenance labels masked (they name the code and manifest that produced it)."""
    b = p.read_bytes()
    if p.suffix != ".json":
        return b
    def m(o):
        if isinstance(o, dict):
            return {k: ("<provenance>" if k in PROVENANCE else m(v)) for k, v in o.items()}
        return [m(v) for v in o] if isinstance(o, list) else o
    return json.dumps(m(json.loads(b)), sort_keys=True).encode()


def item_c():
    D, S = M / "dryrun_M10", M / "dryrun"
    try:
        res = json.loads((D / "read/result.json").read_text())
        cmpd = json.loads((D / "read/compare.json").read_text())
    except FileNotFoundError:
        return False, "dryrun_M10 not complete"
    files = lambda base: sorted(str(p.relative_to(base)) for sub in ("assembled", "read/read1", "read/read2")  # noqa
                                for p in (base / sub).rglob("*") if p.is_file())
    fa, fb = files(D), files(S)
    raw = [f for f in fa if f in fb and (D / f).read_bytes() != (S / f).read_bytes()]
    content = [f for f in fa if f in fb and _masked(D / f) != _masked(S / f)]
    clockfree = not any(k in (D / "read" / f).read_text() for f in ("compare.json", "result.json")
                        for k in ("wall_s", "elapsed", "timestamp"))
    sidecars = all((D / "read" / f"read{i}.timing.json").exists() for i in (1, 2))
    ok = (cmpd.get("identical") is True and res.get("outcome") == "READ" and fa == fb and not content
          and clockfree and sidecars)
    return ok, (f"dryrun_M10: {cmpd.get('cmp_line')}; {len(fa)} assembled/read files, same set as the sealed dry run "
                f"{fa == fb}, content equal with provenance labels masked {not content} (byte-different only in "
                f"{PROVENANCE}: {raw}); timings only in sidecars {clockfree and sidecars}")


def item_d():
    rec = M / "store_hashes/BACKUP_2026-11-04.json"
    if not rec.exists():
        return False, "no backup record"
    r = json.loads(rec.read_text())
    lst = M / "store_hashes" / r["hash_list"]
    lines = sorted(p.relative_to(M / "chunks").as_posix() for p in (M / "chunks").rglob("*") if p.is_file())
    listed = sorted(l.split("  ", 1)[1] for l in lst.read_text().splitlines())
    c = subprocess.run(["sha256sum", "--quiet", "-c", str(lst)], cwd=M / "chunks", capture_output=True)
    ok = (hashlib.sha256(lst.read_bytes()).hexdigest() == r["hash_list_sha256"] and lines == listed
          and c.returncode == 0 and r["spot_sha256sum_c"] == "OK")
    return ok, (f"hash list {r['hash_list_sha256'][:12]} ({len(listed)} files): same file set as the store "
                f"{lines == listed}, local sha256sum -c {'OK' if c.returncode == 0 else 'FAILED'}; backup "
                f"{r['destination']} sha256sum -c {r['spot_sha256sum_c']}")


def main():
    res = {}
    for k, f in (("a", item_a), ("b", item_b), ("c", item_c), ("d", item_d)):
        ok, note = f()
        res[k] = ok
        print(f"({k}) {'PASS' if ok else 'FAIL'}  {note}")
    sys.exit(0 if all(res.values()) else 1)


if __name__ == "__main__":
    main()

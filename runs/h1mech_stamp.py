# SPDX-License-Identifier: AGPL-3.0-or-later
"""H1 mech OpenTimestamps manifests (Will 2026-11-04, pre-read checklist (b)). Writes the text whose sha256 is stamped;
nothing else leaves the machine.

  python runs/h1mech_stamp.py seal OUT.txt
      the seal: tag h1-mech-seal (object and commit), the commit's git date, and the sha256 at the tag of the rule, the
      manifest then present, every reread/h1/mech file and every repo module the gate assembly and the read import.
  python runs/h1mech_stamp.py preread OUT.txt STORE_HASHES
      the state before the read: HEAD, the same files' sha256 at HEAD, the production manifest, and the chunk store's
      hash list (a sha256sum file over chunks/; its own sha256 is listed).
  python runs/h1mech_stamp.py check OUT.txt [REV]
      re-derive every listed path's sha256 from REV (default: the tag for a seal manifest, the listed HEAD otherwise)
      and the tag object; exit 0 only if all match.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
TAG = "h1-mech-seal"
# the gate assembly and the read import exactly these repo modules (sys.modules after importing assemble, read,
# doubleread and dryrun, 2026-11-04), plus the rest of reread/h1/mech
READ_CLOSURE = ["engine/__init__.py", "engine/contrast.py", "engine/farey.py", "engine/refs.py", "engine/rigidity.py",
                "engine/sf.py", "engine/unfold.py", "engine/verdict.py", "gates/common.py", "gates/negatives.py",
                "gates/nmin.py", "gates/power.py", "reread/h1/__init__.py", "reread/h1/arms.py", "reread/h1/config.py",
                "reread/h1/data.py", "reread/h1/strata.py"]
RULES = ["reread/H1_MECH_RULE.md", "reread/H1_MECH_PLAN.md"]
MANIFEST = "reread/results/H1/mech/MECH_JOBS.json"


def git(*a):
    return subprocess.run(["git", *a], cwd=R, capture_output=True, check=True).stdout


def blob_sha(rev, path):
    return hashlib.sha256(git("show", f"{rev}:{path}")).hexdigest()


def paths(rev):
    mech = [p for p in git("ls-tree", "-r", "--name-only", rev, "reread/h1/mech").decode().split()
            if "/tests/" not in p and "__pycache__" not in p]
    return RULES + [MANIFEST] + sorted(set(mech)) + READ_CLOSURE


def body(rev, header):
    out = [header, ""]
    for p in paths(rev):
        out += [f"  {p}", f"      sha256 {blob_sha(rev, p)}"]
    return out


def main():
    mode, out = sys.argv[1], Path(sys.argv[2])
    if mode == "seal":
        obj = git("rev-parse", TAG).decode().strip()
        com = git("rev-parse", f"{TAG}^{{commit}}").decode().strip()
        date = git("show", "-s", "--format=%ci", com).decode().strip()
        txt = [
            "ARSv2 H1 mechanistic report: seal timestamp manifest (OpenTimestamps; Will 2026-11-04, pre-read checklist (b)).",
            "Only this file's sha256 is submitted to the OpenTimestamps calendars; the receipt is this file + '.ots'.",
            "Order: seal (git) -> this stamp -> Bitcoin attestation verified on blockstream.info and mempool.space ->",
            "pre-read stamp attested -> gate assembly -> sequential double read -> cmp -> verdicts.",
            "Disclosure: the seal commit was written 2026-10-31 and stamped only now; the tag object was created at",
            "stamping time. The manifest listed is the one present at the seal (pre-M4, later replaced in 46a75fb); the",
            "production manifest, Corrections M5-M10 and the chunk store are pinned by the separate pre-read stamp.",
            "",
            "repo        ARSv2 (local, branch main)",
            f"tag {TAG}   object {obj}",
            f"            on commit {com}",
            f"            commit date {date}",
        ]
        txt += body(com, "files at the seal commit:")
    elif mode == "preread":
        store = Path(sys.argv[3])
        head = git("rev-parse", "HEAD").decode().strip()
        date = git("show", "-s", "--format=%ci", head).decode().strip()
        n = sum(1 for _ in store.open())
        txt = [
            "ARSv2 H1 mechanistic report: pre-read timestamp manifest (OpenTimestamps; Will 2026-11-04).",
            "Only this file's sha256 is submitted; the receipt is this file + '.ots'. Pins the state the read will use:",
            "the commit after Corrections M5-M10, the production manifest, and the chunk store (replicates only).",
            "",
            "repo        ARSv2 (local, branch main)",
            f"seal        tag {TAG} object {git('rev-parse', TAG).decode().strip()}",
            f"HEAD        commit {head}",
            f"            commit date {date}",
            f"chunk store hash list {store.name}: {n} lines (sha256sum format, paths relative to chunks/)",
            f"            sha256 {hashlib.sha256(store.read_bytes()).hexdigest()}",
        ]
        txt += body(head, "files at HEAD:")
    elif mode == "check":
        man = out.read_text()
        rev = sys.argv[3] if len(sys.argv) > 3 else (TAG if "pre-read timestamp manifest" not in man.splitlines()[0]
                                                    else re.search(r"HEAD\s+commit ([0-9a-f]{40})", man).group(1))
        pairs = re.findall(r"^  (\S+)\n      sha256 ([0-9a-f]{64})$", man, re.M)
        bad = [p for p, h in pairs if blob_sha(rev, p) != h]
        tag_ok = re.search(r"object ([0-9a-f]{40})", man).group(1) == git("rev-parse", TAG).decode().strip()
        print(f"{len(pairs)} paths at {rev}: {len(pairs) - len(bad)} match; mismatches {bad}; tag object matches: {tag_ok}")
        sys.exit(0 if pairs and not bad and tag_ok else 1)
    else:
        sys.exit(f"unknown mode {mode}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(txt) + "\n")
    print(out, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()

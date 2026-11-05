# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify an H1 mech OpenTimestamps receipt without a local Bitcoin node (Will 2026-11-04; DECISIONS.md 2026-11-04).
Adapted from specarith/cs4/verify_prestamp.py.

  python runs/h1mech_ots_verify.py reread/timestamps/<STAMP>.txt [--upgrade]

`ots verify` needs bitcoind, so the same comparison is done by hand. `ots info` replays the receipt's operations from
the manifest's sha256 to each Bitcoin merkle root. Each root must equal the block header's merkle root as served by two
independent explorers (blockstream.info, mempool.space), at the same height and block hash.
Also: the receipt commits to the manifest's sha256, and every path listed in the manifest re-derives from git
(`runs/h1mech_stamp.py check`), with the tag object as listed.
Writes <STAMP>_VERIFY.json next to the manifest. Exit 0 only if at least one Bitcoin attestation verifies on both
explorers, every attestation present matches, and the manifest checks hold.
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

R = Path(__file__).resolve().parents[1]
OTS = os.path.expanduser("~/.local/ots-venv/bin/ots")
PY = "/home/combust/fmexplorer/bin/python3"
EXPLORERS = ("https://blockstream.info/api", "https://mempool.space/api")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ots-merkle-check"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def main():
    manifest = Path(sys.argv[1]).resolve()
    receipt = Path(str(manifest) + ".ots")
    if "--upgrade" in sys.argv:
        u = subprocess.run([OTS, "upgrade", str(receipt)], capture_output=True, text=True)
        print((u.stdout + u.stderr).strip())
    info = subprocess.run([OTS, "info", str(receipt)], capture_output=True, text=True, check=True).stdout
    digest = re.search(r"File sha256 hash: ([0-9a-f]{64})", info).group(1)
    roots = re.findall(r"BitcoinBlockHeaderAttestation\((\d+)\)\s*\n\s*# Bitcoin block merkle root ([0-9a-f]{64})", info)
    calendars = re.findall(r"PendingAttestation\('([^']+)'\)", info)
    att = []
    for h, root in roots:
        rec = dict(height=int(h), merkle_root=root, explorers={})
        for api in EXPLORERS:
            bh = get(f"{api}/block-height/{h}").strip()
            b = json.loads(get(f"{api}/block/{bh}"))
            rec["explorers"][api.split("/")[2]] = dict(
                block_hash=bh, merkle_root=b["merkle_root"], height=b["height"],
                time_utc=datetime.datetime.fromtimestamp(b["timestamp"], datetime.timezone.utc).isoformat())
        e = list(rec["explorers"].values())
        rec["verified"] = all(x["merkle_root"] == root and x["height"] == int(h) for x in e) and \
            len({x["block_hash"] for x in e}) == 1
        rec["block_hash"], rec["time_utc"] = e[0]["block_hash"], e[0]["time_utc"]
        att.append(rec)
    chk = subprocess.run([PY, str(R / "runs/h1mech_stamp.py"), "check", str(manifest)], capture_output=True, text=True)
    ok = dict(receipt_commits_to_manifest=digest == sha(manifest), manifest_rederives_from_git=chk.returncode == 0,
              bitcoin_attested=len(att) >= 1, all_attestations_verify=bool(att) and all(a["verified"] for a in att))
    earliest = min(att, key=lambda a: a["height"]) if att else None
    out = dict(manifest=str(manifest.relative_to(R)), manifest_sha256=sha(manifest),
               receipt=str(receipt.relative_to(R)), receipt_sha256=sha(receipt),
               manifest_check=chk.stdout.strip(), attestations=sorted(att, key=lambda a: a["height"]),
               calendars_pending=calendars,
               earliest=dict(height=earliest["height"], block_hash=earliest["block_hash"], time_utc=earliest["time_utc"])
               if earliest else None,
               method="ots info merkle roots vs block headers from two explorers (no local Bitcoin node for ots verify)",
               checked_at=datetime.datetime.now().astimezone().isoformat(timespec="seconds"), checks=ok)
    (manifest.parent / (manifest.stem + "_VERIFY.json")).write_text(json.dumps(out, indent=1) + "\n")
    for a in out["attestations"]:
        print(f"block {a['height']} {a['block_hash'][:20]}… {a['time_utc']}  merkle root matches both explorers: "
              f"{a['verified']}")
    print("calendars pending:", calendars)
    print(json.dumps(ok))
    sys.exit(0 if all(ok.values()) else 1)


if __name__ == "__main__":
    main()

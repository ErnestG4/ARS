# SPDX-License-Identifier: AGPL-3.0-or-later
"""Diff guard (Will, 2026-11-04, definition verbatim): "before a new code hash is accepted, show the diff from the
pinned commit to the new commit across all hashed files. Confirm it is exactly the intended lines, with nothing
uncommitted, and quote it in the correction record. Both old and new hashes stay accepted."

For a stamp manifest (lines "<path>" then "sha256 <hex>", as timestamps/*_SEAL_STAMP_*.txt) and its pinned commit:
1. every hashed path's blob at the pinned commit has the manifest's sha256 (the pin is the right commit);
2. the diff from the pinned commit to NEW (default HEAD) across all hashed paths, printed in full (git diff), with
   the per-path old and new sha256 for each path that changed;
3. nothing uncommitted in any hashed path (git status --porcelain; staged or unstaged).
The human step, confirming that the printed diff is exactly the intended lines, stays with the reader. This prints
what must be quoted.
Exit 0 iff (1) and (3) hold. (2) is shown, not judged.
    python diff_guard.py MANIFEST PINNED_REF [NEW_REF]
"""
import hashlib, re, subprocess, sys


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, check=True).stdout


def main(manifest, pinned, new="HEAD"):
    txt = open(manifest, encoding="utf-8").read()
    entries = re.findall(r"(specarith/\S+)\s+sha256 ([0-9a-f]{64})", txt)
    assert entries, "no hashed paths found in the manifest"
    top = git("rev-parse", "--show-toplevel").decode().strip()
    pin = git("rev-parse", pinned + "^{commit}").decode().strip()
    nw = git("rev-parse", new + "^{commit}").decode().strip()
    print(f"manifest {manifest}: {len(entries)} hashed paths; pinned {pinned} = {pin[:8]}; new {new} = {nw[:8]}")
    ok = True
    changed = []
    for path, h in entries:
        old = hashlib.sha256(git("show", f"{pin}:{path}")).hexdigest()
        if old != h:
            ok = False
            print(f"FAIL pin: {path} at {pin[:8]} is {old[:8]}, manifest says {h[:8]}")
        try:
            nb = git("show", f"{nw}:{path}")
            newh = hashlib.sha256(nb).hexdigest()
        except subprocess.CalledProcessError:
            newh = "(absent)"
        if newh != old:
            changed.append((path, old, newh))
    print(("ok   " if ok else "FAIL ") + "every hashed path's blob at the pinned commit matches the manifest")
    paths = [p for p, _ in entries]
    diff = git("-C", top, "diff", pin, nw, "--", *paths).decode()
    print(f"changed hashed paths, {pin[:8]} -> {nw[:8]}: {len(changed)}")
    for p, o, n in changed:
        print(f"  {p}: {o[:16]} -> {n[:16]}")
    print("---- git diff " + pin[:8] + " " + nw[:8] + " -- <hashed paths> ----")
    print(diff if diff else "(empty)")
    print("---- end diff ----")
    st = git("-C", top, "status", "--porcelain", "--", *paths).decode()
    unc = not st.strip()
    print(("ok   " if unc else "FAIL ") + "nothing uncommitted in any hashed path" + ("" if unc else ":\n" + st))
    ok &= unc
    print("DIFF GUARD", "OK" if ok else "BAD")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

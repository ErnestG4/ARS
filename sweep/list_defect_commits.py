# SPDX-License-Identifier: AGPL-3.0-or-later
"""Task 0b step 1 — list every legacy commit whose message reports a defect.

SELECTION RULE (committed before this script is first run; it decides which commits the sweep examines):

1. Universe: every commit reachable from any non-tag ref of the legacy repo (`git log --all` minus tags:
   local heads, origin remotes, refs/original, refs/pre-migration, refs/archive, worktree HEADs). The
   repo carries rewritten copies of the same commit (the 2026-06-03 scrub and the 2026-09-21 email
   normalisation), so commits are DEDUPED by (author date, ISO strict) + (message with trailer lines
   removed: any `Co-Authored-By:` trailer, any `<tool>-Session:` trailer and any "Generated with [tool]" line). AMENDED 2026-10-16 before any
   sweep result existed: the first run keyed on the full message and left 2,876 rows against 1,849
   (date, subject) groups; the duplicates differed only by trailers the rewrite stripped (Co-Authored-By in
   1,023 groups, the session trailer in 335 more). With both stripped: 1,852 deduped commits.
   Each deduped
   row keeps one canonical hash, preferring in order: reachable from refs/remotes/origin/*, then
   refs/heads/*, then anything else. All other hashes are kept as aliases.
2. Keyword screen on the FULL message (subject + body), case-insensitive, whole-word, regex KEYWORDS
   below. It is recall-oriented: it over-selects on purpose. Whether a selected commit actually reports
   a code defect is decided in step 2 (classification), not here.
   Deliberately EXCLUDED words, with reasons: "artifact/artefact" (in this repo it means a banked output
   file far more often than an instrument artefact), "error" (error model / error bar), "fail/FAIL"
   (FAIL-as-sealed is a verdict, not a defect).
3. Output: sweep/defect_commits.tsv, one row per deduped matching commit, sorted by author date:
   canonical_hash, author_date, matched_keywords, subject, aliases.
   Plus sweep/defect_commits.meta.json with counts and the legacy repo HEADs read.

Reads the legacy repo with `git` only (read-only). Usage:
    /home/combust/fmexplorer/bin/python3 sweep/list_defect_commits.py [LEGACY_REPO]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

LEGACY = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/combust/fmexplorer/criticality_tool")
OUT = Path(__file__).resolve().parent

KEYWORDS = re.compile(
    r"\b(bugs?|buggy|fix|fixes|fixed|fixing|repair|repairs|repaired|retract|retracts|retracted|retraction"
    r"|erratum|errata|withdraw|withdraws|withdrawn|withdrew|pathology|pathological|defect|defects|defective"
    r"|wrong|corrected|correction|corrects|regression|broken|broke|mistake|mistaken|miscomputed|misread"
    r"|invalid|invalidated|void|voided|supersedes?|superseded)\b",
    re.IGNORECASE,
)


# Generic since 2026-11-05 (Will): no product name. On all 4,973 legacy commit messages it strips exactly what the
# 2026-10-16 pattern stripped (1,889 messages; 0 differ), so every dedupe key and the banked step-1 output are unchanged.
TRAILER = re.compile(r"^(Co-Authored-By:.*|[A-Za-z][\w-]*-Session:.*|.*Generated with \[[^\]]+\].*)$\n?", re.IGNORECASE | re.MULTILINE)


def git(*args):
    return subprocess.run(["git", "-C", str(LEGACY), *args], check=True,
                          capture_output=True, text=True).stdout


def reachable(ref_glob):
    out = git("log", "--format=%H", f"--glob={ref_glob}")
    return set(out.split())


def main():
    origin = reachable("refs/remotes/origin/*")
    heads = reachable("refs/heads/*")
    refs = [r for r in git("for-each-ref", "--format=%(refname)").split() if not r.startswith("refs/tags/")]
    # NUL-separated records: hash, author date, full message
    raw = git("log", "--format=%H%x1f%ad%x1f%B%x1e", "--date=iso-strict", *refs)
    groups = {}
    for rec in raw.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        h, date, msg = rec.split("\x1f", 2)
        msg = TRAILER.sub("", msg).strip()
        groups.setdefault((date, msg), []).append(h)

    def rank(h):
        return 0 if h in origin else (1 if h in heads else 2)

    rows = []
    for (date, msg), hashes in groups.items():
        hits = sorted({m.lower() for m in KEYWORDS.findall(msg)})
        if not hits:
            continue
        hashes = sorted(set(hashes), key=lambda h: (rank(h), h))
        subject = msg.splitlines()[0].replace("\t", " ")
        rows.append((date, hashes[0], ",".join(hits), subject, ",".join(h[:12] for h in hashes[1:])))
    rows.sort()
    with open(OUT / "defect_commits.tsv", "w") as f:
        f.write("canonical_hash\tauthor_date\tmatched_keywords\tsubject\taliases\n")
        for date, h, kw, subj, al in rows:
            f.write(f"{h}\t{date}\t{kw}\t{subj}\t{al}\n")
    meta = dict(
        legacy_repo=str(LEGACY),
        refs_read=len(refs),
        ref_tips={r: git("rev-parse", r).strip() for r in refs},
        commits_raw=sum(len(v) for v in groups.values()),
        commits_deduped=len(groups),
        commits_selected=len(rows),
        selected_reachable_from_origin=sum(1 for r in rows if r[1] in origin),
    )
    (OUT / "defect_commits.meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in meta.items() if k != "ref_tips"}))


if __name__ == "__main__":
    main()

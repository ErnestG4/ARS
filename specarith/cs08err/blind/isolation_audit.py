#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Isolation audit of the blind re-derivation agents (2026-11-14; Will: "confirm the blind re-derivation agent never
saw the preprint"). It reads each agent's transcript (kept outside the repo: it carries the session's system context)
and writes only its tool calls, abbreviated, plus flags:
- web: any WebSearch / WebFetch / Exa / fetch tool;
- outside: any absolute path outside the agent's own blind directory (other than the interpreter);
- preprint: any mention of zenodo, monteiro, the literature cache or a URL in a tool input.
  isolation_audit.py OUT TRANSCRIPT_E1 TRANSCRIPT_E2
  isolation_audit.py --selftest     red path: synthetic transcripts with a web call, an outside path, a Zenodo URL
"""
import hashlib
import json
import re
import sys

ALLOWED = ("/home/combust/tmp/claude/cs08blind/", "/home/combust/fmexplorer/bin/", "/tmp/claude-1000/")


def audit(path):
    calls, first, t0, t1 = [], None, None, None
    for line in open(path):
        r = json.loads(line)
        t0 = t0 or r.get("timestamp")
        t1 = r.get("timestamp") or t1
        c = r.get("message", {}).get("content")
        if first is None and r.get("type") == "user":
            first = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict))
        if isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    calls.append((x["name"], json.dumps(x.get("input", {}), ensure_ascii=False)))
    m = re.search(r"/home/combust/tmp/claude/cs08blind/\w+/", first or "")
    own = m.group(0) if m else None
    web = [n for n, _ in calls if re.search(r"web|fetch|exa", n, re.I)]
    outside = sorted({p for _, s in calls for p in re.findall(r"(/(?:home|tmp|mnt|usr|etc)/[\w./~-]+)", s)
                      if not (own and p.startswith(own)) and not p.startswith(ALLOWED)})
    pre = [n for n, s in calls if re.search(r"zenodo|monteiro|lit_cache|https?://", s, re.I)]
    return dict(transcript_sha256=hashlib.sha256(open(path, "rb").read()).hexdigest(), own_dir=own, start=t0, end=t1,
                n_tool_calls=len(calls), tools=sorted({n for n, _ in calls}), web_calls=len(web),
                paths_outside_own_dir=outside, preprint_or_url_mentions=len(pre),
                calls=[dict(tool=n, input=s[:160]) for n, s in calls])


def main(out, e1, e2):
    res = dict(e1=audit(e1), e2=audit(e2))
    res["isolated"] = all(r["web_calls"] == 0 and not r["paths_outside_own_dir"] and r["preprint_or_url_mentions"] == 0
                          for r in (res["e1"], res["e2"]))
    blob = json.dumps(res, indent=1, ensure_ascii=False)
    assert "@" not in blob, "an address-like string reached the audit output"
    open(out, "w").write(blob)
    for k in ("e1", "e2"):
        r = res[k]
        print(k, r["own_dir"], "calls", r["n_tool_calls"], r["tools"], "web", r["web_calls"], "outside",
              r["paths_outside_own_dir"], "preprint/url", r["preprint_or_url_mentions"], r["start"], "->", r["end"])
    print("isolated:", res["isolated"])
    return 0 if res["isolated"] else 1


def selftest():
    import os
    import tempfile
    d = tempfile.mkdtemp(prefix="isoaudit_")
    head = {"type": "user", "timestamp": "t", "message": {"content": "task in /home/combust/tmp/claude/cs08blind/e1/"}}
    bad = {"WebFetch": {"url": "https://example.org"}, "Read": {"file_path": "/home/combust/specarith_lit_cache/x.pdf"},
           "Bash": {"command": "echo zenodo"}}
    fails = 0
    for name, inp in [("clean", None)] + list(bad.items()):
        f = os.path.join(d, name + ".jsonl")
        with open(f, "w") as fh:
            fh.write(json.dumps(head) + "\n")
            call = {"type": "tool_use", "name": name if inp else "Bash",
                    "input": inp or {"command": "ls /home/combust/tmp/claude/cs08blind/e1/"}}
            fh.write(json.dumps({"type": "assistant", "timestamp": "t", "message": {"content": [call]}}) + "\n")
        r = audit(f)
        flagged = r["web_calls"] > 0 or bool(r["paths_outside_own_dir"]) or r["preprint_or_url_mentions"] > 0
        ok = flagged == (inp is not None)
        fails += not ok
        print("selftest %-8s flagged %s %s" % (name, flagged, "ok" if ok else "WRONG"))
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    sys.exit(main(*sys.argv[1:4]))

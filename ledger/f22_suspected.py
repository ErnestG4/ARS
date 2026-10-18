"""F22-suspected flag (Will, round 57; DECISIONS.md 2026-10-18). Applied by build.py after the claim flags.

Rule. Every claim with a TRACED code dependency under rigidgate/ or lcap/ carries the flag 'F22_suspected',
"F22-suspected (untestable at the frozen commit)", at SESSION grade. Traced = a dep row of kind script, function,
statistic, calibrator, threshold or unfolding whose ref is a .py file under those directories (any grade), and
not a census row's "cited by the document (not traced)" dep. A claim whose only rigidgate/ or lcap/ dependency is
a data file or a document is not traced through the code and is not flagged.

Clearing rule (deterministic; the flag stays until a test clears it). CLEAR_SITES = every F22 SHAPE row at the
pinned blob whose path is under rigidgate/ or lcap/ (sweep/anchoring/dispositions_F22.jsonl). The flag is lifted
from every flagged claim iff, in sweep/anchoring/t22/_SUMMARY.json, each CLEAR_SITES entry
  - was graded under the recalibrated rule (field 'rule' starts with 'A9.4'),
  - reads WITHIN_NULL (not RED, VOID, UNTESTABLE or ERROR), and
  - has import_audit == 'clean' with a frozen-commit audit (field 'frozen_audit' true).
Anything else keeps the flag. A RED also raises F22_anchoring through claim_site (f22_import.py), as before.
"""
import json
from pathlib import Path

FLAG = "F22_suspected"
DIRS = ("rigidgate/", "lcap/")
CODE_KINDS = ("script", "function", "statistic", "calibrator", "threshold", "unfolding")
EFFECT = "F22-suspected (untestable at the frozen commit)"


def clear_sites(root):
    out = []
    for line in open(Path(root) / "sweep/anchoring/dispositions_F22.jsonl"):
        r = json.loads(line)
        if r["disposition"] == "SHAPE" and r["on_main"] and r["path"].startswith(DIRS):
            out.append(f"F22:{r['path']}:{r['blob']}#{r['enclosing']}")
    if not out:
        raise ValueError("F22_suspected: no F22 SHAPE site at the pin under rigidgate/ or lcap/ (fail closed)")
    return sorted(out)


def site_clears(s):
    return (s is not None and str(s.get("rule", "")).startswith("A9.4") and s.get("result") == "WITHIN_NULL"
            and s.get("import_audit") == "clean" and s.get("frozen_audit") is True)


def claims(cur):
    rows = cur.execute("SELECT DISTINCT claim_id, ref FROM dep WHERE kind IN (%s) AND COALESCE(note, '') NOT LIKE "
                       "'%%cited by the document (not traced)%%'" % ",".join("?" * len(CODE_KINDS)),
                       CODE_KINDS).fetchall()
    out = {}
    for cid, ref in rows:
        path = ref.split(":")[0]
        if path.startswith(DIRS) and path.endswith(".py"):
            out.setdefault(cid, []).append(ref)
    return out


def apply(con, root):
    """Insert the flag rows; returns (flagged claim ids, cleared?, per-site state)."""
    cur = con.cursor()
    sites = clear_sites(root)
    summ = json.load(open(Path(root) / "sweep/anchoring/t22/_SUMMARY.json"))
    state = {sid: (summ.get(sid) or {}).get("result") for sid in sites}
    rules = {sid: (summ.get(sid) or {}).get("rule", "A9.3") for sid in sites}
    cleared = all(site_clears(summ.get(sid)) for sid in sites)
    cl = claims(cur)
    if not cleared:
        ev = "sweep/anchoring/t22/_SUMMARY.json#" + ",".join(sites)
        why = "; ".join(f"{sid.split(':', 1)[1]}: {state[sid]} ({rules[sid]})" for sid in sites)
        for cid, refs in sorted(cl.items()):
            con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                        (cid, FLAG, ev, "SESSION",
                         f"{EFFECT}; traced through {', '.join(sorted(set(refs)))[:200]}; clearing sites: {why}"))
    return sorted(cl), cleared, state

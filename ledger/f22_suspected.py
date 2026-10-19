"""F22-suspected flag (Will, rounds 57 and 59; DECISIONS.md 2026-10-18; PATTERNS.md A9.5). Applied by build.py.

Round 59 (A9.5, step 2). The round-57 clearance (dcaaa43: three rigidgate/lcap sites WITHIN_NULL under A9.4 on
GUE at n = 1,600) does not count as cleared. The flag 'F22_suspected' (SESSION) is raised on:
  - every claim that depends on one of the 39 T22 entries: sweep/anchoring/r59/scope.json (claim_site LINK,
    TRACED or CITED through the static reference closure over the pinned tree; sweep/anchoring/r59_scope.py);
  - the nine claims with a traced code dependency under rigidgate/ or lcap/ (the round-57 rule, unchanged:
    a dep row of kind script, function, statistic, calibrator, threshold or unfolding whose ref is a .py file under
    those directories, not a census "cited by the document (not traced)" row);
  - the six claims whose F22_anchoring was lifted in dcaaa43 (SIX).
Clearing rule (A9.5, step 5; per claim). The flag is lifted from a claim only if
sweep/anchoring/r59/clearing.json exists and records "lift": true for it (every rerun-required inventory row run
at its n and every window length; the positive control powered there; the site WITHIN_NULL). No file, no entry,
or anything else: the flag stays (fail closed). A cell that read RED raises F22_anchoring (TEST) on the claims in
clearing.json's "raise_anchoring" list, with the cell as evidence.
"""
import json
from pathlib import Path

FLAG = "F22_suspected"
DIRS = ("rigidgate/", "lcap/")
CODE_KINDS = ("script", "function", "statistic", "calibrator", "threshold", "unfolding")
EFFECT = ("F22-suspected (round 59): the round-57 clearance (GUE, n = 1,600) does not cover the inputs and sample "
          "sizes this claim used, and no positive control has shown power there")
SIX = ("ALLEN_PERCELL_COHERE_POP_FRAGMENT", "BRIDGE_TRANSITIONS_GLUE", "FM_PAIRWISE_HOLONOMY_NOT_BOUND",
       "PREAMBLE_PLL_BANK_UNUSED", "RECON_PRINCIPLE_MARGINAL_NOT_CLASS", "V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS")


def nine(cur):
    """Round-57 rule: claims with a traced code dependency under rigidgate/ or lcap/."""
    rows = cur.execute("SELECT DISTINCT claim_id, ref FROM dep WHERE kind IN (%s) AND COALESCE(note, '') NOT LIKE "
                       "'%%cited by the document (not traced)%%'" % ",".join("?" * len(CODE_KINDS)),
                       CODE_KINDS).fetchall()
    out = {}
    for cid, ref in rows:
        path = ref.split(":")[0]
        if path.startswith(DIRS) and path.endswith(".py"):
            out.setdefault(cid, []).append(ref)
    return out


def scope(cur, root):
    """{claim: reason fragment} for every claim in the round-59 scope (fails closed on a missing scope file)."""
    sc = json.load(open(Path(root) / "sweep/anchoring/r59/scope.json"))
    out = {}
    for cid, ents in sc["claims"].items():
        hows = sorted({h for v in ents.values() for h in v})
        out[cid] = f"depends on {len(ents)} T22 entr{'y' if len(ents) == 1 else 'ies'} ({'/'.join(hows)}): " + \
                   ", ".join(sorted(ents))[:240]
    for cid, refs in nine(cur).items():
        out[cid] = (out[cid] + "; " if cid in out else "") + "rigidgate/lcap trace: " + ", ".join(sorted(set(refs)))[:160]
    for cid in SIX:
        out[cid] = (out[cid] + "; " if cid in out else "") + "F22_anchoring lifted in dcaaa43 (round 57)"
    known = {r[0] for r in cur.execute("SELECT id FROM claim")}
    missing = sorted(set(out) - known)
    if missing:
        raise ValueError(f"F22_suspected scope names claims not in the ledger: {missing}")
    return out


def apply(con, root):
    """Insert the flag rows; returns (scope claim ids, lifted claim ids, anchoring raises)."""
    cur = con.cursor()
    sc = scope(cur, root)
    cp = Path(root) / "sweep/anchoring/r59/clearing.json"
    clearing = json.load(open(cp)) if cp.exists() else {"claims": {}, "raise_anchoring": []}
    lifted = sorted(cid for cid in sc if (clearing["claims"].get(cid) or {}).get("lift") is True)
    for cid, why in sorted(sc.items()):
        if cid in lifted:
            continue
        state = (clearing["claims"].get(cid) or {}).get("why", "no round-59 clearing record")
        con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                    (cid, FLAG, "sweep/anchoring/r59/scope.json", "SESSION", f"{EFFECT}; {why}; clearing: {state}"[:900]))
    raised = []
    for r in clearing.get("raise_anchoring", []):
        con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                    (r["claim"], "F22_anchoring", f"sweep/anchoring/r59/clearing.json#{r['cell']}", "TEST",
                     f"[F22, round 59 rerun RED] {r['why']}"[:600]))
        raised.append(r["claim"])
    return sorted(sc), lifted, sorted(set(raised))


TASK3 = "F22_task3_trace"


def apply_task3(con, root):
    """Round 59 (A9.5 step 2, after the step-3 inventory): a Task 3 trace obligation, flag F22_task3_trace (SESSION),
    on every claim whose inventory has a row on its run path where a tagged lattice-sensitive site ran on a rigid
    input (ZETA, RMT, LATTICE, CHAIN, SUBPOISSON or UNCLEAR). A work item, not a defect finding: not a brief flag,
    so it sets no status. Fails closed if an entry's pinned site group has no tag record."""
    root = Path(root)
    sc = json.load(open(root / "sweep/anchoring/r59/scope.json"))
    tags = json.load(open(root / "sweep/anchoring/r59/tags.json"))
    tagged = {}
    for key, (path, fn) in sc["targets"].items():
        rec = [v for sid, v in tags.items() if v["on_main"] and sid.split(":", 1)[1].split(":")[0] == path
               and sid.endswith("#" + fn)]
        if not rec:
            raise ValueError(f"F22_task3_trace: no tag record for {key} ({path}#{fn})")
        tagged[key] = any(v["tagged"] for v in rec)
    per = {}
    for line in open(root / "sweep/anchoring/r59/inventory.jsonl"):
        r = json.loads(line)
        if r["entry"] and r["rigid"] and not r["not_on_path"] and tagged.get(r["entry"]):
            per.setdefault(r["claim"], []).append(r)
    for cid, rs in sorted(per.items()):
        ns = [v for r in rs for v in r["n_points"]]
        ents = sorted({r["entry"] for r in rs})
        classes = sorted({r["class"] for r in rs})
        eff = (f"Task 3 trace (round 59): ran lattice-sensitive shape(s) {', '.join(ents)} on rigid input(s) "
               f"[{', '.join(classes)}], {len(rs)} inventory row(s), n "
               f"{(str(min(ns)) + '-' + str(max(ns))) if ns else 'unknown'}")
        con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                    (cid, TASK3, "sweep/anchoring/r59/inventory.jsonl#" + ",".join(r["row_id"] for r in rs)[:400],
                     "SESSION", eff[:900]))
    return sorted(per)

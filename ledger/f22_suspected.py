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
Round 61 (DECISIONS.md 2026-10-19; no further compute). apply_r61 marks every round-59 scope claim (101 kept, 11 not
lifted by input class) "superseded by Task 3 (engine v2, G1b)" (flag F22_superseded_task3) while F22_suspected stays;
apply_audit_incomplete marks "audit-incomplete" the claims whose rigidgate/lcap generators imported from the live
tree (flag audit_incomplete). Neither is a brief flag.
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


R61 = "F22_superseded_task3"
R61_EFFECT = ("superseded by Task 3 (engine v2, G1b) (Will, round 61; DECISIONS.md 2026-10-19): F22_suspected stays "
              "and is not cleared; no further compute; no claim's status depends on clearing it")
R61_COUNTS = {"kept": 101, "not_lifted_by_class": 11}     # the round-61 ruling names these counts


def apply_r61(con, root, scope_ids):
    """Round 61 (DECISIONS.md 2026-10-19): Will's disposition of the round-59 tally. Every claim in
    sweep/anchoring/r59/clearing_summary.json's 'kept' (101) and 'not_lifted_by_class' (11) lists keeps F22_suspected
    and gets the flag F22_superseded_task3 (SESSION). Not a brief flag: no status changes. Fails closed if the counts
    differ from the ruling's, the lists overlap, their union is not the round-59 scope, a name is not a ledger claim,
    or a name does not carry F22_suspected."""
    sm = json.load(open(Path(root) / "sweep/anchoring/r59/clearing_summary.json"))
    lists = {k: list(sm[k]) for k in R61_COUNTS}
    for k, n in R61_COUNTS.items():
        if len(lists[k]) != n or len(set(lists[k])) != n:
            raise ValueError(f"round 61: clearing_summary '{k}' has {len(lists[k])} names, the ruling says {n}")
    if sm.get("lifted"):
        raise ValueError(f"round 61: clearing_summary lists lifted claims {sm['lifted']}; the ruling assumes none")
    a, b = set(lists["kept"]), set(lists["not_lifted_by_class"])
    if a & b:
        raise ValueError(f"round 61: names in both lists: {sorted(a & b)}")
    if (a | b) != set(scope_ids):
        raise ValueError(f"round 61: lists differ from the round-59 scope: {sorted((a | b) ^ set(scope_ids))}")
    cur = con.cursor()
    for cid in sorted(a | b):
        if not cur.execute("SELECT 1 FROM claim WHERE id = ?", (cid,)).fetchone():
            raise ValueError(f"round 61: {cid} is not a ledger claim")
        if not cur.execute("SELECT 1 FROM flag WHERE claim_id = ? AND flag = ?", (cid, FLAG)).fetchone():
            raise ValueError(f"round 61: {cid} does not carry {FLAG}")
        k = "kept" if cid in a else "not_lifted_by_class"
        why = ("round-59 clearing: kept suspected (unrun or unpowered cells)" if k == "kept" else
               "round-59 clearing: no inventory row needs a rerun; one of the 11 listed by name in round 61")
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, R61, f"DECISIONS.md#2026-10-19-round-61; sweep/anchoring/r59/clearing_summary.json#{k}",
                     "SESSION", f"{R61_EFFECT}; {why}"))
    return sorted(a), sorted(b)


AUDIT = "audit_incomplete"
LIVE_ROOT = "/home/combust/fmexplorer/criticality_tool"


def live_tree_imports(path, pin, legacy_tree):
    """(ROOT line numbers, sys.path.insert line numbers) of a pinned file that sets ROOT to the live tree; fails closed
    if the blob cannot be read."""
    import re
    import subprocess
    p = subprocess.run(["git", "-C", legacy_tree, "show", f"{pin}:{path}"], capture_output=True, text=True)
    if p.returncode != 0:
        raise ValueError(f"audit_incomplete: cannot read {path} at the pin")
    src = p.stdout.split("\n")
    root = [i + 1 for i, l in enumerate(src) if re.match(r"\s*ROOT\s*=\s*[\"']%s[\"']" % re.escape(LIVE_ROOT), l)]
    ins = [i + 1 for i, l in enumerate(src) if "sys.path.insert" in l]
    return root, ins


def apply_audit_incomplete(con, root, pin, legacy_tree):
    """Round 61 (DECISIONS.md 2026-10-19): the rigidgate generators' live-tree imports are 'audit-incomplete', on top
    of F22_suspected. Flag audit_incomplete (SESSION) on every claim that (i) has a traced code dependency (the
    round-57 rule, nine()) on a rigidgate/ or lcap/ script that at the pin sets ROOT to the live tree and inserts
    it on sys.path, and (ii) has a FROZEN_GENERATOR row on its run path in the round-59 inventory. The code those
    claims ran was the live checkout at run time, not necessarily the pin, so the frozen-commit import audit cannot
    certify it. Not a brief flag: no status changes. Returns (marked, live-tree claims left unmarked)."""
    cur = con.cursor()
    inv = [json.loads(l) for l in open(Path(root) / "sweep/anchoring/r59/inventory.jsonl")]
    marked, unmarked = [], []
    for cid, refs in sorted(nine(cur).items()):
        live = {}
        for f in sorted({r.split(":")[0] for r in refs}):
            rl, il = live_tree_imports(f, pin, legacy_tree)
            if rl and il:
                live[f] = (rl, il)
        if not live:
            continue
        gen = [r["row_id"] for r in inv if r["claim"] == cid and not r["not_on_path"]
               and r["producer"] == "FROZEN_GENERATOR"]
        if not gen:
            unmarked.append(cid)
            continue
        if not cur.execute("SELECT 1 FROM flag WHERE claim_id = ? AND flag = ?", (cid, FLAG)).fetchone():
            raise ValueError(f"audit_incomplete: {cid} does not carry {FLAG}")
        where = "; ".join(f"{f} (ROOT line {','.join(map(str, rl))}, sys.path.insert line {','.join(map(str, il))})"
                          for f, (rl, il) in live.items())
        eff = (f"audit-incomplete (Will, round 61; DECISIONS.md 2026-10-19), on top of F22_suspected: at the pin "
               f"{where} set ROOT = {LIVE_ROOT} (the live tree) and insert it on sys.path before importing, so the code "
               f"that produced the banked numbers was the live checkout at run time, not necessarily the pin; the "
               f"frozen-commit import audit cannot certify what ran. {len(gen)} FROZEN_GENERATOR inventory row(s) on "
               f"the run path")
        ev, k = [], 0
        for g in gen:                       # whole row ids only, then a count of the rest
            if len(",".join(ev + [g])) > 380:
                break
            ev.append(g)
            k += 1
        ev = ",".join(ev) + (f",+{len(gen) - k} more" if k < len(gen) else "")
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, AUDIT, "sweep/anchoring/r59/inventory.jsonl#" + ev, "SESSION", eff[:900]))
        marked.append(cid)
    if not marked:
        raise ValueError("audit_incomplete: no claim marked; the rule found nothing (check the pin and the inventory)")
    return marked, unmarked

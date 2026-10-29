"""Build ledger/ledger.db from committed sources, then export ledger/CLAIM_LEDGER.md. Deterministic; rebuild from scratch.

Sources (all in this repo):
  ledger/schema.sql                       tables + guard triggers
  sweep/dispositions.jsonl                Task 0b sites (READER disposition)
  sweep/redpath/sites/*.json              sealed site tests (TEST grade where RED/GREEN)
  ledger/traces/*.json                    session traces (grade per row as written)
  ledger/census/*.jsonl                   reader census rows (READER), merged per ledger/census/MERGES.json
  sweep/calibrators/consumers.jsonl       semicircle-radius calibrator consumers (READER)
  sweep/anchoring/                        F22 anchoring / origin sites and T22 results (ledger/f22_import.py)
  ledger/f22_suspected.py                 F22_suspected (rounds 57, 59) over sweep/anchoring/r59/scope.json
  sweep/anchoring/r59/tags.json           round-59 lattice-sensitive tags on F22 SHAPE sites (table site_tag)
  sweep/anchoring/r59/clearing_summary.json  round 61: F22_superseded_task3 (ledger/f22_suspected.apply_r61)
  sweep/anchoring/r59/inventory.jsonl     round 61: audit_incomplete (ledger/f22_suspected.apply_audit_incomplete)
  pinned blobs in ARS_legacy_main         rounds 62-63: audit_incomplete (direct / transitive), live_tree_scan_incomplete,
                                          provenance_missing (ledger/live_tree_scan.py)
  inputs/handover/ARSV2_LEDGER_NOTE_34D.md, gates/SWEEP_34D_SIBLING.md
                                          specarith round 86: F34d half-sample / subsample-replicate flags
                                          (ledger/f34d_import.py; not brief flags, no status change)
  reread/results/                         Task 3 re-read verdicts as Will rules them (ledger/reread_import.py)
Data dependencies are hashed from the LIVE legacy working tree (gitignored data); a missing file is an error.
claim_site links a claim to every 0b site whose blob is the pinned blob of a file on the claim's traced path,
at the traced function (enclosing name), so the link is to the code the claim actually ran at the pin.
"""
import glob
import hashlib
import json
import os
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "ledger" / "ledger.db"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
LEGACY_TREE = "/home/combust/fmexplorer/ARS_legacy_main"
LIVE = "/home/combust/fmexplorer/criticality_tool"


def pin_blob(path):
    p = subprocess.run(["git", "-C", LEGACY_TREE, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
    return p.stdout.strip()[:12] if p.returncode == 0 else None


def sha256(path):
    full = Path(LIVE) / path
    if not full.exists():
        raise FileNotFoundError(f"data dependency missing from the live tree: {full}")
    h = hashlib.sha256()
    with open(full, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def site_results():
    """site key 'FAM:path:blob' -> (result, evidence file)."""
    out = {}
    for p in sorted(glob.glob(str(ROOT / "sweep/redpath/sites/*.json"))):
        name = os.path.basename(p)
        if name.startswith("_"):
            continue
        d = json.load(open(p))
        for s in d.get("sites", []):
            fam = s.split(":", 1)[0]
            res = d[fam]["result"] if isinstance(d.get(fam), dict) and "result" in d[fam] else d.get("result")
            out[s] = (res, f"sweep/redpath/sites/{name}")
    return out


def main():
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "ledger/schema.sql").read_text())
    cur = con.cursor()

    # --- sites
    res = site_results()
    # T17-self (sweep/tierB/T17_SELF_RESULTS.md): a site test whose blocked-path rerun did not reproduce the banked
    # JSON loses its TEST grade; the import needed an unpinned external module, so it is UNTESTABLE.
    t17 = ROOT / "sweep/tierB/t17_rerun.json"
    if t17.exists():
        for eid, e in json.load(open(t17))["entries"].items():
            if not e["equal"]:
                for s in json.load(open(ROOT / f"sweep/redpath/sites/{eid}.json"))["sites"]:
                    res[s] = ("UNTESTABLE", "sweep/tierB/T17_SELF_RESULTS.md")
    sites = [json.loads(l) for l in open(ROOT / "sweep/dispositions.jsonl")]
    for s in sites:
        sid = f"{s['family']}:{s['path']}:{s['blob']}"
        s["id"] = sid
        r, ev = res.get(sid, (None, None))
        grade = "TEST" if r in ("RED", "GREEN") else "READER"
        cur.execute("INSERT INTO site VALUES (?,?,?,?,?,?,?,?,?)",
                    (sid, s["family"], s["path"], s["blob"], s["disposition"], s.get("record"), r, ev, grade))
    # tier-B sites (PATTERNS.md A7; ledger/tierb_import.py). T09 drift variants get their own id suffix.
    import sys
    sys.path.insert(0, str(ROOT / "ledger"))
    import tierb_import
    tb = tierb_import.load(ROOT)
    for s in tb:
        sid = f"{s['family']}:{s['path']}:{s['blob']}" + ("#T09" if s["test_ref"].endswith("F09_drift_session.jsonl") else "")
        s["id"] = sid
        r = s["test_result"] or (f"BY_READING:{s['severity']}" if s.get("severity") else None)
        cur.execute("INSERT INTO site VALUES (?,?,?,?,?,?,?,?,?)",
                    (sid, s["family"], s["path"], s["blob"], s["disposition"], s.get("record"), r, s["test_ref"],
                     s["grade"]))
    sites = sites + tb
    # F22 anchoring / origin sites (PATTERNS.md A9; ledger/f22_import.py), one per (path, blob, enclosing)
    import f22_import
    f22 = f22_import.load(ROOT)
    for s in f22:
        cur.execute("INSERT INTO site VALUES (?,?,?,?,?,?,?,?,?)",
                    (s["id"], s["family"], s["path"], s["blob"], s["disposition"], s.get("record"), s["test_result"],
                     s["test_ref"], s["grade"]))
    sites = sites + f22
    # round 59 (PATTERNS.md A9.5): structural tags on the F22 SHAPE groups (sweep/anchoring/r59_tags.py)
    tags = json.load(open(ROOT / "sweep/anchoring/r59/tags.json"))
    f22_ids = {s["id"] for s in f22 if s["disposition"] == "SHAPE"}
    if set(tags) != f22_ids:
        raise ValueError(f"r59 tags do not cover the F22 SHAPE sites exactly: {sorted(set(tags) ^ f22_ids)[:5]}")
    for sid, t in sorted(tags.items()):
        if t["tagged"]:
            cur.execute("INSERT INTO site_tag VALUES (?,?,?,?)",
                        (sid, t["tag"], "A9.5 structural rule: (i) positional anchor '%s'; (ii) output from the cells "
                         "(%s); (iii) no full-cell offset average" % (t["anchor"], t["evidence"][:200]),
                         t["note"] or None))

    # --- claims from session traces
    traced = {}
    for p in sorted(glob.glob(str(ROOT / "ledger/traces/*.json"))):
        for c in json.load(open(p))["claims"]:
            traced[c["id"]] = c
    for cid, c in traced.items():
        deps = list(traced[c["deps_from"]]["deps"]) if c.get("deps_from") else []
        deps += c.get("deps", [])
        flags = list(traced[c["flags_from"]]["flags"]) if c.get("flags_from") else []
        flags += c.get("flags", [])
        status = c["status"]
        cur.execute("INSERT INTO claim VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (cid, c["text"], c["source"], c["legacy_status"], c.get("verdict_statistic"), c.get("scope_rule"),
                     "open" if status == "cleared" else status, c.get("status_reason"), c.get("status_grade"),
                     c.get("decided_in"), "TRACED"))
        for kind, ref, note, grade in deps:
            if kind == "data":
                note = f"{note} | sha256 {sha256(ref)} (live tree, hashed at build)".lstrip(" |")
            cur.execute("INSERT OR REPLACE INTO dep VALUES (?,?,?,?,?,?)", (cid, kind, ref, PIN, note, grade))
        for flag, evidence, grade, effect in flags:
            cur.execute("INSERT OR REPLACE INTO flag VALUES (?,?,?,?,?)", (cid, flag, evidence, grade, effect))

    # --- census rows (READER), skipping units merged into a traced or earlier claim
    merges = {}
    mp = ROOT / "ledger/census/MERGES.json"
    if mp.exists():
        merges = json.load(open(mp))          # {"<census file>#<cid>": "<ledger claim id>"}
    pending = []
    kinds = {}
    for p in sorted(glob.glob(str(ROOT / "ledger/census/*.jsonl"))):
        fname = os.path.basename(p)
        for line in open(p):
            if not line.strip():
                continue
            r = json.loads(line)
            key = f"{fname}#{r['cid']}"
            if key in merges:
                pending.append((key, merges[key], r))
                continue
            cid = r["cid"]
            kinds[cid] = r.get("kind")
            if cur.execute("SELECT 1 FROM claim WHERE id = ?", (cid,)).fetchone():
                raise ValueError(f"census id {cid} ({fname}) collides with an existing claim and has no merge entry")
            status = "open" if r.get("standing", True) else "withdrawn"
            reason = r.get("standing_reason") if not r.get("standing", True) else None
            cur.execute("INSERT INTO claim VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                        (cid, r["text"], r["source"], str(r.get("legacy_status")), r.get("statistic_stated"),
                         None, status, reason, "READER", f"census {fname}", None))
            for ref in r.get("cites", []):
                if isinstance(ref, str) and (ref.endswith(".py") or ".py:" in ref):
                    cur.execute("INSERT OR IGNORE INTO dep VALUES (?,?,?,?,?,?)",
                                (cid, "script", ref, PIN, "cited by the document (not traced)", "READER"))
    for key, tgt, r in pending:                 # second pass: every merge target must exist (fail closed)
        if not cur.execute("SELECT 1 FROM claim WHERE id = ?", (tgt,)).fetchone():
            raise ValueError(f"merge target {tgt} for {key} does not exist")
        flag = "" if r.get("standing", True) else " [this source: not standing]"
        cur.execute("UPDATE claim SET source = source || '; ' || ? WHERE id = ?", (r["source"] + flag, tgt))
        if tgt not in traced:
            for ref in r.get("cites", []):
                if isinstance(ref, str) and (ref.endswith(".py") or ".py:" in ref):
                    cur.execute("INSERT OR IGNORE INTO dep VALUES (?,?,?,?,?,?)",
                                (tgt, "script", ref, PIN, "cited by the document (not traced)", "READER"))
    unused = set(merges) - {k for k, _, _ in pending}
    if unused:
        raise ValueError(f"merge entries match no census row: {sorted(unused)}")

    # --- reader traces of census claims (READER grade whatever the file says); unknown ids fail closed
    for p in sorted(glob.glob(str(ROOT / "ledger/traces/reader/B*.json"))):
        for t in json.load(open(p))["claims"]:
            row = cur.execute("SELECT verdict_statistic FROM claim WHERE id = ?", (t["id"],)).fetchone()
            if row is None:
                raise ValueError(f"reader trace {t['id']} ({p}) matches no claim")
            stat = t.get("verdict_statistic")
            merged = (f"[code, reader] {stat}" + (f" | [stated] {row[0]}" if row[0] else "")) if stat else row[0]
            cur.execute("UPDATE claim SET verdict_statistic = ?, trace_status = ? WHERE id = ?",
                        (merged, t.get("trace_status"), t["id"]))
            for d in t.get("deps", []):
                cur.execute("INSERT OR IGNORE INTO dep VALUES (?,?,?,?,?,?)",
                            (t["id"], d[0], d[1], PIN, d[2] if len(d) > 2 else None, "READER"))
            for f in t.get("flags", []):
                cur.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                            (t["id"], f[0], f[1], "READER", f[3] if len(f) > 3 else None))

    # --- session check of reader traces: corrections, then re-grade the sampled claims (TRACE_AGREEMENT.md)
    cp = ROOT / "ledger/traces/check/CORRECTIONS.json"
    if cp.exists():
        corr = json.load(open(cp))
        for cid, old, new, why in corr["relabel"]:
            n = cur.execute("UPDATE flag SET flag = ?, effect = COALESCE(effect, '') || ' [session: ' || ? || ']' "
                            "WHERE claim_id = ? AND flag = ?", (new, why, cid, old)).rowcount
            if n == 0:
                raise ValueError(f"correction relabel matched nothing: {cid} {old}")
        for cid, flag, why in corr["remove"]:
            if cur.execute("DELETE FROM flag WHERE claim_id = ? AND flag = ?", (cid, flag)).rowcount == 0:
                raise ValueError(f"correction remove matched nothing: {cid} {flag}")
        for cid, flag, ev, why in corr["add"]:
            cur.execute("INSERT INTO flag VALUES (?,?,?,?,?)", (cid, flag, ev, "SESSION", f"[session] {why}"))
    sp = ROOT / "ledger/traces/reader/SAMPLE.json"
    if sp.exists() and (ROOT / "ledger/TRACE_AGREEMENT.md").exists():
        for cid in json.load(open(sp))["sample"]:
            cur.execute("UPDATE dep SET grade = 'SESSION', note = COALESCE(note, '') || ' [checked in trace sample]' "
                        "WHERE claim_id = ? AND kind IN ('script','function','unfolding','statistic')", (cid,))
            cur.execute("UPDATE flag SET grade = 'SESSION' WHERE claim_id = ?", (cid,))

    # --- claim_site: sites at the pinned blob of each traced function / unfolding / script dep
    by_path = {}
    for s in sites:
        by_path.setdefault(s["path"], []).append(s)
    for cid, kind, ref, dgrade in cur.execute("SELECT claim_id, kind, ref, grade FROM dep WHERE kind IN "
                                      "('function','unfolding','script')").fetchall():
        path, _, func = ref.partition(":")
        blob = pin_blob(path)
        for s in by_path.get(path, []):
            if s["blob"] != blob or s["disposition"] != "SHAPE":
                continue
            fn = func.split(".")[-1]
            encl = {e.strip() for e in (s.get("enclosing") or "").split(";")}
            module_level_f17 = s["family"] == "F17" and encl <= {"<module>", ""}   # PATTERNS.md A8
            if func and not encl & {fn, func} and not module_level_f17:
                continue
            sid = s["id"]
            con.execute("INSERT OR IGNORE INTO claim_site VALUES (?,?,?)", (cid, sid, f"on the traced path ({kind} {ref}; path traced at {dgrade} grade)"))
            if s.get("flag"):
                fired = f"[{s['fired']}] " if s["family"] == "F16" and s.get("fired") else ""
                con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                            (cid, s["flag"], f"{s['test_ref']}#{s['path']}:{s['blob']}", s["grade"],
                             f"{fired}[{'tier B ' if s['family'] != 'F22' else ''}{s['family']}"
                             f"{', ' + s['test_result'] if s.get('test_result') else ''}"
                             f"{', ' + s['severity'] if s.get('severity') else ''}] " + (s.get("reason") or "")[:300]))

    # --- calibrator-radius flags: a consumer script on a claim's dependency list (any grade)
    for line in open(ROOT / "sweep/calibrators/consumers.jsonl"):
        c = json.loads(line)
        cpath = c["consumer"].split(":")[0]
        # exact consumer (path:function) on the traced path; a bare-path consumer matches any dep in that file
        hit = ("SELECT DISTINCT claim_id FROM dep WHERE ref = ?" if ":" in c["consumer"] else
               "SELECT DISTINCT claim_id FROM dep WHERE ref = ? OR ref LIKE ? || ':%'")
        args = (c["consumer"],) if ":" in c["consumer"] else (cpath, cpath)
        for (cid,) in cur.execute(hit, args).fetchall():
            t = traced.get(cid, {})
            effect = t.get("calibrator_effect") or traced.get(t.get("deps_from"), {}).get("calibrator_effect")
            con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                        (cid, "calibrator_radius", f"sweep/calibrators/consumers.jsonl#{c['consumer']}", "READER",
                         f"{c['generator']} generator, uses {c['uses']}" + (f"; {effect}" if effect else "")))
    # --- tier-B F16 on the traced paths: session dispositions (DISPOSITIONS.tsv), reader dispositions
    # (failopen/reader/F*.tsv; every reader FAIL_OPEN was re-read by the session, failopen/AGREEMENT.md) and
    # session corrections (failopen/check/CORRECTIONS.tsv), which override a reader row. Effect is prefixed with
    # whether the branch fired on the claim's own data.
    import csv
    fo_rows = {}
    for src in [ROOT / "ledger/failopen/DISPOSITIONS.tsv"] + sorted((ROOT / "ledger/failopen/reader").glob("F*.tsv")):
        if src.exists():
            for r in csv.DictReader(open(src), delimiter="\t"):
                fo_rows[(r["ref"], r["line"])] = (r, src.relative_to(ROOT))
    cp_fo = ROOT / "ledger/failopen/check/CORRECTIONS.tsv"
    if cp_fo.exists():
        for r in csv.DictReader(open(cp_fo), delimiter="\t"):
            if (r["ref"], r["line"]) not in fo_rows:
                raise ValueError(f"fail-open correction matches no disposed hit: {r['ref']}:{r['line']}")
            r = dict(r, disposition=r["new_disposition"])
            fo_rows[(r["ref"], r["line"])] = (r, cp_fo.relative_to(ROOT))
    for (ref, line), (r, src) in sorted(fo_rows.items()):
        if r["disposition"] != "FAIL_OPEN":
            continue
        fired = "fired" if ("REACHED" in r["reason"] or "FIRED" in r["reason"]
                            or "~35-60%" in r["reason"]) else "not shown to fire"
        claims = (r["claims"].split(",") if r["claims"] not in ("all", "none")
                  else [c for (c,) in cur.execute("SELECT id FROM claim")] if r["claims"] == "all" else [])
        for cid in claims:
            cid = cid.strip()
            if cur.execute("SELECT 1 FROM claim WHERE id=?", (cid,)).fetchone():
                con.execute("INSERT OR IGNORE INTO flag VALUES (?,?,?,?,?)",
                            (cid, "F16_fail_open", f"{src}#{ref}:{line}", "SESSION", f"[{fired}] " + r["reason"][:300]))
    # --- rounds 57 and 59 (DECISIONS.md 2026-10-18; PATTERNS.md A9.5): F22_suspected on every claim in the round-59
    # scope (the 39 T22 entries' dependents, the rigidgate/lcap claims, the six formerly F22_anchoring claims) until
    # the per-claim clearing rule in ledger/f22_suspected.py lifts it
    import f22_suspected
    fs_claims, fs_lifted, fs_raised = f22_suspected.apply(con, ROOT)
    print(f"F22_suspected: {len(fs_claims)} claims in the round-59 scope; lifted {len(fs_lifted)}; "
          f"F22_anchoring raised by round-59 cells on {len(fs_raised)}")
    t3 = f22_suspected.apply_task3(con, ROOT)
    print(f"F22_task3_trace: {len(t3)} claims ran a lattice-sensitive shape on rigid input (Task 3 obligation)")
    # --- round 61 (DECISIONS.md 2026-10-19): Will's disposition of the round-59 tally (F22_superseded_task3 on the
    # 101 kept + 11 not lifted by class; F22_suspected stays) and audit_incomplete on the claims whose rigidgate/lcap
    # generators imported from the live tree. Neither is a brief flag: no status changes.
    r61_kept, r61_class = f22_suspected.apply_r61(con, ROOT, fs_claims)
    print(f"F22_superseded_task3: {len(r61_kept)} kept + {len(r61_class)} with no rerun row")
    ai, ai_left = f22_suspected.apply_audit_incomplete(con, ROOT, PIN, LEGACY_TREE)
    print(f"audit_incomplete (round 61): {len(ai)} claims; live-tree rigidgate/lcap claims with no generator row "
          f"(round 62 marks them below): {ai_left}")
    # --- round 62 (DECISIONS.md 2026-10-19): audit_incomplete on every claim whose producing scripts put a path
    # outside the frozen archive on the import path before importing (static scan of the pinned blobs,
    # ledger/live_tree_scan.py); live_tree_scan_incomplete where the scan cannot complete. Not brief flags.
    # Round 63: the scan follows transitive imports at the pinned blobs (direct and transitive hits recorded
    # separately), resolves a bare-name ref that matches exactly one pinned file (a SESSION dep row), and raises
    # provenance_missing where a producing script cannot be found.
    import live_tree_scan
    r62_files, r62_claims, r63 = live_tree_scan.apply(con, LEGACY_TREE)
    print(f"live-tree scan: {len(r62_files)} files read at the pin; audit_incomplete direct {len(r63['direct'])}, "
          f"transitive {len(r63['transitive'])} (transitive only {len(r63['transitive_only'])}); scan incomplete "
          f"{len(r63['incomplete'])}; provenance_missing {len(r63['provenance_missing'])}; bare names resolved "
          f"{len(r63['resolved'])}")
    # --- specarith round 86 (DECISIONS.md 2026-10-28, 34d note; ledger/F34D_IMPORT.md): the imported Phase 34d
    # sigma^2 / RW verdicts rest on half-sample means (NOT ESTABLISHED); the 20 x 80% subsample-seed labels and the
    # 82fac631 retraction are biased toward BL. Not brief flags: no status changes.
    import f34d_import
    f34d = f34d_import.apply(con, ROOT)
    print(f"F34d flags: {len(f34d)} rows {f34d}")
    # --- statuses from flags (brief Task 2). Scope rule: a finding-type claim (kind finding / bounded / mechanism /
    # negative) whose verdict rests only on spacing statistics is re-scoped and loses classifier-verdict status.
    # Any other open claim carrying one of the brief's flags is 'flagged'. Status grade = best grade among the
    # flags that set it. Session-traced claims keep their session status.
    BRIEF = ("joint_q_profile", "rf_physical_time", "global_mean_nonstationary", "calibrator", "calibrator_radius",
             "F16_fail_open", "tierB_F08", "tierB_F09", "tierB_F13", "tierB_F17_live_tree", "tierB_F17_silent",
             "F22_anchoring", "F22_suspected")
    order = {"TEST": 0, "SESSION": 1, "READER": 2}
    for (cid,) in cur.execute("SELECT id FROM claim WHERE status = 'open'").fetchall():
        fl = cur.execute("SELECT flag, grade FROM flag WHERE claim_id = ?", (cid,)).fetchall()
        sp = [g for f, g in fl if f == "spacing_only"]
        br = [(f, g) for f, g in fl if f in BRIEF]
        if sp and kinds.get(cid) in ("finding", "bounded", "mechanism", "negative"):
            g = min(sp, key=order.get)
            cur.execute("UPDATE claim SET status = 're-scoped', scope_rule = ?, status_reason = ?, status_grade = ?, "
                        "decided_in = 'brief Task 2 scope rule (ledger/build.py)' WHERE id = ?",
                        ("spacing-only verdict: read as 'local spacings are [class]-like'; no classifier-verdict status",
                         "spacing_only flag" + (f"; also {sorted({f for f, _ in br})}" if br else ""), g, cid))
        elif br:
            g = min((g for _, g in br), key=order.get)
            cur.execute("UPDATE claim SET status = 'flagged', status_reason = ?, status_grade = ?, "
                        "decided_in = 'brief Task 2 flags (ledger/build.py)' WHERE id = ?",
                        (f"flags: {sorted({f for f, _ in br})}", g, cid))
    # --- Will (2026-10-19, after round 63): withdrawn claims whose producing script cannot be found are split into
    # "withdrawn · provenance-missing" and left out of open-work counts. The provenance_missing flag stays on them.
    pm = [r for (r,) in cur.execute(
        "SELECT id FROM claim WHERE status = 'withdrawn' AND id IN "
        "(SELECT claim_id FROM flag WHERE flag = 'provenance_missing') ORDER BY id")]
    for cid in pm:
        cur.execute("UPDATE claim SET status = 'withdrawn · provenance-missing', "
                    "status_reason = COALESCE(status_reason || '; ', '') || 'producing script not found (provenance_missing)', "
                    "decided_in = 'Will 2026-10-19 (DECISIONS.md); ledger/build.py' WHERE id = ?", (cid,))
    open_pm = [r for (r,) in cur.execute(
        "SELECT DISTINCT claim_id FROM flag WHERE flag = 'provenance_missing' AND claim_id IN "
        "(SELECT id FROM claim WHERE status NOT LIKE 'withdrawn%') ORDER BY claim_id")]
    print(f"provenance_missing open work: {len(open_pm)} {open_pm}")
    print(f"withdrawn · provenance-missing (not open work): {len(pm)} {pm}")
    # --- Task 3 re-read verdicts (Will's rulings after each sealed re-read; ledger/reread_import.py), last status step
    import reread_import
    print(f"reread verdicts: {reread_import.apply(con, ROOT)}")
    con.commit()
    export(con)


def export(con):
    q = con.execute
    lines = ["# CLAIM_LEDGER (export of ledger/ledger.db; generated by ledger/build.py, do not edit)", "",
             f"Pin `{PIN[:12]}`. Grades: TEST (a sealed test in this repo), SESSION (traced by the main session in "
             "the pinned source; a model check), READER (subagent only; cannot clear).", ""]
    tally = q("SELECT status, COUNT(*) FROM claim GROUP BY status ORDER BY 2 DESC").fetchall()
    lines += ["| status | n |", "|---|---|"] + [f"| {s} | {n} |" for s, n in tally] + [""]
    lines += ["| claim | status | grade | statistic the verdict rests on | flags | on-path 0b sites (RED) | source |",
              "|---|---|---|---|---|---|---|"]
    for cid, status, grade, stat, src in q("SELECT id, status, status_grade, verdict_statistic, source FROM claim "
                                           "ORDER BY (status_grade='READER'), id").fetchall():
        flags = ", ".join(sorted({f for (f,) in q("SELECT flag FROM flag WHERE claim_id=?", (cid,))}))
        n_site, n_red = q("SELECT COUNT(*), SUM(s.test_result='RED') FROM claim_site cs JOIN site s ON s.id=cs.site_id "
                          "WHERE cs.claim_id=?", (cid,)).fetchone()
        cell = lambda x: (x or "").replace("|", "\\|").replace("\n", " ")[:160]
        lines.append(f"| {cid} | {status} | {grade} | {cell(stat)} | {flags} | {n_site} ({n_red or 0}) | {cell(src)} |")
    (ROOT / "ledger/CLAIM_LEDGER.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()

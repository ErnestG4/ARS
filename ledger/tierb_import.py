"""Tier-B sites for the ledger (PATTERNS.md A7, ledger clause). Imported by build.py.

Sources, in override order (later wins): reader outputs sweep/tierB/H1..H6.jsonl (READER); session files
sweep/tierB/F13_session.jsonl (F13, all groups), sweep/tierB/check/F17_session.jsonl, F16_session.jsonl,
F08_session.jsonl (+ T08 outcome), F09c_session.jsonl (SESSION for the rows they cover); group overrides in
sweep/tierB/check/CORRECTIONS.json; the T09 drift dispositions sweep/tierB/F09_drift_session.jsonl (one site per
variant at the pin, SESSION). Every row returned is a dict with the site-table fields plus enclosing and the
ledger flag it raises (None if it raises none). Flags, fixed by A7 before any result: tierB_F08 (T08 RED),
tierB_F09 (T09 RED or BY_READING drift coexisting at the pin), tierB_F13 (SHAPE), tierB_F17_live_tree /
tierB_F17_silent (severity), F16_fail_open (F16 SHAPE). LOUD-only F17 raises none.
"""
import json
from pathlib import Path


def _jl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def load(root):
    T = Path(root) / "sweep/tierB"
    rows = {}
    for h in ("H1", "H2", "H3", "H4", "H5", "H6"):
        for i, r in enumerate(_jl(T / f"{h}.jsonl")):
            d = r.get("detail") or {}
            rows[f"{h}:{i}"] = dict(family=r["family"], path=r["path"], blob=r["blob"], disposition=r["disposition"],
                                    record=r.get("record"), enclosing=r.get("enclosing"), grade="READER",
                                    severity=d.get("severity"), fired=d.get("fired"), test_result=None,
                                    test_ref=f"sweep/tierB/{h}.jsonl#{i}", reason=r.get("reason", ""))
    f13 = {(r["path"], r["blob"]): r for r in _jl(T / "F13_session.jsonl")}
    for k, r in rows.items():
        if r["family"] == "F13":
            s = f13[(r["path"], r["blob"])]
            r.update(disposition=s["disposition"], enclosing=s.get("enclosing"), record=s.get("record"),
                     grade="SESSION", test_ref="sweep/tierB/F13_session.jsonl", reason=s["reason"])
    for fn in ("F17_session.jsonl", "F16_session.jsonl", "F08_session.jsonl", "F09c_session.jsonl"):
        for s in _jl(T / "check" / fn):
            r = rows[s["key"]]
            r.update(disposition=s["session_disposition"], grade="SESSION", test_ref=f"sweep/tierB/check/{fn}")
            if "session_severity" in s:
                r["severity"] = s["session_severity"]
            if "t08_outcome" in s:
                r["test_result"] = s["t08_outcome"]
                r["test_ref"] = "sweep/tierB/t08_sites.json"
    corr = json.load(open(T / "check/CORRECTIONS.json"))["group"] if (T / "check/CORRECTIONS.json").exists() else []
    by_key = {f"{r['family']}:{r['path']}:{r['blob']}": r for r in rows.values()}
    for key, new, why in corr:
        if key not in by_key:
            raise ValueError(f"tier-B correction matches no group: {key}")
        by_key[key].update(disposition=new, grade="SESSION", reason=f"[session correction] {why}")
    out = list(rows.values())
    for d in _jl(T / "F09_drift_session.jsonl"):
        if d["scope"] != "coexisting_at_pin" or d["disposition"] != "SHAPE":
            continue
        inv = json.load(open(T / "t09_inventory.json"))["names"][d["name"]]
        bat = json.load(open(T / "t09_battery.json")) if d["outcome"] == "RED" else None
        for h, sites in inv.items():
            for s in sites:
                res = d["outcome"]
                if bat is not None:
                    res = bat["variants"][h]["outcome"]
                out.append(dict(family="F09", path=s["path"], blob=s["blob"], disposition="SHAPE", record=d["record"],
                                enclosing=d["name"], grade="SESSION", severity=None, fired=None,
                                test_result=res if res in ("RED", "GREEN") else "BY_READING",
                                test_ref="sweep/tierB/F09_drift_session.jsonl", reason=d["reason"]))
    for r in out:
        r["flag"] = None
        if r["disposition"] != "SHAPE":
            continue
        f = r["family"]
        if f == "F08" and r["test_result"] == "RED":
            r["flag"] = "tierB_F08"
        elif f == "F09" and (r["test_result"] == "RED" or (r["test_result"] == "BY_READING"
                                                            and r["test_ref"].endswith("F09_drift_session.jsonl"))):
            r["flag"] = "tierB_F09"
        elif f == "F13":
            r["flag"] = "tierB_F13"
        elif f == "F16":
            r["flag"] = "F16_fail_open"
        elif f == "F17" and r["severity"] == "LIVE_TREE":
            r["flag"] = "tierB_F17_live_tree"
        elif f == "F17" and r["severity"] == "SILENT":
            r["flag"] = "tierB_F17_silent"
    return out

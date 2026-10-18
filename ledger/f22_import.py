"""F22 (anchoring / origin) sites for the ledger (PATTERNS.md A9, ledger clause). Imported by build.py.

Sources: sweep/anchoring/dispositions_F22.jsonl (session dispositions, every FP and SHAPE row; OUT_OF_SCOPE
specarith rows are not imported) and sweep/anchoring/t22/_SUMMARY.json (T22 results per SHAPE row). One site per
(path, blob, enclosing): id 'F22:path:blob#enclosing', so a claim links only to the function on its traced path.
Grade: TEST where T22 ran to RED or WITHIN_SE; SESSION otherwise. A RED site raises flag 'F22_anchoring'.
"""
import json
from pathlib import Path


def load(root):
    A = Path(root) / "sweep/anchoring"
    summ = json.load(open(A / "t22/_SUMMARY.json"))
    out = []
    for line in open(A / "dispositions_F22.jsonl"):
        r = json.loads(line)
        if r["disposition"] not in ("FP", "SHAPE"):
            continue
        sid = f"F22:{r['path']}:{r['blob']}#{r['enclosing']}"
        s = summ.get(sid, {}) if r["disposition"] == "SHAPE" else {}
        res = s.get("result")
        if r["disposition"] == "SHAPE" and res is None:
            raise ValueError(f"F22 SHAPE row without a T22 summary entry: {sid}")
        detail = ""
        if res in ("RED", "WITHIN_SE", "VOID"):
            detail = (f"D_G={s['D_G']:.2f}, D_P={s['D_P']:.2f}, D_J={s['D_J']:.2f} (leaf {s['worst_live_leaf']})"
                      if s.get("D_G") is not None else "")
        out.append(dict(id=sid, family="F22", path=r["path"], blob=r["blob"], disposition=r["disposition"],
                        record=r.get("record"), enclosing=r["enclosing"],
                        grade="TEST" if res in ("RED", "WITHIN_SE") else "SESSION",
                        test_result=res, test_ref=s.get("test_ref", "sweep/anchoring/dispositions_F22.jsonl"),
                        severity=None, fired=None, flag="F22_anchoring" if res == "RED" else None,
                        reason=(f"[anchor {r['anchor']}] " if r.get("anchor") else "") + f"{detail} {r['reason']}".strip()))
    return out

"""F22 (anchoring / origin) sites for the ledger (PATTERNS.md A9, ledger clause). Imported by build.py.

Sources: sweep/anchoring/dispositions_F22.jsonl (session dispositions, every FP and SHAPE row; OUT_OF_SCOPE
specarith rows are not imported) and sweep/anchoring/t22/_SUMMARY.json (T22 results per SHAPE row). One site per
(path, blob, enclosing): id 'F22:path:blob#enclosing', so a claim links only to the function on its traced path.
Grade: TEST where T22 ran to RED or WITHIN_NULL (A9.4, round 57; WITHIN_SE under A9.3); SESSION otherwise. A RED
site raises flag 'F22_anchoring'. The reason carries the A9.4 numbers (T, threshold, its bootstrap interval) and
the A9.3 result it replaces.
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
        if res in ("RED", "WITHIN_NULL", "VOID") and s.get("T") is not None:
            ci = s.get("theta_ci95") or [float("nan")] * 2
            detail = (f"[{s['rule']}] T={s['T']:.4g} vs threshold {s['theta']:.4g} (95% {ci[0]:.4g}-{ci[1]:.4g}; "
                      f"P {s['q99_P0']:.4g}, CUE {s['q99_C0']:.4g}){' MARGIN' if s.get('margin_any_leaf') else ''} "
                      f"(leaf {s['worst_leaf']}); A9.3 was {s.get('result_A9_3')}")
        elif res in ("UNTESTABLE", "ERROR") and s.get("rule"):
            detail = f"[{s['rule']}] {s.get('why') or s.get('error') or ''}; A9.3 was {s.get('result_A9_3')}"
        out.append(dict(id=sid, family="F22", path=r["path"], blob=r["blob"], disposition=r["disposition"],
                        record=r.get("record"), enclosing=r["enclosing"],
                        grade="TEST" if res in ("RED", "WITHIN_NULL", "WITHIN_SE") else "SESSION",
                        test_result=res, test_ref=s.get("test_ref", "sweep/anchoring/dispositions_F22.jsonl"),
                        severity=None, fired=None, flag="F22_anchoring" if res == "RED" else None,
                        reason=(f"[anchor {r['anchor']}] " if r.get("anchor") else "") + f"{detail} {r['reason']}".strip()))
    return out

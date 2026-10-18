"""T22 summary: one result per F22 SHAPE row (dispositions_F22.jsonl), from the per-site results in t22/.

- A row at the pinned blob with a T22 entry takes that entry's result. Under A9.4 (round 57) that is the grading
  arm's result (RED / WITHIN_NULL / VOID), UNTESTABLE on a failed frozen audit, or ERROR; the A9.3 result and
  D values recomputed in the same run are kept as result_A9_3 / A9_3, and both arms' summaries as arms.
- A row at the pinned blob without one keeps its disposition label (UNTESTABLE or UNTESTABLE_INLINE) and reason.
- A row on a blob that is not at the pin inherits the pin result only if its enclosing function's AST equals the
  pin's (PATTERNS.md A9.2); otherwise it is UNTESTABLE (branch variant; T22 runs at the pin).
Output: sweep/anchoring/t22/_SUMMARY.json.
"""
import ast
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"


def entry_file(key):
    return HERE / "t22" / (key.replace(":", "__").replace("/", "_").replace(".", "_") + ".json")


def fn_dump(blob, name):
    src = subprocess.run(["git", "-C", LEGACY, "cat-file", "-p", blob], capture_output=True, text=True).stdout
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return ast.dump(n, include_attributes=False)
    return None


def pin_blob(path):
    p = subprocess.run(["git", "-C", LEGACY, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def main():
    rows = [json.loads(l) for l in open(HERE / "dispositions_F22.jsonl")]
    shape = [r for r in rows if r["disposition"] == "SHAPE"]
    pin_rows = {(r["path"], r["enclosing"]): r for r in shape if r["on_main"]}
    out = {}

    def pin_result(r):
        t = r["test"]
        if t and not t.startswith("UNTESTABLE"):
            d = json.load(open(entry_file(t)))
            if not str(d.get("rule", "")).startswith("A9.4"):
                raise ValueError(f"T22 entry {t} has no A9.4 result (rerun t22.py)")
            arm = d.get("grading_arm")
            g = d["A9_4"][arm] if arm and "A9_4" in d else {}
            keep = {k: d.get(k) for k in ("result", "rule", "grading_arm", "import_audit", "frozen_audit",
                                          "result_before_audit", "why", "via", "error")}
            keep.update(worst_leaf=g.get("worst_leaf"), n_live_leaves=g.get("n_live_leaves"),
                        n_red_leaves=g.get("n_red_leaves"), margin_any_leaf=g.get("margin"), **(g.get("worst") or {}),
                        arms={a: dict(result=v["result"], worst_leaf=v["worst_leaf"], **v["worst"])
                              for a, v in d.get("A9_4", {}).items()},
                        result_A9_3=d.get("A9_3", {}).get("result"),
                        A9_3={k: d.get("A9_3", {}).get(k) for k in ("D_G", "D_P", "D_J", "worst_live_leaf", "n_live_leaves")})
            return dict(keep, test_ref=str(entry_file(t).relative_to(HERE.parent.parent)), key=t)
        return dict(result=t, why=r["reason"], test_ref="sweep/anchoring/dispositions_F22.jsonl")

    for r in shape:
        sid = f"F22:{r['path']}:{r['blob']}#{r['enclosing']}"
        if r["on_main"]:
            res = pin_result(r)
        else:
            pr = pin_rows.get((r["path"], r["enclosing"]))
            pb = pin_blob(r["path"])
            same = (pr is not None and pb is not None
                    and fn_dump(r["blob"], r["enclosing"]) is not None
                    and fn_dump(r["blob"], r["enclosing"]) == fn_dump(pb, r["enclosing"]))
            if same:
                res = dict(pin_result(pr), inherited_from=f"{r['path']}:{pb[:12]}")
            elif r["test"] and r["test"].startswith("UNTESTABLE"):
                res = dict(result=r["test"], why=r["reason"], test_ref="sweep/anchoring/dispositions_F22.jsonl")
            else:
                res = dict(result="UNTESTABLE", why="branch variant: the enclosing function differs from the pin's "
                           "(or is absent there); T22 runs at the pin", test_ref="sweep/anchoring/dispositions_F22.jsonl")
        out[sid] = dict(res, path=r["path"], blob=r["blob"], enclosing=r["enclosing"], on_main=r["on_main"],
                        anchor=r["anchor"], record=r["record"])
    (HERE / "t22" / "_SUMMARY.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=float) + "\n")
    import collections
    print("all rows:", dict(collections.Counter(v["result"] for v in out.values())))
    print("pin rows:", dict(collections.Counter(v["result"] for v in out.values() if v["on_main"])))


if __name__ == "__main__":
    main()

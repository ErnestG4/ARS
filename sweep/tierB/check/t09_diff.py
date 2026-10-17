"""Session aid: unified diffs of T09 variants (ast.unparse, docstring stripped) against the most-used variant."""
import ast, difflib, json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
REPO = "/home/combust/fmexplorer/criticality_tool"
inv = json.loads((HERE / "t09_inventory.json").read_text())

def src(site):
    s = subprocess.run(["git", "-C", REPO, "cat-file", "-p", site["blob"]], capture_output=True, text=True).stdout
    fn = [n for n in ast.walk(ast.parse(s)) if isinstance(n, ast.FunctionDef) and n.lineno == site["line"]][0]
    b = fn.body
    if b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant):
        fn.body = b[1:] or [ast.Pass()]
    return ast.unparse(fn).splitlines()

for name in sys.argv[1:]:
    vs = inv["names"][name]
    ref_h = max(vs, key=lambda h: (sum(s["n_revs"] for s in vs[h]), h))
    ref = src(vs[ref_h][0])
    print(f"######## {name}: ref {ref_h} at", [(s["path"], s["blob"]) for s in vs[ref_h]])
    for h, sites in vs.items():
        if h == ref_h:
            continue
        print(f"=== variant {h} at", [(s["path"], s["blob"], s["line"]) for s in sites])
        print("\n".join(list(difflib.unified_diff(ref, src(sites[0]), lineterm="", n=1))[2:]))

"""T09 (PATTERNS.md A7): copy-drift inventory for the canonical estimator names hit by S09a.

For every S09a hit (path, blob, line) in sites.tsv, the definition at that line is extracted from the blob with
ast and normalised: docstring removed; argument names and locally assigned names renamed to positional
placeholders in order of first appearance; ast.dump(include_attributes=False). Drift = more than one normalised
hash for a name. The inventory decides nothing; each drifting name is disposed by the session afterwards.
Output: t09_inventory.json  {name: {hash: [{path, blob, line, n_revs}]}}
"""
import ast
import csv
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REPO = "/home/combust/fmexplorer/criticality_tool"


class Rename(ast.NodeTransformer):
    def __init__(self, fn):
        self.map = {}
        for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs:
            self._name(a.arg)
        for a in (fn.args.vararg, fn.args.kwarg):
            if a:
                self._name(a.arg)
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                self._name(n.id)

    def _name(self, s):
        self.map.setdefault(s, f"v{len(self.map)}")

    def visit_arg(self, node):
        node.arg = self.map.get(node.arg, node.arg)
        return node

    def visit_Name(self, node):
        node.id = self.map.get(node.id, node.id)
        return node


def normalise(fn):
    fn = ast.parse(ast.unparse(fn)).body[0]          # fresh copy
    body = fn.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        fn.body = body[1:] or [ast.Pass()]
    fn.name = "f"
    fn = Rename(fn).visit(fn)
    return hashlib.sha256(ast.dump(fn, include_attributes=False).encode()).hexdigest()[:12]


def main():
    rows = [r for r in csv.DictReader(open(ROOT / "sweep/sites.tsv"), delimiter="\t")
            if r["sig"].startswith("S09a")]
    inv, failures = {}, []
    for r in rows:
        src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", r["blob"]], capture_output=True,
                             text=True).stdout
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            failures.append({**r, "error": f"SyntaxError {e.lineno}"})
            continue
        fns = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
               and n.lineno == int(r["line"])]
        if len(fns) != 1:
            failures.append({**r, "error": f"{len(fns)} defs at line"})
            continue
        fn = fns[0]
        inv.setdefault(fn.name, {}).setdefault(normalise(fn), []).append(
            {"path": r["path"], "blob": r["blob"], "line": int(r["line"]), "n_revs": int(r["n_revs"]),
             "self_contained": None})
    out = {"n_hits": len(rows), "n_extracted": len(rows) - len(failures), "failures": failures,
           "names": {k: v for k, v in sorted(inv.items())},
           "drift": sorted(k for k, v in inv.items() if len(v) > 1)}
    (HERE / "t09_inventory.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["n_hits"], "hits;", out["n_extracted"], "extracted;", len(failures), "failures")
    for k, v in sorted(inv.items()):
        print(f"  {k}: {len(v)} variant(s) over {sum(len(x) for x in v.values())} sites")


if __name__ == "__main__":
    main()

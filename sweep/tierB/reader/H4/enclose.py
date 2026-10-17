"""H4 helper: enclosing function (ast, no execution) for each hit line; brocot import/use summary."""
import ast, json, os, re, sys
S = sys.argv[1]
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H4.jsonl"
out = {}
for i, l in enumerate(open(INP)):
    g = json.loads(l)
    src = open(os.path.join(S, "blobs", f"{i:03d}_{g['blob']}.txt"), errors="replace").read()
    encl = {}
    try:
        tree = ast.parse(src)
        spans = []
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                spans.append((n.lineno, n.end_lineno, n.name))
        for h in g["hits"]:
            best = None
            for a, b, nm in spans:
                if a <= h["line"] <= b and (best is None or a > best[0]):
                    best = (a, b, nm)
            encl[h["line"]] = best[2] if best else "<module>"
    except SyntaxError:
        encl = {h["line"]: "?" for h in g["hits"]}
    out[i] = encl
    if "brocot" in g["path"] or "brocot" in json.dumps(g["hits"]):
        L = src.split("\n")
        imps = sorted({m.group(1) for s in L for m in [re.match(r"\s*from (phase3[\w.]*|source[\w.]*|tests[\w.]*) import", s)] if m})
        uses = [k + 1 for k, s in enumerate(L) if re.search(r"\bBROCOT\b|\b_BROCOT\b", s) and "expandvars" not in s]
        print(i, g["path"], encl, "imports:", imps, "BROCOT-uses:", [(u, L[u-1].strip()[:90]) for u in uses][:4])
json.dump(out, open(os.path.join(S, "enclosing.json"), "w"))

"""H1 reader helper: print the enclosing def for given lines of a dumped blob (ast only, no execution)."""
import ast, sys, glob
SCR = sys.argv[1]
for spec in sys.argv[2:]:
    i, lines = spec.split(":")
    f = glob.glob(f"{SCR}/blobs/{int(i):03d}_*.py")[0]
    src = open(f, errors="replace").read()
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        print(i, "SYNTAX", e); continue
    defs = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    out = []
    for ln in map(int, lines.split(",")):
        inner = [d for d in defs if d[0] <= ln <= d[1]]
        out.append(f"{ln}->{min(inner, key=lambda d: d[1]-d[0])[2] if inner else '<module>'}")
    print(i, " ".join(out))

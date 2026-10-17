"""H2 reader helper: dump context for each input group (read-only git access to legacy repo)."""
import json, subprocess, sys, ast
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
inp = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H2.jsonl"
groups = [json.loads(l) for l in open(inp)]
sel = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else range(len(groups))
B = int(__import__('os').environ.get('B', '14')); A = int(__import__('os').environ.get('A', '14'))
def enclosing(src, ln):
    try: t = ast.parse(src)
    except SyntaxError: return "?syntax"
    best = "<module>"
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= ln <= n.end_lineno:
            best = n.name
    return best
for i in sel:
    g = groups[i]
    src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", g["blob"]], capture_output=True, text=True).stdout
    mb = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{g['path']}"], capture_output=True, text=True).stdout.strip()
    lines = src.splitlines()
    print(f"######## [{i}] {g['path']} {g['blob']} on_main={mb.startswith(g['blob'])} nlines={len(lines)}")
    for h in g["hits"]:
        ln = h["line"]
        print(f"--- hit {h['sig']} L{ln} enc={enclosing(src, ln)} prior={h.get('prior')}")
        for k in range(max(1, ln - B), min(len(lines), ln + A) + 1):
            print(f"{k:5d}{'>' if k == ln else ' '} {lines[k-1]}")

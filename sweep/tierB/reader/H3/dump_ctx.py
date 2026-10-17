"""H3 reader helper: dump context around each hit (read-only git access; legacy code is parsed with ast, never run)."""
import ast, json, subprocess, sys
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
inp, outdir = sys.argv[1], sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 25
meta = []
for i, l in enumerate(open(inp)):
    g = json.loads(l)
    src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", g["blob"]], capture_output=True, text=True).stdout
    lines = src.splitlines()
    pm = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{g['path']}"], capture_output=True, text=True).stdout.strip()
    on_main = bool(pm) and pm.startswith(g["blob"])
    funcs = []
    try:
        t = ast.parse(src)
        for n in ast.walk(t):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs.append((n.lineno, n.end_lineno, n.name))
    except SyntaxError:
        pass
    def encl(ln):
        c = [f for f in funcs if f[0] <= ln <= f[1]]
        return min(c, key=lambda f: f[1] - f[0])[2] if c else "<module>"
    hl = [h["line"] for h in g["hits"]]
    ranges = []
    for ln in hl:
        a, b = max(1, ln - W), min(len(lines), ln + W)
        if ranges and a <= ranges[-1][1] + 1:
            ranges[-1][1] = max(ranges[-1][1], b)
        else:
            ranges.append([a, b])
    with open(f"{outdir}/g{i:02d}.txt", "w") as f:
        f.write(f"# {i} {g['path']} {g['blob']} on_main={on_main} nlines={len(lines)}\n")
        for h in g["hits"]:
            f.write(f"# HIT {h['line']} {h['sig']} encl={encl(h['line'])} prior={h.get('prior')}\n")
        for a, b in ranges:
            f.write("-----\n")
            for k in range(a, b + 1):
                f.write(f"{k:5d}{'>' if k in hl else ' '} {lines[k-1]}\n")
    meta.append({"i": i, "on_main": on_main, "encl": {h["line"]: encl(h["line"]) for h in g["hits"]}})
json.dump(meta, open(f"{outdir}/meta.json", "w"), indent=0)

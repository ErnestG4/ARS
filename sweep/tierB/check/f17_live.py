"""Session aid for the F17 LIVE_TREE re-read (A7 session check). Decides nothing by itself; prints, per row, the
sys.path-like lines in the blob, the absolute trees they name, and which of the blob's imports (direct, and one
level through pinned legacy modules) resolve to a module that exists in each named tree.

Session criterion (stated in TIERB_CHECK.md before the calls are tallied): LIVE_TREE is confirmed when an absolute
path into a code tree that is not the blob's own pinned tree goes onto sys.path / PYTHONPATH and at least one
import of the blob (or of a pinned legacy module it imports) resolves to a module in that tree. Nothing resolving
there -> FP (latent).
"""
import ast, json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
TREES = {"criticality_tool": "/home/combust/fmexplorer/criticality_tool", "brocot": "/home/combust/fmexplorer/brocot",
         "riemann_explorer": "/home/combust/fmexplorer/riemann_explorer", "mathtest": "/home/combust/fmexplorer/mathtest",
         "worktree": None}

def modnames(root):
    out = set()
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("build", "node_modules", "external")]
        rel = os.path.relpath(dp, root)
        for f in fn:
            if f.endswith(".py"):
                m = (f[:-3] if rel == "." else rel.replace("/", ".") + "." + f[:-3])
                out.add(m.replace(".__init__", ""))
    return out

def legacy_mods():
    ls = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", PIN], capture_output=True, text=True).stdout.split()
    return {p[:-3].replace("/", ".").replace(".__init__", ""): p for p in ls if p.endswith(".py")}

def imports(src):
    try:
        t = ast.parse(src)
    except SyntaxError:
        return None
    out = set()
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            out.add(n.module)
            out |= {f"{n.module}.{a.name}" for a in n.names}
    return out

SUFFIX = {}


def suffixes(mods):
    """dotted suffixes of every module name: a subdirectory on sys.path makes them importable bare"""
    out = set()
    for m in mods:
        ps = m.split(".")
        out |= {".".join(ps[i:]) for i in range(1, len(ps))}
    SUFFIX[id(mods)] = out
    return mods


def resolves(names, mods):
    hit = set()
    for nm in names:
        parts = nm.split(".")
        for k in range(len(parts), 0, -1):
            q = ".".join(parts[:k])
            if q in mods or q in SUFFIX.get(id(mods), ()):
                hit.add(q); break
    return hit

def main():
    S = [json.loads(l) for l in open(HERE / "sample.jsonl") if json.loads(l)["family"] == "F17"]
    R = {}
    for h in ("H4", "H5", "H6"):
        for i, l in enumerate(open(HERE / f"{h}.jsonl")):
            R[(h, i)] = json.loads(l)
    ext = {k: modnames(v) for k, v in TREES.items() if v and k != "criticality_tool"}   # exact names only
    LEG = legacy_mods()
    LEGSET = suffixes(set(LEG))
    out = []
    for s in S:
        r = R[(s["reader"], s["idx"])]
        src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", s["blob"]], capture_output=True, text=True).stdout
        lines = src.splitlines()
        pl = [(i + 1, l.strip()) for i, l in enumerate(lines)
              if re.search(r"sys\.path\.(insert|append)|PYTHONPATH|spec_from_file_location|_ROOT\s*=|ROOT\s*=|BROCOT|RIEMANN|MATHTEST|worktrees", l)]
        named = sorted({k for k in TREES if any(k in l or (k == "worktree" and "worktrees" in l) for _, l in pl)})
        if any(re.search(r"(_ROOT|ROOT)\b", l) for _, l in pl) and "criticality_tool" not in named:
            named.append("ROOT?")
        im = imports(src)
        res = {}
        if im is not None:
            direct = im
            first = {LEG[m] for m in resolves(direct, LEGSET) if m in LEG}
            trans = set()
            for p in first:
                s2 = subprocess.run(["git", "-C", REPO, "show", f"{PIN}:{p}"], capture_output=True, text=True).stdout
                trans |= (imports(s2) or set())
            for k, mods in ext.items():
                res[k] = sorted(resolves(direct, mods)) + [f"(via legacy) {m}" for m in sorted(resolves(trans, mods) - resolves(direct, mods))]
            res["legacy"] = sorted(resolves(direct, LEGSET))[:8]
        out.append(dict(key=f"{s['reader']}:{s['idx']}", why=s["why"], path=s["path"], blob=s["blob"],
                        reader=r["disposition"], sev=(r.get("detail") or {}).get("severity"),
                        mech=(r.get("detail") or {}).get("mechanism"), shape_lines=r.get("shape_lines"),
                        reason=r["reason"][:240], pathlines=pl[:8], named=named, resolves=res,
                        parse_ok=im is not None))
    (HERE / "check" / "f17_view.json").write_text(json.dumps(out, indent=1) + "\n")
    print(len(out))

if __name__ == "__main__":
    main()

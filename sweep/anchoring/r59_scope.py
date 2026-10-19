"""Round 59 scope (PATTERNS.md A9.5, step 2): which ledger claims depend on which of the 39 T22 entries.

A claim depends on an entry if either
  (a) LINK   it has a claim_site link to an F22 SHAPE site whose T22 result is that entry's (a pin row, or a branch
             row that inherited it), as ledger/build.py made it; or
  (b) TRACED one of its code dependency rows (kind script, function, statistic, calibrator, threshold, unfolding;
             any grade) reaches the entry's function in the static reference closure over the pinned tree, or
  (c) CITED  as (b), but the only reaching dep rows are census rows "cited by the document (not traced)".
The closure (fail-open on resolution, i.e. it over-includes rather than misses): parse every pinned .py file the
walk touches; a function's references are every Name and Attribute it loads (calls, and functions passed as
values), including those of functions nested in it; a name resolves to a def in the same file, to `from M import f`
(f in the file resolved for M), or to `alias.f` for `import M as alias`; `self.f` / `cls.f` resolve to every def
named f in the same file; a class name resolves to all its methods. M resolves to <dir of the importing file>/M.py,
<root>/M.py (dots as slashes), or, failing both, to every pinned file whose basename is M.py (the legacy code puts
many directories on sys.path). A dep on a script (no function, '<module>', or a function the file does not define)
starts from the whole file. Output: sweep/anchoring/r59/scope.json (per entry: claims with how and the reaching
dep refs; per claim: entries) -- read by ledger/f22_suspected.py and by the inventory.

Usage: /home/combust/fmexplorer/bin/python3 sweep/anchoring/r59_scope.py
"""
import ast
import functools
import json
import sqlite3
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LEGACY = "/home/combust/fmexplorer/ARS_legacy_main"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
CODE_KINDS = ("script", "function", "statistic", "calibrator", "threshold", "unfolding")
CITED = "cited by the document (not traced)"

TREE = [p for p in subprocess.run(["git", "-C", LEGACY, "ls-tree", "-r", "--name-only", PIN], capture_output=True,
                                  text=True, check=True).stdout.splitlines()]
PYS = {p for p in TREE if p.endswith(".py")}
BY_BASE = defaultdict(list)
for p in PYS:
    BY_BASE[p.rsplit("/", 1)[-1]].append(p)


def entry_target(key):
    """T22 SPEC key -> (path, function)."""
    if key.startswith("A5:"):
        _, rel, fn = key.split(":")
        return rel, fn
    mod, fn = key.split(":")
    return mod.replace(".", "/") + ".py", fn


@functools.lru_cache(maxsize=None)
def parse(path):
    src = subprocess.run(["git", "-C", LEGACY, "show", f"{PIN}:{path}"], capture_output=True, text=True).stdout
    try:
        return ast.parse(src)
    except SyntaxError:
        return None


def resolve_module(mod, from_path, level=0):
    """Module name -> list of pinned files (fail-open: every basename match when the direct forms miss)."""
    if not mod:
        return []
    d = from_path.rsplit("/", 1)[0] if "/" in from_path else ""
    rel = mod.replace(".", "/")
    cands = []
    if level:
        base = "/".join(from_path.split("/")[:-level]) if from_path.count("/") >= level else ""
        cands = [f"{base}/{rel}.py".lstrip("/"), f"{base}/{rel}/__init__.py".lstrip("/")]
    else:
        cands = [f"{d}/{rel}.py".lstrip("/"), f"{d}/{rel}/__init__.py".lstrip("/"), f"{rel}.py", f"{rel}/__init__.py"]
    hit = [c for c in cands if c in PYS]
    if hit:
        return hit[:1]
    return sorted(BY_BASE.get(rel.rsplit("/", 1)[-1] + ".py", []))


@functools.lru_cache(maxsize=None)
def module_info(path):
    """(defs: name -> [nodes] (any depth; methods also as Class.name), classes: name -> [method names],
    imports: alias -> ('mod', files) | ('from', files, attr))."""
    tree = parse(path)
    defs, classes, imports = defaultdict(list), defaultdict(list), {}
    if tree is None:
        return defs, classes, imports

    def visit(node, cls=None):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defs[ch.name].append(ch)
                if cls:
                    defs[f"{cls}.{ch.name}"].append(ch)
                    classes[cls].append(ch.name)
                visit(ch, None)
            elif isinstance(ch, ast.ClassDef):
                visit(ch, ch.name)
            else:
                if isinstance(ch, ast.Import):
                    for a in ch.names:
                        imports[(a.asname or a.name.split(".")[0])] = ("mod", resolve_module(
                            a.name if a.asname else a.name.split(".")[0], path))
                        if a.asname is None and "." in a.name:
                            imports[a.name] = ("mod", resolve_module(a.name, path))
                elif isinstance(ch, ast.ImportFrom):
                    for a in ch.names:
                        files = resolve_module(ch.module or "", path, ch.level or 0)
                        sub = resolve_module(f"{ch.module}.{a.name}" if ch.module else a.name, path, ch.level or 0)
                        imports[a.asname or a.name] = ("from", files, a.name, sub)
                visit(ch, cls)
    visit(tree)
    return defs, classes, imports


def refs_of(node):
    """Names and attribute (base, attr) pairs loaded anywhere in node."""
    names, attrs = set(), set()
    for n in ast.walk(node):
        if isinstance(n, ast.Name):
            names.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            attrs.add((n.value.id, n.attr))
    return names, attrs


def edges(path, node):
    defs, classes, imports = module_info(path)
    names, attrs = refs_of(node)
    out = set()
    for nm in names:
        if nm in defs:
            out.add((path, nm))
        if nm in classes:
            out |= {(path, m) for m in classes[nm]}
        if nm in imports and imports[nm][0] == "from":
            _, files, attr, sub = imports[nm]
            out |= {(f, attr) for f in files}
            out |= {(f, "<module-ref>") for f in sub}
    for base, attr in attrs:
        if base in ("self", "cls"):
            out |= {(path, attr)} if attr in defs else set()
        elif base in imports:
            imp = imports[base]
            files = imp[1] if imp[0] == "mod" else imp[3]
            out |= {(f, attr) for f in files}
    return out


def start_nodes(path, func):
    defs, _, _ = module_info(path)
    tree = parse(path)
    if tree is None:
        return []
    if not func or func == "<module>" or (func not in defs and func.split(".")[-1] not in defs):
        return [(path, tree)]
    return [(path, n) for n in (defs.get(func) or defs.get(func.split(".")[-1]))]


def closure(path, func):
    """All (file, name) reachable from a dep; names include nested defs reached through their parents."""
    seen, todo = set(), list(start_nodes(path, func))
    reached = {(path, func.split(".")[-1])} if func else set()
    visited_nodes = set()
    while todo:
        p, node = todo.pop()
        if (p, id(node)) in visited_nodes:
            continue
        visited_nodes.add((p, id(node)))
        for (q, nm) in edges(p, node):
            if (q, nm) in seen:
                continue
            seen.add((q, nm))
            reached.add((q, nm))
            if q not in PYS:
                continue
            defs, _, _ = module_info(q)
            for n in defs.get(nm, []):
                todo.append((q, n))
                for sub in ast.walk(n):                        # nested defs count as reached
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        reached.add((q, sub.name))
    if (path, func) and start_nodes(path, func) and isinstance(start_nodes(path, func)[0][1], ast.Module):
        for sub in ast.walk(start_nodes(path, func)[0][1]):
            if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                reached.add((path, sub.name))
    return reached


def main():
    summ = json.load(open(HERE / "t22/_SUMMARY.json"))
    keys = sorted({v["key"] for v in summ.values() if v.get("key")})
    assert len(keys) == 39, len(keys)
    sid_entry = {sid: v["key"] for sid, v in summ.items() if v.get("key")}
    targets = {k: entry_target(k) for k in keys}
    for k, (p, f) in targets.items():
        if p not in PYS:
            raise SystemExit(f"REFUSED: entry {k} -> {p} not in the pinned tree")
    con = sqlite3.connect(ROOT / "ledger/ledger.db")
    per_entry = {k: {} for k in keys}

    def add(k, cid, how, ref):
        d = per_entry[k].setdefault(cid, {"how": set(), "refs": set()})
        d["how"].add(how)
        d["refs"].add(ref)

    for cid, sid in con.execute("SELECT claim_id, site_id FROM claim_site WHERE site_id LIKE 'F22:%'"):
        if sid in sid_entry:
            add(sid_entry[sid], cid, "LINK", sid)
    rows = con.execute("SELECT claim_id, kind, ref, COALESCE(note, '') FROM dep WHERE kind IN (%s)"
                       % ",".join("?" * len(CODE_KINDS)), CODE_KINDS).fetchall()
    cache = {}
    for cid, kind, ref, note in rows:
        path, _, func = ref.partition(":")
        if path not in PYS:
            continue
        if (path, func) not in cache:
            cache[(path, func)] = closure(path, func)
        reach = cache[(path, func)]
        for k, (tp, tf) in targets.items():
            if (tp, tf) in reach:
                add(k, cid, "CITED" if CITED in note else "TRACED", f"{kind} {ref}")
    out_e, out_c = {}, defaultdict(dict)
    for k in keys:
        out_e[k] = {}
        for cid, d in sorted(per_entry[k].items()):
            how = sorted(d["how"])
            if how == ["CITED", "TRACED"] or ("LINK" in how or "TRACED" in how):
                how = [h for h in how if h != "CITED"] or how
            out_e[k][cid] = dict(how=how, refs=sorted(d["refs"]))
            out_c[cid][k] = how
    (HERE / "r59").mkdir(exist_ok=True)
    res = dict(about=__doc__.split("\n\n")[0], pin=PIN, entries=out_e, claims=dict(sorted(out_c.items())),
               targets={k: list(v) for k, v in targets.items()})
    (HERE / "r59/scope.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    import collections
    hows = collections.Counter()
    for cid, es in out_c.items():
        hs = set(h for v in es.values() for h in v)
        hows["LINK" if "LINK" in hs else "TRACED" if "TRACED" in hs else "CITED"] += 1
    print(f"entries with a dependent claim: {sum(bool(v) for v in out_e.values())}/39; claims: {len(out_c)}; "
          f"by strongest link: {dict(hows)}")
    for k in keys:
        print(k, {cid: v["how"] for cid, v in out_e[k].items()})


if __name__ == "__main__":
    main()

"""Round 62 sibling search (DECISIONS.md 2026-10-19, round 62): live-tree path manipulation before an import, in the producing
scripts of every ledger claim. A static scan of the pinned blobs (git show <rev>:<path> in the legacy repo; the live
files are never read). Applied by build.py through apply() below.

Producing scripts of a claim: the distinct files of its code dependency rows (kind script, function, statistic,
calibrator, threshold or unfolding) whose ref names a .py or .R file, read at the row's rev (the pin). Census rows
"cited by the document (not traced)" are included (round 61: cited-only claims are in scope) and marked as cited.

A hit is a path manipulation whose path resolves outside the frozen archive, followed by an import:
  P1 sys_path_live      sys.path.insert / append / extend of a path in the live legacy tree
                        (/home/combust/fmexplorer/criticality_tool, literally or through a variable)
  P2 sys_path_external  the same for a path in another working tree outside the legacy repo (e.g.
                        $HOME/fmexplorer/brocot, $HOME/fmexplorer/riemann_explorer), which no pin covers
  P3 site_addsitedir    site.addsitedir of such a path
  P4 pythonpath_env     PYTHONPATH set (os.environ, putenv, a subprocess env) to such a path
  P5 chdir_live         os.chdir into such a path, followed by an import
  P6 importlib_path     importlib (spec_from_file_location, SourceFileLoader, machinery) or runpy.run_path or
                        exec of a file read from such a path
  P7 r_source_live      R: source() / .libPaths() / library(lib.loc=) of such a path
"Followed by an import": an import statement or __import__ / importlib.import_module call at a later line of the
same file (P1-P5); P6 and P7 load code themselves.
Not hits (counted and listed, not marked): a path derived from the script's own location (__file__), which follows
the script into whatever tree runs it; a relative path or os.getcwd(), which follows the working directory; a path
the scan cannot resolve statically (UNRESOLVED; listed for Will).
Fails closed: a dependency ref that does not resolve to a blob at its rev makes the claim 'scan incomplete' for that
ref; a claim with no producing script at all is 'scan incomplete' (no script resolved).
"""
import ast
import re
import subprocess

LIVE_MARK = "fmexplorer/criticality_tool"
CODE_KINDS = ("script", "function", "statistic", "calibrator", "threshold", "unfolding")
RANK = {"LIVE": 4, "EXTERNAL": 3, "UNRESOLVED": 2, "SCRIPT": 1, "CWD": 0}
PAT = {"sys_path_live": "P1", "sys_path_external": "P2", "site_addsitedir": "P3", "pythonpath_env": "P4",
       "chdir_live": "P5", "importlib_path": "P6", "r_source_live": "P7"}


def classify_literal(s):
    if s.startswith(("/", "~", "$HOME", "${HOME}")):
        if LIVE_MARK in s or s.rstrip("/").endswith("/fmexplorer/criticality_tool"):
            return "LIVE"
        return "EXTERNAL"
    return "CWD"


class Resolver:
    """Per-file static resolution of path expressions through module- and function-level name bindings."""

    def __init__(self, tree):
        self.binds = {}                         # name -> [(line, value expression)]
        def bind(target, value, line):
            for n in ast.walk(target):
                if isinstance(n, ast.Name):
                    self.binds.setdefault(n.id, []).append((line, value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    bind(t, node.value, node.lineno)
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and isinstance(node.target, ast.Name) and node.value:
                bind(node.target, node.value, node.lineno)
            elif isinstance(node, ast.For):
                bind(node.target, node.iter, node.lineno)
            elif isinstance(node, ast.comprehension):
                bind(node.target, node.iter, node.iter.lineno)
            elif isinstance(node, ast.withitem) and node.optional_vars is not None:
                bind(node.optional_vars, node.context_expr, node.context_expr.lineno)

    def name(self, ident, line, stack):
        """Class of a name at a line: its nearest binding at or before that line (else its first binding)."""
        if ident == "__file__":
            return "SCRIPT"
        if ident in stack or ident not in self.binds:
            return "UNRESOLVED"
        bs = self.binds[ident]
        prior = [b for b in bs if b[0] <= line]
        bl, value = max(prior, key=lambda b: b[0]) if prior else min(bs, key=lambda b: b[0])
        return self.expr(value, bl, stack | {ident})

    def expr(self, e, line, stack=frozenset()):
        if isinstance(e, ast.Constant) and isinstance(e.value, str):
            return classify_literal(e.value)
        if isinstance(e, ast.Name):
            return self.name(e.id, line, stack)
        if isinstance(e, ast.Call):
            fn = ast.unparse(e.func)
            if fn in ("os.getcwd", "Path.cwd", "pathlib.Path.cwd"):
                return "CWD"
        found = []
        for n in ast.walk(e):
            if n is e:
                continue
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and classify_literal(n.value) != "CWD":
                found.append(classify_literal(n.value))
            elif isinstance(n, ast.Name) and (n.id in self.binds or n.id == "__file__"):
                found.append(self.name(n.id, line, stack))
            elif isinstance(n, ast.Call) and ast.unparse(n.func) in ("os.getcwd", "Path.cwd", "pathlib.Path.cwd"):
                found.append("CWD")
        if not found:
            return "UNRESOLVED" if not isinstance(e, ast.Constant) else "CWD"
        return max(found, key=RANK.get)


def _import_lines(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(n.lineno)
        elif isinstance(n, ast.Call) and ast.unparse(n.func) in ("__import__", "importlib.import_module",
                                                                  "import_module"):
            out.append(n.lineno)
    return out


def scan_python(src):
    """[(line, pattern or None, class, text)] for every path manipulation found; pattern None = not a hit."""
    tree = ast.parse(src)
    res = Resolver(tree)
    imports = _import_lines(tree)
    lines = src.split("\n")
    out = []

    def rec(node, kind, arg, needs_import=True):
        cls = res.expr(arg, node.lineno) if arg is not None else "UNRESOLVED"
        outside = cls in ("LIVE", "EXTERNAL")
        later = any(l > node.lineno for l in imports)
        pat = None
        if outside and (later or not needs_import):
            pat = {"sys_path": "sys_path_live" if cls == "LIVE" else "sys_path_external"}.get(kind, kind)
        out.append((node.lineno, pat, cls, kind, lines[node.lineno - 1].strip()[:160]))

    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        fn = ast.unparse(n.func)
        args = list(n.args)
        if re.fullmatch(r"_?sys\.path\.(insert|append|extend)", fn):
            rec(n, "sys_path", args[-1] if args else None)
        elif fn in ("site.addsitedir", "addsitedir"):
            rec(n, "site_addsitedir", args[0] if args else None)
        elif fn in ("os.chdir", "_os.chdir"):
            rec(n, "chdir_live", args[0] if args else None)
        elif fn.endswith(("spec_from_file_location", "SourceFileLoader", "run_path")):
            arg = args[1] if fn.endswith("spec_from_file_location") and len(args) > 1 else (
                args[-1] if args else None)
            rec(n, "importlib_path", arg, needs_import=False)
        elif fn in ("os.putenv",) and args and isinstance(args[0], ast.Constant) and args[0].value == "PYTHONPATH":
            rec(n, "pythonpath_env", args[1] if len(args) > 1 else None)
        elif fn in ("exec",) and args:
            # exec of a file read from a path: exec(open(P).read()) / exec(compile(open(P).read(), ...))
            opens = [c for c in ast.walk(args[0]) if isinstance(c, ast.Call) and ast.unparse(c.func) == "open"]
            if opens:
                rec(n, "importlib_path", opens[0].args[0] if opens[0].args else None, needs_import=False)
    for n in ast.walk(tree):                          # PYTHONPATH assigned through os.environ or an env dict
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "PYTHONPATH":
                    rec(n, "pythonpath_env", n.value)
        if isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and k.value == "PYTHONPATH":
                    rec(v, "pythonpath_env", v)
    return out


def scan_r(src):
    out = []
    for i, l in enumerate(src.split("\n"), 1):
        s = l.split("#", 1)[0]
        for m in re.finditer(r"(source|\.libPaths|library|require)\s*\(([^)]*)\)", s):
            lits = re.findall(r"[\"']([^\"']+)[\"']", m.group(2))
            cls = [classify_literal(x) for x in lits if classify_literal(x) != "CWD"]
            if cls:
                c = max(cls, key=RANK.get)
                out.append((i, "r_source_live", c, "r_source", l.strip()[:160]))
    return out


def blob_text(legacy_tree, rev, path):
    p = subprocess.run(["git", "-C", legacy_tree, "show", f"{rev}:{path}"], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


class PinTree:
    """The pinned tree of the legacy repo at one rev: paths, a basename index, and blob text (git cat-file)."""

    def __init__(self, legacy_tree, rev):
        self.lt, self.rev = legacy_tree, rev
        out = subprocess.run(["git", "-C", legacy_tree, "ls-tree", "-r", "--name-only", rev], capture_output=True,
                             text=True, check=True).stdout.split("\n")
        self.paths = {p for p in out if p}
        self.by_base = {}
        for p in sorted(self.paths):
            self.by_base.setdefault(p.rsplit("/", 1)[-1], []).append(p)
        self.cache = {}

    def text(self, path):
        if path not in self.cache:
            self.cache[path] = blob_text(self.lt, self.rev, path) if path in self.paths else None
        return self.cache[path]


def _third_party_or_stdlib(top):
    import importlib.util
    import sys
    if top in sys.stdlib_module_names:
        return True
    try:
        spec = importlib.util.find_spec(top)
    except (ImportError, ValueError):
        return False
    return bool(spec and spec.origin and ("site-packages" in spec.origin or "/lib/python" in spec.origin))


def imports_of(src):
    """[(module, level, names, line)] for every import statement in the source (all scopes)."""
    out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import):
            for a in n.names:
                out.append((a.name, 0, (), n.lineno))
        elif isinstance(n, ast.ImportFrom):
            out.append((n.module or "", n.level, tuple(a.name for a in n.names), n.lineno))
        elif isinstance(n, ast.Call) and ast.unparse(n.func) in ("__import__", "importlib.import_module",
                                                                  "import_module"):
            if n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                out.append((n.args[0].value, 0, (), n.lineno))
    return out


def resolve_module(tree, importer, mod, level, names, inserted_text):
    """Archive paths an import resolves to, with how: [(path, how)]; [] means outside the repo (stop).
    Order: relative package; the importer's directory and its ancestors (script-relative sys.path entries);
    then, unless the top name is stdlib or site-packages, a unique basename in the pinned tree (an ambiguous one
    is narrowed by the directories the importer names in its sys.path inserts, else every candidate is followed
    and marked ambiguous)."""
    def files_at(d, dotted):
        base = (d + "/" if d else "") + dotted.replace(".", "/") if dotted else d
        got = []
        for cand in (base + ".py", base + "/__init__.py"):
            if cand in tree.paths:
                got.append(cand)
                break
        for nm in names:                                   # from pkg import submodule
            sub = (base + "/" if base else "") + nm + ".py"
            if sub in tree.paths:
                got.append(sub)
        return got
    d0 = importer.rsplit("/", 1)[0] if "/" in importer else ""
    if level:
        d = d0
        for _ in range(level - 1):
            d = d.rsplit("/", 1)[0] if "/" in d else ""
        return [(p, "relative") for p in files_at(d, mod)]
    dirs, d = [d0], d0
    while d:
        d = d.rsplit("/", 1)[0] if "/" in d else ""
        dirs.append(d)
    for d in dirs:
        got = files_at(d, mod)
        if got:
            return [(p, "path") for p in got]
    top = mod.split(".")[0]
    if not mod or _third_party_or_stdlib(top):
        return []
    cands = tree.by_base.get(mod.split(".")[-1] + ".py", [])
    if len(cands) == 1:
        return [(cands[0], "basename")]
    if len(cands) > 1:
        named = [c for c in cands if "/" in c and ("/" + c.rsplit("/", 1)[0]) in inserted_text]
        if len(named) == 1:
            return [(named[0], "basename, the directory the importer inserts")]
        return [(c, f"ambiguous basename ({len(cands)} candidates)") for c in cands]
    return []


class Scanner:
    """Per-rev cache of file scans and import closures."""

    def __init__(self, legacy_tree, rev):
        self.tree = PinTree(legacy_tree, rev)
        self.files = {}
        self.closures = {}

    def file(self, path):
        if path not in self.files:
            src = self.tree.text(path)
            if src is None:
                self.files[path] = dict(resolved=False, records=[], hits=[], imports=[])
            elif path.endswith(".R"):
                recs = scan_r(src)
                self.files[path] = dict(resolved=True, records=recs, hits=[r for r in recs if r[1]], imports=[])
            elif path.endswith(".py"):
                try:
                    recs = scan_python(src)
                    imps = imports_of(src)
                except SyntaxError as e:
                    self.files[path] = dict(resolved=True, records=[], hits=[], imports=[], syntax_error=str(e))
                    return self.files[path]
                ins = " ".join(r[4] for r in recs if r[3] == "sys_path")
                res = []
                for mod, level, names, line in imps:
                    for q, how in resolve_module(self.tree, path, mod, level, names, ins):
                        if q != path:
                            res.append((q, how, line))
                self.files[path] = dict(resolved=True, records=recs, hits=[r for r in recs if r[1]], imports=res)
            else:
                self.files[path] = dict(resolved=True, records=[], hits=[], imports=[])
        return self.files[path]

    def closure(self, path):
        """{module path: (chain of paths from `path`, ambiguous link on the chain)} for every archive module
        reached by imports from `path` (breadth first; the shortest chain is kept)."""
        if path in self.closures:
            return self.closures[path]
        seen = {path: ([path], False)}
        queue = [path]
        while queue:
            cur = queue.pop(0)
            chain, amb = seen[cur]
            for q, how, _ in self.file(cur)["imports"]:
                if q not in seen:
                    seen[q] = (chain + [q], amb or how.startswith("ambiguous"))
                    queue.append(q)
        self.closures[path] = seen
        return seen


def resolve_ref(tree, path):
    """(archive path or None, resolution note)."""
    if path in tree.paths:
        return path, None
    if "/" not in path and not path.startswith(("$", "~")):
        cands = tree.by_base.get(path, [])
        if len(cands) == 1:
            return cands[0], f"bare name {path} resolved to {cands[0]} (the only pinned file with that name)"
        return None, (f"bare name {path}: {len(cands)} pinned files with that name" if cands else
                      f"bare name {path}: no pinned file with that name")
    return None, f"{path}: not a file of the pinned tree"


def producing_scripts(cur):
    """{claim: {(path, rev): 'traced' | 'cited'}} and {claim: [non-file refs]} for every ledger claim."""
    out, other = {}, {}
    for (cid,) in cur.execute("SELECT id FROM claim ORDER BY id").fetchall():
        out[cid] = {}
        other[cid] = []
    rows = cur.execute("SELECT claim_id, kind, ref, rev, COALESCE(note, '') FROM dep WHERE kind IN (%s) "
                       "ORDER BY claim_id, ref" % ",".join("?" * len(CODE_KINDS)), CODE_KINDS).fetchall()
    for cid, kind, ref, rev, note in rows:
        if note.startswith("round 63 (ledger/live_tree_scan.py)"):
            continue                            # this scan's own resolution rows (fixed point: read only once)
        path = ref.split(":")[0].strip()
        if path.endswith((".py", ".R", ".sh")):
            how = "cited" if "cited by the document (not traced)" in note else "traced"
            prev = out[cid].get((path, rev))
            out[cid][(path, rev)] = "traced" if "traced" in (prev, how) else how
        else:
            other[cid].append(ref)
    return out, other


def scan(cur, legacy_tree):
    """Returns (files, claims). files: {path: scan record} for every file read (producing scripts and modules
    reached). claims: {claim: {'direct': [(path, how, line, pattern, cls, text)], 'transitive': [(module, line,
    pattern, cls, text, chain, ambiguous)], 'unresolved_refs': [...], 'resolutions': [...], 'n_scripts': k,
    'rev': rev}}."""
    per, _ = producing_scripts(cur)
    revs = sorted({rev for s in per.values() for _, rev in s})
    scanners = {rev: Scanner(legacy_tree, rev) for rev in revs}
    claims = {}
    for cid, scripts in per.items():
        crevs = sorted({rev for _, rev in scripts}) or [""]
        if len(crevs) > 1:
            raise ValueError(f"{cid}: producing scripts at several revs {crevs}")
        direct, unres, resol, mine = [], [], [], {}
        sc = scanners.get(crevs[0])
        for (path, rev), how in sorted(scripts.items()):
            ap, note = resolve_ref(sc.tree, path)
            if ap is None:
                unres.append(path)
                resol.append(note)
                continue
            if note:
                resol.append(note)
            mine[ap] = how if ap not in mine or how == "traced" else mine[ap]
        for ap, how in sorted(mine.items()):
            for line, pat, cls, kind, text in sc.file(ap)["hits"]:
                direct.append((ap, how, line, pat, cls, text))
        trans, seen_mod = [], set()
        for ap in sorted(mine):
            if not ap.endswith(".py"):
                continue
            for mpath, (chain, amb) in sorted(sc.closure(ap).items()):
                if mpath in mine or mpath in seen_mod:
                    continue
                f = sc.file(mpath)
                if f["hits"]:
                    seen_mod.add(mpath)
                    for line, pat, cls, kind, text in f["hits"]:
                        trans.append((mpath, line, pat, cls, text, chain, amb))
        claims[cid] = dict(direct=direct, transitive=trans, unresolved_refs=unres, resolutions=resol,
                           n_scripts=len(scripts), rev=crevs[0], scripts=sorted(mine))
    files = {p: f for s in scanners.values() for p, f in s.files.items()}
    return files, claims


FLAG = "audit_incomplete"
INCOMPLETE = "live_tree_scan_incomplete"
NAMED = "RIGIDGATE_RATE_ANNOTATIONS"          # round 62: named by Will (provenance, not windowing)


def _joined(items, limit=380):
    out = []
    for it in items:
        if len(", ".join(out + [it])) > limit:
            return ", ".join(out) + f", +{len(items) - len(out)} more"
        out.append(it)
    return ", ".join(out)


PROV = "provenance_missing"
NO_COMPUTATION = re.compile(r"^\[code, reader\] [Nn]one\b")


def apply(con, legacy_tree):
    """Rounds 62 and 63. audit_incomplete (SESSION): one row per claim for direct hits (in its producing scripts;
    round 62) and one for transitive hits (only through an imported archive module; round 63).
    live_tree_scan_incomplete (SESSION) where the scan cannot complete. provenance_missing (SESSION; round 63) where
    a producing-script ref does not resolve at the pin, or where no producing script is listed and the reader trace
    does not record that the claim has no computation. A bare-name ref that matches exactly one pinned file is
    resolved, recorded as a dep row (SESSION). None is a brief flag. Fails closed if the claim Will named in round 62
    has no direct hit. Returns (files, claims, summary)."""
    cur = con.cursor()
    files, claims = scan(cur, legacy_tree)
    direct = {cid: c for cid, c in claims.items() if c["direct"]}
    if NAMED not in direct:
        raise ValueError(f"round 62: the scan does not find the live-tree import Will named on {NAMED}")
    for cid, c in sorted(direct.items()):
        per = {}
        for path, how, line, pat, cls, text in c["direct"]:
            per.setdefault((path, how), []).append(f"{line} {PAT[pat]}")
        items = [f"{path}:{','.join(v)}" + (" [cited]" if how == "cited" else "") for (path, how), v in per.items()]
        pats = sorted({PAT[h[3]] + " " + h[3] for h in c["direct"]})
        head = ("audit-incomplete (Will, round 62; named: provenance, not windowing; also found by the sibling scan)"
                if cid == NAMED else "audit-incomplete (Will, round 62; sibling scan of the producing scripts)")
        eff = (f"{head}, on top of any F22 flag: at the pin, {len(per)} producing script(s) put a path outside the "
               f"frozen archive on the import path before importing ({'; '.join(pats)}), so the code that ran was "
               f"that tree at run time, not necessarily the pin: " + _joined(items, 600))
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, FLAG, "ledger/live_tree_scan.py@" + c["rev"][:12] + "#" + _joined(items), "SESSION",
                     eff[:900]))
    trans = {cid: c for cid, c in claims.items() if c["transitive"]}
    for cid, c in sorted(trans.items()):
        per = {}
        for mpath, line, pat, cls, text, chain, amb in c["transitive"]:
            key = (mpath, " > ".join(chain[:-1]), amb)
            per.setdefault(key, []).append(f"{line} {PAT[pat]}")
        items = [f"{m}:{','.join(v)} via {via}" + (" [ambiguous link]" if amb else "") for (m, via, amb), v in
                 per.items()]
        pats = sorted({PAT[h[2]] + " " + h[2] for h in c["transitive"]})
        only = "" if c["direct"] else " only"
        eff = (f"audit-incomplete (Will, round 63; transitive{only}: through imported archive module(s)), on top of "
               f"any F22 flag: {len(per)} module(s) imported, directly or indirectly, by the claim's producing "
               f"scripts put a path outside the frozen archive on the import path before importing "
               f"({'; '.join(pats)}): " + _joined(items, 600))
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, FLAG, "ledger/live_tree_scan.py@" + c["rev"][:12] + "#transitive: " + _joined(items, 360),
                     "SESSION", eff[:900]))
    for cid, c in sorted(claims.items()):
        for note in c["resolutions"]:
            if "resolved to" in note:
                path = note.split(" resolved to ")[1].split(" ")[0]
                con.execute("INSERT OR IGNORE INTO dep VALUES (?,?,?,?,?,?)",
                            (cid, "script", path, c["rev"] or None, f"round 63 (ledger/live_tree_scan.py): {note}",
                             "SESSION"))
    prov = {}
    for cid, c in sorted(claims.items()):
        if c["n_scripts"] == 0:
            why, ev = ("no producing script in the ledger (no .py / .R code dependency row)", "no code dep rows")
        elif c["unresolved_refs"]:
            why = ("dependency ref(s) do not resolve to a blob at the pin: " +
                   _joined([n for n in c["resolutions"] if "resolved to" not in n], 400))
            ev = _joined(c["unresolved_refs"])
        else:
            continue
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, INCOMPLETE, "ledger/live_tree_scan.py#" + ev, "SESSION",
                     f"scan incomplete (round 62 live-tree sibling scan; not passed): {why}"
                     + ("; hits found in the resolved scripts are marked audit_incomplete"
                        if c["direct"] or c["transitive"] else "")))
        if c["unresolved_refs"]:
            prov[cid] = ("ledger/live_tree_scan.py#" + _joined(c["unresolved_refs"]),
                         "a listed producing script cannot be found at the pin: " +
                         _joined([n for n in c["resolutions"] if "resolved to" not in n], 500))
        else:
            vs = cur.execute("SELECT COALESCE(verdict_statistic, ''), status FROM claim WHERE id = ?",
                             (cid,)).fetchone()
            if not NO_COMPUTATION.match(vs[0]):
                prov[cid] = ("ledger/live_tree_scan.py#no producing script listed",
                             f"no producing script is listed and the reader trace does not record that the claim has "
                             f"no computation (claim status {vs[1]}; stated statistic: {vs[0][:160] or 'none given'})")
    for cid, (ev, why) in sorted(prov.items()):
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, PROV, ev, "SESSION",
                     f"provenance-missing (Will, round 63): {why}; not cleared until the script is found"[:900]))
    summary = dict(direct=sorted(direct), transitive=sorted(trans),
                   transitive_only=sorted(set(trans) - set(direct)), provenance_missing=sorted(prov),
                   incomplete=sorted(c for c, v in claims.items() if v["n_scripts"] == 0 or v["unresolved_refs"]),
                   resolved=sorted((c, n) for c, v in claims.items() for n in v["resolutions"] if "resolved to" in n))
    return files, claims, summary


if __name__ == "__main__":
    import collections
    import sqlite3
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    con = sqlite3.connect(":memory:")
    sqlite3.connect(root / "ledger/ledger.db").backup(con)
    con.execute("DELETE FROM flag WHERE flag IN (?,?,?)", (FLAG, INCOMPLETE, PROV))
    con.execute("DELETE FROM flag WHERE flag = ? AND evidence LIKE 'sweep/anchoring/r59/inventory.jsonl%'", (FLAG,))
    files, claims, sm = apply(con, "/home/combust/fmexplorer/ARS_legacy_main")
    prod = {p for c in claims.values() for p in c["scripts"]}
    dfiles = {p for p in prod if files[p]["hits"]}
    tfiles = {h[0] for c in claims.values() for h in c["transitive"]}
    print(f"producing scripts {len(prod)}; files read {len(files)}; direct-hit scripts {len(dfiles)}; "
          f"transitive-hit modules {len(tfiles)} (of which not themselves a producing script of any claim: "
          f"{len(tfiles - prod)})")
    print("claims direct", len(sm["direct"]), "transitive", len(sm["transitive"]), "transitive only",
          len(sm["transitive_only"]))
    print("transitive-only:", sm["transitive_only"])
    print("ambiguous transitive claims:", sorted(c for c, v in claims.items() if any(h[6] for h in v["transitive"])))
    print("patterns direct:", dict(collections.Counter(h[3] for c in claims.values() for h in c["direct"])))
    print("provenance_missing", len(sm["provenance_missing"]), sm["provenance_missing"])
    print("incomplete", len(sm["incomplete"]))
    print("resolved", sm["resolved"])
    print("syntax errors", [p for p, f in files.items() if f.get("syntax_error")])
    if "-v" in sys.argv:
        for cid, c in sorted(claims.items()):
            for h in c["transitive"]:
                print("T", cid, h[0], h[1], h[2], " > ".join(h[5]), "AMB" if h[6] else "")

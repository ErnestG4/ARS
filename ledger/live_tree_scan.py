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


def producing_scripts(cur):
    """{claim: {(path, rev): 'traced' | 'cited'}} and {claim: [non-file refs]} for every ledger claim."""
    out, other = {}, {}
    for (cid,) in cur.execute("SELECT id FROM claim ORDER BY id").fetchall():
        out[cid] = {}
        other[cid] = []
    rows = cur.execute("SELECT claim_id, kind, ref, rev, COALESCE(note, '') FROM dep WHERE kind IN (%s) "
                       "ORDER BY claim_id, ref" % ",".join("?" * len(CODE_KINDS)), CODE_KINDS).fetchall()
    for cid, kind, ref, rev, note in rows:
        path = ref.split(":")[0].strip()
        if path.endswith((".py", ".R", ".sh")):
            how = "cited" if "cited by the document (not traced)" in note else "traced"
            prev = out[cid].get((path, rev))
            out[cid][(path, rev)] = "traced" if "traced" in (prev, how) else how
        else:
            other[cid].append(ref)
    return out, other


def scan(cur, legacy_tree):
    """Returns (files, claims). files: {(path, rev): {'resolved': bool, 'records': [...], 'hits': [...]}};
    claims: {claim: {'hits': [(path, how, line, pattern, cls, text)], 'unresolved_refs': [...], 'n_scripts': k}}."""
    per, _ = producing_scripts(cur)
    files = {}
    for cid, scripts in per.items():
        for key in scripts:
            if key in files:
                continue
            path, rev = key
            src = blob_text(legacy_tree, rev, path)
            if src is None:
                files[key] = {"resolved": False, "records": [], "hits": []}
                continue
            recs = scan_r(src) if path.endswith(".R") else scan_python(src) if path.endswith(".py") else []
            files[key] = {"resolved": True, "records": recs, "hits": [r for r in recs if r[1]]}
    claims = {}
    for cid, scripts in per.items():
        hits, unres = [], []
        for key, how in sorted(scripts.items()):
            f = files[key]
            if not f["resolved"]:
                unres.append(key[0])
            for line, pat, cls, kind, text in f["hits"]:
                hits.append((key[0], how, line, pat, cls, text))
        revs = sorted({rev for _, rev in scripts}) or [""]
        if len(revs) > 1:
            raise ValueError(f"{cid}: producing scripts at several revs {revs}")
        claims[cid] = {"hits": hits, "unresolved_refs": unres, "n_scripts": len(scripts), "rev": revs[0]}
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


def apply(con, legacy_tree):
    """Round 62: audit_incomplete (SESSION) on every claim with a hit in its producing scripts, and
    live_tree_scan_incomplete (SESSION) on every claim the scan cannot complete. Neither is a brief flag.
    Fails closed if the claim Will named is not among the hits. Returns (hit claims, files, claims)."""
    cur = con.cursor()
    files, claims = scan(cur, legacy_tree)
    hit = {cid: c for cid, c in claims.items() if c["hits"]}
    if NAMED not in hit:
        raise ValueError(f"round 62: the scan does not find the live-tree import Will named on {NAMED}")
    for cid, c in sorted(hit.items()):
        per = {}
        for path, how, line, pat, cls, text in c["hits"]:
            per.setdefault((path, how), []).append(f"{line} {PAT[pat]}")
        items = [f"{path}:{','.join(v)}" + (" [cited]" if how == "cited" else "") for (path, how), v in per.items()]
        pats = sorted({PAT[h[3]] + " " + h[3] for h in c["hits"]})
        head = ("audit-incomplete (Will, round 62; named: provenance, not windowing; also found by the sibling scan)"
                if cid == NAMED else "audit-incomplete (Will, round 62; sibling scan of the producing scripts)")
        eff = (f"{head}, on top of any F22 flag: at the pin, {len(per)} producing script(s) put a path outside the "
               f"frozen archive on the import path before importing ({'; '.join(pats)}), so the code that ran was "
               f"that tree at run time, not necessarily the pin: " + _joined(items, 600))
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, FLAG, "ledger/live_tree_scan.py@" + c["rev"][:12] + "#" + _joined(items), "SESSION",
                     eff[:900]))
    for cid, c in sorted(claims.items()):
        if c["n_scripts"] == 0:
            why, ev = ("no producing script in the ledger (no .py / .R code dependency row)", "no code dep rows")
        elif c["unresolved_refs"]:
            why = ("dependency ref(s) do not resolve to a blob at the pin: " + _joined(c["unresolved_refs"], 400))
            ev = _joined(c["unresolved_refs"])
        else:
            continue
        con.execute("INSERT INTO flag VALUES (?,?,?,?,?)",
                    (cid, INCOMPLETE, "ledger/live_tree_scan.py#" + ev, "SESSION",
                     f"scan incomplete (round 62 live-tree sibling scan; not passed): {why}"
                     + ("; hits found in the resolved scripts are marked audit_incomplete" if c["hits"] else "")))
    return sorted(hit), files, claims


if __name__ == "__main__":
    import collections
    import sqlite3
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    cur = sqlite3.connect(root / "ledger/ledger.db").cursor()
    files, claims = scan(cur, "/home/combust/fmexplorer/ARS_legacy_main")
    hitf = {k: v for k, v in files.items() if v["hits"]}
    print(f"scripts scanned {sum(v['resolved'] for v in files.values())} of {len(files)}; scripts hit {len(hitf)}")
    print("patterns (hit records):", dict(collections.Counter(r[1] for v in files.values() for r in v["hits"])))
    print("non-hit classes:", dict(collections.Counter((r[3], r[2]) for v in files.values() for r in v["records"]
                                                        if not r[1])))
    print("claims hit:", sum(1 for c in claims.values() if c["hits"]))
    print("scan incomplete (no script):", [c for c, v in claims.items() if v["n_scripts"] == 0])
    print("scan incomplete (unresolved ref):", {c: v["unresolved_refs"] for c, v in claims.items()
                                                 if v["unresolved_refs"]})
    if "-v" in sys.argv:
        for (p, r), v in sorted(files.items()):
            for rec in v["records"]:
                print(p, rec)

"""Pinned-legacy access for arm A0 (reread/H1_RULE.draft.md, "A0 is a gate"), extending gates/legacy.py (not edited).

What gates/legacy.py gives: the pin, the blocked live trees (a path finder), a scratch `git archive` of the pin and a
T17-self audit. What H1's A0 needs on top:
  * an archive at a revision other than the pin (the last pre-de-identification tree, when the AST check says so);
  * the rule's single substitution, the data location, applied to the path literals of the scratch copy and recorded
    (file, line, old, new, sha256 before/after). The frozen tree is never written;
  * the AST-identity check of every H1 function between the pin and the pre-de-identification tree, over the static
    call graph of the legacy entry points (run_per_session_h1.process_session/main, run_meta_analysis.main).
Everything is read with `git show` / `git archive` on the legacy repo (read-only).
"""
import ast
import difflib
import hashlib
import importlib
import importlib.machinery
import json
import subprocess
import sys
import sysconfig
from pathlib import Path

from reread.h1 import config as CF

ROOT = CF.ROOT
sys.path.insert(0, str(ROOT))
from gates import legacy as GL  # noqa: E402  (BLOCKED, _blocked, _BlockedFinder: one implementation)

ARCHIVE_ROOT = GL.ARCHIVE.parent                       # the scratch dir gates/legacy.py already uses
PATH_ROOTS = ("/home/combust/", "$HOME/")              # literal prefixes that make a string a path constant


def git(*args, repo=CF.LEGACY_REPO):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def blob_text(rev, relpath):
    return git("show", f"{rev}:{relpath}")


def blob_sha(rev, relpath):
    return git("rev-parse", f"{rev}:{relpath}").strip()


def full_rev(rev):
    return git("rev-parse", rev).strip()


# ------------------------------------------------------------------------------------------- path substitution
def substitution_map(data_root, out_dir):
    """The rule's only substitution: where the data are. Input (allen_cache) and the meta-analysis input/output dir
    (the live criticality_tool data dir at both revisions) are redirected; nothing else is touched."""
    d, o = str(Path(data_root)), str(Path(out_dir))
    return [("$HOME/fmexplorer/allen_cache", d), ("/home/combust/fmexplorer/allen_cache", d),
            ("$HOME/fmexplorer/criticality_tool/data/phase24_results", o),
            ("/home/combust/fmexplorer/criticality_tool/data/phase24_results", o)]


SUBST_FILES = ("phase24/run_per_session_h1.py", "phase24/run_meta_analysis.py", "phase24/loader.py")


def _mask_strings(tree, prefixes):
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and any(p in n.value for p in prefixes):
            n.value = "__PATH__"
    return ast.dump(tree, include_attributes=False)


def apply_substitution(src, subs):
    """Returns (new source, [(line, old, new)]). Asserts the AST changed only inside string constants."""
    out, rec = [], []
    for i, line in enumerate(src.splitlines(keepends=True), 1):
        new = line
        for a, b in subs:
            new = new.replace(a, b)
        if new != line:
            rec.append((i, line.rstrip("\n"), new.rstrip("\n")))
        out.append(new)
    new_src = "".join(out)
    masks = tuple(a for a, _ in subs) + tuple(b for _, b in subs)
    if _mask_strings(ast.parse(src), masks) != _mask_strings(ast.parse(new_src), masks):
        raise RuntimeError("path substitution changed the AST outside string constants")
    return new_src, rec


def ensure_archive(rev, data_root, out_dir=None):
    """A scratch `git archive` of `rev` with the data-location substitution applied and recorded. Rebuilt if the
    recorded rev or substitution differs; verified file-by-file against its manifest on every use."""
    rev = full_rev(rev)
    d = ARCHIVE_ROOT / f"h1_{rev[:12]}"                # never the gates/legacy.py pin archive: that one stays pristine
    out_dir = Path(out_dir) if out_dir else d / "data" / "phase24_results"
    subs = substitution_map(data_root, out_dir)
    man_p = d / ".H1_SUBSTITUTION.json"
    want = dict(rev=rev, subs=subs)
    if man_p.exists():
        man = json.loads(man_p.read_text())
        if {k: man[k] for k in want} != json.loads(json.dumps(want)):
            subprocess.run(["rm", "-rf", str(d)], check=True)
    if not man_p.exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(f"git -C {CF.LEGACY_REPO} archive {rev} | tar -x -C {d}", shell=True, check=True)
        files = {}
        for rel in SUBST_FILES:
            p = d / rel
            src = p.read_text()
            new, rec = apply_substitution(src, subs)
            p.write_text(new)
            files[rel] = dict(blob=blob_sha(rev, rel), sha256_before=hashlib.sha256(src.encode()).hexdigest(),
                              sha256_after=hashlib.sha256(new.encode()).hexdigest(), lines=rec)
        (d / "data" / "phase24_results").mkdir(parents=True, exist_ok=True)
        man_p.write_text(json.dumps(dict(want, files=files, out_dir=str(out_dir)), indent=1) + "\n")
    man = json.loads(man_p.read_text())
    for rel, v in man["files"].items():
        got = hashlib.sha256((d / rel).read_bytes()).hexdigest()
        if got != v["sha256_after"]:
            raise RuntimeError(f"scratch archive {d} file {rel} changed since it was built")
    return d, man


# ------------------------------------------------------------------------------------- import isolation (T17-self)
def install_blocker(archive, script_dir=None):
    """Block the live trees (gates/legacy.py's finder) and put the archive on sys.path the way `python phase24/x.py`
    would (script dir first). Bytecode is not written into the archive."""
    sys.meta_path[:] = [GL._BlockedFinder if f is importlib.machinery.PathFinder else f for f in sys.meta_path]
    sys.dont_write_bytecode = True
    for p in (str(archive), str(script_dir) if script_dir else None):
        if p and p not in sys.path:
            sys.path.insert(0, p)


def audit(archive):
    """Every loaded module must resolve inside ARSv2, the archive, the stdlib or the venv; returns the local
    (archive) module map {name: archive-relative path}."""
    p = sysconfig.get_paths()
    allowed = [str(ROOT), str(archive), p["stdlib"], p["platstdlib"], p["purelib"], p["platlib"]]
    bad, local = {}, {}
    for name, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        cand = Path(f) if name == "sitecustomize" else Path(f).resolve()
        if not any(str(cand).startswith(a.rstrip("/") + "/") for a in allowed):
            bad[name] = f
        elif str(cand).startswith(str(Path(archive).resolve()) + "/"):
            local[name] = str(cand.relative_to(Path(archive).resolve()))
        if any(str(cand) == b or str(cand).startswith(b + "/") for b in GL.BLOCKED):
            bad[name] = f
    if bad:
        raise RuntimeError(f"H1 legacy import audit: modules outside ARSv2/archive/stdlib/venv: {bad}")
    return local


# --------------------------------------------------------------------------------------------- AST identity check
class _PathNorm(ast.NodeTransformer):
    """Replace a path-construction expression (a string or f-string starting with a PATH_ROOTS prefix, possibly
    wrapped in Path(...), os.path.expandvars(...), os.path.expanduser(...) or .expanduser()) by the name __PATH__."""

    @staticmethod
    def is_path(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            return n.value.startswith(PATH_ROOTS)
        if isinstance(n, ast.JoinedStr) and n.values and isinstance(n.values[0], ast.Constant):
            return str(n.values[0].value).startswith(PATH_ROOTS)
        if isinstance(n, ast.Call) and len(n.args) == 1 and not n.keywords:
            f = n.func
            name = f.id if isinstance(f, ast.Name) else (ast.unparse(f) if isinstance(f, ast.Attribute) else "")
            if name in ("Path", "os.path.expandvars", "os.path.expanduser"):
                return _PathNorm.is_path(n.args[0])
        if isinstance(n, ast.Call) and not n.args and isinstance(n.func, ast.Attribute) and n.func.attr == "expanduser":
            return _PathNorm.is_path(n.func.value)
        return False

    def visit(self, node):
        if isinstance(node, ast.expr) and self.is_path(node):
            return ast.copy_location(ast.Name(id="__PATH__", ctx=ast.Load()), node)
        return super().visit(node)


def _strip_doc(node):
    """A fresh copy without docstrings. A module preamble (ast.Module) is copied whole, never just its first line."""
    tree = ast.parse(ast.unparse(node))
    node = tree if isinstance(node, ast.Module) else tree.body[0]
    for n in ast.walk(node):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return node


def norm_dump(node, paths=False):
    node = _strip_doc(node)
    if paths:
        node = _PathNorm().visit(node)
    return ast.dump(node, include_attributes=False)


class ModuleIndex:
    """Top-level definitions and imports of one legacy file at one revision."""

    def __init__(self, src):
        self.tree = ast.parse(src)
        self.defs, self.imports, self.modimports, self.preamble = {}, {}, {}, []
        for st in self.tree.body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defs[st.name] = st
            elif isinstance(st, ast.ImportFrom) and st.level == 0:
                for a in st.names:
                    self.imports[a.asname or a.name] = (st.module, a.name)
                self.preamble.append(st)
            elif isinstance(st, ast.Import):
                for a in st.names:
                    self.modimports[a.asname or a.name] = a.name
                self.preamble.append(st)
            elif isinstance(st, (ast.Assign, ast.AnnAssign)):
                tg = st.targets if isinstance(st, ast.Assign) else [st.target]
                for t in tg:
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name):
                            self.defs.setdefault(n.id, st)
                self.preamble.append(st)
            elif not (isinstance(st, ast.Expr) and isinstance(getattr(st, "value", None), ast.Constant)):
                if not isinstance(st, ast.If) or "__main__" not in ast.unparse(st.test):
                    self.preamble.append(st)


def call_graph(read, module_files, entry):
    """Static closure of the H1 entry points over the local (archive) modules. read(relpath) -> source.
    module_files: {module name: archive-relative path} (from the import audit). Attribute names are matched,
    conservatively, against the methods of every local class in the graph. Returns {(relpath, name): node}."""
    idx = {}

    def index(rel):
        if rel not in idx:
            idx[rel] = ModuleIndex(read(rel))
        return idx[rel]

    todo = [(rel, name) for rel, name in entry]
    for rel in {r for r, _ in entry}:
        todo.append((rel, "<preamble>"))
    seen = {}
    while True:
        if not todo:
            # fixed point for attribute calls: methods of every local class in the graph whose name is used as an
            # attribute anywhere in the graph (rec.concatenated_spikes_drifting, ...)
            attrs = {n.attr for nd in seen.values() for n in ast.walk(nd) if isinstance(n, ast.Attribute)}
            for (r2, nm), nd in list(seen.items()):
                if isinstance(nd, ast.ClassDef):
                    for st in nd.body:
                        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef)) and st.name in attrs \
                                and (r2, f"{nm}.{st.name}") not in seen:
                            todo.append((r2, f"{nm}.{st.name}"))
            if not todo:
                break
        rel, name = todo.pop()
        if (rel, name) in seen:
            continue
        mi = index(rel)
        if name == "<preamble>":
            node = ast.Module(body=mi.preamble, type_ignores=[])
        elif "." in name:
            cls, meth = name.split(".", 1)
            node = next(st for st in mi.defs[cls].body if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and st.name == meth)
        elif name in mi.defs:
            node = mi.defs[name]
        elif name in mi.imports and mi.imports[name][0] in module_files:
            m, n = mi.imports[name]
            todo.append((module_files[m], n))
            continue
        else:
            continue
        seen[(rel, name)] = node
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                if n.id in mi.defs or n.id in mi.imports:
                    todo.append((rel, n.id))
            elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in mi.modimports:
                m = mi.modimports[n.value.id]
                if m in module_files:
                    todo.append((module_files[m], n.attr))
        for m, f in module_files.items():
            if any(isinstance(n, ast.ImportFrom) and n.module == m for n in mi.preamble):
                todo.append((f, "<preamble>"))
    return seen


def ast_identity(module_files, rev_a=CF.PIN, rev_b=CF.PRE_DEID, entry=CF.LEGACY_ENTRY):
    """Compare every node of the call graph (built at rev_a; the union with rev_b's graph) between the two revisions.
    strict: ast.dump without docstrings; paths: also with path-construction expressions normalised (the
    substitution). Returns the record; identical = every node equal under `paths`."""
    def reader(rev):
        return lambda rel: blob_text(rev, rel)

    ga = call_graph(reader(rev_a), module_files, entry)
    gb = call_graph(reader(rev_b), module_files, entry)
    def lookup(rev, key):
        """A node reached in only one revision's graph is still compared with the same definition at the other
        revision when it exists there (graph membership can differ through a preamble alias)."""
        try:
            mi = ModuleIndex(blob_text(rev, key[0]))
        except RuntimeError:
            return None
        name = key[1]
        if name == "<preamble>":
            return ast.Module(body=mi.preamble, type_ignores=[])
        if "." in name:
            cls, meth = name.split(".", 1)
            c = mi.defs.get(cls)
            return next((st for st in getattr(c, "body", []) if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef))
                         and st.name == meth), None)
        return mi.defs.get(name)

    rows = []
    for key in sorted(set(ga) | set(gb)):
        a, b = ga.get(key), gb.get(key)
        row = dict(file=key[0], name=key[1], in_graph_a=a is not None, in_graph_b=b is not None)
        a = a if a is not None else lookup(rev_a, key)
        b = b if b is not None else lookup(rev_b, key)
        row.update(at_a=a is not None, at_b=b is not None)
        if a is not None and b is not None:
            row["strict_identical"] = norm_dump(a) == norm_dump(b)
            row["identical_modulo_paths"] = norm_dump(a, paths=True) == norm_dump(b, paths=True)
            if not row["identical_modulo_paths"]:
                ua = ast.unparse(_PathNorm().visit(_strip_doc(a))).splitlines()
                ub = ast.unparse(_PathNorm().visit(_strip_doc(b))).splitlines()
                row["diff"] = list(difflib.unified_diff(ub, ua, f"{rev_b[:8]}", f"{rev_a[:8]}", lineterm="", n=1))[:80]
        else:
            row["strict_identical"] = row["identical_modulo_paths"] = False
        rows.append(row)
    files = sorted({k[0] for k in set(ga) | set(gb)})
    blobs = {f: {"a": _try(blob_sha, rev_a, f), "b": _try(blob_sha, rev_b, f)} for f in files}
    ident = all(r["identical_modulo_paths"] for r in rows)
    return dict(rev_a=full_rev(rev_a), rev_b=full_rev(rev_b), n_nodes=len(rows), identical=ident,
                n_strict_identical=sum(r["strict_identical"] for r in rows),
                n_identical_modulo_paths=sum(r["identical_modulo_paths"] for r in rows),
                differing=[f"{r['file']}::{r['name']}" for r in rows if not r["identical_modulo_paths"]],
                blobs=blobs, nodes=rows)


def _try(fn, *a):
    try:
        return fn(*a)
    except RuntimeError:
        return None


def production_check(files, rev=CF.PRE_DEID, banked_mtime=None):
    """Commits touching the call-graph files between rev and the de-identification commit (should be none) and the
    last commit touching each file at or before rev (the code the banked parquets came from, as far as git can say)."""
    out = {}
    for f in files:
        last = git("log", "-1", "--format=%H %cI", rev, "--", f).strip()
        between = git("log", "--format=%H", f"{rev}..{CF.DEID_COMMIT}^", "--", f).split()
        out[f] = dict(last_commit_at_or_before=last, commits_between=between)
    return dict(per_file=out, banked_mtime=banked_mtime)

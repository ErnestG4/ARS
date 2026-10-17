"""T17-self (PATTERNS.md A7): did any 0b site test import legacy code from outside its scratch archive?

Replays each tree's worker import sequence (redpath/sites/_entries_<tree>.json, in order, one process per tree,
same sys.path / cwd set-up as redpath/sites.py worker) in import-only mode under an import audit hook, and
scans sys.modules after every import. RED for an entry if any module first seen at or after it has a file
outside: the run's scratch archive, the stdlib, the venv site-packages, or ARSv2's sweep/redpath harness.
The archive's rev must equal the rev each site JSON recorded, or the replay refuses.
Reported only (not part of the sealed outcome): sys.path entries added by legacy imports.
Witness: a decoy package whose import puts a decoy dir with a shadow module on sys.path must be RED; a plain
numpy import must be GREEN.
"""
import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REDPATH = HERE.parent / "redpath"
SCRATCH = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
               "scratchpad/legacy_run")
PY = "/home/combust/fmexplorer/bin/python3"


def allowed_roots(root):
    p = sysconfig.get_paths()
    return [str(Path(root).resolve()), p["stdlib"], p["platstdlib"], p["purelib"], p["platlib"],
            str(REDPATH.resolve())]


def classify(allowed):
    bad = {}
    for name, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        rf = str(Path(f).resolve())
        if not any(rf.startswith(a.rstrip("/") + "/") for a in allowed):
            bad[name] = rf
    return bad


def replay(root, modules):
    """In-process: import each module in order, record offenders newly seen after each."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root))
    os.chdir(root)
    import matplotlib
    matplotlib.use("Agg")
    allowed = allowed_roots(root)
    base_path = list(sys.path)
    seen_bad = classify(allowed)            # pre-existing (should be empty)
    out = [{"entry": "_baseline", "offenders": seen_bad}]
    for mod in modules:
        err = None
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                importlib.import_module(mod)
        except BaseException as ex:          # an import that fails imports nothing to check
            err = f"{type(ex).__name__}: {str(ex)[:200]}"
        bad = classify(allowed)
        new = {k: v for k, v in bad.items() if k not in seen_bad}
        seen_bad.update(new)
        added = [p for p in sys.path if p not in base_path]
        out.append({"entry": mod, "import_error": err, "offenders": new,
                    "sys_path_added_so_far": added, "result": "RED" if new else "GREEN"})
    return out


def worker(root, modules_json):
    print(json.dumps(replay(Path(root), json.loads(Path(modules_json).read_text()))))


def run_tree(root, modules):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(modules, f)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg", OMP_NUM_THREADS="1")
    r = subprocess.run([PY, __file__, "--worker", str(root), f.name], capture_output=True, text=True, env=env,
                       timeout=1800)
    os.unlink(f.name)
    if r.returncode != 0:
        raise SystemExit(f"replay failed: {r.stderr[-800:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def witness():
    d = Path(tempfile.mkdtemp(prefix="t17w_"))
    (d / "root").mkdir()
    (d / "live").mkdir()
    (d / "live" / "shadow_mod.py").write_text("X = 1\n")
    (d / "root" / "decoy_mod.py").write_text(
        f"import sys\nsys.path.insert(0, {str(d / 'live')!r})\nimport shadow_mod\n")
    (d / "root" / "plain_mod.py").write_text("import numpy\n")
    red = run_tree(d / "root", ["decoy_mod"])[-1]["result"]
    green = run_tree(d / "root", ["plain_mod"])[-1]["result"]
    return {"decoy": red, "plain_numpy": green, "witnesses_hold": red == "RED" and green == "GREEN"}


def main():
    w = witness()
    if not w["witnesses_hold"]:
        sys.exit(f"VOID: T17-self witnesses did not split {w}")
    report = {"witness": w, "trees": {}}
    for tree in ("main", "tip"):
        root = SCRATCH / tree
        rev = (root / ".ARCHIVED_REV").read_text().strip()
        entries = json.loads((REDPATH / "sites" / f"_entries_{tree}.json").read_text())
        recorded = {json.loads((REDPATH / "sites" / f"{e['id']}.json").read_text()).get("rev") for e in entries}
        if recorded != {rev}:
            raise SystemExit(f"REFUSED: archive {tree} at {rev}, site JSONs recorded {recorded}")
        # the worker imported e['callable'] module per entry, and arithmetic_toolkit for F03_bands
        mods = [e["callable"].split(":")[0] for e in entries]
        res = run_tree(root, mods)
        for r, e in zip(res[1:], entries):
            r["id"] = e["id"]
        report["trees"][tree] = {"rev": rev, "baseline_offenders": res[0]["offenders"], "entries": res[1:],
                                 "n_red": sum(r["result"] == "RED" for r in res[1:])}
    (HERE / "t17_self.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps({"witness": w, **{t: v["n_red"] for t, v in report["trees"].items()}}))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker(sys.argv[2], sys.argv[3])
    else:
        main()

"""Import pinned legacy code for gate witnesses and G3 (ENGINE_V2_SPEC.md §10), with the T17-self lesson built in:
the live legacy checkout and the unversioned sibling trees are blocked by a path finder, the scratch archive must
be at the pinned rev, and every module loaded from outside ARSv2/stdlib/venv must resolve inside the archive."""
import importlib
import importlib.machinery
import subprocess
import sys
import sysconfig
from pathlib import Path

PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
LEGACY_REPO = "/home/combust/fmexplorer/ARS_legacy_main"
ARCHIVE = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
               "scratchpad/legacy_run/main")
BLOCKED = ("/home/combust/fmexplorer/criticality_tool", "/home/combust/fmexplorer/riemann_explorer",
           "/home/combust/fmexplorer/brocot", "/home/combust/fmexplorer/mathtest",
           "/home/combust/fmexplorer/ARS_legacy_main")


def _blocked(p):
    rp = str(Path(p).resolve()) if p else ""
    return any(rp == b or rp.startswith(b + "/") for b in BLOCKED)


class _BlockedFinder(importlib.machinery.PathFinder):
    @classmethod
    def find_spec(cls, name, path=None, target=None):
        return importlib.machinery.PathFinder.find_spec(name, [p for p in (sys.path if path is None else path)
                                                                if not _blocked(p)], target)


def ensure_archive():
    rev_file = ARCHIVE / ".ARCHIVED_REV"
    if not rev_file.exists():
        ARCHIVE.mkdir(parents=True, exist_ok=True)
        subprocess.run(f"git -C {LEGACY_REPO} archive {PIN} | tar -x -C {ARCHIVE}", shell=True, check=True)
        rev_file.write_text(PIN + "\n")
    if rev_file.read_text().strip() != PIN:
        raise RuntimeError(f"archive at {rev_file.read_text().strip()}, pinned {PIN}")


def load(module):
    ensure_archive()
    sys.meta_path[:] = [_BlockedFinder if f is importlib.machinery.PathFinder else f for f in sys.meta_path]
    sys.dont_write_bytecode = True
    if str(ARCHIVE) not in sys.path:
        sys.path.insert(0, str(ARCHIVE))
    m = importlib.import_module(module)
    audit()
    return m


def audit():
    p = sysconfig.get_paths()
    root = Path(__file__).resolve().parent.parent
    allowed = [str(root), str(ARCHIVE), p["stdlib"], p["platstdlib"], p["purelib"], p["platlib"]]
    bad = {}
    for name, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        cand = Path(f) if name == "sitecustomize" else Path(f).resolve()
        if not any(str(cand).startswith(a.rstrip("/") + "/") for a in allowed):
            bad[name] = f
    if bad:
        raise RuntimeError(f"legacy import audit: {bad}")

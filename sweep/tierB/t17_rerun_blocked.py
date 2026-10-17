"""T17-self follow-up (PATTERNS.md A7: "A RED voids that site's TEST grade until it is re-run with the path
blocked"). Committed before its first run.

Re-runs every T17-self RED entry of the main tree through redpath/sites.py's own worker, with a path finder that
refuses any import location under the blocked roots (the live legacy checkout and the unpinned external
riemann_explorer tree), writing to t17_rerun/ (the banked redpath/sites/ is not touched). After each entry
sys.modules is scanned; any module under a blocked root voids the rerun.
Comparison with the banked site JSON, fixed here: every field except `seconds` and `via` must be equal
(json-normalised). Equal -> TEST grade restored for that entry. Different or ERROR -> the entry's TEST grade
stays void and its sites are re-graded in the ledger (UNTESTABLE with reason, for an import that needs a
blocked root).
Entries whose only offender was the replay's own multiprocessing alias (__mp_main__) are harness artefacts
of T17-self and are not re-run.
"""
import importlib.machinery
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REDPATH = HERE.parent / "redpath"
BLOCKED = ("/home/combust/fmexplorer/criticality_tool", "/home/combust/fmexplorer/riemann_explorer")
OUT = HERE / "t17_rerun"


def blocked(p):
    rp = str(Path(p).resolve()) if p else ""
    return any(rp == b or rp.startswith(b + "/") for b in BLOCKED)


class BlockedPathFinder(importlib.machinery.PathFinder):
    @classmethod
    def find_spec(cls, name, path=None, target=None):
        path = [p for p in (sys.path if path is None else path) if not blocked(p)]
        return importlib.machinery.PathFinder.find_spec(name, path, target)


def main():
    t17 = json.loads((HERE / "t17_self.json").read_text())
    red = [e["id"] for e in t17["trees"]["main"]["entries"]
           if e["result"] == "RED" and set(e["offenders"]) != {"__mp_main__"}]
    entries = [e for e in json.loads((REDPATH / "sites/_entries_main.json").read_text()) if e["id"] in red]
    assert len(entries) == len(red), (len(entries), len(red))
    sys.meta_path[:] = [BlockedPathFinder if f is importlib.machinery.PathFinder else f for f in sys.meta_path]
    sys.path.insert(0, str(REDPATH))
    import sites as S
    OUT.mkdir(exist_ok=True)
    S.OUT = OUT
    S.worker("main", entries)
    leaked = {k: getattr(m, "__file__", "") for k, m in list(sys.modules.items())
              if getattr(m, "__file__", None) and blocked(m.__file__)}
    summary = {"blocked": BLOCKED, "n": len(entries), "leaked_modules": leaked, "entries": {}}
    for e in entries:
        new = json.loads((OUT / f"{e['id']}.json").read_text())
        old = json.loads((REDPATH / "sites" / f"{e['id']}.json").read_text())
        strip = lambda d: {k: v for k, v in d.items() if k not in ("seconds", "via")}
        summary["entries"][e["id"]] = {"banked": old.get("result"), "rerun": new.get("result"),
                                       "equal": strip(new) == strip(old),
                                       "error": new.get("error")}
    summary["void"] = bool(leaked)
    summary["n_equal"] = sum(v["equal"] for v in summary["entries"].values())
    (HERE / "t17_rerun.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps({k: summary[k] for k in ("n", "n_equal", "void", "leaked_modules")}))


if __name__ == "__main__":
    main()

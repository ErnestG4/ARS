"""T09 battery (PATTERNS.md A7) for drift names whose every variant is self-contained and takes one 1-D array:
rtilde (7 variants at the pin). Each variant is extracted verbatim from its blob (A5) and run on the sealed
battery: unfolded GUE spacings N=2000 (bulk), Poisson spacings n=1e4, n=5 spacings, spacings containing a 0.
Seeds fixed (redpath/common.py generators). RED if any variant differs from the reference variant by > 1e-9
relative on any input (NaN vs a number, or an exception vs a number, counts as a difference).
Input convention, disclosed: variants whose argument is positions/events/levels/u are given cumsum([0, s]);
variants whose argument is spacings/gaps get s. The llmspec variant returns the per-ratio array; its mean is
compared (the caller's reading). These adapters are the only liberty taken.
"""
import ast
import json
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "redpath"))
import common as C  # noqa: E402

REPO = "/home/combust/fmexplorer/criticality_tool"
POSITIONAL = {"u", "events", "levels", "positions"}


def load(site):
    src = subprocess.run(["git", "-C", REPO, "cat-file", "-p", site["blob"]], capture_output=True, text=True).stdout
    fn = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.lineno == site["line"]][0]
    ns = {"np": np}
    exec(compile(ast.get_source_segment(src, fn), f"{site['path']}:{fn.name}", "exec"), ns)
    return ns[fn.name], fn.args.args[0].arg


def battery():
    gue = np.diff(C.bulk(C.semicircle_unfold(C.gue_eigs(2000, 0))))
    pois = np.random.default_rng(20261019).exponential(1.0, 10_000)
    five = np.array([0.7, 1.3, 0.9, 1.1, 1.0])
    zero = np.array([1.0, 0.0, 1.2, 0.8, 1.1, 0.0, 0.9, 1.0])
    return {"gue_2000": gue, "poisson_1e4": pois, "n5": five, "with_zero": zero}


def call(f, arg, s):
    x = np.cumsum(np.concatenate([[0.0], s])) if arg in POSITIONAL else s
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            v = f(x)
        v = float(np.mean(v)) if np.ndim(v) else float(v)
        return v
    except Exception as e:
        return f"{type(e).__name__}"


def same(a, b):
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    if np.isnan(a) or np.isnan(b):
        return np.isnan(a) and np.isnan(b)
    return abs(a - b) <= 1e-9 * max(abs(a), abs(b), 1e-300)


def main():
    inv = json.loads((HERE / "t09_inventory.json").read_text())
    vs = inv["names"]["rtilde"]
    ref_h = max(vs, key=lambda h: (sum(s["n_revs"] for s in vs[h]), h))   # as check/t09_diff.py
    B = battery()
    out = {"reference": ref_h, "variants": {}}
    fref, aref = load(vs[ref_h][0])
    rv = {k: call(fref, aref, s) for k, s in B.items()}
    for h, sites in vs.items():
        f, a = load(sites[0])
        vals = {k: call(f, a, s) for k, s in B.items()}
        diff = [k for k in B if not same(vals[k], rv[k])]
        out["variants"][h] = {"sites": [(s["path"], s["blob"]) for s in sites], "arg": a, "values": vals,
                              "differs_on": diff, "outcome": "RED" if diff else "GREEN"}
    (HERE / "t09_battery.json").write_text(json.dumps(out, indent=1) + "\n")
    for h, v in out["variants"].items():
        print(h, v["arg"], v["outcome"], v["differs_on"], {k: (round(x, 6) if isinstance(x, float) else x) for k, x in v["values"].items()})


if __name__ == "__main__":
    main()

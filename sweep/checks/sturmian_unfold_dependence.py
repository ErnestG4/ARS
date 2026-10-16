"""Is the AM = Fibonacci fingerprint a property of the spectrum or of the unfold? (0b item 2, VERIFIED.md queue)

The legacy fingerprint (cross_substrate/am_confluence.py, sturmian_hamiltonian_run.run) reads Family I axes on
canonical_spacings(poly_unfold(eigs, deg=12)) and Family II on poly_unfold(eigs) for the Fibonacci Hamiltonian,
whose spectrum is singular continuous (a Cantor set). Legacy TOOLKIT.md §9 itself says density-unfolding
statistics have no value on a singular density, where the reading becomes a free parameter of the unfold.

TEST (sealed here, before the first run): for the legacy Fibonacci Hamiltonian (sturmian_eigs at the module's
own alpha/lam/n defaults, 4 phases) and for a GUE control (dense GUE N=2000, raw eigenvalues), compute the
legacy Family I axes (FAMILY_I on canonical_spacings) and Family II (compute_family_II) after legacy
poly_unfold at deg in {6, 9, 12, 15, 18}.
  UNFOLD_DEPENDENT  if any of II.1_sigma2_L, II.2_delta3_L moves by a factor > 1.5 (max/min over deg), or any
                    Family I axis moves by > 20% of its deg-12 value;
  STABLE            otherwise.
The GUE control must come out STABLE, or the test is void (the unfold family itself is then at fault).
Runs on the writable git-archive copy of the pin (PATTERNS.md A6). Output: sweep/checks/sturmian_unfold_dependence.json
"""
import contextlib
import io
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TREE = Path("/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/"
            "scratchpad/legacy_run/main")
sys.path.insert(0, str(HERE.parent / "redpath"))
import common as C  # noqa: E402

DEGS = (6, 9, 12, 15, 18)


def axes_at(eigs_list, poly_unfold, FAMILY_I, canonical_spacings, compute_family_II):
    out = {}
    for d in DEGS:
        fI, fII = [], []
        for ev in eigs_list:
            u = poly_unfold(ev, deg=d)
            s = canonical_spacings(u)
            fI.append({k: fn(s) for k, fn in FAMILY_I.items()})
            fII.append(compute_family_II(u))
        def mean(rows, k):
            v = [r[k] for r in rows if r.get(k) is not None and np.isfinite(r[k])]
            return float(np.mean(v)) if v else None
        keysI = sorted({k for r in fI for k, v in r.items() if isinstance(v, (int, float))})
        out[d] = {**{k: mean(fI, k) for k in keysI},
                  **{k: mean(fII, k) for k in ("II.1_sigma2_L", "II.2_delta3_L", "II.3_K_tau1")}}
    return out


def verdict(tab):
    reasons = []
    for k in ("II.1_sigma2_L", "II.2_delta3_L"):
        v = [tab[d][k] for d in DEGS if tab[d].get(k) not in (None, 0)]
        if len(v) == len(DEGS) and min(v) > 0 and max(v) / min(v) > 1.5:
            reasons.append(f"{k} max/min {max(v) / min(v):.2f}")
    for k in tab[12]:
        if k.startswith("II.") or tab[12][k] in (None, 0):
            continue
        v = [tab[d][k] for d in DEGS if tab[d].get(k) is not None]
        if len(v) == len(DEGS) and max(abs(x - tab[12][k]) for x in v) > 0.2 * abs(tab[12][k]):
            reasons.append(f"{k} moves >20% of its deg-12 value")
    return ("UNFOLD_DEPENDENT" if reasons else "STABLE"), reasons


def main():
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(TREE))
    os.chdir(TREE)
    with contextlib.redirect_stdout(io.StringIO()):
        import cross_substrate.sturmian_hamiltonian_run as S
        from cross_substrate.axes import FAMILY_I, canonical_spacings, compute_family_II
    alpha = (np.sqrt(5) - 1) / 2
    phis = (0.0, 0.25, 0.5, 0.75)
    fib = [S.sturmian_eigs(alpha, p) for p in phis]
    gue = [C.gue_eigs(2000, s) for s in range(4)]
    res = {}
    for name, ev in (("fibonacci_hamiltonian", fib), ("gue_control", gue)):
        tab = axes_at(ev, S.poly_unfold, FAMILY_I, canonical_spacings, compute_family_II)
        v, why = verdict(tab)
        res[name] = dict(verdict=v, reasons=why, by_degree={str(d): tab[d] for d in DEGS})
    res["void"] = res["gue_control"]["verdict"] != "STABLE"
    res["module_defaults"] = dict(LAM=getattr(S, "LAM", None), N=getattr(S, "N", None))
    (HERE / "sturmian_unfold_dependence.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for k in ("fibonacci_hamiltonian", "gue_control"):
        print(k, res[k]["verdict"], res[k]["reasons"][:6])
    print("void:", res["void"])


if __name__ == "__main__":
    main()

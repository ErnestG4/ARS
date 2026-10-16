"""What the semicircle-radius defects do to the calibrators they generate (0b item 2, DECISIONS 2026-10-16).

Two legacy generators unfold at the wrong radius (sweep/VERIFIED.md V1, V2):
  signal_gen.make_beta_ensemble_eigenvalues  R = sqrt(2 beta n), true 2 sqrt(beta n)
  run_phase9.gen_goe_unfolded, run_phase9_extended.gen_gue_unfolded  R = 2 sqrt(N), true sqrt(2N)
For each, the legacy function is compared with the SAME source with only the radius line corrected
(text substitution checked to apply exactly once), on: local mean spacing by decile, KS of global-mean
spacings to the Wigner surmise (beta 1, 2), and Sigma2(L=10) (sweep/redpath/common.sigma2).
run_phase9* have no __main__ guard, so their generator defs are extracted verbatim (PATTERNS.md A5).
Output: sweep/calibrators/radius_impact.json
"""
import inspect
import json
import sys
from pathlib import Path

import numpy as np
from scipy import special, stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "redpath"))
import common as C  # noqa: E402

OUT = Path(__file__).resolve().parent / "radius_impact.json"
SURMISE = {1: lambda s: 1 - np.exp(-np.pi * s * s / 4),
           2: lambda s: special.erf(2 * s / np.sqrt(np.pi)) - (4 * s / np.pi) * np.exp(-4 * s * s / np.pi)}


def patched(fn_src, name, old, new, ns_extra=None):
    if fn_src.count(old) != 1:
        raise SystemExit(f"REFUSED: radius line for {name} found {fn_src.count(old)} times")
    ns = {"np": np, **(ns_extra or {})}
    exec(fn_src.replace(old, new), ns)
    return ns[name]


def measure(gen, beta, seeds=range(10)):
    ks, s2, dec = [], [], None
    for s in seeds:
        u = np.asarray(gen(s), float)
        sp = np.diff(u)
        if beta in SURMISE:
            ks.append(float(stats.kstest(sp / sp.mean(), SURMISE[beta]).statistic))
        s2.append(C.sigma2(u, 10.0, seed=s))
        if dec is None:
            dec = [round(float(sp[i].mean() / sp.mean()), 3) for i in np.array_split(np.arange(sp.size), 10)]
    return dict(ks_to_surmise=float(np.mean(ks)) if ks else None, sigma2_L10=float(np.mean(s2)),
                sigma2_L10_sd=float(np.std(s2, ddof=1)), local_mean_spacing_by_decile=dec)


def main():
    C.legacy_on_path()
    from signal_gen import make_beta_ensemble_eigenvalues as legacy_beta
    fixed_beta = patched(inspect.getsource(legacy_beta), "make_beta_ensemble_eigenvalues",
                         "R = np.sqrt(2.0 * beta * n_internal)", "R = 2.0 * np.sqrt(beta * n_internal)")
    res = {"signal_gen.make_beta_ensemble_eigenvalues": {}}
    for beta in (1, 2, 4):
        res["signal_gen.make_beta_ensemble_eigenvalues"][f"beta={beta}"] = dict(
            legacy=measure(lambda s: legacy_beta(2000, beta, s), beta),
            radius_corrected=measure(lambda s: fixed_beta(2000, beta, s), beta))
    for path, name, beta in (("run_phase9.py", "gen_goe_unfolded", 1), ("run_phase9_extended.py", "gen_gue_unfolded", 2)):
        fn, blob = C.load_def(path, name)
        src = __import__("ast").get_source_segment(
            *(lambda s: (s, [n for n in __import__("ast").parse(s).body if getattr(n, "name", "") == name][0]))(
                __import__("subprocess").run(["git", "-C", C.LEGACY, "show", f"{C.PIN}:{path}"],
                                             capture_output=True, text=True, check=True).stdout))
        fixed = patched(src, name, "R = 2 * np.sqrt(N)", "R = np.sqrt(2 * N)")
        res[f"{path}:{name}"] = dict(blob_sha256=blob, beta=beta,
                                     legacy=measure(lambda s: fn(2000, s), beta),
                                     radius_corrected=measure(lambda s: fixed(2000, s), beta))
    res["reference"] = dict(sigma2_L10_gue_formula=float(C.sigma2_gue(10.0)), sigma2_L10_poisson=10.0)
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    for k, v in res.items():
        if k == "reference":
            continue
        for kk, vv in (v.items() if "legacy" not in v else [("", v)]):
            if isinstance(vv, dict) and "legacy" in vv:
                print(k, kk, "Sigma2(10) legacy %.3f corrected %.3f" % (vv["legacy"]["sigma2_L10"],
                                                                        vv["radius_corrected"]["sigma2_L10"]))


if __name__ == "__main__":
    main()

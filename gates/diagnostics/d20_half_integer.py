"""Reported only (no rule). Timing-table S near the D19 excess (9/2 and 11/2 f_base) on session 754312389, against the
D20 threshold. Onsets sit on a ~3.0025 s lattice, so a label train's S is ~periodic in f with period f_base, and the two
targets are one half-integer alias. Pointwise p = P(chi2_2K / 2K >= S). Timing data only."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402
from engine import sf  # noqa: E402

sc = Ng.schedule("session_754312389")
fb = sc["f_base"]
t0, T = sc["start"].min(), sc["stop"].max() - sc["start"].min()
W = 6 / T
r = Ng.named_lines_d20(sc, 2.0, full=True)
sig = {"onset": sc["start"], "offset": sc["stop"]}
for col, v in (("orientation", sc["ori"]), ("temporal_frequency", sc["tf"])):
    for u in [np.nan] + sorted(set(v[~np.isnan(v)])):
        m = np.isnan(v) if np.isnan(u) else v == u
        sig[f"{col}={'blank' if np.isnan(u) else f'{u:g}'}"] = np.sort(sc["start"][m])
out = {"threshold": r["threshold"], "M": r["M"], "J": r["J"], "W": W, "targets": {}}
for tgt in (0.5, 4.5, 5.5):
    f = np.linspace(tgt * fb - W, tgt * fb + W, 9)
    rows = {k: float(sf.structure_factor(x, f, K=5, record=(t0, T)).max()) for k, x in sig.items() if x.size >= 10}
    out["targets"][str(tgt)] = {k: dict(S=s, p_pointwise=float(chi2.sf(10 * s, 10))) for k, s in
                                sorted(rows.items(), key=lambda kv: -kv[1])}
d = C.RESULTS / "diagnostics"
(d / "d20_half_integer.json").write_text(json.dumps(out, indent=1) + "\n")
for t, v in out["targets"].items():
    print(t, [(k, round(x["S"], 2), f"{x['p_pointwise']:.1e}") for k, x in list(v.items())[:3]])

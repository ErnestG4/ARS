"""D26 (Will 2026-10-28), reported only: the f = 0.72245 maximum of G0.Fibonacci at 2x. Committed before it runs.
Test 1 (truncation): is there a module point within W_res of the reading whose exact predicted height H I (H = S(k0)/I0)
matches the measured S within [0.8, 1.25]; and does the coherent prediction from a DEEP module (every point with
H I >= med/100, exact enumeration) match the measured S there within [0.8, 1.25]? Either yes -> TRUNCATION.
Otherwise the VOID stands and the probes run: (i) the measured S at the reading under K = 3, 5, 7 and untapered (K = 0) --
leakage from a neighbour depends on the taper; (ii) the strong module points within 5 W_res (H I > 10 med) as leakage
sources, with their distance in W_res. Writes gates/results/diagnostics/fib_0722.json."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import g0_known as G  # noqa: E402
from engine import farey, refs, sf  # noqa: E402

F = 0.72244996642543800
rho = (refs.TAU + 2) / 5
x = refs.fibonacci_points(20_000 / rho)
T = x[-1] - x[0]
W = farey.resolution_width(T, 5)
fg = np.arange(5 / T, 2 * rho, W / 2)
i = int(np.argmin(np.abs(fg - F)))
Sg = sf.structure_factor(x, fg, K=5)
med = float(np.median(Sg))
top = refs.fibonacci_module(2 * rho, 3.0)
H = float(sf.structure_factor(x, [top[0][0]], K=5)[0] / top[0][1])
c = (refs.TAU / np.sqrt(5)) ** 2 / (np.pi * refs.TAU) ** 2
deep = [(k, I, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho + 0.1, float(np.sqrt(H * c / (med / 100))) + 1)
        if H * I >= med / 100]
near = [dict(k=k, a=a, b=b, I=I, height=H * I, dist_W=abs(k - F) / W) for k, I, a, b in deep if abs(k - F) <= W]
S_meas = float(Sg[i])
single = [n for n in near if 0.8 <= S_meas / n["height"] <= 1.25]
win = (fg >= F - 2 * W) & (fg <= F + 2 * W)
Sp = G._coherent_S(x, fg[win], [(k, a, b) for k, _, a, b in deep])
j = int(np.argmin(np.abs(fg[win] - F)))
coh_ratio = float(S_meas / Sp[j])
trunc = bool(single) or (0.8 <= coh_ratio <= 1.25)
out = dict(f=F, W=W, S_measured=S_meas, background_median=med, H=H, n_deep=len(deep), module_points_within_W=near,
           single_point_matches=single, coherent_deep_ratio=coh_ratio, verdict="TRUNCATION" if trunc else "VOID_STANDS")
if not trunc:
    out["probe_taper"] = {f"K={k}": float(sf.structure_factor(x, [fg[i]], K=k)[0]) for k in (0, 3, 5, 7)}
    out["probe_neighbours"] = [dict(k=k, height=H * I, dist_W=abs(k - F) / W) for k, I, a, b in deep
                               if abs(k - F) <= 5 * W and H * I > 10 * med]
(C.RESULTS / "diagnostics" / "fib_0722.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print(json.dumps(out, default=float)[:3000])

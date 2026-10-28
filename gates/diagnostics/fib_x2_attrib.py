"""Reported only (no rule). G0.Fibonacci VOID attribution: the 2x row (N = 20,000/rho) re-run with the reference model's
Fourier module truncated at amax = 200 (as committed; must reproduce the 5 unexplained maxima) at amax = 400 and 800. If
the unexplained maxima vanish as amax grows, the VOID is the known-answer model's truncation, not the engine."""
import json
import sys
from pathlib import Path

sys.argv.append("--x2")                                 # 2x size via common.SIZE, read at import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import common as C  # noqa: E402
import g0_known  # noqa: E402
from engine import refs  # noqa: E402

orig = refs.fibonacci_peaks
out = {}
for amax in (200, 400, 800):
    refs.fibonacci_peaks = lambda kmax, amax=amax: orig(kmax, amax=amax)
    gate, o, ok, wf, _ = g0_known.row_fibonacci()
    out[amax] = dict(passed=bool(ok), n_unexplained=len(o["unexplained_peaks"]), unexplained=o["unexplained_peaks"],
                     n_local_max=o["n_local_max"], ratio_range=o["ratio_measured_over_coherent"], peaks_pass=o["peaks_pass"])
    print(amax, out[amax], flush=True)
refs.fibonacci_peaks = orig
(C.RESULTS / "diagnostics" / "fib_x2_attrib.json").write_text(json.dumps(out, indent=1, default=float) + "\n")

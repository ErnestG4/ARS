"""D22 pre-commit power check (D23 standing rule; D22 requires >= 0.99). Committed with its result before the D22 gate.
The D21 design at q99.5 with 1,000 calibration / 2,000 validation fails the requirement in the dominant-family case
(0.91 in a 4,000-simulation scout), so D22 sizes the sets at 2,000 calibration per family per set and 4,000 validation
per family (3 families, 2 independent sets, rate <= 1.5%, Wilson 99% upper <= 0.02). Also recorded: the D21 design and
the D21-at-q99.5 design, for the record."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import power as P  # noqa: E402

out = {"gate": "D22.power", "rule": "D23 / D22 (>= 0.99 in both scenarios)",
       "D22": P.report(2000, 0.995, 3, 2, 4000, sims=20000, seed=(20261040, 9)),
       "D21_design_q99": P.report(1000, 0.99, 3, 2, 2000, sims=20000, seed=(20261040, 10)),
       "D21_design_q995": P.report(1000, 0.995, 3, 2, 2000, sims=20000, seed=(20261040, 11))}
out["passed"] = bool(out["D22"]["min"] >= 0.99)
out["outcome"] = "PASS" if out["passed"] else "FAIL"
print(json.dumps(out, indent=1), C.write_result("D22.power", out))

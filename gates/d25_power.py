"""D25 pre-commit power check (D23 >= 0.95). Committed with its result before the D25 battery: the stationary battery
(5 negatives, 1 calibration set, max over negatives) at q99.5 with 2,000 calibration and 4,000 validation per negative;
for the record also the D15 design (q99, 1,000 / 2,000)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import power as P  # noqa: E402

out = {"gate": "D25.power", "rule": "D23 (>= 0.95, both scenarios)",
       "D25": P.report(2000, 0.995, 5, 1, 4000, sims=20000, seed=(20261045, 9)),
       "D15_design": P.report(1000, 0.99, 5, 1, 2000, sims=20000, seed=(20261045, 10))}
out["passed"] = bool(out["D25"]["min"] >= 0.95)
out["outcome"] = "PASS" if out["passed"] else "FAIL"
print(json.dumps(out, indent=1), C.write_result("D25.power", out))

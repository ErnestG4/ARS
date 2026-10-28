"""D24 (Will 2026-10-28): spec section 7 convergence, decided here and nowhere else. Usage: convergence.py
For each gate pair (committed 1x result, its .x2 result) present on disk: AGREE iff the gate outcome and every row's pass
flag are identical at 1x and 2x; otherwise the gate is VOID (section 7). Rows compared: every nested dict entry that has
a boolean `passed` (or `meets`) field, keyed by its path; a row present at only one size is reported, not compared.
Pairs whose .x2 result is missing are reported PENDING. Writes gates/results/Convergence/result.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

PAIRS = ["G0.Poisson", "G0.picket", "G0.jitter", "G0.Fibonacci", "G0.circle", "G0.lock", "G0.lock.D27", "G0.zeta-rigidity",
         "G0.Fibonacci-rigidity", "G1.units", "G1b.origin", "G3.regression", "G2.class.fresh", "G2.rate.row", "G2.lock.D25", "G4.family.D25",
         "G2.lock.D22", "G4.sched.D22"]
# G2.lock.fresh's battery and G4.family's stationary cells are superseded by D25 (Will 2026-10-28); their 2x is the D25 pair.


def rows(d, path=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            p = f"{path}/{k}"
            if isinstance(v, dict):
                for key in ("passed", "meets"):
                    if isinstance(v.get(key), bool):
                        out[p] = v[key]
                out.update(rows(v, p))
    return out


def main():
    res = {}
    for g in PAIRS:
        a, b = C.RESULTS / g / "result.json", C.RESULTS / f"{g}.x2" / "result.json"
        if not a.exists() or not b.exists():
            res[g] = dict(status="PENDING", have_1x=a.exists(), have_2x=b.exists())
            continue
        A, B = json.loads(a.read_text()), json.loads(b.read_text())
        ra, rb = rows(A), rows(B)
        common_keys = sorted(set(ra) & set(rb))
        diff = [k for k in common_keys if ra[k] != rb[k]]
        same_outcome = A.get("outcome") == B.get("outcome") or (
            g in ("G2.lock.fresh", "G4.family") and all(ra[k] == rb[k] for k in common_keys))
        res[g] = dict(status="AGREE" if (not diff and same_outcome) else "VOID", outcome_1x=A.get("outcome"),
                      outcome_2x=B.get("outcome"), rows_compared=len(common_keys), rows_differing=diff,
                      only_1x=sorted(set(ra) - set(rb)), only_2x=sorted(set(rb) - set(ra)))
        if g in ("G2.lock.fresh", "G4.family"):
            res[g]["note"] = ("2x is the stationary half only; the outcome is compared on the stationary rows (the 1x "
                              "outcome also covers the schedule half)")
    print(json.dumps(res, indent=1), C.write_result("Convergence", {"gate": "Convergence", "rule": "D24", "pairs": res}))


if __name__ == "__main__":
    main()

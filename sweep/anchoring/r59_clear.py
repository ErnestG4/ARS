"""Round 59, step 5 (PATTERNS.md A9.5, A9.5a): the per-claim clearing rule, read from the step-4 results.

A claim's F22_suspected lifts only if
  - it has at least one inventory row that needs a rerun (rigid, n > 6,400, or n unknown; not off the run path);
    a claim with none is NOT lifted (input class alone) and is listed for Will;
  - every such row has a known n and known window lengths, and every cell of the row (r59/cells/<cell>.json) reads
    WITHIN_NULL (not RED, VOID, UNRUN, NOT_RUN, DEVIATION, UNTESTABLE or ERROR, and not missing);
  - the positive control is powered at the cell's control point (r59/control/n<b>_L<L>.json: control RED, the
    jittered-lattice witness RED and the 64-phase average WITHIN_NULL) for every window length of the cell.
A RED cell raises F22_anchoring on every claim with a row in that cell.
Output: r59/clearing.json (read by ledger/f22_suspected.py) and r59/clearing_summary.json.
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R59 = HERE / "r59"


def control_state(b, L):
    p = R59 / "control" / f"n{b}_L{L:g}.json"
    if not p.exists():
        return False, f"control n={b} L={L:g} not run"
    d = json.loads(p.read_text())
    if d.get("powered"):
        return True, None
    c = d["control"]["result"]
    w = (d.get("witness_lattice") or {}).get("result")
    a = (d.get("witness_phase_avg") or {}).get("result")
    return False, f"control n={b} L={L:g} not powered (control {c}, lattice witness {w}, phase average {a})"


def main():
    rows = [json.loads(l) for l in open(R59 / "inventory.jsonl")]
    plan = {c["cell"]: c for c in map(json.loads, open(R59 / "plan.jsonl"))}
    scope = json.load(open(R59 / "scope.json"))
    claims = sorted(set(scope["claims"]) | {r["claim"] for r in rows})
    by_claim = defaultdict(list)
    for r in rows:
        by_claim[r["claim"]].append(r)
    cell_res = {}
    for cid in plan:
        p = R59 / "cells" / f"{cid}.json"
        cell_res[cid] = json.loads(p.read_text())["result"] if p.exists() else "NOT_RUN"
    out, raise_ = {}, []
    for cid in claims:
        req = [r for r in by_claim[cid] if r["rerun_required"]]
        if not req:
            out[cid] = dict(lift=False, why="no inventory row needs a rerun: not lifted by input class alone "
                                            "(A9.5 step 5; listed for Will)")
            continue
        blockers = []
        for r in req:
            if not r["n_known"]:
                blockers.append(f"{r['row_id']}: n unknown")
                continue
            if not r.get("windows_mean_spacings"):
                blockers.append(f"{r['row_id']}: window lengths unknown")
            for c in r["cells"]:
                res = cell_res[c]
                if res != "WITHIN_NULL":
                    blockers.append(f"{r['row_id']} cell {c}: {res}")
                    continue
                for L in plan[c]["windows"]:
                    ok, why = control_state(plan[c]["n_control"], L)
                    if not ok:
                        blockers.append(f"{r['row_id']} cell {c}: {why}")
        tally = Counter(b.split(": ", 1)[1].split(" (")[0] if ": " in b else b for b in blockers)
        out[cid] = dict(lift=not blockers, n_rows_needing_rerun=len(req), n_blockers=len(blockers),
                        why=("all rerun rows covered: cells WITHIN_NULL, control powered" if not blockers else
                             f"{len(blockers)} blocker(s) over {len(req)} rerun row(s): " +
                             "; ".join(f"{k} x{v}" for k, v in tally.most_common(4))),
                        blockers=blockers[:50])
    for c, res in sorted(cell_res.items()):
        if res == "RED":
            for cid in plan[c]["claims"]:
                raise_.append(dict(claim=cid, cell=c, why=f"cell {c} ({plan[c]['entry']}, n {plan[c]['n_site']}, "
                                                          f"L {plan[c]['windows']}) RED under A9.5"))
    (R59 / "clearing.json").write_text(json.dumps(dict(rule="PATTERNS.md A9.5 step 5 / A9.5a", claims=out,
                                                       raise_anchoring=raise_), indent=1, sort_keys=True) + "\n")
    summ = dict(lifted=sorted(c for c, v in out.items() if v["lift"]),
                not_lifted_by_class=sorted(c for c, v in out.items() if v["why"].startswith("no inventory row")),
                kept=sorted(c for c, v in out.items() if not v["lift"] and not v["why"].startswith("no inventory")),
                raised_anchoring=sorted({r["claim"] for r in raise_}),
                cells=dict(Counter(cell_res.values())))
    (R59 / "clearing_summary.json").write_text(json.dumps(summ, indent=1) + "\n")
    print(f"lifted {len(summ['lifted'])}; kept {len(summ['kept'])}; not lifted by class {len(summ['not_lifted_by_class'])}; "
          f"F22_anchoring raised on {len(summ['raised_anchoring'])}; cells {summ['cells']}")


if __name__ == "__main__":
    main()

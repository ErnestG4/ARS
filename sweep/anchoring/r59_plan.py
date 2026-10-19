"""Round 59, step 3 (PATTERNS.md A9.5, A9.5a): merge the inventory parts, classify each row, and write the rerun
plan. No statistic is computed.

Inputs: r59/inventory_parts/B*.jsonl (reader rows, READER grade; schema in READER_INSTRUCTIONS.md), r59/scope.json.
Outputs:
  r59/inventory.jsonl  one row per (entry, claim, input) with: row id, rigid (class rigid or UNCLEAR), large_n
                       (some n > 6,400), n_known, rerun_required (rigid or large_n), the n bins, the cells.
  r59/plan.jsonl       one row per cell: (entry, input source, n bin) -> site n (the largest n of the rows in the
                       bin), the window lengths (union over the rows), the control n (the bin's lower edge b,
                       A9.5a), the claims, the producer class and whether this pass runs it.
  r59/controls.json    the (n, L) control points the plan needs (plus n = 1,600 at L = 3, 10).
Fails closed on: a scope claim with no row, a row naming an entry the claim does not depend on, an unknown class.
"""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R59 = HERE / "r59"
RIGID = ("ZETA", "RMT", "LATTICE", "CHAIN", "SUBPOISSON", "UNCLEAR")
CLASSES = RIGID + ("NONRIGID",)
LARGE = 6400
POOL_MAX = 4800          # A9.5a: CUE(2,048) blocks available to this pass
N0 = 2048
EXTRA_CONTROL = {1600: [3.0, 10.0]}      # A9.5: round-57 power question


def bin_of(n):
    """Factor-2 bin [b, 2b), b = 100 * 2^k (n < 100 goes to b = 100 // 2^j, still a power-of-2 grid)."""
    k = math.floor(math.log2(n / 100.0))
    return int(round(100 * 2.0 ** k)) if k >= 0 else max(1, int(100 * 2.0 ** k))


def n_points(r):
    vals = []
    if isinstance(r.get("n"), int):
        vals.append(r["n"])
    if r.get("n_values"):
        vals += [int(v) for v in r["n_values"] if isinstance(v, (int, float))]
    if r.get("n_range"):
        lo, hi = (int(v) for v in r["n_range"])
        b = bin_of(lo)
        while b <= hi:                                   # every bin the range spans, at its ends inside the range
            vals += [max(lo, b), min(hi, 2 * b - 1)]
            b *= 2
    return sorted(set(v for v in vals if v > 0))


def r_for(n):
    """A9.5a: R from the CUE pool budget (R * k_n <= POOL_MAX); None = UNRUN (cost) in this pass."""
    if n <= N0:
        return 400
    k = math.ceil(n / N0) + 2
    for R in (400, 200, 100):
        if R * k <= POOL_MAX:
            return R
    return None


def producer(r):
    src = (r.get("source") or "") + " " + (r.get("preprocessing") or "")
    cls = r["rigidity"].split(":")[0]
    if r["source_kind"] == "none" or "not run" in (r.get("input") or "").lower():
        return "NOT_ON_PATH"
    if cls == "ZETA" and any(s in src for s in ("odlyzko_zeros1", "odlyzko_zeros6", "zeros_2000")) \
            and "t_synth" not in src and "joint_q_profile" not in (r.get("call_path") or ""):
        return "ZETA_FILE"
    if r["entry"] == "arithmetic_toolkit:fano_curve" and "joint_q_profile" in (r.get("call_path") or ""):
        return "PIPELINE_TSYNTH"
    if r["source_kind"] == "generator":
        return "FROZEN_GENERATOR"
    return "PIPELINE_DATA"


def main():
    scope = json.load(open(R59 / "scope.json"))
    parts = sorted((R59 / "inventory_parts").glob("B*.jsonl"))
    rows = []
    for p in parts:
        for i, line in enumerate(open(p)):
            if line.strip():
                r = json.loads(line)
                r["row_id"] = f"{p.stem}:{i:04d}"
                rows.append(r)
    claims_scope = set(scope["claims"]) | {"RIGIDGATE_RATE_ANNOTATIONS"}
    seen = {r["claim"] for r in rows}
    if claims_scope - seen:
        raise SystemExit(f"REFUSED: scope claims with no inventory row: {sorted(claims_scope - seen)}")
    for r in rows:
        if r["entry"] is not None and r["entry"] not in scope["claims"].get(r["claim"], {}):
            raise SystemExit(f"REFUSED: row {r['row_id']} names {r['entry']}, not a dependency of {r['claim']}")
        cls = r["rigidity"].split(":")[0]
        if cls not in CLASSES:
            raise SystemExit(f"REFUSED: row {r['row_id']} class {r['rigidity']}")
        pts = n_points(r)
        r["class"] = cls
        r["rigid"] = cls in RIGID
        r["n_points"] = pts
        r["n_known"] = bool(pts)
        r["large_n"] = any(v > LARGE for v in pts)
        r["not_on_path"] = producer(r) == "NOT_ON_PATH"
        r["producer"] = producer(r)
        r["rerun_required"] = ((r["rigid"] or r["large_n"] or not r["n_known"]) and r["entry"] is not None
                               and not r["not_on_path"])
    cells = {}
    for r in rows:
        if not r["rerun_required"] or not r["n_known"]:
            r["cells"] = []
            continue
        by_bin = defaultdict(list)
        for v in r["n_points"]:
            by_bin[bin_of(v)].append(v)
        r["cells"] = []
        for b, vs in sorted(by_bin.items()):
            key = json.dumps([r["entry"], r["source"], r.get("preprocessing"), r.get("input"), b])
            cid = "c" + hashlib.sha1(key.encode()).hexdigest()[:10]
            c = cells.setdefault(cid, dict(cell=cid, entry=r["entry"], input=r.get("input"), source=r["source"],
                                           preprocessing=r.get("preprocessing"), class_=r["class"],
                                           producer=r["producer"], bin=b, n_values=set(), windows=set(),
                                           windows_unknown=False, claims=set(), rows=[]))
            c["n_values"] |= set(vs)
            w = r.get("windows_mean_spacings")
            if w:
                c["windows"] |= {float(x) for x in w}
            else:
                c["windows_unknown"] = True
            c["claims"].add(r["claim"])
            c["rows"].append(r["row_id"])
            r["cells"].append(cid)
    controls = defaultdict(set)
    plan = []
    for cid, c in sorted(cells.items()):
        site_n = max(c["n_values"])
        c.update(n_site=site_n, n_control=c["bin"], R_site=r_for(site_n), R_control=r_for(c["bin"]),
                 n_values=sorted(c["n_values"]), windows=sorted(c["windows"]), claims=sorted(c["claims"]))
        pre = (c.get("preprocessing") or "") + " " + (c.get("source") or "")
        c["runnable_this_pass"] = c["producer"] in ("ZETA_FILE",) and c["R_site"] is not None \
            and not c["windows_unknown"] and not any(k in pre for k in ("order A", "central 1000", "unfold_zeta(gam)"))
        # (the same exclusions as r59_run.zcell_spec: the claim's own ordering / windowing pipeline is not
        # reproduced in this pass)
        if not c["windows_unknown"]:
            controls[c["bin"]] |= set(c["windows"])
        c["class"] = c.pop("class_")
        plan.append(c)
    for n, Ls in EXTRA_CONTROL.items():
        controls[n] |= set(Ls)
    R59.mkdir(exist_ok=True)
    with open(R59 / "inventory.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    with open(R59 / "plan.jsonl", "w") as f:
        for c in plan:
            f.write(json.dumps(c, sort_keys=True) + "\n")
    ctl = {str(n): dict(L=sorted(Ls), R=r_for(n)) for n, Ls in sorted(controls.items())}
    (R59 / "controls.json").write_text(json.dumps(ctl, indent=1) + "\n")
    print(f"rows {len(rows)}; rerun-required {sum(r['rerun_required'] for r in rows)}; cells {len(plan)}; "
          f"runnable this pass {sum(c['runnable_this_pass'] for c in plan)}; control n points {len(ctl)}")


if __name__ == "__main__":
    main()


def fmt_n(v):
    return f"{v:,}"


def write_md():
    """sweep/anchoring/INVENTORY_R59.md from r59/inventory.jsonl, r59/plan.jsonl and r59/controls.json."""
    rows = [json.loads(l) for l in open(R59 / "inventory.jsonl")]
    plan = [json.loads(l) for l in open(R59 / "plan.jsonl")]
    ctl = json.load(open(R59 / "controls.json"))
    by_claim = defaultdict(list)
    for r in rows:
        by_claim[r["claim"]].append(r)
    L = ["# INVENTORY_R59 — inputs and sample sizes behind the 39 T22 entries (round 59, step 3)", "",
         "Rule: PATTERNS.md A9.5 (step 3) and A9.5a. Machine-readable: `r59/inventory.jsonl` (one row per entry, "
         "claim and input), `r59/plan.jsonl` (rerun cells), `r59/controls.json` (control points). Generator: "
         "`r59_plan.py` from the reader parts `r59/inventory_parts/B1–B6.jsonl` (READER grade; instructions in "
         "`r59/inventory_parts/READER_INSTRUCTIONS.md`). No statistic was computed for this inventory.", ""]
    L += ["## Summary", "",
          f"- Rows: {len(rows)} over {len(by_claim)} claims (the 112-claim scope of step 2; "
          f"RIGIDGATE_RATE_ANNOTATIONS reaches no entry).",
          f"- Entries with a dependent claim: {len({r['entry'] for r in rows if r['entry']})} of 39; the other "
          "entries (the ten arsrh A5 copies, run_primes_scaling, the approximability panels, dimension_theory_check, "
          "sturmian box_counts, extract_modular_bin_events, intermittency.fano_factor, lcap.policy_rederive, "
          "phase22a, rf_lenses rate_variability, sessionK) have no ledger claim depending on them.",
          f"- Rows needing a rerun (rigid, n > 6,400, or n unknown; not off-path): "
          f"{sum(r['rerun_required'] for r in rows)}; off the claim's run path: "
          f"{sum(r['not_on_path'] for r in rows)}; n unknown: {sum(not r['n_known'] for r in rows)}.",
          f"- Rows whose site output feeds the claim's verdict statistic (reader's call): "
          f"{sum(r['on_verdict_path'] == 'yes' for r in rows)} yes, "
          f"{sum(r['on_verdict_path'] == 'unclear' for r in rows)} unclear, "
          f"{sum(r['on_verdict_path'] == 'no' for r in rows)} no (informative only; it removes no row).", ""]
    L += ["## Claims by rigid class used (rows on the run path)", "",
          "| class | claims | rows | n range (all known n) |", "|---|---|---|---|"]
    for cls in ("ZETA", "RMT", "LATTICE", "CHAIN", "SUBPOISSON", "UNCLEAR", "NONRIGID"):
        rs = [r for r in rows if r["class"] == cls and not r["not_on_path"]]
        ns = [v for r in rs for v in r["n_points"]]
        L.append(f"| {cls} | {len({r['claim'] for r in rs})} | {len(rs)} | "
                 f"{fmt_n(min(ns)) + '–' + fmt_n(max(ns)) if ns else '—'} |")
    rig = {c for c, rs in by_claim.items() if any(r["rigid"] and not r["not_on_path"] for r in rs)}
    large = {c for c, rs in by_claim.items() if any(r["large_n"] and not r["not_on_path"] for r in rs)}
    L += ["", f"- Claims with at least one rigid input on the run path: {len(rig)}; with n > 6,400: {len(large)}; "
          f"with neither: {len(set(by_claim) - rig - large)}.", ""]
    L += ["## Per entry", "", "| entry | claims | rows | classes (rows) | n range |", "|---|---|---|---|---|"]
    by_e = defaultdict(list)
    for r in rows:
        by_e[r["entry"]].append(r)
    for e, rs in sorted(by_e.items(), key=lambda kv: str(kv[0])):
        ns = [v for r in rs for v in r["n_points"]]
        cc = defaultdict(int)
        for r in rs:
            cc[r["class"]] += 1
        L.append(f"| `{e}` | {len({r['claim'] for r in rs})} | {len(rs)} | "
                 f"{', '.join(f'{k} {v}' for k, v in sorted(cc.items()))} | "
                 f"{fmt_n(min(ns)) + '–' + fmt_n(max(ns)) if ns else '—'} |")
    L += ["", "## Per claim", "",
          "| claim | rows | rigid classes on path | n range | rerun rows | unknown n | cells | cells this pass |",
          "|---|---|---|---|---|---|---|---|"]
    cells = {c["cell"]: c for c in plan}
    for cid, rs in sorted(by_claim.items()):
        ns = [v for r in rs for v in r["n_points"]]
        rc = sorted({r["class"] for r in rs if r["rigid"] and not r["not_on_path"]})
        cs = {c for r in rs for c in r["cells"]}
        L.append(f"| {cid} | {len(rs)} | {', '.join(rc) or '—'} | "
                 f"{fmt_n(min(ns)) + '–' + fmt_n(max(ns)) if ns else '—'} | {sum(r['rerun_required'] for r in rs)} | "
                 f"{sum(r['rerun_required'] and not r['n_known'] for r in rs)} | {len(cs)} | "
                 f"{sum(cells[c]['runnable_this_pass'] for c in cs)} |")
    none = sorted(c for c, rs in by_claim.items() if not any(r["rerun_required"] for r in rs))
    L += ["", "## Claims with no row needing a rerun (not lifted by input class alone; for Will)", "",
          ", ".join(none) or "none", ""]
    from collections import Counter
    pc = Counter(c["producer"] for c in plan)
    L += ["## Rerun plan", "",
          f"- Cells: {len(plan)} ({', '.join(f'{k} {v}' for k, v in sorted(pc.items()))}). A cell is (entry, "
          "input source, factor-2 n bin); the site runs at the bin's largest n, the control at the bin's lower "
          "edge (A9.5a).",
          f"- Runnable in this pass (A9.5a: ZETA_FILE with an R): {sum(c['runnable_this_pass'] for c in plan)}; "
          f"cells whose n exceeds the pool (UNRUN, cost): {sum(c['R_site'] is None for c in plan)}.",
          "- How inputs are produced: ZETA_FILE: disjoint stretches of n zeros from `odlyzko_zeros6.txt` (the "
          "claim's own first), through the claim's own unfolding extracted verbatim; FROZEN_GENERATOR: 20 seeds "
          "through the claim's generator under the frozen finder; PIPELINE_TSYNTH: the claim's data through "
          "`joint_q_profile`'s band pooling to `t_synth` per q; PIPELINE_DATA: the claim's data pipeline.", "",
          "| cell | entry | producer | class | n (site) | windows | claims | this pass |", "|---|---|---|---|---|---|---|---|"]
    for c in sorted(plan, key=lambda c: (not c["runnable_this_pass"], c["producer"], c["entry"], c["n_site"])):
        if c["runnable_this_pass"] or c["producer"] == "ZETA_FILE":
            L.append(f"| {c['cell']} | `{c['entry']}` | {c['producer']} | {c['class']} | {fmt_n(c['n_site'])} | "
                     f"{', '.join(f'{w:g}' for w in c['windows'])} | {', '.join(c['claims'])} | "
                     f"{'run' if c['runnable_this_pass'] else 'not run'} |")
    L += ["", f"(The other {sum(c['producer'] != 'ZETA_FILE' for c in plan)} cells are listed in `r59/plan.jsonl`.)",
          "", "## Control points", "", "| n (bin edge) | R | L (mean spacings) |", "|---|---|---|"]
    for n, v in ctl.items():
        L.append(f"| {fmt_n(int(n))} | {v['R'] if v['R'] else 'UNRUN (cost)'} | "
                 f"{', '.join(f'{x:g}' for x in v['L'])} |")
    (HERE / "INVENTORY_R59.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    write_md()

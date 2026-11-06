# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18e analysis (Will, 2026-11-05), committed BEFORE the run. Descriptive.

**Signatures (Will, verbatim):** "Untwisted-structure prediction: the crossing stays at about 0.12 k* for every D′.
Between-conductors prediction: the crossing moves down about ∝ 1/D′. Use coarser bins than L18c(c) so single bins
don't decide the crossing."

**Crossing estimator** (quarter-decade k/k* bins, edges 10^(−3 + j/4); bins with ≥ 50 values):
- the crossing x_c (in units of k*) is the lower edge of the first bin at x ≥ 0.01 with mean c < 0 at z ≤ −3
  (z = mean/(SD/√count)), provided some bin below it has z ≥ +3;
- otherwise undefined.
- The ±3 thresholds and the quarter-decade bins (about 60 to 250,000 values per bin at k* of 7·10⁴–3.4·10⁵) keep single
  noisy bins from deciding it.
- The resolution is a factor 10^¼ = 1.78. The two predictions differ by 13/5 = 2.6 and 17/5 = 3.4.

**Readings,** per D′ ∈ {13, 17}:
- r_f = x_c(D′)/x_c(5) per field (fields where both are defined), and the median over fields (≥ 7 fields needed,
  else UNDETERMINED);
- **UNTWISTED** iff the median r ∈ [1/1.5, 1.5];
- **BETWEEN-CONDUCTORS** iff the median r ∈ [(5/D′)/1.5, 1.5·(5/D′)], i.e. [0.256, 0.577] for 13 and
  [0.196, 0.441] for 17;
- otherwise NEITHER. The intervals do not overlap.
- Also reported: x_c per field and D′ in k* units, the D′ = 5 median against L18c's ≈ 0.12, and the positive
  part's magnitude (mean c over 10⁻³ ≤ x < 0.03) per D′.

**Validity:** status DONE and the D′ = 5 anchor (L18c's k/k* bins bit for bit) in every field; else VOID / INCOMPLETE.

    python fn1_l18e_analyse.py run RUN_JSON OUT_REL
    python fn1_l18e_analyse.py selftest OUT_REL
TOOLKIT §9.I: safeio.enforce(); output to scratch.
"""
import json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
ZT = 3.0
MINC = 50


def crossing(bins):
    seen_pos = False
    for b in bins:
        n, m, sd = b["count"], b["c"]["mean"], b["c"]["sd"]
        if n < MINC or m is None or not sd:
            continue
        z = m / (sd / math.sqrt(n))
        if b["lo"] >= 0.01 - 1e-12 and seen_pos and z <= -ZT:
            return b["lo"]
        if z >= ZT:
            seen_pos = True
    return None


def lowk(bins):
    v = [(b["count"], b["c"]["mean"]) for b in bins if b["count"] and b["lo"] >= 1e-3 - 1e-12 and b["hi"] <= 0.03 + 1e-9]
    n = sum(c for c, _ in v)
    return sum(c * m for c, m in v) / n if n else None


def analyse(run):
    out = dict(run_status=run["status"])
    fs = run["fields"]
    if run["status"].startswith("VOID") or any(not fs[f]["D"]["5"].get("anchor_l18c", False) for f in fs):
        out["reading"] = "VOID (anchor)"; return out
    if run["status"] != "DONE" or sorted(fs) != sorted(H1):
        out["reading"] = f"INCOMPLETE ({run['status']}); no reading"; return out
    xc = {dp: {f: crossing(fs[f]["D"][dp]["bins_q"]) for f in H1} for dp in ("5", "13", "17")}
    low = {dp: {f: lowk(fs[f]["D"][dp]["bins_q"]) for f in H1} for dp in ("5", "13", "17")}
    out["crossing_kstar_units"] = xc
    out["lowk_mean_c"] = low
    x5 = [v for v in xc["5"].values() if v is not None]
    out["median_crossing_D5"] = statistics.median(x5) if x5 else None
    rd = {}
    for dp in ("13", "17"):
        r = [xc[dp][f] / xc["5"][f] for f in H1 if xc[dp][f] is not None and xc["5"][f] is not None]
        if len(r) < 7:
            rd[dp] = dict(n=len(r), reading="UNDETERMINED (fewer than 7 fields with both crossings)"); continue
        med = statistics.median(r)
        b = 5 / int(dp)
        lab = ("UNTWISTED" if 1 / 1.5 <= med <= 1.5 else
               ("BETWEEN-CONDUCTORS" if b / 1.5 <= med <= 1.5 * b else "NEITHER"))
        rd[dp] = dict(n=len(r), ratios=r, median_ratio=med, between_interval=[b / 1.5, 1.5 * b], reading=lab)
    out["ratios"] = rd
    out["reading"] = {dp: rd[dp]["reading"] for dp in rd}
    return out


def synthetic(mode):
    edges = [10 ** (-3 + j / 4) for j in range(17)]
    run = dict(status="DONE", fields={})
    for f in H1:
        fo = dict(D={})
        for dp in ("5", "13", "17"):
            xcr = 0.12 if mode == "untwisted" else 0.12 * 5 / int(dp)
            rows = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                xm = math.sqrt(lo * hi)
                m = 0.05 if xm < xcr else (-0.05 if xm < 3 * xcr else 0.0)
                rows.append(dict(lo=lo, hi=hi, count=10000, c=dict(mean=m, sd=0.9)))
            fo["D"][dp] = dict(bins_q=rows, anchor_l18c=True)
        run["fields"][f] = fo
    return run


def selftest():
    res = {}
    for mode, want in (("untwisted", "UNTWISTED"), ("between", "BETWEEN-CONDUCTORS")):
        a = analyse(synthetic(mode))
        res[mode] = dict(reading=a["reading"], ok=all(v == want for v in a["reading"].values()))
    r = synthetic("untwisted"); r["fields"]["-7"]["D"]["5"]["anchor_l18c"] = False
    res["anchor"] = dict(ok=analyse(r)["reading"].startswith("VOID"))
    r = synthetic("untwisted"); r["status"] = "STOPPED (cost)"
    res["stopped"] = dict(ok=analyse(r)["reading"].startswith("INCOMPLETE"))
    r = synthetic("untwisted")
    for f in H1[:3]:
        for b in r["fields"][f]["D"]["13"]["bins_q"]:
            b["c"]["mean"] = 0.0
    a = analyse(r)
    res["undetermined"] = dict(reading=a["reading"], ok=a["reading"]["13"].startswith("UNDETERMINED"))
    res["all_ok"] = all(v["ok"] for v in res.values())
    return res


def main(argv):
    if argv[0] == "selftest":
        res = selftest()
        p = safeio.write_json(safeio.scratch(argv[1]), res, overwrite=True)
        print(json.dumps(res, indent=1)); print("written", p)
        return 0 if res["all_ok"] else 1
    run = safeio.read_json(argv[1])
    res = analyse(run)
    res["inputs"] = dict(run_sha256=safeio.sha256_file(argv[1]))
    p = safeio.write_json(safeio.scratch(argv[2]), res, overwrite=True)
    print(json.dumps(res["reading"], indent=1)); print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

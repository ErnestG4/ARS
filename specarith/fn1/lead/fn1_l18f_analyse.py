# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18f analysis (Will, 2026-11-05 evening), committed BEFORE the run. Descriptive. Fresh characters D′ = 29, 41.

**Signatures (Will's L18e signatures, carried over; re-keyed to the end of the positive part):**
- Untwisted structure: the positive low-k part of c(k) ends at the same k/k* for every D′ (D′ = 5: about 0.1 k*).
- Between conductors: it ends at about (5/D′) × the D′ = 5 end, i.e. about 0.017 k* (29) and 0.012 k* (41).
- Why re-keyed (not the first strong negative bin): the sum rule records the negative lobe as forced (Σ_k c ≈ 0 once
  R⁺ − R⁻ → 0 past saturation), so its place partly reflects the bookkeeping. The open item is the positive part.

**Estimator** (POOLED over the nine h = 1 fields, bin by bin, on eighth-decade k/k* bins, edges 10^(−3 + j/8)):
- pooled mean c = Σ_f n_f m_f / Σ_f n_f, SE = √(Σ_f n_f sd_f²) / Σ_f n_f, z = mean/SE (c(k) independent across k, as
  in the L18e report and the sum rule); bins with a pooled count below 200 are skipped;
- **start:** the first bin with z ≥ +3;
- **walk up** from the start; the run ends at the first bin b with z ≤ −2, or with z < +1 when the next bin also has
  z < +1 (one isolated dip below +1 does not end it);
- the +1 run threshold was set on synthetic data before this commit: with +2, the low-count bins near 10⁻³ k*
  (pooled z of about 2 for c = 0.05) ended about 10% of runs prematurely; with +1 the premature-end rate is about 1%,
  at the cost of overshooting the true end by a bin or two, which the factor 2 below absorbs;
- **x_end(D′)** = the lower edge of b, in k* units; undefined if there is no start or no end below 10 k*.
- Pooling is in k* units, the unit both signatures are stated in. Per-field ends are reported descriptively only (a
  single field's eighth-decade bin has z of about 1–2 in the positive part).

**Readings,** per D′ ∈ {29, 41}, on r = x_end(D′)/x_end(5):
- **UNDETERMINED** if x_end(5) or x_end(D′) is undefined;
- **UNTWISTED** iff r ∈ [1/2, 2];
- **BETWEEN-CONDUCTORS** iff r ∈ [(5/D′)/2, 2·(5/D′)], i.e. [0.086, 0.345] (29) and [0.061, 0.244] (41);
- **NEITHER** otherwise. The intervals are disjoint. The factor 2 (L18e used 1.5) covers the quantisation: each end
  is read to one eighth-decade bin (×1.33), so a ratio of two ends can be off by up to ×1.78 with no noise.
- Also reported: x_end per D′, the pooled z table, the positive part's pooled mean c, and per-field ends.

**Power** (`selftest` runs it; committed with the result): synthetic pooled bins with the record's per-field k* and
counts, per-value SD 0.6 (the D′ = 5 record's 0.47–0.65 in the low bins), reference D′ = 5 truth "+0.05 below 0.1 k*,
−0.05 on [0.1, 0.178) k*, 0 above", and test truths with positive level A ∈ {0.03, 0.05} and a lobe of depth B ∈ {0, A}
just above the end: end at 0.1 k* (untwisted) or 0.1·5/D′ (between). P(correct reading) per truth, 2,000 draws each.
Result at this commit (FN1_L18F_ANALYSE_SELFTEST.json), P(correct) for D′ 29 / 41:
- with a lobe (B = A): A 0.05: 0.999 / 0.998 (between), 0.999 / 0.999 (untwisted); A 0.03: 0.980 / 0.917, 0.987 / 0.986;
- no lobe (B = 0): A 0.05: 0.93 / 0.94, 0.94 / 0.93; A 0.03: 0.93 / 0.87, 0.92 / 0.93.
- So the 0.95 target holds only with a lobe. Without one the end is overshot by several bins (mostly NEITHER), and
  for D′ = 41 at A = 0.03 the narrow positive part sometimes never reaches z = 3 (UNDETERMINED). Misreadings as the
  other signature are rare: at most 0.05% with a lobe, but 2–3% for a between-conductors truth with no lobe (the
  overshoot reaches the untwisted interval). Checked with 1,000 further draws per truth before this commit.

**Validity:** status DONE, all nine fields, and the D′ = 5 anchor (L18e's quarter-decade bins bit for bit) in every
field; else VOID / INCOMPLETE.

    python fn1_l18f_analyse.py run RUN_JSON OUT_REL
    python fn1_l18f_analyse.py selftest OUT_REL
TOOLKIT §9.I: safeio.enforce(); output to scratch.
"""
import json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
EDGES_E = [10 ** (-3 + j / 8) for j in range(33)]
Z_START, Z_RUN, Z_NEG = 3.0, 1.0, -2.0
MINC = 200
FACTOR = 2.0
KSTAR = {"-7": 335850, "-8": 314159, "-11": 267916, "zi": 222144, "-19": 203853, "zw": 171007, "-43": 135507,
         "-67": 108557, "-163": 69599}          # rounded, simulation only (the run record carries the exact k*)


def pooled(fields, dp):
    rows = []
    nb = len(fields[H1[0]]["D"][dp]["bins_e"])
    for j in range(nb):
        bs = [fields[f]["D"][dp]["bins_e"][j] for f in H1]
        bs = [b for b in bs if b["count"] and b["count"] > 1 and b["c"]["sd"] is not None]
        n = sum(b["count"] for b in bs)
        lo = fields[H1[0]]["D"][dp]["bins_e"][j]["lo"]
        if n < MINC:
            rows.append(dict(lo=lo, count=n, mean=None, se=None, z=None)); continue
        m = sum(b["count"] * b["c"]["mean"] for b in bs) / n
        se = math.sqrt(sum(b["count"] * b["c"]["sd"] ** 2 for b in bs)) / n
        rows.append(dict(lo=lo, count=n, mean=m, se=se, z=m / se))
    return rows


def x_end(rows):
    zs = [(r["lo"], r["z"]) for r in rows if r["z"] is not None]
    st = next((i for i, (_, z) in enumerate(zs) if z >= Z_START), None)
    if st is None:
        return None, None
    for i in range(st + 1, len(zs)):
        lo, z = zs[i]
        if z <= Z_NEG:
            return lo, zs[st][0]
        if z < Z_RUN and (i + 1 == len(zs) or zs[i + 1][1] < Z_RUN):
            return lo, zs[st][0]
    return None, zs[st][0]


def label(r, dp):
    b = 5 / dp
    if 1 / FACTOR <= r <= FACTOR:
        return "UNTWISTED"
    if b / FACTOR <= r <= FACTOR * b:
        return "BETWEEN-CONDUCTORS"
    return "NEITHER"


def analyse(run):
    out = dict(run_status=run["status"])
    fs = run["fields"]
    if run["status"].startswith("VOID") or any(not fs[f]["D"]["5"].get("anchor_l18e", False) for f in fs):
        out["reading"] = "VOID (anchor)"; return out
    if run["status"] != "DONE" or sorted(fs) != sorted(H1):
        out["reading"] = f"INCOMPLETE ({run['status']}); no reading"; return out
    pr = {dp: pooled(fs, dp) for dp in ("5", "29", "41")}
    ends = {dp: x_end(pr[dp]) for dp in pr}
    out["pooled_z"] = {dp: [(r["lo"], r["z"]) for r in pr[dp]] for dp in pr}
    out["x_end"] = {dp: ends[dp][0] for dp in pr}
    out["x_start"] = {dp: ends[dp][1] for dp in pr}
    out["positive_part_mean_c"] = {}
    for dp in pr:
        s, e = ends[dp][1], ends[dp][0]
        sel = [r for r in pr[dp] if r["mean"] is not None and s is not None and e is not None and s <= r["lo"] < e]
        n = sum(r["count"] for r in sel)
        out["positive_part_mean_c"][dp] = sum(r["count"] * r["mean"] for r in sel) / n if n else None
    rd = {}
    x5 = ends["5"][0]
    for dp in ("29", "41"):
        xd = ends[dp][0]
        if x5 is None or xd is None:
            rd[dp] = dict(reading="UNDETERMINED (no defined end of the positive part)"); continue
        r = xd / x5
        rd[dp] = dict(ratio=r, between_interval=[5 / int(dp) / FACTOR, FACTOR * 5 / int(dp)],
                      untwisted_interval=[1 / FACTOR, FACTOR], reading=label(r, int(dp)))
    out["ratios"] = rd
    out["reading"] = {dp: rd[dp]["reading"] for dp in rd}
    # descriptive only: per-field ends with the same rule on single fields
    pf = {}
    for f in H1:
        one = {f: fs[f]}
        pf[f] = {}
        for dp in ("5", "29", "41"):
            rows = []
            for b in fs[f]["D"][dp]["bins_e"]:
                ok = b["count"] and b["count"] > 1 and b["c"]["sd"]
                rows.append(dict(lo=b["lo"], z=(b["c"]["mean"] / (b["c"]["sd"] / math.sqrt(b["count"]))) if ok else None))
            pf[f][dp] = x_end(rows)[0]
    out["per_field_x_end_descriptive"] = pf
    return out


def _nint(a, b):
    """number of integers k with a <= k < b (a, b real)."""
    return max(math.ceil(b) - math.ceil(a), 0)


def _means(ks, A, xe, B):
    out = []
    for lo, hi in zip(EDGES_E[:-1], EDGES_E[1:]):
        a, b = lo * ks, hi * ks
        n = _nint(a, b)
        pos = _nint(a, min(b, xe * ks))
        neg = _nint(max(a, xe * ks), min(b, xe * 10 ** 0.25 * ks))
        out.append((lo, hi, n, (A * pos - B * neg) / n if n else 0.0))
    return out


_CACHE = {}


def synthetic(rng, truth, A, B, sd=0.6, noise=True):
    run = dict(status="DONE", fields={})
    for f in H1:
        fo = dict(D={})
        for dp in ("5", "29", "41"):
            key = (f, dp) + ((0.05, 0.1, 0.05) if dp == "5" else
                             (A, 0.1 if truth == "untwisted" else 0.1 * 5 / int(dp), B))
            if key not in _CACHE:
                _CACHE[key] = _means(KSTAR[f], *key[2:])
            rows = []
            for lo, hi, n, mu in _CACHE[key]:
                m = mu + (rng.standard_normal() * sd / math.sqrt(n) if (noise and n) else 0.0)
                rows.append(dict(lo=lo, hi=hi, count=n, c=dict(mean=m if n else None, sd=sd if n > 1 else None)))
            fo["D"][dp] = dict(bins_e=rows, anchor_l18e=True)
        run["fields"][f] = fo
    return run


def power(draws=2000, seed=20261105):
    rng = np.random.default_rng(seed)
    res = {}
    for truth, want in (("untwisted", "UNTWISTED"), ("between", "BETWEEN-CONDUCTORS")):
        for A in (0.03, 0.05):
            for B in (0.0, A):
                hits = {"29": 0, "41": 0}
                for _ in range(draws):
                    a = analyse(synthetic(rng, truth, A, B))
                    for dp in hits:
                        hits[dp] += a["reading"][dp] == want
                res[f"{truth} A={A} B={B}"] = {dp: hits[dp] / draws for dp in hits}
    return res


def selftest(draws=2000):
    rng = np.random.default_rng(1)
    res = {}
    for truth, want in (("untwisted", "UNTWISTED"), ("between", "BETWEEN-CONDUCTORS")):
        a = analyse(synthetic(rng, truth, 0.05, 0.05, noise=False))
        res[truth] = dict(reading=a["reading"], x_end=a["x_end"], ok=all(v == want for v in a["reading"].values()))
    r = synthetic(rng, "untwisted", 0.05, 0.05, noise=False); r["fields"]["-7"]["D"]["5"]["anchor_l18e"] = False
    res["anchor"] = dict(ok=analyse(r)["reading"].startswith("VOID"))
    r = synthetic(rng, "untwisted", 0.05, 0.05, noise=False); r["status"] = "STOPPED (cost)"
    res["stopped"] = dict(ok=analyse(r)["reading"].startswith("INCOMPLETE"))
    r = synthetic(rng, "untwisted", 0.0, 0.0, noise=False)
    a = analyse(r)
    res["no_positive_part"] = dict(reading=a["reading"], ok=all(v.startswith("UNDETERMINED") for v in a["reading"].values()))
    # one isolated dip inside the positive run must not end it
    r = synthetic(rng, "untwisted", 0.05, 0.05, noise=False)
    for f in H1:
        r["fields"][f]["D"]["29"]["bins_e"][12]["c"]["mean"] = 0.0          # [0.0316, 0.0422)
    a = analyse(r)
    res["single_dip"] = dict(x_end=a["x_end"]["29"], ok=a["reading"]["29"] == "UNTWISTED")
    res["all_ok"] = all(v["ok"] for v in res.values())
    res["power"] = power(draws)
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

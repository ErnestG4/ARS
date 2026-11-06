# SPDX-License-Identifier: AGPL-3.0-or-later
"""L13 lattice candidate, ℤ[ω] β grid (Will, 2026-11-05 evening; descriptive; signatures committed before computing).

Brief (verbatim): "ℤ[ω] β grid (signatures committed before computing, cost first; run tonight): β 0.5375–0.575 in
0.00625 steps, same slice method. Lattice prediction: the switch falls at K/k* in [0.7, 1.5] with ℤ[ω]'s derived k*
(about 1.21√X). That puts it about 0.013 lower in β than ℤ[i]'s, so the two fields collapse when plotted against K/k*.
Alternative (anything tied to K or β alone): the same switch β as ℤ[i]. State the predicted switch β for each before
running."

Method: exactly rq1_l13_betagrid.py (acf2d1ac, run as 3b429e7d) with the ℤ[ω] loader of rq1_l13_slices_zw.py
(6be82566, run as d19b1a54). Every function is imported unchanged: load_rows_zw, check_manifest_pin, null_quantiles,
summarise, full_sorted, var_stream.
- Data: the pinned 10¹² ℤ[ω] archive (manifest sha256 in rq1c_read_pins.sha256), rows below the 10¹¹ matched n only
  (the already-read range). n_s = n_below(zs2, 10¹⁰) = 227,524,967; J = 9 slices S_j = rows [j·n_s, (j + 1)·n_s).
  N = 2n_s = 455,049,934.
- Grid: β ∈ {0.5375, 0.54375, 0.55, 0.55625, 0.5625, 0.56875, 0.575}, K = round(N^β) =
  45,051 / 51,029 / 57,801 / 65,470 / 74,158 / 83,998 / 95,145.
- **Anchor:** the β 0.55 slice R must equal results/l13/L13_SLICES_ZW.json (sha256 5574c9ee…) bit for bit, else
  VOID. β 0.60 is not on this grid.
- Per β: σ̂, model/empirical with its 90% interval, and the reading below / consistent / above (summarise).

K/k* at slice 0's median norm (X from results/l13/L13_KSTAR.json, sha256 7eeb6b68…), ℤ[ω]: k* = 4π√X/(6√3) =
1.2092√X (derived, FN1_L18C_DESK.md (b)); ℤ[i]'s k* = (π/2)√X for comparison:

| β | 0.5375 | 0.54375 | 0.55 | 0.55625 | 0.5625 | 0.56875 | 0.575 |
|---|---|---|---|---|---|---|---|
| K/k* ℤ[ω] | 0.536 | 0.607 | 0.688 | 0.779 | 0.882 | 0.999 | 1.132 |
| K/k* ℤ[i] (same K) | 0.412 | 0.467 | 0.529 | 0.599 | 0.679 | 0.769 | 0.871 |

**Predicted switch β (stated before running).** ℤ[i]'s switch (3b429e7d) lies between K/k* 0.679 (β 0.5625,
consistent) and 0.871 (β 0.575, above), at slice 0's median norm. k*_ω/k*_i = 0.770, so equal K/k* sits
ln(1/0.770)/ln N = 0.0131 lower in β for ℤ[ω].
- **Lattice:** the ℤ[ω] switch falls where its K/k* first exceeds ℤ[i]'s threshold t ∈ (0.679, 0.871]. On the grid
  that is β_on ∈ {0.55, 0.55625, 0.5625}. β 0.55 already reads "consistent" (L13_SLICES_ZW, viewed 2026-11-04, and it is
  the anchor), so the live lattice prediction is **β_on ∈ {0.55625, 0.5625}**: K/k* 0.78 / 0.88, β 0.019–0.0125 below
  ℤ[i]'s 0.575.
- **Alternative (tied to K or β alone):** the same switch β as ℤ[i], β_on ∈ (0.5625, 0.575], i.e.
  **β_on ∈ {0.56875, 0.575}**.
- The two sets are disjoint. The deciding point is β 0.5625: lattice "above" (K/k* 0.88), alternative "consistent".

**Readings** (`analyse`; β_on is the first grid β read "above"; monotone means every β below β_on reads "consistent" and
every β from β_on to 0.575 reads "above"):
- **LATTICE (collapse)** iff monotone and β_on ∈ {0.55625, 0.5625};
- **SAME-β** iff monotone and β_on ∈ {0.56875, 0.575};
- **NEITHER** otherwise: β_on ≤ 0.55, not monotone, or no β "above" up to 0.575 (NONE: a switch later than both).
- Also reported, descriptive: K/k* at β_on against ℤ[i]'s 0.87, and the collapse table (empirical/model against K/k* for
  both fields, ℤ[i] from L13_BETAGRID.json, sha256 90cbb18e…).
- Power, disclosed: nine slices give a 90% interval on σ of about ×0.65 to ×2.2. "Above" needs σ̂²/σ²_model above the
  null q95 (2.40). Under the exact i.i.d.-normal null of summarise, a true excess of 2.0× / 2.3× in σ (ℤ[i]'s and
  ℤ[ω]'s β 0.60 sizes) reads "above" with probability 0.66 / 0.78 at a single β, and 1.5× with 0.36. So one misread can
  make the pattern non-monotone (NEITHER) or move β_on one step. Neighbouring β share the same slices, so their readings are strongly correlated; that reduces
  flip-flops but also means the seven readings are not seven tests.

Cost (Will: cost first): rq1_l13_slices' model per slice, 1.5·m_load(N) + 7·m_pass(N) for seven K:
9 × (1.5 × 22.5 + 7 × 16.7) s ≈ 0.38 core-h. The ℤ[ω] slice run measured 0.91× its model; the ℤ[i] grid 0.83×.
**Price 0.40 core-h.** Stop rule rq1_l13.Cost (1.25× the model after any stage). Queue: spot pueue specarith-scored.
TOOLKIT §9.I: safeio.enforce(); outputs to scratch.
    python rq1_l13_betagrid_zw.py run ZS2_DIR ZW_DIR L13_SLICES_ZW_JSON OUT_JSON
    python rq1_l13_betagrid_zw.py analyse RUN_JSON L13_KSTAR_JSON L13_SLICES_ZW_JSON ZI_GRID_JSON
    python rq1_l13_betagrid_zw.py selftest
"""
import hashlib, json, math, os, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    import safeio
except ImportError:
    sys.path.insert(0, os.path.join(HERE, ".."))
    import safeio
safeio.enforce()

import rq1_read as Q
import rq1_l13 as L
import rq1_l13_slices as S
import rq1_l13_slices_zw as W

BETAS = [0.5375, 0.54375, 0.55, 0.55625, 0.5625, 0.56875, 0.575]
LATTICE_ON = (0.55625, 0.5625)
SAME_ON = (0.56875, 0.575)
ZW_SLICES_SHA = "5574c9eec3d5f1aa5fb50aa32f5b232fd8a2590edcbd6e5e7f21bfac8b123ce2"
L13_KSTAR_SHA = "7eeb6b68bda3645834ed9c79681650b3b22be58a05406a3811d181ea2cdad2a8"
ZI_GRID_SHA = "90cbb18e382e9793941fcce0775b81a342bed5a15f39eebdeebce73e6c792787"
NT = int(os.environ.get("READ_THREADS", "8"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run(zs2, zw, slices_json, out):
    assert sha(slices_json) == ZW_SLICES_SHA, "L13_SLICES_ZW pin"
    W.check_manifest_pin(zw)
    prior = json.load(open(slices_json))["fields"]["zw"]
    side = out + ".cost"
    n_s = Q.n_below(zs2, 10 ** 10)
    J = Q.n_below(zs2, 10 ** 11) // n_s
    N = 2 * n_s
    Ks = [int(round(N ** b)) for b in BETAS]
    print("K grid", dict(zip(BETAS, Ks)), flush=True)
    q05, q95 = S.null_quantiles(J)
    cost = L.Cost()
    Rs = {b: [] for b in BETAS}
    with ThreadPoolExecutor(NT) as pool:
        for j in range(J):
            th = L.full_sorted(W.load_rows_zw(zw, j * n_s, (j + 1) * n_s))
            rr = list(pool.map(lambda K: Q.var_stream(th, K) / (N / K), Ks))
            del th
            for b, r in zip(BETAS, rr):
                Rs[b].append(r)
            cost.add(f"zw slice {j}", L.m_load(N) + 0.5 * L.m_load(N) + len(Ks) * L.m_pass(N), side)
    anchor = Rs[0.55] == prior["0.55"]["R"]
    res = dict(label="L13 beta grid, Z[omega] slices (descriptive)", n_slice=n_s, J=J, N=N, betas=BETAS, Ks=Ks,
               null_q=[q05, q95], anchor_vs_L13_SLICES_ZW=anchor,
               status="DONE" if anchor else "VOID (anchor: beta 0.55 slice R differ from L13_SLICES_ZW)",
               zw={str(b): S.summarise(Rs[b], K, q05, q95) for b, K in zip(BETAS, Ks)})
    safeio.write_json(out, res, overwrite=False)
    print("written; shapes only:", len(BETAS), "beta x", J, "slices;", res["status"], flush=True)
    return 0 if anchor else 2


def reading(cls):
    """cls: classifications in BETAS order -> (label, beta_on, monotone)."""
    on = next((i for i, c in enumerate(cls) if c == "above"), None)
    if on is None:
        return "NEITHER (NONE: no beta above up to 0.575)", None, None
    mono = all(c == "consistent" for c in cls[:on]) and all(c == "above" for c in cls[on:])
    b = BETAS[on]
    if mono and b in LATTICE_ON:
        return "LATTICE", b, mono
    if mono and b in SAME_ON:
        return "SAME-BETA", b, mono
    return "NEITHER", b, mono


def analyse(run_json, kstar_json, slices_json, zi_grid_json):
    r = json.load(open(run_json))
    assert sha(kstar_json) == L13_KSTAR_SHA and sha(slices_json) == ZW_SLICES_SHA and sha(zi_grid_json) == ZI_GRID_SHA
    med = json.load(open(kstar_json))["medians"]
    ksw = lambda X: 4 * math.pi * math.sqrt(X) / (6 * math.sqrt(3))
    ksi = lambda X: 4 * math.pi * math.sqrt(X) / (4 * 2)
    out = dict(status=r["status"], rows=[])
    if not r["status"].startswith("DONE"):
        out["reading"] = r["status"]; print(json.dumps(out, indent=1)); return out
    cls = []
    for b in BETAS:
        s = r["zw"][str(b)]
        kk = [s["K"] / ksw(X) for X in med]
        out["rows"].append(dict(beta=b, K=s["K"], K_over_kstar_slice0=kk[0], K_over_kstar_range=[min(kk), max(kk)],
                                emp_over_model=s["emp_over_model"], model_over_emp_ci90=s["model_over_emp_ci90"],
                                classification=s["classification"]))
        cls.append(s["classification"])
    lab, bon, mono = reading(cls)
    out.update(reading=lab, beta_on=bon, monotone=mono,
               K_over_kstar_at_on=(out["rows"][BETAS.index(bon)]["K_over_kstar_slice0"] if bon is not None else None))
    zi = json.load(open(zi_grid_json))["zi"]
    out["collapse_table"] = (
        [dict(field="zw", beta=x["beta"], K_over_kstar_slice0=x["K_over_kstar_slice0"],
              emp_over_model=x["emp_over_model"], classification=x["classification"]) for x in out["rows"]] +
        [dict(field="zi", beta=float(b), K_over_kstar_slice0=s["K"] / ksi(med[0]), emp_over_model=s["emp_over_model"],
              classification=s["classification"]) for b, s in zi.items()])
    print(json.dumps({k: out[k] for k in ("reading", "beta_on", "monotone", "K_over_kstar_at_on")}, indent=1))
    return out


def selftest():
    c, a = "consistent", "above"
    cases = [([c, c, c, a, a, a, a], "LATTICE"), ([c, c, c, c, a, a, a], "LATTICE"),
             ([c, c, c, c, c, a, a], "SAME-BETA"), ([c, c, c, c, c, c, a], "SAME-BETA"),
             ([c, c, a, a, a, a, a], "NEITHER"), ([c, c, c, a, c, a, a], "NEITHER"),
             ([c] * 7, "NEITHER (NONE"), ([a] * 7, "NEITHER")]
    res = [dict(cls=k, want=w, got=reading(k)[0], ok=reading(k)[0].startswith(w)) for k, w in cases]
    ok = all(x["ok"] for x in res)
    for x in res:
        print(("ok   " if x["ok"] else "FAIL ") + x["want"], "<-", x["got"])
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.exit(run(*sys.argv[2:6]))
    elif sys.argv[1] == "analyse":
        res = analyse(*sys.argv[2:6])
        if len(sys.argv) > 6:
            safeio.write_json(safeio.scratch(sys.argv[6]), res, overwrite=True)
        sys.exit(0)
    elif sys.argv[1] == "selftest":
        sys.exit(selftest())

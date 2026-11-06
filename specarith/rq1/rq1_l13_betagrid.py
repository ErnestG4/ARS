# SPDX-License-Identifier: AGPL-3.0-or-later
"""L13 β 0.60 lattice candidate: ℤ[i] slices on a fine β grid (Will, 2026-11-05; descriptive; committed before computing).

Brief (verbatim): "L13 β 0.60 (descriptive, after 3): ℤ[i] slices on a β grid of 0.55, 0.5625, 0.575, 0.5875 and 0.60.
Lattice prediction: the excess switches on as K/k* crosses about 1. Record ℤ[√2]'s consistent β 0.55 slices at
K/k* ≈ 1 as the counter-evidence."

Method: exactly rq1_l13_slices.py (55fe5b23, run as 4ed68e0f), its functions imported unchanged (load_rows,
null_quantiles, summarise), on ℤ[i] only.
- Data: the pinned 10¹² ℤ[i] archive, rows below the 10¹¹ matched n (the already-read range). n_s = n_below(zs2, 10¹⁰)
  = 227,524,967 and J = 9 slices S_j = rows [j·n_s, (j + 1)·n_s), as before. N = 2n_s; K = round(N^β) for
  β ∈ {0.55, 0.5625, 0.575, 0.5875, 0.60} (57,801 / 74,4xx / 95,8xx / 123,0xx / 156,616; printed by the run).
- **Anchor:** at β 0.55 and 0.60 every slice's R must equal results/l13/L13_SLICES.json (sha256 65c8b939…, ℤ[i]) bit for
  bit, else VOID. That also re-confirms the slice-0 guard against the sealed read.
- Per β: σ̂, model/empirical with its 90% interval, and the reading below / consistent / above (summarise).

Analysis (committed with this file; `rq1_l13_betagrid.py analyse`):
- K/k* per β at slice 0's median norm and over the nine slices: k* = 4π√X/(w√|D|), w = 4, |D| = 4, X from
  results/l13/L13_KSTAR.json (sha256 7eeb6b68…; li⁻¹ medians).
- β_on is the first grid β read "above".
- **LATTICE-SWITCH** iff (1) all β below β_on read "consistent", (2) every β ≥ β_on reads "above", and (3) K/k* at
  slice 0's median norm at β_on is in [0.7, 1.5].
- **NOT-LATTICE** iff "above" first appears at K/k* < 0.7, or the readings are not monotone in β.
- **NONE** iff no β reads "above" (excluded by the anchor: β 0.60 read "above" in 4ed68e0f).
- Power, disclosed: with nine slices the 90% interval on σ spans about ×0.65 to ×2.2. "Above" needs
  empirical/model ≳ 1.5–2, so a gradual rise can read "consistent" until it is large.
- Counter-evidence recorded (Will): ℤ[√2]'s β 0.55 slices read "consistent" (L13_SLICES) at analogy K/k* 0.93–1.33
  (slices 0–1).

Cost (Will: cost first): rq1_l13_slices' model per slice, m_load(N) + 0.5·m_load(N) + m_pass(N) per K. With five K,
9 × (204·N/N₁₁ · 1.5 + 5·m_pass(N)) ≈ 0.27 core-h; the two-field run measured 0.87× its model. **Price 0.35 core-h.**
Stop rule rq1_l13.Cost (1.25× the model after any stage, armed at 60 s of modelled work). Queue: spot pueue
specarith-scored. TOOLKIT §9.I: safeio.enforce(); outputs to scratch.
    python rq1_l13_betagrid.py run ZS2_DIR ZI_DIR L13_SLICES_JSON OUT_JSON
    python rq1_l13_betagrid.py analyse RUN_JSON L13_KSTAR_JSON L13_SLICES_JSON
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

BETAS = [0.55, 0.5625, 0.575, 0.5875, 0.60]
L13_SLICES_SHA = "65c8b939af2be7beb73c01f4a153075c2ef9e8c82dc47104cdb583a624115f91"
L13_KSTAR_SHA = "7eeb6b68bda3645834ed9c79681650b3b22be58a05406a3811d181ea2cdad2a8"
NT = int(os.environ.get("READ_THREADS", "8"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run(zs2, zi, slices_json, out):
    assert sha(slices_json) == L13_SLICES_SHA, "L13_SLICES pin"
    prior = json.load(open(slices_json))["fields"]["zi"]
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
            th = L.full_sorted(S.load_rows(zi, "zi", j * n_s, (j + 1) * n_s))
            rr = list(pool.map(lambda K: Q.var_stream(th, K) / (N / K), Ks))
            del th
            for b, r in zip(BETAS, rr):
                Rs[b].append(r)
            cost.add(f"zi slice {j}", L.m_load(N) + 0.5 * L.m_load(N) + len(Ks) * L.m_pass(N), side)
    anchor = all(Rs[b] == prior[key]["R"] for b, key in ((0.55, "0.55"), (0.60, "0.6")))
    res = dict(label="L13 beta grid, Z[i] slices (descriptive)", n_slice=n_s, J=J, N=N, betas=BETAS, Ks=Ks,
               null_q=[q05, q95], anchor_vs_L13_SLICES=anchor,
               status="DONE" if anchor else "VOID (anchor: beta 0.55 / 0.60 slice R differ from L13_SLICES)",
               zi={str(b): S.summarise(Rs[b], K, q05, q95) for b, K in zip(BETAS, Ks)})
    safeio.write_json(out, res, overwrite=False)
    for b, s in res["zi"].items():
        print("zi", b, "K", s["K"], "model/emp %.3f [%.3f, %.3f] %s" % (s["model_over_emp"], *s["model_over_emp_ci90"],
              s["classification"]), flush=True)
    print(res["status"])
    return 0 if anchor else 2


def analyse(run_json, kstar_json, slices_json):
    r = json.load(open(run_json))
    assert sha(kstar_json) == L13_KSTAR_SHA and sha(slices_json) == L13_SLICES_SHA
    med = json.load(open(kstar_json))["medians"]
    ks = lambda X: 4 * math.pi * math.sqrt(X) / (4 * 2)
    out = dict(status=r["status"], rows=[])
    if not r["status"].startswith("DONE"):
        out["reading"] = r["status"]; print(json.dumps(out, indent=1)); return 0
    cls = []
    for b in BETAS:
        s = r["zi"][str(b)]
        kk = [s["K"] / ks(X) for X in med]
        out["rows"].append(dict(beta=b, K=s["K"], K_over_kstar_slice0=kk[0], K_over_kstar_range=[min(kk), max(kk)],
                                emp_over_model=s["emp_over_model"], model_over_emp_ci90=s["model_over_emp_ci90"],
                                classification=s["classification"]))
        cls.append(s["classification"])
    on = next((i for i, c in enumerate(cls) if c == "above"), None)
    if on is None:
        lab = "NONE"
    else:
        kon = out["rows"][on]["K_over_kstar_slice0"]
        mono = all(c == "consistent" for c in cls[:on]) and all(c == "above" for c in cls[on:])
        lab = ("LATTICE-SWITCH" if mono and 0.7 <= kon <= 1.5 else
               ("NOT-LATTICE" if (kon < 0.7 or not mono) else "NOT-LATTICE (switch above K/k* 1.5)"))
        out["beta_on"] = BETAS[on]; out["K_over_kstar_at_on"] = kon; out["monotone"] = mono
    out["reading"] = lab
    zs = json.load(open(slices_json))["fields"]["zs2"]["0.55"]
    out["counter_evidence"] = dict(note="Z[sqrt2] beta 0.55 slices at analogy K/k* 0.93-1.33 (slices 0-1)",
                                   classification=zs["classification"], model_over_emp=zs["model_over_emp"])
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.exit(run(*sys.argv[2:6]))
    elif sys.argv[1] == "analyse":
        sys.exit(analyse(*sys.argv[2:5]))

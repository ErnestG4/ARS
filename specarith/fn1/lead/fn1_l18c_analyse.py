# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18c analysis (Will, 2026-11-05), committed BEFORE the run. Descriptive; readings are the committed signatures.

**Lattice predictions (Will, verbatim):** "(a) Scaling collapse: … the cross term (e_diff) collapses onto one curve
against K/k*, and is about 0 for K ≪ k*. (b) Harmonic-resolved cross term: c(k) = Re mean(S_k S̄_k^χ′)/N in bins of
k/k*. Lattice prediction: it rises around k ~ k* and is about 0 well below. (c) Onset order across fields follows
k*(D)."

**Zero-correlation (lower-order L-function) predictions, stated before computing** (a cross term from correlated zeros
of L(s, λ_k) and L(s, λ_k ⊗ χ′∘N), i.e. a lower-order term in the explicit-formula sum Σ_{ρ,ρ′} X^{ρ+ρ̄′}/(ρρ̄′), which
Rudnick–Sarnak independence sets to 0 at leading order). Such a term lives where the prime sums are unsaturated:
- (b) c(k) > 0 for k below the conductor scale k_sat = k*/2π, and ≈ 0 for k ≳ k* (saturated: |S_k|²/N → 1, diagonal
  only). That is the opposite location to the lattice signature.
- (a) e_diff(K) ≈ 2Σ w_K(k)c(k), an average of c over k ≲ K. It is largest at small K and falls as K passes the scale
  where c dies, so it decreases in K/k*. Within a field K/k* and K/k_sat are proportional, and K/N^½ differs only by
  √log X, so a collapse on K/k* is expected as well. The discriminant is the sign of the trend and where c lives, not
  the collapse. A lower-order amplitude may drift like 1/log X across the X prefixes.
- (c) The scale where c dies (its cutoff) follows k*(D) (∝ 1/(w√|D|), as k_sat does), while c is present from the
  smallest k in every field (no onset). The lattice reading predicts the reverse: an onset near k*, nothing below.

**Desk reading of seen data (FN1_L18C_DESK.md):** every L18 / L18b cell with a cross term has K/k* ≤ 0.113, where the
lattice reading predicts ≈ 0.

**Readouts** (all cells; SE model for R: R·√(2/(cK)), c = 0.627; e_diff SE = ½·√(SE⁺² + SE⁻²)):
- **(a)** over the 9 fields × 3 X × 4 β = 108 cells:
  - Spearman ρ(e_diff, K/k*): lattice predicts > 0, zero-correlation < 0.
  - Among cells with K/k* < 0.05: the fraction with |e_diff| < 2·SE (lattice predicts ≥ 0.8) and with
    e_diff > 2·SE (zero-correlation predicts ≥ 0.8).
  - Reading: LATTICE iff ρ > 0 and the first fraction ≥ 0.8; ZERO-CORRELATION iff ρ < 0 and the second fraction
    ≥ 0.8; else NEITHER.
  - Also reported: ρ(e_diff, K/N^½) and e_diff by X at each β (the 1/log X drift).
- **(b)** per field at X*, on the k/k* bins, with mean c ± SE (SE = SD/√count):
  - LATTICE shape iff every bin with upper edge ≤ 0.1 has |c̄| < 2·SE and some bin in [0.3, 3) has c̄ > 2·SE;
  - ZERO-CORRELATION shape iff some bin with upper edge ≤ 0.1 has c̄ > 2·SE and every bin with lower edge ≥ 1
    has |c̄| < 2·SE;
  - both: MIXED; neither: NEITHER.
  - Reading over fields: the shape held by ≥ 7 of 9, else MIXED.
- **(c)** per field at X*, on the absolute-k bins (bins with ≥ 5 values):
  - onset = the lowest bin with c̄ > 2·SE; cutoff = the highest bin with c̄ > 2·SE;
  - Spearman over the nine fields of onset and of cutoff (bin centre) against k*;
  - lattice: onset/k* in [0.3, 3] for ≥ 7 fields;
  - zero-correlation: onset in the first three bins (k < 2) for ≥ 7 fields, and cutoff/k* < 1 for ≥ 7.
- **Reconstruction check:** |e_diff_rec − e_diff| ≤ 0.003 + 0.05·|e_diff| in all 108 cells (the harmonic pipeline is
  consistent with the exact R). A failure is reported before anything else.
- **Validity:** status DONE and both anchors in every field; otherwise VOID / INCOMPLETE and no reading.

    python fn1_l18c_analyse.py run RUN_JSON OUT_REL
    python fn1_l18c_analyse.py selftest OUT_REL
TOOLKIT §9.I: safeio.enforce(); output to scratch.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

H1 = ["-7", "-8", "-11", "zi", "-19", "zw", "-43", "-67", "-163"]
C_SE = 0.6271633049515984


def spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v)
        for j, i in enumerate(o): r[i] = j
        return r
    a, b = rk(x), rk(y); n = len(a); ma = sum(a) / n; mb = sum(b) / n
    sab = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return sab / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))


def se_ed(o, b):
    K = o["K"][b]; s = math.sqrt(2 / (C_SE * K))
    return 0.5 * math.hypot(o["R_plus"][b] * s, o["R_minus"][b] * s)


def stat(binrow):
    m, sd, n = binrow["c"]["mean"], binrow["c"]["sd"], binrow["count"]
    if m is None or sd is None or n < 5:
        return None
    return m, sd / math.sqrt(n)


def analyse(run):
    out = dict(run_status=run["status"])
    fs = run["fields"]
    if run["status"].startswith("VOID") or any(not (fs[f]["anchor_ref"] and fs[f]["anchor_halves"]) for f in fs):
        out["reading"] = "VOID (anchor)"; return out
    if run["status"] != "DONE" or sorted(fs) != sorted(H1):
        out["reading"] = f"INCOMPLETE ({run['status']}); no reading"; return out
    xstar = str(max(run["XS"]))
    cells, rec_bad = [], []
    for f in H1:
        for X, o in fs[f]["X"].items():
            for b in run["BETAS"]:
                e, se = o["e_diff"][b], se_ed(o, b)
                r = dict(field=f, X=int(X), beta=b, K=o["K"][b], K_over_kstar=o["K"][b] / o["k_star"],
                         K_over_sqrtN=o["K"][b] / math.sqrt(2 * o["n"]), e_diff=e, se=se, e_rec=o["e_diff_rec"][b])
                cells.append(r)
                if abs(r["e_rec"] - e) > 0.003 + 0.05 * abs(e):
                    rec_bad.append((f, X, b, e, r["e_rec"]))
    out["reconstruction_ok"] = not rec_bad
    out["reconstruction_bad"] = rec_bad
    rho = spearman([c["e_diff"] for c in cells], [c["K_over_kstar"] for c in cells])
    rho_n = spearman([c["e_diff"] for c in cells], [c["K_over_sqrtN"] for c in cells])
    small = [c for c in cells if c["K_over_kstar"] < 0.05]
    f0 = sum(abs(c["e_diff"]) < 2 * c["se"] for c in small) / max(len(small), 1)
    fpos = sum(c["e_diff"] > 2 * c["se"] for c in small) / max(len(small), 1)
    ra = ("LATTICE" if rho > 0 and f0 >= 0.8 else ("ZERO-CORRELATION" if rho < 0 and fpos >= 0.8 else "NEITHER"))
    out["a"] = dict(rho_ediff_Kkstar=rho, rho_ediff_KsqrtN=rho_n, n_small=len(small), frac_small_zero=f0,
                    frac_small_pos=fpos, reading=ra, cells=cells)
    shapes, onsets, cutoffs, kst = {}, {}, {}, {}
    for f in H1:
        o = fs[f]["X"][xstar]; kst[f] = o["k_star"]
        below = [stat(r) for r in o["bins_rel"] if r["hi"] <= 0.1]
        mid = [stat(r) for r in o["bins_rel"] if r["lo"] >= 0.3 and r["hi"] <= 3.0]
        above = [stat(r) for r in o["bins_rel"] if r["lo"] >= 1.0]
        below, mid, above = [s for s in below if s], [s for s in mid if s], [s for s in above if s]
        lat = all(abs(m) < 2 * s for m, s in below) and any(m > 2 * s for m, s in mid)
        zc = any(m > 2 * s for m, s in below) and all(abs(m) < 2 * s for m, s in above)
        shapes[f] = "MIXED" if lat and zc else ("LATTICE" if lat else ("ZERO-CORRELATION" if zc else "NEITHER"))
        sig = [(math.sqrt(r["lo"] * r["hi"]), stat(r)) for r in o["bins_abs"]]
        pos = [kc for kc, s in sig if s and s[0] > 2 * s[1]]
        onsets[f] = min(pos) if pos else None
        cutoffs[f] = max(pos) if pos else None
    cnt = {s: sum(v == s for v in shapes.values()) for s in ("LATTICE", "ZERO-CORRELATION", "MIXED", "NEITHER")}
    rb = next((s for s in ("LATTICE", "ZERO-CORRELATION") if cnt[s] >= 7), "MIXED")
    out["b"] = dict(shapes=shapes, counts=cnt, reading=rb)
    ok_on = [f for f in H1 if onsets[f] is not None]
    ok_cu = [f for f in H1 if cutoffs[f] is not None]
    lat_c = sum(0.3 <= onsets[f] / kst[f] <= 3 for f in ok_on)
    zc_c = sum(onsets[f] < 2 for f in ok_on) >= 7 and sum(cutoffs[f] / kst[f] < 1 for f in ok_cu) >= 7
    out["c"] = dict(onset=onsets, cutoff=cutoffs, k_star=kst,
                    rho_onset_kstar=spearman([onsets[f] for f in ok_on], [kst[f] for f in ok_on]) if len(ok_on) > 2 else None,
                    rho_cutoff_kstar=spearman([cutoffs[f] for f in ok_cu], [kst[f] for f in ok_cu]) if len(ok_cu) > 2 else None,
                    reading="LATTICE" if lat_c >= 7 else ("ZERO-CORRELATION" if zc_c else "NEITHER"))
    out["reading"] = dict(a=ra, b=rb, c=out["c"]["reading"], reconstruction_ok=out["reconstruction_ok"])
    return out


def synthetic(kind):
    """kind 'lattice': c ≈ 0 below 0.1 k*, > 0 at [0.3, 3) k*; 'zero': c > 0 below, 0 above k*; e_diff to match."""
    XS = [2_000_000_000, 6_300_000_000, 20_000_000_000]
    BETAS = ["0.4", "0.45", "0.5", "0.55"]
    edges_rel = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3, 1.0, 3.0, 10.0]
    edges_abs = [10 ** (i / 8) for i in range(49)]
    run = dict(status="DONE", XS=XS, BETAS=BETAS, fields={})
    for j, f in enumerate(H1):
        fo = dict(anchor_ref=True, anchor_halves=True, X={})
        for X in XS:
            ks = 1e5 * (1 + 0.3 * j) * math.sqrt(X / 2e10)
            Ks = {b: int(3000 * (X / 2e10) ** 0.3 * 20 ** ((float(b) - 0.4) / 0.15)) for b in BETAS}
            def cval(k):
                if kind == "lattice":
                    return 0.05 if 0.3 * ks <= k < 3 * ks else 0.0
                return 0.05 if k < ks / (2 * math.pi) else 0.0
            ed = {b: 0.5 * sum(cval(k) for k in (K / 2, K)) for b, K in Ks.items()}
            rows = []
            for lo, hi in zip(edges_rel[:-1], edges_rel[1:]):
                v = cval(math.sqrt(lo * hi) * ks)
                rows.append(dict(lo=lo, hi=hi, count=100, c=dict(mean=v, sd=0.01)))
            arows = []
            for lo, hi in zip(edges_abs[:-1], edges_abs[1:]):
                v = cval(math.sqrt(lo * hi))
                arows.append(dict(lo=lo, hi=hi, count=100, c=dict(mean=v, sd=0.01)))
            fo["X"][str(X)] = dict(n=4 * 10 ** 8, K=Ks, k_star=ks, R_plus={b: 0.7 + ed[b] for b in BETAS},
                                   R_minus={b: 0.7 - ed[b] for b in BETAS}, e_diff=ed, e_diff_rec=dict(ed),
                                   bins_rel=rows, bins_abs=arows)
        run["fields"][f] = fo
    return run


def selftest():
    res = {}
    for kind, want in (("lattice", "LATTICE"), ("zero", "ZERO-CORRELATION")):
        a = analyse(synthetic(kind))
        res[kind] = dict(reading=a["reading"], ok=a["reading"]["b"] == want and a["reading"]["c"] == want
                         and a["reading"]["reconstruction_ok"])
    r = synthetic("zero"); r["fields"]["-7"]["X"]["20000000000"]["e_diff_rec"]["0.4"] += 0.05
    res["reconstruction broken"] = dict(ok=analyse(r)["reconstruction_ok"] is False)
    r = synthetic("zero"); r["fields"]["-7"]["anchor_ref"] = False
    res["anchor"] = dict(ok=analyse(r)["reading"].startswith("VOID"))
    r = synthetic("zero"); r["status"] = "STOPPED (cost)"
    res["stopped"] = dict(ok=analyse(r)["reading"].startswith("INCOMPLETE"))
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

# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18b (Will, 2026-11-04): root numbers and central vanishing orders of L(s, λ_k ⊗ χ′∘N), committed BEFORE the
complementary-half run as the central-zero candidate's covariate. Desk (PARI), no data.

For each h = 1 field K (the nine), D′ ∈ {1 (untwisted), 5, 13, 17} and k:
- λ_k is the angle character of frequency k: infinity type (α/|α|)^ℓ with ℓ = w·k (w = 2, 4, 6), trivial finite
  modulus. It is built in PARI's gchar group: λ₁ = gcharalgebraic(gc₁, [[w, 0]]) at modulus 1. At modulus D′ the
  algebraic character returned is matched to λ₁ by its values (phase and norm part) at every prime ideal of norm < 120
  coprime to D·D′, then λ_k = k·λ₁.
- χ′∘N is the order-2 character of the modulus-D′ gchar group whose value at every prime ideal 𝔭 of norm < 80
  (coprime to D·D′) is the Kronecker symbol (N𝔭 / D′).
- Then, from lfuncreate([gc, k·λ₁ + χ′∘N]): the conductor and weight (lfunparams), the root number (lfunrootres,
  which is numerical: about 11 s at k = 1000; k ≈ 10⁴ exceeds a 4 GB stack), and for k ≤ 8 the central order
  (lfunorderzero).
k sampled: every k = 1..40, plus 50, 100, 200, 400, 800.

**Closed form** (a sketch, not a proof; PARI checks it on the sample). Written after exploratory PARI probes had
already returned +1 for: ℤ[i], −7 and ℤ[ω] at D′ = 1, 5, 13 with k ≤ 4; −163 and ℤ[ω] at D′ = 17 with k ≤ 12;
and −163 at D′ = 17, k = 100 and 1000:
- W(λ_k) = i^{−ℓ} · λ_k((√D)) = i^{−ℓ} · i^{ℓ} = 1: the archimedean factor is cancelled by λ_k at the different.
- Twisting by χ′∘N (conductor D′O_K, coprime to D): W(λ_k ⊗ χ′∘N) = W(λ_k) · W(χ′∘N) · λ_k(D′O_K) · χ′(N 𝔡)
  = 1 · 1 · 1 · (|D| / D′)·(reciprocity) = 1.
- So every root number is +1, for every field, D′ and k. No central zero is forced, and the central order is even.

The covariate for the run (per field, D′, β): the window-weighted fraction of k with root number −1,
Σ_{ε_k = −1} w_K(k) / Σ_{k ≥ 1} w_K(k), w_K(k) = K sin²(πk/K)/(πk)², at K_P = 2,906 / 7,873 / 57,801. Under the closed
form it is 0 everywhere. Also reported: the share of each window's weight that the PARI sample itself covers.

TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18b_rootno.py OUT_REL
"""
import itertools, json, math, os, sys, time

import cypari2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import safeio
safeio.enforce()

P = cypari2.Pari()
P.allocatemem(4 * 10 ** 9)
FIELDS = {"-7": ("y^2+y+2", 2), "-8": ("y^2+2", 2), "-11": ("y^2+y+3", 2), "zi": ("y^2+1", 4),
          "-19": ("y^2+y+5", 2), "zw": ("y^2+y+1", 6), "-43": ("y^2+y+11", 2), "-67": ("y^2+y+17", 2),
          "-163": ("y^2+y+41", 2)}
DPS = [1, 5, 13, 17]
KS = list(range(1, 41)) + [50, 100, 200, 400, 800]
K_ORDER = 8
KP = {"0.55": 57801, "0.45": 7873, "0.4": 2906}


def close(a, b):
    d = (a - b) % 1.0
    return min(d, 1 - d) < 1e-7


def primes_dec(bound, D, dp):
    out = []
    for p in [int(q) for q in P(f'primes([2,{bound}])')]:
        if D % p == 0 or dp % p == 0:
            continue
        for j in range(int(P(f'#idealprimedec(bnf,{p})'))):
            out.append((p, j))
    return out


def setup(pol, w, dp):
    P(f'bnf = bnfinit({pol},1); gc1 = gcharinit(bnf, 1); lam1 = gcharalgebraic(gc1,[[{w},0]])[1];')
    D = int(P('bnf.disc'))
    if dp == 1:
        P('gc = gc1; lamk1 = lam1; fch = 0*lam1;')
        return D
    P(f'gc = gcharinit(bnf, {dp});')
    n = int(P('#gc.cyc'))
    fin = [i for i in range(n) if str(P(f'type(gc.cyc[{i + 1}])')).strip('"') == 't_INT'
           and int(P(f'gc.cyc[{i + 1}]')) > 0]
    cyc = {i: int(P(f'gc.cyc[{i + 1}]')) for i in fin}
    # χ′∘N: the order-2 finite character matching (N𝔭 / D′)
    tests = primes_dec(80, D, dp)
    found = None
    for combo in itertools.product(*[[0, cyc[i] // 2] if cyc[i] % 2 == 0 else [0] for i in fin]):
        if not any(combo):
            continue
        v = [0] * n
        for i, c in zip(fin, combo):
            v[i] = c
        P(f'fch = {v}~;')
        ok = True
        for p, j in tests:
            val = float(P(f'real(gchareval(gc, fch, idealprimedec(bnf,{p})[{j + 1}], 0))')) % 1.0
            Np = int(P(f'idealprimedec(bnf,{p})[{j + 1}].p^idealprimedec(bnf,{p})[{j + 1}].f'))
            ok &= close(val, 0.0 if int(P(f'kronecker({Np},{dp})')) == 1 else 0.5)
        if ok:
            found = v
            break
    assert found is not None, ("chi' not found", pol, dp)
    # λ₁ in gc: the algebraic character of type [w,0] times the finite character that matches gc1's λ₁
    P(f'a = gcharalgebraic(gc,[[{w},0]])[1];')
    ref = []
    for p, j in primes_dec(120, D, dp):
        z = P(f'gchareval(gc1, lam1, idealprimedec(bnf,{p})[{j + 1}], 0)')
        ref.append((p, j, float(P(f'real({z})')), float(P(f'imag({z})'))))
    for combo in itertools.product(*[range(cyc[i]) for i in fin]):
        v = [0] * n
        for i, c in zip(fin, combo):
            v[i] = c
        P(f'cand = a + {v}~;')
        if all(close(float(P(f'real(gchareval(gc, cand, idealprimedec(bnf,{p})[{j + 1}], 0))')), r)
               and abs(float(P(f'imag(gchareval(gc, cand, idealprimedec(bnf,{p})[{j + 1}], 0))')) - u) < 1e-7
               for p, j, r, u in ref):
            P('lamk1 = cand;')
            return D
    raise AssertionError(("lambda_1 not matched", pol, dp))


def wK(k, K):
    return K * math.sin(math.pi * k / K) ** 2 / (math.pi * k) ** 2


def main(out):
    T0 = time.time()
    res = dict(label="L18b root numbers / central orders of L(s, lambda_k (x) chi'oN); PARI desk, no data",
               pari=str(P.version()), ks=KS, k_order_max=K_ORDER, fields={})
    allpm1, neg = True, []
    for f, (pol, w) in FIELDS.items():
        res["fields"][f] = {}
        for dp in DPS:
            D = setup(pol, w, dp)
            rows = []
            for k in KS:
                P(f'L = lfuncreate([gc, {k}*lamk1 + fch]); pr = lfunparams(L); rr = lfunrootres(L)[3];')
                er, ei = float(P('real(rr)')), float(P('imag(rr)'))
                row = dict(k=k, ell=w * k, conductor=int(P('pr[1]')), weight=int(P('pr[2]')), eps=[er, ei])
                if k <= K_ORDER:
                    row["order_at_centre"] = int(P('lfunorderzero(L)'))
                ok = abs(ei) < 1e-10 and abs(abs(er) - 1) < 1e-10
                allpm1 &= ok
                if er < 0:
                    neg.append((f, dp, k))
                rows.append(row)
            want = abs(D) * dp * dp
            assert all(r["conductor"] == want for r in rows), (f, dp, rows[0]["conductor"], want)
            res["fields"][f][str(dp)] = rows
            print(f, dp, "eps:", sorted({round(r["eps"][0]) for r in rows}),
                  "orders:", [r.get("order_at_centre") for r in rows[:K_ORDER]], "%.0fs" % (time.time() - T0),
                  flush=True)
    res["all_root_numbers_pm1_real"] = allpm1
    res["k_with_root_number_minus1"] = neg
    res["closed_form_all_plus1_holds_on_sample"] = allpm1 and not neg
    cov = {}
    for b, K in KP.items():
        tot = sum(wK(k, K) for k in range(1, 50 * K))
        cov[b] = dict(K=K, sample_weight_share=sum(wK(k, K) for k in KS) / tot,
                      weighted_fraction_eps_minus1_under_closed_form=0.0,
                      weighted_fraction_eps_minus1_on_sample=sum(wK(k, K) for (_, _, k) in neg) / tot)
    res["window_covariate"] = cov
    p = safeio.write_json(safeio.scratch(out), res, overwrite=True)
    print("closed form (all +1) holds on the sample:", res["closed_form_all_plus1_holds_on_sample"])
    print("written", p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

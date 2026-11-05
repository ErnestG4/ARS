# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18c lattice-scale test (Will, 2026-11-05): descriptive; committed before computing with its analysis
(lead/fn1_l18c_analyse.py) and the desk note (lead/FN1_L18C_DESK.md). Computes R and prime-sum harmonics only; it
reads no h = 2 data and decides nothing.

Per h = 1 field, one pass over the pinned archive (segments with hi ≤ X*, sha256 checked; the sealed read's helpers).
D′ = 5 only: χ′(p) = (5/p) = +1 iff p mod 5 ∈ {1, 4}, −1 iff p mod 5 ∈ {2, 3}.
For each prefix X ∈ {2·10⁹, 6.3·10⁹, 2·10¹⁰} (rows with norm ≤ X) and β ∈ {0.40, 0.45, 0.50, 0.55}:
- K(X, β) = round((N₁·n(X)/n(X*))^β), N₁ = 455,049,934 (FN1 stage 1's matched N), n(X) = the field's split-prime count
  ≤ X. At X* this is exactly round(N₁^β) = K_P (57,801 / 21,332 / 7,873 / 2,906 at β 0.55 / 0.50 / 0.45 / 0.40).
- R at K for the full set (reference), the plus half and the minus half, all mirrored, each normalised by its own N/K
  (fn1h2_read construction; rq1_read.var_stream, exact sliding windows).
- Harmonics: S_k = Σ over the mirrored set of e(kθ) = 2 Re Σ_p e(kθ_p), and S_k^χ′ the same with weight χ′(p), for
  k = 1 … 4·10⁶, from a 2²⁷-bin histogram of the stored angles and a real FFT, with the bin-centre phase applied (the
  binning error is a factor sinc(πk/M), at most 1.5·10⁻³ at k = 4·10⁶, plus a random term of the same order).
  c(k) = S_k·S_k^χ′/N, N = 2·n(X), and the base and twisted spectra |S_k|²/N, |S_k^χ′|²/N, binned:
  (i) in k/k* (k* = 4π√X/(w√|D|)), edges 10⁻⁴, 3·10⁻⁴, 10⁻³, …, 3, 10; (ii) in absolute k, 48 log bins from 1 to 4·10⁶.
  Per bin: count, mean and SD.
- Reconstruction (Parseval; var_stream is the exact sliding-window integral): e_diff_rec(K) = 2·Σ_{k=1}^{4·10⁶}
  w_K(k)·c(k), w_K(k) = K sin²(πk/K)/(πk)², beside the measured e_diff = (R⁺ − R⁻)/2.
Anchors at X* (else VOID): the full-set R equals the committed D2 (b) references (pins "refs", sha256 checked) at
β 0.40 / 0.45 / 0.55 bit for bit; plus and minus R equal L18b's plus5 / minus5 bit for bit.

Cost (Will: cost first): price 1.5 core-h. L18b took ≈ 49 s per 4.4·10⁸-point mirrored set. Here, per field: one load;
at X*: full (8.8·10⁸) + two halves = 4 set-equivalents with four K each, plus two 2²⁷ FFTs; at 6.3·10⁹ about a third
of that, at 2·10⁹ a tenth, with the FFTs at full size. About 420 s per field, so ≈ 1.05 core-h. Stop rule: projected
CPU above 1.25 × 1.5 = 1.9 core-h after any field stops the run (STOPPED). Peak memory about 25 GB.

TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18c_run.py PINS L18B_RUN_JSON OUT_ABS
"""
import hashlib, json, math, os, resource, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    import safeio
except ImportError:
    sys.path.insert(0, os.path.join(HERE, ".."))
    import safeio
safeio.enforce()
import fn1h2_read as R

PINS_SHA = "e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96"
L18B_SHA = "4a14b7bb44f232de077ba4cb11168ebe7e11552455a0cdcf7254c0a683c6188c"
N1 = 455_049_934
XS = [2_000_000_000, 6_300_000_000, 20_000_000_000]
BETAS = ["0.4", "0.45", "0.5", "0.55"]
SEALED_B = ["0.4", "0.45", "0.55"]
M = 2 ** 27
KMAX = 4_000_000
W = {"-7": (7, 2), "-8": (8, 2), "-11": (11, 2), "zi": (4, 4), "-19": (19, 2), "zw": (3, 6), "-43": (43, 2),
     "-67": (67, 2), "-163": (163, 2)}
EDGES_REL = [1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3, 1.0, 3.0, 10.0]
EDGES_ABS = np.geomspace(1, KMAX + 1, 49)
PRICE_CORE_H, STOP_X = 1.5, 1.25


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime


def mirror_sort(half):
    n = len(half)
    th = np.empty(2 * n, np.float64)
    th[:n] = half
    th[n:] = np.mod(1.0 - half, 1.0)
    th.sort()
    return th


def Rk(th, Ks):
    N = len(th)
    return {b: float(R.Q.var_stream(th, K) / (N / K)) for b, K in Ks.items()}


def spectrum(theta, weights):
    idx = np.minimum((theta * M).astype(np.int64), M - 1)
    h = np.bincount(idx, weights=weights, minlength=M).astype(np.float64)
    F = np.fft.rfft(h)[1:KMAX + 1]
    del h
    k = np.arange(1, KMAX + 1, dtype=np.float64)
    F *= np.exp(-1j * np.pi * k / M)                       # bin centres
    return 2.0 * F.real                                     # S_k of the mirrored set (real)


def binned(x, vals, edges):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (x >= lo) & (x < hi)
        c = int(m.sum())
        out.append(dict(lo=float(lo), hi=float(hi), count=c,
                        **{name: dict(mean=float(v[m].mean()) if c else None,
                                      sd=float(v[m].std(ddof=1)) if c > 1 else None) for name, v in vals.items()}))
    return out


def field_pass(f, a, refs, l18b):
    mp = os.path.join(a["dir"], "MANIFEST.json")
    assert R.sha_file(mp) == a["manifest_sha256"], ("manifest pin", f)
    man = json.load(open(mp))
    segs = [s for s in man["segments"] if s["hi"] <= R.XSTAR]
    assert segs and segs[-1]["hi"] == R.XSTAR, ("archive does not reach X*", f)
    ts, ps = [], []
    for s in segs:
        path = os.path.join(a["dir"], f"seg_{s['k']:04d}.npy")
        assert hashlib.sha256(open(path, "rb").read()).hexdigest() == s["sha256"], path
        rows = np.load(path)
        assert len(rows) == s["rows"], ("segment rows", path)
        t, p = R.theta_norm(f, rows)
        ts.append(t); ps.append(np.asarray(p, dtype=np.int64))
    full = np.concatenate(ts); del ts
    norms = np.concatenate(ps); del ps
    nstar = len(full)
    D, w = W[f]
    out = dict(n_star=nstar, X={})
    for X in XS:
        sel = norms <= X
        th, nr = full[sel], norms[sel]
        n = len(th)
        Ks = {b: int(round((N1 * n / nstar) ** float(b))) for b in BETAS}
        r5 = nr % 5
        chi = np.where((r5 == 1) | (r5 == 4), 1.0, np.where((r5 == 2) | (r5 == 3), -1.0, 0.0))
        del r5, nr
        o = dict(n=int(n), K=Ks, k_star=4 * math.pi * math.sqrt(X) / (w * math.sqrt(D)))
        o["R_full"] = Rk(mirror_sort(th), Ks)
        hp, hm = th[chi > 0], th[chi < 0]
        o["n_plus"], o["n_minus"] = int(len(hp)), int(len(hm))
        o["R_plus"] = Rk(mirror_sort(hp), Ks); del hp
        o["R_minus"] = Rk(mirror_sort(hm), Ks); del hm
        o["e_diff"] = {b: (o["R_plus"][b] - o["R_minus"][b]) / 2 for b in BETAS}
        N = 2.0 * n
        S = spectrum(th, None)
        Sc = spectrum(th, chi)
        del th, chi
        c = S * Sc / N
        k = np.arange(1, KMAX + 1, dtype=np.float64)
        o["e_diff_rec"] = {b: float(2.0 * np.sum(K * np.sin(np.pi * k / K) ** 2 / (np.pi * k) ** 2 * c))
                           for b, K in Ks.items()}
        vals = dict(c=c, base=S * S / N, twisted=Sc * Sc / N)
        o["bins_rel"] = binned(k / o["k_star"], vals, EDGES_REL)
        o["bins_abs"] = binned(k, vals, EDGES_ABS)
        o["c_first64"] = [float(v) for v in c[:64]]
        del S, Sc, c, vals, k
        out["X"][str(X)] = o
    del full, norms
    xs = out["X"][str(R.XSTAR)]
    out["anchor_ref"] = all(xs["R_full"][b] == refs[f]["R"][b] for b in SEALED_B)
    out["anchor_halves"] = all(xs["R_plus"][b] == l18b[f]["plus5"]["R"][b] and xs["R_minus"][b] == l18b[f]["minus5"]["R"][b]
                               for b in SEALED_B)
    return out


def main(pins_path, l18b_path, outp):
    T0, C0 = time.time(), cpu()
    assert os.path.ismount("/mnt/data"), "mount guard"
    assert R.sha_file(pins_path) == PINS_SHA, "pins"
    assert R.sha_file(l18b_path) == L18B_SHA, "L18b run record"
    pins = json.load(open(pins_path))
    assert R.sha_file(pins["refs"]["path"]) == pins["refs"]["sha256"], "refs pin"
    refs = json.load(open(pins["refs"]["path"]))["h1_refs"]
    l18b = json.load(open(l18b_path))["fields"]
    res = dict(label="L18c lattice-scale test (R and harmonics; no verdict)", N1=N1, XS=XS, BETAS=BETAS, M=M, KMAX=KMAX,
               edges_rel=EDGES_REL, edges_abs=[float(e) for e in EDGES_ABS], pins_sha256=PINS_SHA,
               l18b_sha256=L18B_SHA, price_core_h=PRICE_CORE_H, stop_x=STOP_X, fields={}, status="RUNNING")
    timing = {}
    for i, f in enumerate(R.H1):
        t = time.time()
        o = field_pass(f, pins["archives"][f], refs, l18b)
        res["fields"][f] = o
        timing[f] = time.time() - t
        used = cpu() - C0
        proj = used / (i + 1) * len(R.H1) / 3600
        print(f, "done", "anchors", o["anchor_ref"], o["anchor_halves"], "cpu %.0f s, projected %.2f core-h" % (used, proj),
              flush=True)
        if not (o["anchor_ref"] and o["anchor_halves"]):
            res["status"] = f"VOID (anchor mismatch at {f})"
            break
        if proj > STOP_X * PRICE_CORE_H:
            res["status"] = f"STOPPED (cost: projected {proj:.2f} core-h > {STOP_X * PRICE_CORE_H:.2f})"
            break
    else:
        res["status"] = "DONE"
    timing.update(total_wall=time.time() - T0, cpu_s=cpu() - C0,
                  maxrss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576)
    safeio.write_json(outp, res, overwrite=False)
    with open(outp + ".timing", "w") as fh:
        json.dump(timing, fh)
    print(res["status"])
    return 0 if res["status"] == "DONE" else (2 if res["status"].startswith("VOID") else 3)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

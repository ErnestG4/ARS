# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18f: the D′ discriminator re-keyed to the end of the positive part of c(k), on FRESH characters D′ = 29 and 41
(Will, 2026-11-05 evening). Descriptive; committed before computing with its analysis (lead/fn1_l18f_analyse.py).

Brief (verbatim): "If they have been viewed: report them as committed. Any re-keyed test runs on fresh characters only,
D′ = 29 and 41 (both ≡ 1 mod 4, coprime to all h = 1 discriminants), committed first."
The D′ = 13 / 17 c(k) were computed and viewed (L18e, 645c6fbf), so they stay as committed (UNDETERMINED) and enter
nothing here. D′ = 29 and 41 have never been computed. Both are ≡ 1 mod 4, so χ′(p) = (p/D′) = (D′/p) is the primitive
real character of conductor D′, and both are prime to 3, 4, 7, 8, 11, 19, 43, 67, 163.

**Why re-key.** L18e keyed the crossing on the first strong negative bin (z ≤ −3). The sum-rule check (b713547c) records
that negative lobe as forced: R⁺ − R⁻ → 0 past saturation makes Σ_k c(k) ≈ 0, so whatever positive part there is must
be paid back somewhere above it. The lobe's place therefore partly reflects the bookkeeping, not the scale of the
positive part, and L18e showed it weak and spread for D′ 13 / 17. The open item after the sum rule is the positive
low-k part, so the re-keyed test reads where that part ENDS.

Per h = 1 field (as fn1_l18e_run, whose chi() and fn1_l18c_run's spectrum() / binned() are imported unchanged): one pass
over the pinned archive to X*; S_k (mirrored set) once and S_k^χ′ for D′ ∈ {5, 29, 41}; c_{D′}(k) = S_k S_k^χ′/N,
N = 2n, k = 1 … 4·10⁶. Binned on k/k*:
- **eighth-decade bins**, edges 10^(−3 + j/8), j = 0 … 32 (10⁻³ to 10), for the reading (finer than L18e's
  quarter-decade, as the L18e report proposed);
- for D′ = 5 also on L18e's quarter-decade bins: **ANCHOR**, those must equal the L18e record
  (results/l18e/FN1_L18E_RUN.json, sha256 da09e3b6…) bit for bit in every field, else VOID. D′ = 5 is the reference,
  already viewed; it is not a test character.
Per bin: count, mean, SD of c, and of the base and twisted spectra |S_k|²/N, |S_k^χ′|²/N.

Cost (Will: cost first): the same work as L18e (one load and four 2²⁷ FFTs per field), which measured 1,827 CPU-s =
0.51 core-h; the extra binning is small. **Price 0.55 core-h**; stop: projected CPU above 1.25 × 0.55 = 0.69 core-h after
any field stops the run (STOPPED). Peak memory about 20 GB (L18e: 19.9 GB). Queue: spot pueue specarith-scored.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18f_run.py PINS L18E_RUN_JSON OUT_ABS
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
import fn1_l18c_run as L
import fn1_l18e_run as E

PINS_SHA = "e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96"
L18E_SHA = "da09e3b6cb685222aa48e6e0ca2f181a1b250b53657aea4fd1d36f116c2b834c"
DPS = [5, 29, 41]
EDGES_E = [10 ** (-3 + j / 8) for j in range(33)]
PRICE_CORE_H, STOP_X = 0.55, 1.25


def field_pass(f, a, l18e_f):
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
    th = np.concatenate(ts); del ts
    norms = np.concatenate(ps); del ps
    n = len(th)
    D, w = L.W[f]
    ks = 4 * math.pi * math.sqrt(R.XSTAR) / (w * math.sqrt(D))
    N = 2.0 * n
    k = np.arange(1, L.KMAX + 1, dtype=np.float64)
    S = L.spectrum(th, None)
    out = dict(n=int(n), k_star=ks, D={})
    for dp in DPS:
        x = E.chi(norms, dp)
        Sc = L.spectrum(th, x)
        c = S * Sc / N
        vals = dict(c=c, base=S * S / N, twisted=Sc * Sc / N)
        o = dict(n_plus=int((x > 0).sum()), n_minus=int((x < 0).sum()), bins_e=L.binned(k / ks, vals, EDGES_E))
        if dp == 5:
            o["anchor_l18e"] = L.binned(k / ks, vals, E.EDGES_Q) == l18e_f["D"]["5"]["bins_q"]
        out["D"][str(dp)] = o
        del x, Sc, c, vals
    del th, norms, S, k
    return out


def main(pins_path, l18e_path, outp):
    T0, C0 = time.time(), L.cpu()
    assert os.path.ismount("/mnt/data"), "mount guard"
    assert R.sha_file(pins_path) == PINS_SHA, "pins"
    assert R.sha_file(l18e_path) == L18E_SHA, "L18e run record"
    pins = json.load(open(pins_path))
    l18e = json.load(open(l18e_path))["fields"]
    res = dict(label="L18f: c(k) for D' = 5 (reference), 29, 41 at X*, eighth-decade k/k* bins (harmonics only; no verdict)",
               DPS=DPS, edges_e=EDGES_E, KMAX=L.KMAX, M=L.M, pins_sha256=PINS_SHA, l18e_sha256=L18E_SHA,
               price_core_h=PRICE_CORE_H, stop_x=STOP_X, fields={}, status="RUNNING")
    timing = {}
    for i, f in enumerate(R.H1):
        t = time.time()
        o = field_pass(f, pins["archives"][f], l18e[f])
        res["fields"][f] = o
        timing[f] = time.time() - t
        used = L.cpu() - C0
        proj = used / (i + 1) * len(R.H1) / 3600
        print(f, "done", "anchor", o["D"]["5"]["anchor_l18e"], "cpu %.0f s, projected %.2f core-h" % (used, proj),
              flush=True)
        if not o["D"]["5"]["anchor_l18e"]:
            res["status"] = f"VOID (anchor mismatch at {f})"
            break
        if proj > STOP_X * PRICE_CORE_H:
            res["status"] = f"STOPPED (cost: projected {proj:.2f} core-h > {STOP_X * PRICE_CORE_H:.2f})"
            break
    else:
        res["status"] = "DONE"
    timing.update(total_wall=time.time() - T0, cpu_s=L.cpu() - C0,
                  maxrss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576)
    safeio.write_json(outp, res, overwrite=False)
    with open(outp + ".timing", "w") as fh:
        json.dump(timing, fh)
    print(res["status"])
    return 0 if res["status"] == "DONE" else (2 if res["status"].startswith("VOID") else 3)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

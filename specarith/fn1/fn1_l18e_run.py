# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18e D′ discriminator (Will, 2026-11-05): harmonic-resolved cross term c(k) for D′ = 5, 13 and 17 on the h = 1 sets
at X*. Descriptive; committed before computing with its analysis (lead/fn1_l18e_analyse.py). Harmonics only (no R);
no h = 2 data; decides nothing.

Per h = 1 field: one pass over the pinned archive to X* (as fn1_l18c_run). S_k (mirrored set) once, and S_k^χ′ for each
D′ with χ′(p) = (D′/p) (+1 / −1 by the nonzero squares mod D′, 0 at p = D′). c_{D′}(k) = S_k S_k^χ′/N, N = 2n,
k = 1 … 4·10⁶, by fn1_l18c_run.spectrum (2²⁷-bin histogram FFT, bin-centre phase), imported unchanged.
Binned:
- on L18c's k/k* bins (ANCHOR: the D′ = 5 bins must equal L18c's X* record bit for bit, else VOID);
- on COARSER quarter-decade k/k* bins, edges 10^(−3 + j/4), j = 0 … 16 (10⁻³ to 10), for the crossing (Will: "coarser
  bins than L18c(c) so single bins don't decide the crossing").
Per bin: count, mean, SD of c. Also the base and twisted spectra |S_k|²/N and |S_k^χ′|²/N on the coarse bins.

Cost (Will: cost first): price 0.5 core-h. L18c took about 600 CPU-s per field for three X with R at four K and two
FFTs each (about 25 s per X-pass of FFT work). Here, per field: one load (about 50 s) and four 2²⁷ FFTs with their
binning (about 60 s), so about 110 s per field and 0.3 core-h for nine. Stop rule: projected CPU above 1.25 × 0.5 =
0.63 core-h after any field stops the run (STOPPED). Peak memory about 14 GB.
TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18e_run.py PINS L18C_RUN_JSON OUT_ABS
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

PINS_SHA = "e591fc3f370880be8b6fd780d6fc3d533989dbe1d53d8f3e49dcec2fa90bce96"
L18C_SHA = "9cb1631fdfc5c22988be8a739548e6288ef21a47afc4c2299b0e742abedaf6b6"
DPS = [5, 13, 17]
EDGES_Q = [10 ** (-3 + j / 4) for j in range(17)]
PRICE_CORE_H, STOP_X = 0.5, 1.25


def chi(norms, dp):
    r = norms % dp
    sq = np.array(sorted({(a * a) % dp for a in range(1, dp)}), dtype=np.int64)
    return np.where(np.isin(r, sq), 1.0, np.where(r == 0, 0.0, -1.0))


def field_pass(f, a, l18c_x):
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
        x = chi(norms, dp)
        Sc = L.spectrum(th, x)
        c = S * Sc / N
        o = dict(n_plus=int((x > 0).sum()), n_minus=int((x < 0).sum()),
                 bins_q=L.binned(k / ks, dict(c=c, base=S * S / N, twisted=Sc * Sc / N), EDGES_Q))
        if dp == 5:
            o["bins_rel"] = L.binned(k / ks, dict(c=c, base=S * S / N, twisted=Sc * Sc / N), L.EDGES_REL)
            o["anchor_l18c"] = o["bins_rel"] == l18c_x["bins_rel"]
        out["D"][str(dp)] = o
        del x, Sc, c
    del th, norms, S, k
    return out


def main(pins_path, l18c_path, outp):
    T0, C0 = time.time(), L.cpu()
    assert os.path.ismount("/mnt/data"), "mount guard"
    assert R.sha_file(pins_path) == PINS_SHA, "pins"
    assert R.sha_file(l18c_path) == L18C_SHA, "L18c run record"
    pins = json.load(open(pins_path))
    l18c = json.load(open(l18c_path))["fields"]
    res = dict(label="L18e D' discriminator: c(k) for D' = 5, 13, 17 at X* (harmonics only; no verdict)", DPS=DPS,
               edges_q=EDGES_Q, edges_rel=L.EDGES_REL, KMAX=L.KMAX, M=L.M, pins_sha256=PINS_SHA, l18c_sha256=L18C_SHA,
               price_core_h=PRICE_CORE_H, stop_x=STOP_X, fields={}, status="RUNNING")
    timing = {}
    for i, f in enumerate(R.H1):
        t = time.time()
        o = field_pass(f, pins["archives"][f], l18c[f]["X"][str(R.XSTAR)])
        res["fields"][f] = o
        timing[f] = time.time() - t
        used = L.cpu() - C0
        proj = used / (i + 1) * len(R.H1) / 3600
        print(f, "done", "anchor", o["D"]["5"]["anchor_l18c"], "cpu %.0f s, projected %.2f core-h" % (used, proj),
              flush=True)
        if not o["D"]["5"]["anchor_l18c"]:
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

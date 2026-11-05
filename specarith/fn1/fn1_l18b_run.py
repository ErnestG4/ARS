# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18b descriptive run (Will, 2026-11-04): the complementary half and an unmirrored R. Committed before computing,
with its analysis (lead/fn1_l18b_analyse.py) and the root-number covariate (lead/FN1_L18B_ROOTNO.json). Computes R
only; it reads no h = 2 data and decides nothing.

Per h = 1 field, ONE pass over the pinned archive's segments with hi ≤ X* (manifests pinned in fn1h2_pins.json;
every segment's sha256 checked), with the sealed read's helpers (fn1h2_read.theta_norm, Rs; mirror-and-sort as in
fn1h2_read.load). For D′ ∈ {5, 13, 17}, with χ′(p) = (D′/p) = +1 iff p mod D′ is a nonzero square:
- plus{D′}:  χ′(p) = +1, mirrored. ANCHOR: its R must equal the L18 run's thin{D′} R bit for bit (FN1_L18_RUN.json,
             sha256 d68a511d…), so the D′ = 5 case also equals the sealed READ1 χ′ control. A mismatch makes the run VOID.
- minus{D′}: χ′(p) = −1, mirrored.
- uplus{D′}, uminus{D′}: the same halves, unmirrored.
- ufull: the whole set, unmirrored.
R(K) at K_P = 57,801 / 7,873 / 2,906, normalised by each set's own N/K (N = 2n mirrored, n unmirrored).

**Unmirrored, as operationalised here.** The archives store one angle per split p: (0, ½) for eight fields (the folded
angle), and a convention-chosen representative for ℤ[ω]. The mirrored set {θ, 1 − θ} is the set of all split prime
ideals. "Unmirrored" = one ideal per p, θ or 1 − θ chosen by a seeded fair coin (numpy default_rng(20261105 + field
index), one coin per p, shared by all subsets of that field). The mirrored windows pair up (j ↔ K − 1 − j), so,
conditional on the data, E[R_unm] = ½·R_mir + ½ exactly, with binomial noise of SD 1/√K (derivation in L18b,
OPEN_LEADS.md). The analysis checks that identity.

Cost (Will: cost first): price 2.0 core-h. L18 took 2,885 CPU-s for nine × (one load, five sets of 4.4·10⁸ points),
about 64 s per set-equivalent. Here: nine × (one load; three × [two mirrored halves of 4.4·10⁸ points, two unmirrored
halves of 2.2·10⁸]; one unmirrored full set of 4.4·10⁸) = nine × 10 set-equivalents ≈ 1.6 core-h. Stop rule: after
each field, projected CPU above 1.25 × 2.0 = 2.5 core-h stops the run (STOPPED). Memory: about 20 GB peak (L18:
25 GB).

Writes OUT (JSON, sorted keys) and OUT.timing. TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18b_run.py PINS L18_RUN_JSON OUT_ABS
"""
import hashlib, json, os, resource, sys, time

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
L18_SHA = "d68a511d492a8653dc3b7bee73fda1a04a086ef5bcef6e6d3c3d5cfde111d266"
DPS = [5, 13, 17]
SEED = 20261105
PRICE_CORE_H, STOP_X = 2.0, 1.25


def qr(dp):
    return np.array(sorted({(a * a) % dp for a in range(1, dp)}), dtype=np.int64)


def mirror_sort(half):
    n = len(half)
    th = np.empty(2 * n, np.float64)
    th[:n] = half
    th[n:] = np.mod(1.0 - half, 1.0)
    th.sort()
    return th


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime


def field_pass(i, f, a):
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
        ts.append(t)
        ps.append(np.asarray(p, dtype=np.int64))
    full = np.concatenate(ts); del ts
    norms = np.concatenate(ps); del ps
    n = len(full)
    flip = np.random.default_rng(SEED + i).integers(0, 2, n).astype(bool)
    unm = np.where(flip, np.mod(1.0 - full, 1.0), full)
    del flip
    out = dict(n_full=int(n), ufull=dict(n=int(n), R=R.Rs(np.sort(unm))))
    for dp in DPS:
        m = np.isin(norms % dp, qr(dp))
        zero = (norms % dp) == 0
        mm = ~m & ~zero
        for name, mask in (("plus", m), ("minus", mm)):
            h = full[mask]
            out[f"{name}{dp}"] = dict(n=int(len(h)), R=R.Rs(mirror_sort(h)))
            del h
            u = np.sort(unm[mask])
            out[f"u{name}{dp}"] = dict(n=int(len(u)), R=R.Rs(u))
            del u
        out[f"zero{dp}"] = int(zero.sum())
        del m, mm, zero
    del full, norms, unm
    return out


def main(pins_path, l18_path, out):
    T0, C0 = time.time(), cpu()
    assert os.path.ismount("/mnt/data"), "mount guard"
    assert R.sha_file(pins_path) == PINS_SHA, "pins"
    assert R.sha_file(l18_path) == L18_SHA, "L18 run record"
    pins = json.load(open(pins_path))
    l18 = json.load(open(l18_path))["fields"]
    res = dict(label="L18b complementary-half and unmirrored run (R only; no verdict)", X_star=R.XSTAR, K_P=R.KP,
               pins_sha256=PINS_SHA, l18_sha256=L18_SHA, seed=SEED, price_core_h=PRICE_CORE_H, stop_x=STOP_X,
               fields={}, status="RUNNING")
    timing = {}
    for i, f in enumerate(R.H1):
        t = time.time()
        o = field_pass(i, f, pins["archives"][f])
        o["anchor_plus_equals_L18"] = all(o[f"plus{dp}"]["R"] == l18[f][f"thin{dp}"]["R"]
                                          and o[f"plus{dp}"]["n"] == l18[f][f"thin{dp}"]["n"] for dp in DPS)
        res["fields"][f] = o
        timing[f] = time.time() - t
        used = cpu() - C0
        proj = used / (i + 1) * len(R.H1) / 3600
        print(f, "done", "anchor", o["anchor_plus_equals_L18"], "cpu %.0f s, projected %.2f core-h" % (used, proj),
              flush=True)
        if not o["anchor_plus_equals_L18"]:
            res["status"] = f"VOID (anchor mismatch at {f})"
            break
        if proj > STOP_X * PRICE_CORE_H:
            res["status"] = f"STOPPED (cost: projected {proj:.2f} core-h > {STOP_X * PRICE_CORE_H:.2f})"
            break
    else:
        res["status"] = "DONE"
    timing.update(total_wall=time.time() - T0, cpu_s=cpu() - C0,
                  maxrss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576)
    safeio.write_json(out, res, overwrite=False)
    with open(out + ".timing", "w") as fh:
        json.dump(timing, fh)
    print(res["status"])
    return 0 if res["status"] == "DONE" else (2 if res["status"].startswith("VOID") else 3)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

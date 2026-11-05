# SPDX-License-Identifier: AGPL-3.0-or-later
"""L18 confirmatory descriptive run (Will, 2026-11-04): fresh characters D′ = 13 and 17 on the nine h = 1 sets at
X* = 2·10¹⁰. Committed before computing, with its predictions (lead/FN1_L18_PRED.json) and its analysis
(lead/fn1_l18_analyse.py). Computes R only; it reads no h = 2 data and decides nothing.

Per h = 1 field, ONE pass over the pinned archive's segments with hi ≤ X* (manifest pinned in fn1h2_pins.json; every
segment's sha256 checked against its manifest), using the sealed read's own helpers (fn1h2_read.theta_norm, Rs; same
mirror-and-sort construction as fn1h2_read.load):
- thin5:  p with (5/p) = +1, i.e. p mod 5 ∈ {1, 4}. ANCHOR: its R must equal the sealed READ1.json χ′ control
          bit for bit (same rows, same order, same arithmetic). A mismatch makes the run VOID.
- thin13: p with (13/p) = +1, i.e. p mod 13 a nonzero square (13 ≡ 1 mod 4, so (13/p) = (p/13)).
- thin17: p with (17/p) = +1, i.e. p mod 17 a nonzero square.
- pre13, pre17: the field's first n rows in prime order, n = the thinned count for that D′ (Will's (c): matched
  halving by prime cutoff at the same N). The largest norm in each prefix is recorded.
R(K) at K_P = 57,801 / 7,873 / 2,906 for each set, normalised by its own N/K, as in the read.

Cost (Will's (e), first): price 1.5 core-h. From the sealed read's timings: its χ′ + matched-N step took
1,198–1,888 CPU-s for nine fields × (two loads, two 4.4·10⁸-row sets); its reference step 1,223–1,799 CPU-s for nine
× (one load, one 8.8·10⁸-row set). Here: nine × (one load, five 4.4·10⁸-row sets) ≈ 1.1 core-h at read-2 speed,
≈ 1.5 at read-1 speed. Stop rule: after each field, the CPU used so far is projected to nine fields; if the
projection exceeds 1.25 × 1.5 = 1.9 core-h, the run writes what it has, marks STOPPED and exits 3.

Writes OUT (JSON, sorted keys) and OUT.timing. TOOLKIT §9.I: safeio.enforce(); output to scratch.
    python fn1_l18_run.py PINS READ1_JSON OUT_ABS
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
READ_SHA = "4ab297584208ea5084718c9f99e25421aaece688d526a621b3029360e033fa71"
DPS = [5, 13, 17]
PRICE_CORE_H, STOP_X = 1.5, 1.25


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


def field_pass(f, a):
    mp = os.path.join(a["dir"], "MANIFEST.json")
    assert R.sha_file(mp) == a["manifest_sha256"], ("manifest pin", f)
    man = json.load(open(mp))
    segs = [s for s in man["segments"] if s["hi"] <= R.XSTAR]
    assert segs and segs[-1]["hi"] == R.XSTAR, ("archive does not reach X*", f)
    full_t, full_p = [], []
    thin = {dp: [] for dp in DPS}
    sq = {dp: qr(dp) for dp in DPS}
    for s in segs:
        path = os.path.join(a["dir"], f"seg_{s['k']:04d}.npy")
        assert hashlib.sha256(open(path, "rb").read()).hexdigest() == s["sha256"], path
        rows = np.load(path)
        assert len(rows) == s["rows"], ("segment rows", path)
        t, p = R.theta_norm(f, rows)
        full_t.append(t)
        full_p.append(np.asarray(p, dtype=np.int64))
        for dp in DPS:
            thin[dp].append(t[np.isin(p % dp, sq[dp])])
    full = np.concatenate(full_t); del full_t
    norms = np.concatenate(full_p); del full_p
    out = dict(n_full=int(len(full)))
    for dp in DPS:
        h = np.concatenate(thin[dp]); thin[dp] = None
        n = len(h)
        out[f"thin{dp}"] = dict(n=int(n), R=R.Rs(mirror_sort(h)))
        del h
        if dp != 5:
            out[f"pre{dp}"] = dict(n=int(n), p_max=int(norms[:n].max()), R=R.Rs(mirror_sort(full[:n].copy())))
    del full, norms
    return out


def main(pins_path, read_path, out):
    T0, C0 = time.time(), cpu()
    assert os.path.ismount("/mnt/data"), "mount guard"
    assert R.sha_file(pins_path) == PINS_SHA, "pins"
    assert R.sha_file(read_path) == READ_SHA, "sealed READ1"
    pins = json.load(open(pins_path))
    chi5 = json.load(open(read_path))["chi5_control"]
    res = dict(label="L18 fresh-character run (R only; no verdict)", X_star=R.XSTAR, K_P=R.KP, pins_sha256=PINS_SHA,
               read_sha256=READ_SHA, price_core_h=PRICE_CORE_H, stop_x=STOP_X, fields={}, status="RUNNING")
    timing = {}
    for i, f in enumerate(R.H1):
        t = time.time()
        o = field_pass(f, pins["archives"][f])
        o["anchor_thin5_equals_READ1"] = (o["thin5"]["R"] == chi5[f]["R"] and o["thin5"]["n"] == chi5[f]["n"])
        res["fields"][f] = o
        timing[f] = time.time() - t
        used = cpu() - C0
        proj = used / (i + 1) * len(R.H1) / 3600
        print(f, "done", "anchor", o["anchor_thin5_equals_READ1"], "cpu %.0f s, projected %.2f core-h" % (used, proj),
              flush=True)
        if not o["anchor_thin5_equals_READ1"]:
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

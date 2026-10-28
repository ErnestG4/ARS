"""G0 rows Poisson, picket, jitter, GUE-sc, GUE-local, GOE (ENGINE_V2_SPEC.md §9). Usage: g0_spectral.py <row>

Common: K = 5 sine tapers. Bin statistics are per-replicate bin means; the gate scores the replicate mean of
each bin with Bonferroni-simultaneous 99% intervals (§8). Convergence (§7): the outcome at the sealed replicate
count R and at 2R must agree, or the row is void. Each row has a witness that must FAIL.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.linalg import eigvalsh_tridiagonal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from engine import farey, refs, sf, unfold  # noqa: E402

K = 5
CHUNK = 20
WITNESS_SU = 1.0      # D8


def poisson_events(n, g):
    return np.cumsum(g.exponential(1.0, n))


def gue_tridiag(N, g):
    """Dumitriu-Edelman beta=2: diag N(0,1), off chi_{2k}/sqrt(2), k = N-1..1; semicircle radius 2 sqrt(N)."""
    d = g.standard_normal(N)
    e = np.sqrt(g.chisquare(2 * np.arange(N - 1, 0, -1))) / np.sqrt(2)
    return eigvalsh_tridiagonal(d, e), 2 * np.sqrt(N)


def bins_tau(edges_lo, edges_hi, width=0.05):
    out = []
    for a, b in zip(edges_lo, edges_hi):
        e = np.round(np.arange(a, b + 1e-12, width), 10)
        out += list(zip(e[:-1], e[1:]))
    return out


def bin_means(S, f, bins):
    return np.array([S[(f >= a) & (f < b)].mean() for a, b in bins])


def score_bins(B, target, margin):
    m, se = B.mean(0), B.std(0, ddof=1) / np.sqrt(B.shape[0])
    return C.equivalence(m, se, target, margin)


PILOTS = {}


def two_sizes(gate, tag, R, per_rep, specs=None):
    """Replicate-level rows for R and 2R (2R reuses the first R chunks: seeds are per replicate).
    D5: specs = [(column slice, margin, scale or None)]; R is raised to the pilot-powered count, the strictest
    over the specs (a relative margin is applied to the columns divided by their scale)."""
    if specs:
        P = np.array([np.atleast_1d(per_rep(C.PILOT_OFFSET + i)) for i in range(50)])
        need, recs = R, []
        for sl, margin, scale in specs:
            cols = P[:, sl] if scale is None else P[:, sl] / np.asarray(scale)[None, :]
            sd = cols.std(axis=0, ddof=1).max()
            z = C.z_simultaneous(cols.shape[1])
            r_need = int(np.ceil((2 * z * sd / margin) ** 2))
            recs.append(dict(margin=margin, worst_sd=float(sd), z_sim=z, R_needed=r_need))
            need = max(need, r_need)
        PILOTS[f"{gate}/{tag}"] = dict(R_d1=R, R=need, specs=recs)
        print(f"{gate} {tag}: D5 pilot -> R={need} (D1 {R})", flush=True)
        R = need
    ck = C.Checkpoint(gate, tag)
    full = ck.run(int(np.ceil(2 * R / CHUNK)), lambda c: np.array([per_rep(r) for r in range(c * CHUNK, min(2 * R, (c + 1) * CHUNK))]))
    return full[:R], full


# --------------------------------------------------------------------------------------------- rows
def row_poisson():
    gate, N, R = "G0.Poisson", 10_000 * C.SIZE, 200

    def stat(events):
        T = events[-1] - events[0]
        W = farey.resolution_width(T, K)
        f = np.arange(max(5 / T, 0.01), 1.0, W)
        S = sf.structure_factor(events, f, K=K)
        D = stats.kstest(K * S, stats.gamma(K).cdf).statistic
        return [D, 1.63 / np.sqrt(f.size), S.mean(), f.size]

    def per_rep(r):
        return stat(poisson_events(N, C.rng(gate, r)))

    def per_rep_w(r):
        ev, rad = gue_tridiag(int(N / 0.8), C.rng(gate + ".witness", r))
        return stat(unfold.semicircle_unfold(ev, rad).x)

    out = {}
    for lab, A in zip(("R", "2R"), two_sizes(gate, "poisson", R, per_rep, [(slice(2, 3), 0.02, None)])):
        ks_ok = int(np.sum(A[:, 0] <= A[:, 1]))
        okm, rows, _ = C.equivalence([A[:, 2].mean()], [A[:, 2].std(ddof=1) / np.sqrt(len(A))], [1.0], 0.02)
        out[lab] = dict(ks_within_crit=ks_ok, n=len(A), need=int(np.ceil(0.95 * len(A))), mean_S=rows[0],
                        passed=bool(ks_ok >= np.ceil(0.95 * len(A)) and okm))
    W = np.array([per_rep_w(r) for r in range(R)])
    wf = int(np.sum(W[:, 0] > W[:, 1]))
    out["witness"] = dict(gue_ks_beyond_crit=wf, n=R, all_fail=bool(wf >= 0.95 * R))
    return gate, out, out["R"]["passed"], out["witness"]["all_fail"], out["R"]["passed"] == out["2R"]["passed"]


def row_picket():
    gate, N = "G0.picket", 10_000 * C.SIZE
    x = np.arange(N, dtype=np.float64)
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    S1 = sf.structure_factor(x, [1.0, 2.0], K=K)
    h = sf.taper_values(x, x[0], T, K)
    H = sf.taper_transforms([1.0, 2.0], x[0], T, K)
    lam = (N - 1) / T
    pred = np.mean(np.abs(h.sum(1)[:, None] - lam * H) ** 2 / np.sum(h * h, 1)[:, None], axis=0)
    rel = np.abs(S1 / pred - 1)
    fg = np.arange(0.05, 2.0, W / 2)
    dist = np.abs(fg - np.round(fg))
    fg = fg[dist >= 3 * W]
    Sg = sf.structure_factor(x, fg, K=K)
    leak = float(Sg.max() / S1[0])
    ok = bool(rel.max() <= 1e-6 and leak <= 1e-3)
    # witness: jittered clock sigma = 0.2 scored against the picket peak prediction
    xj = np.sort(x + C.rng(gate + ".witness", 0).normal(0, 0.2, N))
    Sj = sf.structure_factor(xj, [1.0, 2.0], K=K)
    w_fail = bool(np.max(np.abs(Sj / pred - 1)) > 1e-6)
    out = dict(peak_rel_err=rel.tolist(), leakage_max_over_peak=leak, W_res=W, passed=ok,
               witness=dict(jitter_peak_rel_err=np.abs(Sj / pred - 1).tolist(), all_fail=w_fail))
    return gate, out, ok, w_fail, None


def row_jitter():
    gate, N, R = "G0.jitter", 10_000 * C.SIZE, 200
    x0 = np.arange(N, dtype=np.float64)
    T = N - 1.0
    W = farey.resolution_width(T, K)
    bins = [(a, b) for a, b in bins_tau([0.05], [2.0]) if min(abs(a - round(a)), abs(b - round(b))) >= 3 * W
            and not (a < round((a + b) / 2) < b)]
    fg = np.arange(0.05, 2.0, W / 2)
    fg = fg[np.abs(fg - np.round(fg)) >= 3 * W]
    picket = sf.structure_factor(x0, [1.0, 2.0], K=K)
    out, ok_all, conv_all = {}, True, True
    for sigma in (0.05, 0.1, 0.2):
        def per_rep(r, sigma=sigma):
            x = np.sort(x0 + C.rng(gate, int(sigma * 1000), r).normal(0, sigma, N))
            S = sf.structure_factor(x, fg, K=K)
            Sp = sf.structure_factor(x, [1.0, 2.0], K=K)
            return np.concatenate([bin_means(S, fg, bins), Sp / picket])
        res = {}
        nb0 = len(bins)
        ms0 = [m for m in (1, 2) if refs.bragg_weight(m, sigma) * picket[m - 1] >= 100]
        specs = [(slice(0, nb0), 0.03, None)] + ([(slice(nb0 + ms0[0] - 1, nb0 + ms0[-1]), 0.05,
                                                   refs.bragg_weight(ms0, sigma))] if ms0 else [])
        for lab, A in zip(("R", "2R"), two_sizes(gate, f"sigma{sigma}", R, per_rep, specs)):
            nb = len(bins)
            tgt = np.array([refs.jitter_diffuse(np.linspace(a, b, 101), sigma).mean() for a, b in bins])
            okb, rowb, _ = score_bins(A[:, :nb], tgt, 0.03)
            ms = [m for m in (1, 2) if refs.bragg_weight(m, sigma) * picket[m - 1] >= 100]
            if ms:
                Pk = A[:, nb:][:, [m - 1 for m in ms]]
                wts = refs.bragg_weight(ms, sigma)
                okp, rowp, _ = C.equivalence(Pk.mean(0), Pk.std(0, ddof=1) / np.sqrt(len(Pk)), wts, 0.05, relative=True)
            else:
                okp, rowp = True, []
            res[lab] = dict(bins_pass=okb, peaks_pass=okp, peak_rows=rowp, n_bins=nb, passed=bool(okb and okp),
                            worst_bin=max(rowb, key=lambda r: abs(r["mean"] - r["target"])))
        out[f"sigma={sigma}"] = res
        ok_all &= res["R"]["passed"]
        conv_all &= res["R"]["passed"] == res["2R"]["passed"]
    # witness: sigma = 0.1 data against the sigma = 0.2 answer
    A = C.Checkpoint(gate, "sigma0.1").run(int(np.ceil(2 * R / CHUNK)), None)[:R]
    nb = len(bins)
    tgt2 = np.array([refs.jitter_diffuse(np.linspace(a, b, 101), 0.2).mean() for a, b in bins])
    okw, _, _ = score_bins(A[:, :nb], tgt2, 0.03)
    out["witness"] = dict(sigma01_vs_sigma02_answer_passes=okw, all_fail=not okw)
    return gate, out, ok_all, not okw, conv_all


def _rmt_row(gate, kind, sizes, target_fn, margin, witness):
    taus = bins_tau([0.1, 1.1], [0.9, 2.0])
    out, ok_all, conv_all, w_all = {}, True, True, True
    for N, R in sizes.items():
        def spectrum(r, N=N, seedtag=gate):
            g = C.rng(seedtag, N, r)
            ev, rad = (refs.gue if kind == "gue" else refs.goe)(N, g)
            return unfold.semicircle_unfold(ev, rad).x

        def per_rep(r, N=N):
            x = spectrum(r)
            T = x[-1] - x[0]
            fg = np.arange(0.1, 2.0, farey.resolution_width(T, K) / 2)
            return bin_means(sf.structure_factor(x, fg, K=K), fg, taus)
        tgt = np.array([target_fn(np.linspace(a, b, 101)).mean() for a, b in taus])
        res = {}
        for lab, A in zip(("R", "2R"), two_sizes(gate, f"{kind}_N{N}", R, per_rep, [(slice(None), margin, None)])):
            ok, rows, z = score_bins(A, tgt, margin)
            res[lab] = dict(passed=ok, z=z, worst=max(rows, key=lambda r: abs(r["mean"] - r["target"])),
                            failing_bins=[(taus[i], r) for i, r in enumerate(rows) if not r["ok"]])
        Wrows = witness(N, R, taus, tgt)
        res["witness"] = Wrows
        out[str(N)] = res
        ok_all &= res["R"]["passed"]
        conv_all &= res["R"]["passed"] == res["2R"]["passed"]
        w_all &= Wrows["all_fail"]
        print(gate, N, res["R"]["passed"], res["2R"]["passed"], Wrows["all_fail"], flush=True)
    return gate, out, ok_all, w_all, conv_all


def row_gue_sc():
    gate = "G0.GUE-sc"

    def witness(N, R, taus, tgt):
        def per_rep(r):
            x = poisson_events(int(0.8 * N), C.rng(gate + ".witness", N, r))
            fg = np.arange(0.1, 2.0, farey.resolution_width(x[-1] - x[0], K) / 2)
            return bin_means(sf.structure_factor(x, fg, K=K), fg, taus)
        A = np.array([per_rep(r) for r in range(min(R, 200))])
        ok, rows, _ = score_bins(A, tgt, 0.04)
        sel = [i for i, (a, b) in enumerate(taus) if b <= 0.6]
        return dict(all_fail=all(not rows[i]["ok"] for i in sel), bins_checked=len(sel))
    return _rmt_row(gate, "gue", {400: 2000, 1600: 500}, refs.K_gue, 0.04, witness)


def row_goe():
    gate = "G0.GOE"

    def witness(N, R, taus, tgt):
        def per_rep(r):
            ev, rad = refs.gue(N, C.rng(gate + ".witness", N, r))
            x = unfold.semicircle_unfold(ev, rad).x
            fg = np.arange(0.1, 2.0, farey.resolution_width(x[-1] - x[0], K) / 2)
            return bin_means(sf.structure_factor(x, fg, K=K), fg, taus)
        A = np.array([per_rep(r) for r in range(min(R, 200))])
        ok, rows, _ = score_bins(A, tgt, 0.04)
        sel = [i for i, (a, b) in enumerate(taus) if a >= 0.1 and b <= 0.5]
        return dict(all_fail=all(not rows[i]["ok"] for i in sel), bins_checked=len(sel))
    return _rmt_row(gate, "goe", {400: 2000, 1600: 500}, refs.K_goe, 0.04, witness)


def row_gue_local():
    gate, sizes, sigma_u = "G0.GUE-local", {1600: 500, 3200: 250}, 50
    out, ok_all, conv_all, w_all = {}, True, True, True
    for N, R in sizes.items():
        def per_rep(r, N=N, su=sigma_u):
            ev, rad = refs.gue(N, C.rng(gate, N, r))
            ev = np.sort(ev)
            n = ev.size
            lo, hi = int(round(0.1 * n)), int(round(0.9 * n))
            xs = unfold.semicircle_unfold(ev, rad).x
            ul = unfold.local_unfold(ev[lo:hi], sigma_u=su)
            xl = ul.x
            t_lo = max(0.1, ul.f_min)
            taus = [b for b in bins_tau([0.1, 1.1], [0.9, 2.0]) if b[0] >= t_lo]
            fs = np.arange(0.1, 2.0, farey.resolution_width(xs[-1] - xs[0], K) / 2)
            fl = np.arange(0.1, 2.0, farey.resolution_width(xl[-1] - xl[0], K) / 2)
            Ss = bin_means(sf.structure_factor(xs, fs, K=K), fs, taus)
            Sl = bin_means(sf.structure_factor(xl, fl, K=K), fl, taus)
            return np.concatenate([Sl, Sl - Ss])
        taus = [b for b in bins_tau([0.1, 1.1], [0.9, 2.0]) if b[0] >= max(0.1, unfold.f_min_local(sigma_u))]
        nb = len(taus)
        tgt = np.array([refs.K_gue(np.linspace(a, b, 101)).mean() for a, b in taus])
        res = {}
        for lab, A in zip(("R", "2R"), two_sizes(gate, f"N{N}", R, per_rep,
                                                [(slice(0, nb), 0.04, None), (slice(nb, 2 * nb), 0.03, None)])):
            ok1, rows1, _ = score_bins(A[:, :nb], tgt, 0.04)
            ok2, rows2, _ = score_bins(A[:, nb:], np.zeros(nb), 0.03)
            res[lab] = dict(passed=bool(ok1 and ok2), vs_K_gue=ok1, vs_semicircle_same_matrices=ok2,
                            worst_K=max(rows1, key=lambda r: abs(r["mean"] - r["target"])),
                            worst_diff=max(rows2, key=lambda r: abs(r["mean"])))

        def per_rep_w(r, N=N):
            ev, rad = refs.gue(N, C.rng(gate + ".witness", N, r))
            ev = np.sort(ev)
            n = ev.size
            xl = unfold.local_unfold(ev[int(round(0.1 * n)):int(round(0.9 * n))], sigma_u=WITNESS_SU).x
            fl = np.arange(0.1, 0.2, farey.resolution_width(xl[-1] - xl[0], K) / 2)
            return bin_means(sf.structure_factor(xl, fl, K=K), fl, [(0.1, 0.15), (0.15, 0.2)])
        Aw = np.array([per_rep_w(r) for r in range(min(R, 200))])
        tw = np.array([refs.K_gue(np.linspace(a, b, 101)).mean() for a, b in [(0.1, 0.15), (0.15, 0.2)]])
        okw, roww, _ = score_bins(Aw, tw, 0.04)
        # D7: the witness must fail in every bin where the sealed high-pass formula predicts a shortfall > 2 margins
        su_w = WITNESS_SU
        pred = [float(np.mean(refs.K_gue(fb) * (1 - np.exp(-2 * np.pi ** 2 * su_w ** 2 * fb ** 2)) ** 2))
                for fb in (np.linspace(0.1, 0.15, 101), np.linspace(0.15, 0.2, 101))]
        must = [i for i in range(2) if abs(tw[i] - pred[i]) > 2 * 0.04]
        for i, r_ in enumerate(roww):
            r_["predicted_by_highpass"] = pred[i]
            r_["must_fail"] = i in must
        if len(must) != 2:
            raise RuntimeError(f"D8: witness kernel sigma_u={su_w} does not give a 2-margin shortfall in both bins")
        res["witness"] = dict(sigma_u=su_w, rows=roww, rule="D8", must_fail_bins=must,
                              all_fail=bool(must) and all(not roww[i]["ok"] for i in must))
        out[str(N)] = res
        ok_all &= res["R"]["passed"]
        conv_all &= res["R"]["passed"] == res["2R"]["passed"]
        w_all &= res["witness"]["all_fail"]
        print(gate, N, res["R"]["passed"], res["2R"]["passed"], res["witness"]["all_fail"], flush=True)
    return gate, out, ok_all, w_all, conv_all


ROWS = {"poisson": row_poisson, "picket": row_picket, "jitter": row_jitter, "gue_sc": row_gue_sc,
        "goe": row_goe, "gue_local": row_gue_local}


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    gate, out, ok, wfail, conv = ROWS[sys.argv[1]]()
    # D24: conv None = not computed in this script (decided by gates/convergence.py from the .x2 run); wfail None = no
    # witness exists for this row. Neither is ever written as True.
    conv_ok = True if conv is None else conv
    wf_ok = True if wfail is None else wfail
    gate = C.x2_gate(gate)
    out["pilot_D5"] = PILOTS
    out.update(gate=gate, passed=bool(ok), witness_fails_as_required=None if wfail is None else bool(wfail),
               convergence_agrees=None if conv is None else bool(conv),
               convergence="decided by gates/convergence.py (D24)" if conv is None else "computed in-script",
               outcome=("PASS" if ok and wf_ok and conv_ok else "VOID" if not (wf_ok and conv_ok) else "FAIL")
               + (" (no witness)" if wfail is None else ""))
    C.audit_imports()
    print(gate, out["outcome"], C.write_result(gate, out), flush=True)


if __name__ == "__main__":
    main()

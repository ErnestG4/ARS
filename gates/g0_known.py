"""G0 rows COE, Fibonacci and circle map (ENGINE_V2_SPEC.md §9). Usage: g0_known.py <row>"""
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import g0_cue  # noqa: E402
from engine import farey, refs, sf, unfold  # noqa: E402

K = 5


def row_coe():
    gate, out, ok_all, w_all, conv_all = "G0.COE", {}, True, True, True
    for N, R in g0_cue.SIZES.items():
        def coe_phases(r, N=N):
            _, U = refs.cue(N, C.rng(gate, N, r))
            return refs.coe_from(U)
        res = {}
        ex = refs.coe_S(np.arange(1, 2 * N + 1), N)
        edges0 = np.arange(0, 2 * N + 1, N // 16)
        R, res["pilot_D5"] = C.powered_R(lambda r, N=N, ex=ex, e=edges0: g0_cue.block_row(coe_phases(r), N, ex, e, r),
                                         R, g0_cue.MARGIN)                                  # D5
        print(gate, N, "D5 pilot -> R =", R, flush=True)
        for lab, RR in (("R", R), ("2R", 2 * R)):
            B, edges = g0_cue.block_stats(coe_phases, N, RR, f"coe_N{N}", exact_fn=refs.coe_S, gate=gate)
            ok, rows, z = g0_cue.score(B, edges, N)
            res[lab] = dict(passed=ok, blocks=rows, replicates=RR)

        def cue_phases(r, N=N):
            th, _ = refs.cue(N, C.rng(gate + ".witness", N, r))
            return th
        Bw, edges = g0_cue.block_stats(cue_phases, N, R, f"witness_N{N}", exact_fn=refs.coe_S, gate=gate)
        _, roww, _ = g0_cue.score(Bw, edges, N)
        small = [r for r in roww if r["n_range"][1] <= N // 4]
        res["witness"] = dict(blocks_n_le_N_over_4=small, all_fail=all(not r["ok"] for r in small))
        out[str(N)] = res
        ok_all &= res["R"]["passed"]
        conv_all &= res["R"]["passed"] == res["2R"]["passed"]
        w_all &= res["witness"]["all_fail"]
        print(gate, N, res["R"]["passed"], res["2R"]["passed"], res["witness"]["all_fail"], flush=True)
    return gate, out, ok_all, w_all, conv_all


def _peak_test(x, rho, peaks, n_top=10):
    """Relative intensities of the n_top strongest predicted peaks (unfolded band (0, 2] = raw k <= 2 rho)."""
    T = x[-1] - x[0]
    top = [p for p in peaks if p[0] <= 2 * rho][:n_top]
    k = np.array([p[0] for p in top])
    I = np.array([p[1] for p in top])
    S = sf.structure_factor(x, k, K=K)
    rel_meas, rel_pred = S / S[0], I / I[0]
    return k, rel_meas, rel_pred, T


def row_fibonacci():
    gate = "G0.Fibonacci"
    rho = (refs.TAU + 2) / 5
    x = refs.fibonacci_points(10_000 * C.SIZE / rho)
    peaks = refs.fibonacci_peaks(2 * rho)
    k, rm, rp, T = _peak_test(x, rho, peaks)
    rel_err = np.abs(rm / rp - 1)
    ok_peaks = bool(np.all(rel_err <= 0.05))
    # no peak > 10x background outside the predicted module
    W = farey.resolution_width(T, K)
    fg = np.arange(5 / T, 2 * rho, W / 2)
    Sg = sf.structure_factor(x, fg, K=K)
    med = np.median(Sg)
    # D3: the coherent known answer, leakage included (ENGINE_V2_SPEC D3)
    tau, s5 = refs.TAU, np.sqrt(5)
    mod = [(kk, a_, b_) for kk, I_, a_, b_ in peaks if I_ >= 1e-12 * peaks[0][1]]
    ks_all, A_all = [], []
    for kk, a_, b_ in mod:
        kst = (a_ + b_ - b_ * tau) / (-s5)
        arg = np.pi * tau * kst
        A_ = np.exp(1j * np.pi * kst * (tau - 2)) * (tau + 2) / 5 * (np.sin(arg) / arg if arg else 1.0)
        ks_all += [kk, -kk]
        A_all += [A_, np.conj(A_)]
    ks_all, A_all = np.array(ks_all), np.array(A_all)
    sel = (ks_all >= -0.1) & (ks_all <= 2 * rho + 0.1)
    ks_all, A_all = ks_all[sel], A_all[sel]
    hx = sf.taper_values(x, x[0], T, K)
    nrm = np.sum(hx * hx, 1)
    lam = (x.size - 1) / T
    Sp = np.zeros(fg.size)
    for j in range(K):
        Jp = np.zeros(fg.size, dtype=complex)
        for i0 in range(0, ks_all.size, 64):
            kc, Ac = ks_all[i0:i0 + 64], A_all[i0:i0 + 64]
            Hm = sf.taper_transforms((fg[:, None] - kc[None, :]).ravel(), x[0], T, K)[j].reshape(fg.size, kc.size)
            Jp += Hm @ Ac
        Jp -= lam * sf.taper_transforms(fg, x[0], T, K)[j]
        Sp += np.abs(Jp) ** 2 / nrm[j]
    Sp /= K
    pmax = np.array([i for i in range(1, fg.size - 1) if Sp[i] > Sp[i - 1] and Sp[i] >= Sp[i + 1]])
    # D2-b: a local maximum is explained when a module point within W_res has a predicted relative intensity
    # I/I0 within a factor 2 of the measured relative height S/S0 (relative scales only; no absolute factor)
    S0 = sf.structure_factor(x, [peaks[0][0]], K=K)[0]
    pk_k = np.array([p[0] for p in peaks])
    pk_r = np.array([p[1] for p in peaks]) / peaks[0][1]
    loc = [i for i in range(1, fg.size - 1) if Sg[i] > Sg[i - 1] and Sg[i] >= Sg[i + 1] and Sg[i] > 10 * med]

    def explained(i):
        near = np.abs(pk_k - fg[i]) <= W
        r = Sg[i] / S0
        return bool(np.any(near & (pk_r >= r / 2) & (pk_r <= 2 * r)))
    unexplained_d2b = [float(fg[i]) for i in loc if not explained(i)]

    def explained_d3(i):
        if pmax.size == 0:
            return False
        jn = pmax[np.argmin(np.abs(fg[pmax] - fg[i]))]
        return bool(abs(fg[jn] - fg[i]) <= W and 0.8 <= Sg[i] / Sp[jn] <= 1.25)
    unexplained = [float(fg[i]) for i in loc if not explained_d3(i)]
    ratios = [float(Sg[i] / Sp[pmax[np.argmin(np.abs(fg[pmax] - fg[i]))]]) for i in loc] if pmax.size else []
    ok = ok_peaks and not unexplained
    # witness: a Sturmian chain of slope sqrt2 - 1 with the same tiles, scored against the Fibonacci prediction
    a = np.sqrt(2) - 1
    n = np.arange(x.size)
    s = np.floor((n + 1) * a) - np.floor(n * a)
    xw = np.concatenate([[0.0], np.cumsum(1 + s[:-1] * (refs.TAU - 1))])
    rhow = xw.size / (xw[-1] - xw[0])
    _, rmw, rpw, _ = _peak_test(xw, rhow, [(p[0] / rho * rhow, p[1], p[2], p[3]) for p in peaks])
    w_fail = bool(np.any(np.abs(rmw / rpw - 1) > 0.05))
    out = dict(k=k.tolist(), rel_measured=rm.tolist(), rel_predicted=rp.tolist(), rel_err=rel_err.tolist(),
               peaks_pass=ok_peaks, background_median=float(med), unexplained_peaks=unexplained[:20],
               n_local_max=len(loc), ratio_measured_over_coherent=[min(ratios or [0]), max(ratios or [0])],
               unexplained_under_D2b=unexplained_d2b[:20],
               witness=dict(rel_err=np.abs(rmw / rpw - 1).tolist(), all_fail=w_fail))
    return gate, out, ok, w_fail, None


def _coherent_S(x, fg, mod, K=K):
    """The coherent known answer (D3's construction) on grid fg from module points mod = [(k, a, b)]."""
    tau, s5 = refs.TAU, np.sqrt(5)
    T = x[-1] - x[0]
    ks_all, A_all = [], []
    for kk, a_, b_ in mod:
        kst = (a_ + b_ - b_ * tau) / (-s5)
        arg = np.pi * tau * kst
        A_ = np.exp(1j * np.pi * kst * (tau - 2)) * (tau + 2) / 5 * (np.sin(arg) / arg if arg else 1.0)
        ks_all += [kk, -kk]
        A_all += [A_, np.conj(A_)]
    ks_all, A_all = np.array(ks_all), np.array(A_all)
    sel = (ks_all >= fg.min() - 0.1) & (ks_all <= fg.max() + 0.1)
    ks_all, A_all = ks_all[sel], A_all[sel]
    hx = sf.taper_values(x, x[0], T, K)
    nrm = np.sum(hx * hx, 1)
    lam = (x.size - 1) / T
    Sp = np.zeros(fg.size)
    for j in range(K):
        Jp = np.zeros(fg.size, dtype=complex)
        for i0 in range(0, ks_all.size, 64):
            kc, Ac = ks_all[i0:i0 + 64], A_all[i0:i0 + 64]
            Hm = sf.taper_transforms((fg[:, None] - kc[None, :]).ravel(), x[0], T, K)[j].reshape(fg.size, kc.size)
            Jp += Hm @ Ac
        Jp -= lam * sf.taper_transforms(fg, x[0], T, K)[j]
        Sp += np.abs(Jp) ** 2 / nrm[j]
    return Sp / K


def fib_reference_d26(x, rho, fg, Sg, med):
    """D26 (Will 2026-10-28) reference-model rule, committed before running. Line height scale H = S(k0)/I0 at the
    strongest module point. M = every module point (refs.fibonacci_module, exact, no amax) with H I >= med (the detection
    floor: the measured background median); 2M = the set at floor med/4^j, the first j >= 1 giving >= 2|M| points.
    Converged iff the coherent prediction at every candidate maximum (S > 10 med) agrees within 2% between M and 2M."""
    top = refs.fibonacci_module(2 * rho, 3.0)
    k0, I0 = top[0][0], top[0][1]
    H = float(sf.structure_factor(x, [k0], K=K)[0] / I0)
    c = (refs.TAU / np.sqrt(5)) ** 2 / (np.pi * refs.TAU) ** 2           # I <= c / k*^2 bounds the enumeration
    def module_at(floor):
        kst = float(np.sqrt(H * c / floor)) + 1.0
        return [(k, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho + 0.1, kst) if H * I >= floor], kst
    M, kM = module_at(med)
    j, M2 = 1, None
    while True:
        M2, k2 = module_at(med / 4 ** j)
        if len(M2) >= 2 * len(M):
            break
        j += 1
    loc = [i for i in range(1, fg.size - 1) if Sg[i] > Sg[i - 1] and Sg[i] >= Sg[i + 1] and Sg[i] > 10 * med]
    SpM, Sp2 = _coherent_S(x, fg, M), _coherent_S(x, fg, M2)
    rel = [float(abs(SpM[i] - Sp2[i]) / max(Sp2[i], 1e-300)) for i in loc]
    return dict(H=H, n_M=len(M), n_2M=len(M2), floor=med, floor_2M=med / 4 ** j, kstar_M=kM,
                max_rel_change_at_candidates=max(rel) if rel else 0.0, converged=bool((max(rel) if rel else 0.0) <= 0.02)), SpM, loc


def row_fibonacci_d26():
    """D26 (post hoc): G0.Fibonacci re-graded with the D26 reference (fib_reference_d26). Same chain and witness as
    row_fibonacci; peak half on the 10 strongest module points; maxima explained as D3 (nearest coherent maximum within
    W_res, ratio in [0.8, 1.25]). Not graded (outcome NOT_CONVERGED) if the reference fails its M vs 2M check."""
    gate = "G0.Fibonacci.D26"
    rho = (refs.TAU + 2) / 5
    x = refs.fibonacci_points(10_000 * C.SIZE / rho)
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    fg = np.arange(5 / T, 2 * rho, W / 2)
    Sg = sf.structure_factor(x, fg, K=K)
    med = float(np.median(Sg))
    ref, Sp, loc = fib_reference_d26(x, rho, fg, Sg, med)
    peaks = refs.fibonacci_module(2 * rho, 50.0)
    k, rm, rp, _ = _peak_test(x, rho, peaks)
    rel_err = np.abs(rm / rp - 1)
    ok_peaks = bool(np.all(rel_err <= 0.05))
    pmax = np.array([i for i in range(1, fg.size - 1) if Sp[i] > Sp[i - 1] and Sp[i] >= Sp[i + 1]])

    def explained(i):
        if pmax.size == 0:
            return False, None
        jn = pmax[np.argmin(np.abs(fg[pmax] - fg[i]))]
        r = float(Sg[i] / Sp[jn])
        return bool(abs(fg[jn] - fg[i]) <= W and 0.8 <= r <= 1.25), r
    ex = [(float(fg[i]),) + explained(i) for i in loc]
    unexplained = [(f, r) for f, e, r in ex if not e]
    ok = ok_peaks and not unexplained and ref["converged"]
    a = np.sqrt(2) - 1
    n = np.arange(x.size)
    s = np.floor((n + 1) * a) - np.floor(n * a)
    xw = np.concatenate([[0.0], np.cumsum(1 + s[:-1] * (refs.TAU - 1))])
    rhow = xw.size / (xw[-1] - xw[0])
    _, rmw, rpw, _ = _peak_test(xw, rhow, [(p[0] / rho * rhow, p[1], p[2], p[3]) for p in peaks])
    w_fail = bool(np.any(np.abs(rmw / rpw - 1) > 0.05))
    out = dict(rule="D26 (post hoc)", reference=ref, peaks_pass=ok_peaks, rel_err=rel_err.tolist(), background_median=med,
               n_local_max=len(loc), unexplained_peaks=unexplained[:20],
               ratio_range=[min(r for _, _, r in ex if r is not None), max(r for _, _, r in ex if r is not None)] if ex else [],
               witness=dict(rel_err=np.abs(rmw / rpw - 1).tolist(), all_fail=w_fail))
    if not ref["converged"]:
        out["note"] = "NOT_CONVERGED: the reference changes by more than 2% between M and 2M; the row is not graded"
    return gate, out, ok, w_fail, None


def row_fibonacci_d29():
    """D29 (Will 2026-10-28; post hoc). Part 1 (graded): every exactly enumerated module point with predicted height
    H I >= 10 x the detection floor (the background median) is detected -- a measured local maximum of S within W_res
    whose measured/predicted (coherent, M reference) ratio is in [0.8, 1.25] -- after a pre-check that the M and 2M
    references differ by < 2% at those points (else NOT_CONVERGED). Part 2 (descriptive): D3's unexplained maxima.
    Part 3 (descriptive): the M-vs-2M change at the candidate maxima for floors med/10, med/100, med/1000."""
    gate = "G0.Fibonacci.D29"
    rho = (refs.TAU + 2) / 5
    x = refs.fibonacci_points(10_000 * C.SIZE / rho)
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    fg = np.arange(5 / T, 2 * rho, W / 2)
    Sg = sf.structure_factor(x, fg, K=K)
    med = float(np.median(Sg))
    top = refs.fibonacci_module(2 * rho, 3.0)
    H = float(sf.structure_factor(x, [top[0][0]], K=K)[0] / top[0][1])
    c = (refs.TAU / np.sqrt(5)) ** 2 / (np.pi * refs.TAU) ** 2

    def module_at(floor):
        kst = float(np.sqrt(H * c / floor)) + 1.0
        return [(k, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho + 0.1, kst) if H * I >= floor]

    def doubled(floor):
        n = len(module_at(floor))
        j = 1
        while len(module_at(floor / 4 ** j)) < 2 * n:
            j += 1
        return module_at(floor), module_at(floor / 4 ** j), floor / 4 ** j
    strong = [(k, I, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho, float(np.sqrt(H * c / (10 * med))) + 1.0)
              if H * I >= 10 * med]
    M, M2, f2 = doubled(med)
    ks = np.array([k for k, _, _, _ in strong])
    idx = np.array([int(np.argmin(np.abs(fg - k))) for k in ks])
    pM, p2 = _coherent_S(x, fg[idx], M), _coherent_S(x, fg[idx], M2)
    pre = float(np.max(np.abs(pM - p2) / np.maximum(p2, 1e-300))) if ks.size else 0.0
    pre_ok = pre < 0.02
    SpM = _coherent_S(x, fg, M)
    loc = [i for i in range(1, fg.size - 1) if Sg[i] > Sg[i - 1] and Sg[i] >= Sg[i + 1]]
    det = []
    for k, I, a, b in strong:
        cand = [i for i in loc if abs(fg[i] - k) <= W]
        best = None
        for i in cand:
            r = float(Sg[i] / SpM[i])
            if best is None or abs(np.log(r)) < abs(np.log(best[1])):
                best = (float(fg[i]), r)
        det.append(dict(k=k, a=a, b=b, height=H * I, detected=bool(best and 0.8 <= best[1] <= 1.25),
                        nearest_max=None if best is None else best[0], ratio=None if best is None else best[1]))
    part1 = bool(pre_ok and all(d["detected"] for d in det))
    # part 2 (descriptive): D3 explanation against the M reference
    big = [i for i in loc if Sg[i] > 10 * med]
    pmax = np.array([i for i in range(1, fg.size - 1) if SpM[i] > SpM[i - 1] and SpM[i] >= SpM[i + 1]])
    unexpl = []
    for i in big:
        jn = pmax[np.argmin(np.abs(fg[pmax] - fg[i]))] if pmax.size else None
        r = float(Sg[i] / SpM[jn]) if jn is not None else None
        if jn is None or abs(fg[jn] - fg[i]) > W or not (0.8 <= r <= 1.25):
            unexpl.append((float(fg[i]), r))
    # part 3 (descriptive): lowered-floor study at the candidate maxima
    fb = fg[np.array(big)] if big else fg[:0]
    study = {}
    for d in (10, 100, 1000):
        A, B, fB = doubled(med / d)
        sa, sb = _coherent_S(x, fb, A), _coherent_S(x, fb, B)
        study[f"floor/{d}"] = dict(n_M=len(A), n_2M=len(B), max_rel_change=float(np.max(np.abs(sa - sb) / np.maximum(sb, 1e-300)))
                                   if fb.size else 0.0)
    a_ = np.sqrt(2) - 1
    n = np.arange(x.size)
    s_ = np.floor((n + 1) * a_) - np.floor(n * a_)
    xw = np.concatenate([[0.0], np.cumsum(1 + s_[:-1] * (refs.TAU - 1))])
    rhow = xw.size / (xw[-1] - xw[0])
    peaks = refs.fibonacci_module(2 * rho, 50.0)
    _, rmw, rpw, _ = _peak_test(xw, rhow, [(p[0] / rho * rhow, p[1], p[2], p[3]) for p in peaks])
    w_fail = bool(np.any(np.abs(rmw / rpw - 1) > 0.05))
    out = dict(rule="D29 (post hoc)", floor=med, H=H, n_strong=len(strong), n_M=len(M), n_2M=len(M2), floor_2M=f2,
               precheck=dict(max_rel_change_at_strong=pre, passed=bool(pre_ok)), strong_points=det,
               part1_passed=part1, part2_descriptive=dict(n_candidates=len(big), unexplained=unexpl[:30],
                                                          n_unexplained=len(unexpl)),
               part3_lowered_floor_study=study, witness=dict(rel_err=np.abs(rmw / rpw - 1).tolist(), all_fail=w_fail))
    if not pre_ok:
        out["note"] = "NOT_CONVERGED: the strong subset's reference changes by >= 2% between M and 2M; part 1 not graded"
    return gate, out, part1, w_fail, None


def row_fibonacci_d30():
    """D30 (Will 2026-10-28; post hoc; final successor). Strong set: module points with H I >= 10 x floor (floor = the
    background median), clipped to the open interior of the measured grid (fg[0] + W < k < fg[-1] - W). Reference: every
    module point with H I >= floor/1000 (M) and its doubling (2M); re-confirmed < 2% at the strong points before grading
    (else NOT_CONVERGED). Tolerance [0.8, 1.25] (spec D30: it exceeds the reference uncertainty, < 2% by the
    re-confirmation, plus the sub-floor/background content under a strong peak, <= floor/(10 floor) = 10%; the chain is
    deterministic, so S has no sampling noise). Graded: every strong point has a measured interior local maximum within
    W_res with measured/predicted (M, evaluated at that maximum) in the window. Witness: the Sturmian chain."""
    gate = "G0.Fibonacci.D30"
    rho = (refs.TAU + 2) / 5
    x = refs.fibonacci_points(10_000 * C.SIZE / rho)
    T = x[-1] - x[0]
    W = farey.resolution_width(T, K)
    fg = np.arange(5 / T, 2 * rho, W / 2)
    Sg = sf.structure_factor(x, fg, K=K)
    med = float(np.median(Sg))
    top = refs.fibonacci_module(2 * rho, 3.0)
    H = float(sf.structure_factor(x, [top[0][0]], K=K)[0] / top[0][1])
    c = (refs.TAU / np.sqrt(5)) ** 2 / (np.pi * refs.TAU) ** 2

    def module_at(floor):
        kst = float(np.sqrt(H * c / floor)) + 1.0
        return [(k, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho + 0.1, kst) if H * I >= floor]
    lo, hi = fg[0] + W, fg[-1] - W
    strong = [(k, I, a, b) for k, I, a, b in refs.fibonacci_module(2 * rho, float(np.sqrt(H * c / (10 * med))) + 1.0)
              if H * I >= 10 * med and lo < k < hi]
    clipped = [(k, I) for k, I, a, b in refs.fibonacci_module(2 * rho, float(np.sqrt(H * c / (10 * med))) + 1.0)
               if H * I >= 10 * med and not (lo < k < hi)]
    fM = med / 1000
    M = module_at(fM)
    j = 1
    while len(module_at(fM / 4 ** j)) < 2 * len(M):
        j += 1
    M2 = module_at(fM / 4 ** j)
    ks = np.array([k for k, _, _, _ in strong])
    idx = np.array([int(np.argmin(np.abs(fg - k))) for k in ks])
    pM, p2 = _coherent_S(x, fg[idx], M), _coherent_S(x, fg[idx], M2)
    pre = float(np.max(np.abs(pM - p2) / np.maximum(p2, 1e-300)))
    pre_ok = pre < 0.02
    loc = np.array([i for i in range(1, fg.size - 1) if Sg[i] > Sg[i - 1] and Sg[i] >= Sg[i + 1]])
    near = sorted({int(i) for k in ks for i in loc[np.abs(fg[loc] - k) <= W]})
    Sp_near = dict(zip(near, _coherent_S(x, fg[np.array(near)], M))) if near else {}
    det = []
    for k, I, a, b in strong:
        cand = [i for i in near if abs(fg[i] - k) <= W]
        best = None
        for i in cand:
            r = float(Sg[i] / Sp_near[i])
            if best is None or abs(np.log(r)) < abs(np.log(best[1])):
                best = (float(fg[i]), r)
        det.append(dict(k=k, a=a, b=b, height=H * I, detected=bool(best and 0.8 <= best[1] <= 1.25),
                        nearest_max=None if best is None else best[0], ratio=None if best is None else best[1]))
    ok = bool(pre_ok and all(d["detected"] for d in det))
    a_ = np.sqrt(2) - 1
    n = np.arange(x.size)
    s_ = np.floor((n + 1) * a_) - np.floor(n * a_)
    xw = np.concatenate([[0.0], np.cumsum(1 + s_[:-1] * (refs.TAU - 1))])
    rhow = xw.size / (xw[-1] - xw[0])
    peaks = refs.fibonacci_module(2 * rho, 50.0)
    _, rmw, rpw, _ = _peak_test(xw, rhow, [(p[0] / rho * rhow, p[1], p[2], p[3]) for p in peaks])
    w_fail = bool(np.any(np.abs(rmw / rpw - 1) > 0.05))
    rs = [d["ratio"] for d in det if d["ratio"] is not None]
    out = dict(rule="D30 (post hoc, final successor)", floor=med, H=H, W=W, interior=[float(lo), float(hi)],
               n_strong=len(strong), clipped_out=clipped, reference=dict(floor=fM, n_M=len(M), n_2M=len(M2),
               floor_2M=fM / 4 ** j, max_rel_change_at_strong=pre, reconfirmed=bool(pre_ok)),
               tolerance=[0.8, 1.25], n_detected=sum(d["detected"] for d in det),
               ratio_range=[min(rs), max(rs)] if rs else None,
               missed=[d for d in det if not d["detected"]], witness=dict(rel_err=np.abs(rmw / rpw - 1).tolist(), all_fail=w_fail))
    if not pre_ok:
        out["note"] = "NOT_CONVERGED: the strong-set reference at floor/1000 changes by >= 2% between M and 2M"
    return gate, out, ok, w_fail, None


def circle_events(p, q, N, kappa=0.9):
    """Integer crossings of the lifted circle map at the midpoint of the p/q tongue (bisection on the rotation
    number); crossing times linearly interpolated between drive steps (brief amendment)."""
    def rotation(Om, n=20000, tr=2000):
        n = q * (n // q)                    # D2-c': exact for a locked period-q orbit only when q | n
        th = 0.0
        for _ in range(tr):
            th = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
        th0 = th
        for _ in range(n):
            th = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
        return (th - th0) / n
    target = p / q
    # D2-c: Omega = p/q need not lie inside the p/q tongue (it does not for 2/3 at kappa 0.9). Scan for an
    # inside point first, then bisect each edge from it.
    grid = np.arange(target - 0.05, target + 0.05, 2e-4)
    inside_pts = [Om for Om in grid if abs(rotation(Om, n=4000, tr=1000) - target) < 1e-6]
    if not inside_pts:
        raise RuntimeError(f"no Omega with rotation number {p}/{q} found near {target}")
    seed_in = inside_pts[len(inside_pts) // 2]
    if abs(rotation(seed_in) - target) >= 1e-7:
        raise RuntimeError("scan point not confirmed inside the tongue")

    def edge(lo, hi, below):
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            r = rotation(mid)
            inside = abs(r - target) < 1e-7
            if below:
                lo, hi = (lo, mid) if inside else (mid, hi)
            else:
                lo, hi = (mid, hi) if inside else (lo, mid)
        return lo, hi
    lo_edge = edge(seed_in - 0.2, seed_in, below=True)[1]
    hi_edge = edge(seed_in, seed_in + 0.2, below=False)[0]
    Om = 0.5 * (lo_edge + hi_edge)
    th, ev, n = 0.0, [], 0
    for _ in range(5000):
        th = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
    th -= np.floor(th)
    while len(ev) < N:
        nxt = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
        for c in range(int(np.floor(th)) + 1, int(np.floor(nxt)) + 1):
            ev.append(n + (c - th) / (nxt - th))
        th, n = nxt, n + 1
    return np.array(ev[:N]), Om, (lo_edge, hi_edge)


def _lines_test(t, lines, f_hi):
    T = t[-1] - t[0]
    W = farey.resolution_width(T, K)
    Sl = sf.structure_factor(t, lines, K=K)
    fg = np.arange(5 / T, f_hi, W / 2)
    fg = fg[np.min(np.abs(fg[:, None] - np.asarray(lines)[None, :]), axis=1) >= 3 * W]
    Sg = sf.structure_factor(t, fg, K=K)
    med = float(np.median(Sg))
    ok = bool(np.all(Sl > 100 * med) and np.all(Sg <= 1e-3 * Sl.max()))
    return ok, dict(line_S=Sl.tolist(), bg_median=med, bg_max_over_strongest=float(Sg.max() / Sl.max()))


def row_circle():
    gate, out, ok_all = "G0.circle", {}, True
    data = {}
    for p, q in ((1, 2), (2, 3), (3, 5)):
        t, Om, edges = circle_events(p, q, 10_000 * C.SIZE)
        data[(p, q)] = t
        phys_lines = [m / q for m in range(1, 2 * q + 1)]
        okp, rp = _lines_test(t, phys_lines, 2.0)
        u = unfold.local_unfold(t, sigma_u=50)
        unf_lines = [m / p for m in range(1, 2 * p + 1)]
        oku, ru = _lines_test(u.x, unf_lines, 2.0)
        out[f"{p}/{q}"] = dict(Omega=Om, tongue=edges, physical=dict(passed=okp, **rp), unfolded=dict(passed=oku, **ru),
                               mode_tags=["physical: f in drive-frequency units", "unfolded: local, sigma_u=50"])
        ok_all &= okp and oku
        print(gate, p, q, okp, oku, flush=True)
    okw, rw = _lines_test(data[(1, 2)], [m / 3 for m in range(1, 7)], 2.0)
    out["witness"] = dict(data="1/2", prediction="2/3 physical lines", passes=okw, all_fail=not okw, **rw)
    return gate, out, ok_all, not okw, None


ROWS = {"coe": row_coe, "fibonacci": row_fibonacci, "fibonacci_d26": row_fibonacci_d26, "fibonacci_d29": row_fibonacci_d29, "fibonacci_d30": row_fibonacci_d30, "circle": row_circle}


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    gate, out, ok, wfail, conv = ROWS[sys.argv[1]]()
    # D24: conv None = not computed in this script (decided by gates/convergence.py from the .x2 run); wfail None = no
    # witness exists for this row. Neither is ever written as True.
    conv_ok = True if conv is None else conv
    wf_ok = True if wfail is None else wfail
    gate = C.x2_gate(gate)
    out.update(gate=gate, passed=bool(ok), witness_fails_as_required=None if wfail is None else bool(wfail),
               convergence_agrees=None if conv is None else bool(conv),
               convergence="decided by gates/convergence.py (D24)" if conv is None else "computed in-script",
               outcome=("PASS" if ok and wf_ok and conv_ok else "VOID" if not (wf_ok and conv_ok) else "FAIL")
               + (" (no witness)" if wfail is None else ""))
    C.audit_imports()
    print(gate, out["outcome"], C.write_result(gate, out), flush=True)


if __name__ == "__main__":
    main()

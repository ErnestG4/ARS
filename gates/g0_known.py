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
    x = refs.fibonacci_points(10_000 / rho)
    peaks = refs.fibonacci_peaks(2 * rho)
    k, rm, rp, T = _peak_test(x, rho, peaks)
    rel_err = np.abs(rm / rp - 1)
    ok_peaks = bool(np.all(rel_err <= 0.05))
    # no peak > 10x background outside the predicted module
    W = farey.resolution_width(T, K)
    fg = np.arange(5 / T, 2 * rho, W / 2)
    Sg = sf.structure_factor(x, fg, K=K)
    med = np.median(Sg)
    h = sf.taper_values(x, x[0], T, K)
    scale = np.mean(h.sum(1) ** 2 / np.sum(h * h, 1))          # S at a peak ~ I * scale
    I_min = 10 * med / scale
    visible = np.array([p[0] for p in peaks if p[1] >= I_min])
    loc = [i for i in range(1, fg.size - 1) if Sg[i] > Sg[i - 1] and Sg[i] >= Sg[i + 1] and Sg[i] > 10 * med]
    unexplained = [float(fg[i]) for i in loc if visible.size == 0 or np.min(np.abs(visible - fg[i])) > W]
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
               witness=dict(rel_err=np.abs(rmw / rpw - 1).tolist(), all_fail=w_fail))
    return gate, out, ok, w_fail, True


def circle_events(p, q, N, kappa=0.9):
    """Integer crossings of the lifted circle map at the midpoint of the p/q tongue (bisection on the rotation
    number); crossing times linearly interpolated between drive steps (brief amendment)."""
    def rotation(Om, n=20000, tr=2000):
        th = 0.0
        for _ in range(tr):
            th = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
        th0 = th
        for _ in range(n):
            th = th + Om - kappa / (2 * np.pi) * np.sin(2 * np.pi * th)
        return (th - th0) / n
    target = p / q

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
    lo_edge = edge(target - 0.2, target, below=True)[1]
    hi_edge = edge(target, target + 0.2, below=False)[0]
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
        t, Om, edges = circle_events(p, q, 10_000)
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
    return gate, out, ok_all, not okw, True


ROWS = {"coe": row_coe, "fibonacci": row_fibonacci, "circle": row_circle}


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    gate, out, ok, wfail, conv = ROWS[sys.argv[1]]()
    out.update(gate=gate, passed=bool(ok), witness_fails_as_required=bool(wfail), convergence_agrees=bool(conv),
               outcome=("PASS" if ok and wfail and conv else "VOID" if not (wfail and conv) else "FAIL"))
    C.audit_imports()
    print(gate, out["outcome"], C.write_result(gate, out), flush=True)


if __name__ == "__main__":
    main()

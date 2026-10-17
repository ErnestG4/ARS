"""G0.CUE (ENGINE_V2_SPEC.md §9): untapered S(n/N) on Haar U(N) eigenphases against min(n, N)/N [SRC 1].

Blocks: 32 blocks of N/16 consecutive n over n = 1..2N. Per replicate, the block statistic is mean_n S/exact;
the block mean over replicates and its SE give Bonferroni-simultaneous 99% intervals that must lie in 1 +- 0.03.
Witness (must FAIL): i.i.d. uniform phases scored the same way, in every block with n <= N/4.
Convergence (§7): the outcome at the sealed replicate count R and at 2R must agree, or the gate is void.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from engine import refs, sf  # noqa: E402

GATE = "G0.CUE"
SIZES = {64: 4000, 256: 1000, 1024: 250}
MARGIN = 0.03
CHUNK = 50


def block_row(th, N, exact, edges, r):
    """One replicate: untapered S(n/N) on eigenphases th, as 32 block means of S/exact."""
    f = np.arange(1, 2 * N + 1) / N
    S = sf.structure_factor(N * th / (2 * np.pi), f, K=0, record=(0.0, float(N)), lam=1.0, seed=r)
    ratio = S / exact
    return [ratio[edges[b]:edges[b + 1]].mean() for b in range(len(edges) - 1)]


def block_stats(phases_fn, N, R, tag, exact_fn=refs.cue_S, gate=GATE):
    n = np.arange(1, 2 * N + 1)
    f = n / N
    exact = exact_fn(n, N)
    nb = 32
    edges = np.arange(0, 2 * N + 1, N // 16)

    def chunk(c):
        return np.array([block_row(phases_fn(r), N, exact, edges, r) for r in range(c * CHUNK, min(R, (c + 1) * CHUNK))])

    ck = C.Checkpoint(gate, tag)
    B = ck.run(int(np.ceil(R / CHUNK)), chunk)            # (R, 32)
    return B, edges


def score(B, edges, N):
    means, ses = B.mean(axis=0), B.std(axis=0, ddof=1) / np.sqrt(B.shape[0])
    ok, rows, z = C.equivalence(means, ses, np.ones_like(means), MARGIN, relative=True)
    for b, r in enumerate(rows):
        r["n_range"] = [int(edges[b]) + 1, int(edges[b + 1])]
    return ok, rows, z


def main():
    C.cap_memory(min(16, C.mem_available_gb() * 0.5))
    out = {"gate": GATE, "margin_relative": MARGIN, "sizes": {}}
    all_ok, witness_ok, conv_ok = True, True, True
    for N, R_d1 in SIZES.items():
        res = {}
        nb = 32
        edges = np.arange(0, 2 * N + 1, N // 16)
        n_ = np.arange(1, 2 * N + 1)
        ex = refs.cue_S(n_, N)

        def pilot_rep(r, N=N, ex=ex, edges=edges):
            return block_row(refs.cue(N, C.rng(GATE, N, r))[0], N, ex, edges, r)
        R, pilot = C.powered_R(pilot_rep, R_d1, MARGIN)        # D5
        res["pilot_D5"] = pilot
        print(f"N={N}: D5 pilot -> R={R} (D1 {R_d1})", flush=True)
        for label, RR in (("R", R), ("2R", 2 * R)):
            def cue_phases(r, N=N):
                th, _ = refs.cue(N, C.rng(GATE, N, r))
                return th
            B, edges = block_stats(cue_phases, N, RR, f"cue_N{N}")   # 2R reuses the first R chunks
            ok, rows, z = score(B, edges, N)
            res[label] = dict(passed=ok, z_simultaneous=z, blocks=rows, replicates=RR)
        conv = res["R"]["passed"] == res["2R"]["passed"]

        def unif_phases(r, N=N):
            return np.sort(C.rng(GATE + ".witness", N, r).uniform(0, 2 * np.pi, N))
        Bw, edges = block_stats(unif_phases, N, R, f"witness_N{N}")
        okw, roww, _ = score(Bw, edges, N)
        small = [r for r in roww if r["n_range"][1] <= N // 4]
        w_fails = all(not r["ok"] for r in small)
        res["witness"] = dict(blocks_n_le_N_over_4=small, all_fail=w_fails)
        res["convergence_agrees"] = conv
        out["sizes"][str(N)] = res
        all_ok &= res["R"]["passed"]
        witness_ok &= w_fails
        conv_ok &= conv
        print(f"N={N}: R pass={res['R']['passed']} 2R pass={res['2R']['passed']} witness fails={w_fails}", flush=True)
    out.update(passed=bool(all_ok), witness_fails_as_required=bool(witness_ok), convergence_agrees=bool(conv_ok),
               outcome=("PASS" if all_ok and witness_ok and conv_ok else
                        "VOID" if not (witness_ok and conv_ok) else "FAIL"))
    C.audit_imports()
    h = C.write_result(GATE, out)
    print(out["outcome"], h)


if __name__ == "__main__":
    main()

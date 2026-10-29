"""Per-segment template construction for A2 (Will 2026-10-29), in reread/h1/ and not in the sealed engine. It has the
same interface as gates/nmin.py seg_template(kind, counts, g).

  GOE / GUE  for each segment of c events, an independent beta-Hermite tridiagonal matrix (engine.refs.beta_hermite,
             beta 1 / 2) of size N_s = max(200, 6 c); semicircle-unfolded (engine.unfold.semicircle_unfold, its default
             central 80% by index); the c consecutive unfolded eigenvalues centred in what is kept; shifted to start at 0.
  Poisson    exactly gates/nmin.seg_template('Poisson', ...) (cumulative unit exponentials), unchanged.

Refusal rule (construction, measured before any use): semicircle_unfold refuses a matrix with an eigenvalue beyond
1.05 x the stated radius. At N_s = 200-210 that happens for about 0.35% of GOE matrices (0% of GUE; 2,000 draws each).
Over 600 segments that would refuse most GOE replicates. A refused matrix is therefore REDRAWN from the same generator
stream, and the redraw is counted in `rec` when a dict is passed. That conditions on lambda_max <= 1.05 R, which leaves
the bulk statistic essentially unchanged; the equivalence check (a2_equivalence.py) is what decides whether it does.
"""
import numpy as np

from engine import refs, unfold
from engine.sf import EngineRefusal
import nmin  # noqa: E402  (gates/nmin.py; the reread.h1 package puts gates/ on the path)

N_S_MIN = 200
N_S_FACTOR = 6
MAX_REDRAWS = 100


def matrix_size(c):
    return max(N_S_MIN, N_S_FACTOR * int(c))


def _unfolded(beta, n, g, rec, bulk=0.8):
    for _ in range(MAX_REDRAWS):
        ev, R = refs.beta_hermite(n, beta, g)
        try:
            return unfold.semicircle_unfold(np.sort(ev), R, bulk=bulk).x
        except EngineRefusal:
            if rec is not None:
                rec["redraws"] = rec.get("redraws", 0) + 1
    raise EngineRefusal(f"{MAX_REDRAWS} consecutive semicircle refusals at N_s = {n}")


def seg_template_perseg(kind, counts, g, rec=None):
    if kind == "Poisson":
        return nmin.seg_template("Poisson", counts, g)
    beta = {"GOE": 1, "GUE": 2}[kind]
    out = []
    for c in counts:
        c = int(c)
        x = _unfolded(beta, matrix_size(c), g, rec)
        if x.size < c:
            raise EngineRefusal(f"N_s = {matrix_size(c)} keeps {x.size} < {c} levels")
        i0 = (x.size - c) // 2
        seg = x[i0:i0 + c]
        out.append(seg - seg[0])
    return out


def seg_template_edge_witness(kind, counts, g, rec=None):
    """DELIBERATELY WRONG (the equivalence check's witness): each segment is the first c unfolded eigenvalues of an
    N_s = c + 2 matrix, i.e. the spectral EDGE of a small matrix (bulk = 1.0, so the edge is kept). It must fail."""
    if kind == "Poisson":
        return nmin.seg_template("Poisson", counts, g)
    # 2026-10-29 harness fix (committed note): the first version semicircle-unfolded the c + 2 matrix, which clips the
    # edge eigenvalues beyond the radius onto the CDF's end value, so it produced tied events and the engine (correctly)
    # refused them; the full check crashed in its first witness chunk. Now the same edge levels (the first c of a
    # c + 2 matrix) are rescaled to unit mean spacing instead of unfolded: tridiagonal eigenvalues are distinct almost
    # surely, so no ties, and the construction stays deliberately wrong (the edge's density is far from uniform).
    from engine import refs
    beta = {"GOE": 1, "GUE": 2}[kind]
    out = []
    for c in counts:
        c = int(c)
        ev, _ = refs.beta_hermite(c + 2, beta, g)
        seg = np.sort(ev)[:c]
        seg = seg - seg[0]
        out.append(seg / np.mean(np.diff(seg)))
    return out

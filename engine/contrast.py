"""Arithmetic contrast readout (ENGINE_V2_SPEC.md §4.3-4.4).

C(f) = ln S(f) - median_c ln S(f_c) over resolution-separated controls; C_h(a/q) = mean over the harmonics n*a/q
in the band of C(n*a/q), each with its own controls. Every harmonic n*a/q reduces to a denominator <= q <= Q_max,
so it is itself a Farey point of the read set and its controls (>= W_res from every Farey point) automatically
avoid all harmonic images. A fraction is testable only with >= M_MIN controls at every harmonic; untestable
fractions are counted. The readout is the max of C_h over the testable set; c* is calibrated elsewhere (G2).
"""
import numpy as np

from . import farey, rigidity, sf

M_MIN = 8


SELF_ESTIMATED = ("local_gaussian_index", "psth_loo")


def contrast_profile(x, mode, K=5, f_max=None, f_min=0.0, f_base=None, unfolding=None, seed=0, rate=None,
                     protocol_lines=None):
    """Locking readout (ENGINE_V2_SPEC D14). Frequencies are (a/q) * f_base.

    mode="physical": x are physical times; f_base is a DECLARED physical base frequency (no default) and f_max is
      in the same unit. The rate is the constant external rate (DC subtraction in sf) unless `rate` =
      (grid times, expected rate) is given, in which case the Jarvis-Mitra subtraction of that external rate is
      used (sf.structure_factor_rate).
    mode="unfolded": x are raw times or the output of a declared DETERMINISTIC unfold (`unfolding` tag);
      self-estimated unfolds are refused, and the train must pass the rigidity criterion; it is then read on
      its best linear map (f_base = 1, frequencies in cycles per mean spacing).
    """
    x = np.asarray(x, dtype=np.float64)
    if mode == "physical":
        if f_base is None or f_max is None:
            raise sf.EngineRefusal("physical-mode Farey/contrast needs a declared f_base and f_max; with no base, "
                                   "read S(f) on a dense physical grid instead (no Farey axis)")
        rig = None
        if rate is not None and not callable(rate) and len(rate) != 2:
            raise ValueError("rate = (grid times, expected rate), or a closed-form integral (sf.structure_factor_rate_fn)")
    elif mode == "unfolded":
        if rate is not None:
            raise sf.EngineRefusal("an external rate applies to physical mode only")
        if unfolding is not None and unfolding.method in SELF_ESTIMATED:
            raise sf.EngineRefusal(f"unfolded-mode contrast refuses a self-estimated unfold ({unfolding.method})")
        f_max = 1.0 if f_max is None else f_max
        rig = rigidity.rigidity(x, f_max, K)
        if not rig["passes"]:
            raise sf.EngineRefusal(f"rigidity criterion failed: D={rig['D']:.1f}, smear {rig['smear_over_allowed']:.1f}"
                                   " x the allowed fraction of the resolution width")
        x = (x - x[0]) * rig["rho"]                       # the best linear map: unit mean spacing
        f_base = 1.0
    else:
        raise ValueError(mode)
    T = float(x[-1] - x[0])
    W = farey.resolution_width(T, K)
    lo = max(f_min, 5.0 / T)
    Q = farey.q_max(T * f_base, K)                        # Farey points f_base/Q^2 apart vs W = (K+1)/T
    pts = farey.farey(Q, lo / f_base, f_max / f_base)
    lines = None if protocol_lines is None else np.asarray(protocol_lines, float)
    ctrl_cache, plan, untestable, excluded_by_lines = {}, [], 0, 0
    unreadable = []                                        # D18: published with every read, never read as null
    for fr in pts:
        nh = farey.n_harmonics(fr, f_max / f_base)
        harm = []
        for n in range(1, nh + 1):
            h = fr * n
            if lines is not None and lines.size and np.min(np.abs(lines - float(h) * f_base)) <= W:
                continue                                   # D17: protocol lines are calibrated out
            if h not in ctrl_cache:
                ctrl_cache[h] = farey.controls(h, pts, W / f_base, lo / f_base, f_max / f_base, 1) * f_base
            if ctrl_cache[h].size < M_MIN:
                harm = None
                break
            harm.append(h)
        if harm is not None and not harm and lines is not None and nh >= 1:
            excluded_by_lines += 1
            unreadable.append((f"{fr.numerator}/{fr.denominator}", "all harmonics on protocol lines"))
            continue
        if not harm:
            untestable += 1
            unreadable.append((f"{fr.numerator}/{fr.denominator}", "fewer than M_MIN controls"))
            continue
        plan.append((fr, harm))
    out = dict(mode=mode, f_base=f_base, rigidity=rig, T=T, W=W, Q_max=Q, n_points=len(pts), n_testable=len(plan),
               untestable=untestable, excluded_by_protocol_lines=excluded_by_lines,
               testable=[f"{fr.numerator}/{fr.denominator}" for fr, _ in plan], unreadable=unreadable, rows=[],
               max_Ch=None, argmax=None, argmax_all_harmonics_positive=None)
    if not plan:
        return out
    need = sorted({h for _, hs in plan for h in hs})
    # de-duplicate in unit-free Farey units (f / f_base): rounding physical frequencies is unit-dependent (G1, D14)
    freqs_u = np.concatenate([[float(h) for h in need]] + [ctrl_cache[h] / f_base for h in need])
    uf_u, inv = np.unique(np.round(freqs_u, 12), return_inverse=True)
    if rate is None:
        S = sf.structure_factor(x, uf_u * f_base, K=K, seed=seed)
    elif callable(rate):
        S = sf.structure_factor_rate_fn(x, uf_u * f_base, rate, K=K, seed=seed)
    else:
        S = sf.structure_factor_rate(x, uf_u * f_base, rate[0], rate[1], K=K, seed=seed)
    Sf = S[inv]
    pos, logC = 0, {}
    S_at = {}
    for i, h in enumerate(need):
        S_at[h] = Sf[i]
    pos = len(need)
    for h in need:
        m = ctrl_cache[h].size
        logC[h] = float(np.median(np.log(Sf[pos:pos + m])))
        pos += m
    for fr, hs in plan:
        cs = [float(np.log(S_at[h]) - logC[h]) for h in hs]
        out["rows"].append(dict(frac=f"{fr.numerator}/{fr.denominator}", C=cs, C_h=float(np.mean(cs)),
                                all_harmonics_positive=bool(all(c > 0 for c in cs))))
    best = max(out["rows"], key=lambda r: r["C_h"])
    out.update(max_Ch=best["C_h"], argmax=best["frac"], argmax_all_harmonics_positive=best["all_harmonics_positive"])
    return out


# Will 2026-10-21 (spec D20 note): family detection is validated (G4.family); naming the fundamental is not (it equals
# the planted f0 in 40-100% of strong locks). No result may name a specific fundamental until a post-seal diagnostic
# validates it.
FUNDAMENTAL_STATUS = "UNVALIDATED: report the family, not a named fundamental"


def lock_readout(cp, threshold):
    """D18: harmonic families above threshold. A fraction is above threshold when C_h > threshold and all its
    harmonics are positive. Families: repeatedly take the lowest-frequency remaining above-threshold fraction as the
    fundamental; its family is every remaining above-threshold fraction that is an integer multiple of it. The read
    publishes the testable set and the unreadable fractions with their reasons; an unreadable fraction is never a
    null (Will 2026-10-20)."""
    from fractions import Fraction
    above = sorted((Fraction(r["frac"]) for r in cp["rows"] if r["C_h"] > threshold and r["all_harmonics_positive"]))
    fams, left = [], list(above)
    while left:
        f0 = left[0]
        mem = [x for x in left if (x / f0).denominator == 1]
        fams.append(dict(fundamental=f"{f0.numerator}/{f0.denominator}",
                         members=[f"{x.numerator}/{x.denominator}" for x in mem]))
        left = [x for x in left if x not in mem]
    return dict(threshold=threshold, locked=bool(fams), families=fams, testable=cp.get("testable", []),
                unreadable=cp.get("unreadable", []), fundamental_status=FUNDAMENTAL_STATUS)

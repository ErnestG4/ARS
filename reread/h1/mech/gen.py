"""Synthetic generators for the mechanistic report (reread/H1_MECH_RULE.md §1-§3). Every generator takes a numpy
Generator built from the rule's seed words (jobs.seed_words) and nothing else random. Sealed code is imported, never
copied: gates/nmin.seg_template (the Poisson null), gates/negatives (gamma renewal, Poisson, plant, dedup).

Unfolded (F1, F2): segments in mean-spacing units, one per qualifying presentation, on a structure's segment counts.
  poisson_segments    the null: nmin.seg_template('Poisson', counts, g) (A2's construction, unchanged)
  cluster_segments    F1 power: each Poisson event gains, w.p. eps, 2 children at independent Exp(mean 0.05) offsets;
                      the segment is thinned uniformly back to its count
  sinusoid_segments   F2 power: rate 1 + d cos(2π f_p x) by thinning a rate-(1 + d) Poisson on [0, c); counts restored
                      by uniform thinning (BUILD_NOTES I6)
  renewal_segments    confound R: gamma renewal of shape k, dead time 0.1, per segment on the counts
Physical (F4; and U / G for F1/F2 through the real data path): whole drifting-grating-epoch trains on the session's
actual table (tables.Table.sc times).
  table_train         piecewise inhomogeneous Poisson: in a non-blank presentation r_c (1 + m cos 2π TF (t − start)),
                      in a blank presentation the blank rate, outside presentations the between-presentation rate;
                      an optional per-presentation gain multiplies the presentation's rate (confound G)
  sched_train         F4's schedule-locked family = table_train at m = 0.5 (rule §1 F4)
  span_poisson / span_gamma   D22's stationary families at the group span and the medoid's mean rate over it
"""
import numpy as np

from reread.h1.mech import config as CF
import negatives as Ng  # noqa: E402
import nmin  # noqa: E402


# ------------------------------------------------------------------------------------------------ unfolded
def poisson_segments(counts, g):
    return nmin.seg_template("Poisson", counts, g)


def thin_to(x, c, g):
    """Uniform thinning of a sorted array to exactly c points (c <= x.size)."""
    x = np.asarray(x, float)
    if x.size < c:
        raise ValueError(f"cannot thin {x.size} points up to {c}")
    if x.size == c:
        return x
    return x[np.sort(g.choice(x.size, int(c), replace=False))]


def cluster_segment(c, g, eps, n_children=CF.F1_CHILDREN, child_mean=CF.F1_CHILD_MEAN):
    x = np.cumsum(g.exponential(1.0, int(c)))
    par = g.uniform(size=x.size) < eps
    kids = np.repeat(x[par], n_children) + g.exponential(child_mean, int(par.sum()) * n_children)
    return thin_to(np.sort(np.concatenate([x, kids])), c, g)


def cluster_segments(counts, g, eps):
    return [cluster_segment(c, g, eps) for c in counts]


def sinusoid_segment(c, g, d, f_p):
    """c points of the inhomogeneous Poisson process with intensity 1 + d cos(2π f_p x) on [0, c): batches of a
    rate-(1 + d) homogeneous Poisson on [0, c), each thinned by (1 + d cos)/(1 + d), are superposed until at least c
    points are kept; uniform thinning then restores the count c exactly."""
    L = float(c)
    kept, n = [], 0
    while n < c:
        m = g.poisson((1.0 + d) * L)
        u = g.uniform(0.0, L, m)
        k = g.uniform(size=m) * (1.0 + d) < 1.0 + d * np.cos(2 * np.pi * f_p * u)
        kept.append(u[k])
        n += int(k.sum())
    return thin_to(np.sort(np.concatenate(kept)), c, g)


def sinusoid_segments(counts, g, d, f_p):
    return [sinusoid_segment(c, g, d, f_p) for c in counts]


def renewal_segments(counts, g, shape, dead=CF.DEAD_TIME):
    return [Ng.gamma_renewal(int(c), g, shape, d=dead) for c in counts]


# ------------------------------------------------------------------------------------------------ physical
def gains(n, g, cv=CF.G_CV):
    """Per-presentation gain ~ Gamma(shape 1/cv², scale cv²): mean 1, CV cv."""
    return g.gamma(1.0 / cv ** 2, cv ** 2, n)


def table_train(tab, cond_rates, blank_rate, between_rate, m, g, gain=None):
    """One whole-epoch train on the table [t0, t1]. cond_rates: {condition label: Hz} for the (orientation, TF)
    conditions; blank_rate / between_rate in Hz; m the within-presentation TF modulation depth (0 = none); gain: a
    per-presentation multiplier array or None. Presentations are drawn in table order, then the gaps."""
    sc = tab.sc
    pieces = []
    for i, (s, e, lab, tf) in enumerate(zip(sc["start"], sc["stop"], tab.labels, sc["tf"])):
        r = float(blank_rate if lab == "blank" else cond_rates[lab])
        if gain is not None:
            r *= float(gain[i])
        dur = float(e - s)
        if lab == "blank" or m == 0:
            k = g.poisson(r * dur)
            pieces.append(s + g.uniform(0.0, dur, k))
        else:
            k = g.poisson(r * (1.0 + m) * dur)
            u = g.uniform(0.0, dur, k)
            keep = g.uniform(size=k) * (1.0 + m) < 1.0 + m * np.cos(2 * np.pi * tf * u)
            pieces.append(s + u[keep])
    for a, b in tab.gaps:
        k = g.poisson(between_rate * (b - a))
        pieces.append(a + g.uniform(0.0, b - a, k))
    return Ng.dedup(np.concatenate(pieces))


def table_train_m4(tab, cond_rates, blank_rate, gap_rates, m, g, gain=None, gm=None, movie_profile=None):
    """Correction M4's generator: table_train's presentations, drawn identically and in the same order, then the gap
    segments of the session's M4 gap model (gaps.py) in time order, each at its own rate gap_rates[rate_key]
    (one per DG block's inter-presentation gaps, per const piece, per movie block). movie_profile (the M4 witness only):
    {movie: (w, dt, depth)} makes a movie repeat's rate r (1 + depth w((t - repeat start) / dt)), w on a grid of step
    dt with max |w| = 1, by thinning from r (1 + depth). Production nulls carry no movie profile: the read's
    leave-one-repeat-out PSTH is what the witness tests against movie-locked structure."""
    from reread.h1.mech import gaps as GP
    gm = gm or GP.gap_model(tab.session_id, tab.first_n)
    sc = tab.sc
    pieces = []
    for i, (s, e, lab, tf) in enumerate(zip(sc["start"], sc["stop"], tab.labels, sc["tf"])):
        r = float(blank_rate if lab == "blank" else cond_rates[lab])
        if gain is not None:
            r *= float(gain[i])
        dur = float(e - s)
        if lab == "blank" or m == 0:
            k = g.poisson(r * dur)
            pieces.append(s + g.uniform(0.0, dur, k))
        else:
            k = g.poisson(r * (1.0 + m) * dur)
            u = g.uniform(0.0, dur, k)
            keep = g.uniform(size=k) * (1.0 + m) < 1.0 + m * np.cos(2 * np.pi * tf * u)
            pieces.append(s + u[keep])
    for j, seg in enumerate(gm.segments):
        a, b = seg["a"], seg["b"]
        r = float(gap_rates[GP.rate_key(seg, j)])
        prof = (movie_profile or {}).get(seg.get("movie")) if seg["kind"] == "movie" else None
        if prof is None:
            k = g.poisson(r * (b - a))
            pieces.append(a + g.uniform(0.0, b - a, k))
        else:
            w, dt, depth = prof
            k = g.poisson(r * (1.0 + depth) * (b - a))
            u = g.uniform(a, b, k)
            wi = w[np.clip(((u - seg["rel0"]) / dt).astype(int), 0, w.size - 1)]
            keep = g.uniform(size=k) * (1.0 + depth) < 1.0 + depth * wi
            pieces.append(u[keep])
    return Ng.dedup(np.concatenate(pieces))


def table_rate_integral(tab, cond_rates, blank_rate, between_rate, m):
    """Expected count per presentation and per gap of table_train (the known answer):
    ∫ r (1 + m cos 2π TF u) du over [0, dur) = r (dur + m sin(2π TF dur) / (2π TF))."""
    sc = tab.sc
    pres = []
    for s, e, lab, tf in zip(sc["start"], sc["stop"], tab.labels, sc["tf"]):
        dur = float(e - s)
        if lab == "blank":
            pres.append(blank_rate * dur)
        else:
            r = cond_rates[lab]
            pres.append(r * (dur + (m * np.sin(2 * np.pi * tf * dur) / (2 * np.pi * tf) if m else 0.0)))
    return np.array(pres), np.array([between_rate * (b - a) for a, b in tab.gaps])


def sched_train(tab, rates, g):
    """F4's schedule-locked family on a unit's rates. Since Correction M4 the gaps follow the unit's M4 gap rates
    (rates["gap_rates"], counts only); a rates dict without them is refused (no F4 job may fall back silently)."""
    if "gap_rates" not in rates:
        raise ValueError("F4 rates without gap_rates: Correction M4 requires the per-segment gap rates")
    return table_train_m4(tab, rates["cond_rates"], rates["blank_rate"], rates["gap_rates"], CF.SCHED_DEPTH, g)


def uniform_gap_rates(tab, r):
    """Every M4 rate unit of the table's gap model at r Hz (tests and synthetic inputs)."""
    from reread.h1.mech import gaps as GP
    gm = GP.gap_model(tab.session_id, tab.first_n)
    return {GP.rate_key(s, k): float(r) for k, s in enumerate(gm.segments)}


def f4_table_train(tab, rates, m, g, gain=None):
    """F4's U and G confound trains under M4 (as table_train, gaps at the unit's M4 gap rates)."""
    if "gap_rates" not in rates:
        raise ValueError("F4 rates without gap_rates: Correction M4 requires the per-segment gap rates")
    return table_train_m4(tab, rates["cond_rates"], rates["blank_rate"], rates["gap_rates"], m, g, gain)


def span_poisson(tab, rate, g):
    """D22's Poisson family: n = round(rate × span) events at `rate` from t0 (gates/g2_lock_d22.task)."""
    n = int(round(rate * tab.span))
    return Ng.poisson(n, g, rate=rate, t0=tab.sc["t0"])


def span_gamma(tab, rate, g, shape, dead=CF.DEAD_TIME):
    n = int(round(rate * tab.span))
    return Ng.gamma_renewal(n, g, shape, d=dead, rate=rate, t0=tab.sc["t0"])


def plant_lock(t, tab, g, frac, eps, kappa=CF.F4_KAPPA):
    """G4.family's planting (gates/negatives.plant) at f0 = (a/q) f_base, as gates/g4_sched_d22.task plants it."""
    a, q = frac
    return Ng.plant(t, g, eps, a / q * tab.sc["f_base"], kappa)

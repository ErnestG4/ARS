"""H1 statistic and decision (reread/H1_RULE.md, "Statistic and decision (per arm)").

  partial_spearman  the legacy _partial_spearman (phase24/run_h1.py = phase22b/pass_a_recording_blocked.py), line for
                    line: rho(x, y | z) from three Spearman coefficients, nan below n = 10, the t(n - 3) p-value.
  meta_analyse      the legacy Fisher-z meta-analysis (pass_a_recording_blocked.meta_analyse): w = n - 3, rho clipped
                    to +-0.999999 before arctanh, sessions with nan rho or n < 20 dropped; fixed and DL random effect.
  per_session       run_per_session_h1's per-session row: dropna on (statistic, OSI, mean rate), skip if < 20 units.
  bootstrap         units resampled with replacement within each session (B, seed), the legacy partial and the legacy
                    fixed-effect pooling applied to every replicate; percentile 95% CI.
  decide            H1 holds iff meta-fixed rho > 0, CI excludes 0 (lower bound > 0), and >= 9 sessions agree in sign.
  attribution       the first arm in A0 -> A0b -> A1 -> A2 where H1 stops holding.
"""
import zlib

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr, t as student_t

from reread.h1 import config as CF


# --------------------------------------------------------------------------------- legacy definitions (replicas)
def partial_spearman(x, y, z):
    df = pd.DataFrame({'x': x, 'y': y, 'z': z}).dropna()
    n = len(df)
    if n < 10:
        return (float('nan'), float('nan'), n)
    rxy, _ = spearmanr(df['x'], df['y'])
    rxz, _ = spearmanr(df['x'], df['z'])
    ryz, _ = spearmanr(df['y'], df['z'])
    denom = np.sqrt(max((1 - rxz**2) * (1 - ryz**2), 1e-15))
    if denom <= 0:
        return (float('nan'), float('nan'), n)
    rho = (rxy - rxz * ryz) / denom
    if n <= 4:
        return (float(rho), float('nan'), n)
    t_stat = rho * np.sqrt((n - 3) / max(1 - rho**2, 1e-15))
    p = 2 * (1 - student_t.cdf(abs(t_stat), df=n - 3))
    return (float(rho), float(p), n)


def fisher_z(rho):
    return float(np.arctanh(np.clip(rho, -0.999999, 0.999999)))


def inv_fisher_z(z):
    return float(np.tanh(z))


def meta_analyse(rhos, ns, n_min=CF.META_N_MIN):
    rhos = np.asarray(rhos, dtype=np.float64)
    ns = np.asarray(ns, dtype=np.float64)
    keep = (~np.isnan(rhos)) & (ns >= n_min)
    if not keep.any():
        return dict(n_studies=0, fixed_rho=np.nan, fixed_z=np.nan,
                    random_rho=np.nan, random_z=np.nan,
                    Q=np.nan, I2=np.nan, tau2=np.nan)
    rhos = rhos[keep]
    ns = ns[keep]
    zs = np.array([fisher_z(r) for r in rhos])
    w = ns - 3
    z_pool = float(np.sum(w * zs) / np.sum(w))
    Q = float(np.sum(w * (zs - z_pool) ** 2))
    k = len(rhos)
    if k <= 1:
        tau2 = 0.0
    else:
        denom = np.sum(w) - np.sum(w ** 2) / np.sum(w)
        tau2 = max(0.0, (Q - (k - 1)) / max(denom, 1e-12))
    w_re = 1.0 / (1.0 / w + tau2)
    z_pool_re = float(np.sum(w_re * zs) / np.sum(w_re))
    I2 = float(max(0.0, (Q - (k - 1)) / max(Q, 1e-12)) * 100.0) if k > 1 else 0.0
    return dict(
        n_studies=int(k),
        fixed_rho=inv_fisher_z(z_pool), fixed_z=z_pool,
        random_rho=inv_fisher_z(z_pool_re), random_z=z_pool_re,
        Q=Q, I2=I2, tau2=tau2,
    )


# ---------------------------------------------------------------------------------------------- per session
def per_session(df, stat, descriptor=CF.DESCRIPTOR, control=CF.CONTROL, sessions=CF.SESSIONS,
                crossval_n_min=CF.CROSSVAL_N_MIN):
    """One row per session as run_per_session_h1 writes it (sessions with < crossval_n_min complete units get no
    row: rho nan, present=False)."""
    rows = []
    for sid in sessions:
        sub = df[df["session_id"] == sid].dropna(subset=[descriptor, stat, control])
        if len(sub) < crossval_n_min:
            rows.append(dict(session_id=int(sid), n_units=int(len(sub)), present=False, spearman_partial=np.nan,
                             p_partial=np.nan))
            continue
        r, p, n = partial_spearman(sub[stat], sub[descriptor], sub[control])
        rows.append(dict(session_id=int(sid), n_units=int(n), present=True, spearman_partial=r, p_partial=p))
    return rows


def meta_fixed(rows, n_min=CF.META_N_MIN):
    pres = [r for r in rows if r["present"]]
    return meta_analyse([r["spearman_partial"] for r in pres], [r["n_units"] for r in pres], n_min=n_min)


# ------------------------------------------------------------------------------------------------- bootstrap
def _rowcorr(a, b):
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))


def partial_rows(X, Y, Z):
    """Vectorised legacy partial over rows (each row one resample of n units): Spearman = Pearson on average ranks,
    then the same formula, clamp and n < 10 rule."""
    n = X.shape[1]
    if n < 10:
        return np.full(X.shape[0], np.nan)
    rx, ry, rz = (rankdata(A, method="average", axis=1) for A in (X, Y, Z))
    rxy, rxz, ryz = _rowcorr(rx, ry), _rowcorr(rx, rz), _rowcorr(ry, rz)
    denom = np.sqrt(np.maximum((1 - rxz ** 2) * (1 - ryz ** 2), 1e-15))
    return (rxy - rxz * ryz) / denom


def boot_rng(session_id):
    return np.random.default_rng([CF.SEED, zlib.crc32(b"H1.boot"), int(session_id)])


def bootstrap(df, stat, descriptor=CF.DESCRIPTOR, control=CF.CONTROL, sessions=CF.SESSIONS, B=CF.B, chunk=1000,
              crossval_n_min=CF.CROSSVAL_N_MIN, meta_n_min=CF.META_N_MIN):
    """Resample units within each session (the session's complete units; same draws for any arm with the same n in
    that session); per replicate, the legacy per-session partial and the legacy fixed-effect pool (nan sessions and
    n < 20 dropped per replicate, as meta_analyse does). Returns dict with the CI and the replicate counts."""
    num = np.zeros(B)
    den = np.zeros(B)
    used = []
    for sid in sessions:
        sub = df[df["session_id"] == sid].dropna(subset=[descriptor, stat, control])
        n = len(sub)
        if n < crossval_n_min or n < meta_n_min:
            continue
        used.append(int(sid))
        x, y, z = (sub[c].to_numpy(np.float64) for c in (stat, descriptor, control))
        g = boot_rng(sid)
        idx = g.integers(0, n, size=(B, n))
        rho = np.concatenate([partial_rows(x[idx[i:i + chunk]], y[idx[i:i + chunk]], z[idx[i:i + chunk]])
                              for i in range(0, B, chunk)])
        ok = np.isfinite(rho)
        zz = np.arctanh(np.clip(np.where(ok, rho, 0.0), -0.999999, 0.999999))
        num += np.where(ok, (n - 3) * zz, 0.0)
        den += np.where(ok, n - 3, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        pooled = np.tanh(num / den)
    fin = np.isfinite(pooled)
    lo, hi = (np.percentile(pooled[fin], CF.CI) if fin.any() else (np.nan, np.nan))
    return dict(B=int(B), seed=CF.SEED, sessions=used, n_nan=int((~fin).sum()), ci=[float(lo), float(hi)],
                median=float(np.median(pooled[fin])) if fin.any() else float("nan"))


# -------------------------------------------------------------------------------------------------- decision
def decide(meta, boot, rows, session_set=None, agree_min=CF.SIGN_AGREE_MIN):
    """session_set: the sessions over which sign agreement is counted (all 12; A2: those readable in A2)."""
    session_set = [r["session_id"] for r in rows] if session_set is None else list(session_set)
    rr = {r["session_id"]: r["spearman_partial"] for r in rows}
    agree = [s for s in session_set if np.isfinite(rr.get(s, np.nan)) and rr[s] > 0]
    rho = meta["fixed_rho"]
    sign_ok = bool(np.isfinite(rho) and rho > 0)
    ci_ok = bool(np.isfinite(boot["ci"][0]) and boot["ci"][0] > 0)
    agree_ok = len(agree) >= agree_min
    return dict(holds=bool(sign_ok and ci_ok and agree_ok), sign_positive=sign_ok, ci_excludes_0=ci_ok,
                n_agree=len(agree), n_sessions_counted=len(session_set), agree_min=agree_min, agree_ok=agree_ok)


def attribution(holds_by_arm, arms=CF.ARMS, a1r_holds=None):
    """The first arm in A0 -> A0b -> A1 -> A2 where H1 stops holding. Amendment 1: if the literal A0b -> A1 step
    blames unfolding and the renormalised A0b -> A1r step (diagnostic) does not, the cause reads
    'unfolding: scale normalisation'."""
    for a in arms:
        if a not in holds_by_arm:
            return dict(first_failing_arm=None, cause=None, note=f"arm {a} not read")
        if not holds_by_arm[a]:
            cause = {"A0": "reproduction", "A0b": "data handling", "A1": "unfolding", "A2": "engine"}[a]
            if a == "A1" and a1r_holds:
                cause = "unfolding: scale normalisation"
            return dict(first_failing_arm=a, cause=cause, a1r_holds=a1r_holds)
    return dict(first_failing_arm=None, cause=None, note="H1 holds in every arm read")


def read_arm(df, stat, session_set=None, agree_set=None, B=CF.B, unit_min=CF.CROSSVAL_N_MIN):
    """The full per-arm read: per-session rows, meta (fixed + random), bootstrap CI, decision. unit_min is the units
    per session for a session to enter (legacy 20, governing; 5 for Amendment 1's descriptive sensitivity arm, where
    it replaces both the crossval and the meta-analysis minimum; the partial's nan below 10 units stays)."""
    sessions = CF.SESSIONS if session_set is None else tuple(session_set)
    rows = per_session(df, stat, sessions=sessions, crossval_n_min=unit_min)
    meta = meta_fixed(rows, n_min=min(unit_min, CF.META_N_MIN))
    boot = bootstrap(df, stat, sessions=sessions, B=B, crossval_n_min=unit_min, meta_n_min=min(unit_min, CF.META_N_MIN))
    dec = decide(meta, boot, rows, session_set=agree_set if agree_set is not None else sessions)
    return dict(statistic=stat, unit_min=int(unit_min), per_session=rows, meta=meta, bootstrap=boot, decision=dec)


# ------------------------------------------------------------------------------------------------- secondary
def partial_spearman_multi(x, y, Z):
    """Spearman partial correlation of x and y given the columns of Z: -P_xy / sqrt(P_xx P_yy), P the inverse of the
    Spearman correlation matrix (equals the legacy first-order formula for one control)."""
    M = np.column_stack([np.asarray(x, float), np.asarray(y, float), np.asarray(Z, float).reshape(len(x), -1)])
    M = M[np.all(np.isfinite(M), axis=1)]
    n = M.shape[0]
    if n < CF.PARTIAL_N_MIN:
        return float("nan"), n
    R = np.corrcoef(rankdata(M, axis=0), rowvar=False)
    P = np.linalg.inv(R)
    return float(-P[0, 1] / np.sqrt(P[0, 0] * P[1, 1])), n


def secondary(df, stat, sessions=CF.SESSIONS):
    """Reported, not deciding: per session and meta-fixed, the partial rho(stat, OSI | c) for c = mean rate, CV2,
    across-condition rate variance, and the joint partial on all three."""
    out = {}
    for c in (CF.CONTROL,) + CF.SECONDARY_CONTROLS:
        if c not in df.columns:
            continue
        rows = per_session(df, stat, control=c, sessions=sessions)
        out[f"| {c}"] = dict(per_session=rows, meta=meta_fixed(rows))
    cols = [CF.CONTROL] + [c for c in CF.SECONDARY_CONTROLS if c in df.columns]
    rows = []
    for sid in sessions:
        sub = df[df["session_id"] == sid].dropna(subset=[stat, CF.DESCRIPTOR] + cols)
        r, n = partial_spearman_multi(sub[stat], sub[CF.DESCRIPTOR], sub[cols]) if len(sub) else (float("nan"), 0)
        rows.append(dict(session_id=int(sid), n_units=int(n), present=n >= CF.CROSSVAL_N_MIN, spearman_partial=r))
    out["| " + " + ".join(cols)] = dict(per_session=rows, meta=meta_fixed(rows))
    return out


# ------------------------------------------------------------------------------------------------ mechanistic
def mechanistic(units, records, readable_only=True):
    """Segment-averaged binned S (D16 bins; under a shared calibration the descriptive spectrum to each unit's own floor,
    Amendment 4) per OSI tercile, terciles assigned within session, then averaged over
    units (equal weight). Also the K(tau) view (tau = f at unit density) and descriptive features: broad low-f excess
    (mean S over bins below 0.2 minus 1) and peaks (bins with S above 1.5x the tercile median and above both
    neighbours). Display only."""
    by = {(r["session_id"], r["unit_id"]): r["A2"] for r in records}
    acc = {0: {}, 1: {}, 2: {}}
    for sid, g in units.groupby("session_id"):
        g = g.dropna(subset=[CF.DESCRIPTOR])
        if len(g) < 3:
            continue
        ter = pd.qcut(g[CF.DESCRIPTOR].rank(method="first"), 3, labels=False)
        for (_, row), t in zip(g.iterrows(), ter):
            a2 = by.get((int(row["session_id"]), int(row["unit_id"])))
            if not a2 or "S_binned" not in a2 or (readable_only and not a2.get("readable")):
                continue
            sp = a2.get("descriptive_spectrum") or dict(bins=a2["bins"], S_binned=a2["S_binned"])   # Amendment 4
            for (lo, hi), s in zip(sp["bins"], sp["S_binned"]):
                acc[int(t)].setdefault((round(lo, 10), round(hi, 10)), []).append(s)
    out = {}
    for t, d in acc.items():
        bins = sorted(d)
        S = np.array([np.mean(d[b]) for b in bins])
        n = [len(d[b]) for b in bins]
        if not bins:
            out[f"T{t + 1}"] = dict(n_units=0)
            continue
        mids = np.array([(a + b) / 2 for a, b in bins])
        med = float(np.median(S))
        peaks = [float(mids[i]) for i in range(1, len(S) - 1) if S[i] > 1.5 * med and S[i] > S[i - 1] and S[i] > S[i + 1]]
        low = S[mids < 0.2]
        out[f"T{t + 1}"] = dict(bins=[list(b) for b in bins], S=S.tolist(), n_units_per_bin=n, K_tau=dict(tau=mids.tolist(),
                                K=S.tolist()), low_f_excess=float(low.mean() - 1) if low.size else None, peaks=peaks)
    return out

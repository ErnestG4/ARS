"""Named protocol lines from a stimulus timing table (ENGINE_V2_SPEC D20; Will 2026-10-21). Timing data only.

Signals, all read from the presentation table (start, stop and the condition columns; never spikes):
  onset    every presentation's start time;
  offset   every presentation's stop time;
  col=v    for each condition column and each of its values (NaN = "blank"), the starts of the presentations with
           that value.
Spectrum: the engine's S(f) (sine multitaper, K tapers, the table's record [min start, max stop] declared) on
f = W, W + W/4, ... <= f_max, with W = (K + 1) / T.
Line criterion: S of a train with no periodicity is distributed as chi2_{2K} / 2K at each frequency. The threshold
is its 1 - alpha / (M J) quantile, where M = ceil((f_max - W) / W) independent frequencies per signal and J = the
number of signals read (Bonferroni; alpha = 0.01). Each maximal run of grid points above the threshold names one
line, at the run's argmax. A signal with fewer than MIN_EVENTS events is skipped and listed.
The named list is the union over signals with the declared lines (k f_base, m TF; D17's list), so D20 only adds.
"""
from math import ceil

import numpy as np
from scipy.stats import chi2

from . import sf

ALPHA = 0.01
MIN_EVENTS = 10


def timing_lines(start, stop, columns, f_max, K=5, alpha=ALPHA, declared=()):
    start, stop = np.asarray(start, float), np.asarray(stop, float)
    t0, t1 = float(start.min()), float(stop.max())
    T = t1 - t0
    W = (K + 1) / T
    f = np.arange(W, f_max + W / 8, W / 4)
    sig = {"onset": np.sort(start), "offset": np.sort(stop)}
    for col, vals in columns.items():
        vals = np.asarray(vals, float)
        keys = [np.nan] + sorted(set(vals[~np.isnan(vals)]))
        for v in keys:
            m = np.isnan(vals) if np.isnan(v) else vals == v
            sig[f"{col}={'blank' if np.isnan(v) else f'{v:g}'}"] = np.sort(start[m])
    skipped = sorted(k for k, x in sig.items() if x.size < MIN_EVENTS)
    read = {k: x for k, x in sig.items() if x.size >= MIN_EVENTS}
    M = ceil((f_max - W) / W)
    J = len(read)
    tau = float(chi2.ppf(1 - alpha / (M * J), 2 * K) / (2 * K))
    per_signal, lines = {}, set()
    for k, x in read.items():
        S = sf.structure_factor(x, f, K=K, record=(t0, T))
        above = S > tau
        found = []
        i = 0
        while i < f.size:
            if above[i]:
                j = i
                while j + 1 < f.size and above[j + 1]:
                    j += 1
                a = i + int(np.argmax(S[i:j + 1]))
                found.append(dict(f=float(f[a]), S=float(S[a])))
                i = j + 1
            else:
                i += 1
        per_signal[k] = dict(n=int(x.size), lines=found)
        lines |= {d["f"] for d in found}
    named = sorted(lines | {float(v) for v in declared})
    return dict(lines=np.array(named), timing_lines=sorted(lines), declared=sorted(float(v) for v in declared),
                threshold=tau, M=M, J=J, W=W, T=T, alpha=alpha, K=K, skipped=skipped, per_signal=per_signal)

import sys, os, warnings
warnings.simplefilter("ignore")
sys.dont_write_bytecode = True
T = "/home/combust/fmexplorer/ARS_legacy_main"
sys.path.insert(0, T); sys.path.insert(0, T + "/phase36")
import numpy as np
import kaneko_gcm as K
from arithmetic_toolkit import joint_q_profile, joint_quadrant_diagnostic
def probe(N, Kc, Delta, n_iter, discard, seed, label):
    rng = np.random.default_rng(seed)
    for eps in (0.0, 0.01, 0.02, 0.03, 0.04, 0.08, 0.2):
        R, snaps = K.gcm_run(N, Kc, eps, Delta, n_iter, discard, rng)
        nexc = nempty = 0; msgs = set()
        for theta in snaps:
            g = K.circular_gaps(theta)
            pos = np.cumsum(np.concatenate([[0.0], g]))
            try:
                j = joint_q_profile(pos, q_max=25, min_events_per_q=100)
                qd = joint_quadrant_diagnostic(j); w = qd[~qd['underpowered']]
                if not len(w): nempty += 1
            except Exception as e:
                nexc += 1; msgs.add(type(e).__name__ + ":" + str(e)[:60])
        print(label, eps, round(R, 3), len(snaps), "exc", nexc, "empty", nempty, msgs, flush=True)
probe(3000, 0.6, 0.04, 600, 2000, 1, "in")
probe(1500, 1.0, 0.06, 600, 2000, 1, "oos")

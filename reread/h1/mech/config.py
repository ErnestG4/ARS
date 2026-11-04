"""H1 mechanistic report: the rule's fixed numbers (reread/H1_MECH_RULE.md, committed 123395d). Every value here is
quoted from the rule (the section is given), inherited from A2 (reread/h1/config.py), or marked INTERPRETATION with
the BUILD_NOTES item that discusses it (reread/h1/mech/BUILD_NOTES.md). Nothing is tuned.
"""
from pathlib import Path

from reread.h1 import config as H1

ROOT = H1.ROOT
RULE = ROOT / "reread" / "H1_MECH_RULE.md"
RULE_COMMIT = "123395d"                                   # the rule as committed (task brief); preflight checks ancestry
A2_DIR = H1.RESULTS / "A2_calibration"
A2_STRUCTURES = A2_DIR / "structures.json"                # rule §0 "on A2's session x stratum structures"
A2_JOBS = A2_DIR / "JOBS.json"                            # rule §0 "JOBS.json strata"; §2b "JOBS.json subsets"
A2_CAL_FINAL = A2_DIR / "assembled" / "calibrations_final.json"   # the VOID unit is the one invalid A2 calibration
OUT = H1.RESULTS / "mech"                                 # every mechanistic output lives under here
RATES_DEFAULT = OUT / "rates.json"                        # BUILD_NOTES Q1: spike-derived rates F4 / U / G need

# ---------------------------------------------------------------------------------------------- §0 scope
N_MIN = 4000                                              # "≥ N_min = 4,000 qualifying events"
VOID_UNIT = (757216464, 951802070)                        # "the VOID unit (s757216464_u951802070)"
N_SEG_MIN = H1.N_SEG_MIN                                  # "per presentation, ≥ 30 events" (A2's segments)
K_P = H1.K_P                                              # psth_unfold k_p = 20 (§2 U: "psth_unfold (k_p = 20)")

# ---------------------------------------------------------------------------------------------- §1 gates
N_CAL = 2000                                              # "q99.5 of 2,000 calibration replicates"
N_VAL = 4000                                              # "Validation uses 4,000 replicates on disjoint seeds"
Q = 0.995
RATE_MAX = 0.015                                          # "exceedance rate is ≤ 1.5%"
WILSON99_MAX = 0.02                                       # "with Wilson 99% upper ≤ 0.02 (... k ≤ 57)"
K_MAX_4000 = 57
Z99 = 2.5758                                              # gates/power.wilson_hi's z (the D22/D25 rule)
Z95 = 1.959964

# F1
LOW_BAND_BINS = 6                                         # "the stratum's lowest 6 bins"
LOW_BAND_MIN_POS = 5                                      # "z_b > 0 in ≥ 5 of the 6 low-band bins"
# F2
BIN = 0.05                                                # engine.verdict.BIN; "j = round(2W / 0.05)"
W_NUM = 6.0                                               # "W = 6 / T_seg" (K + 1 = 6 at K = 5)
# F3 / F4
F_MAX = 2.0                                               # "f_max = 2 Hz"
F3_ABOVE_NOTE = ("outside the gated band; λ̂_LOO cannot carry modulation above about half its grid rate (D21(a))")
F3_LIST_MAX_HZ = 100.0                                    # INTERPRETATION (BUILD_NOTES I9): TF lines listed up to F5's 100 Hz
F4_FAMILIES = ("poisson", "gamma4", "sched")              # D22's three, "schedule-locked" = sched
SCHED_DEPTH = 0.5                                         # "× (1 + 0.5 cos 2π·TF·(t − start))"
GAMMA_SHAPE_F4 = 4
DEAD_TIME = 0.1                                           # "gamma(4) (dead time 0.1)"; §2 R "dead time 0.1"
# F5
F5_FREQS = tuple(float(f) for f in range(1, 101))         # "f = 1, 2, …, 100 Hz"
F5_K = 5                                                  # "K = 5 (W = 3 Hz at 2 s)"
F5_LABEL = "uncalibrated, not read for any verdict"
# H1_MECH_RULE Correction M1, Q11 (open for Will): carried on every F3 and F4 output until he rules
GAP_LABEL = ("gaps (~2/3 of the record) hold other stimuli, read at one constant rate; not in the null")
# Correction M4 (Will 2026-10-31): the gap model (reread/h1/mech/gaps.py). GAP_LABEL is superseded on every F3/F4
# output by GAP_LABEL_M4, which keeps only what M4 cannot cover.
GAP_LABEL_M4 = ("gaps modelled per Correction M4 (one rate per DG block's inter-presentation gaps, per spontaneous "
                "piece, per movie block; movie repeats read by leave-one-repeat-out PSTH); rate changes inside a "
                "piece, and movie-locked structure finer than the PSTH kernel, are not in the null")
GAP_LABEL_M4B = ("gaps modelled per Correction M4b (one rate per DG block's inter-presentation gaps and per spontaneous "
                 "piece; movie repeats excised from the read); rate changes inside a piece are not in the null")
M4_MODEL = "m4"                                           # "m4b" (movie repeats excised) only if the M4 witness fails
M4_KERNEL_TRUNC = 8.0                                     # movie PSTH kernel summed within 8 widths (gaps.py)
F5_MAX_CPU_H = 5.0                                        # "If 221 units project to > 5 CPU-h, F5 is skipped"
F5_N_TIMED = 10
N_READ_UNITS = 221

# ---------------------------------------------------------------------------------------------- §2 confounds
N_CONF = 500                                              # "500 replicates per arm per stratum ... per group"
U_DEPTHS = (0.5, 1.0)                                     # "m ∈ {0.5, 1.0}"
R_SHAPES = (2, 4)                                         # "Gamma renewal of shape 2 and 4"
G_CV = 0.3                                                # "gain ~ Gamma(shape 1/0.3², mean 1)"
CONF_ARMS = ("U0.5", "U1", "R2", "R4", "G")
CONF_WILSON95_LO = 0.015                                  # "Wilson 95% lower bound > 0.015"

# ---------------------------------------------------------------------------------------------- §2b member check
N_MEMBER = 4000

# ---------------------------------------------------------------------------------------------- §3 power
N_POWER = 200
F1_EPS = (0.05, 0.1, 0.2, 0.4)
F1_CHILDREN = 2
F1_CHILD_MEAN = 0.05                                      # "Exp(mean 0.05) offsets (in mean spacings)"
F2_TARGETS = (0.8, 1.1, 1.4)
F2_DEPTHS = (0.1, 0.2, 0.4, 0.8)
F4_FRACS = ((1, 2), (1, 3), (2, 5))
F4_KAPPA = 4.0
F4_EPS = (0.02, 0.05, 0.1, 0.2)
POWER_LEVEL = 0.9                                         # "size₉₀ (the smallest planted size detected at ≥ 90%)"

# ---------------------------------------------------------------------------------------------- §5 seeds
SEED = {"F12.cal": 20261060, "F12.val": 20261061, "F4.cal": 20261062, "F4.val": 20261063, "conf": 20261064,
        "power": 20261065, "member": 20261066}
# Correction M4: every F4 block is redone on FRESH seed bases (the pre-M4 F4 chunks are archived, never merged).
# The F1/F2 bases above are unchanged: F1/F2 read only in-presentation spikes and are gap-independent.
SEED_F4_M4 = {"F4.cal": 20261067, "F4.val": 20261068, "conf": 20261069, "power": 20261070, "member": 20261071}
SEED_M4_WITNESS = 20261072
TAG_PREFIX = "H1.MECH."                                   # seed words [base, crc32(TAG_PREFIX + cell), session, idx, r]

# ---------------------------------------------------------------------------------------------- §5 machines, cost
MACHINES = {"workstation": 12, "char": 4, "spot": None}   # spot added by Will 2026-10-31 (Correction M4); workers sized
MACHINE_FACTOR = {"workstation": 1.0, "char": 0.896, "spot": None}   # to its free cores; spot's factor (None) is measured
                                                          # by its own first wave (firstwave.py, F1/F2 chunks)
CHUNK = 25                                                # replicates per chunk (A2's CHUNK_REPS)
# s per replicate, workstation (the committed cost model; F4 = the D22-derived estimate until measured)
COST_MODEL_S = {"F12null": 0.99, "F12member": 0.99, "F12conf": 1.785, "F12power": 0.99,
                "F4null": 3.6, "F4member": 3.6, "F4conf": 3.6, "F4power": 3.6}
COST_MODEL_CPU_H = {"F12null": 79, "F12member": 29, "F12conf": 45, "F12power": 43, "F4null": 432, "F4member": 104,
                    "F4conf": 60, "F4power": 58, "F5+reads": 7}
F4_BLOCKS = ("F4null", "F4member", "F4conf", "F4power")
F4_MODEL_CPU_H = 654                                      # "1.25 × 654 CPU-h (its four rows)"
FIRST_WAVE_MAX_RATIO = 1.25
CHECKPOINTS = (0.25, 0.5, 0.75)
WORKER_GB = 4.5
CPU_TIMED_MACHINES = ("spot",)                           # M7: cost checks on shared machines use CPU time

BLOCKS = ("F12null", "F12member", "F12conf", "F12power", "F4null", "F4member", "F4conf", "F4power")

PINNED_PYTHON = H1.PINNED_PYTHON
PINNED_ENV = H1.PINNED_ENV
THREAD_ENV = H1.THREAD_ENV

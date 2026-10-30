"""H1 re-read: the rule's fixed parameters (reread/H1_RULE.md, committed ddd0145 after the seal). Nothing here is tuned; every value is
either quoted from the rule, inherited from ENGINE_V2_SPEC (D16/D18/D28/D30, section 3.2) or marked INTERPRETATION
(see reread/h1/BUILD_NOTES.md, where each one is quoted against the rule line it reads).

Paths are defaults only: run_h1.py and a0_reproduce.py take every input location on the command line, open it by path,
and record its sha256 at open (spec section 7, F17).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]               # ARSv2
RULE_COMMITTED = ROOT / "reread" / "H1_RULE.md"           # the committed rule (the orchestrator refuses without it)
SEAL = ROOT / "gates" / "SEAL.json"
NMIN_RESULT = ROOT / "gates" / "results" / "Nmin" / "result.json"
RESULTS = ROOT / "reread" / "results" / "H1"
STIMULUS = ROOT / "inputs" / "stimulus"
STIMULUS_MANIFEST = STIMULUS / "MANIFEST.json"

# ------------------------------------------------------------------------------------------------- data (rule "Data")
# "Sessions: the 12 candidate sessions of allen_cache/phase24_candidate_sessions.csv."
ALLEN_CACHE = Path("/home/combust/fmexplorer/allen_cache")
SESSIONS_CSV = ALLEN_CACHE / "phase24_candidate_sessions.csv"
SESSIONS = (732592105, 754312389, 791319847, 798911424, 760693773, 754829445,
            762120172, 757216464, 797828357, 757970808, 755434585, 762602078)   # CSV order (checked at open)
# "Units: the legacy per-session H1 unit set, data/phase24_results/per_session_h1_ars.parquet and
#  per_session_h1_functional.parquet (sha256 recorded at open). No re-selection."
BANKED_DIR = Path("/home/combust/fmexplorer/criticality_tool/data/phase24_results")
BANKED_ARS = "per_session_h1_ars.parquet"
BANKED_FUNC = "per_session_h1_functional.parquet"
BANKED_CROSSVAL = "per_session_h1_crossval.parquet"
BANKED_META = "h1_meta_overall.parquet"
LEGACY_CONDITION = "drifting_pooled"                     # the only condition run_per_session_h1 classifies
STIM_TABLE = "drifting_gratings_presentations"           # "the window is each presentation's [start, stop]"

# ------------------------------------------------------------------------------------------------------------- arms
ARMS = ("A0", "A0b", "A1", "A2")                          # attribution order: "the first arm in A0 -> A0b -> A1 -> A2"
DIAGNOSTIC_ARMS = ("A1r",)                                # Amendment 1: A1 renormalised to unit mean, a declared diagnostic
STATISTIC = {"A0": "ks_gue_med", "A0b": "ks_gue", "A1": "ks_gue", "A1r": "ks_gue", "A2": "d_GUE"}
STAT_COLUMN = {"A0": "ks_gue_med", "A0b": "ks_gue_A0b", "A1": "ks_gue_A1", "A1r": "ks_gue_A1r", "A2": "d_GUE"}
DESCRIPTOR = "osi"                                        # "Spearman partial rho(statistic, OSI | mean rate)"
CONTROL = "mean_rate"
SECONDARY_CONTROLS = ("cv2", "rate_var")                  # "the partial on mean rate, CV2 and across-condition rate variance"

# A0 gate: "Per-unit ks_gue_med must equal the banked parquet to 1e-12, and the meta-fixed rho must equal +0.363 (to
# its printed precision)."
A0_TOL = 1e-12
A0_BANKED_RHO = 0.363
A0_RHO_DECIMALS = 3                                       # run_meta_analysis prints overall.round(3)

# legacy pin and the de-identification commit (ARS_legacy_main history; read-only)
LEGACY_REPO = "/home/combust/fmexplorer/ARS_legacy_main"
PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
DEID_COMMIT = "8a70f6c608e2e4cc4d347b63f7ecdb75003cdc6a"    # "Repo hygiene: de-identify hardcoded $HOME paths" (2026-06-03)
PRE_DEID = "ce05def0fd92a7588cf249103692ed01f25dcb97"       # DEID_COMMIT^ : the last pre-de-identification tree
LEGACY_ENTRY = (("phase24/run_per_session_h1.py", "process_session"),
                ("phase24/run_per_session_h1.py", "main"),
                ("phase24/run_meta_analysis.py", "main"))

# ---------------------------------------------------------------------------------------------- engine parameters
K_P = 20                       # section 3.2 [S]: kernel width = time containing k_p pooled events
N_SEG_MIN = 30                 # section 3.2 [S] / rule: "A segment needs >= 30 events"
A1_N_SEG_MIN = 2               # INTERPRETATION: A1 keeps every presentation that has a spacing (BUILD_NOTES I4)
N_MIN_EXPECTED = 4000          # rule "To seal with the rule": N_min = 4,000 (gates/results/Nmin/result.json)
# Amendment 1 (Will 2026-10-29), A2 calibration per readable unit and per template
N_CAL_A2 = 2000                # calibration replicates
N_VAL_A2 = 4000                # validation replicates (disjoint seeds)
A2_SEED = 20261049             # seed base, disjoint from every earlier base
CAL_Q = 0.99                   # acceptance radius = the 0.99 quantile (D16)
VAL_MIN_RATE = 0.98            # validation: acceptance >= 0.98 ...
VAL_WILSON_LO = 0.975          # ... with Wilson 99% lower bound >= 0.975, else the unit's A2 read is VOID
D23_MIN = 0.95                 # power.p_acceptance_gate(...)**3 must reach this before any A2 compute
A1_SCALE_SEED = 20261050       # characterise_a1_scale.py
# Amendment 3 (Will 2026-10-29): the shared-calibration design
SUBSET_SEED = 20261051         # validation subset draw
CHUNK_REPS = 25                # replicates per calibration chunk file
COST_MODEL_S = {"Poisson": 0.99, "GOE": 1.33, "GUE": 1.33}   # per replicate, workstation, single thread (measured)
MACHINE_FACTOR = {"workstation": 1.0, "spot": 2.2, "char": 1.3}   # spot at 48 processes; char "about 1.3x, to be measured"
FIRST_WAVE_MAX_RATIO = 1.25    # round-84 rule: stop if measured / model > 1.25 after the first wave, and at 25/50/75%
SPLIT_FAIL_FRACTION = 0.10     # "more than 10% of the subset fails -> split those strata once"
AGREE_MODES = ("will_2se_unit", "diff_3se")   # Will has not ruled: the mode is a required parameter, no default
AGREE_B = 1000                 # bootstrap over the 2,000 calibration distances
VERDICT_SEED = 20261054        # per-unit GUE calibrations for the verdict statistic only (after the verdict check)
CAL_TEMPLATES = ("Poisson", "GOE", "GUE")

# -------------------------------------------------------------------------------------------- statistic / decision
B = 10_000                     # "bootstrap over units within session (B = 10,000, seed 20261023)"
SEED = 20261023
CI = (2.5, 97.5)               # "The 95% CI"
SIGN_AGREE_MIN = 9             # ">= 9 of 12 sessions" (">= 9 of the sessions readable in A2, for A2")
N_SESSIONS = 12
A2_MIN_READABLE_UNITS = 5      # Amendment 1: >= 5 readable units is a DESCRIPTIVE sensitivity arm only
#                                (the legacy >= 20 units per session, CROSSVAL_N_MIN, governs A2 too)
META_N_MIN = 20                # legacy pass_a_recording_blocked.N_MIN (meta_analyse drops n < 20)
CROSSVAL_N_MIN = 20            # legacy run_per_session_h1: `if len(sub) < 20: continue`
PARTIAL_N_MIN = 10             # legacy _partial_spearman: n < 10 -> nan

# ------------------------------------------------------------------------------------------------------- compute
WORKER_GB = 3.0                # RLIMIT_AS per worker (gates/common.cap_memory)
A0_GB = 24.0                   # the legacy A0 subprocess (pynwb reads a whole units table)
# "Pinned environment: python 3.12.3, numpy 2.4.4, scipy 1.17.1, on the workstation (DESKTOP-VTRRUTO), the venv
#  /home/combust/fmexplorer/bin/python3." (rule, "Sealed with the rule")
PINNED_ENV = {"python": "3.12.3", "numpy": "2.4.4", "scipy": "1.17.1", "machine": "DESKTOP-VTRRUTO"}
PINNED_PYTHON = "/home/combust/fmexplorer/bin/python3"
THREAD_ENV = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
              "NUMEXPR_NUM_THREADS": "1", "PYTHONHASHSEED": "0"}

LATTICE_UNCERTIFIED = "LATTICE (uncertified: quasicrystal pure-point readout not certified)"


def read_nmin(path=NMIN_RESULT):
    """N_min read at run time from the committed D18 result and asserted equal to the rule's 4,000."""
    v = json.loads(Path(path).read_text())["N_min"]
    if v != N_MIN_EXPECTED:
        raise RuntimeError(f"N_min in {path} is {v!r}; the rule seals {N_MIN_EXPECTED}")
    return int(v)


def d30_fallback(seal):
    """True iff the seal records G0.Fibonacci as uncertified (D30 fallback in force)."""
    return any(str(u).startswith("G0.Fibonacci") for u in (seal or {}).get("uncertified", []))


def as_dict():
    keys = [k for k in globals() if k.isupper()]
    return {k: (str(v) if isinstance(v, Path) else v) for k, v in ((k, globals()[k]) for k in keys)}

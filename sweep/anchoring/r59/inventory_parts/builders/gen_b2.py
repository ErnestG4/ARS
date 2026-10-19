"""Builds B2.jsonl rows for the round-59 inventory (reader batch B2).
Only combinatorics of the code's counting rule are computed here (coprime counts per q band and
trim counts on an idealised grid); no statistic is computed from any data file."""
import json, math, sys

OUT = sys.argv[1]
ENTRY = "arithmetic_toolkit:fano_curve"


def coprimes(q, Q):
    return [a for a in range(1, Q + 1) if math.gcd(a, q) == 1]


def nq(N, q, Q, start, sp):
    """pooled_sp.size for band q (= n of the fano_curve call) when the joint_q_profile input is
    the grid start + i*sp, i = 0..N-1: sum over a<=Q coprime to q of (#{t > q/a} - 1),
    skipping a with fewer than 2 passage events (arithmetic_toolkit.py:766-777)."""
    s = 0
    for a in coprimes(q, Q):
        thr = q / a
        k = 0 if thr < start else min(N, int((thr - start) // sp) + 1)
        m = N - k
        if m >= 2:
            s += m - 1
    return s


def rng_(Ns, Q, start=0.0, sp=1.0):
    vals = []
    for N in Ns:
        for q in range(1, Q + 1):
            v = nq(N, q, Q, start, sp)
            if v >= 50:          # fano_curve only runs when pooled_sp.size >= 50 (:789)
                vals.append(v)
    return [min(vals), max(vals)] if vals else None


def cap_used(n_in, cap=1500):
    """n_events_used of ars_classify.unfold_unit_mean (phase22a/ars_classify.py:37-48), assuming no
    zero spacings: stride = (n-1)//cap when n-1 > cap; len = ceil((n-1)/stride); +1 for the 0."""
    S = n_in - 1
    if S <= cap:
        return n_in
    k = S // cap
    return -(-S // k) + 1


WIN = ("fano_curve defaults on t_synth = cumsum(pooled unit-mean band spacings): T = geomspace(2*mean_sp, "
       "0.5*duration, 30) with mean_sp ~ 1 and duration ~ n (so T from 2 to ~n/2 mean spacings; F = NaN where "
       "duration//T < 5, i.e. T > ~n/5), plus F_at_1/F_at_5/F_at_20 at T = 1, 5, 20 mean spacings "
       "(arithmetic_toolkit.py:479-512)")
WMS = [1, 5, 20]
JQP_CORE = ["arithmetic_toolkit.py:716", "arithmetic_toolkit.py:762-777", "arithmetic_toolkit.py:789-791",
            "pll_bank.py:374-396"]
NQ_NOTE = ("n per band q = pooled_sp.size = sum over a<=q_max coprime to q of (#{t > q/a} - 1); t_synth is "
           "phi-like many concatenated copies of the input's own unit-mean spacing sequence, so its rigidity "
           "class is the input's. n_range is a grid estimate of the trims #{t <= q/a} (exact needs the input).")
CLS = ["phase22a/ars_classify.py:37-48", "phase22a/ars_classify.py:99-105"]
F_UNREAD = ("F_T1_q / F_T5_q (the only fano_curve outputs of joint_q_profile) are read by no legacy verdict "
            "code except run_phase15_calibrators.py:136-138 (KNN features), which is not on this claim's path; "
            "grep at the pin")

rows = []


def R(claim, call_path, inp, source, source_kind, preprocessing, n=None, n_values=None, n_range=None,
      n_varies_over=None, n_evidence=(), windows=WIN, wms=WMS, rigidity="UNCLEAR", rig_ev=(), onv="no",
      evidence=(), notes=""):
    rows.append(dict(claim=claim, entry=ENTRY, call_path=call_path, input=inp, source=source,
                     source_kind=source_kind, preprocessing=preprocessing, n=n, n_values=n_values,
                     n_range=n_range, n_varies_over=n_varies_over, n_evidence=list(n_evidence),
                     windows=windows, windows_mean_spacings=wms, rigidity=rigidity,
                     rigidity_evidence=list(rig_ev), on_verdict_path=onv, evidence=list(evidence),
                     notes=notes, grade="READER"))


# ═════════ IC_RF_AQ_MARGINAL_DOMINATED and LCAP_AQ_FLOOR_ONE_SIDED (rf_decoy_battery) ═════════
RF_PATH_GT = ("cross_substrate/rf_decoy_battery.py:__main__ -> run_ground_truth_and_decoy -> calibrate_floor / "
              "per-class loop -> aq_profile -> arithmetic_toolkit.joint_q_profile(t, q_max=30) -> per band q: "
              "fano_curve(t_synth)")
RF_PATH_SWEEP = ("cross_substrate/aq_floor_sweep.py:main -> rf_decoy_battery.run_ground_truth_and_decoy (floor) "
                 "then detection_rate -> aq_profile -> joint_q_profile(t, q_max=30) -> fano_curve(t_synth)")
RF_PRE = ("none: aq_profile passes the RAW generator times to joint_q_profile (no unit-mean unfolding); "
          "inside joint_q_profile passage = t*a/q - 1 > 0, spacings per (a,q) / their mean, pooled over a, "
          "cumsum -> t_synth")
RF_EV = ["cross_substrate/rf_decoy_battery.py:65-66", "cross_substrate/rf_decoy_battery.py:103-115",
         "cross_substrate/rf_decoy_battery.py:159-177", "cross_substrate/rf_decoy_battery.py:195-211",
         "calibrator_panel.py:53-69"] + JQP_CORE
RF_ONV = "no"
RF_VNOTE = ("verdict reads only rf_amplitude_q_normalized (max over q>=2, floor = 95th pct; a_q at q=7) "
            "(rf_decoy_battery.py:111-115,177,220-236; aq_floor_sweep.py:63-67); " + F_UNREAD)

cal = [
    ("poisson", "extractor_distinctness.py:_gen_poisson(seed, n=400) = cumsum(Exp(1)), seeds 0-7",
     "generator", 1.0, 1.0, "NONRIGID:Poisson generator (cumsum of iid Exp(1))", ["extractor_distinctness.py:60-62"],
     ["extractor_distinctness.py:60-62", "calibrator_panel.py:60"], ""),
    ("beta=1_GOE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, beta=1, seed), seeds 0-7", "generator",
     50.0, 1.0, "RMT", ["signal_gen.py:118-151"], ["signal_gen.py:118-151", "calibrator_panel.py:61"],
     "generated at n_internal=500, bulk-trimmed by 50 each side, semicircle-unfolded, /mean spacing: t starts "
     "near 50 > 30 = max q/a, so no passage trims and n_q = c(q)*399 exactly (c(q) = #a<=30 coprime to q, 8..30)."),
    ("beta=2_GUE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, beta=2, seed), seeds 0-7", "generator",
     50.0, 1.0, "RMT", ["signal_gen.py:118-151"], ["signal_gen.py:118-151", "calibrator_panel.py:62"],
     "as beta=1: n_q = c(q)*399 exactly."),
    ("beta=4_GSE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, beta=4, seed), seeds 0-7", "generator",
     50.0, 1.0, "RMT", ["signal_gen.py:118-151"], ["signal_gen.py:118-151", "calibrator_panel.py:63"],
     "as beta=1: n_q = c(q)*399 exactly."),
    ("zeta_first_400", "data/odlyzko_zeros1.txt first 400 zeros via extractor_distinctness.py:_load_zeta "
     "(seed unused; identical for all 8 seeds)", "data", 0.875, 1.0, "ZETA", ["extractor_distinctness.py:87-92"],
     ["extractor_distinctness.py:87-92", "calibrator_panel.py:64"],
     "unfolded (z/2pi)log(max(z/2pi e,1)) + 7/8: first value 0.875, ~unit spacing."),
    ("uniform_jitter", "signal_gen.py:make_uniform_jitter(400, 0.10, seed): t_n = n + 0.10*N(0,1), seeds 0-7",
     "generator", 1.0, 1.0, "LATTICE", ["signal_gen.py:195-208"], ["signal_gen.py:195-208", "calibrator_panel.py:65"], ""),
    ("periodic_q7", "extractor_distinctness.py:_gen_periodic(seed, period=7.0, jitter=0.05, n=400), seeds 0-7",
     "generator", 7.0, 7.0, "LATTICE", ["extractor_distinctness.py:65-69"],
     ["extractor_distinctness.py:65-69", "calibrator_panel.py:66-67"], "raw spacing 7: trims only t<=q/a (at most 4 events)."),
    ("mixed_q7_q12", "extractor_distinctness.py:_gen_mixed(seed, n=400): 160 events at period 7 + 160 at period 12 "
     "(jitter 0.05) + 120 Exp(7) background, sorted, first 400; seeds 0-7", "generator", 2.8, 2.8,
     "LATTICE", ["extractor_distinctness.py:72-84"], ["extractor_distinctness.py:72-84", "calibrator_panel.py:68"],
     "contains two jittered lattices; grid estimate uses mean spacing ~2.8."),
    ("rigid_grid_jittered", "cross_substrate/rf_decoy_battery.py:_gen_rigid_grid_jittered(seed): 7*k + U(-1,1), "
     "k=1..400, seeds 0-7", "generator", 7.0, 7.0, "LATTICE", ["cross_substrate/rf_decoy_battery.py:69-80"],
     ["cross_substrate/rf_decoy_battery.py:69-80", "cross_substrate/rf_decoy_battery.py:98"], ""),
]

for claim in ("IC_RF_AQ_MARGINAL_DOMINATED", "LCAP_AQ_FLOOR_ONE_SIDED"):
    path = RF_PATH_GT if claim == "IC_RF_AQ_MARGINAL_DOMINATED" else RF_PATH_SWEEP
    for name, src, kind, st, sp, rig, rev, ev, extra in cal:
        rr = rng_([400], 30, st, sp)
        role = ("floor calibration (no-period class) + ground-truth/decoy row" if name in
                ("poisson", "beta=1_GOE", "beta=2_GUE", "beta=4_GSE", "zeta_first_400", "uniform_jitter")
                else "ground-truth/decoy row (period-bearing; excluded from the floor)")
        if claim == "IC_RF_AQ_MARGINAL_DOMINATED" and name in ("poisson", "beta=2_GUE"):
            role += "; also the pre-dead-time train of the apparatus gate (3a)"
        if claim == "IC_RF_AQ_MARGINAL_DOMINATED" and name == "periodic_q7":
            role += "; also the p_keep=1.0 arm of the thinning gate (3b)"
        nv = sorted({399 * len(coprimes(q, 30)) for q in range(1, 31)}) if name.startswith("beta") else None
        R(claim, path, name, src, kind, RF_PRE, n=None, n_values=nv, n_range=rr, n_varies_over="per q band (q=1..30); "
          "N = 400 events per train, 8 seeds", n_evidence=["calibrator_panel.py:53", "calibrator_panel.py:59-69",
          "cross_substrate/rf_decoy_battery.py:169-173", "arithmetic_toolkit.py:762-777"],
          rigidity=rig, rig_ev=rev, onv=RF_ONV, evidence=ev + RF_EV,
          notes=f"{role}. {extra} {NQ_NOTE} {RF_VNOTE}".strip())
    # twins
    for tw, fn, line in (("order_scramble twins", "order_scramble", "135-142"), ("iid_marginal twins", "iid_marginal", "145-152")):
        R(claim, path.replace("calibrate_floor / per-class loop", "per-class loop -> " + fn), tw,
          f"cross_substrate/rf_decoy_battery.py:{fn}(t, rng=default_rng(20260604)) applied to every CALIBRATORS "
          "train above (9 classes x 8 seeds)", "derived",
          ("ISIs of the sorted train (positive only) " + ("permuted" if fn == "order_scramble" else
           "resampled iid with replacement") + ", re-cumsummed from t[0]; then raw times to joint_q_profile"),
          n=None, n_range=[min(rng_([400], 30, st_, sp_)[0] for st_, sp_ in ((1.0, 1.0), (0.875, 1.0), (7.0, 7.0), (2.8, 2.8), (50.0, 1.0))), 30 * 399],
          n_varies_over="per q band and per parent class; N = 400 (same as parent)",
          n_evidence=[f"cross_substrate/rf_decoy_battery.py:{line}", "cross_substrate/rf_decoy_battery.py:205-208"],
          rigidity="UNCLEAR", rig_ev=[f"cross_substrate/rf_decoy_battery.py:{line}"], onv="no",
          evidence=[f"cross_substrate/rf_decoy_battery.py:{line}", "cross_substrate/rf_decoy_battery.py:205-211"] + JQP_CORE,
          notes=("renewal surrogates of each zoo class (Poisson, RMT, zeta, lattice classes): rigidity depends on "
                 "the parent (a scrambled periodic_q7 is a near-delta-ISI renewal train). Upper n bound "
                 "30*399 = 11970 at q=1. " + NQ_NOTE + " " + RF_VNOTE))
    # floor sweep (aq_floor_sweep.main) — both claims reach it (IC lists aq_floor_sweep.py:main in refs)
    R(claim, RF_PATH_SWEEP, "periodic_q7 detection sweep (jitter x train length)",
      "calibrator_panel._gen_periodic (= extractor_distinctness.py:_gen_periodic)(seed, period=7.0, jitter=j, n) "
      "with j in {0.005,0.01,0.02,0.05,0.10,0.20,0.40,0.80,1.60} at n=400 (seeds 0-39), and n in {200,400,800,1600} "
      "at j=0.05 (seeds 0-23)", "generator", RF_PRE, n=None, n_range=rng_([200, 400, 800, 1600], 30, 7.0, 7.0),
      n_varies_over="per q band and per train length n_points in {200,400,800,1600}",
      n_evidence=["cross_substrate/aq_floor_sweep.py:48-52", "cross_substrate/aq_floor_sweep.py:55-68",
                  "cross_substrate/aq_floor_sweep.py:90-91"],
      rigidity="LATTICE", rig_ev=["extractor_distinctness.py:65-69"], onv="no",
      evidence=["cross_substrate/aq_floor_sweep.py:55-68", "cross_substrate/aq_floor_sweep.py:71-110"] + RF_EV,
      notes=("detection = a_q at q=7 >= floor; n_q in [~c(q)*(n-1)-4, c(q)*(n-1)] for n in {200,400,800,1600}. "
             + NQ_NOTE + " " + RF_VNOTE))

# apparatus gate (IC only)
c = "IC_RF_AQ_MARGINAL_DOMINATED"
GATE_PATH = ("cross_substrate/rf_decoy_battery.py:__main__ -> run_apparatus_gate(floor) -> aq_profile(td / tt) -> "
             "joint_q_profile(q_max=30) -> fano_curve(t_synth)")
R(c, GATE_PATH, "dead-time poisson", "extractor_distinctness.py:_gen_poisson(seed, n=400), seeds 0-7, then "
  "cross_substrate/instrument_confound.py:apply_deadtime(t, tau = 0.3 or 0.6 x mean ISI) (non-paralyzable)",
  "derived", "dead time deletes events within tau of the last kept event; raw times to joint_q_profile", n=None,
  n_range=None, n_varies_over="per q band, per seed and per tau (surviving count is random)",
  n_evidence=["cross_substrate/rf_decoy_battery.py:267-279", "cross_substrate/instrument_confound.py:113-138"],
  rigidity="SUBPOISSON:dead-time (refractory) renewal of a Poisson train is sub-Poissonian in counts",
  rig_ev=["cross_substrate/instrument_confound.py:113-138"], onv="no",
  evidence=["cross_substrate/rf_decoy_battery.py:261-288"] + JQP_CORE,
  notes=("n not recorded: post-dead-time N is random (expected ~400/(1+0.3) ~ 308 and ~400/1.6 ~ 250 for a unit-rate "
         "Poisson train), n_q <= c(q)*(N_post-1) <= 11970; trains with < 50 events skipped. " + NQ_NOTE + " " + RF_VNOTE))
R(c, GATE_PATH, "dead-time beta=2_GUE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 2, seed), seeds 0-7, "
  "then apply_deadtime(t, tau = 0.3 or 0.6 x mean ISI)", "derived",
  "dead time removes events closer than tau to the last kept one; raw times to joint_q_profile", n=None,
  n_range=None, n_varies_over="per q band, per seed and per tau",
  n_evidence=["cross_substrate/rf_decoy_battery.py:267-279"], rigidity="RMT", rig_ev=["signal_gen.py:118-151"],
  onv="no", evidence=["cross_substrate/rf_decoy_battery.py:261-288"] + JQP_CORE,
  notes=("n not recorded: N_post random (<= 400; GUE has few spacings below 0.3 so tau=0.3 removes few, tau=0.6 more); "
         "t starts near 50 so n_q = c(q)*(N_post-1) exactly. " + NQ_NOTE + " " + RF_VNOTE))
R(c, GATE_PATH, "thinned periodic_q7", "extractor_distinctness.py:_gen_periodic(seed, 7.0, 0.05, 400), seeds 0-7, "
  "then instrument_confound.py:random_thin(t, p_keep in {0.7, 0.4}, rng=default_rng(7654321))", "derived",
  "independent Bernoulli(p_keep) retention; raw times to joint_q_profile", n=None,
  n_range=None, n_varies_over="per q band, per seed and per p_keep (binomial survivor count)",
  n_evidence=["cross_substrate/rf_decoy_battery.py:293-302", "cross_substrate/instrument_confound.py:141-149"],
  rigidity="LATTICE", rig_ev=["extractor_distinctness.py:65-69"], onv="no",
  evidence=["cross_substrate/rf_decoy_battery.py:290-319"] + JQP_CORE,
  notes=("n not recorded: N ~ Binomial(400, p_keep) ~ 280 / 160; n_q ~ c(q)*(N-1) (trims <= 4). " + NQ_NOTE + " " + RF_VNOTE))

# ═════════ KURAMOTO_KAXIS_IEI ═════════
c = "KURAMOTO_KAXIS_IEI"
KPATH = ("phase30/analysis1_K_sweep.py:main -> run_one_cell(K, seed, N=100)")
kev = ["phase30/analysis1_K_sweep.py:53-62", "phase30/kuramoto.py:175-202"] + CLS + JQP_CORE
R(c, KPATH + " -> classify(aggregate_spikes(sim), q_max=30) [ars_classify] -> unfold_unit_mean (cap 1500) -> "
  "joint_q_profile -> fano_curve(t_synth)", "Kuramoto aggregate spike train (all 100 oscillators pooled)",
  "phase30/kuramoto.py:simulate(K = 0..2 K_c step 0.1 K_c, sigma=0, N=100, omega_0=2pi*2, gamma=2pi*1, dt=0.005, "
  "T_sim=1200, T_transient=200, seeds 0,1,2) -> aggregate_spikes", "generator",
  "concatenate all oscillators' 2pi-wrap spike times, sort; ars_classify.unfold_unit_mean drops zero spacings "
  "(dt-quantised ties), stride-decimates to ~1500 spacings, unit mean from 0",
  n=None, n_range=rng_([1501, 1512], 30), n_varies_over="per q band; n_events_used ~1501-1512 per (K, seed) cell "
  "(n_events_total 207,176-273,839 before cap, 63 cells)",
  n_evidence=["data/phase30_results/analysis1_aggregate.parquet:n_events_total (207176-273839)",
              "phase22a/ars_classify.py:47", "phase30/analysis1_K_sweep.py:137-139"],
  rigidity="UNCLEAR", rig_ev=["phase30/kuramoto.py:23-25"], onv="no",
  evidence=["phase30/analysis1_K_sweep.py:136-145", "phase30/analysis1_K_sweep.py:172-177",
            "phase31b/multiseed_mechanism_check.py:46-47", "phase31b/multiseed_mechanism_check.py:135-137"] + kev,
  notes=("verdict = Spearman of agg_ks_med (= ks_gue_med, median ks_gue_q over well bands) vs order_param_mean / "
         "rate_std; fano_curve output F_T1_q/F_T5_q unused; " + F_UNREAD + ". Superposition of 100 phase-wrap "
         "clocks (periodic at K=0, locked above K_c): no recorded measurement of its class. n_events_used not "
         "stored; range from the cap rule. " + NQ_NOTE))
R(c, KPATH + " -> parallel_classify(sim.spikes) -> _classify_one -> classify(ev, q_max=30) -> joint_q_profile -> "
  "fano_curve(t_synth)", "Kuramoto per-oscillator spike trains",
  "phase30/kuramoto.py:simulate(...) .spikes[i] (same cells as aggregate)", "generator",
  "per-oscillator 2pi-wrap times; trains with < 30 events skipped; unit_mean unfold, stride decimation only when "
  "n-1 > 1500", n=None, n_range=rng_([30, 3000], 30),
  n_varies_over="per oscillator (n_events 8-11,247; n_events_used 30-~3000) and per q band",
  n_evidence=["data/phase30_results/analysis1_per_oscillator_real.parquet:n_events (8-11247)",
              "phase30/analysis1_K_sweep.py:74-84", "phase22a/ars_classify.py:46-47"],
  rigidity="LATTICE", rig_ev=["phase30/kuramoto.py:23-25"], onv="no",
  evidence=["phase30/analysis1_K_sweep.py:102-118"] + kev,
  notes=("each oscillator spikes at every 2pi phase wrap: a pure periodic spiker at K=0 (kuramoto.py:24-25). "
         "Run in the claim's script; the verdict uses only rate (rates) from these trains, not their classify output. "
         + NQ_NOTE))
R(c, KPATH + " -> rate_matched_poisson_surrogate -> parallel_classify -> classify -> joint_q_profile -> fano_curve",
  "rate-matched Poisson surrogate per oscillator", "phase30/kuramoto.py:rate_matched_poisson_surrogate(sim, seed) "
  "(uniform in [0, 1000 s], count ~ Poisson(rate*duration), rng seed+999)", "generator",
  "as per-oscillator real", n=None, n_range=rng_([30, 3000], 30),
  n_varies_over="per oscillator (n_events 10-11,449) and per q band",
  n_evidence=["data/phase30_results/analysis1_per_oscillator_surrogate.parquet:n_events (10-11449)",
              "phase30/kuramoto.py:231-252"],
  rigidity="NONRIGID:Poisson surrogate generator (sorted uniform times)", rig_ev=["phase30/kuramoto.py:231-252"],
  onv="no", evidence=["phase30/analysis1_K_sweep.py:120-134"] + kev,
  notes="not on the Q3 verdict. " + NQ_NOTE)
R(c, KPATH + " -> stationarity.classify_in_windows(agg, n_windows=4 or 10) -> classify(sub - t0) -> joint_q_profile "
  "-> fano_curve", "aggregate spike train, time windows", "phase30/kuramoto.py:simulate(...) aggregate", "generator",
  "events split into equal windows of (T_sim-T_transient)/n_win = 250 s or 100 s measured from t=0 although spike "
  "times run 200-1200 s (window edges do not cover [1000,1200] and the first windows hold <=50 s or nothing); "
  "then unit_mean unfold with cap", n=None, n_range=rng_([1501, 1512], 30),
  n_varies_over="per window and per q band (windows with > 3000 events cap to ~1501-1512)",
  n_evidence=["phase30/stationarity.py:38-65", "phase30/analysis1_K_sweep.py:151-158"],
  rigidity="UNCLEAR", rig_ev=[], onv="no", evidence=["phase30/stationarity.py:38-70"] + kev,
  notes="stationarity columns only (stat_*); not on the verdict. " + NQ_NOTE)

# ═════════ LFN_ZEROS_NULL_BEYOND_RMT and P34AD (34c panels) ═════════
panels = [  # label, n_events, n_used (surveys.json), windows n_events, source text, rigidity note
    ("zeta-low-height-bulk", 10000, 1668, [999, 1001], "data/odlyzko_zeros6.txt first 10,000 zeros (heights ~14-~9,878)",
     "phase34c/run_surveys.py:57-58,61"),
    ("zeta-mid-height-1e5-to-2e5", 100000, 1517, [9999, 10001], "data/odlyzko_zeros6.txt zeros index 100,000-199,999",
     "phase34c/run_surveys.py:57,59,62"),
    ("dirichlet-real-Sp", 18993, 1584, [614, 2201], "data/dirichlet_zeros.json real primitive characters, pooled",
     "phase34c/run_surveys.py:66-76"),
    ("dirichlet-complex-U", 117117, 1503, [4854, 12837], "data/dirichlet_zeros.json complex primitive characters, pooled",
     "phase34c/run_surveys.py:66-77"),
    ("ec-root-plus-SO-even", 134848, 1517, [7737, 14209], "data/lmfdb_zeros.json EC curves with root number +1, pooled",
     "phase34c/run_surveys.py:80-90"),
    ("ec-root-minus-SO-odd", 33534, 1526, [2535, 3448], "data/lmfdb_zeros.json EC curves with root number -1, pooled",
     "phase34c/run_surveys.py:80-91"),
]
SURV_EV = ["phase34c/survey_engine.py:197-200", "phase34c/survey_engine.py:175-181", "phase34c/survey_engine.py:361-381",
           "phase34c/run_surveys.py:95-117"] + CLS + JQP_CORE


def win_used(lo, hi):
    return [cap_used(lo), cap_used(hi)]


for c in ("LFN_ZEROS_NULL_BEYOND_RMT", "P34AD_ARITH_ORTHOGONAL_SURVEY"):
    for lab, nev, nused, wn, src, sev in panels:
        unf = ("Riemann-Siegel theta/pi + 1 (phase34c/unfolding.py:65-70)" if lab.startswith("zeta") else
               "per-object conductor unfolding (phase34c/unfolding.py:100-118) then pool_unfolded = np.sort(concat) "
               "(phase34c/unfolding.py:138-160)")
        extra = "" if lab.startswith("zeta") else (
            " Pooled object sequences are SORTED together (a superposition of many independent L-function zero "
            "sequences on one axis), not spacing-concatenated.")
        qn = (" EC panels also run a second time as the *_qmax20 robustness panels; nns_reproduction and the "
              "stationarity windows still use Q_MAX=30 there (identical inputs and n)." if lab.startswith("ec") else "")
        R(c, "phase34c/run_surveys.py:main -> run_panel -> nns_reproduction -> ars_classify.classify(unfolded, q_max=30) "
          "-> unfold_unit_mean (cap 1500) -> joint_q_profile -> fano_curve(t_synth)",
          f"{lab} (full panel, NNS reproduction)", src, "data",
          f"{unf}; ars_classify.unfold_unit_mean: positive spacings, stride-decimated, unit mean from 0",
          n=None, n_range=rng_([nused], 30), n_varies_over=f"per q band; n_events_in {nev}, n_events_used {nused}",
          n_evidence=[f"data/phase34c_results/surveys.json:panels.{lab}.nns_reproduction.n_events_used={nused}", sev],
          rigidity="ZETA", rig_ev=[sev], onv="no", evidence=SURV_EV,
          notes=("verdict rests on RF mode-B |a_q| (ramanujan_fourier normalize=True) vs Poisson / beta-Hermite "
                 "surrogates (survey_vs_null), which does not call joint_q_profile; nns_reproduction reads "
                 "primary/rep_med/ks_gue_med only; " + F_UNREAD + "." + extra + qn + " " + NQ_NOTE))
        R(c, "phase34c/run_surveys.py:main -> run_panel -> stationarity_check -> classify_in_windows(n_windows=10) -> "
          "classify(sub - t0) -> joint_q_profile -> fano_curve(t_synth)", f"{lab} (10 stationarity windows)", src,
          "data", f"{unf}; shifted to start at 0, cut into 10 equal-length windows of the unfolded axis, each "
          "unit_mean-unfolded with cap 1500", n=None, n_range=rng_(win_used(*wn), 30),
          n_varies_over=f"per window (window n_events {wn[0]}-{wn[1]} -> n_used {win_used(*wn)[0]}-{win_used(*wn)[1]}) and per q band",
          n_evidence=[f"data/phase34c_results/surveys.json:panels.{lab}.stationarity.per_window[].n_events", sev],
          rigidity="ZETA", rig_ev=[sev], onv="no", evidence=["phase34c/survey_engine.py:175-195"] + SURV_EV,
          notes="stationarity diagnostic only. " + extra + " " + NQ_NOTE)

# prepilot (LFN only: run_prepilot in its refs)
c = "LFN_ZEROS_NULL_BEYOND_RMT"
for beta, N, lab in ((2.0, 5000, "zeta-bulk / zeta-mid-height / dirichlet-complex"), (4.0, 2000, "dirichlet-real"),
                     (1.0, 5000, "ec-root-plus"), (1.0, 2000, "ec-root-minus")):
    kept = N - 2 * int(N * 0.075)
    nu = cap_used(kept)
    R(c, "phase34c/run_prepilot.py:main -> ars_classify.classify(unfolded, q_max=30) -> unfold_unit_mean -> "
      "joint_q_profile -> fano_curve(t_synth)", f"beta-Hermite right-null surrogate beta={beta:g}, N={N} ({lab})",
      f"phase34c/rmt_sampler.py:sample_rmt_unfolded(N={N}, beta={beta:g}, rng=default_rng(s)), s = 0,1,2",
      "generator", f"7.5% edge exclusion each side ({kept} eigenvalues), Wigner-semicircle unfolding; then "
      f"ars_classify.unfold_unit_mean (stride cap 1500 -> n_used {nu})", n=None, n_range=rng_([nu], 30),
      n_varies_over=f"per q band; n_events_used {nu} per surrogate (3 seeds)",
      n_evidence=["phase34c/run_prepilot.py:47-54", "phase34c/rmt_sampler.py:94-114", "phase22a/ars_classify.py:46-47"],
      rigidity="RMT", rig_ev=["phase34c/rmt_sampler.py:36-64"], onv="no",
      evidence=["phase34c/run_prepilot.py:66-80"] + CLS + JQP_CORE,
      notes=("pre-pilot adequacy reads modal primary (rep_int quadrants) only. n_used from the cap rule on "
             f"{kept} events (no eigenvalue falls outside the semicircle after the edge cut). " + NQ_NOTE))

# 34d seed replicates (P34AD only)
c = "P34AD_ARITH_ORTHOGONAL_SURVEY"
for sub, Nf, Ns, sec, gen in (("gaussian", 78351, 62680, "pi/2", "phase34d gaussian_primes.gaussian_prime_angles(1e6, both_ideals=True)"),
                              ("eisenstein", 78463, 62770, "pi/3", "phase34d eisenstein_primes.eisenstein_prime_angles(1e6, both_factors=True)")):
    nu = cap_used(Ns)
    R(c, "phase34d/run_amendments.py:main -> run_seed_replicate_nns -> seed_replicate_nns -> ars_classify.classify("
      "unfolded, q_max=30) -> unfold_unit_mean -> joint_q_profile -> fano_curve(t_synth)",
      f"{sub} prime angles, X=1e6, 20 x 80% subsamples", gen + " (computed by sieve, not a data file)", "generator",
      f"random 80% subsample (rng seeds 0-19) of the {Nf} angles, sorted, scaled by N_sub/sector ({sec}) (Hecke "
      f"uniform density), then ars_classify.unfold_unit_mean (cap 1500 -> n_used ~{nu})", n=None,
      n_range=rng_([nu], 30), n_varies_over=f"per q band; N_sub {Ns} -> n_events_used ~{nu} per seed",
      n_evidence=[f"data/phase34d_results/nns_seed_replicates.json:{sub}.N_full={Nf},N_sub={Ns}",
                  "phase34d/run_amendments.py:166-177", "phase22a/ars_classify.py:46-47"],
      rigidity="SUBPOISSON:Rudnick-Waxman prime-angle arc-count variance with a saturation deficit below Poisson (34d record)",
      rig_ev=["EPISTEMIC_STATE.md:1457-1460"], onv="no",
      evidence=["phase34d/run_amendments.py:156-200", "phase34d/run_amendments.py:204-221"] + CLS + JQP_CORE,
      notes=("'BL-bulk' = modal primary over the 20 seeds (rep_int quadrants); " + F_UNREAD + ". n_used from the cap "
             "rule assuming no tied angles. " + NQ_NOTE))
R(c, "(not reached through this claim's fano refs) phase34a/run_nns_classify.py, phase34b/run_nns_classify.py",
  "34a/34b NNS classify runs", "see MERTENS_NULL_ORTHO / LIOUVILLE_NULL_ORTHO rows", "none",
  "not run on the claim's traced path", n=None, n_range=None, n_varies_over=None, n_evidence=[],
  rigidity="NONRIGID:record measures Mertens/Liouville sign changes as clustered",
  rig_ev=["RESULTS.md:9912", "RESULTS.md:959"], onv="no", evidence=["phase34a/run_nns_classify.py:93-102",
  "phase34b/run_nns_classify.py:98-101"],
  notes=("the claim's 34a/34b orthogonal channels use phase34a/fast_rf.py (no fano_curve); the separate NNS-classify "
         "scripts are not in this claim's dependency rows; their inputs and n are given under MERTENS_NULL_ORTHO "
         "and LIOUVILLE_NULL_ORTHO."))

# ═════════ LIOUVILLE_NULL_ORTHO ═════════
c = "LIOUVILLE_NULL_ORTHO"
LP = ("phase34b/run_nns_classify.py:main -> classify_subset -> ars_classify.classify(events, q_max=30) -> "
      "unfold_unit_mean -> joint_q_profile -> fano_curve(t_synth)")
LEV = ["phase34b/run_nns_classify.py:73-101", "phase34b/run_nns_classify.py:41-70"] + CLS + JQP_CORE
LSRC = ("data/phase34b_results/liouville_signchanges_N1000000000.npz (phase34b/liouville_events.py:load_or_compute(1e9))")
LRIG = "NONRIGID:record measures Liouville/Mertens sign-change positions as clustered"
LREV = ["RESULTS.md:9912"]
LNOTE = ("verdict reads fast_rf_indicator |a_q| vs the random-walk / Poisson nulls (phase34a/fast_rf.py), not this "
         "classify; the NNS run is a side reading (BL); " + F_UNREAD + ". ")
R(c, LP, "Liouville sign changes, full 133 (n=3 + Tanaka cluster)", LSRC, "data",
  "unit_mean unfold of 132 gaps: the 3 -> 906,150,257 gap is ~132 mean gaps, so the unfolded sequence is 0, ~132, "
  "then 131 events packed within ~0.05 above it", n=None, n_values=sorted({131 * len(coprimes(q, 30)) for q in range(1, 31)}),
  n_range=[131 * 8, 131 * 30], n_varies_over="per q band: n_q = c(q)*131 exactly (only t=0 lies below q/a<=30)",
  n_evidence=["data/phase34b_results/nns_classify.json:full_133.n_events_used=133", "phase34b/run_nns_classify.py:99"],
  rigidity=LRIG, rig_ev=LREV, onv="no", evidence=LEV,
  notes=LNOTE + "c(q) = #a<=30 coprime to q (8..30); n_q = 131*c(q) for every band. " + NQ_NOTE)
for lab, n, line in (("cluster_132", 132, 98), ("sub_low (first sub-cluster)", 91, 100), ("sub_high (second sub-cluster)", 41, 101)):
    key = lab.split(" ")[0]
    R(c, LP, f"Liouville sign changes, {lab}", LSRC, "data",
      "cluster [906150257, 906488081] (sub-clusters split at the largest gap > 1000); unit_mean unfold (no cap)",
      n=None, n_range=rng_([n], 30), n_varies_over=f"per q band; n_events_used {n}",
      n_evidence=[f"data/phase34b_results/nns_classify.json:{key}.n_events_used={n}", f"phase34b/run_nns_classify.py:{line}"],
      rigidity=LRIG, rig_ev=LREV, onv="no", evidence=LEV, notes=LNOTE + NQ_NOTE)

# ═════════ MERTENS_NULL_ORTHO ═════════
c = "MERTENS_NULL_ORTHO"
MP = ("phase34a/run_nns_classify.py:main -> classify_subset -> ars_classify.classify(events, q_max=30) -> "
      "unfold_unit_mean (cap 1500) -> joint_q_profile -> fano_curve(t_synth)")
MSRC = "data/phase34a_results/mertens_signchanges_N10000000.npz (phase34a/mertens_events.py:load_or_compute(1e7))"
for lab, nin, nu, line, role in (("full", 3866, 1934, 93, "the claim's BL 30/30, ks_gue_med 0.904 row"),
                                 ("dense_1_to_4e6", 3016, 1509, "97-98", "sub-window run in the same script"),
                                 ("tail_5e6_to_1e7", 813, 813, "101-102", "sub-window run in the same script")):
    R(c, MP, f"Mertens sign changes, {lab}", MSRC, "data",
      "integer sign-change positions of M(x), x <= 1e7; unit_mean unfold with stride cap 1500", n=None,
      n_range=rng_([nu], 30), n_varies_over=f"per q band; n_events_in {nin}, n_events_used {nu}",
      n_evidence=[f"data/phase34a_results/nns_classify.json:{lab}.n_events_used={nu}", f"phase34a/run_nns_classify.py:{line}"],
      rigidity="NONRIGID:record measures Mertens sign-change positions as clustered",
      rig_ev=["RESULTS.md:9912", "RESULTS.md:959"], onv="no",
      evidence=["phase34a/run_nns_classify.py:81-102"] + CLS + JQP_CORE,
      notes=(f"{role}. NNS verdict (i) reads modal quadrant (rep_int_q) and ks_gue_med; channel (ii) uses fast_rf; "
             + F_UNREAD + ". " + NQ_NOTE))

# ═════════ LLM_ATTN_TARGET_JUMPS_ARCH_DESCRIPTOR ═════════
c = "LLM_ATTN_TARGET_JUMPS_ARCH_DESCRIPTOR"
LLP = ("run_phase17_extractor_arch_matrix.py:main -> run_architecture_extractors -> extract_attention_target_jumps "
       "-> joint_q_profile(events, q_max=30, min_events_per_q=30) -> fano_curve(t_synth)")
LLEV = ["run_phase17_extractor_arch_matrix.py:101-170", "llm_extractors.py:72-88"] + JQP_CORE
LLNOTE = ("verdict = median rep_int_q over well bands; " + F_UNREAD + ". Events are integer query positions "
          "(1..T-1, T <= 1024 tokens of llm_cascade.NATURAL_TEXT) passed RAW (no unfolding); grid estimate uses "
          "mean spacing 1024/N. ")
for arch, N in (("Qwen2.5-3B", 139), ("Phi-3-mini-4k-instruct", 55)):
    R(c, LLP, f"attention_target_jumps events, {arch}", f"HF model {arch} forward pass on llm_cascade.NATURAL_TEXT "
      "(max_seq_len 1024, fp16, eager attention); last-layer mean-over-heads argmax target jumps >= 16 tokens",
      "derived", "event = query index where |diff(argmax target)| >= 16; raw integer positions to joint_q_profile",
      n=None, n_range=rng_([N], 30, 1024 / N, 1024 / N), n_varies_over=f"per q band; N = {N} events",
      n_evidence=[f"data/phase17_extractor_arch_sigma.parquet:{arch}/attention_target_jumps.n={N}"],
      rigidity="UNCLEAR", rig_ev=[], onv="no", evidence=LLEV, notes=LLNOTE + NQ_NOTE)
R(c, LLP, "attention_target_jumps events, TinyLlama-1.1B-Chat / Mistral-7B-v0.1",
  "same extractor on the other two architectures", "derived", "N = 2 / 8 < 50: joint_q_profile skipped",
  n=None, n_range=None, n_varies_over=None,
  n_evidence=["data/phase17_extractor_arch_sigma.parquet (n=2, n=8)", "run_phase17_extractor_arch_matrix.py:147-158"],
  rigidity="UNCLEAR", rig_ev=[], onv="no", evidence=["run_phase17_extractor_arch_matrix.py:147-158"],
  notes="not run: underpowered branch returns before joint_q_profile, so fano_curve is never called for these.")
R(c, "run_phase17_extractor_arch_matrix.py:main -> run_architecture_extractors (other 6 extractors) -> "
  "joint_q_profile(events, q_max=30) -> fano_curve(t_synth)",
  "other extractors in the same run (residual_norm_peaks, attention_entropy_peaks, layer_kl_divergence_events, "
  "attention_sink_events, attention_argmax_sink, attention_multi_head_sink_consensus) x 4 architectures",
  "llm_extractors.py LLM_EXTRACTORS on the same cascades", "derived",
  "raw event positions (token indices) to joint_q_profile when N >= 50", n=None,
  n_values=[51, 55, 60, 65, 69, 87, 122, 127, 133, 134, 186, 216, 270, 280, 445, 447, 459, 464],
  n_range=rng_([51, 464], 30, 2.2, 2.2), n_varies_over="per (architecture, extractor) N (51-464 events) and per q band; "
  "n_values lists the input N of each run with N >= 50",
  n_evidence=["data/phase17_extractor_arch_sigma.parquet:n"], rigidity="UNCLEAR", rig_ev=[], onv="no",
  evidence=["run_phase17_extractor_arch_matrix.py:73-82", "run_phase17_extractor_arch_matrix.py:131-170"] + JQP_CORE,
  notes="not the claim's statistic (the claim is target_jumps only); same run. n_range is a rough grid estimate. " + NQ_NOTE)
R(c, "run_phase17_extractor_arch_matrix.py:main -> run_synthetic_control(sigma) -> joint_q_profile(t, q_max=30) -> "
  "fano_curve(t_synth)", "synthetic uniform_jitter controls sigma = 0.10, 0.15",
  "field_generator.generate('uniform_jitter', sigma, n_events=1000, seed=0) -> signal_gen.make_uniform_jitter",
  "generator", "raw times t_n = n + sigma*N(0,1), n=1..1000", n=None, n_range=rng_([1000], 30, 1.0, 1.0),
  n_varies_over="per q band (input N = 1000)", n_evidence=["run_phase17_extractor_arch_matrix.py:56", "run_phase17_extractor_arch_matrix.py:85-88",
  "data/phase17_extractor_arch_sigma.parquet:synthetic rows n=1000"],
  rigidity="LATTICE", rig_ev=["signal_gen.py:195-208"], onv="no",
  evidence=["run_phase17_extractor_arch_matrix.py:85-99", "run_phase17_extractor_arch_matrix.py:265-276"] + JQP_CORE,
  notes=("gate of the run (abort if sigma-hat off by > 0.02); input N = 1000 events per control. " + NQ_NOTE))

# ═════════ NANOGRAV_STRUCTURAL_MISMATCH ═════════
c = "NANOGRAV_STRUCTURAL_MISMATCH"
NP = "phase33a/pilot_ars_runs.py:main -> run_one -> joint_q_profile(events, q_max=30) -> fano_curve(t_synth)"
NEV = ["phase33a/pilot_ars_runs.py:44", "phase33a/pilot_ars_runs.py:55-80", "phase33a/pilot_ars_runs.py:110-140"] + JQP_CORE
NNOTE = ("run status unclear: the script's output data/phase33a_results/pilot_classifications.parquet is listed in "
         "PHASE33A_FINDINGS.md:368-370 but absent from the live tree, and the findings (data/phase33a_results/"
         "PHASE33A_FINDINGS.md:123-127) say joint_q_profile hit floating-point/memory pathology on these spans and "
         "was bypassed. The claim's numbers come from pilot_direct_stats.py, which never calls fano_curve. Input is "
         "RAW seconds since the first TOA (no unfolding), so only TOAs within q/a <= 30 s of the first are trimmed. ")
R(c, NP, "NANOGrav raw TOAs (mode A), 5 pulsars", "data/phase33a_results/{B1855+09,J0030+0451,J0613-0200,"
  "J1909-3744,J0740+6620}.feather column 'toas' (seconds)", "data",
  "random subsample to 3000 TOAs (rng seed 0; every pulsar has 7,758-35,037 TOAs), sorted, minus the first",
  n=None, n_range=rng_([3000], 30, 0.0, 1e5), n_varies_over="per q band; N = 3000 per pulsar",
  n_evidence=["phase33a/pilot_ars_runs.py:116-120", "data/phase33a_results/pilot_direct_stats.parquet:n_events (raw 7758-35037)"],
  rigidity="NONRIGID:record measures raw TOAs as strongly clustered (CV 9.7-14.7, mass<0.3 96-98%)",
  rig_ev=["RESULTS.md:7737", "RESULTS.md:10448"], onv="no", evidence=NEV,
  notes=NNOTE + "n_q ~ c(q)*(N-2) minus TOAs within 30 s of the first. " + NQ_NOTE)
R(c, NP, "NANOGrav epoch-collapsed TOAs (mode B), 5 pulsars", "same feathers", "data",
  "epoch_collapse: keep the first TOA of each group separated by > 3600 s; minus the first", n=None,
  n_values=[147, 289, 331, 572, 294], n_range=rng_([147, 572], 30, 0.0, 1e5),
  n_varies_over="per pulsar (N = 147, 289, 331, 572, 294 for B1855+09, J0030+0451, J0613-0200, J1909-3744, J0740+6620) "
  "and per q band; n_values are input N",
  n_evidence=["data/phase33a_results/pilot_direct_stats.parquet:n_events (epoch_collapsed rows)",
              "phase33a/pilot_ars_runs.py:138"],
  rigidity="NONRIGID:record measures epoch-collapsed TOAs as super-Poissonian (CV 1.2-2.5)",
  rig_ev=["RESULTS.md:7743", "RESULTS.md:10453"], onv="no", evidence=NEV,
  notes=NNOTE + "Epoch counts read from the direct-stats parquet, which uses the same epoch_collapse rule. " + NQ_NOTE)
R(c, NP, "uniform rate-matched surrogates (2 seeds per pulsar x mode)",
  "phase33a/pilot_ars_runs.py:run_one: np.sort(default_rng(20260511+seed).uniform(0, dur, size=n))", "generator",
  "n iid uniform times on [0, duration]", n=None, n_range=rng_([147, 3000], 30, 0.0, 1e5),
  n_varies_over="matches the real stream's N (3000 raw; 147-572 epoch) and per q band",
  n_evidence=["phase33a/pilot_ars_runs.py:76-79"],
  rigidity="NONRIGID:uniform Poisson surrogate generator", rig_ev=["phase33a/pilot_ars_runs.py:76-79"], onv="no",
  evidence=NEV, notes=NNOTE + NQ_NOTE)

# ═════════ NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN ═════════
c = "NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN"
GEV = ["phase23/run_phase23_targeted.py:70-73", "phase23/run_phase23_targeted.py:78-87",
       "phase23/run_phase23_targeted.py:90-126", "phase23/run_phase23_targeted.py:142-177"] + JQP_CORE
GPRE = ("events in [26, 30) s split by detector x energy band (phase26/energy_binning.assign_bands_to_events; cells "
        "with < 100 events skipped); 100 ms sub-windows; us -> s; phase23 unfold_unit_mean (cap 5000, not binding); "
        "classify only when >= 30 events")
R(c, "phase26/per_cell_classify.py:main -> per_cell_classify -> phase23 trajectory_classify -> _classify_one_subwindow "
  "-> classify_subwindow -> joint_q_profile(ev_unit, q_max=50) -> fano_curve(t_synth)",
  "GRB 230307A photon events per (detector, energy band) cell, 100 ms sub-windows",
  "data/phase21_grb_panel/GRB230307A.parquet (time_us, detector, energy)", "data", GPRE, n=None,
  n_range=rng_([30, 289], 50), n_varies_over="per sub-window (n_events 30-289 in the 2,088 well sub-windows of 96 cells) and per q band",
  n_evidence=["data/phase26_results/per_cell_subwindow_classifications.parquet:n_events (2-289; >=30 where classified)"],
  rigidity="UNCLEAR", rig_ev=[], onv="no", evidence=["phase26/per_cell_classify.py:44-120"] + GEV,
  notes=("verdict = per-cell fraction of sub-windows whose modal quadrant is TR (rep_int_q axis), real vs surrogate; "
         + F_UNREAD + ". q_max = 50 (run_phase23_targeted.py:71; its docstring still says 30). " + NQ_NOTE))
R(c, "phase26/per_cell_surrogate.py:main -> per_cell_surrogate -> lightcurve_modulated_poisson -> trajectory_classify "
  "-> classify_subwindow -> joint_q_profile(q_max=50) -> fano_curve(t_synth)",
  "lightcurve-modulated Poisson surrogate per cell (5 seeds)",
  "lightcurve_modulated_surrogate.py:lightcurve_modulated_poisson(ev_us, bin_us=1000, smoothing_window=21, "
  "rng=default_rng(1e6 + 100*seed + 11*ord(detector[0]) + band))", "generator",
  "inhomogeneous Poisson at the cell's smoothed 1 ms lightcurve; then the same sub-window machinery", n=None,
  n_range=None, n_varies_over="per sub-window and per q band",
  n_evidence=["data/phase26_results/per_cell_surrogate_seeds.parquet:n_events (cell totals 427-6298)"],
  rigidity="NONRIGID:inhomogeneous Poisson surrogate generator", rig_ev=["phase26/per_cell_surrogate.py:85-90"],
  onv="no", evidence=["phase26/per_cell_surrogate.py:46-112"] + GEV,
  notes=("per-sub-window counts of the surrogate are not recorded (only cell totals 427-6298 over 40 sub-windows); "
         "expected to track the real cell's 30-289 range since the rate profile is preserved. " + NQ_NOTE))

# ═════════ NT_INSTRUMENT_VALIDATION ═════════
c = "NT_INSTRUMENT_VALIDATION"
P15 = ("run_phase15_cross_signal.py:main -> loader() -> joint_q_profile(t_k, q_max=200, min_events_per_q=30) -> "
       "fano_curve(t_synth)")
P15EV = ["run_phase15_cross_signal.py:39-48", "run_phase15_cross_signal.py:207-230"] + JQP_CORE
P15NOTE = ("quoted statistics are medians of ks_gue_q / rep_int_q; " + F_UNREAD + ". n_range is exact from the record: "
           "pooled_sp.size = n_events_q - c(q) (all c(q) coprime numerators contribute). ")
p15 = [  # name, N, src, kind, prep, n_range from record, rig, rig_ev, extra
    ("zeta_first_2000", 2000, "data/odlyzko_zeros6.txt first 2000 zeros (run_phase15_cross_signal.py:load_zeta_low)",
     "data", "(z/2pi)log(max(z/2pi e,1)) + 7/8; raw unfolded values to joint_q_profile", [107585, 399799], "ZETA",
     ["run_phase15_cross_signal.py:load_zeta_low"],
     "data/phase15_zeta_joint.parquet (the RESULTS.md:2392 citation; no writer at the pin) has the same per-band n "
     "(n_events_q 399999 at q=1; pooled 107585-399799)."),
    ("zeta_high_~1M", 2000, "data/odlyzko_zeros6.txt last 2000 zeros (heights ~1.1e6)", "data", "same unfolding",
     [107946, 399800], "ZETA", ["run_phase15_cross_signal.py:load_zeta_high"], ""),
    ("lmfdb_EC_pool", 10000, "data/lmfdb_zeros.json, 87 curves", "data",
     "per-curve conductor unfold, spacings / their mean, concatenated, cumsum, first 10,000", [539674, 1999800], "ZETA",
     ["run_phase15_cross_signal.py:load_lmfdb_pool"], ""),
    ("dirichlet_pool", 10000, "data/dirichlet_zeros.json", "data", "as lmfdb_EC_pool", [539606, 1999799], "ZETA",
     ["run_phase15_cross_signal.py:load_dirichlet_pool"], ""),
    ("primes_le_10^6", 2000, "sieve of Eratosthenes to 1e6 (run_phase15_cross_signal.py:load_primes)", "generator",
     "p / log p, every 39th, first 2000", [107924, 399800], "UNCLEAR", [], ""),
    ("twin_primes_le_10^7", 2000, "sieve to 1e7, lower twin primes (load_twin_primes)", "generator",
     "p / log p, every 29th, first 2000", [107928, 399800], "UNCLEAR", [], ""),
    ("fungal_pool", 1470, "Adamatzky fungal CSVs under run_fungal_nns.FUNGI_ROOT (spikes re-detected)", "data",
     "per channel ISIs / mean, concatenated, cumsum, stride subsample", [79115, 293800], "UNCLEAR", [],
     "N = 1470 (n_events_q 294000 at q=1)."),
    ("earthquakes_M45", 2000, "data/usgs_M45_5yr.csv", "data", "inter-event diffs / mean, cumsum, every k-th to 2000",
     [107882, 399791], "NONRIGID:record measures earthquake clustering (R2 > 1 everywhere)", ["RESULTS.md:952-953"], ""),
    ("solar_flares_MX", 2000, "data/solar_flares_plutino_1986_2023.csv (M and X class)", "data",
     "inter-event diffs / mean, cumsum, subsample to 2000", [107882, 399799], "UNCLEAR", [], ""),
    ("binance_BTCUSDT_d1", 2000, "data/binance/spot/daily/trades/BTCUSDT/BTCUSDT-trades-2024-01-*.csv (first day file)",
     "data", "trade times in s minus first, every k-th to 2000", [107886, 399600], "UNCLEAR", [], ""),
]
for name, N, src, kind, prep, nr, rig, rev, extra in p15:
    nt = name in ("zeta_first_2000", "zeta_high_~1M", "lmfdb_EC_pool", "dirichlet_pool", "primes_le_10^6",
                  "twin_primes_le_10^7")
    R(c, P15, f"{name} (Phase 15 cross-signal)", src, kind, prep, n=None, n_range=nr,
      n_varies_over=f"per q band (q=1..200); input N = {N}",
      n_evidence=[f"data/phase15_cross_signal_joint.parquet:signal_class={name}:n_events_q - n_pq_bands",
                  "run_phase15_cross_signal.py:39-48"],
      rigidity=rig, rig_ev=rev, onv="no", evidence=P15EV,
      notes=(("" if nt else "same run, not part of this NT claim. ") + P15NOTE + extra + " " + NQ_NOTE).strip())
P17 = ("run_phase17_real_signal_recovery.py:main -> loader() -> joint_q_profile(t_k, q_max=30, min_events_per_q=30) -> "
       "fano_curve(t_synth); then bulk_recovery.recover_uniform_jitter_sigma(j)")
P17EV = ["run_phase17_real_signal_recovery.py:39-41", "run_phase17_real_signal_recovery.py:134-144",
         "run_phase17_real_signal_recovery.py:154-180"] + JQP_CORE
p17 = [
    ("zeta_first_2000 (label; loads 1000 zeros)", 1000, "data/odlyzko_zeros6.txt max_rows=N_TARGET=1000", "data",
     "(z/2pi)log(max(z/2pi e,1)) + 7/8", 0.875, 1.0, "ZETA", ["run_phase17_real_signal_recovery.py:72-74"],
     "label says 2000 but N_TARGET = 1000 zeros are loaded."),
    ("primes_le_10^6", 1000, "sieve to 1e6 (run_phase17_real_signal_recovery.py:load_primes)", "generator",
     "p / log p, every 78th (78,498 primes), first 1000", 2.885, 72.0, "UNCLEAR", [], "sigma-hat for primes."),
    ("twin_primes_le_10^7", 1000, "sieve to 1e7, lower twin primes (load_twin_primes)", "generator",
     "p / log p, every 58th, first 1000", 2.73, 60.0, "UNCLEAR", [], "sigma-hat for twin primes."),
    ("synthetic_uniform_0.10/0.15/0.20", 1000, "field_generator.generate('uniform_jitter', sigma, n_events=1000, seed=0)",
     "generator", "raw t_n = n + sigma*N(0,1)", 1.0, 1.0, "LATTICE", ["signal_gen.py:195-208"], "calibration controls."),
    ("quantized_periodic", 1000, "run_phase17_real_signal_recovery.py:gen_quantized_periodic(seed=0)", "generator",
     "arange(1,1001) + 0.10*N(0,1), sorted", 1.0, 1.0, "LATTICE", ["run_phase17_real_signal_recovery.py:110-115"],
     "same run, not part of this claim."),
    ("tokenization_rhythm", 1000, "Qwen2.5-3B tokenizer offsets on 2000 random words (gen_tokenization_rhythm)",
     "generator", "token end character positions, stride subsample to 1000", 6.0, 6.0, "UNCLEAR", [],
     "same run, not part of this claim; grid estimate uses spacing ~6 characters."),
    ("llm_residual_norm_peaks", 122, "Qwen2.5-3B forward pass on llm_cascade.NATURAL_TEXT, extract_residual_norm_peaks",
     "derived", "raw token positions", 8.4, 8.4, "UNCLEAR", [], "same run, not part of this claim; N = 122."),
]
for name, N, src, kind, prep, st, sp, rig, rev, extra in p17:
    nt = not any(k in name for k in ("quantized", "tokenization", "llm_"))
    R(c, P17, f"{name} (Phase 17 sigma-hat recovery)", src, kind, prep + "; raw values to joint_q_profile",
      n=None, n_range=rng_([N], 30, st, sp), n_varies_over=f"per q band; input N = {N}",
      n_evidence=[f"data/phase17_real_signal_recovery.parquet:signal n={N}", "run_phase17_real_signal_recovery.py:39"],
      rigidity=rig, rig_ev=rev, onv="no", evidence=P17EV,
      notes=((extra + " ") + "sigma-hat inverts the Phase 15 calibrator rep_int_q(sigma) curve (bulk_recovery.py has no "
             "F_T/fano reference); " + F_UNREAD + ". " + NQ_NOTE))

# ═════════ P32B_SESSION_INDEPENDENT_AXES ═════════
c = "P32B_SESSION_INDEPENDENT_AXES"
R(c, "phase24/run_per_session_h1.py:main -> process_session -> pool.imap(phase24/run_h1._classify_one) -> "
  "ars_classify.classify(sp, q_max=30) -> unfold_unit_mean (cap 1500) -> joint_q_profile -> fano_curve(t_synth)",
  "Allen Neuropixels units, drifting-grating spikes concatenated per unit",
  "$HOME/fmexplorer/allen_cache/session_<id>/session_<id>.nwb via phase24/loader.py:AllenRecording."
  "concatenated_spikes_drifting(uid) (all presentations, gap 0)", "data",
  "per presentation: spikes in [start, stop) re-zeroed and abutted; units with < 400 spikes skipped; unit_mean "
  "unfold (positive spacings, stride cap 1500)", n=None, n_range=rng_([407, 2981], 30),
  n_varies_over=("per unit (n_events_used 407-2981 over the 465 units of the 6 verdict sessions 732592105, 755434585, "
                 "760693773, 762602078, 791319847, 797828357; 400-2988 over all 12 sessions the script runs) and per q band"),
  n_evidence=["data/phase24_results/per_session_h1_ars.parquet:n_events_used", "phase24/run_h1.py:49",
              "phase32b/cross_engine_correlation.py:161-170"],
  rigidity="UNCLEAR", rig_ev=[], onv="no",
  evidence=["phase24/run_h1.py:57-69", "phase24/loader.py:104-123", "phase32b/cross_engine_correlation.py:125-158"]
  + CLS + JQP_CORE,
  notes=("verdict = Spearman across sessions of per-session rho(f1_f0_pref, rep_med) vs mean per-window z(p=7); "
         "rep_med = median rep_int_q; the p=7 side is padic_amplitude_v4 (no fano_curve); " + F_UNREAD + ". "
         "Allen units have no recorded class measurement in this path. " + NQ_NOTE))

# ═════════ P34E_SARNAK_ANOMALY_REPLICATED ═════════
c = "P34E_SARNAK_ANOMALY_REPLICATED"
lev = [(91, 1317, 1053), (95, 1303, 1042), (85, 1200, 960), (77, 1156, 924), (93, 1090, 872), (87, 1043, 834)]
EP = ("phase34e/run_nns_classification.py:main -> run_level(N) -> ars_classify.classify(x, q_max=30) -> "
      "unfold_unit_mean -> joint_q_profile -> fano_curve(t_synth)")
EEV = ["phase34e/run_nns_classification.py:52-93"] + CLS + JQP_CORE
MRIG = "UNCLEAR"
MNOTE = ("Maass Laplace spectral parameters of Gamma0(N): not L-function zeros; the record reads them Poisson-like "
         "(BL) but no super-Poissonian measurement is cited. Test 1 verdict = modal quadrant (rep_int_q); " + F_UNREAD + ". ")
R(c, EP + " (full level)", "Maass spectral parameters, 6 squarefree levels, full data",
  "phase34e/maass_loader.py:load_eigenvalues_at_level(N) (Seymour-Howell Zenodo rigorous spectral parameters), "
  "N in {91,95,85,77,93,87}", "data", "Weyl unfolding x = ([SL2Z:Gamma0(N)]/12) r^2 (maass_loader.unfold_gamma0); "
  "then unit_mean unfold (no cap: N < 1500)", n=None, n_values=[1317, 1303, 1200, 1156, 1090, 1043],
  n_range=rng_([1043, 1317], 30), n_varies_over="per level (n_events_used = n_values) and per q band",
  n_evidence=["data/phase34e_results/nns_classification.json:results.level_*.full_n_classification.n_events_used"],
  rigidity=MRIG, rig_ev=[], onv="no", evidence=EEV, notes=MNOTE + NQ_NOTE)
R(c, EP + " (20 subsample seeds)", "Maass spectral parameters, 20 x 80% subsamples per level",
  "same source", "data", "random 80% subsample without replacement (rng seeds 0-19), sorted, unit_mean unfold",
  n=None, n_values=[1053, 1042, 960, 924, 872, 834], n_range=rng_([834, 1053], 30),
  n_varies_over="per level (N_sub = n_values, 20 seeds each) and per q band",
  n_evidence=["data/phase34e_results/nns_classification.json:results.level_*.seed_replicate.N_sub"],
  rigidity=MRIG, rig_ev=[], onv="no", evidence=EEV, notes=MNOTE + NQ_NOTE)
FP = ("phase34f/run_pipeline_validation.py:main -> validate(kind, n=5000) -> synth_weyl_3d -> unfold_bianchi_3d -> "
      "ars_classify.classify(x, q_max=30) -> unfold_unit_mean -> joint_q_profile -> fano_curve(t_synth)")
FEV = ["phase34f/run_pipeline_validation.py:66-134", "phase34c/rmt_sampler.py:94-114"] + CLS + JQP_CORE
synth = [("poisson", 5000, "NONRIGID:Poisson generator (cumsum Exp(1))", ["phase34f/run_pipeline_validation.py:76-78"],
          "cumsum Exp(1) x 5000"),
         ("goe_beta1", 4420, "RMT", ["phase34c/rmt_sampler.py:36-64"],
          "sample_rmt_unfolded(5200, beta=1): 5200 - 2*390 = 4420 bulk eigenvalues (fewer than n=5000), shifted to start at 1"),
         ("berry_robnik_0p3", 4946, "RMT", ["phase34f/run_pipeline_validation.py:87-103"],
          "superposition of 1446 beta=1 bulk eigenvalues (sample_rmt_unfolded(1700)) stretched by 1/0.3 and 3500 "
          "Poisson points stretched by 1/0.7 -> 4946 events")]


def p34f_rows(claim, which):
    path = FP if which == "G" else FP.replace("run_pipeline_validation.py", "run_pipeline_validation_e.py")
    for kind, nin, rig, rev, gen in synth:
        nu = cap_used(nin)
        R(claim, path, f"34f-{which} synthetic 3-D Weyl stream: {kind}",
          f"phase34f/run_pipeline_validation{'_e' if which == 'E' else ''}.py:synth_weyl_3d(5000, vol, '{kind}', seed=0)",
          "generator", f"{gen}; mapped to r via the 3-D Weyl law and unfolded back (unfold_bianchi_3d); "
          f"ars_classify.unfold_unit_mean (cap 1500 -> n_used ~{nu})", n=None, n_range=rng_([nu], 30),
          n_varies_over=f"per q band; {nin} events in -> n_events_used ~{nu}",
          n_evidence=["phase34f/run_pipeline_validation.py:111-118", "phase34c/rmt_sampler.py:111-114",
                      "phase22a/ars_classify.py:46-47"],
          rigidity=rig, rig_ev=rev, onv="no", evidence=FEV,
          notes=("gate reads nns_primary (rep_int quadrant) and fit_rho; " + F_UNREAD + ". Event counts derived from "
                 "the generator code (pipeline_validation.json records only the nominal n=5000). " + NQ_NOTE))


p34f_rows(c, "G")

# ═════════ P34FG_E_BIANCHI_PIPELINES ═════════
c = "P34FG_E_BIANCHI_PIPELINES"
p34f_rows(c, "G")
p34f_rows(c, "E")

# ═════════ P36_TRACK0_REGRESSION_PASS ═════════
c = "P36_TRACK0_REGRESSION_PASS"
TP = ("phase36/track0_regression.py:main -> item1_ids_leg / item2_zoo_gap / item3_nfp -> phase35a/run_35b_diagnostic.py:"
      "cell_row(lam, phi) -> joint_q_profile(np.sort(uf), q_max=30, min_events_per_q=30) -> fano_curve(t_synth)")
TEV = ["phase35a/run_35b_diagnostic.py:44", "phase35a/run_35b_diagnostic.py:50-57", "phase35a/unfold_rotnum.py:32-60", "phase36/track0_regression.py:37-135"] + JQP_CORE
AMRIG = "SUBPOISSON:quasi-periodic (Almost-Mathieu, golden frequency) operator spectrum"
R(c, TP, "Almost-Mathieu cell eigenvalues, lambda-sweep at phi=0",
  "phase35a/unfold_rotnum.py:am_eigs(lam, 2584, phi=0) (golden theta) for lam in {0.5,0.7,0.85,0.95,1.05,1.25,1.5,2.0} "
  "(item1: 0.5; item2: 0.5, 1.5; item3: all 8)", "generator",
  "IDS unfolding by reference-free Sturm rotation number over L_iter = 1e6 sites, x 2584 (unfold_rotnum); sorted "
  "positions to joint_q_profile with no further unfolding", n=None, n_range=rng_([2584], 30),
  n_varies_over="per q band; N = 2584 per cell", n_evidence=["phase35a/run_35b_diagnostic.py:44", "phase35a/unfold_rotnum.py:56-60"],
  rigidity=AMRIG, rig_ev=["phase35a/unfold_rotnum.py:27-35"], onv="no", evidence=TEV,
  notes=("gate items read primary (rep_int quadrant), rep_med (nanmedian rep_int_q) and W1d (unfold_rotnum.spacings, "
         "no fano); " + F_UNREAD + ". Unit-mean positions from ~0 to 2584. " + NQ_NOTE))
R(c, TP, "Almost-Mathieu cell eigenvalues, alpha-null (lambda=1.5, 8 phases)",
  "am_eigs(1.5, 2584, phi) for phi in linspace(0,1,8,endpoint=False) rounded to 4 d.p.", "generator",
  "as above (unfold_rotnum at that phi)", n=None, n_range=rng_([2584], 30), n_varies_over="per q band; N = 2584 per cell",
  n_evidence=["phase35a/run_35b_diagnostic.py:44-48"], rigidity=AMRIG, rig_ev=["phase35a/unfold_rotnum.py:27-35"],
  onv="no", evidence=TEV, notes="item3 null arm. " + NQ_NOTE)

# ═════════ P36_TRACK11_CHIALVO ═════════
c = "P36_TRACK11_CHIALVO"
CP = ("cross_substrate/chialvo_calibrate.py:main -> {run}(...) -> chialvo_trajectory(events) -> per sub-window: "
      "ev_unit = cumsum(sp/sp.mean()) -> joint_q_profile(ev_unit, q_max={q}, min_events_per_q=100) -> fano_curve(t_synth)")
CEV = ["cross_substrate/chialvo_calibrate.py:37-39", "cross_substrate/chialvo_calibrate.py:42-88",
       "cross_substrate/chialvo_run.py:137-187"] + JQP_CORE
CRIG = "LATTICE"
CREV = ["phase36/TRACK1_1_CHIALVO_FINDINGS.md:36-37", "phase36/TRACK1_1_CHIALVO_FINDINGS.md:42-46"]
CNOTE = ("the median-upcrossing timing observable reads clock-like in every regime (record: CV 0.019/0.024, 2-3 "
         "distinct interval values). Banked statements read rep_med / quadrant per sub-window; " + F_UNREAD + ". ")
R(c, CP.format(run="run_detection", q=25), "Chialvo swept-a median-upcrossing events (detection trajectory)",
  "cross_substrate/chialvo_run.py:chialvo_swept_a_events_tagged(A_QUASI, A_CHAOS+0.005, 200000) (b=0.45, k=0.06)",
  "generator", "integer upcrossing indices; 30 equal-span sub-windows; per sub-window positive spacings / mean, cumsum from 0",
  n=None, n_range=rng_([250, 400], 25), n_varies_over="per sub-window (9,308 events / 30 ~ 310 each; exact counts not "
  "recorded) and per q band", n_evidence=["phase36/track1_1_chialvo_results.json:detection.n_events=9308",
  "cross_substrate/chialvo_calibrate.py:37"], rigidity=CRIG, rig_ev=CREV, onv="no",
  evidence=["cross_substrate/chialvo_calibrate.py:120-157"] + CEV,
  notes=CNOTE + "n_range uses an assumed 250-400 events per sub-window. " + NQ_NOTE)
R(c, CP.format(run="run_nfp", q=25), "Chialvo stationary median-upcrossing events (NFP: torus A_QUASI and chaos A_CHAOS)",
  "chialvo_run.py:chialvo_stationary_events(a, 260000) for a in {A_QUASI, A_CHAOS}", "generator",
  "budget pass: first 2584 events in 25 sub-windows (~103 each); extended pass: all events (9,818 quasi / 13,637 chaos) "
  "in 30 sub-windows (~327 / ~455 each); sub-windows with < 100 events skipped", n=None,
  n_range=rng_([100, 460], 25), n_varies_over="per pass, regime, sub-window and q band",
  n_evidence=["phase36/track1_1_chialvo_results.json:nfp_quasi(n_events_total=9818,budget_N=2584,budget_nsub=25)",
              "phase36/track1_1_chialvo_results.json:nfp_chaos(n_events_total=13637)"],
  rigidity=CRIG, rig_ev=CREV, onv="no", evidence=["cross_substrate/chialvo_calibrate.py:159-185"] + CEV,
  notes=CNOTE + NQ_NOTE)
R(c, CP.format(run="run_sensitivity", q=25), "Chialvo swept-a events at n_iter in {2e4,4e4,8e4,1.5e5,3e5}",
  "chialvo_run.py:chialvo_swept_a_events(A_QUASI, A_CHAOS+0.005, n_iter)", "generator",
  "nsub = min(30, max(8, n//100)) sub-windows", n=None, n_range=rng_([100, 470], 25),
  n_varies_over="per n_iter (events 930/1860/3722/6980/13962 in 9/18/30/30/30 sub-windows, ~103-465 each) and per q band",
  n_evidence=["phase36/track1_1_chialvo_results.json:sensitivity.sweep"], rigidity=CRIG, rig_ev=CREV, onv="no",
  evidence=["cross_substrate/chialvo_calibrate.py:188-202"] + CEV, notes=CNOTE + NQ_NOTE)
R(c, CP.format(run="run_qmax_guard", q="25 and 50"), "Chialvo swept-a events, q_max guard",
  "chialvo_run.py:chialvo_swept_a_events(A_QUASI, A_CHAOS+0.005, 200000)", "generator",
  "30 sub-windows, joint_q_profile at q_max 25 and 50", n=None, n_range=rng_([250, 400], 50),
  n_varies_over="per q_max, sub-window and q band (n_range shown for q_max=50; q_max=25 as the detection row)",
  n_evidence=["cross_substrate/chialvo_calibrate.py:205-215"], rigidity=CRIG, rig_ev=CREV, onv="no",
  evidence=["cross_substrate/chialvo_calibrate.py:205-215"] + CEV, notes=CNOTE + NQ_NOTE)
R(c, "no committed generator: the |Delta peak-amplitude| / IEI|Delta x| / y-upcrossing observables of "
  "TRACK1_1_CHIALVO_FINDINGS.md:32-39 are not produced by cross_substrate/chialvo_calibrate.py or any committed file",
  "Chialvo |Delta peak-amplitude| events (the claim's rep_med 0.046 -> 0.342 in-sample; -0.067 oos at (b,k)=(0.35,0.08))",
  "unknown (no committed generator; grep for peak_amp / peak-amplitude in cross_substrate and phase36 finds none)",
  "none", "unknown", n=None, n_range=None, n_varies_over=None,
  n_evidence=["phase36/TRACK1_1_CHIALVO_FINDINGS.md:39", "phase36/TRACK1_1_CHIALVO_FINDINGS.md:52-58"],
  rigidity="UNCLEAR", rig_ev=[], onv="unclear", evidence=["phase36/TRACK1_1_CHIALVO_FINDINGS.md:30-58"],
  notes=("the stated numbers are joint_q_profile rep_med readings on an observable whose code is not committed, so its "
         "input, n and windows cannot be established; F_T is not part of the stated statistic."))

# ═════════ P36_TRACK14_KANEKO_GCM ═════════
c = "P36_TRACK14_KANEKO_GCM"
KP = ("phase36/kaneko_gcm.py:__main__ 'instrument' -> instrument(N, K, Delta) -> per eps: gcm_run -> snapshot_fingerprint "
      "-> per snapshot: circular_gaps -> pos = cumsum([0, g]) -> joint_q_profile(pos, q_max=25, min_events_per_q=100) -> fano_curve(t_synth)")
KEV = ["phase36/kaneko_gcm.py:31-51", "phase36/kaneko_gcm.py:82-116", "phase36/kaneko_gcm.py:156-174"] + JQP_CORE
for lab, N, K, D in (("in-sample", 3000, 0.6, 0.04), ("out-of-sample", 1500, 1.0, 0.06)):
    R(c, KP, f"Kaneko GCM snapshot phase positions ({lab})",
      f"phase36/kaneko_gcm.py:gcm_run(N={N}, K={K}, eps, Delta={D}, n_iter=600, discard=2000, rng=default_rng(1)) "
      "for eps in {0, 0.01, 0.02, 0.03, 0.04, 0.08, 0.2}; snapshot every 20 iterations (30 per eps)", "generator",
      "sorted phases mod 1, circular nearest-neighbour gaps incl. wrap (g > 0), / mean, cumsum from 0 -> N+1 positions",
      n=None, n_range=rng_([N + 1], 25), n_varies_over=f"per q band; {N + 1} positions per snapshot (fewer only if "
      "identical phases give zero gaps)", n_evidence=["phase36/kaneko_gcm.py:105", "phase36/kaneko_gcm.py:163",
      "phase36/kaneko_gcm.py:45-51"],
      rigidity="NONRIGID:record measures snapshot gap CV >= 1.16 at every eps (1.16 -> 54 in-sample, 1.55 -> 38 oos; Poisson -> super-clustered)",
      rig_ev=["phase36/TRACK1_4_KANEKO_FINDINGS.md:25-34"], onv="no", evidence=KEV,
      notes=("repulsion-axis verdict = rep_med (median rep_int_q) and modal quadrant; clustering axis = CV / mass<0.3 "
             "computed directly from gaps; " + F_UNREAD + ". " + NQ_NOTE))

# ═════════ P36_TRACK4_* (track4_frontend F1) ═════════
TFP = ("phase36/track4_frontend.py:main -> f1_run -> f1_readout(lam, 2584, phi, band, T=2000) -> f1_crossing_intervals "
       "-> pos = cumsum([0, iv/iv.mean()]) -> joint_q_profile(pos, q_max=25, min_events_per_q=50) -> fano_curve(t_synth)")
TFEV = ["phase36/track4_frontend.py:72-115", "phase36/track4_frontend.py:118-143"] + JQP_CORE
TFRIG = "LATTICE"
TFREV = ["phase36/track4_frontend_results.json:F1.lambda_bracket (CV 0.0064-0.2808)", "phase36/track4_frontend.py:78-95"]
TFNOTE = ("events are 2pi-crossing times of the Hilbert phase of the band-passed return amplitude Re phi(t) (a phase-wrap "
          "clock; record CV 0.006-0.28). The joint_q_profile readout (rep_med, quad) is descriptive; F1 promotion reads "
          "W1d = mean|s-1| (no fano); " + F_UNREAD + ". ")


def t4_rows(claim, arms):
    if "bracket" in arms:
        R(claim, TFP, "AM return-amplitude 2pi-crossings, lambda-bracket at alpha=0, default band (0.05, 0.30)",
          "phase36/track4_frontend.py:phi_t(lam, 2584, t, phi=0) on t = arange(0, 2000, 0.1), lam in "
          "{0.5,0.85,0.95,1.05,1.25,1.5}", "generator",
          "Re phi(t) -> 4th-order Butterworth band-pass (sosfiltfilt) -> Hilbert -> unwrap -> 2pi-crossing times -> "
          "positive intervals / mean -> cumsum from 0 (readout only if >= 200 intervals)", n=None,
          n_values=[405, 565, 614, 648, 719, 805], n_range=rng_([405, 805], 25),
          n_varies_over="per lambda (positions = intervals + 1: 405, 565, 614, 648, 719, 805) and per q band; "
          "n_values are the joint_q_profile input sizes",
          n_evidence=["phase36/track4_frontend_results.json:F1.lambda_bracket[*].n (404-804 intervals)"],
          rigidity=TFRIG, rig_ev=TFREV, onv="no", evidence=TFEV, notes=TFNOTE + NQ_NOTE)
    if "band" in arms:
        R(claim, TFP, "AM return-amplitude 2pi-crossings, band sweep (metal 0.5 / insulator 1.5, alpha=0)",
          "phi_t(lam in {0.5, 1.5}, 2584, t, 0), bands (0.05,0.30), (0.10,0.40), (0.15,0.45), (0.08,0.25)", "generator",
          "as the bracket arm", n=None, n_range=None, n_varies_over="per band, lambda and q band",
          n_evidence=["phase36/track4_frontend_results.json:F1.band_sweep (records W1d only, no n)"],
          rigidity=TFRIG, rig_ev=TFREV, onv="no", evidence=TFEV,
          notes=TFNOTE + "n not recorded for bands other than (0.05,0.30) (n = 405 metal / 805 insulator there); "
          "the readout runs joint_q_profile only when >= 200 intervals. " + NQ_NOTE)
    if "alpha" in arms:
        R(claim, TFP, "AM return-amplitude 2pi-crossings, alpha sweep (metal 0.5 / insulator 1.5, default band)",
          "phi_t(lam in {0.5, 1.5}, 2584, t, phi=alpha), alpha in {0, 0.13, 0.27, 0.41}", "generator",
          "as the bracket arm", n=None, n_range=None, n_varies_over="per alpha, lambda and q band",
          n_evidence=["phase36/track4_frontend_results.json:F1.alpha_sweep (records W1d only, no n)"],
          rigidity=TFRIG, rig_ev=TFREV, onv="no", evidence=TFEV,
          notes=TFNOTE + "n not recorded except alpha=0 (405 metal / 805 insulator). " + NQ_NOTE)


t4_rows("P36_TRACK4_CLOSED", ("bracket", "band", "alpha"))
t4_rows("P36_TRACK4_CONTINUOUS_FRONTEND", ("bracket", "band", "alpha"))
t4_rows("P36_TRACK4_F1_HILBERT", ("bracket", "band", "alpha"))
t4_rows("P36_TRACK4_F1_ALPHA_INTRINSIC", ("alpha",))
R("P36_TRACK4_F1_ALPHA_INTRINSIC", "phase36/lanczos_local_measure.py:high_n_alpha_resolution (N=50000) -> f1_W1d: "
  "no joint_q_profile call (imports only unfold_rotnum.am_diag/GOLDEN/W1d)", "Lanczos local-measure N=50000 alpha sweep",
  "phase36/lanczos_local_measure.py (not traced to fano_curve)", "none", "not run on the claim's path to fano_curve",
  n=None, n_range=None, n_varies_over=None, n_evidence=["phase36/lanczos_local_measure.py:16-25"],
  rigidity=AMRIG, rig_ev=["phase35a/unfold_rotnum.py:27-35"], onv="no", evidence=["phase36/lanczos_local_measure.py:16-25"],
  notes="the claim's N=50000 numbers come from W1d on Lanczos 2pi-crossing intervals; fano_curve is reached only via the N=2584 f1_run alpha sweep row.")

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))

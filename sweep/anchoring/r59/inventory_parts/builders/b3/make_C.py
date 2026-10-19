import json
LIVE = "/home/combust/fmexplorer/criticality_tool/"
E = "arithmetic_toolkit:fano_curve"
FANO = "arithmetic_toolkit.py:458-526"
JQP = ["arithmetic_toolkit.py:745-757", "arithmetic_toolkit.py:764-775", "arithmetic_toolkit.py:786-794"]
FA = ["arithmetic_toolkit.py:670-688"]
W_TS = ("fano_curve on t_synth = cumsum(pooled unit-mean spacings): Ts = geomspace(2*mean_sp, 0.5*duration, 30) "
        "with mean_sp ~ 1 and duration ~ n-1, i.e. ~[2, 0.5*(n-1)] mean spacings; plus _F_at at T = 1, 5, 20 mean "
        "spacings (windows anchored at t_synth[0]); joint_q_profile keeps F_at_1 -> F_T1_q and F_at_5 -> F_T5_q")
def W_FA(units):
    return ("fano_curve(t) inside full_analysis on the input itself (" + units + "): Ts = geomspace(2*mean_sp, "
            "0.5*duration, 30) = [2, 0.5*(n-1)] mean spacings (duration/mean_sp = n-1); _F_at at T = 1, 5, 20 mean "
            "spacings anchored at t[0]; F_at_1/F_at_5 enter fingerprint_vector[4:6]")
NQ = ("per q-band n_q = len(pooled_sp) = sum over numerators a <= q_max coprime to q of (#{t > q/a} - 1) "
      "(farey_rationals gives every a in 1..q_max coprime to q; fano only if n_q >= 50)")
rows = []
def R(claim, call_path, inp, source, kind, prep, n, n_values, n_range, nvo, n_ev, windows, wms, rig, rig_ev,
      ovp, ev, notes):
    rows.append(dict(claim=claim, entry=E, call_path=call_path, input=inp, source=source, source_kind=kind,
                     preprocessing=prep, n=n, n_values=n_values, n_range=n_range, n_varies_over=nvo,
                     n_evidence=n_ev, windows=windows, windows_mean_spacings=wms, rigidity=rig,
                     rigidity_evidence=rig_ev, on_verdict_path=ovp, evidence=ev, notes=notes, grade="READER"))

P15CS = "run_phase15_cross_signal.py:main -> arithmetic_toolkit.joint_q_profile(t_k, q_max=200, min_events_per_q=30) -> fano_curve(t_synth) per q band"
P15REC = "data/phase15_cross_signal_joint.parquet (record, live tree): n_q = n_events_q - n_pq_bands per row (count columns only; every numerator contributes at N ~ 2000)"
P15EV = ["run_phase15_cross_signal.py:39-48", "run_phase15_cross_signal.py:213-225"] + JQP + [FANO]

# ---------------- PHYSBIO_FIRSTPASS_CLASSIFICATIONS ----------------
C = "PHYSBIO_FIRSTPASS_CLASSIFICATIONS"
R(C, "run_phase9.py (module level) -> full_analysis(t_k) -> fano_curve(t)", "USGS earthquakes M>=4.5 (Phase 9)",
  LIVE + "data/usgs_M45_5yr.csv", "data",
  "times parsed, sorted; diffs>0 divided by ONE global mean diff; cumsum (run_phase9.py:load_earthquakes_unfolded); no subsampling",
  37282, None, None, None,
  [LIVE + "data/phase9_fingerprints.json: n_events 37282 (record)", "data/usgs_M45_5yr.csv: 37285 lines incl. header (wc -l)", "RESULTS.md:1162"],
  W_FA("unit-mean units; record mean_sp 1.00002, duration 37281.9"), [1, 5, 20, 2, 18640.5],
  "NONRIGID:record measures it clustered: F(T=5) 3.747, mass<0.3 0.333 vs Poisson 0.26 (RESULTS.md:1162); 'Poisson-clustered ... ETAS aftershock' (EPISTEMIC_STATE.md:1360-1361)",
  ["RESULTS.md:1162", "EPISTEMIC_STATE.md:1360-1361"], "no",
  ["run_phase9.py:111-123", "run_phase9.py:143-150", "run_phase9.py:175"] + FA + [FANO],
  "Verdict reads mass<0.3 from _direct_nns (RESULTS.md:1158 table); F(T) is printed/banked in the fingerprint but not the verdict. run_phase9.py also runs zeta/GOE/Poisson/primes (not this claim).")
R(C, "run_phase9.py (module level) -> full_analysis(t_k) -> fano_curve(t)", "Adamatzky fungal spike pool (Phase 9)",
  LIVE + "fungi/Experiments Electrical Recordings/**/*.csv (run_fungal_nns.FUNGI_ROOT)", "derived",
  "per channel: threshold-searched spike detection (THRESHOLDS 3/4/6 std, target 20..150 spikes, run_fungal_nns.py:43-46); channels with >=20 spikes; isi / per-channel mean isi; pooled across channels; cumsum (run_phase9.py:71-106)",
  1470, None, None, None,
  [LIVE + "data/phase9_fingerprints.json: n_events 1470 (record)", "EPISTEMIC_STATE.md:1362"],
  W_FA("pooled unit-mean ISI units; record mean_sp 0.99885, duration 1467.3"), [1, 5, 20, 2, 734.5],
  "NONRIGID:record measures it super-Poissonian/clustered: mass<0.3 0.655, F(T=5) 7.727 (RESULTS.md:1161); 194/194 exact-0 clustering detections (EPISTEMIC_STATE.md:1370-1372)",
  ["RESULTS.md:1161", "EPISTEMIC_STATE.md:1362-1363", "EPISTEMIC_STATE.md:1370-1372"], "no",
  ["run_phase9.py:71-106", "run_phase9.py:175"] + FA + [FANO],
  "Verdict reads mass<0.3 (_direct_nns); fano output not read by the verdict. Input is a concatenation of per-channel normalised ISI blocks (channel junctions inside the sequence).")
R(C, "run_phase13_solar.py (module level) -> full_analysis(t_k, q_max=8, ramanujan_q_max=200) -> fano_curve(t)", "GOES solar flares M_and_above stratum (Phase 13)",
  LIVE + "data/solar_flares_plutino_1986_2023.csv", "data",
  "tstart parsed, sorted; t_sec = seconds since first flare of the whole catalog; stratum cat in {M,X}; RAW seconds (no unfolding, no subsampling)",
  9750, None, None, None,
  [LIVE + "data/solar_flare_results.json: strata.M_and_above.n_events 9750 (record)", "RESULTS.md:2029"],
  W_FA("raw seconds; record mean_sp 120702 s, duration 1.1767e9 s"), [1, 5, 20, 2, 4874.5],
  "NONRIGID:record measures all six strata super-Poissonian and clustered (M+: mass<0.3 0.727, F(T=5) 30.11)",
  ["RESULTS.md:2029", "RESULTS.md:2034-2035"], "no",
  ["run_phase13_solar.py:43-50", "run_phase13_solar.py:67-74", "run_phase13_solar.py:86-93"] + FA + [FANO],
  "Verdict 'Poisson-clustered' = primary_nns best label (argmin surmise KS) on the M+ stratum; fano not read by the verdict (F(T) printed in the table).")
R(C, "run_phase13_solar.py (module level) -> full_analysis(t_k, q_max=8, ramanujan_q_max=200) -> fano_curve(t)", "GOES solar flares, other Phase 13 strata (all, C+, X-only, solar_max years, solar_min years)",
  LIVE + "data/solar_flares_plutino_1986_2023.csv", "data",
  "t_sec = raw seconds since first catalog flare; strata: all_flares, cat in {C,M,X}, cat == X, years in YEARS_MAX, years in YEARS_MIN; no unfolding",
  None, [358885, 207171, 542, 169959, 20129], [542, 358885], "per stratum (all_flares 358885, C_and_above 207171, X_only 542, solar_max 169959, solar_min 20129)",
  [LIVE + "data/solar_flare_results.json: strata.*.n_events (record)", "RESULTS.md:2027-2032"],
  W_FA("raw seconds"), [1, 5, 20],
  "NONRIGID:record measures all six strata super-Poissonian and clustered (mass<0.3 0.295-0.917, F(T=5) 4.4-76.4)",
  ["RESULTS.md:2027-2035"], "no",
  ["run_phase13_solar.py:58-74", "run_phase13_solar.py:86-93"] + FA + [FANO],
  "Same run as the M+ stratum; not the stratum the claim's solar read uses. Geomspace upper end = 0.5*(n-1) mean spacings per stratum.")
R(C, "run_phase13_solar.py (module level) -> fano_curve(mx, n_scales=30) directly, and full_analysis(mx, q_max=8) -> fano_curve(t)", "GOES M+X flares in solar-max years and in solar-min years (Phase 13 solar-cycle comparison)",
  LIVE + "data/solar_flares_plutino_1986_2023.csv", "data",
  "cat in {M,X} AND year in YEARS_MAX (resp. YEARS_MIN); raw seconds since first catalog flare; each subset passed twice (direct fano_curve and full_analysis), same n",
  None, [6429, 142], [142, 6429], "per subset (solar_max M+X 6429; solar_min M+X 142)",
  [LIVE + "data/solar_flare_results.json: solar_cycle_comparison.*.n (record)", "RESULTS.md:2053-2054"],
  "direct call: fano_curve defaults (Ts = geomspace(2*mean_sp, 0.5*duration, 30), F_at 1/5/20 mean spacings) in raw seconds; record mean_sp 168523 s (max) / 7.80e6 s (min)", [1, 5, 20],
  "NONRIGID:record measures both super-Poissonian (F(T=5) 48.64 / 30.73, F(T) growing ~linearly at solar max)",
  ["RESULTS.md:2053-2058"], "no",
  ["run_phase13_solar.py:145-153"] + [FANO],
  "This is a direct fano_curve caller (the solar-cycle Fano comparison), separate from the claim's best-label read; reported in RESULTS but not the claim's verdict.")
R(C, P15CS, "Binance BTCUSDT trades, day 1 (Phase 15 Tier 5)",
  LIVE + "data/binance/spot/daily/trades/BTCUSDT/BTCUSDT-trades-2024-01-01.csv (first sorted day file)", "data",
  "trade times ms -> s, sorted, minus first trade (RAW seconds, not unit-mean), stride-subsampled to 2000 (every (N//2000)-th trade); per band: passage sort(t*a/q - 1)>0, diff, /mean per (a,q), pooled over a; t_synth = cumsum(pooled)",
  None, None, [107886, 399600], "per q band (q = 1..200; q=1 n = 399600)",
  [P15REC, "RESULTS.md:2462"],
  W_TS, [1, 5, 20],
  "SUBPOISSON:record re-reads the decimated Binance sequence as genuine weak repulsion (0/185 exact-0, EPISTEMIC_STATE.md:1372-1373; rep_int 0.018 RESULTS.md:2462)",
  ["EPISTEMIC_STATE.md:1372-1373", "RESULTS.md:2462"], "no",
  ["run_phase15_cross_signal.py:145-155"] + P15EV,
  NQ + ". Verdict = modal joint_quadrant_diagnostic label (BL) over well-powered q bands; quadrant rules read rf amplitude and rep_int_q, not F_T*.")
R(C, P15CS, "Adamatzky fungal spike pool (Phase 15 Tier 5)",
  LIVE + "fungi/Experiments Electrical Recordings/**/*.csv", "derived",
  "same re-detection and per-channel normalised-ISI pooling as Phase 9, cumsum; 1470 < 2000 so _subsample is a no-op; per band passage/pooling as joint_q_profile; t_synth = cumsum(pooled)",
  None, None, [79115, 293800], "per q band (q = 1..200; q=1 n = 293800)",
  [P15REC, "RESULTS.md:2460"],
  W_TS, [1, 5, 20],
  "NONRIGID:record measures it clustered: rep_int 0.000 BL (RESULTS.md:2460), 194/194 exact-0 read as clustering detections (EPISTEMIC_STATE.md:1370-1372), F(T=5) 7.727 (RESULTS.md:1161)",
  ["RESULTS.md:2460", "EPISTEMIC_STATE.md:1370-1372", "RESULTS.md:1161"], "no",
  ["run_phase15_cross_signal.py:158-190"] + P15EV,
  NQ + ". Included because the claim's 2026-08-31 box re-reads the fungal label from the deployed joint-q sweep; the box's exact-0 counts are rep_int_q, not F_T*.")
R(C, P15CS, "GOES solar M+X flares (Phase 15 Tier 5)",
  LIVE + "data/solar_flares_plutino_1986_2023.csv", "data",
  "cat in {M,X} (9750 flares); seconds since first M+X flare; diffs>0 / ONE global mean; cumsum; stride-subsampled to 2000 (every 4th); per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107882, 399799], "per q band (q = 1..200; q=1 n = 399799)",
  [P15REC, "RESULTS.md:2461"],
  W_TS, [1, 5, 20],
  "NONRIGID:record measures it clustered: rep_int 0.000 BL (RESULTS.md:2461), 191/191 exact-0 = clustering detections (EPISTEMIC_STATE.md:1370-1372; arsrh/SOLAR_PORT_FINDINGS.md:66)",
  ["RESULTS.md:2461", "EPISTEMIC_STATE.md:1370-1372", "arsrh/SOLAR_PORT_FINDINGS.md:66"], "no",
  ["run_phase15_cross_signal.py:131-142"] + P15EV,
  NQ + ". Included because the claim's box re-reads solar from the deployed joint-q sweep (exact-0 counts of rep_int_q).")
R(C, P15CS, "USGS earthquakes M>=4.5 (Phase 15 Tier 5)",
  LIVE + "data/usgs_M45_5yr.csv", "data",
  "diffs>0 / ONE global mean; cumsum; stride-subsampled to 2000 (every 18th of 37282); per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107882, 399791], "per q band (q = 1..200; q=1 n = 399791)",
  [P15REC, "RESULTS.md:2459"],
  W_TS, [1, 5, 20],
  "SUBPOISSON:the stride-decimated (every 18th) catalog reads TR, rep_int 0.236 (RESULTS.md:2459); the undecimated catalog's clustering (RESULTS.md:1162) does not carry to this input",
  ["RESULTS.md:2459", "RESULTS.md:1162"], "no",
  ["run_phase15_cross_signal.py:119-128"] + P15EV,
  NQ + ". Same run as the Binance read; the earthquake verdict itself comes from Phase 9.")

# ---------------- PRIMES_SIGMA_HAT ----------------
C = "PRIMES_SIGMA_HAT"
P17 = "run_phase17_real_signal_recovery.py:main -> arithmetic_toolkit.joint_q_profile(t_k, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q band"
P17EV = ["run_phase17_real_signal_recovery.py:39-49", "run_phase17_real_signal_recovery.py:160-174"] + JQP + [FANO]
P17N = LIVE + "data/phase17_real_signal_recovery.parquet: column n (record)"
PR_VALS = [29970, 14985, 19979, 14984, 23975, 9989, 25972, 14984, 19978, 11986, 27969, 9989, 27968, 12985, 15981, 14982, 28966, 9988, 28965, 11986, 16979, 13982, 28964, 9987, 23969, 13981, 19974, 12983, 28961, 7990]
TW_VALS = [29970, 14985, 19979, 14984, 23975, 9989, 25972, 14984, 19978, 11986, 27968, 9989, 27968, 12984, 15981, 14982, 28965, 9988, 28965, 11985, 16979, 13982, 28963, 9987, 23968, 13981, 19974, 12983, 28961, 7990]
NQ30 = ("n_q = sum over a in 1..30 coprime to q of (#{t > q/a} - 1)")
R(C, P17, "primes <= 1e6, p/log p, stride-subsampled",
  "generator run_phase17_real_signal_recovery.py:load_primes(N=10**6) (sieve)", "generator",
  "sieve primes <= 1e6 (78498); unfolded p/log p; _subsample: every 78th -> first 1000 (t[0] = 2/ln2 = 2.885, t[1] = 401/ln401 = 66.9); per band passage/pooling; t_synth = cumsum(pooled)",
  None, PR_VALS, [7990, 29970], "per q band, q = 1..30 (n_values in q order)",
  [P17N + " = 1000", "run_phase17_real_signal_recovery.py:46-58",
   "derived: " + NQ30 + "; only t[0]=2.885 lies below any q/a <= 30, so n_q = 999*C(q) - #{a coprime to q, a <= q/2.885}"],
  W_TS, [1, 5, 20],
  "SUBPOISSON:stride-decimated primes (sum of 78 consecutive gaps per spacing) read as near-lattice: uniform_jitter sigma_hat 0.048 (RESULTS.md:9976) and BR_artifact (RESULTS.md:2457)",
  ["RESULTS.md:9976", "RESULTS.md:2457"], "no",
  ["run_phase17_real_signal_recovery.py:52-58"] + P17EV + ["bulk_recovery.py:217-254"],
  "sigma_hat interpolates the median rep_int_q (well-powered bands) onto hardcoded anchors (bulk_recovery.py:217-254); F_T* not read.")
R(C, P17, "twin primes <= 1e7, p/log p, stride-subsampled",
  "generator run_phase17_real_signal_recovery.py:load_twin_primes(N=10**7) (sieve)", "generator",
  "lower members of twin pairs <= 1e7 (58980); unfolded p/log p; every 58th -> first 1000 (t[0] = 3/ln3 = 2.731, next > 30); per band passage/pooling; t_synth = cumsum(pooled)",
  None, TW_VALS, [7990, 29970], "per q band, q = 1..30 (n_values in q order)",
  [P17N + " = 1000", "run_phase17_real_signal_recovery.py:61-69",
   "derived: n_q = 999*C(q) - #{a coprime to q, a <= q/2.731}"],
  W_TS, [1, 5, 20],
  "SUBPOISSON:stride-decimated twin primes read as near-lattice: uniform_jitter sigma_hat 0.093 (RESULTS.md:9976) and BR_artifact (RESULTS.md:2458)",
  ["RESULTS.md:9976", "RESULTS.md:2458"], "no",
  ["run_phase17_real_signal_recovery.py:61-69"] + P17EV,
  "Same estimator as primes; F_T* not read. The count of twin primes is from the sieve definition (58980 <= 1e7), stride = 58980//1000 = 58.")
R(C, P17, "zeta first 1000 zeros (Phase 17 Tier 4 control)",
  LIVE + "data/odlyzko_zeros6.txt (first 1000 rows)", "data",
  "Riemann-von Mangoldt unfold (z/2pi) log(z/(2 pi e)) + 7/8; no subsampling (N_TARGET 1000); t[0] ~ 0.45; per band passage/pooling",
  None, None, [7950, 29968], "per q band, q = 1..30",
  [P17N + " = 1000", "derived: n_q = sum_a (999 - #{t_k <= q/a}); unit-spaced t from ~0.45 loses ~floor(q/a) events per a (approx.)"],
  W_TS, [1, 5, 20], "ZETA", ["run_phase17_real_signal_recovery.py:72-74"], "no",
  ["run_phase17_real_signal_recovery.py:72-74", "run_phase17_real_signal_recovery.py:134-144"] + P17EV,
  "Control in the same run (label says first_2000 but N_TARGET = 1000 rows are read). n_range is approximate (endpoints within a few events): q=30 ~ 8*999 - 42.")
for s in ("0.10", "0.15", "0.20"):
    R(C, P17, "synthetic uniform_jitter sigma=" + s + " (Phase 17 Tier 4 control)",
      "generator field_generator.py:generate('uniform_jitter', {sigma: " + s + "}, n_events=1000, seed=0) -> signal_gen.py:make_uniform_jitter", "generator",
      "t_n = n + sigma*N(0,1), n = 1..1000, sorted, monotonic fix; no subsampling; per band passage/pooling",
      None, None, [7950, 29970], "per q band, q = 1..30",
      [P17N + " = 1000", "derived: n_q = sum_a (999 - #{t <= q/a}), lattice from 1 loses ~floor(q/a) per a (approx.)"],
      W_TS, [1, 5, 20], "LATTICE", ["signal_gen.py:195-209"], "no",
      ["run_phase17_real_signal_recovery.py:77-79", "field_generator.py:53-59", "field_generator.py:91-93"] + P17EV,
      "Synthetic control in the same run; not the claim's verdict input.")
R(C, P17, "LLM residual-norm peaks, Qwen2.5-3B natural text (Phase 17 Tier 4)",
  "generator llm_cascade.extract_cascade(NATURAL_TEXT, Qwen/Qwen2.5-3B, max_seq_len=1024) -> llm_extractors.extract_residual_norm_peaks", "generator",
  "peak positions as returned by the extractor (token units, unspecified origin); <1000 so no subsampling; per band passage/pooling",
  None, None, None, "per q band, q = 1..30",
  [P17N + " = 122 events", "derived: n_q <= C(q)*121, i.e. <= [968, 3630]; exact values depend on how many peak positions lie below q/a <= 30"],
  W_TS, [1, 5, 20], "UNCLEAR", [], "no",
  ["run_phase17_real_signal_recovery.py:118-129"] + P17EV,
  "n per band not established: the event count is 122 but the peak positions (and so the losses below q/a) are not recorded; upper bound C(q)*121. Not the claim's verdict input.")
R(C, P17, "tokenization rhythm (Phase 17 Tier 4 slot-based candidate)",
  "generator run_phase17_real_signal_recovery.py:gen_tokenization_rhythm(seed=0) (Qwen2.5-3B tokenizer on 2000 random words)", "generator",
  "token end character offsets, zero-length tokens dropped; _subsample to 1000; per band passage/pooling",
  None, None, None, "per q band, q = 1..30",
  [P17N + " = 1000", "derived: n_q <= 999*C(q) i.e. <= [7992, 29970]; losses below q/a depend on offsets (not recorded)"],
  W_TS, [1, 5, 20], "UNCLEAR", [], "no",
  ["run_phase17_real_signal_recovery.py:82-107"] + P17EV,
  "n per band bounded, not exact (first offsets unknown; at most a few events lost). Not the claim's verdict input.")
R(C, P17, "quantized periodic (Phase 17 Tier 4 slot-based candidate)",
  "generator run_phase17_real_signal_recovery.py:gen_quantized_periodic(seed=0)", "generator",
  "t = k + 0.10*N(0,1), k = 1..1000, sorted; per band passage/pooling",
  None, None, [7950, 29970], "per q band, q = 1..30",
  [P17N + " = 1000", "derived: n_q = sum_a (999 - #{t <= q/a}) (approx.)"],
  W_TS, [1, 5, 20], "LATTICE", ["run_phase17_real_signal_recovery.py:110-115"], "no",
  ["run_phase17_real_signal_recovery.py:110-115"] + P17EV, "Not the claim's verdict input.")

# ---------------- SOLAR_INTRINSIC_RESIDUAL ----------------
C = "SOLAR_INTRINSIC_RESIDUAL"
R(C, P15CS, "GOES solar M+X flares (Phase 15 Tier 5; the 191/191 BL exact-0 rows)",
  LIVE + "data/solar_flares_plutino_1986_2023.csv", "data",
  "cat in {M,X} (9750 flares); seconds since first M+X flare; diffs>0 / ONE global mean over 1986-2023; cumsum; stride-subsampled to 2000 (every 4th); per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107882, 399799], "per q band (q = 1..200; q=1 n = 399799)",
  [P15REC, "RESULTS.md:2461"],
  W_TS, [1, 5, 20],
  "NONRIGID:record measures it clustered: mass03 0.597 vs homogeneous 0.259 and vs cycle-preserving null (RESULTS.md:10239-10251); 191/191 exact-0 (arsrh/SOLAR_PORT_FINDINGS.md:66)",
  ["RESULTS.md:10239-10251", "arsrh/SOLAR_PORT_FINDINGS.md:66", "RESULTS.md:2034"], "no",
  ["run_phase15_cross_signal.py:131-142"] + P15EV,
  NQ + ". The quotable verdict (p99 exceedance and GAP floor) is mass03 of normspacing_pool (arsrh/solar_gap_checks.py, arsrh/solar_surrogate_port.py:55-69), which never calls fano_curve; the 191/191 count reads rep_int_q only.")
R(C, "unlocated script: joint_q_profile on cycle-preserving null draws (the 0/196, 0/187, 0/193 rows) -> fano_curve(t_synth) per q band", "cycle-preserving inhomogeneous-Poisson nulls 0..2 (deployed-detector check)",
  "generator arsrh/solar_surrogate_port.py:inhomogeneous_poisson(grid, rate_envelope(onsets, bw), n_target) (as described); the driver that fed it to joint_q_profile was not located", "generator",
  "as described in arsrh/SOLAR_PORT_FINDINGS.md:62-71: null draws through the deployed joint_q_profile; construction (normspacing_pool, subsample size, q_max) not visible in a committed script",
  None, None, None, "per q band and per null draw",
  ["arsrh/SOLAR_PORT_FINDINGS.md:62-71 (row counts 196/187/193 BL rows only)"],
  W_TS, [1, 5, 20],
  "NONRIGID:Poisson surrogate (inhomogeneous Poisson with the cycle envelope)",
  ["arsrh/solar_surrogate_port.py:84-93", "arsrh/SOLAR_PORT_FINDINGS.md:33-35"], "no",
  ["arsrh/SOLAR_PORT_FINDINGS.md:62-71", "arsrh/SOLAR_PORT_FINDINGS.md:186-197"],
  "n null: no committed script runs joint_q_profile on the solar nulls (arsrh/solar_*.py import only pair_correlation_full; grep finds joint_q_profile only in arsrh/rep_int_migration.py and arsrh/fungal_real_detector.py). If built like the real input (2000 events, q_max 200) n_q would be ~[1.08e5, 4.0e5], but that is not established.")

# ---------------- SYNTH_8CLASS_KNN ----------------
C = "SYNTH_8CLASS_KNN"
CAL = "run_phase15_calibrators.py:main -> arithmetic_toolkit.joint_q_profile(t_k, q_max=200, min_events_per_q=30) -> fano_curve(t_synth) per q band"
CALREC = LIVE + "data/phase15_calibrator_joint.parquet (record): n_q = n_events_q - n_pq_bands per row (count columns only)"
CALEV = ["run_phase15_calibrators.py:39-42", "run_phase15_calibrators.py:99-112", "run_phase15_calibrators.py:136-153"] + JQP + [FANO]
KN = ("F_T5_q (= fano_curve F_at_5 on t_synth) is one of the five kNN features (run_phase15_calibrators.py:137-138); rows with NaN features dropped; "
      "train seeds {0,1,2}, test {3,4}. " + NQ)
cal = [
 ("poisson", "generator run_phase15_calibrators.py:gen_poisson(2000, seed) (cumsum of Exp(1))", [107476, 399800], "NONRIGID:Poisson generator", ["run_phase15_calibrators.py:45-47"], "run_phase15_calibrators.py:45-47,78"),
 ("beta=1_GOE", "generator signal_gen.py:make_beta_ensemble_eigenvalues(2000, beta=1, seed) (Dumitriu-Edelman, bulk 80%, semicircle unfold, unit mean)", [107581, 399800], "RMT", ["signal_gen.py:118-151"], "run_phase15_calibrators.py:79"),
 ("beta=2_GUE", "generator signal_gen.py:make_beta_ensemble_eigenvalues(2000, beta=2, seed)", [107587, 399800], "RMT", ["signal_gen.py:118-151"], "run_phase15_calibrators.py:80"),
 ("beta=4_GSE", "generator signal_gen.py:make_beta_ensemble_eigenvalues(2000, beta=4, seed)", [107591, 399800], "RMT", ["signal_gen.py:118-151"], "run_phase15_calibrators.py:81"),
 ("periodic_q7", "generator run_phase15_calibrators.py:gen_periodic_jitter(2000, 7.0, 0.05, seed)", [107912, 399800], "LATTICE", ["run_phase15_calibrators.py:50-54"], "run_phase15_calibrators.py:50-54,82"),
 ("periodic_q12", "generator run_phase15_calibrators.py:gen_periodic_jitter(2000, 12.0, 0.05, seed)", [107927, 399800], "LATTICE", ["run_phase15_calibrators.py:50-54"], "run_phase15_calibrators.py:50-54,83"),
 ("mixed_q7_q12", "generator run_phase15_calibrators.py:gen_mixed_periodic(2000, [7,12], [0.4,0.4], 0.05, seed) (two jittered lattices + 30% Poisson background, sorted, first 2000)", [107843, 399800], "LATTICE", ["run_phase15_calibrators.py:57-69"], "run_phase15_calibrators.py:57-69,84"),
 ("uniform_jitter_0.10", "generator signal_gen.py:make_uniform_jitter(2000, 0.10, seed)", [107609, 399800], "LATTICE", ["signal_gen.py:195-209"], "run_phase15_calibrators.py:85"),
]
for name, src, rng, rig, rev, ev1 in cal:
    R(C, CAL, "calibrator " + name + " (5 seeds 0..4)", src, "generator",
      "generator output, no unfolding or subsampling (N_POINTS 2000); per band passage sort(t*a/q - 1)>0, diff, /mean per (a,q), pooled over a; t_synth = cumsum(pooled)",
      None, None, rng, "per q band (q = 1..200) and per seed (0..4); q=1 n ~ 399800",
      [CALREC], W_TS, [1, 5, 20], rig, rev, "yes", [ev1] + CALEV, KN)
R(C, CAL, "zeta_first_2000 (calibrator pool, seed 0 only)", LIVE + "data/odlyzko_zeros6.txt (first 2000 rows)", "data",
  "RvM unfold (z/2pi) log(z/(2 pi e)) + 7/8; deterministic, run once (loop breaks after seed 0); per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107585, 399799], "per q band (q = 1..200); q=1 n = 399799",
  [CALREC], W_TS, [1, 5, 20], "ZETA", ["run_phase15_calibrators.py:72-74"], "yes",
  ["run_phase15_calibrators.py:72-74", "run_phase15_calibrators.py:86", "run_phase15_calibrators.py:117-119"] + CALEV,
  KN + " Zeta has seed 0 only, so it enters training only (no test rows); the claim's '8-class' test set excludes it.")

# ---------------- SYNTH_PURE_CLASS_RECOVERY ----------------
C = "SYNTH_PURE_CLASS_RECOVERY"
T1 = "run_phase17_pure_recovery.py:main -> arithmetic_toolkit.joint_q_profile(t, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q band"
T3 = "run_phase17_limits.py:main -> arithmetic_toolkit.joint_q_profile(t, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q band"
T1EV = ["run_phase17_pure_recovery.py:41-44", "run_phase17_pure_recovery.py:86-87", "run_phase17_pure_recovery.py:153"] + JQP + [FANO]
T3EV = ["run_phase17_limits.py:32-34", "run_phase17_limits.py:62-63"] + JQP + [FANO]
T1N = "derived: N_EVENTS = 1000 (run_phase17_pure_recovery.py:41); n_q = sum over a<=30 coprime to q of (#{t > q/a} - 1) ~ 999*C(q) minus events below q/a (C(q) 8..30)"
T3N = "derived: n_events in N_GRID {200,500,1000,2000,5000} (run_phase17_limits.py:32); n_q ~ (N-1)*C(q) minus events below q/a (C(q) 8..30)"
NOTE_P = "Recovery estimators read rep_int_q / RF amplitudes / t (bulk_recovery.py:84-254), never F_T*. n_range approximate at the low end (exact count of events below q/a <= 30 depends on the draw)."
t1 = [
 ("poisson rate in {0.5, 1, 2}", "generator field_generator.py:_gen_poisson(rate, 1000, seed) (cumsum Exp(1/rate))", [7900, 29970], "NONRIGID:Poisson generator", ["field_generator.py:27-31"], "field_generator.py:27-31"),
 ("wigner_goe (beta=1)", "generator field_generator.py:_gen_wigner_beta(1.0, 1000, seed) -> signal_gen.make_beta_ensemble_eigenvalues", [7992, 29970], "RMT", ["signal_gen.py:118-151"], "field_generator.py:34-37"),
 ("wigner_gue (beta=2)", "generator field_generator.py:_gen_wigner_beta(2.0, 1000, seed) -> signal_gen.make_beta_ensemble_eigenvalues", [7992, 29970], "RMT", ["signal_gen.py:118-151"], "field_generator.py:34-37"),
 ("wigner_gse (beta=4)", "generator field_generator.py:_gen_wigner_beta(4.0, 1000, seed) -> signal_gen.make_beta_ensemble_eigenvalues", [7992, 29970], "RMT", ["signal_gen.py:118-151"], "field_generator.py:34-37"),
 ("periodic q in {5,7,12} x jitter in {0.05,0.10}", "generator field_generator.py:_gen_periodic(q, jitter, 1000, seed) (t = q*k + jitter*q*N(0,1))", [7980, 29970], "LATTICE", ["field_generator.py:40-50"], "field_generator.py:40-50"),
 ("uniform_jitter sigma in {0.05,0.10,0.15,0.20}", "generator field_generator.py:_gen_uniform_jitter -> signal_gen.make_uniform_jitter(1000, sigma, seed)", [7950, 29970], "LATTICE", ["signal_gen.py:195-209"], "field_generator.py:53-59"),
]
for name, src, rng, rig, rev, ev1 in t1:
    R(C, T1, "Tier 1 " + name + " (5 seeds)", src, "generator",
      "generator output, sorted, no unfolding/subsampling; per band passage/pooling; t_synth = cumsum(pooled)",
      None, None, rng, "per q band (q = 1..30), per cell and seed", [T1N], W_TS, [1, 5, 20], rig, rev, "no",
      [ev1, "run_phase17_pure_recovery.py:49-67"] + T1EV,
      NOTE_P + (" Wigner output is bulk-trimmed and starts near t ~ N/8 > 30, so n_q = 999*C(q) exactly." if "wigner" in name else ""))
t3 = [
 ("poisson rate 1.0", "generator field_generator.py:_gen_poisson(1.0, n, seed)", [1550, 149970], "NONRIGID:Poisson generator", ["field_generator.py:27-31"]),
 ("wigner_gue", "generator field_generator.py:_gen_wigner_beta(2.0, n, seed)", [1587, 149970], "RMT", ["signal_gen.py:118-151"]),
 ("uniform_jitter sigma 0.10", "generator signal_gen.make_uniform_jitter(n, 0.10, seed)", [1550, 149970], "LATTICE", ["signal_gen.py:195-209"]),
 ("periodic_q7 jitter 0.05", "generator field_generator.py:_gen_periodic(7, 0.05, n, seed)", [1588, 149970], "LATTICE", ["field_generator.py:40-50"]),
]
for name, src, rng, rig, rev in t3:
    R(C, T3, "Tier 3 " + name + " (n_events sweep, 3 seeds)", src, "generator",
      "generator output at n_events in {200,500,1000,2000,5000}; per band passage/pooling; t_synth = cumsum(pooled)",
      None, None, rng, "per n_events (200..5000), per q band (1..30), per seed",
      [T3N], W_TS, [1, 5, 20], rig, rev, "no",
      ["run_phase17_limits.py:44-58"] + T3EV, NOTE_P + " Range endpoints: ~8*199 - losses at n=200, q=30; 30*4999 at n=5000, q=1.")

# ---------------- TWO_ENGINE_ARCH ----------------
C = "TWO_ENGINE_ARCH"
R(C, "phase31b/sensitivity.py:nns_sensitivity -> phase22a/ars_classify.classify -> joint_q_profile(q_max=30) -> fano_curve(t_synth) (library; no in-repo caller)",
  "not run on the claim's path", "none", "none",
  "phase31b/sensitivity.py defines nns_sensitivity/rf_per_q_sensitivity but no committed script imports it (grep for nns_sensitivity / 'from sensitivity import' finds only the module itself)",
  None, None, None, None, ["phase31b/sensitivity.py:60-131"], "would be the classify-path windows if run", None,
  "UNCLEAR", [], "no", ["phase31b/sensitivity.py:40", "phase31b/sensitivity.py:81-82", "phase31b/sensitivity.py:127-131"],
  "No input: the claim is a code fact (arithmetic_toolkit.py:764-775) plus a Phase 31a empirical check; sensitivity.py is never driven at the pin.")
for name, rig, rev in (("Poisson N=5000 (Phase 31a empirical check)", "NONRIGID:Poisson calibrator", ["RESULTS.md:6706-6708"]),
                       ("periodic q=7 calibrator (Phase 31a empirical check)", "LATTICE", ["RESULTS.md:6706-6708"])):
    R(C, "unlocated script: Phase 31a 'empirical verification' -> joint_q_profile -> fano_curve(t_synth) per q band", name,
      "unlocated (RESULTS.md:6706-6708 names the calibrators; no committed script found)", "generator",
      "unknown (q_max, unfolding and any classify cap not recorded)", None, None, None, "per q band",
      ["RESULTS.md:6706-6708 (N=5000 for Poisson only)"], W_TS, [1, 5, 20], rig, rev, "no",
      ["RESULTS.md:6706-6708"],
      "n null: the script behind 'ks_gue_q std across q ~ 5e-5 on Poisson, 0 on periodic' was not found (the claim's verdict statistic says the same); q_max and whether classify's 1500 cap applied are unknown. The claim reads ks_gue_q / rep_int_q flatness, not F_T*.")

# ---------------- ZETA_2000_GUE ----------------
C = "ZETA_2000_GUE"
R(C, P15CS, "zeta first 2000 zeros (Phase 15 Tier 5)", LIVE + "data/odlyzko_zeros6.txt (first 2000 rows)", "data",
  "RvM unfold (z/2pi) log(z/(2 pi e)) + 7/8; no subsampling; per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107585, 399799], "per q band (q = 1..200); q=1 n = 399799",
  [P15REC, "RESULTS.md:2453"], W_TS, [1, 5, 20], "ZETA", ["run_phase15_cross_signal.py:51-53"], "no",
  ["run_phase15_cross_signal.py:51-53"] + P15EV,
  NQ + ". Verdict = medians of ks_gue_q (0.041) and rep_int_q (0.425) over well-powered bands; F_T* not read.")
R(C, P15CS, "zeta last 2000 zeros of zeros6 (heights ~1.1e6, Phase 15 Tier 5)", LIVE + "data/odlyzko_zeros6.txt (last 2000 of 2001052 rows)", "data",
  "RvM unfold; no subsampling; per band passage/pooling; t_synth = cumsum(pooled)",
  None, None, [107946, 399800], "per q band (q = 1..200); q=1 n = 399800",
  [P15REC, "RESULTS.md:2454"], W_TS, [1, 5, 20], "ZETA", ["run_phase15_cross_signal.py:56-60"], "no",
  ["run_phase15_cross_signal.py:56-60"] + P15EV, NQ + ". Source of the 0.015 ks_gue_q median.")
R(C, "run_phase9.py (module level) -> full_analysis(t_k) -> fano_curve(t)", "zeta first 2000 zeros (Phase 9)", LIVE + "data/odlyzko_zeros6.txt (first 2000 rows)", "data",
  "RvM unfold (z/2pi) log(z/(2 pi e)) + 7/8", 2000, None, None, None,
  [LIVE + "data/phase9_fingerprints.json: n_events 2000 (record)", "run_phase9.py:36-45"],
  W_FA("unit-mean units; record mean_sp 0.99975, duration 1998.5"), [1, 5, 20, 2, 999.5], "ZETA", ["run_phase9.py:36-45"], "no",
  ["run_phase9.py:36-45", "run_phase9.py:175", "RESULTS.md:1158"] + FA + [FANO],
  "Direct KS_GUE 0.041 / rep_int 0.425 (same values as the banded medians); F(T=1) 0.374, F(T=5) 0.083 banked in the Phase 9 table but not the claim's statistic.")
for nm, start, line, rl in (("zeta high band: zeros6 rows 1,900,000..1,999,999 (Phase 9 extended)", "1_900_000", "run_phase9_extended.py:104", "RESULTS.md:1211"),
                            ("zeta low band: first 100k zeros (Phase 9 extended)", "0", "run_phase9_extended.py:103", "RESULTS.md:1210")):
    R(C, "run_phase9_extended.py (module level) -> full_analysis(t_k, q_max=16) -> fano_curve(t)", nm,
      LIVE + "data/odlyzko_zeros6.txt (skiprows=" + start + ", max_rows=100000)", "data",
      "RvM unfold; no subsampling", 100000, None, None, None,
      [LIVE + "data/phase9_extended_fingerprints.json: n_events 100000 (record)", "run_phase9_extended.py:46-49"],
      W_FA("unit-mean units; duration ~ 99999"), [1, 5, 20, 2, 49999.5], "ZETA", ["run_phase9_extended.py:46-49"], "no",
      ["run_phase9_extended.py:46-49", line, "run_phase9_extended.py:134", rl] + FA + [FANO],
      "Direct (non-banded) KS_GUE of full_analysis; the high band is the source of 0.012. F(T) not read. The run also covers GUE N=2000, LMFDB/Dirichlet pools and primes (not this claim).")

# ---------------- PREAMBLE_PLL_BANK_UNUSED ----------------
C = "PREAMBLE_PLL_BANK_UNUSED"
R(C, "none: the claim is a call-site search; arithmetic_toolkit.py has no __main__ block and run_analytical_nns.py (the pll_bank_gpu caller) never calls fano_curve, full_analysis or joint_q_profile",
  "not run on the claim's path", "none", "none",
  "no run: the entry is reached through the F22 link to fano_curve/_F_at and the cited joint_q_profile function, not through any execution the claim performs",
  None, None, None, None, ["arithmetic_toolkit.py:1-36 (no __main__)", "run_analytical_nns.py:199-220"],
  "n/a", None, "UNCLEAR", [], "no",
  ["arithmetic_toolkit.py:31", "run_analytical_nns.py:202", "run_analytical_nns.py:220"],
  "Architectural claim (pll_bank only supplies farey_rationals to the deployed engine). No input reaches fano_curve on this claim's path; joint_q_profile's own inputs are inventoried under the claims that run it.")

out = "/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/b3/C.jsonl"
with open(out, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))

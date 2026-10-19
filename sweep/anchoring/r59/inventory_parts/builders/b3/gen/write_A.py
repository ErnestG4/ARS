import json, sys
OUT = sys.argv[1]
E = "arithmetic_toolkit:fano_curve"
TK = ["arithmetic_toolkit.py:458", "arithmetic_toolkit.py:766-774", "arithmetic_toolkit.py:789-791"]
NQ = ("per-q n = len(pooled_sp) = sum over a<=q_max with gcd(a,q)=1 of (#{t > q/a} - 1), fano called only if >= 50 "
      "(arithmetic_toolkit.py:766-791; by_q from pll_bank.farey_rationals gives every a<=q_max coprime to q). "
      "n_range is the DERIVED formula sum_a (k - 1 - floor(q/a)) with k = number of unit-mean spacings, assuming "
      "positions ~ index; approximate where the input's early positions deviate from their index.")
WIN_T = ("fano_curve on t_synth = cumsum(pooled_sp) (mean spacing ~1): Ts = geomspace(2*mean_sp, 0.5*duration, 30) "
         "= ~[2, 0.5*(n-1)] mean spacings, non-overlapping windows; F_at 1, 5, 20 mean spacings (only F_at_1/F_at_5 "
         "kept as F_T1_q/F_T5_q)")
WMS = [1, 2, 5, 20]
rows = []
def R(**k):
    base = dict(claim=None, entry=E, call_path=None, input=None, source=None, source_kind=None,
                preprocessing=None, n=None, n_values=None, n_range=None, n_varies_over=None,
                n_evidence=[], windows=None, windows_mean_spacings=None, rigidity="UNCLEAR",
                rigidity_evidence=[], on_verdict_path="no", evidence=[], notes="", grade="READER")
    base.update(k); rows.append(base)

# ---------- Track 4 F1 stream (shared by two claims) ----------
def track4(claim, verdict_note):
    R(claim=claim,
      call_path="phase36/track4_frontend.py:main -> f1_run -> f1_readout -> arithmetic_toolkit.joint_q_profile(pos, q_max=25, min_events_per_q=50) -> fano_curve(t_synth) per q band",
      input="AM Hilbert-phase 2pi-crossing stream (F1 leg)",
      source="generator phase36/track4_frontend.py:f1_crossing_intervals(lam in {0.5,0.85,0.95,1.05,1.25,1.5}, n=2584, phi in {0,0.13,0.27,0.41}, band in {(0.05,0.30),(0.10,0.40),(0.15,0.45),(0.08,0.25)}, dt=0.1, T=2000) on am_eig_full (Almost-Mathieu, golden theta)",
      source_kind="generator",
      preprocessing="Re phi(t) return amplitude -> 4th-order Butterworth band-pass -> Hilbert -> unwrapped phase -> 2pi-crossing times -> intervals iv (iv>0) -> s = iv/mean -> pos = cumsum([0, s]); joint_q_profile only if iv.size >= 200; then per q pooled passage spacings -> t_synth",
      n=None, n_range=[3590, 20074],
      n_varies_over="per q band (q=1..25, C(q) = 9..25 numerators) and per readout call (lambda / band / alpha); recorded iv.size = 404, 564, 613, 647, 718, 804 for lambda = 0.5..1.5 at the default band, alpha=0",
      n_evidence=["phase36/track4_frontend_results.json:34", "phase36/track4_frontend_results.json:54-100", "phase36/track4_frontend.py:100-108", "arithmetic_toolkit.py:766-791"],
      windows=WIN_T, windows_mean_spacings=WMS,
      rigidity="LATTICE",
      rigidity_evidence=["phase36/track4_frontend.py:12-15", "phase36/track4_frontend.py:87-95", "phase36/track4_frontend_results.json:35-102"],
      on_verdict_path="no",
      evidence=["phase36/track4_frontend.py:98-115", "phase36/track4_frontend.py:118-143", "phase36/track4_frontend.py:146-185"] + TK,
      notes=NQ + " Range is over the 6 recorded lambda-bracket calls (iv.size 404..804); the band-sweep and alpha-sweep calls (metal/insul x 4 bands, x 4 alphas) also reach fano but their iv.size is not recorded. Class LATTICE: the input is a rotation-number (2pi phase-crossing) stream, a near-clock; recorded CV of unit-mean intervals 0.0064-0.28. " + verdict_note)

track4("P36_TRACK4_F2_KDE",
       "The F2 verdict (SEPARATES_ROBUST_BUT_NO_FLOOR) is computed from f2_run W1d on the KDE-IDS-unfolded eigenvalues (track4_frontend.py:48-68, 160-180), which never calls joint_q_profile; fano is reached only in the F1 leg that the same main() runs, and f1_readout keeps only rep_med and quadrant counts (track4_frontend.py:110-112), not F_T.")
track4("P36_UNIFYING_TAXONOMY",
       "Taxonomy's AM member is read on W1delta (rigidity axis); F1's fano output (F_T1_q/F_T5_q) is discarded by f1_readout (track4_frontend.py:110-112).")

# ---------- Kaneko ----------
R(claim="P36_UNIFYING_TAXONOMY",
  call_path="phase36/kaneko_gcm.py __main__ 'instrument' -> instrument() -> snapshot_fingerprint(snaps) -> arithmetic_toolkit.joint_q_profile(pos, q_max=25, min_events_per_q=100) -> fano_curve(t_synth) per q band",
  input="Kaneko GCM snapshot circular gaps",
  source="generator phase36/kaneko_gcm.py:gcm_run(N=3000, K=0.6, eps in {0,0.01,0.02,0.03,0.04,0.08,0.2}, Delta=0.04, n_iter=600, discard=2000, rng seed 1) in-sample and gcm_run(N=1500, K=1.0, Delta=0.06, same eps) out-of-sample; snapshot every 20 iterations (30 per eps)",
  source_kind="generator",
  preprocessing="sorted phases on S1 -> circular gaps incl. wrap (g>0) -> g/mean -> pos = cumsum([0, g]); per q pooled passage spacings -> t_synth",
  n=None, n_range=[13454, 74974],
  n_varies_over="per q band (q=1..25) and per oscillator count N (3000 in-sample, 1500 oos); identical across the 30 snapshots x 7 eps for fixed N in the desync regime",
  n_evidence=["phase36/kaneko_gcm.py:45-51", "phase36/kaneko_gcm.py:88-93", "phase36/kaneko_gcm.py:105-111", "phase36/kaneko_gcm.py:161-163", "arithmetic_toolkit.py:766-791"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="NONRIGID:snapshot gap CV recorded 1.16-54.15 in-sample and 1.55-38.26 oos (>= Poisson 1) at the tabulated eps; desync described as ~Poisson, clustered as super-Poisson",
  rigidity_evidence=["phase36/TRACK1_4_KANEKO_FINDINGS.md:19", "phase36/TRACK1_4_KANEKO_FINDINGS.md:25-30", "phase36/TRACK1_4_KANEKO_FINDINGS.md:37-39"],
  on_verdict_path="no",
  evidence=["phase36/kaneko_gcm.py:82-102", "phase36/kaneko_gcm.py:105-116", "phase36/kaneko_gcm.py:156-174"] + TK,
  notes=NQ + " N=3000 -> per-q ~26954..74974; N=1500 -> ~13454..37474 (desync regime). In the clustered regime (CV ~50) many points can sit inside the first q/a <= 25 units, so the count of excluded points is larger and the formula is an upper bound there. The script's default mode (no argv) runs feasibility() only and never calls joint_q_profile; the 'magnitude' mode does not either. Verdict reads CV (clustering axis); rep_med/quad from joint_q_profile are the repulsion axis; F_T is never read. Only eps 0, 0.03, 0.08, 0.20 are tabulated; 0.01, 0.02, 0.04 are not.")

# ---------- Kuramoto recheck ----------
R(claim="P36_UNIFYING_TAXONOMY",
  call_path="phase36/kuramoto_clustering_recheck.py:main -> run -> _cell -> both_axes(np.diff(agg)) -> arithmetic_toolkit.joint_q_profile(pos, q_max=25, min_events_per_q=100) -> fano_curve(t_synth) per q band",
  input="Kuramoto pooled population spike train IEIs",
  source="generator phase30/kuramoto.py:simulate(K = K_factor*K_c, K_factor in {0,0.5,0.8,1.0,1.2,1.5,2.0}, N=100 seeds {0,1,2} in-sample / N=200 seeds {0,1} oos, sigma=0, dt=0.005, T_sim=250, T_transient=50) -> aggregate_spikes",
  source_kind="generator",
  preprocessing="phase-wrap spike times of all oscillators pooled and sorted -> diffs (>0) -> s/mean -> pos = cumsum([0, s]) only if s.size >= 400 (no cap); per q pooled passage spacings -> t_synth",
  n=None, n_range=None,
  n_varies_over="per q band (q=1..25) and per (N, K_factor, seed) cell",
  n_evidence=["phase36/kuramoto_clustering_recheck.py:35-42", "phase36/kuramoto_clustering_recheck.py:52-61", "phase30/kuramoto.py:112-121", "phase30/kuramoto.py:214-221"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="SUBPOISSON:pooled superposition of N near-periodic phase-wrap spikers; recorded pooled-IEI CV 0.72/0.97 (N=100) and 0.52/0.54 (N=200) at K<=K_c, 1.57/0.98 at K=2K_c",
  rigidity_evidence=["phase36/AUDIT_TWO_AXIS_FINDINGS.md:22-25", "phase36/AUDIT_TWO_AXIS_FINDINGS.md:47-49", "phase30/kuramoto.py:23-25"],
  on_verdict_path="no",
  evidence=["phase36/kuramoto_clustering_recheck.py:64-105"] + TK,
  notes="n = null: the pooled spike count per cell is not recorded. From the generator parameters it is roughly N oscillators x ~1 Hz x 200 s (~2e4 events for N=100, ~4e4 for N=200), giving per-q n of order C(q)*(M-1), C(q)=9..25, i.e. up to ~5e5 / ~1e6; not established. " + NQ + " Reached only as a pointer from the taxonomy claim; verdict reads CV (clustering axis), rep_med is the repulsion axis, F_T never read. The pooled train is sub-Poissonian at most K (CV<1) but super-Poissonian at K=2K_c in-sample (CV 1.57).")

# ---------- PERWINDOW_DISCIPLINE ----------
pw_cp = "phase31b/h2_per_window_surrogate.py:main -> slice_events_into_windows (10 equal-duration windows) -> phase22a/ars_classify.classify(ev, q_max=30, min_events_per_q=30) [real: direct; surrogates: _classify_one_window] -> unfold_unit_mean (cap 1500) -> arithmetic_toolkit.joint_q_profile -> fano_curve(t_synth) per q band"
pw_pre = "population events = 5 ms bins with >= 5 distinct H2 units firing, timestamp at bin centre (population_events.extract_events) -> 10 equal-duration windows, re-anchored to 0 -> unfold_unit_mean: diffs>0, stride decimation sp[::sp.size//1500] when sp.size>1500, divide by GLOBAL mean, cumsum from 0 -> joint_q_profile per q pooled passage spacings -> t_synth"
pw_ev = ["phase31b/h2_per_window_surrogate.py:66-75", "phase31b/h2_per_window_surrogate.py:85-108", "phase31b/h2_per_window_surrogate.py:176-193", "phase31b/h2_per_window_surrogate.py:202-225", "phase31b/h2_per_window_surrogate.py:111-157", "phase31b/h2_per_window_surrogate.py:258-272", "phase22a/ars_classify.py:32-48", "phase22a/ars_classify.py:99-105", "phase22a/population_events.py:118-130"] + TK
pw_note = (" Verdict (WINDOW_AWARE_LOCKED / WINDOW_MIXTURE) reads per-q rep_int_q vs surrogate p95 and the quadrant label (h2_per_window_surrogate.py:126-150, 258-270); classify/joint_quadrant_diagnostic never read F_T1_q/F_T5_q, so fano is off the verdict path. "
           "Kept spacings k per window = ceil(sp/stride), stride = sp//1500, sp = n_events-1 (event times are distinct bin centres). ")
R(claim="PERWINDOW_DISCIPLINE", call_path=pw_cp,
  input="pvc-11 H2 population events, per window (real)",
  source="data: pvc-11 recordings monkey1_natural_movie and monkey2_gratings_movie via phase22a/loader.load (live tree data, CRCNS pvc-11), H2 units from data/phase22a_results/unit_selection.parquet",
  source_kind="data", preprocessing=pw_pre,
  n=None, n_range=[12198, 53909],
  n_varies_over="per q band (q=1..30, C(q)=8..30), per window (10) and per recording",
  n_evidence=["data/phase31b_results/H2_per_window_real.parquet (n_events column, live tree): monkey1 6663-10142, monkey2 15563-17479 events per window -> kept spacings 1531-1798 / 1543-1648", "phase22a/ars_classify.py:46-48", "arithmetic_toolkit.py:766-791"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR",
  rigidity_evidence=["phase22a/population_events.py:118-130"],
  on_verdict_path="no", evidence=pw_ev,
  notes=NQ + pw_note + "Neural population synchrony events with no legacy super-Poisson measurement cited here; timestamps lie on a 5 ms lattice (bin centres).")
R(claim="PERWINDOW_DISCIPLINE", call_path=pw_cp,
  input="rate-matched Poisson surrogate population events, per window",
  source="generator phase22a/h2_surrogates.py:surrogate_rate_matched_poisson(rec, H2 units, bin_ms=5, seed in 0..4) -> extract_events(k_thresh=5)",
  source_kind="generator", preprocessing="per-unit homogeneous Poisson counts per 5 ms bin at the unit's mean rate -> " + pw_pre,
  n=None, n_range=[12190, 58109],
  n_varies_over="per q band, per window (10), per seed (5), per recording",
  n_evidence=["data/phase31b_results/H2_per_window_surrogate.parquet (n_events column, live tree): monkey1 3629-3876, monkey2 13769-14241", "phase22a/ars_classify.py:46-48"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="NONRIGID:homogeneous Poisson surrogate (per-unit Poisson counts per bin at constant rate); events = coincidence bins of independent Poisson units",
  rigidity_evidence=["phase22a/h2_surrogates.py:84-94"],
  on_verdict_path="no", evidence=pw_ev + ["phase22a/h2_surrogates.py:84-94"],
  notes=NQ + pw_note + "Range derived from the min/max n_events only (the stride sawtooth makes k non-monotone in n_events). Events on the 5 ms bin lattice.")
R(claim="PERWINDOW_DISCIPLINE", call_path=pw_cp,
  input="cell-shuffle surrogate population events, per window",
  source="generator phase22a/h2_surrogates.py:surrogate_cell_shuffle(rec, H2 units, bin_ms=5, seed in 0..4) -> extract_events(k_thresh=5)",
  source_kind="generator", preprocessing="independent circular shift of each unit's real binned train within each trial chunk -> " + pw_pre,
  n=None, n_range=[11950, 89939],
  n_varies_over="per q band, per window (10), per seed (5), per recording",
  n_evidence=["data/phase31b_results/H2_per_window_surrogate.parquet (n_events column, live tree): monkey1 2743-4950, monkey2 12067-14728", "phase22a/ars_classify.py:46-48"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR",
  rigidity_evidence=["phase22a/h2_surrogates.py:99-135"],
  on_verdict_path="no", evidence=pw_ev + ["phase22a/h2_surrogates.py:99-135"],
  notes=NQ + pw_note + "Loose range: n_events 2743-4950 spans the stride sawtooth (k from 1500 up to 2999 when n_events=3000). Built from the real spikes (shifted), so not a Poisson generator.")
R(claim="PERWINDOW_DISCIPLINE", call_path=pw_cp,
  input="LN-evoked surrogate population events, per window",
  source="generator phase22a/h2_surrogates.py:surrogate_ln_evoked(rec, H2 units, bin_ms=5, seed in 0..4) -> extract_events(k_thresh=5)",
  source_kind="generator", preprocessing="per-unit LN rate driven by the recording's movie stimulus, Poisson counts per bin (h2_surrogates.py:267) -> " + pw_pre,
  n=None, n_range=[12190, 60059],
  n_varies_over="per q band, per window (10), per seed (5), per recording",
  n_evidence=["data/phase31b_results/H2_per_window_surrogate.parquet (n_events column, live tree): monkey1 3760-4006, monkey2 14112-14614", "phase22a/ars_classify.py:46-48"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR",
  rigidity_evidence=["phase22a/h2_surrogates.py:202-272"],
  on_verdict_path="no", evidence=pw_ev + ["phase22a/h2_surrogates.py:202-272"],
  notes=NQ + pw_note + "Inhomogeneous Poisson whose rate is locked to the movie frames (a stimulus frame lattice could imprint periodic rate structure), so not classed NONRIGID.")

# ---------- PHASE20_BGP_POC ----------
bgp_ev = ["run_phase20_classification.py:48-50", "run_phase20_classification.py:56-78", "run_phase20_classification.py:81-107", "run_phase20_classification.py:164-212", "bgp_pipeline.py:198", "bgp_pipeline.py:235-237"] + TK
R(claim="PHASE20_BGP_POC",
  call_path="run_phase20_classification.py:main -> classify_event_window -> unfold_unit_mean (local, no cap) -> primary_quadrant -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=60, min_events_per_q=30) -> fano_curve(t_synth) per q band",
  input="BGP update timestamps, 5-min event-window sub-windows (4 collectors x 144)",
  source="data data/phase20_facebook_2021/<collector>_event.parquet (timestamp_us) for route-views2, route-views.eqix, route-views.linx, rrc00; 2021-10-04 12:00 - 10-05 00:00 UTC",
  source_kind="data",
  preprocessing="ts in [s, s+300 s) -> /1e6 seconds (MRT timestamps at 1-s resolution) -> unfold_unit_mean: diffs>0 (drops all same-second duplicates), divide by mean, cumsum from 0 -> joint_q_profile per q pooled passage spacings -> t_synth",
  n=None, n_range=None,
  n_varies_over="per q band (q=1..60, C(q)=16..60), per sub-window, per collector",
  n_evidence=["data/phase20_classification.parquet (n_events column, live tree): 35,727-1,091,083 raw messages per 5-min sub-window, all 576 well-powered", "RESULTS.md:3838", "RESULTS.md:3842", "run_phase20_classification.py:93-104"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="LATTICE",
  rigidity_evidence=["bgp_pipeline.py:198", "bgp_pipeline.py:235-237", "RESULTS.md:3838", "RESULTS.md:3842", "RESULTS.md:3983"],
  on_verdict_path="no", evidence=bgp_ev,
  notes="n = null: after the sp>0 de-duplication a 300-s sub-window of 1-s-resolution timestamps keeps at most 300 distinct times (<= 299 spacings); with 35k-1.09M messages per sub-window nearly every second is likely occupied, making ev_unit close to an exact integer clock. If all 300 seconds are occupied, per-q n = sum_a (298 - floor(q/a)) = 4673..17879; this is an upper bound, actual occupancy is not recorded. Data parquets are absent in the live tree (only raw/ and shards), so occupancy cannot be read. Claim is exploratory with no verdict statistic; the trajectory/depth descriptors read rep_med and quadrant only, never F_T.")
R(claim="PHASE20_BGP_POC",
  call_path="run_phase20_classification.py:main (baseline block) -> unfold_unit_mean (local, no cap) -> primary_quadrant -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=60, min_events_per_q=30) -> fano_curve(t_synth) per q band",
  input="BGP update timestamps, 24 h quiescent baseline per collector",
  source="data data/phase20_facebook_2021/<collector>_quiescent.parquet (timestamp_us), 2021-09-27 00:00-24:00 UTC, 4 collectors",
  source_kind="data",
  preprocessing="raw message times /1e6 -> stride subsample ev[::ev.size//10000] (if >10,000) -> unfold_unit_mean: diffs>0, divide by mean, cumsum -> joint_q_profile per q pooled passage spacings -> t_synth",
  n=None, n_range=None,
  n_varies_over="per q band (q=1..60) and per collector",
  n_evidence=["run_phase20_classification.py:187-193"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR",
  rigidity_evidence=["RESULTS.md:3838", "RESULTS.md:3842"],
  on_verdict_path="no", evidence=bgp_ev,
  notes="n = null: the baseline n is only printed (not saved); the strided sample (10,000-19,999 raw messages) loses an unknown number of same-second duplicates. " + NQ + " Timestamps are 1-s quantised, so spacings are integer seconds (lattice-supported) though not a clock. Exploratory claim; F_T not read.")

# ---------- PHASE21_23_26_GRB_POC ----------
p26_cp = "phase26/run_phase26.py:main -> stage_per_cell_classify -> phase26/per_cell_classify.per_cell_classify -> phase23/run_phase23_targeted.trajectory_classify -> _classify_one_subwindow -> classify_subwindow -> unfold_unit_mean (cap 5000) -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=50, min_events_per_q=30) -> fano_curve(t_synth) per q band"
p26_pre = "per (detector, energy band) cell, 100 ms sub-windows -> time_us /1e6 -> unfold_unit_mean: diffs>0, stride decimation when sp>5000 (never reached here), divide by mean, cumsum from 0 -> joint_q_profile per q pooled passage spacings -> t_synth"
p26_ev = ["phase26/run_phase26.py:84-94", "phase26/run_phase26.py:96-112", "phase26/run_phase26.py:186-205", "phase26/per_cell_classify.py:49-131", "phase23/run_phase23_targeted.py:70-73", "phase23/run_phase23_targeted.py:78-127", "phase23/run_phase23_targeted.py:142-177"] + TK
p26_note = " Claim is an exploratory status line with no verdict statistic; Phase 26's own verdict reads TR fractions from the modal quadrant (per_cell_classify.py:107-118, run_phase26.py:128-150); F_T never read."
R(claim="PHASE21_23_26_GRB_POC", call_path=p26_cp,
  input="GRB 230307A photon arrivals, per-cell 100 ms sub-windows, region [26,30) s",
  source="data data/phase21_grb_panel/GRB230307A.parquet (time_us, detector) with energy bands from data/phase26_results/energy_bands.parquet",
  source_kind="data", preprocessing=p26_pre,
  n=None, n_range=[340, 14349],
  n_varies_over="per q band (q=1..50, C(q)=14..50), per sub-window (40), per cell (detector x 8 bands)",
  n_evidence=["data/phase26_results/per_cell_subwindow_classifications.parquet (n_events column, live tree): 2-289 per sub-window, well-powered 30-289", "phase23/run_phase23_targeted.py:96-100", "arithmetic_toolkit.py:766-791"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR", rigidity_evidence=[],
  on_verdict_path="no", evidence=p26_ev,
  notes=NQ + " k = n_events-1 (ties at 1 us negligible at <=289 events per 100 ms); only sub-windows with n_events >= 30 reach joint_q_profile." + p26_note)
R(claim="PHASE21_23_26_GRB_POC",
  call_path="phase26/run_phase26.py:main -> stage_cross_checks -> phase26/cross_checks.time_window_control -> per_cell_classify(region_s=(10,14), out_prefix='control_') -> trajectory_classify -> classify_subwindow -> joint_q_profile(q_max=50) -> fano_curve(t_synth)",
  input="GRB 230307A photon arrivals, per-cell 100 ms sub-windows, control region [10,14) s",
  source="data data/phase21_grb_panel/GRB230307A.parquet (time_us, detector), energy bands as above",
  source_kind="data", preprocessing=p26_pre,
  n=None, n_range=[340, 76799],
  n_varies_over="per q band, per sub-window (40), per cell",
  n_evidence=["data/phase26_results/control_per_cell_subwindow_classifications.parquet (n_events column, live tree): 4-1538 per sub-window, well-powered 30-1538", "phase26/cross_checks.py:36", "phase26/cross_checks.py:144-155"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR", rigidity_evidence=[],
  on_verdict_path="no", evidence=p26_ev + ["phase26/cross_checks.py:144-155"],
  notes=NQ + " k ~ n_events-1 (1-us ties rare)." + p26_note)
R(claim="PHASE21_23_26_GRB_POC",
  call_path="phase26/run_phase26.py:main -> stage_per_cell_surrogate -> phase26/per_cell_surrogate.per_cell_surrogate -> trajectory_classify -> classify_subwindow -> joint_q_profile(q_max=50) -> fano_curve(t_synth)",
  input="lightcurve-modulated Poisson surrogate, per cell, region [26,30) s",
  source="generator lightcurve_modulated_surrogate.py:lightcurve_modulated_poisson(cell events, bin_us=1000, smoothing_window=21, rng seed 1e6+100*seed+11*ord(det[0])+band), 5 seeds",
  source_kind="generator", preprocessing="inhomogeneous Poisson counts per 1 ms bin at the smoothed empirical lightcurve, uniform placement within bin -> " + p26_pre,
  n=None, n_range=None,
  n_varies_over="per q band, per sub-window (40), per cell, per seed (5)",
  n_evidence=["data/phase26_results/per_cell_surrogate_seeds.parquet (n_events column, live tree): 427-6298 events per cell over the 4 s region (per-sub-window counts not recorded)"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="NONRIGID:inhomogeneous Poisson generator matched to the smoothed lightcurve",
  rigidity_evidence=["lightcurve_modulated_surrogate.py:63-80"],
  on_verdict_path="no", evidence=p26_ev + ["phase26/per_cell_surrogate.py:51-128"],
  notes="n = null: per-sub-window surrogate counts are not saved (only per-cell totals 427-6298 over 40 sub-windows, i.e. ~11-157 per sub-window on average). " + NQ + p26_note)
cal = [
 ("poisson", "extractor_distinctness.py:_gen_poisson(seed, n=400)", "NONRIGID:Poisson generator (cumsum of exponentials)", ["extractor_distinctness.py:60-62"]),
 ("beta=1_GOE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 1, seed)", "RMT", ["signal_gen.py:118"]),
 ("beta=2_GUE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 2, seed)", "RMT", ["signal_gen.py:118"]),
 ("beta=4_GSE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 4, seed)", "RMT", ["signal_gen.py:118"]),
 ("zeta_first_400", "extractor_distinctness.py:_load_zeta(seed, n=400) on data/odlyzko_zeros1.txt (first 400 zeros, RvM unfolded; identical for every seed)", "ZETA", ["extractor_distinctness.py:87-92"]),
 ("uniform_jitter", "signal_gen.py:make_uniform_jitter(400, 0.10, seed)", "LATTICE", ["signal_gen.py:195-207"]),
 ("periodic_q7", "extractor_distinctness.py:_gen_periodic(seed, period=7.0, jitter=0.05, n=400)", "LATTICE", ["extractor_distinctness.py:65-69"]),
 ("mixed_q7_q12", "extractor_distinctness.py:_gen_mixed(seed, n=400): 0.4 period-7 + 0.4 period-12 jittered lattices + 0.3 Poisson background, first 400", "LATTICE", ["extractor_distinctness.py:72-84"]),
]
for name, src, cls, rev in cal:
    R(claim="PHASE21_23_26_GRB_POC",
      call_path="phase26/run_phase26.py:main -> stage_calibrators -> subprocess phase22a/verify_calibrators.py:main -> classify_one -> unfold_unit_mean (no cap) -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=30, min_events_per_q=30) -> fano_curve(t_synth)",
      input=f"Phase 22a calibrator zoo: {name}",
      source="generator " + src + " via calibrator_panel.STATIONARY_CALIBRATORS, seeds 0,1,2",
      source_kind="generator" if name != "zeta_first_400" else "data",
      preprocessing="unfold_unit_mean: diffs>0, divide by mean, cumsum from 0 -> joint_q_profile per q pooled passage spacings -> t_synth",
      n=None, n_range=[3142, 11939],
      n_varies_over="per q band (q=1..30, C(q)=8..30); 400 events per seed",
      n_evidence=["calibrator_panel.py:53", "calibrator_panel.py:59-70", "data/phase22a_results/calibrator_verification.parquet (n_events = 400 for every calibrator x seed, live tree)"],
      windows=WIN_T, windows_mean_spacings=WMS,
      rigidity=cls, rigidity_evidence=rev,
      on_verdict_path="no",
      evidence=["phase26/run_phase26.py:45-57", "phase22a/verify_calibrators.py:61-111", "phase22a/verify_calibrators.py:113-141"] + TK,
      notes=NQ + " k = 399 spacings. Run as a subprocess by stage 1 (PHASE26_FINDINGS.md:116-118 in the live data tree records the re-verification 2026-05-10, 8/8). Verification reads the modal quadrant only; F_T not read.")

# ---------- PHASE25_GLM_FIT_CEILING ----------
R(claim="PHASE25_GLM_FIT_CEILING",
  call_path="phase25/run_phase25.py:run_grid -> (stage 2, only for FIT-PROPER cells) generate_and_classify_surrogate -> phase22a/ars_classify.classify(events, q_max=30) -> joint_q_profile -> fano_curve(t_synth)",
  input="not run on the claim's path",
  source="would be: GLM-simulated population (glm_fit.simulate_glm_population) -> extract_events(bin 5 ms, k=5) on pvc-11 monkey1_natural_movie",
  source_kind="none",
  preprocessing=None, n=None, n_range=None, n_varies_over=None,
  n_evidence=["phase25/run_phase25.py:369-375", "data/phase25_results/aggregate_verdict.json (live tree): primary FIT-CEILING, no cell FIT-PROPER"],
  windows=None, windows_mean_spacings=None,
  rigidity="UNCLEAR", rigidity_evidence=[],
  on_verdict_path="no",
  evidence=["phase25/run_phase25.py:9-16", "phase25/run_phase25.py:232-256", "phase25/run_phase25.py:369-380"],
  notes="Surrogate generation and classify() run only for cells whose fit-quality verdict is FIT-PROPER (run_phase25.py:373-375); FIT-CEILING means no cell qualified, and data/phase25_results in the live tree holds no surrogate_classifications__*/survival__* parquets, so joint_q_profile/fano_curve never executed in the claim's run. The verdict rests on configuration_verdict / aggregate_verdict over GLM fit diagnostics.")

# ---------- PLANAT_SCOPE ----------
R(claim="PLANAT_SCOPE",
  call_path="run_phase12_planat.py:main -> arithmetic_toolkit.full_analysis(events, q_max=8, ramanujan_q_max=200) -> fano_curve(t)",
  input="Qwen2.5-3B residual-norm peak token positions, per perturbation rate",
  source="generator run_phase12_planat.py:_build_text_with_splices (Qwen/Qwen2.5-3B, TARGET_TOKENS=2048, n_splices in {0,4,9,19,39}) -> llm_cascade.extract_cascade -> get_event_times(method='residual_norm_peaks', prom=0.3)",
  source_kind="generator",
  preprocessing="scipy find_peaks on per-token residual-stream norms (prominence 0.3, fallback lower) -> integer token indices as float, sorted; full_analysis sorts and passes t unchanged to fano_curve (no unfolding)",
  n=None, n_values=[698, 622, 609, 619, 629],
  n_varies_over="per perturbation rate r = 0, 4, 9, 19, 39",
  n_evidence=["data/phase12_planat.json (n_events per rate, live tree)", "run_phase12_planat.py:196-204", "arithmetic_toolkit.py:678-688"],
  windows="fano_curve on raw token positions: Ts = geomspace(2*mean_sp, 0.5*duration, 30), mean_sp 2.93-3.35 tokens, duration 2035-2056 tokens -> ~[2, 304-349] mean spacings (~6-1028 tokens); F_at 1, 5, 20 mean spacings (F_at_1, F_at_5 enter the fingerprint vector)",
  windows_mean_spacings=[1, 2, 5, 20, 304, 349],
  rigidity="UNCLEAR",
  rigidity_evidence=["llm_cascade.py:183-193"],
  on_verdict_path="no",
  evidence=["run_phase12_planat.py:172-204", "run_phase12_planat.py:230-270", "arithmetic_toolkit.py:655-713", "arithmetic_toolkit.py:458"],
  notes="Positions are integer token indices (lattice support of 1 token at mean spacing ~3 tokens; find_peaks forbids adjacent peaks, a hard core), so not NONRIGID; UNCLEAR. Phase 12's acceptance reads KS_GUE only (run_phase12_planat.py:253-270); F(T=5) is printed and plotted. PLANAT_SCOPE itself is a scope statement declaring Phase 12 non-interpretable, so no verdict reads fano.")

# ---------- QPO_909HZ ----------
q_cp = "phase23/run_phase23_targeted.py:main -> trajectory_classify(times, -5, 60, subwindow 0.1 s) -> _classify_one_subwindow -> classify_subwindow -> unfold_unit_mean (cap 5000) -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=50, min_events_per_q=30) -> fano_curve(t_synth) per q band"
q_pre = "650 sub-windows of 100 ms over [-5, 60) s -> time_us /1e6 -> unfold_unit_mean: diffs>0 (drops same-us ties), stride decimation sp[::sp.size//5000] when sp>5000, divide by mean, cumsum from 0 -> joint_q_profile per q pooled passage spacings -> t_synth"
q_ev = ["phase23/run_phase23_targeted.py:66-75", "phase23/run_phase23_targeted.py:78-127", "phase23/run_phase23_targeted.py:142-177", "phase23/run_phase23_targeted.py:189-260", "phase23/run_phase23_targeted.py:263-330"] + TK
q_note = " Verdict reads rep_int_q at the q band nearest rate/909 Hz, real vs surrogate (run_phase23_targeted.py:263-310); F_T never read."
R(claim="QPO_909HZ", call_path=q_cp,
  input="GRB 230307A pooled photon arrivals, 100 ms sub-windows",
  source="data data/phase21_grb_panel/GRB230307A.parquet (time_us, all detectors pooled), restricted to [-5, 60) s: 4,110,498 events",
  source_kind="data", preprocessing=q_pre,
  n=None, n_range=None,
  n_varies_over="per q band (q=1..50, C(q)=14..50) and per sub-window (650)",
  n_evidence=["data/phase23_results/phase23_targeted_run.log:9-11 (live tree)", "data/phase23_results/phase23_targeted_classification.parquet (n_events column, live tree): 1177-35376 photons per sub-window, all 650 well-powered", "phase23/run_phase23_targeted.py:73"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="UNCLEAR", rigidity_evidence=[],
  on_verdict_path="no", evidence=q_ev,
  notes="n = null: kept spacings k per sub-window depend on the number of same-microsecond ties removed (pooled detectors, up to ~35k photons per 1e5 us, so ties are not negligible at the high end) and on the cap-5000 stride sawtooth; k lies in ~[1176, 9999]. With the derived formula per-q n would be ~16,384 (k=1176, q=30) up to ~499,899 (k=9999, q=1). " + NQ + q_note)
R(claim="QPO_909HZ", call_path=q_cp,
  input="lightcurve-modulated Poisson surrogate, 100 ms sub-windows",
  source="generator lightcurve_modulated_surrogate.py:lightcurve_modulated_poisson(times, bin_us=1000, smoothing_window=21, rng=default_rng(seed)), seeds 0..4",
  source_kind="generator", preprocessing="inhomogeneous Poisson counts per 1 ms bin at the smoothed lightcurve, uniform placement within bin -> " + q_pre,
  n=None, n_range=None,
  n_varies_over="per q band, per sub-window (650), per seed (5)",
  n_evidence=["data/phase23_results/phase23_targeted_surrogate_classification.parquet (n_events column, live tree): 1129-35894 per sub-window, 3250 rows all well-powered"],
  windows=WIN_T, windows_mean_spacings=WMS,
  rigidity="NONRIGID:inhomogeneous Poisson generator matched to the smoothed lightcurve",
  rigidity_evidence=["lightcurve_modulated_surrogate.py:63-80"],
  on_verdict_path="no", evidence=q_ev + ["lightcurve_modulated_surrogate.py:63-80"],
  notes="n = null for the same reason as the real row (integer-us ties and cap-5000 sawtooth); k ~[1128, 9999]. " + NQ + q_note)

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))

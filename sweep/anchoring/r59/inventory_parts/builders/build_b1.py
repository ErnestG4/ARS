import json, sys
sys.path.insert(0, '/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad')
import nq

OUT = '/home/combust/fmexplorer/ARSv2/sweep/anchoring/r59/inventory_parts/B1.jsonl'
E = 'arithmetic_toolkit:fano_curve'
LIVE = '/home/combust/fmexplorer/criticality_tool/'

def rng_(M, qmax, d=1.0, t0=1.0):
    o = nq.nq(M, qmax, d, t0)
    return [min(o.values()), max(o.values())]

def span(*ranges):
    return [min(r[0] for r in ranges), max(r[1] for r in ranges)]

JQP_EV = ['arithmetic_toolkit.py:716-825', 'arithmetic_toolkit.py:757', 'arithmetic_toolkit.py:765-775',
          'arithmetic_toolkit.py:789-794', 'arithmetic_toolkit.py:818-819', 'pll_bank.py:374-390',
          'arithmetic_toolkit.py:458-517']
NOTV_EV = ['arithmetic_toolkit.py:875-876']
CLS_EV = ['phase22a/ars_classify.py:32-48', 'phase22a/ars_classify.py:99-106', 'phase22a/ars_classify.py:118-124']

NFORM = ("n of one call = size of t_synth for band q = sum over a in [1,q_max] with gcd(a,q)=1 of (#{t_i > q/a} - 1) "
         "(chunks with <2 passage points skipped; fano runs only if this is >= 50). It varies per q band; the band "
         "count of numerators is phi-like: q_max=30 -> 30 (q=1) down to 8 (q=30); q_max=200 -> 200 (q=1) down to 54 (q=30-type). ")
APPROX = ("n_range is the reader's arithmetic on the recorded/declared event count (not on data): t_i ~ t0 + i*d assumed "
          "for the #{t_i <= q/a} drop term, so the endpoints are approximate to a few events per numerator. ")

def jqp_windows(qmax):
    return (f"fano_curve defaults on t_synth (joint_q_profile q_max={qmax}): mean spacing of t_synth is 1 by construction "
            "(every chunk divided by its own mean), so T is in mean spacings: 30 log-spaced T in [2, 0.5*(t_synth[-1]-t_synth[0])] "
            "~ [2, 0.5*(n-1)], non-overlapping windows anchored at t_synth[0] (n_bins<5 -> NaN); plus F_at_1, F_at_5, F_at_20 at "
            "T = 1, 5, 20 mean spacings (F_at_1/F_at_5 stored as F_T1_q/F_T5_q).")

rows = []
def row(claim, call_path, inp, source, kind, pre, n, n_values, n_range, n_over, n_ev, windows, wms, rig, rig_ev, onv, ev, notes):
    rows.append(dict(claim=claim, entry=E, call_path=call_path, input=inp, source=source, source_kind=kind,
                     preprocessing=pre, n=n, n_values=n_values, n_range=n_range, n_varies_over=n_over,
                     n_evidence=n_ev, windows=windows, windows_mean_spacings=wms, rigidity=rig,
                     rigidity_evidence=rig_ev, on_verdict_path=onv, evidence=ev, notes=notes, grade='READER'))

# ---------- shared pieces ----------
CLS_PRE = ("phase22a/ars_classify.unfold_unit_mean: positive diffs, if >1500 spacings stride-decimate sp[::S//1500] "
           "(S in (1500,3000) -> no decimation), divide by GLOBAL mean, cumsum from 0 -> M+1 points with M in [S, ...]: "
           "M = S if S<=1500 else ceil(S/floor(S/1500)) in [1500, 2999]; then joint_q_profile(q_max=30, min_events_per_q=30) "
           "-> per q: passage t*a/q - 1 > 0, per-(a,q) sp/sp.mean(), pooled over a -> t_synth = cumsum(pooled) -> fano_curve(t_synth). ")
NOT_V_CLS = ("no: F_T1_q/F_T5_q are not read by joint_quadrant_diagnostic (reads rep_int_q, ks_gue_q, rf), "
             "nor by classify (rep_med, rep_med_signed, ks_gue_med, primary) nor by per_q_columns.")

ALLEN_RIG = 'NONRIGID:legacy record measured Allen V1 drifting-gratings unit trains SUPER_POISSON (93/100 cells, 0 RIGID_GUE) and "all cells intrinsically clustered"'
ALLEN_RIG_EV = ['cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:357-363', 'cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:376-379', 'RESULTS.md:5942-5945']
PVC_RIG = 'NONRIGID:legacy record measured pvc-11 cells CLUSTERED (99.4% of 1,159 records, binomial rail test; repaired Brody q median -0.373)'
PVC_RIG_EV = ['phase32b/RAIL_AS_DETECTOR.md:90', 'EPISTEMIC_STATE.md:2336-2338']
POP_RIG = 'LATTICE'
POP_RIG_EV = ['phase24/run_h2.py:85-89', 'phase22a/population_events.py:118-130']

r_unit = span(rng_(399, 30, 1, 0), rng_(2999, 30, 1, 0))      # M in [399, 2999]
r_pop_any = span(rng_(1500, 30, 1, 0), rng_(2999, 30, 1, 0))  # S>1500 assumed

def allen_drift_row(claim, cp, scope, onv_note, extra_ev=(), extra_notes=''):
    row(claim, cp,
        'Allen V1 per-unit drifting_pooled spike train (' + scope + ')',
        LIVE.replace('criticality_tool/', '') + 'allen_cache/session_<id>/session_<id>.nwb (units/spike_times, intervals drifting_gratings_presentations); sessions from allen_cache/phase24_candidate_sessions.csv',
        'data',
        'AllenRecording.concatenated_spikes_drifting(unit): all drifting-grating presentations stitched end to end, gap_sec=0, times in seconds; units with >= 400 spikes (H1_MIN_SPIKES). ' + CLS_PRE,
        None, None, r_unit, 'per unit (n_events_in >= 400 sets M in [399, 2999]) and per q band (30 bands)',
        ['phase24/run_h1.py:49', 'phase24/loader.py:104-123', 'phase22a/ars_classify.py:37-48'] + list(extra_ev),
        jqp_windows(30), [1, 5, 20], ALLEN_RIG, ALLEN_RIG_EV, 'no',
        ['phase24/run_h1.py:57-60'] + CLS_EV + JQP_EV + NOTV_EV + list(extra_ev),
        NFORM + APPROX + 'Per-unit spike counts are in data/phase24_results/*h1*_ars.parquet (n_events_in/n_events_used), not read here; the range spans M=399 (q=30) to M=2999 (q=1). ' + onv_note + ' ' + NOT_V_CLS + ' ' + extra_notes)

def pvc_rows(claim, onv_note, allen=True, allen_scope='12 sessions, phase24/run_per_session_h1.py', allen_cp=None):
    cp = 'phase22a/h1_per_unit_ars.py:main -> _classify_one -> Recording.concatenated_spikes(unit) -> ars_classify.classify -> unfold_unit_mean -> arithmetic_toolkit.joint_q_profile(q_max=30) -> fano_curve(t_synth) per q'
    row(claim, cp,
        'pvc-11 per-unit pooled spike train (all H1-passing (recording, unit) pairs; verdict uses the gratings units, n=210)',
        LIVE + 'data/pvc-11/data_and_scripts/{spikes_spontaneous,spikes_gratings,spikes_movies}/*.mat via phase22a/loader.load',
        'data',
        'Recording.concatenated_spikes(unit): gratings = 12 directions x trials, each trial cut to [0.28, 1.28) s and stitched end to end (gap 0, condition-major); movies = 30 s trials stitched; spontaneous = raw. Units pass SNR>=2, rate>=1 Hz, >= 400 spikes. ' + CLS_PRE,
        None, None, r_unit, 'per unit (M in [399, 2999]) and per q band (30 bands)',
        ['phase22a/unit_select.py:50-54', 'phase22a/h1_per_unit_ars.py:55-63', 'phase22a/ars_classify.py:37-48'],
        jqp_windows(30), [1, 5, 20], PVC_RIG, PVC_RIG_EV, 'no',
        ['phase22a/h1_per_unit_ars.py:47-79', 'phase22a/loader.py:76-122'] + CLS_EV + JQP_EV + NOTV_EV,
        NFORM + APPROX + 'Per-unit counts live in data/phase22a_results/h1_classifications.parquet (n_events_in / n_events_used), not read. Gratings trains stitch 1.0 s trial windows, so trial boundaries sit on a 1 s grid (stimulus-locked rate steps). ' + onv_note + ' ' + NOT_V_CLS)
    row(claim, 'phase22a/h1_per_unit_ars.py:main (dir_jobs) -> _classify_one(condition=d) -> Recording.concatenated_spikes(unit, condition=d) -> classify -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
        'pvc-11 per-unit per-direction grating train (12 directions x gratings units; run by the same script, not the H1 statistic)',
        LIVE + 'data/pvc-11/data_and_scripts/spikes_gratings/data_monkey{1,2,3}_gratings.mat',
        'data',
        'one direction\'s trials, each cut to [0.28,1.28) s and stitched (gap 0); classify returns before joint_q_profile if < 30 events. ' + CLS_PRE,
        None, None, span(rng_(29, 30, 1, 0), rng_(2999, 30, 1, 0)), 'per (unit, direction) (n_events_in >= 30 for the site to run) and per q band',
        ['phase22a/ars_classify.py:96-103', 'phase22a/h1_per_unit_ars.py:97-99'],
        jqp_windows(30), [1, 5, 20], PVC_RIG, PVC_RIG_EV, 'no',
        ['phase22a/h1_per_unit_ars.py:60-63', 'phase22a/h1_per_unit_ars.py:95-99'] + CLS_EV + JQP_EV,
        NFORM + APPROX + 'Lower end is the n_in=30 gate (M=29). Output h1_classifications_grating_dirs.parquet; the claim\'s verdict does not read it. ' + NOT_V_CLS)
    if allen:
        allen_drift_row(claim, allen_cp or 'phase24/run_per_session_h1.py:main -> process_session -> run_h1._classify_one -> ars_classify.classify -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
                        allen_scope, onv_note, extra_ev=('phase24/run_per_session_h1.py:52-60',))

# ================= 1 ALLEN_PHASE24_REPLICATION =================
C = 'ALLEN_PHASE24_REPLICATION'
allen_drift_row(C, 'phase24/run_per_session_h1.py:main -> process_session -> run_h1._classify_one -> ars_classify.classify -> unfold_unit_mean -> joint_q_profile(q_max=30) -> fano_curve(t_synth) per q',
                '12 brain_observatory_1.1 sessions', 'Verdict reads ks_gue_med / rep_med partial rho and Fisher-z meta.', extra_ev=('phase24/run_per_session_h1.py:52-60',))
H2PS_PRE = ('build_unit_matrix_chunks(w ms bins, chunks of the condition stitched) -> extract_events: bins with >= k co-active units, event time (bin_idx+0.5)*w (on a w-ms grid); ')
row(C, 'phase24/run_per_session_h2.py:main -> process_session -> extract_events -> ars_classify.classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
    'Allen population synchronous events, real (12 sessions x {natural_movie_one, drifting_pooled, spontaneous} x {default k=5 w=5ms, per-session rate-matched (k,w)})',
    LIVE.replace('criticality_tool/', '') + 'allen_cache/session_<id>/session_<id>.nwb; rate-matched (k,w) from ' + LIVE + 'data/phase24_results/rate_matched_configs.parquet',
    'derived', H2PS_PRE + CLS_PRE, None, None, r_pop_any,
    'per (session, condition, config) event count and per q band',
    ['phase24/run_per_session_h2.py:172-183', 'phase22a/ars_classify.py:37-48'],
    jqp_windows(30), [1, 5, 20], POP_RIG, ['phase24/run_per_session_h2.py:76-79'], 'no',
    ['phase24/run_per_session_h2.py:160-195'] + CLS_EV + JQP_EV + NOTV_EV,
    NFORM + APPROX + 'Event counts per (session, condition, config) are in per_session_h2_population.parquet (n_events), not read; range assumes S > 1500 events (true for the triage session: 48,927-53,866 events at k=5,w=5ms, RESULTS.md:5859-5862); if a rate-matched config gave S <= 1500, M = S and n is smaller. Lattice: every event sits on the w-ms bin-centre grid, so unit-mean spacings are integer multiples of w/mean_spacing. Verdict = per-q rep_int_q > surrogate 95th pct and quadrant difference (survives_at_any_q). ' + NOT_V_CLS)
row(C, 'phase24/run_per_session_h2.py:process_session -> surrogate_{rate_matched_poisson,cell_shuffle,ln_evoked} -> extract_events -> classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
    'Allen population-event surrogates (rate_matched_poisson, cell_shuffle, ln_evoked where a template applies; 5 seeds per session x condition x config)',
    'generator phase24/run_per_session_h2.py:surrogate_rate_matched_poisson / surrogate_cell_shuffle / surrogate_ln_evoked(real unit matrix, rng=default_rng(seed)) on the real session matrix',
    'generator', 'surrogate unit-count matrix on the same w-ms bins -> extract_events (>= k co-active bins) -> ' + CLS_PRE,
    None, None, r_pop_any, 'per (session, condition, config, surrogate, seed) and per q band',
    ['phase24/run_per_session_h2.py:225-234'], jqp_windows(30), [1, 5, 20], POP_RIG,
    ['phase24/run_per_session_h2.py:76-79', 'phase24/run_per_session_h2.py:99-129'], 'no',
    ['phase24/run_per_session_h2.py:118-158', 'phase24/run_per_session_h2.py:225-240'] + CLS_EV + JQP_EV,
    NFORM + APPROX + 'Surrogate event counts not in the text record; range assumes > 1500 events. Poisson-generated counts, but events are still bin centres on the w-ms grid (lattice-supported). ' + NOT_V_CLS)
row(C, 'phase24/run_sensitivity_grid.py:main -> extract_events(mat, w_ms, k) -> ars_classify.classify(return_full=False, q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
    'Allen population events, real, (k, w) sensitivity grid: K_GRID {5,8,12,17} x W_GRID {5,10,20} ms x 12 sessions x 3 conditions (432 calls)',
    LIVE.replace('criticality_tool/', '') + 'allen_cache/session_<id>/session_<id>.nwb',
    'derived', H2PS_PRE + CLS_PRE, None, None,
    span(rng_(29, 30, 1, 0), rng_(2999, 30, 1, 0)), 'per (session, condition, k, w) and per q band',
    ['phase24/run_sensitivity_grid.py:42-43', 'phase24/run_sensitivity_grid.py:120-126'],
    jqp_windows(30), [1, 5, 20], POP_RIG, ['phase24/run_sensitivity_grid.py:69-73'], 'no',
    ['phase24/run_sensitivity_grid.py:120-130'] + CLS_EV + JQP_EV,
    NFORM + APPROX + 'Only event_rate_hz from this grid is used (to pick the rate-matched (k,w)); at k=17 counts may fall below 1500 or even 30, so the lower bound is the n_in=30 gate. Counts in sensitivity_grid.parquet, not read. ' + NOT_V_CLS)

# ================= 2 ALLEN_SINGLE_SESSION_TRIAGE =================
C = 'ALLEN_SINGLE_SESSION_TRIAGE'
TRI_SRC = LIVE.replace('criticality_tool/', '') + 'allen_cache/session_732592105/session_732592105.nwb'
for cond, fn, rig, rigev, note in [
        ('drifting_pooled', 'concatenated_spikes_drifting', ALLEN_RIG, ALLEN_RIG_EV, 'This is the H1 input (n=91 units in the partial rho).'),
        ('natural_movie_one', 'concatenated_spikes_natural_movie_one', 'UNCLEAR', [], 'Classified by run_h1 but not in the H1 verdict; no legacy measurement of its clustering found for this condition.'),
        ('spontaneous', 'concatenated_spikes_spontaneous', 'UNCLEAR', [], 'Classified by run_h1 but not in the H1 verdict; blocks >= 5 s; no legacy measurement of its clustering found for this condition.')]:
    row(C, f'phase24/run_h1.py:main -> rec.{fn}(uid) -> _classify_one -> ars_classify.classify -> unfold_unit_mean -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
        f'Allen session 732592105 per-unit {cond} spike train (units with >= 400 spikes)', TRI_SRC, 'data',
        f'AllenRecording.{fn}: presentations/blocks stitched end to end, gap_sec=0, seconds. ' + CLS_PRE,
        None, None, r_unit, 'per unit (M in [399, 2999]) and per q band',
        ['phase24/run_h1.py:49', 'phase24/run_h1.py:189-199', 'phase22a/ars_classify.py:37-48'],
        jqp_windows(30), [1, 5, 20], rig, rigev, 'no',
        ['phase24/run_h1.py:57-60', 'phase24/loader.py:104-163'] + CLS_EV + JQP_EV + NOTV_EV,
        NFORM + APPROX + note + ' Per-unit counts in data/phase24_results/h1_classifications.parquet, not read. ' + NOT_V_CLS)
for cond, nev in [('drifting_pooled', 50172), ('natural_movie_one', 48927), ('spontaneous', 53866)]:
    M = nq.M_after_cap(nev - 1)
    row(C, 'phase24/run_h2.py:main -> build_unit_matrix_from_chunks -> extract_events_synchronous(5 ms, k=5) -> ars_classify.classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
        f'Allen session 732592105 population synchronous events, real, {cond} ({nev:,} events)', TRI_SRC, 'derived',
        f'5 ms bins of all QC V1 units over the stitched {cond} chunks; events = bin centres with >= 5 co-active units; unfold_unit_mean: S={nev-1} spacings -> stride floor(S/1500) -> M={M} unit-mean spacings; joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
        None, None, rng_(M, 30, 1, 0), 'per q band (30 bands); input event count fixed',
        ['RESULTS.md:5859-5862', 'phase22a/ars_classify.py:37-48'], jqp_windows(30), [1, 5, 20], POP_RIG, POP_RIG_EV, 'no',
        ['phase24/run_h2.py:170-185'] + CLS_EV + JQP_EV + NOTV_EV,
        NFORM + APPROX + f'M = {M} follows from the recorded event count (assumes all spacings positive, true for distinct bin centres). Verdict (H2) reads rep_med / rep_int_per_q and quadrants. ' + NOT_V_CLS)
row(C, 'phase24/run_h2.py:main -> surrogate_rate_matched_poisson / surrogate_cell_shuffle -> extract_events_synchronous -> classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
    'Allen session 732592105 population-event surrogates (rate_matched_poisson, cell_shuffle; 5 seeds x 3 conditions)',
    'generator phase24/run_h2.py:surrogate_rate_matched_poisson / surrogate_cell_shuffle(real 5 ms unit matrix, rng=default_rng(seed)), seeds 0-4',
    'generator', 'surrogate count matrix on the same 5 ms bins -> >= 5 co-active bins -> ' + CLS_PRE,
    None, None, r_pop_any, 'per (condition, surrogate, seed) and per q band',
    ['phase24/run_h2.py:203-207'], jqp_windows(30), [1, 5, 20], POP_RIG, ['phase24/run_h2.py:85-89', 'phase24/run_h2.py:119-136'], 'no',
    ['phase24/run_h2.py:186-213'] + CLS_EV + JQP_EV,
    NFORM + APPROX + 'Surrogate event counts not in the text record (h2_surrogate_classifications.parquet n_events, not read); range assumes > 1500 events. Lattice-supported (5 ms bin centres) although count-generated. ' + NOT_V_CLS)

# ================= 3 BAND_INVARIANCE_7TER10 =================
row('BAND_INVARIANCE_7TER10', 'none: the claim is an architecture statement; its dependency reaches fano_curve only through the function joint_q_profile, and the cited acceptance scripts run_padic_v3.py (padic_per_band) and run_padic_v4.py (padic_amplitude_v4) never call joint_q_profile or fano_curve',
    'not run on the claim\'s path', 'none', 'none', 'none', None, None, None, None, [],
    'n/a', None, 'UNCLEAR', [], 'no',
    ['run_padic_v3.py:28', 'run_padic_v3.py:79', 'run_padic_v4.py:23', 'arithmetic_toolkit.py:765-775', 'arithmetic_toolkit.py:789-794'],
    'No run of the claim reaches the site. The theorem cites the per-(a,q) sp/sp.mean() step (arithmetic_toolkit.py:774) of joint_q_profile; fano_curve sits downstream of it in the same function but no claim run executes it. Class UNCLEAR only because there is no input.')

# ================= 4 BINANCE_BTC_RANDOM =================
row('BINANCE_BTC_RANDOM', 'run_phase15_cross_signal.py:main -> load_binance -> _subsample -> arithmetic_toolkit.joint_q_profile(q_max=200, min_events_per_q=30) -> fano_curve(t_synth) per q',
    'Binance BTCUSDT trade times, 2024-01-01, stride-subsampled to 2000',
    LIVE + 'data/binance/spot/daily/trades/BTCUSDT/BTCUSDT-trades-2024-01-01.csv (1,114,623 rows)', 'data',
    'col time (ms) / 1000 -> sort -> secs - secs[0] (seconds from first trade, no unfolding, duplicates kept) -> _subsample: step = 1114623//2000 = 557, t[::557][:2000] -> 2000 events over ~86,400 s (mean spacing ~43 s) -> joint_q_profile on the raw seconds: per q, passage = t*a/q - 1 > 0 (drops t <= q/a s, i.e. the first event and any within q/a s), per-(a,q) unit-mean, pooled over the a coprime to q in [1,200] -> t_synth -> fano_curve.',
    None, None, rng_(1999, 200, 86400 / 2000, 0), 'per q band (200 bands); input fixed at 2000 events',
    ['RESULTS.md:2462', 'run_phase15_cross_signal.py:39-48', 'run_phase15_cross_signal.py:145-155'],
    jqp_windows(200), [1, 5, 20], 'UNCLEAR',
    ['RESULTS.md:2124-2125', 'EPISTEMIC_STATE.md:1370-1374'], 'no',
    ['run_phase15_cross_signal.py:224-225'] + JQP_EV + NOTV_EV,
    NFORM + APPROX + 'Row count from wc -l of the csv (no header). Rigidity left UNCLEAR on conflicting record: Phase 14 measured the full-rate day super-Poissonian/clustered (RESULTS.md:2116, 2124-2125), but the 2026-07-12 audit reads this stride-2000 Phase 15 input as "genuine weak repulsion" (0/185 exact-0, EPISTEMIC_STATE.md:1372-1374). Verdict = modal quadrant (rep_int_q, RF spike); ' + NOT_V_CLS)

# ================= 5 CROSSDOMAIN_PULSAR_33A =================
C = 'CROSSDOMAIN_PULSAR_33A'
PUL_NOTE = ('The claim\'s verdict rests on phase33a/pilot_direct_stats.py (no fano_curve); pilot_ars_runs.py is the full-engine pilot that the findings say was replaced because joint_q_profile was too slow / pathological on ~5e8 s spans (live data/phase33a_results/PHASE33A_FINDINGS.md:123-129), and its declared output pilot_classifications.parquet is absent from the live tree (ls of data/phase33a_results), so this path may never have completed. ')
PUL_SRC = LIVE + 'data/phase33a_results/{B1855+09,J0030+0451,J0613-0200,J1909-3744,J0740+6620}.feather (column toas, seconds)'
ra = [rng_(2999, 30, 1, 1e9)]
row(C, 'phase33a/pilot_ars_runs.py:main -> run_one(raw, "raw_toas") -> arithmetic_toolkit.joint_q_profile(q_max=30) -> fano_curve(t_synth)',
    'NANOGrav 15-yr raw TOAs, 5 pulsars, random subsample to 3000 each (Mode A)', PUL_SRC, 'data',
    'rng(0).choice(len, 3000, replace=False) sorted (all five pulsars have 7,758-35,037 TOAs > 3000); events - events[0] (seconds, no unfolding) -> joint_q_profile(q_max=30) directly on seconds: passage > 0 drops the t=0 event and any TOA within q/a <= 30 s of the first -> t_synth per q -> fano_curve.',
    None, None, [8 * 2998 - 8 * 50, 30 * 2998], 'per q band (30 bands); 3000 events per pulsar',
    ['phase33a/pilot_ars_runs.py:44', 'phase33a/pilot_ars_runs.py:116-125', 'live:data/phase33a_results/PHASE33A_FINDINGS.md:141-145'],
    jqp_windows(30), [1, 5, 20], 'NONRIGID:legacy record measured raw-TOA spacings super-Poissonian (CV 9.7-14.7, mass<0.3 96-98%, ~50 near-coincident TOAs per epoch)',
    ['EPISTEMIC_STATE.md:1000-1005', 'live:data/phase33a_results/PHASE33A_FINDINGS.md:141-155'], 'no',
    ['phase33a/pilot_ars_runs.py:55-70'] + JQP_EV,
    PUL_NOTE + NFORM + 'Upper bound A(q)*2998 assumes only the t=0 TOA drops; same-epoch TOAs within 30 s of the first can drop a few more per numerator (lower bound allows <= 50 per numerator at q=30). ' + 'Even on this path the outputs read are median ks_gue_q / rep_int_q.')
for pul, nE in [('B1855+09', 147), ('J0030+0451', 289), ('J0613-0200', 331), ('J1909-3744', 572), ('J0740+6620', 294)]:
    row(C, 'phase33a/pilot_ars_runs.py:main -> epoch_collapse(eps=3600 s) -> run_one(epoch, "epoch_collapsed") -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
        f'NANOGrav {pul} epoch-collapsed TOAs (Mode B, {nE} epochs)', LIVE + f'data/phase33a_results/{pul}.feather', 'data',
        'sorted TOAs, keep first of each run with gaps <= 3600 s; events - events[0] (seconds) -> joint_q_profile(q_max=30): only the t=0 event fails passage > 0 (all other epochs are > 3600 s later), so each numerator chunk has n-2 spacings -> t_synth -> fano_curve.',
        None, None, [8 * (nE - 2), 30 * (nE - 2)], 'per q band: n(q) = (#a <= 30 coprime to q) * (n_epochs - 2)',
        ['live:data/phase33a_results/PHASE33A_FINDINGS.md:157-163', 'phase33a/pilot_ars_runs.py:47-52'],
        jqp_windows(30), [1, 5, 20], 'NONRIGID:legacy record measured epoch-collapsed spacings CV 1.2-2.5 (super-Poissonian, observation-cadence clumping)',
        ['EPISTEMIC_STATE.md:1006-1012', 'live:data/phase33a_results/PHASE33A_FINDINGS.md:157-173'], 'no',
        ['phase33a/pilot_ars_runs.py:137-140'] + JQP_EV,
        PUL_NOTE + f'n_epochs = {nE} from the pilot_direct_stats Mode B table (same epoch_collapse function, eps 3600 s); pilot_ars_runs itself recorded nothing in the live tree. Cadence is monthly-ish blocks, not a strict grid.')
row(C, 'phase33a/pilot_ars_runs.py:run_one -> sur = sort(uniform(0, dur, n)) -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
    'rate-matched uniform surrogates for each pulsar x mode (N_SEEDS = 2)',
    'generator phase33a/pilot_ars_runs.py:run_one: np.random.default_rng(20260511+seed).uniform(0, dur, size=n), seeds 0,1',
    'generator', 'sorted iid uniform times on [0, dur] seconds (no unfolding) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
    None, None, [8 * 145, 30 * 2999], 'per (pulsar, mode, seed): n_events = 3000 (Mode A) or 147/289/331/572/294 (Mode B); per q band',
    ['phase33a/pilot_ars_runs.py:76-82'], jqp_windows(30), [1, 5, 20], 'NONRIGID:iid uniform (binomial/Poisson) surrogate generator',
    ['phase33a/pilot_ars_runs.py:78'], 'no', ['phase33a/pilot_ars_runs.py:73-90'] + JQP_EV,
    PUL_NOTE + NFORM + 'n(q) ~ A(q)*(n-1) since almost no uniform draw falls below q/a s.')

# ================= 6 CROSS_ENGINE_INDEP_AXES =================
pvc_rows('CROSS_ENGINE_INDEP_AXES', 'Verdict reads cross-session Spearman of f1f0_repmed_rho (rep_med) vs p7_score (padic v4); fano outputs unused.',
         allen_scope='12 sessions classified by phase24/run_per_session_h1.py; the cross-engine verdict uses the 6 sessions with per-window p-adic')

# ================= 7 DSI_KSGUE =================
pvc_rows('DSI_KSGUE', 'Verdict reads partial rho(ks_gue_med, DSI); the Allen arm (meta-fixed +0.269) is included because the claim text quotes it although the dep list names only the pvc-11 path.')

# ================= 8 ESTIMAND_CENSUS_CLOSED =================
row('ESTIMAND_CENSUS_CLOSED', 'none: the claim is a static AST census of code sites (lcap/ESTIMAND_CENSUS.md); run_phase17_limits.py and run_phase17_pure_recovery.py are CITED as exemplary sites, not executed by the census',
    'not run on the claim\'s path', 'none', 'none', 'none', None, None, None, None, [], 'n/a', None, 'UNCLEAR', [], 'no',
    ['lcap/ESTIMAND_CENSUS.md:149-160', 'lcap/ESTIMAND_CENSUS.md:187', 'lcap/ESTIMAND_CENSUS.md:206-207'],
    'The census reads code; nothing in the claim calls joint_q_profile/fano_curve. If the cited scripts were run, run_phase17_limits.py feeds joint_q_profile(q_max=30) on generator inputs (see FM_SAMPLE_SIZE_BY_CLASS rows). Class UNCLEAR only because there is no input.')

# ================= 9 F1F0_REPMED =================
pvc_rows('F1F0_REPMED', 'Verdict reads Spearman(rep_med[_signed], F1/F0) per substrate and the Fisher-z contrast; the Allen arm (910 units, 12 sessions, re-verified R-184) is included because the contrast is the claim\'s statistic.')

# ================= 10 FM_FINDPEAKS_AUTOCORR_RHYTHM =================
fp_n = [40, 121, 126, 131, 130, 118, 124, 123, 128, 125, 117, 120, 123, 120, 113, 112, 114, 114, 109, 112, 109, 115, 107, 104, 110, 114, 118, 111, 120, 117, 123, 133, 132, 130, 131, 127, 122]
row('FM_FINDPEAKS_AUTOCORR_RHYTHM', 'run_phase13_layer_sweep.py:main -> find_peaks(norms_i, prominence=0.3) -> arithmetic_toolkit.full_analysis(q_max=8, ramanujan_q_max=200) -> fano_curve(t) (t = the peak positions themselves)',
    'Qwen2.5-3B residual-norm peak positions per layer (37 layers incl. embedding) on NATURAL_TEXT',
    'generator run_phase13_layer_sweep.py:main (Qwen/Qwen2.5-3B fp16 forward pass on llm_cascade.NATURAL_TEXT, seq_len 404); record ' + LIVE + 'data/phase13_layer_sweep.json',
    'derived', 'per layer: norms of hidden state [seq_len], drop token 0 (403 values), scipy find_peaks(prominence=0.3) (fallback prominence max(0.05, 0.1*std) if < 2 peaks) -> integer token indices as float -> full_analysis sorts and calls fano_curve(t) directly (no unfolding, no band pooling).',
    None, sorted(set(fp_n)), [40, 133], 'per layer: layer 0 (embedding) 40 events; layers 1-36 104-133 events',
    ['live:data/phase13_layer_sweep.json (per_layer[*].n_events)', 'run_phase13_layer_sweep.py:96-116'],
    'fano_curve defaults on t in token units: mean_sp = mean gap (~403/n tokens: ~10 at layer 0, ~3-3.9 at layers 1-36); 30 log-spaced T in [2*mean_sp, 0.5*(t[-1]-t[0])], non-overlapping windows from t[0]; F_at_1, F_at_5, F_at_20 at T = 1, 5, 20 mean spacings (F_at_5 stored per layer).',
    [1, 5, 20], 'LATTICE',
    ['run_phase13_layer_sweep.py:97-102', 'RESULTS.md:10690-10699', 'diagnose_phase17_sigma_saturation.py:19-26'], 'no',
    ['arithmetic_toolkit.py:655-713', 'arithmetic_toolkit.py:688', 'arithmetic_toolkit.py:458-517', 'run_phase13_layer_sweep.py:108-122'],
    'n per layer read from the run record JSON (layer: n) = ' + json.dumps(dict(enumerate(fp_n))) + '. Events are integer token positions (dense integer grid, mean gap ~3 tokens; the legacy record calls them quasi-uniform, rep_int 0.900, mass<0.3 = 0). The verdict reads rep_int (pair_correlation_full on raw positions) and mass03; F_at_5 is stored but not read by the claim. Site called once per layer with >= 20 events (all 37).')

# ================= 11-13, 15: diagnose_phase17_sigma_saturation =================
DIAG_CP = 'diagnose_phase17_sigma_saturation.py:main -> report(label, t) -> arithmetic_toolkit.joint_q_profile(t, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q'
def diag_rows(claim, onv_note):
    row(claim, DIAG_CP, 'uniform_jitter calibrators sigma in {0.05, 0.10, 0.15, 0.20}, n_events=1000, seed 0',
        'generator field_generator.generate("uniform_jitter", {sigma}, n_events=1000, seed=0) -> signal_gen.make_uniform_jitter(1000, sigma, seed=0): t_n = n + sigma*N(0,1), n=1..1000, sorted, collisions resolved',
        'generator', 'none (raw t ~ 1..1000, unit spacing) -> joint_q_profile(q_max=30): per q, passage t*a/q-1 > 0, per-(a,q) unit mean, pooled -> t_synth -> fano_curve.',
        None, None, rng_(999, 30, 1, 1), 'per sigma (4 inputs, same n) and per q band (30 bands)',
        ['diagnose_phase17_sigma_saturation.py:84-86', 'signal_gen.py:195-209'], jqp_windows(30), [1, 5, 20], 'LATTICE',
        ['signal_gen.py:196-202', 'field_generator.py:53-59'], 'no',
        ['diagnose_phase17_sigma_saturation.py:68-77'] + JQP_EV,
        NFORM + APPROX + onv_note + ' report() reads rep_int_q only.')
    row(claim, DIAG_CP, 'random-integer support, density 0.27 (124 integer positions in [0, 460), no jitter)',
        'generator diagnose_phase17_sigma_saturation.py:main: np.random.default_rng(0).choice(460, size=124, replace=False), sorted, float',
        'generator', 'none (raw integer positions, mean gap ~3.7) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
        None, None, rng_(123, 30, 460 / 124, 0), 'per q band (30 bands); 124 events',
        ['diagnose_phase17_sigma_saturation.py:94-98'], jqp_windows(30), [1, 5, 20], 'LATTICE',
        ['diagnose_phase17_sigma_saturation.py:92-98'], 'no',
        ['diagnose_phase17_sigma_saturation.py:68-77'] + JQP_EV,
        NFORM + APPROX + 'Integer-supported (random subset of the integer lattice, density 0.27). ' + onv_note)
    row(claim, DIAG_CP, 'random-integer support + U(-0.4, 0.4) jitter (same 124 positions)',
        'generator diagnose_phase17_sigma_saturation.py:main: t_int + default_rng(0) (continued stream).uniform(-0.4, 0.4, 124), sorted',
        'generator', 'none -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
        None, None, rng_(123, 30, 460 / 124, 0), 'per q band (30 bands); 124 events',
        ['diagnose_phase17_sigma_saturation.py:99-101'], jqp_windows(30), [1, 5, 20], 'LATTICE',
        ['diagnose_phase17_sigma_saturation.py:99-103'], 'no',
        ['diagnose_phase17_sigma_saturation.py:68-77'] + JQP_EV,
        NFORM + APPROX + 'Jittered thinned integer lattice. ' + onv_note)

diag_rows('FM_INTEGER_SPACING_CONFOUND', 'Claim statistic is mass_lt_0_3_q (random-integer block); the diagnosis flag the claim names does not exist in joint_q_profile at the pin; fano outputs unused.')
diag_rows('FM_REPINT_RESOLUTION_COLLAPSE', 'Claim statistic is std over q of rep_int_q on the uniform_jitter inputs; fano outputs unused.')
diag_rows('FM_REPINT_SIGNAL_LEVEL_SCALAR', 'Claim statistic is std over q of rep_int_q on the uniform_jitter inputs; fano outputs unused.')

# ================= 14 FM_SAMPLE_SIZE_BY_CLASS =================
C = 'FM_SAMPLE_SIZE_BY_CLASS'
LIM_CP = 'run_phase17_limits.py:main -> field_generator.generate(cls, params, n_events=n, seed) -> arithmetic_toolkit.joint_q_profile(t, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q'
for cls, gen, d, t0, rig, rigev, extra in [
        ('poisson', 'field_generator._gen_poisson(rate=1.0): cumsum(Exp(1))', 1, 1, 'NONRIGID:Poisson generator', ['field_generator.py:27-31'], ''),
        ('wigner_gue', 'field_generator._gen_wigner_beta(2.0) -> signal_gen.make_beta_ensemble_eigenvalues(n, beta=2, seed): Dumitriu-Edelman Hermite tridiagonal, semicircle-unfolded, central 80% bulk, unit mean spacing', 1, 1e9, 'RMT', ['signal_gen.py:118-151'], 'Unfolded values start near the trim index (~n/8), so at n=200 a few events fall below q/a<=30. '),
        ('uniform_jitter', 'field_generator._gen_uniform_jitter(sigma=0.10) -> signal_gen.make_uniform_jitter: t_n = n + 0.10*N(0,1)', 1, 1, 'LATTICE', ['signal_gen.py:195-209'], ''),
        ('periodic_q7', 'field_generator._gen_periodic(q=7, jitter=0.05): t_k = 7k + 0.35*N(0,1), k=1..n', 7, 7, 'LATTICE', ['field_generator.py:40-50'], '')]:
    rr = span(rng_(199, 30, d, t0), rng_(4999, 30, d, t0))
    row(C, LIM_CP, f'{cls} generator, n_events in {{200,500,1000,2000,5000}} x seeds 0,1,2',
        f'generator {gen}', 'generator',
        'none (raw generated t; joint_q_profile applies passage t*a/q-1 > 0, per-(a,q) unit mean, pooling) -> t_synth per q -> fano_curve.',
        None, None, rr, 'per n_events grid value (200..5000), per seed (3), per q band (30)',
        ['run_phase17_limits.py:32-34', 'run_phase17_limits.py:60-63'], jqp_windows(30), [1, 5, 20], rig, rigev, 'no',
        ['run_phase17_limits.py:45-70', 'bulk_recovery.py:109-158', 'bulk_recovery.py:159-190', 'bulk_recovery.py:217-262'] + JQP_EV,
        NFORM + APPROX + extra + 'At n_events=N the band n is ~A(q)*(N-1): N=200 -> ~[1550, 5970], N=5000 -> ~[39950, 149970]. Coverage verdict reads recover_* outputs (rep_int_q, rf_amplitude_q, or t itself for Poisson); none read F_T1_q/F_T5_q.')

diag_rows('FM_SIGMAHAT_GAP_POSITION', 'Claim is interpretive (no verdict statistic); the diagnostic it rests on reads rep_int_q only.')

# ================= 16 FM_THRESHOLD_UPCROSSING_TR =================
C = 'FM_THRESHOLD_UPCROSSING_TR'
TH_CP = 'run_phase17_threshold_induction.py:main -> threshold_upcross_events / argmax_jump_events -> measure -> arithmetic_toolkit.joint_q_profile(events, q_max=30, min_events_per_q=30) -> fano_curve(t_synth) per q'
for sig, mech, nmed, gen, rig, rigev, extra in [
        ('iid_exponential', 'threshold_upcross', 131, 'rng(seed).exponential(1.0, 1024) -> moving mean/std (window 50) -> up-crossings of mu + 1.0*sd', 'SUBPOISSON:up-crossing extractor has a 2-sample refractory (an up-crossing needs a below-threshold predecessor) on the integer index grid; record reads TR rep_int_q 0.338', ['run_phase17_threshold_induction.py:62-72', 'RESULTS.md:3227'], 'This is the claim\'s headline input (rep_int_q ~ 0.34). '),
        ('iid_poisson', 'threshold_upcross', 154, 'rng(seed).poisson(1.0, 1024) -> same up-crossing extractor', 'SUBPOISSON:same refractory up-crossing extractor on the integer grid; record reads TR rep_int_q 0.450', ['run_phase17_threshold_induction.py:62-72', 'RESULTS.md:3228'], ''),
        ('iid_uniform', 'threshold_upcross', 174, 'rng(seed).uniform(0, 1, 1024) -> same up-crossing extractor', 'SUBPOISSON:same refractory up-crossing extractor on the integer grid; record reads TR rep_int_q 0.500', ['run_phase17_threshold_induction.py:62-72', 'RESULTS.md:3229'], ''),
        ('iid_uniform_argmax', 'argmax_jump', 993, 'rng(seed).integers(0, 1024, 1024) -> positions i with |argmax[i]-argmax[i-1]| >= 16', 'LATTICE', ['run_phase17_threshold_induction.py:75-79', 'RESULTS.md:3230'], 'Nearly every integer index is an event (~993 of 1023), i.e. an almost-complete integer lattice. '),
        ('sticky_argmax_p=0.1', 'argmax_jump', 106, 'sticky argmax (redraw w.p. 0.1 per step) -> |delta| >= 16 positions', 'UNCLEAR', [], 'Bernoulli-like thinning of the integer grid (~0.1 per step); no reason on record to call it non-rigid or sub-Poissonian. ')]:
    dd = 1024 / nmed
    row(C, TH_CP, f'{sig} -> {mech} events (T=1024, 5 seeds)',
        f'generator run_phase17_threshold_induction.py:main seeds 0-4 (np.random.default_rng(seed)): {gen}', 'generator',
        'event positions are integer sample indices (float), passed raw to joint_q_profile(q_max=30) -> per q passage/unit-mean/pooling -> t_synth -> fano_curve; measure() skips the site if < 30 events.',
        None, None, rng_(nmed - 1, 30, dd, dd), 'per seed (event count varies; record gives the seed median) and per q band',
        [f'RESULTS.md:{ {"iid_exponential":3227,"iid_poisson":3228,"iid_uniform":3229,"iid_uniform_argmax":3230,"sticky_argmax_p=0.1":3231}[sig]}', 'run_phase17_threshold_induction.py:84-90'],
        jqp_windows(30), [1, 5, 20], rig, rigev, 'no',
        ['run_phase17_threshold_induction.py:84-109', 'run_phase17_threshold_induction.py:112-150'] + JQP_EV + NOTV_EV,
        NFORM + APPROX + extra + f'Event count is the record\'s across-seed median (~{nmed}); per-seed counts are in data/phase17_threshold_induction.parquet (not read), so n_range is computed at the median count. Verdict reads median rep_int_q and the quadrant; fano outputs unused.')

# ================= 17 FUNGAL_INTRINSIC_CLUSTERING =================
C = 'FUNGAL_INTRINSIC_CLUSTERING'
fr = rng_(1469, 200, 1, 1)
row(C, 'run_phase15_cross_signal.py:main -> load_fungal_pool -> joint_q_profile(q_max=200, min_events_per_q=30) -> fano_curve(t_synth); the 194/194 count is printed as a constant by arsrh/fungal_real_detector.py (commit 9ad46d6), produced by this path',
    'Adamatzky fungal spike pool, real (1,470 pooled unit-mean ISIs)',
    LIVE + 'fungi/Experiments Electrical Recordings/**/*.csv via run_fungal_nns.load_fungal_csv / detect_spikes', 'derived',
    'per channel: rolling-median baseline, threshold sigma in {6,4,3} picked for 20-150 spikes, min ISI 120 s; channels with >= 20 spikes: isi/isi.mean() per unit, concatenated (35 units, 1470 spacings) -> cumsum -> _subsample (no-op, 1470 <= 2000) -> joint_q_profile(q_max=200) -> per q passage/unit-mean/pooling over a coprime to q in [1,200] -> t_synth -> fano_curve.',
    None, None, fr, 'per q band (200 bands); input fixed at 1470 events',
    ['RESULTS.md:2460', 'arsrh/fungal_real_detector.py:86-89', 'run_phase15_cross_signal.py:158-190'],
    jqp_windows(200), [1, 5, 20], 'NONRIGID:legacy record measured the fungal pool super-Poissonian (mass<0.3 = 0.654 vs Poisson 0.26) and 194/194 exact-0 rep rows read as clustering detections',
    ['RESULTS.md:10220-10222', 'README.md:571-572', 'EPISTEMIC_STATE.md:1370-1372'], 'no',
    ['run_phase15_cross_signal.py:224-225', 'arsrh/fungal_real_detector.py:92'] + JQP_EV + NOTV_EV,
    NFORM + APPROX + 'Verdict (c) counts BL rows with |rep_int_q| < 1e-12; (a)/(b) are direct mass03 statistics that never reach joint_q_profile. ' + 'fano outputs unused.')
row(C, 'arsrh/fungal_real_detector.py:main -> make_null(units) -> deployed_detector -> joint_q_profile(q_max=200) -> fano_curve(t_synth)',
    'fungal floored-Poisson null (B = 12 draws, 35 units count/duration-matched)',
    'generator arsrh/fungal_real_detector.py:floored_poisson_unit(n_spikes, T=duration_h*3600, min_isi=120 s), RNG default_rng(20260724), units from ' + LIVE + 'data/fungal_results.json (n_spikes >= 20)',
    'generator', 'per unit floored-Poisson spikes -> isi>0 -> isi/isi.mean() -> concatenate -> cumsum -> _subsample(2000) (no-op at <= 1470) -> joint_q_profile(q_max=200) -> t_synth per q -> fano_curve.',
    None, None, fr, 'per null draw (12; ~1470 events each, fewer if a unit falls short of its count) and per q band (200)',
    ['arsrh/fungal_real_detector.py:44-69', 'arsrh/fungal_real_detector.py:86-89', 'arsrh/fungal_real_detector.py:95-100'],
    jqp_windows(200), [1, 5, 20], 'NONRIGID:Poisson generator with a 120 s dead-time floor (floor << mean unit ISI of hours)',
    ['arsrh/fungal_real_detector.py:44-57'], 'no',
    ['arsrh/fungal_real_detector.py:72-82'] + JQP_EV + NOTV_EV,
    NFORM + APPROX + 'Event count per draw follows the count anchor sum(n-1) = 1470 when every unit reaches its count. fano outputs unused.')

# ================= 18 GAUSS_EISENSTEIN_RW_VARIANCE =================
C = 'GAUSS_EISENSTEIN_RW_VARIANCE'
GE_RIG = 'SUBPOISSON:prime-angle sector counts measured below Poisson variance, sigma^2/(N/K) = min(1, 2 log K/log N) < 1 in the beta < 0.5 regime (Rudnick-Waxman)'
GE_RIG_EV = ['RESULTS.md:10038-10040']
for sub, gen, nfull, nsub, sector in [('gaussian', 'phase34d/gaussian_primes.py:gaussian_prime_angles(1e6, both_ideals=True)', 78351, 62680, 'pi/2'),
                                       ('eisenstein', 'phase34d/eisenstein_primes.py:eisenstein_prime_angles(1e6, both_factors=True)', 78463, 62770, 'pi/3')]:
    M = nq.M_after_cap(nsub - 1)
    row(C, 'phase34d/run_amendments.py:main -> run_seed_replicate_nns -> seed_replicate_nns -> ars_classify.classify(q_max=30) -> unfold_unit_mean -> joint_q_profile -> fano_curve(t_synth)',
        f'{sub} prime angles X=1e6, 20 random 80% subsamples ({nsub} of {nfull})',
        f'generator {gen}; subsample np.random.default_rng(s).choice(N_full, N_sub), s = 0..19', 'generator',
        f'sorted subsample * (N_sub/sector), sector = {sector} (Hecke uniform unfold) -> classify: unfold_unit_mean stride floor({nsub-1}/1500) -> M = {M} -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
        None, None, rng_(M, 30, 1, 0), 'per q band (30); 20 seeds with the same N_sub (M fixed if all spacings positive)',
        ['live:data/phase34d_results/nns_seed_replicates.json (N_full, N_sub)', 'phase34d/run_amendments.py:166-177', 'phase22a/ars_classify.py:37-48'],
        jqp_windows(30), [1, 5, 20], GE_RIG, GE_RIG_EV, 'no',
        ['phase34d/run_amendments.py:204-224'] + CLS_EV + JQP_EV + NOTV_EV,
        NFORM + APPROX + 'Stride decimation keeps every ~41st spacing, so the site sees a decimated spacing set, not the angle sequence. Verdict "BL in 20/20 seeds" reads primary (rep_int_q quadrants) and rep_med. ' + NOT_V_CLS)
for X, nfull, cap in [('1e5', 9567, False), ('1e5', 9567, True), ('1e6', 78351, False), ('1e6', 78351, True)]:
    S = (5000 if cap else nfull) - 1
    M = nq.M_after_cap(S)
    row(C, 'phase34d/run_prepilot_ars.py:main -> run_panel -> phase34c/survey_engine.nns_reproduction -> ars_classify.classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
        f'gaussian prime angles X={X}, {"capped to 5000 (stride) " if cap else "full "}Hecke-unfolded ({5000 if cap else nfull} events)',
        f'generator phase34d/gaussian_primes.py:gaussian_prime_angles({X}, both_ideals=True)', 'generator',
        f'unfolded = angles * (N/(pi/2)); {"phase34c/survey_engine.cap_events(cap=5000) stride decimation; " if cap else ""}classify: unfold_unit_mean S={S} -> M={M} -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
        None, None, rng_(M, 30, 1, 0), 'per q band (30); single call per panel',
        ['live:data/phase34d_results/gaussian_prepilot_ars.json (n_events_in / n_events_used = %d)' % (M + 1), 'phase34d/run_prepilot_ars.py:163-178'],
        jqp_windows(30), [1, 5, 20], GE_RIG, GE_RIG_EV, 'no',
        ['phase34c/survey_engine.py:197-217', 'phase34c/survey_engine.py:64-70'] + CLS_EV + JQP_EV,
        NFORM + APPROX + 'Pre-pilot panel; Poisson/CUE surrogates of this script go only to rf_mode_B, not to fano. ' + NOT_V_CLS)

# ================= 19 H1 =================
pvc_rows('H1', 'Verdict reads partial rho(ks_gue_med, OSI | mean_rate); the Allen arm (meta-fixed +0.363) is included because the claim text quotes it although the dep list names only the pvc-11 path.')

# ================= 20 H2 =================
C = 'H2'
for rec, nev, nunits in [('monkey1_natural_movie', 87000, 74), ('monkey2_gratings_movie', 164000, 104)]:
    Ms = sorted({nq.M_after_cap(s) for s in range(nev - 600, nev + 600)})
    rr = span(*[rng_(m, 30, 1, 0) for m in (Ms[0], Ms[-1])])
    row(C, 'phase22a/h2_population.py -> build_unit_matrix -> population_events.extract_events(5 ms, k=5) -> ars_classify.classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth) (real row of h2_population_classifications.parquet read by phase22b/pass_e_tighten_seeds.py)',
        f'pvc-11 {rec} population synchronous events, real (~{nev//1000}K events, {nunits} H2 units)',
        LIVE + f'data/pvc-11/data_and_scripts/spikes_movies/data_{rec.replace("_natural_movie","_natural_movie").replace("monkey","monkey")}.mat via phase22a/loader.load',
        'derived', 'H2-passing units -> 5 ms count matrix over stitched 30 s trials -> events = (bin_idx+0.5)*5 ms where >= 5 units co-active -> classify: unfold_unit_mean S ~ %d -> M in [%d, %d] -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.' % (nev - 1, Ms[0], Ms[-1]),
        None, None, rr, 'per q band (30 bands); event count known only to ~1K from the record',
        ['RESULTS.md:5013', 'RESULTS.md:5021', 'phase22a/ars_classify.py:37-48'],
        jqp_windows(30), [1, 5, 20], POP_RIG, ['phase22a/population_events.py:118-130'], 'no',
        ['phase22a/population_events.py:118-130', 'phase22b/pass_e_tighten_seeds.py:71', 'phase22b/pass_e_tighten_seeds.py:106-150'] + CLS_EV + JQP_EV + NOTV_EV,
        NFORM + APPROX + 'h2_population.py also runs classify at q_max=100 (Q_MAX_SLOW) on the same events (not the claim\'s row; that call has 100 bands and larger n). Events lie on the 5 ms bin-centre lattice. Verdict reads rep_int_q per band vs surrogate 95th percentile. ' + NOT_V_CLS)
row(C, 'phase22b/pass_e_tighten_seeds.py:main -> surrogate_{rate_matched_poisson,cell_shuffle,ln_evoked}(rec, units, 5 ms, seed) -> extract_events -> classify(q_max=30) -> joint_q_profile -> fano_curve(t_synth)',
    'pvc-11 population-event surrogates (3 kinds x 7 seeds x {monkey1_natural_movie, monkey2_gratings_movie})',
    'generator phase22a/h2_surrogates.py:surrogate_rate_matched_poisson / surrogate_cell_shuffle / surrogate_ln_evoked(rec, h2_units, 5.0, seed), seeds 0-6',
    'generator', 'surrogate 5 ms count matrix -> >= 5 co-active bins -> bin centres -> ' + CLS_PRE,
    None, None, r_pop_any, 'per (recording, surrogate, seed) and per q band',
    ['phase22b/pass_e_tighten_seeds.py:52-61', 'phase22b/pass_e_tighten_seeds.py:81-85'],
    jqp_windows(30), [1, 5, 20], POP_RIG, ['phase22a/population_events.py:118-130'], 'no',
    ['phase22b/pass_e_tighten_seeds.py:74-96'] + CLS_EV + JQP_EV,
    NFORM + APPROX + 'Surrogate event counts in pass_e_surrogate_classifications.parquet (not read); range assumes > 1500 events. ' + NOT_V_CLS)

# ================= 21 IC_QUADRANT_ORDER_BLIND =================
C = 'IC_QUADRANT_ORDER_BLIND'
QM_CP = 'cross_substrate/quadrant_marginal_test.py:main -> assess / metric_sanity -> quadrants_of(t) -> arithmetic_toolkit.joint_q_profile(t, q_max=30) -> fano_curve(t_synth) per q'
QM_EV = ['cross_substrate/quadrant_marginal_test.py:124-129', 'cross_substrate/quadrant_marginal_test.py:143-163']
QNOTE = ' Same input is also run 4x through order_scramble (see the scramble row). Verdict = per-q quadrant label agreement (rep_int_q, rf_spike, ks_gue_q); fano outputs unused.'
for inp, src, kind, pre, rr, nev, rig, rigev, note in [
        ('zeta zeros, first 2000 of zeros1, Riemann-von Mangoldt unfolded (assess + metric_sanity)', LIVE + 'data/odlyzko_zeros1.txt (100,000 rows; max_rows=2000)', 'data',
         'z/(2pi) * log(max(z/(2pi e), 1)) + 7/8 (unit density, t ~ 0.5..2000) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
         rng_(1999, 30, 1, 0.5), ['cross_substrate/quadrant_marginal_test.py:54-57'], 'ZETA', ['cross_substrate/quadrant_marginal_test.py:54-57'], ''),
        ('Poisson anchor for metric_sanity (cumsum Exp(1), 2000)', 'generator cross_substrate/quadrant_marginal_test.py:metric_sanity: np.random.default_rng(20260604) stream .exponential(1.0, 2000), cumsum', 'generator',
         'none -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.', rng_(1999, 30, 1, 1), ['cross_substrate/quadrant_marginal_test.py:189'], 'NONRIGID:Poisson generator', ['cross_substrate/quadrant_marginal_test.py:189'], ''),
        ('solar flares, first 3000 peak times (seconds since 1970; all classes, 1986 onward) (assess + metric_sanity)', LIVE + 'data/solar_flares_plutino_1986_2023.csv (358,885 data rows; tpeak)', 'data',
         'to_datetime(tpeak) -> epoch seconds -> sort -> first 3000 (no unfolding; t ~ 5e8 s so every event passes t > q/a) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
         [8 * 2999, 30 * 2999], ['cross_substrate/quadrant_marginal_test.py:49', 'cross_substrate/quadrant_marginal_test.py:65-70'],
         'NONRIGID:legacy record reads solar flares as clustered (191/191 exact-0 rows = clustering detections; this script measures 100% of q-bands exactly 0)', ['EPISTEMIC_STATE.md:1370-1372', 'cross_substrate/quadrant_marginal_test.py:260-261'], 'n(q) = A(q)*2999 exactly. '),
        ('ANCHOR periodic_q7 (7k + 0.05 N(0,1), k=1..2000, seed 0)', 'generator cross_substrate/quadrant_marginal_test.py:gen_periodic_q7(0)', 'generator',
         'none -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.', rng_(1999, 30, 7, 7), ['cross_substrate/quadrant_marginal_test.py:98-100'], 'LATTICE', ['cross_substrate/quadrant_marginal_test.py:98-100'], ''),
        ('ANCHOR rigid_grid_jittered (7k + U(-1,1), k=1..2000, seed 0)', 'generator cross_substrate/quadrant_marginal_test.py:gen_rigid_grid_jittered(0)', 'generator',
         'none -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.', rng_(1999, 30, 7, 7), ['cross_substrate/quadrant_marginal_test.py:103-105'], 'LATTICE', ['cross_substrate/quadrant_marginal_test.py:103-105'], ''),
        ('ANCHOR block_regime (1000 Exp(0.3) then 1000 Exp(5.0) ISIs, cumsum, seed 0)', 'generator cross_substrate/quadrant_marginal_test.py:gen_block_regime(0)', 'generator',
         'none -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve (passage > 0 drops the first ~q/(0.3a) events of the fast block).', rng_(1999, 30, 0.3, 0.3), ['cross_substrate/quadrant_marginal_test.py:108-119'],
         'NONRIGID:Poisson generator (two-rate exponential ISIs)', ['cross_substrate/quadrant_marginal_test.py:116-119'], ''),
        ('prime_gaps: first 3000 primes as raw integers (2..27449)', 'generator cross_substrate/quadrant_marginal_test.py:load_primes(3000) (sympy.prime(i), i=1..3000)', 'generator',
         'none (raw integers, no unfolding; primes <= q/a are dropped per numerator) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
         [23978, 89970], ['cross_substrate/quadrant_marginal_test.py:60-62'],
         'LATTICE', ['cross_substrate/quadrant_marginal_test.py:60-62', 'RESULTS.md:2457'], 'Raw integer support (all primes > 3 on 6k+-1); n_range computed exactly by the reader from the first 3000 primes. ')]:
    row(C, QM_CP, inp, src, kind, pre, None, None, rr, 'per q band (30 bands); input size fixed', nev, jqp_windows(30), [1, 5, 20], rig, rigev, 'no',
        QM_EV + JQP_EV + NOTV_EV, NFORM + (APPROX if 'exactly' not in note else '') + note + QNOTE)
row(C, QM_CP + ' (inside load_allen_units -> assess per unit)',
    'Allen V1 units: 20 units with >= 1500 spikes inside the drifting-gratings interval, first 3000 spikes each (raw session seconds)',
    LIVE.replace('criticality_tool/', '') + 'allen_cache/session_732592105/session_732592105.nwb (first of sorted glob session_*/session_*.nwb; units/spike_times, intervals/drifting_gratings_presentations)',
    'data', 'h5py read; spikes within [first start_time, last stop_time] of drifting gratings (inter-presentation gaps included, no stitching), sorted, first 3000 (CAP); times are absolute seconds (> 30 s) so all pass t > q/a -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
    None, None, [8 * 1499, 30 * 2999], 'per unit (n in [1500, 3000]: n(q) = A(q)*(n-1) exactly) and per q band',
    ['cross_substrate/quadrant_marginal_test.py:72-95'], jqp_windows(30), [1, 5, 20], ALLEN_RIG,
    ALLEN_RIG_EV + ['cross_substrate/quadrant_marginal_test.py:260-261'], 'no',
    QM_EV + ['cross_substrate/quadrant_marginal_test.py:227-241'] + JQP_EV,
    NFORM + 'Per-unit spike counts not on record here (quadrant_marginal_allen_cells.parquet has n, not read). The script itself measures 16/20 of these units with rep_int_q exactly 0 on every band (clustered).' + QNOTE)
row(C, 'cross_substrate/quadrant_marginal_test.py:assess -> order_scramble(t, rng) x N_SCR=4 -> quadrants_of -> joint_q_profile(q_max=30) -> fano_curve(t_synth)',
    'order-scramble surrogates (4 per assessed input: 3 anchors, zeta, primes, solar, each of the 20 Allen units)',
    'generator cross_substrate/quadrant_marginal_test.py:order_scramble(t, rng=default_rng(20260604) stream): t[0] + cumsum(shuffled positive diffs)',
    'generator', 'positive spacings of the source permuted and re-cumsummed from t[0] (same marginal, serial order destroyed; zero diffs dropped) -> joint_q_profile(q_max=30) -> t_synth per q -> fano_curve.',
    None, None, [8 * 1499, 30 * 2999], 'per source input (2000 or 3000 events, Allen 1500-3000) x 4 seeds, per q band',
    ['cross_substrate/quadrant_marginal_test.py:48', 'cross_substrate/quadrant_marginal_test.py:131-135', 'cross_substrate/quadrant_marginal_test.py:156-160'],
    jqp_windows(30), [1, 5, 20], 'UNCLEAR', [], 'no',
    ['cross_substrate/quadrant_marginal_test.py:131-135', 'cross_substrate/quadrant_marginal_test.py:143-163'] + JQP_EV,
    NFORM + 'n(q) per surrogate equals its source\'s n(q) up to the dropped-zero-diff count (solar/prime sources start far above q/a; block_regime/zeta/Poisson sources start near 0). Rigidity UNCLEAR: a renewal process with the source\'s spacing marginal (shuffled jittered-lattice spacings stay near-lattice; shuffled zeta spacings keep the GUE marginal).')

with open(OUT, 'w') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows))
from collections import Counter
print(Counter(r['rigidity'].split(':')[0] for r in rows))
for r in rows:
    if r['n'] is None and r['n_range'] is None and r['n_values'] is None or r['rigidity'] == 'UNCLEAR':
        print('FLAG', r['claim'], '|', r['input'][:80], '|', r['rigidity'][:20], '| n_range', r['n_range'])

import json

OUT = "/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/B4_mine.jsonl"
rows = []

def R(**k):
    base = dict(claim=None, entry=None, call_path=None, input=None, source=None, source_kind=None,
                preprocessing=None, n=None, n_values=None, n_range=None, n_varies_over=None,
                n_evidence=[], windows=None, windows_mean_spacings=None, rigidity="UNCLEAR",
                rigidity_evidence=[], on_verdict_path="unclear", evidence=[], notes="", grade="READER")
    base.update(k)
    rows.append(base)

S2 = "cross_substrate.axes:II1_sigma2_at_L"
D3 = "cross_substrate.axes:II2_delta3_at_L"
RAU = "cross_substrate.longrange_discriminator:rate_aware_unfold"
FANO = "arithmetic_toolkit:fano_curve"
AX_S2 = ["cross_substrate/axes.py:355-361", "cross_substrate/axes.py:365-374", "cross_substrate/axes.py:377-390"]
AX_D3 = ["cross_substrate/axes.py:355-361", "cross_substrate/axes.py:365-374", "cross_substrate/axes.py:393-414"]
MATCHED_L_W = "L = matched_L(n) = clip(0.02*n, 5, 50) in the input's units (axes.py:355-361, compute_family_II passes L=None); window starts = linspace(e0, e_end-L, clip(span/L, 5, 400)) (axes.py:369-374)"

# ------------------------------------------------------------------ ALLEN
C = "ALLEN_PERCELL_COHERE_POP_FRAGMENT"
POP_EV = ["cross_substrate/population_fingerprint.py:56-69", "cross_substrate/population_fingerprint.py:78-88",
          "cross_substrate/population_fingerprint.py:140-200"]
POPREC = ["cross_substrate/coordinates/population-fingerprint.jsonl (8 rows, field n)",
          "cross_substrate/coordinates/population-fingerprint-all.jsonl (96 rows, field n)",
          "cross_substrate/findings_log.md:764-781", "cross_substrate/findings_log.md:830-840"]
aggs = [
    ("corr-eig", "bulk eigenvalues of the unit x unit spike-count correlation matrix (25 ms bins over the block), eigenvalues < 1.1*MP edge and > 1e-6, unfolded by deg-10 polynomial staircase fit (_poly_unfold)",
     "cross_substrate/population_fingerprint.py:_corr_eig(M) (lines 91-106), M from _pop_spike_matrix(h, urows, t0, t1, dt=0.025) on ~/fmexplorer/allen_cache/session_<sid>/session_<sid>.nwb",
     [371, 874], "unfolded (deg-10 poly IDS): input units ~ mean spacings",
     "SUBPOISSON:empirical correlation-matrix bulk eigenvalue spectrum (Wishart/Marchenko-Pastur random-matrix spectrum); legacy measured GUE-like NNS (Brody q 0.952+-0.052, I.5 0.083)",
     ["cross_substrate/findings_log.md:768-769", "cross_substrate/findings_log.md:833-834", "cross_substrate/population_fingerprint.py:91-106"]),
    ("avl-onset", "pooled spike times of all good target-area units in the block, binned at dt_av = mean positive pooled ISI; onset = left edge of each run of non-empty bins (_avalanche_onsets); positions in SECONDS, NOT unfolded before compute_family_II",
     "cross_substrate/population_fingerprint.py:_avalanche_onsets(pooled, dt_av) (lines 109-120) on the pooled train from _pop_spike_matrix (lines 56-69, 176-177)",
     [1181139, 7137058], "raw seconds (not unfolded)", "UNCLEAR", ["cross_substrate/findings_log.md:770", "cross_substrate/findings_log.md:834"]),
    ("sync-event", "population-rate (sum over units of 25 ms bin counts) upcrossings of mean+2sd; positions = bin left edges in SECONDS, not unfolded",
     "cross_substrate/population_fingerprint.py:_sync_events(M, edges) (lines 123-128)",
     [2359, 8696], "raw seconds (not unfolded)",
     "NONRIGID:legacy measured sync-event times as Poisson-to-clustered (W1d=1.115 > Poisson 0.74, Brody q=0.000 in all 24)",
     ["cross_substrate/findings_log.md:843-845", "cross_substrate/findings_log.md:834-835"]),
    ("rate-peak", "find_peaks (prominence 0.5 sd) on the 25 ms population-count trace; positions = bin left edges in SECONDS, not unfolded (legacy-flagged extractor artifact)",
     "cross_substrate/population_fingerprint.py:_rate_peaks(M, edges) (lines 131-137)",
     [20914, 59442], "raw seconds (not unfolded)",
     "UNCLEAR", ["cross_substrate/findings_log.md:846-849"]),
]
for nm, prep, src, nr, units, rig, rigev in aggs:
    for ent, ev in ((S2, AX_S2), (D3, AX_D3)):
        Lnote = ("L = clip(0.02n,5,50) = 7.42..17.48 for n 371..874 (unfolded units = mean spacings); n_win = clip(span/L,5,400)"
                 if nm == "corr-eig" else
                 "L = clip(0.02n,5,50) = 50 SECONDS for every recorded n (n >= 2500), except sync-event n=2359 -> L=47.18 s; positions are raw seconds so L is in seconds, not mean spacings; n_win = clip(span/L,5,400)")
        R(claim=C, entry=ent,
          call_path=f"population_fingerprint.py:main --run [--all] -> run (l.140) -> _fp(obj, is_positions=True) (l.187) -> axes.compute_family_II(pos) (l.87) -> {ent.split(':')[1]}(pos, L=None)",
          input=f"population aggregate '{nm}' per (session, block)",
          source=src, source_kind="derived", preprocessing=prep + ("" if ent == S2 else "; Delta3: 64-point staircase per window, linear lstsq fit"),
          n=None, n_values=None, n_range=nr,
          n_varies_over="per (session, block): 12 sessions x {spontaneous, drifting_gratings} = 24 calls (--all); the 1-session pilot (732592105) is 2 of them",
          n_evidence=POPREC, windows=Lnote + ("; Delta3 DELTA3_EVAL=64 eval points per window" if ent == D3 else ""),
          windows_mean_spacings=([7.42, 17.48] if nm == "corr-eig" else None),
          rigidity=rig, rigidity_evidence=rigev, on_verdict_path="no",
          evidence=POP_EV + ev,
          notes=("Verdict (fragmentation) is read off Brody q / I.5 / I.5q / W1d in findings_log; Sigma2/Delta3 are computed and banked (II.1_sigma2_L, II.2_delta3_L) but not cited in the reading. "
                 + ("n_range is the observed min/max over the 24 recorded calls in population-fingerprint-all.jsonl." )
                 + ("" if nm == "corr-eig" else " Mean spacing in seconds not derivable without the block durations (not recorded), so windows_mean_spacings is null.")))
# fano via classify on the aggregates
for nm, prep, src, nr, units, rig, rigev in aggs:
    if nm == "corr-eig":
        nlo, nhi = 2900, 30 * 873
        nu = "n_used = n (371..874; below the 1500 cap)"
    else:
        nlo, nhi = 11900, 30 * 2999
        nu = "n_used in [1501, ~3000] after stride decimation of positive spacings to cap 1500 (ars_classify.py:37-48)"
    R(claim=C, entry=FANO,
      call_path="population_fingerprint.py:run -> classify(np.sort(obj)) (l.189) -> ars_classify.unfold_unit_mean (l.99) -> arithmetic_toolkit.joint_q_profile(q_max=30) (l.104) -> per q: fano_curve(t_synth) (arithmetic_toolkit.py:789-791)",
      input=f"t_synth = cumsum of pooled unit-mean passage spacings, per q band, of aggregate '{nm}'",
      source=src, source_kind="derived",
      preprocessing=prep + f"; then unfold_unit_mean (global mean, cap 1500 by stride; {nu}); per q: for each numerator a in 1..30 coprime to q (pll_bank.farey_rationals incl. reciprocals), passage = sort(t*a/q - 1) > 0, spacings/mean, concatenated over a (c(q) chunks, 8..30), cumsum -> t_synth (only if >= 50 spacings)",
      n=None, n_values=None, n_range=[nlo, nhi],
      n_varies_over="per (session, block) aggregate and per q band q=1..30: n = sum over numerators a in 1..30 with gcd(a,q)=1 (farey_rationals includes reciprocals, so c(q) numerators, NOT phi(q): c(1)=30 ... c(30)=8) of (#{t_k > q/a} - 1) ~= c(q)*(n_used-1) minus an edge loss of ~q/a events per numerator; bounds approximate",
      n_evidence=POPREC + ["phase22a/ars_classify.py:32-48", "arithmetic_toolkit.py:760-791", "pll_bank.py:374-394"],
      windows="fano_curve: 30 geomspace windows T in [2*mean_sp, 0.5*duration] of t_synth, non-overlapping (arithmetic_toolkit.py:458-486); t_synth is unit-mean so T in [2, ~0.5*n] mean spacings",
      windows_mean_spacings=None, rigidity=rig, rigidity_evidence=rigev, on_verdict_path="no",
      evidence=["cross_substrate/population_fingerprint.py:187-192", "phase22a/ars_classify.py:78-106", "arithmetic_toolkit.py:716-791", "arithmetic_toolkit.py:458-486"],
      notes="F_T1_q/F_T5_q from fano_curve are not used by joint_quadrant_diagnostic or ks_gue_med (I.5q is median ks_gue_q = ks_u from _classify); the claim reads I.5q only. n_range is approximate (formula on the recorded n). Rigidity is that of the source aggregate; t_synth is c(q) concatenated rescaled copies of the same decimated spacing sequence (passage spacings of t*a/q are t-spacings times a/q, renormalised).")
# fano via allen_depth per-cell
R(claim=C, entry=FANO,
  call_path="allen_depth.py:main --run -> run -> _session_tasks -> ProcessPool _task (l.115) -> ars_classify.classify(train) (l.117) -> unfold_unit_mean -> arithmetic_toolkit.joint_q_profile(q_max=30) -> per q: fano_curve(t_synth) (arithmetic_toolkit.py:789-791)",
  input="Allen per-(unit, stimulus) gap-removed spike train -> per-q t_synth",
  source="~/fmexplorer/allen_cache/session_<sid>/session_<sid>.nwb (12 sessions; units/spike_times), good units in VISp/VISl/VISrl/VISal/VISpm/VISam/LGd x 8 stimulus blocks; extract_train(spk, starts, stops) (allen_depth.py:97-107)",
  source_kind="data",
  preprocessing="gap-removed concatenation of spikes within each stimulus presentation window; trains with < 50 spikes skipped (MIN_SPIKES); classify -> unfold_unit_mean (global mean spacing, positive spacings, stride decimation to cap 1500 -> n_used <= ~3000); per q band: pooled unit-mean passage spacings over a coprime to q, cumsum -> t_synth (needs >= 50)",
  n=None, n_values=None, n_range=[50, 89970],
  n_varies_over="per (unit, stimulus) train (60,833 records; train n 50..152,528 per allen-depth.jsonl) and per q band q=1..30; n_fano ~= c(q)*(n_used-1), c(q) = #{a in 1..30 : gcd(a,q)=1} in 8..30 (pll_bank.py:374-394), n_used = min(n, decimated ~1501..3000)",
  n_evidence=["cross_substrate/coordinates/allen-depth.jsonl (live tree; 60,833 records, field n min 50 max 152528)", "cross_substrate/allen_depth.py:63", "cross_substrate/allen_depth.py:122", "phase22a/ars_classify.py:32-48", "arithmetic_toolkit.py:760-791", "pll_bank.py:374-394"],
  windows="30 geomspace windows T in [2, 0.5*duration] of unit-mean t_synth (arithmetic_toolkit.py:480-486), i.e. 2 .. ~0.5*n_fano mean spacings",
  windows_mean_spacings=None, rigidity="UNCLEAR",
  rigidity_evidence=["no per-train super-Poisson measurement cited for the 60,833 trains; RESULTS.md:10651-10660 (0/100 Allen V1 cells RIGID_GUE) covers 100 V1 gratings cells only"],
  on_verdict_path="no",
  evidence=["cross_substrate/allen_depth.py:97-126", "cross_substrate/allen_depth.py:129-159", "phase22a/ars_classify.py:78-106", "arithmetic_toolkit.py:716-791"],
  notes="H1-across-areas uses I.5q = ks_gue_med (median ks_u over well-powered bands) on drifting_gratings (allen_depth_analysis.py:h1_across_areas); F(T) is computed but unused. allen-depth.jsonl is gitignored (live tree, 2026-05-24). n_range upper = 30*2999 (q=1, all 30 numerators); lower = the >= 50 pooled-spacing floor.")
# _avalanches
R(claim=C, entry="cross_substrate.allen_avalanche:_avalanches",
  call_path="allen_avalanche.py:main --run -> run (l.103) -> _pop_spikes(h, urows, t0, t1) (l.122) -> _avalanches(spikes, dt) (l.127)",
  input="pooled spike times of all good target-area units, per (session, block)",
  source="~/fmexplorer/allen_cache/session_<sid>/session_<sid>.nwb (12 sessions), units from allen_depth.build_targets (VISp/VISl/VISrl/VISal/VISpm/VISam/LGd, quality good), blocks spontaneous + drifting_gratings, window [min start, max stop] of the block's presentations",
  source_kind="data",
  preprocessing="sorted concatenation of unit spike times inside [t0, t1); calls skipped if < 1000 spikes; dt = mean positive pooled ISI",
  n=None, n_values=None, n_range=None,
  n_varies_over="per (session, block): 24 calls",
  n_evidence=["cross_substrate/coordinates/allen-avalanche.jsonl (live tree, 24 rows): records n_units 416..947, n_avalanches 1,181,139..7,141,052, dt_ms 0.262..0.702 but NOT the pooled spike count"],
  windows="histogram into nb = ceil((t1-t0)/dt) bins of width dt = population mean positive ISI (allen_avalanche.py:65-67, 125-126); avalanche = run of non-empty bins",
  windows_mean_spacings=[1.0], rigidity="UNCLEAR",
  rigidity_evidence=["pooled multi-unit neural train; no legacy super-Poisson citation for this pooled object"],
  on_verdict_path="yes",
  evidence=["cross_substrate/allen_avalanche.py:46-77", "cross_substrate/allen_avalanche.py:103-138", "cross_substrate/findings_log.md:742-752"],
  notes="n = pooled spike count per (session, block) is not recorded anywhere at the pin; it could be read from the NWBs (not done: counting would require loading spike arrays). Bin width is 1 mean (positive) ISI by construction. Feeds the 'avalanche near-criticality is orthogonal to per-cell class' sentence (crackling deviation vs median I.5q).")
# _avalanche_onsets
R(claim=C, entry="cross_substrate.population_fingerprint:_avalanche_onsets",
  call_path="population_fingerprint.py:main --run [--all] -> run (l.140) -> _pop_spike_matrix (l.176) -> _avalanche_onsets(pooled, dt_av) (l.180)",
  input="pooled spike times of all good target-area units, per (session, block)",
  source="~/fmexplorer/allen_cache/session_<sid>/session_<sid>.nwb (1 session 732592105 in the pilot; 12 sessions with --all); blocks spontaneous + drifting_gratings; [t0, t1) = block presentation span",
  source_kind="data",
  preprocessing="spikes of each target unit within [t0,t1), concatenated and sorted (_pop_spike_matrix l.56-69); dt_av = mean positive ISI of the pooled train (l.177); returns None if < 200 spikes or <= 50 onsets",
  n=None, n_values=None, n_range=None, n_varies_over="per (session, block): 2 calls (pilot) / 24 calls (--all)",
  n_evidence=["cross_substrate/coordinates/population-fingerprint-all.jsonl records the OUTPUT onset counts (1,181,139..7,137,058) and n_units, not the pooled input spike count"],
  windows="histogram with bins = max(4, int((pooled[-1]-pooled[0])/dt_av)) of width ~dt_av = 1 mean positive ISI (l.112)",
  windows_mean_spacings=[1.0], rigidity="UNCLEAR",
  rigidity_evidence=["pooled multi-unit neural train; no legacy super-Poisson citation"],
  on_verdict_path="yes",
  evidence=["cross_substrate/population_fingerprint.py:109-120", "cross_substrate/population_fingerprint.py:174-187", "cross_substrate/findings_log.md:770", "cross_substrate/findings_log.md:834"],
  notes="Output (avl-onset) is one of the three population observables whose class spread is the claim ('avalanche onsets intermediate'). Pooled spike count not recorded; n null.")

# ------------------------------------------------------------------ AM_FIB
C = "AM_FIB"
AM_EV = ["cross_substrate/am_confluence.py:64-70", "cross_substrate/am_confluence.py:78-98", "cross_substrate/am_confluence.py:143-145",
         "phase35a/unfold_rotnum.py:32-35", "cross_substrate/sturmian_hamiltonian_run.py:61-67"]
AM_REC = ["cross_substrate/coordinates/am-confluence.jsonl (15 cells; extraction_audit.N, n_phi=8)", "cross_substrate/am_confluence.py:66-70"]
QP_AM = "SUBPOISSON:quasi-periodic operator spectrum (almost-Mathieu, golden theta; AC bands / critical Cantor / localized)"
QP_FIB = "SUBPOISSON:quasi-periodic operator spectrum (Fibonacci/Sturmian Hamiltonian, Cantor for all lambda>0)"
inputs_am = [
    ("AM eigenvalues, golden theta (am_confluence)", "phase35a/unfold_rotnum.py:am_eigs(lam, N, phi, GOLDEN) for lam in [0.5,0.7,0.9,0.95,0.99,1.0,1.01,1.05,1.1,1.3,1.5] at N=50000, plus N=100000 at lam 0.99/1.0/1.01 and N=200000 at lam 1.0; phi in (k+0.5)/8, k=0..7",
     "cross_substrate/am_confluence.py:sweep -> _sweep_task -> _fingerprint(lam, n) (l.78)", [50000, 100000, 200000],
     "per (lam, N) cell (15 cells) x 8 phi; n = N per call", AM_REC, AM_EV, QP_AM, "T22 refs"),
    ("Fibonacci Hamiltonian eigenvalues, golden alpha (fibonacci_lambda_run)", "cross_substrate/sturmian_hamiltonian_run.py:sturmian_eigs(GOLDEN, phi, lam, n) for lam in [0.25,0.5,1,1.5,2,2.5,3,4,5,6,8] at N=50000, plus N=8000 and 100000 at lam=2; phi (k+0.5)/8",
     "cross_substrate/fibonacci_lambda_run.py:sweep -> _task -> _fingerprint(lam, n) (l.63-80)", [8000, 50000, 100000],
     "per (lam, N) cell (13 cells) x 8 phi", ["cross_substrate/fibonacci_lambda_run.py:53-58", "cross_substrate/coordinates/fibonacci-lambda.jsonl (13 cells)", "cross_substrate/findings_log.md:579-600"],
     ["cross_substrate/fibonacci_lambda_run.py:51-91", "cross_substrate/sturmian_hamiltonian_run.py:54-67"], QP_FIB, "not in T22 refs"),
    ("AM-critical (lam=1) eigenvalues at golden/silver/bronze/liouville theta (theta_class_correspondence)", "phase35a/unfold_rotnum.py:am_eigs(1.0, 50000, phi, alpha) for alpha in CLASSES (golden, silver, bronze, liouville); phi (k+0.5)/8",
     "cross_substrate/theta_class_correspondence.py:run -> _task ('am') -> _fingerprint(eigfn) (l.64-80)", [50000],
     "per theta class (4 cells) x 8 phi", ["cross_substrate/theta_class_correspondence.py:49-61", "cross_substrate/coordinates/am-confluence-theta.jsonl (4 cells, N 50000, n_phi 8)"],
     ["cross_substrate/theta_class_correspondence.py:47-94"], "SUBPOISSON:quasi-periodic operator spectrum (critical almost-Mathieu at four Lagrange-class frequencies)", "not in T22 refs"),
    ("Fibonacci/Sturmian Hamiltonian eigenvalues at golden/silver/bronze/liouville alpha (theta_class_correspondence)", "cross_substrate/sturmian_hamiltonian_run.py:sturmian_eigs(alpha, phi, lam, n=50000) for 4 classes x FIB_LAMBDAS [0.5,1,1.5,2,2.5,3,3.5,4,5,6,8]; phi (k+0.5)/8",
     "cross_substrate/theta_class_correspondence.py:run -> _task ('fib') -> _fingerprint(eigfn) (l.64-80)", [50000],
     "per (class, lam) cell (44 cells) x 8 phi", ["cross_substrate/theta_class_correspondence.py:49-60"],
     ["cross_substrate/theta_class_correspondence.py:47-94"], "SUBPOISSON:quasi-periodic operator spectrum (Sturmian Hamiltonian at four Lagrange-class frequencies)", "not in T22 refs"),
]
for nm, src, cp, nv, nvo, nev, ev, rig, refnote in inputs_am:
    for ent, aev in ((S2, AX_S2), (D3, AX_D3)):
        R(claim=C, entry=ent, call_path=cp + f" -> poly_unfold(ev) (deg 12) per phi -> axes.compute_family_II(u) -> {ent.split(':')[1]}(u, L=None)",
          input=nm, source=src, source_kind="generator",
          preprocessing="poly_unfold: deg-12 polynomial fit of rank vs eigenvalue, unfolded position = fitted staircase (unit mean density only in the smooth-fit sense; Cantor gaps are not flattened); Family II averaged over the 8 phi",
          n=(nv[0] if len(nv) == 1 else None), n_values=(nv if len(nv) > 1 else None), n_range=None, n_varies_over=nvo,
          n_evidence=nev, windows="L = matched_L(N) = 50 (clip) in poly-unfolded units for every N; n_win = clip(span/50,5,400) = 400" + ("; Delta3 64 eval points per window" if ent == D3 else ""),
          windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=["READER_INSTRUCTIONS class list: quasi-periodic operator spectra", "cross_substrate/findings_log.md:549-553"],
          on_verdict_path="no", evidence=ev + aev,
          notes=("Verdict (Will 2026-05-23, findings_log.md:579-600) rests on D_box plus Family-I (W1d, ks_gue, Brody q); Sigma2/Delta3 are banked (e.g. am-confluence.jsonl II.1_sigma2_L in the thousands, i.e. the deg-12 poly does not flatten the Cantor density) but not cited. "
                 + ("" if refnote == "T22 refs" else "Row added because the claim's verdict also runs this script (same compute_family_II on the same instrument); it is not one of the T22 refs (which list only am_confluence._fingerprint).")))
    R(claim=C, entry="cross_substrate.sturmian_hamiltonian_run:box_dim",
      call_path=cp + " -> box_dim(ev) on RAW eigenvalues per phi (mean over phi)",
      input=nm + " (raw, not unfolded)", source=src, source_kind="generator", preprocessing="none (sorted raw eigenvalues)",
      n=(nv[0] if len(nv) == 1 else None), n_values=(nv if len(nv) > 1 else None), n_range=None, n_varies_over=nvo, n_evidence=nev,
      windows="box sizes = span/2^k, k=1..12 (n_sizes=12); fit over sizes with counts > 1 (sturmian_hamiltonian_run.py:70-82). In mean spacings (span/N): N/2^k, i.e. N/2 .. N/4096 (N=50000: 25000 .. 12.2; N=8000: 4000 .. 1.95; N=200000: 100000 .. 48.8)",
      windows_mean_spacings=None, rigidity=rig, rigidity_evidence=["READER_INSTRUCTIONS class list: quasi-periodic operator spectra"],
      on_verdict_path="yes", evidence=ev + ["cross_substrate/sturmian_hamiltonian_run.py:70-82", "cross_substrate/findings_log.md:549-600"],
      notes=("D_box is the primary confluence axis (AM-crit 0.513 matched by Fibonacci at lam~3.46). windows_mean_spacings null because the box sizes depend on N (formula N/2^k given). "
             + ("" if refnote == "T22 refs" else "Not a T22 ref; added because the claim's verdict depends on this run.")))

# ------------------------------------------------------------------ ARITH_POOLED
C = "ARITH_POOLED_LONGRANGE_MARGINAL_ONLY"
LA_EV = ["cross_substrate/longrange_audit.py:28-30", "cross_substrate/longrange_audit.py:33-59", "cross_substrate/longrange_audit.py:62-89",
         "cross_substrate/longrange_discriminator.py:73-84", "cross_substrate/longrange_discriminator.py:131-139",
         "cross_substrate/longrange_discriminator.py:275-311"]
REF_EV = ["cross_substrate/longrange_discriminator.py:142-157", "cross_substrate/longrange_discriminator.py:258-272", "cross_substrate/longrange_discriminator.py:310"]
LA_CP = "longrange_audit.py:main -> _row(name, ev) (l.33) -> longrange_verdict(e, L=50, n_seeds=12, n_ref=2000) [unfold_deg=6 default, unfold_bw=None] -> longrange_stats(e, 50, unfold_deg=6) -> unfold_empirical(deg 6) -> "
REF_CP = "longrange_audit.py:main -> _row -> longrange_verdict -> _reference_ensembles(n_e=min(n,2000)=2000, L=50, 12, 6, None) [memoized once] -> _ensemble(sampler, 2000, 50, 12, base_seed) -> longrange_stats(sampler(2000, default_rng(base_seed+k)), 50, unfold_deg=6) -> unfold_empirical(deg 6) -> "
IC = "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:256-271"
arith = [
    ("real_GUE control", "cross_substrate/instrument_confound.py:gue_positions(4000, default_rng(0)) (Dumitriu-Edelman beta=2 tridiagonal, semicircle-CDF unfold)", "generator", 4000, "RMT", ["cross_substrate/instrument_confound.py:216-234"], "no", LA_CP, "cross_substrate/longrange_audit.py:69"),
    ("poisson control", "cross_substrate/instrument_confound.py:poisson_positions(4000, default_rng(1)) (cumsum Exp(1))", "generator", 4000, "NONRIGID:homogeneous Poisson generator (cumsum of Exp(1)) — no lattice", ["cross_substrate/instrument_confound.py:211-213"], "no", LA_CP, "cross_substrate/longrange_audit.py:70"),
    ("wigner_renewal_decoy control", "cross_substrate/longrange_discriminator.py:wigner_renewal(4000, default_rng(2)) (i.i.d. GUE-surmise spacings by inverse CDF, spacings > 0 kept, cumsum)", "generator", 4000, "SUBPOISSON:renewal process with GUE-surmise spacings (spacing CV < 1 so Sigma2 grows ~CV^2*L, below Poisson; no long-range rigidity)", ["cross_substrate/longrange_discriminator.py:55-63", "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:240-243"], "no", LA_CP, "cross_substrate/longrange_audit.py:71"),
    ("zeta_first_2000", "data/odlyzko_zeros1.txt (live tree, 100,000 lines), first 2000 rows via run_phase18_finding_validation.py:load_zeta_first(n=2000)", "data", 2000, "ZETA", ["run_phase18_finding_validation.py:98-100"], "no", LA_CP, "cross_substrate/longrange_audit.py:75"),
    ("zeta_high_height", "data/odlyzko_zeros6.txt (live tree, 2,001,052 lines), first 4000 rows via run_phase18_finding_validation.py:load_zeta_high(n=4000)", "data", 4000, "ZETA", ["run_phase18_finding_validation.py:103-118"], "no", LA_CP, "cross_substrate/longrange_audit.py:76"),
    ("lmfdb_ec_pooled", "data/lmfdb_zeros.json (live tree, 87 curves, 168,312 within-curve spacings from curves with >= 5 zeros) via run_phase18_finding_validation.py:load_lmfdb_pooled(n_max=8000)", "data", 8001,
     "SUBPOISSON:shuffled pooled L-function zero spacings (renewal of unit-mean per-curve spacings; source is ZETA-class EC L-function zeros); legacy Sigma2(50) ~ 9 << L, INTERMEDIATE/MARGINAL_ONLY lens-invariant",
     ["run_phase18_finding_validation.py:121-143", IC], "yes", LA_CP, "cross_substrate/longrange_audit.py:77"),
    ("dirichlet_pooled", "data/dirichlet_zeros.json (live tree, 630 characters, 135,480 within-character spacings from rows with >= 5 zeros) via run_phase18_finding_validation.py:load_dirichlet_pooled(n_max=8000)", "data", 8001,
     "SUBPOISSON:shuffled pooled Dirichlet L-function zero spacings (renewal; source ZETA-class); legacy Sigma2(50) ~ 9 << L",
     ["run_phase18_finding_validation.py:146-166", IC], "yes", LA_CP, "cross_substrate/longrange_audit.py:78"),
]
prep_map = {
    "real_GUE control": "positions already semicircle-unfolded to unit mean; deg-6 polynomial staircase re-unfold (unfold_empirical) before the site",
    "poisson control": "deg-6 unfold_empirical before the site",
    "wigner_renewal_decoy control": "deg-6 unfold_empirical before the site",
    "zeta_first_2000": "Riemann-von Mangoldt unfold t = (g/2pi) log(g/2pi e) + 7/8 (run_phase18_finding_validation.py:92-95), then deg-6 unfold_empirical",
    "zeta_high_height": "positive spacings / their mean, cumsum from 0 (global mean-spacing unfold), then deg-6 unfold_empirical",
    "lmfdb_ec_pooled": "per curve: positive spacings of sorted zeros / per-curve mean; pooled, rng(0).shuffle (order destroyed), first 8000 spacings, cumsum from 0 -> 8001 positions; then deg-6 unfold_empirical",
    "dirichlet_pooled": "per character: positive spacings / per-row mean; pooled, rng(0).shuffle, first 8000, cumsum from 0 -> 8001 positions; then deg-6 unfold_empirical",
}
for nm, src, sk, n, rig, rigev, onv, cp, line in arith:
    nwin = int(min(max((n - 1) / 50, 5), 400))
    for ent, aev in ((S2, AX_S2), (D3, AX_D3)):
        R(claim=C, entry=ent, call_path=cp + ent.split(":")[1] + "(e, 50)", input=nm, source=src, source_kind=sk,
          preprocessing=prep_map[nm], n=n, n_values=None, n_range=None, n_varies_over=None,
          n_evidence=[line, "cross_substrate/longrange_audit.py:53 (prints n=e.size)"] + (["run_phase18_finding_validation.py:74 (N_EVENTS_CAP=8000)", "live-tree pooled spacing counts 168,312 / 135,480 >> 8000"] if n == 8001 else []),
          windows=f"L = AUDIT_L = 50 fixed, in deg-6 unfolded (rank) units = mean spacings; n_win = clip(span/50,5,400) ~ {nwin}" + ("; Delta3 64 eval points per window" if ent == D3 else ""),
          windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=rigev,
          on_verdict_path=(onv if ent == S2 else "no"),
          evidence=LA_EV + aev + ["cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:256-277"],
          notes=(("Sigma2 is the primary verdict statistic; Delta3 is a cross-check (primary = sigma2 verdict whenever Sigma2 exists, longrange_discriminator.py:353-355), so Delta3 rows are 'no'. " if True else "")
                 + ("The claim's verdict is the pooled rows' MARGINAL_ONLY/INTERMEDIATE; controls and zeta rows are printed in the same run but do not enter it. " if onv == "no" else "")
                 + ("Live-tree odlyzko_zeros6.txt begins at 14.134725142 (gamma_1) per head -3, so if this is the file the run read, 'zeta_high_height' received the FIRST 4000 zeros mean-spacing-normalised, not heights ~1e6 as the loader docstring says. " if nm == "zeta_high_height" else "")
                 + ("The pooled loaders SHUFFLE the pooled spacings before cumsum, so the site sees a renewal sequence with no inter-spacing order from any L-function. " if n == 8001 else "")
                 + "INSTRUMENT_CONFOUND_FINDINGS.md:256 reports a lens sweep (deg 3/6/10/15) that is not in longrange_audit.py (unfolding_sensitivity is not called there).")),
for nm, sampler, seed, rig, rigev in (("GUE reference ensemble", "cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(90000+k)), k=0..11", 90000, "RMT", ["cross_substrate/instrument_confound.py:216-234"]),
                                      ("Poisson reference ensemble", "cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(92000+k)), k=0..11", 92000, "NONRIGID:homogeneous Poisson generator (cumsum of Exp(1))", ["cross_substrate/instrument_confound.py:211-213"])):
    for ent, aev in ((S2, AX_S2), (D3, AX_D3)):
        R(claim=C, entry=ent, call_path=REF_CP + ent.split(":")[1] + "(e, 50)", input=nm, source=sampler, source_kind="generator",
          preprocessing="deg-6 unfold_empirical (same lens as data)", n=2000, n_values=None, n_range=None,
          n_varies_over="12 seeds, same n (memoized key (2000, 50.0, 12, 6, None) shared by all 7 data rows)",
          n_evidence=["cross_substrate/longrange_audit.py:28-30", "cross_substrate/longrange_discriminator.py:310", "cross_substrate/longrange_discriminator.py:268-271"],
          windows="L = 50 in deg-6 unfolded units (mean spacings); n_win = clip(1999/50,5,400) = 39" + ("; Delta3 64 eval points per window" if ent == D3 else ""),
          windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=rigev,
          on_verdict_path=("yes" if ent == S2 else "no"), evidence=REF_EV + aev,
          notes="References judge the pooled rows (GUE band for RIGID/HYPER, Poisson mean for 0.6x/1.5x bands). Delta3 reference feeds only the cross-check.")
R(claim=C, entry=RAU, call_path="not reached: longrange_audit.py:_row calls longrange_verdict(e, L=50, n_seeds=12, n_ref=2000) with unfold_bw=None, so _apply_unfold takes the unfold_deg=6 branch",
  input="not run on the claim's path", source="none", source_kind="none", preprocessing="", n=None,
  n_evidence=[], windows="", rigidity="UNCLEAR", rigidity_evidence=[], on_verdict_path="no",
  evidence=["cross_substrate/longrange_audit.py:36", "cross_substrate/longrange_discriminator.py:122-128", "cross_substrate/longrange_discriminator.py:275-278"],
  notes="rate_aware_unfold is only called when unfold_bw is not None (longrange_discriminator.py:123-124); longrange_audit never passes unfold_bw. Reached statically through _reference_ensembles/longrange_verdict only. n null because the site is not called.")

# ------------------------------------------------------------------ ESTIMAND
C = "ESTIMAND_PER_REALIZATION_POLICY"
VR_EV = ["cross_substrate/longrange_discriminator.py:399-437", "cross_substrate/longrange_discriminator.py:275-311", "cross_substrate/longrange_discriminator.py:122-139", "lcap/ESTIMAND_CENSUS.md:23-35", "lcap/RESULTS_LCAP.md:378-380"]
RAU_PREP = "rate_aware_unfold(e, bw_mult=bw) for bw in (10, 30, 100): Gaussian-smoothed binned rate (bin = mean spacing/4, kernel sd = bw*mean spacing), positions mapped through the integrated rate; then sorted"
est = [
    ("real GUE (data arm)", "cross_substrate/instrument_confound.py:gue_positions(2500, default_rng(0))", 2500, "RMT", ["cross_substrate/instrument_confound.py:216-234"],
     "validate_rate_unfold (l.405, 409) -> longrange_verdict(real, unfold_bw=bw, n_seeds=10, ref_n=1500) -> longrange_stats(e, L=matched_L(2500)=50, unfold_bw=bw) -> _apply_unfold -> rate_aware_unfold(e, bw)", "no", None),
    ("Wigner-renewal decoy (data arm)", "cross_substrate/longrange_discriminator.py:wigner_renewal(2500, default_rng(1))", 2500, "SUBPOISSON:renewal with GUE-surmise spacings (no long-range rigidity; sub-Poisson Sigma2)", ["cross_substrate/longrange_discriminator.py:55-63"],
     "validate_rate_unfold (l.406, 410) -> longrange_verdict(decoy, unfold_bw=bw, n_seeds=10, ref_n=1500) -> longrange_stats(e, 50, unfold_bw=bw) -> _apply_unfold -> rate_aware_unfold(e, bw)", "yes", None),
    ("GUE reference ensemble", "cross_substrate/instrument_confound.py:gue_positions(1500, default_rng(90000+k)), k=0..9", 1500, "RMT", ["cross_substrate/instrument_confound.py:216-234"],
     "validate_rate_unfold -> longrange_verdict(..., unfold_bw=bw, n_seeds=10, ref_n=1500) -> _reference_ensembles(1500, 50, 10, 6, bw) -> _ensemble(gue_positions, 1500, 50, 10, 90000, 6, bw) -> longrange_stats(..., unfold_bw=bw) -> rate_aware_unfold", "yes", "10 seeds x 3 bandwidths (memoized per bw; shared by real and decoy calls)"),
    ("Poisson reference ensemble", "cross_substrate/instrument_confound.py:poisson_positions(1500, default_rng(92000+k)), k=0..9", 1500, "NONRIGID:homogeneous Poisson generator (cumsum of Exp(1))", ["cross_substrate/instrument_confound.py:211-213"],
     "validate_rate_unfold -> longrange_verdict -> _reference_ensembles(1500, 50, 10, 6, bw) -> _ensemble(poisson_positions, 1500, 50, 10, 92000, 6, bw) -> longrange_stats(..., unfold_bw=bw) -> rate_aware_unfold", "no", "10 seeds x 3 bandwidths"),
]
for nm, src, n, rig, rigev, cp, onv, nvo in est:
    nvo2 = nvo or "3 calls (bw = 10, 30, 100), same n"
    R(claim=C, entry=RAU, call_path=cp, input=nm, source=src, source_kind="generator",
      preprocessing="none before the site (gue_positions already semicircle-unfolded to unit mean)" if "GUE" in nm else "none before the site",
      n=n, n_varies_over=nvo2, n_evidence=["cross_substrate/longrange_discriminator.py:405-410", "cross_substrate/longrange_discriminator.py:310"],
      windows=f"bins of width m/4 (bins_per_isi=4), nb = clip(span/dt, 32, 400000) ~ 4n; Gaussian kernel sd = bw_mult*m with bw_mult in (10, 30, 100), truncated at min(4 sd, nb/2-1) bins (longrange_discriminator.py:105-117)",
      windows_mean_spacings=[0.25, 10.0, 30.0, 100.0], rigidity=rig, rigidity_evidence=rigev, on_verdict_path=onv,
      evidence=VR_EV + ["cross_substrate/longrange_discriminator.py:87-119"],
      notes="windows_mean_spacings = [bin width, kernel sd for bw=10, 30, 100]. INADEQUATE now = decoy_false_rigid (per-realization arm: decoy verdict vs the GUE reference band); pole_sep (Poisson mean / GUE mean) is a diagnostic only. No recorded run output of validate_rate_unfold at the pin (audit/04-guardrails.md:44: none of the consumers call it); n is from the code constants.")
    for ent, aev in ((S2, AX_S2), (D3, AX_D3)):
        R(claim=C, entry=ent, call_path=cp + " -> " + ent.split(":")[1] + "(e, 50)", input=nm + " after rate_aware_unfold", source=src, source_kind="derived",
          preprocessing=RAU_PREP, n=n, n_varies_over=nvo2, n_evidence=["cross_substrate/longrange_discriminator.py:405-410", "cross_substrate/longrange_discriminator.py:310"],
          windows="L = matched_L(2500) = 50 (computed from the DATA n in longrange_verdict and passed to the references too), in rate-unfolded expected-count units ~ mean spacings; n_win = clip(span/50,5,400)" + ("; Delta3 64 eval points per window" if ent == D3 else ""),
          windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=rigev,
          on_verdict_path=(onv if ent == S2 else "no"), evidence=VR_EV + aev,
          notes="Delta3 is a cross-check only (verdict from Sigma2). " + ("Real-GUE verdict and Poisson means feed only the reported 'real' column and the pole_sep diagnostic, not the per-realization rejection." if onv == "no" else "Feeds decoy_false_rigid (the per-realization rejection arm)."))

# ------------------------------------------------------------------ FM_BOUNDED
C = "FM_BOUNDED_FITTER_RAIL"
for ent, aev in ((S2, AX_S2), (D3, AX_D3)):
    R(claim=C, entry=ent,
      call_path="phase2b_recompute.py:main pvc-11 -> recompute_pvc11 (l.77) -> per record: unfold_unit_mean(recording.concatenated_spikes(u)) (l.114) -> _matched_axes(pos, gate) (l.115) -> compute_family_II(pos) (l.61) -> " + ent.split(":")[1] + "(pos, L=None)",
      input="pvc-11 per-unit concatenated spike train (spontaneous / gratings / movies recordings)",
      source="data/pvc-11/data_and_scripts/ (live tree; spikes_spontaneous/spiketimesmonkey<m>spont.mat, spikes_gratings/data_monkey<m>_gratings.mat, movie sets) via phase22a/loader.py:load(rec).concatenated_spikes(u)",
      source_kind="data",
      preprocessing="concatenated_spikes: spontaneous = raw spike times; gratings = all conditions x trials stitched end-to-end (gap 0); movies = all trials stitched; then unfold_unit_mean (positive spacings / global mean, stride decimation to cap 1500 -> <= ~3000 spacings, cumsum from 0)",
      n=None, n_values=None, n_range=[1030, 2979], n_varies_over="per unit record (1159 records)",
      n_evidence=["cross_substrate/coordinates/pvc-11.jsonl extraction_audit.n_events_used (min 1030, max 2979 over 1159 records; n_events_in 1030..136840)",
                  "phase22a/h1_per_unit_ars.py:53-75 (n_events_used came from classify on the same concatenated_spikes(u) -> unfold_unit_mean)", "phase22a/ars_classify.py:37-48"],
      windows="L = matched_L(n) = clip(0.02n, 5, 50) = 20.6 .. 50 in unit-mean spacings; n_win = clip(span/L,5,400)" + ("; Delta3 64 eval points per window" if ent == D3 else ""),
      windows_mean_spacings=[20.6, 50.0],
      rigidity="NONRIGID:legacy measured pvc-11 clustered in 99.4% of cells (repaired Brody q < 0, median -0.373)",
      rigidity_evidence=["c2_acceptance/c2_pvc11_summary.json:8-11", "README.md:744"],
      on_verdict_path="no",
      evidence=["cross_substrate/phase2b_recompute.py:59-66", "cross_substrate/phase2b_recompute.py:77-124", "phase22a/loader.py:76-101"] + aev,
      notes="The claim's statistic is the bounded / unbounded Brody q (Family I); Family II is computed in the same _matched_axes call and banked (e.g. II.1_sigma2_L) but not used. n is the recorded n_events_used of the Phase-22a classify harvest on the same event list and same unfold_unit_mean; equality with the recompute's pos.size is by code identity, not a recorded recompute count. The clustered citation is an NNS-level (Brody q) measurement.")

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))

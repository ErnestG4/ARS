import json

OUT = "/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/B4_forkB.jsonl"
rows = []


def R(claim, entry, call_path, inp, source, source_kind, pre, n, n_values, n_range, n_varies, n_ev,
      windows, wms, rig, rig_ev, ovp, ev, notes):
    rows.append(dict(claim=claim, entry=entry, call_path=call_path, input=inp, source=source,
                     source_kind=source_kind, preprocessing=pre, n=n, n_values=n_values,
                     n_range=n_range, n_varies_over=n_varies, n_evidence=n_ev, windows=windows,
                     windows_mean_spacings=wms, rigidity=rig, rigidity_evidence=rig_ev,
                     on_verdict_path=ovp, evidence=ev, notes=notes, grade="READER"))


LD = "cross_substrate/longrange_discriminator.py"
AX = "cross_substrate/axes.py"
II_EV = [f"{AX}:355-361", f"{AX}:365-374", f"{AX}:377-390", f"{AX}:393-414",
         f"{LD}:122-139", f"{LD}:142-156", f"{LD}:258-272", f"{LD}:302", f"{LD}:310-311"]
W_II1 = "Sigma2(L): window starts linspace(e0, e[-1]-L, clip(span/L,5,400)), count var ddof=1"
W_II2 = "Delta3(L): same capped window starts (clip(span/L,5,400)), 64 staircase eval points per window, lstsq line"
GUEGEN = "cross_substrate/instrument_confound.py:216-234"
POIGEN = "cross_substrate/instrument_confound.py:211-213"
RENGEN = f"{LD}:55-63"

# ───────────────────────── HOLONOMY_OP1_SURROGATE_UNFOLD ─────────────────────
C = "HOLONOMY_OP1_SURROGATE_UNFOLD"
OPEV = ["holonomy/run_opt.py:39-62", "holonomy/prereg_sealed.json:95-98", "holonomy/transitions.py:35-42",
        "holonomy/transitions.py:57-65", "holonomy/transitions.py:68-74", "holonomy/transitions.py:98-99",
        "bridge/observer_b.py:234-251", "holonomy/opt_measured.json:1"]
op1_arms = [
    ("OP1 arm A: surr(unf(x)) = n iid uniforms over the span of the deg-5-unfolded trended GUE",
     "holonomy/run_opt.py:op1 -> gen_trended_set(seed=500+s, N=2048, n_keep=1200, a=0.25, ell=600.0); unf = sort(unfold_poly(sort(x),5)); surr = sort(y[0] + u_pre*(y[-1]-y[0])), u_pre = default_rng(600+s).uniform(size=1200)",
     "trended GUE (complex Hermitian N=2048, semicircle truth-unfold, central 1200 kept, re-zeroed, warped by rho=1+0.25 sin(2 pi x/600)) -> deg-5 polyfit staircase unfold (unit-mean-density rank coordinates) -> replaced by 1200 pre-drawn iid uniforms over that span (the surrogate) -> sigma2",
     "unfold first, then surrogate: the trended GUE itself never reaches sigma2; the site sees iid uniforms (binomial process) over a ~1199-long rank span (mean spacing ~1)"),
    ("OP1 arm B: unf(surr(x)) = deg-5 unfold of n iid uniforms over the raw trended-GUE span",
     "holonomy/run_opt.py:op1 -> gen_trended_set(seed=500+s, N=2048, n_keep=1200, a=0.25, ell=600.0); surr then unf (deg 5); u_pre = default_rng(600+s).uniform(size=1200)",
     "trended GUE raw x -> replaced by 1200 iid uniforms over [x0, x_end] -> deg-5 polyfit staircase unfold (rank coordinates, mean spacing ~1) -> sigma2",
     "surrogate first, then unfold; again the site sees iid-uniform (Poisson-type) points, passed through the deg-5 lens"),
]
for entry, cp_prefix in (("bridge.observer_b:sigma2_direct_1d",
                          "holonomy/run_opt.py:op1 -> holonomy/transitions.py:sigma2_at(events,[20.0]) -> bridge/observer_b.py:sigma2_direct_1d"),
                         ("holonomy.transitions:sigma2_at",
                          "holonomy/run_opt.py:op1 -> holonomy/transitions.py:sigma2_at(events,[20.0])")):
    for inp, src, pre, note in op1_arms:
        R(C, entry, cp_prefix, inp, f"generator {src}", "generator", pre,
          1200, None, None, "16 seeds (op1_seeds), same n each", ["holonomy/run_opt.py:43", "holonomy/prereg_sealed.json:96"],
          "L = 20.0 (op1_L) only; sliding window starts arange(e0, e[-1]-L, step) with step = max(0.1*L, 1) = 2.0 (~590 windows)",
          [20.0], "NONRIGID:iid-uniform surrogate (n pre-drawn uniforms over the span = binomial/Poisson-type process; run_opt.py:46-48)",
          ["holonomy/run_opt.py:46-48", "holonomy/run_opt.py:5-7"], "yes", OPEV,
          note + "; Delta Sigma2(20) = sA - sB per seed is the OP1 statistic (+1.15 +- 0.23, z 4.92, opt_measured.json). Mean spacing ~1 after unfold so L=20 ~ 20 mean spacings.")

# longrange inputs for op1_materiality / op1_correctness
MAT = ["holonomy/op1_materiality.py:49", "holonomy/op1_materiality.py:52-63", "holonomy/op1_materiality.json:8-11"]
COR = ["holonomy/op1_correctness.py:34", "holonomy/op1_correctness.py:46-61", "holonomy/op1_correctness.json:8-11"]
lr_inputs = [
    ("materiality GUE reference ensemble (RIGID_GUE boundary)",
     f"generator {GUEGEN} gue_positions(1200, default_rng(90000+k)), k=0..7, via {LD}:_reference_ensembles(1200, 20.0, 8, 6, None)",
     "Dumitriu-Edelman beta=2 tridiagonal eigenvalues, semicircle-CDF unfold (x n), shifted to 0 -> unfold_empirical(deg=6) (polyfit staircase on [0,1]-conditioned x)",
     1200, "8 seeds, same n", MAT, "RMT", [GUEGEN], "yes",
     "holonomy/op1_materiality.py:main -> longrange_discriminator._reference_ensembles -> _ensemble -> longrange_stats(unfold_deg=6) -> {site}",
     "rigid_boundary = gue mean + 2.5 sd (0.679 + 2.5*0.151) is the materiality comparator."),
    ("materiality Poisson reference ensemble",
     f"generator {POIGEN} poisson_positions(1200, default_rng(92000+k)), k=0..7, via _reference_ensembles(1200, 20.0, 8, 6, None)",
     "cumsum Exp(1) -> unfold_empirical(deg=6)", 1200, "8 seeds, same n", MAT,
     "NONRIGID:Poisson generator (cumsum of Exp(1); instrument_confound.py:211-213)", [POIGEN], "no",
     "holonomy/op1_materiality.py:main -> _reference_ensembles -> _ensemble -> longrange_stats(unfold_deg=6) -> {site}",
     "poisson_band only reported in op1_materiality.json; the margin uses the GUE band and the renewal arm."),
    ("materiality Wigner-renewal arm (nearest surrogate arm)",
     f"generator {RENGEN} wigner_renewal(1200, default_rng(9100+k)), k=0..7",
     "i.i.d. Wigner-surmise (GUE NNS CDF) spacings by inverse-CDF, cumsum -> unfold_empirical(deg=6)",
     1200, "8 seeds; n = #spacings > 0 (<= 1200, == 1200 unless a u maps to 0)", MAT,
     "UNCLEAR", [RENGEN], "yes",
     "holonomy/op1_materiality.py:main -> longrange_stats(wigner_renewal(N,rng), 20.0, unfold_deg=6) -> {site}",
     "renewal is a non-Poisson renewal generator (sub-Poisson NNS, Sigma2 ~ linear per docstring longrange_discriminator.py:55-60; measured Sigma2(20) mean 3.60 vs GUE 0.68, op1_materiality.json:21-25), not in the NONRIGID list -> UNCLEAR. min over 8 seeds vs rigid boundary = margin 1.44x|Delta| < 3."),
    ("correctness renewal null band, lensed",
     f"generator {RENGEN} wigner_renewal(1200, default_rng(9200+k)), k=0..63",
     "Wigner-renewal cumsum -> unfold_empirical(deg=6)", 1200, "64 seeds (first run: 8 seeds, superseded but banked in-file)", COR,
     "UNCLEAR", [RENGEN], "yes",
     "holonomy/op1_correctness.py:main -> longrange_stats(pos, 20.0, unfold_deg=6) -> {site}",
     "matched-lens null band; z_matched = -0.04."),
    ("correctness renewal null band, unlensed",
     f"generator {RENGEN} wigner_renewal(1200, default_rng(9200+k)), k=0..63 (same draws as the lensed band)",
     "Wigner-renewal cumsum, NO unfold (unfold_deg=None): raw positions, mean spacing ~1 (Wigner surmise mean 1)",
     1200, "64 seeds", COR, "UNCLEAR", [RENGEN], "yes",
     "holonomy/op1_correctness.py:main -> longrange_stats(pos, 20.0) -> {site}",
     "mixed-lens null band; z_mixed = -0.32."),
    ("correctness renewal data arm, lensed",
     f"generator {RENGEN} wigner_renewal(1200, default_rng(9300+k)), k=0..63",
     "Wigner-renewal cumsum -> unfold_empirical(deg=6)", 1200, "64 seeds", COR, "UNCLEAR", [RENGEN], "yes",
     "holonomy/op1_correctness.py:main -> longrange_stats(wigner_renewal(N,rng), 20.0, unfold_deg=6) -> {site}",
     "renewal-class 'data' arm; its mean is z-scored against both null bands."),
]
for entry, site, wtxt in (("cross_substrate.axes:II1_sigma2_at_L", "axes.II1_sigma2_at_L", W_II1),
                          ("cross_substrate.axes:II2_delta3_at_L", "axes.II2_delta3_at_L", W_II2)):
    for (inp, src, pre, n, nv, nev, rig, rev, ovp, cp, note) in lr_inputs:
        if entry.endswith("II2_delta3_at_L"):
            ovp = "no"
            note = note + " Delta3 is computed by longrange_stats on every call but op1_materiality/op1_correctness read only ['sigma2']."
        R(C, entry, cp.format(site=site), inp, src, "generator", pre, n, None, None, nv, nev,
          f"L = 20.0 (fixed; op1_materiality.py:49 / op1_correctness.py:34). {wtxt}",
          [20.0], rig, rev, ovp, nev + II_EV, note + " Positions are in unit-mean-density coordinates after the lens, so L=20 ~ 20 mean spacings.")
R(C, "cross_substrate.longrange_discriminator:rate_aware_unfold",
  "not reached: op1_materiality/op1_correctness call longrange_stats / _reference_ensembles with unfold_bw=None",
  "not run on the claim's path", "none", "none", "", None, None, None, None,
  ["holonomy/op1_materiality.py:55", "holonomy/op1_materiality.py:60", "holonomy/op1_correctness.py:52-53",
   "holonomy/op1_correctness.py:59-60", f"{LD}:122-128"],
  "n/a", None, "UNCLEAR", [], "no",
  ["holonomy/op1_materiality.py:55-60", "holonomy/op1_correctness.py:52-60", f"{LD}:122-128"],
  "_apply_unfold calls rate_aware_unfold only when unfold_bw is not None; every OP1 call passes unfold_deg=6 or None and unfold_bw=None (materiality passes (N,L,SEEDS,DEG,None) to _reference_ensembles). run_opt.op1 uses holonomy unfold_poly, not longrange_discriminator.")

# ───────────────────────── IC_ARC_APPARATUS_BUILT ────────────────────────────
C = "IC_ARC_APPARATUS_BUILT"
AT = "arithmetic_toolkit.py"
FANO_EV = [f"{AT}:754-791", f"{AT}:458-490", "pll_bank.py:374-395", "phase22a/ars_classify.py:32-34"]
FANO_NOTE = ("fano_curve is called once per q band (q=1..30) on t_synth = cumsum(pooled unit-mean passage spacings) "
             "(arithmetic_toolkit.py:789-791). Denominator q pools every numerator a in [1,30] with gcd(a,q)=1 "
             "(pll_bank.farey_rationals includes the reciprocals, so c(q) = 30 at q=1 down to 8 at q=30). "
             "Exact n_q = sum_a (#{t_k : t_k*a/q > 1} - 1); n_range gives the UPPER BOUNDS c(q)*(n-1) (the >1 filter drops a few early events). "
             "joint_quadrant_diagnostic's labels use rep_int_q / rf_spike / ks_gue_q, not F_T1/F_T5, and the claim has no verdict statistic.")
FANO_W = "fano_curve on t_synth (unit mean spacing): T = geomspace(2*mean_sp, 0.5*duration, 30), non-overlapping windows; F also sampled at T = 1, 5, 20 mean spacings"
QMT = "cross_substrate/quadrant_marginal_test.py"


def fano_rows(script, cp, items):
    for (inp, src, sk, pre, n, nev, rig, rev, note) in items:
        nr = [8 * (n - 1), 30 * (n - 1)] if isinstance(n, int) else (n if isinstance(n, list) else None)
        if isinstance(n, list):
            nr = [8 * (n[0] - 1), 30 * (n[1] - 1)]
        R(C, "arithmetic_toolkit:fano_curve", cp, inp, src, sk, pre + " -> joint_q_profile(t, q_max=30): passage t*a/q - 1 (>0) per numerator, diff, /mean, pooled per q, cumsum = t_synth",
          None, None, nr, "per q band q=1..30 (n_range = upper bounds c(q)*(n_input-1); exact formula in notes)" + ("; and per unit" if isinstance(n, list) else ""),
          nev, FANO_W, [2.0, 5.0, 20.0], rig, rev, "no", [script] + FANO_EV, note + " " + FANO_NOTE)


qcp = f"{QMT}:main -> assess / metric_sanity -> quadrants_of -> arithmetic_toolkit.joint_q_profile -> fano_curve"
fano_rows(QMT, qcp, [
    ("ANCHOR periodic_q7 (n=2000)", f"generator {QMT}:gen_periodic_q7(seed=0, n=2000) = sort(arange(1..2000)*7 + 0.05 N(0,1))", "generator",
     "raw positions (no unfold)", 2000, [f"{QMT}:98-100", f"{QMT}:201-206"], "LATTICE", [f"{QMT}:98-100"], "Also its 4 order-scramble twins (separate row)."),
    ("ANCHOR rigid_grid_jittered (n=2000)", f"generator {QMT}:gen_rigid_grid_jittered(seed=0, n=2000) = sort(arange*7 + U(-1,1))", "generator",
     "raw positions", 2000, [f"{QMT}:103-105"], "LATTICE", [f"{QMT}:103-105"], ""),
    ("ANCHOR block_regime (n=2000)", f"generator {QMT}:gen_block_regime(seed=0, n=2000): cumsum(Exp(0.3) x1000, Exp(5.0) x1000)", "generator",
     "raw positions", 2000, [f"{QMT}:108-121"], "NONRIGID:Poisson generator (two exponential-ISI blocks; quadrant_marginal_test.py:108-121)", [f"{QMT}:118-121"], ""),
    ("zeta zeros, first 2000 (also re-run in metric_sanity)", "data data/odlyzko_zeros1.txt (max_rows=2000)", "data",
     "smooth unfolding (z/2pi) ln(max(z/(2 pi e),1)) + 7/8 (quadrant_marginal_test.py:54-57)", 2000, [f"{QMT}:54-57", "quadrant_marginal_test.parquet row zeta_zeros n=2000"],
     "ZETA", [f"{QMT}:54-57"], "File in live tree (1.8 MB)."),
    ("'prime_gaps' = first 3000 primes (raw prime values)", f"generator {QMT}:load_primes(n=3000) via sympy.prime(1..3000)", "generator",
     "raw primes as positions (no unfold; despite the label, not gaps)", 3000, [f"{QMT}:60-62", "quadrant_marginal_test.parquet row prime_gaps n=3000"],
     "UNCLEAR", [], "No legacy rigidity measurement of this input cited."),
    ("solar flares, first 3000 by tpeak (also re-run in metric_sanity)", "data data/solar_flares_plutino_1986_2023.csv (tpeak, sorted, first 3000)", "data",
     "tpeak -> unix seconds, sorted, first 3000 (no unfold)", 3000, [f"{QMT}:49", f"{QMT}:65-69", "quadrant_marginal_test.parquet row solar_flares n=3000"],
     "NONRIGID:legacy measured clustered in this pipeline (rep_int saturated at 0 in 100% of q-bands, quadrant_marginal_test.py:260-261)", [f"{QMT}:260-261"],
     "CSV has 358,885 data rows; only the earliest 3000 events are used."),
    ("Allen V1 spike trains, 20 units of the first session (drifting-gratings interval)", "data ~/fmexplorer/allen_cache/session_*/session_*.nwb (first file), units with >=1500 spikes in [first grating start, last grating stop]", "data",
     "per unit: spikes in the gratings interval, np.sort(spk)[:3000] (contiguous cap), no unfold", [1541, 3000],
     [f"{QMT}:72-95", "cross_substrate/quadrant_marginal_allen_cells.parquet (20 units, n 1541..3000)"],
     "UNCLEAR", [f"{QMT}:261"], "First 20 units in file order passing the 1500 floor (not restricted to V1 target units). rep_int saturation measured in 16/20 units only (quadrant_marginal_test.py:261) -> not all measured clustered."),
    ("metric_sanity Poisson (n=2000)", f"generator {QMT}:metric_sanity: cumsum(default_rng(20260604).exponential(1.0, 2000))", "generator",
     "raw positions", 2000, [f"{QMT}:182-188"], "NONRIGID:Poisson generator (quadrant_marginal_test.py:187)", [f"{QMT}:187"], ""),
    ("order-scramble twins of every assessed input (N_SCR=4 each)", f"derived {QMT}:order_scramble(t, rng) (ISI permutation + re-cumsum) of each input above", "derived",
     "ISI multiset of the parent permuted and re-cumsummed (same n as parent minus zero-ISI drops)", None, [f"{QMT}:48", f"{QMT}:131-135", f"{QMT}:160-162"],
     "UNCLEAR", [], "Renewal twins of each parent (incl. periodic_q7 near-delta ISIs -> still locally lattice-like); n = parent n (2000 / 3000 / 1541..3000)."),
])
# fix the twins row (n None) n_range
rows[-1]["n_range"] = [8 * 1540, 30 * 2999]

rcp = "cross_substrate/rf_decoy_battery.py:__main__ -> run_ground_truth_and_decoy / calibrate_floor / run_apparatus_gate -> aq_profile -> arithmetic_toolkit.joint_q_profile -> fano_curve"
RDB = "cross_substrate/rf_decoy_battery.py"
CP = "calibrator_panel.py"
fano_rows(RDB, rcp, [
    ("calibrator poisson (n=400)", f"generator {CP}:59-60 -> extractor_distinctness.py:60-62 _gen_poisson(seed, n=400)", "generator",
     "raw positions; seeds 0..7", 400, [f"{CP}:53", f"{CP}:60", f"{RDB}:159-176", f"{RDB}:180-197"], "NONRIGID:Poisson generator (extractor_distinctness.py:60-62)", ["extractor_distinctness.py:60-62"],
     "Also dead-timed (row below)."),
    ("calibrator beta=1_GOE (n=400)", f"generator {CP}:61 -> signal_gen.py:118 make_beta_ensemble_eigenvalues(400, 1, seed)", "generator",
     "DE tridiagonal, bulk-trimmed (80%), semicircle-unfolded unit mean spacing; seeds 0..7", 400, [f"{CP}:53", f"{CP}:61"], "RMT", ["signal_gen.py:118-133"], ""),
    ("calibrator beta=2_GUE (n=400)", f"generator {CP}:62 -> signal_gen.py:118 make_beta_ensemble_eigenvalues(400, 2, seed)", "generator",
     "as GOE; seeds 0..7", 400, [f"{CP}:53", f"{CP}:62"], "RMT", ["signal_gen.py:118-133"], "Also dead-timed (row below)."),
    ("calibrator beta=4_GSE (n=400)", f"generator {CP}:63 -> signal_gen.py:118 make_beta_ensemble_eigenvalues(400, 4, seed)", "generator",
     "as GOE; seeds 0..7", 400, [f"{CP}:53", f"{CP}:63"], "RMT", ["signal_gen.py:118-133"], ""),
    ("calibrator zeta_first_400", f"data data/odlyzko_zeros1.txt via {CP}:64 -> extractor_distinctness.py:87-91 _load_zeta(n=400)", "data",
     "smooth unfold (z/2pi) ln(max(z/(2 pi e),1)) + 7/8; identical for every seed", 400, [f"{CP}:64"], "ZETA", ["extractor_distinctness.py:87-91"], ""),
    ("calibrator uniform_jitter (n=400, jitter 0.10)", f"generator {CP}:65 -> signal_gen.py:195 make_uniform_jitter(400, 0.10, seed)", "generator",
     "t_n = n + 0.1 N(0,1); seeds 0..7", 400, [f"{CP}:65"], "LATTICE", ["signal_gen.py:195-208"], ""),
    ("calibrator periodic_q7 (n=400)", f"generator {CP}:66 -> extractor_distinctness.py:65-69 _gen_periodic(seed, 7.0, 0.05, n=400)", "generator",
     "seeds 0..7", 400, [f"{CP}:66-67"], "LATTICE", ["extractor_distinctness.py:65-69"], "Also thinned (row below)."),
    ("calibrator mixed_q7_q12 (n=400)", f"generator {CP}:68 -> extractor_distinctness.py:72-84 _gen_mixed(seed, n=400)", "generator",
     "two jittered combs (period 7 x160, period 12 x160) + Exp(7) background x120, sorted, first 400", 400, [f"{CP}:68", "extractor_distinctness.py:72-84"], "LATTICE", ["extractor_distinctness.py:72-84"],
     "Superposition of two periodic combs with a Poisson background; classed LATTICE for its comb components."),
    ("rigid_grid_jittered (n=400)", f"generator {RDB}:69-79 _gen_rigid_grid_jittered(seed): arange(1..400)*7 + U(-1,1)", "generator",
     "seeds 0..7", 400, [f"{RDB}:66", f"{RDB}:69-79"], "LATTICE", [f"{RDB}:69-79"], ""),
    ("order_scramble and iid_marginal twins of each calibrator", f"derived {RDB}:135-156 (ISI permutation / ISI bootstrap + cumsum)", "derived",
     "parent's ISIs permuted or resampled iid, re-cumsummed", 400, [f"{RDB}:135-156", f"{RDB}:191-196"], "UNCLEAR", [],
     "Renewal twins; n = parent n (400, minus zero-ISI drops)."),
    ("dead-timed poisson / beta=2_GUE (tau = 0.3, 0.6 x mean ISI)", f"derived {RDB}:run_apparatus_gate 3a -> instrument_confound.apply_deadtime(t, tau)", "derived",
     "parent calibrator (n=400) with events within tau of the previous kept event removed", None, [f"{RDB}:267-283"], "UNCLEAR", [],
     "n < 400, varies per seed and tau; not recorded (rf_decoy_battery prints only, no banked output). Class depends on parent (Poisson vs GUE)."),
    ("thinned periodic_q7 (p_keep 0.7, 0.4)", f"derived {RDB}:run_apparatus_gate 3b -> instrument_confound.random_thin(t, p_keep, rng)", "derived",
     "periodic_q7 (n=400) randomly thinned", None, [f"{RDB}:294-305"], "LATTICE", ["extractor_distinctness.py:65-69"],
     "n ~ binomial(400, p_keep) per seed; not recorded."),
])
# dead-time / thinned rows: n_range upper bounds from parent 400
for r in rows[-2:]:
    r["n_range"] = [8 * 399, 30 * 399]

# II1/II2 for IC_ARC: decoy battery + validate()
DB = "cross_substrate/trial_psth_unfold.py"
dec_ev = [f"{DB}:79-113", f"{DB}:116-139", f"{DB}:142-153", f"{DB}:36-75"]
DBCP = f"{DB}:__main__ -> decoy_battery(starts, stops, conds) -> {LD}:longrange_verdict(u, L=50, n_seeds=10, unfold_deg=None, ref_n=1500) -> longrange_stats / _reference_ensembles -> {{site}}"
decoy_inputs = [
    ("decoy battery: GUE intrinsic + imposed stimulus, PSTH-unfolded",
     f"generator {DB}:_impose_stimulus(LD.gue_positions, starts, stops, conds, default_rng(7)) on the drifting-gratings presentation table of the first Allen NWB",
     "gue_positions(Ntot) scaled to Lambda_total, inverse time-rescaled through lambda(t)=8*tune(ori)*(1+0.6 cos(2 pi tf tau)) per presentation, split into presentations -> psth_unfold (LOO condition PSTH, K=10) -> unit-mean positions",
     "RMT", [GUEGEN, f"{DB}:117"], "verdict GUE -> RIGID_GUE recorded (INSTRUMENT_CONFOUND_FINDINGS.md:411-415)"),
    ("decoy battery: Poisson intrinsic + imposed stimulus, PSTH-unfolded",
     f"generator {DB}:_impose_stimulus(LD.poisson_positions, ..., default_rng(7))",
     "as above with poisson_positions", "NONRIGID:Poisson generator (instrument_confound.py:211-213)", [POIGEN],
     "-> POISSON_INDEP recorded"),
    ("decoy battery: Wigner-renewal intrinsic + imposed stimulus, PSTH-unfolded",
     f"generator {DB}:_impose_stimulus(LD.wigner_renewal, ..., default_rng(7))",
     "as above with wigner_renewal", "UNCLEAR", [RENGEN], "-> INTERMEDIATE recorded"),
]
decoy_refs = [
    ("decoy battery GUE reference ensemble", f"generator {GUEGEN} gue_positions(1500, default_rng(90000+k)), k=0..9", "no unfold (unfold_deg=None)", 1500, "RMT", [GUEGEN]),
    ("decoy battery Poisson reference ensemble", f"generator {POIGEN} poisson_positions(1500, default_rng(92000+k)), k=0..9", "no unfold", 1500,
     "NONRIGID:Poisson generator (instrument_confound.py:211-213)", [POIGEN]),
]
VAL = f"{LD}:466-520"
VCP = f"{LD}:validate -> longrange_verdict(x, n_seeds=12, base_seed=..) [unfold_deg=6, n_ref=3000 -> n_e=2500, L=matched_L(2500)=50] -> longrange_stats / _reference_ensembles -> {{site}}"
val_inputs = [
    ("validate(): real GUE (n=2500)", f"generator {GUEGEN} gue_positions(2500, default_rng(0))", "unfold_empirical(deg=6)", 2500, "RMT", [GUEGEN]),
    ("validate(): Wigner-renewal decoy (n=2500)", f"generator {RENGEN} wigner_renewal(2500, default_rng(1))", "unfold_empirical(deg=6)", 2500, "UNCLEAR", [RENGEN]),
    ("validate(): cumulant-matched surrogate of the real GUE", "derived surrogates.py:424 cumulant_matched_events(real, default_rng(2)) (iid IEIs matching 3 cumulants, cumsum)", "unfold_empirical(deg=6)", 2500, "UNCLEAR", ["surrogates.py:424-437"]),
    ("validate(): GUE reference ensemble", f"generator {GUEGEN} gue_positions(2500, default_rng(90000+k)), k=0..11", "unfold_empirical(deg=6)", 2500, "RMT", [GUEGEN]),
    ("validate(): Poisson reference ensemble", f"generator {POIGEN} poisson_positions(2500, default_rng(92000+k)), k=0..11", "unfold_empirical(deg=6)", 2500, "NONRIGID:Poisson generator (instrument_confound.py:211-213)", [POIGEN]),
]
for entry, site, wtxt in (("cross_substrate.axes:II1_sigma2_at_L", "axes.II1_sigma2_at_L", W_II1),
                          ("cross_substrate.axes:II2_delta3_at_L", "axes.II2_delta3_at_L", W_II2)):
    for inp, src, pre, rig, rev, rec in decoy_inputs:
        R(C, entry, DBCP.format(site=site), inp, src, "generator", pre, None, None, None,
          "one call per sampler (single seed rng(7)); Ntot set by the session's presentation table",
          [f"{DB}:101-102"], f"L = 50.0 (decoy_battery default). {wtxt}", [50.0], rig, rev, "no",
          dec_ev + II_EV,
          "n = Ntot = int(Lambda_total) with Lambda_total = integral of 8*tune*(1+0.6cos) over all drifting-gratings presentation durations of the FIRST session in ~/fmexplorer/allen_cache (trial_psth_unfold.py:89-102); depends on the NWB presentation table, not recorded anywhere at the pin -> null. psth_unfold output is unit-mean, so L=50 ~ 50 mean spacings. "
          + rec + ". Claim is a tool inventory with no verdict statistic; the battery is the deployment gate it names."
          + (" Delta3 computed but the battery reads only sigma2 verdict/obs." if "II2" in entry else ""))
    for inp, src, pre, n, rig, rev in decoy_refs:
        R(C, entry, DBCP.format(site=site), inp, src, "generator", pre, n, None, None, "10 seeds, same n",
          [f"{DB}:116", f"{DB}:124", f"{LD}:310"], f"L = 50.0. {wtxt}", [50.0], rig, rev, "no", dec_ev + II_EV,
          "References at ref_n=1500 with no lens (cache key (1500, 50.0, 10, None, None)); raw positions have mean spacing ~1 so L=50 ~ 50 mean spacings.")
    for inp, src, pre, n, rig, rev in val_inputs:
        R(C, entry, VCP.format(site=site), inp, src, "derived" if src.startswith("derived") else "generator", pre, n, None, None,
          ("12 seeds" if "reference" in inp else "single draw"), [f"{LD}:475-476", f"{LD}:310"],
          f"L = matched_L(2500) = clip(0.02*2500, 5, 50) = 50.0. {wtxt}", [50.0], rig, rev, "no", [VAL] + II_EV,
          "longrange_discriminator.validate() is the module's closed-loop proof of the 'discriminator with the Wigner-renewal decoy' the claim inventories; the claim cites no run, so this is the module's own self-test (not a traced ref; included for completeness). Lens deg 6 -> unit-mean positions.")
R(C, "cross_substrate.longrange_discriminator:rate_aware_unfold",
  f"not reached: decoy_battery -> longrange_verdict(..., unfold_deg=None, unfold_bw default None); validate() uses unfold_deg=6",
  "not run on the claim's path", "none", "none", "", None, None, None, None,
  [f"{DB}:124", f"{LD}:122-128"], "n/a", None, "UNCLEAR", [], "no", [f"{DB}:124", f"{LD}:122-128", f"{LD}:399-438"],
  "The traced refs (longrange_verdict, decoy_battery) never pass unfold_bw. In the module, only validate_rate_unfold (bw 10/30/100 on gue_positions(2500,rng0) and wigner_renewal(2500,rng1), ref_n=1500) and rate_sensitivity pass it; that is the IC arc's '#2' negative result, not among this claim's traced refs.")

# ───────────────────────── IC_CROSS_DOMAIN_ENVELOPE ──────────────────────────
C = "IC_CROSS_DOMAIN_ENVELOPE"
CC = "cross_substrate/comcat_port.py"
FL = "cross_substrate/findings_log.md"
cc_inputs = [
    ("ComCat global M>=4.5 catalog, full (G1)", "data cross_substrate/coordinates/comcat/global_m45.csv (time column -> unix seconds)",
     "load_catalog: ISO time -> unix s, sorted; positions passed RAW (no unfold) to compute_family_II(times)", 173122,
     [f"{CC}:294", f"{CC}:298", "cross_substrate/coordinates/comcat-fingerprint.jsonl:1 (n_events 173122)", "wc -l global_m45.csv = 173123 (header + 173122)"],
     "L = matched_L(173122) = 50.0 in SECONDS (raw unix time); 400 capped windows. Span 2000-2025 (findings_log.md:1747) -> mean spacing ~4.6e3 s, so L ~ 0.011 mean spacings (approx)",
     [0.011], "NONRIGID:legacy measured clustered (CV 1.20, mass<0.3 0.338 vs Poisson floor 0.259; findings_log.md:1747-1750)", [f"{FL}:1747-1750"],
     f"{CC}:main -> fingerprint(cat['t']) -> axes.compute_family_II(times) -> {{site}}"),
    ("ComCat catalog, Gardner-Knopoff declustered at time_scale 1.0 (G2)", "data cross_substrate/coordinates/comcat/global_m45.csv -> gardner_knopoff(cat, 1.0) mask",
     "GK window declustering (mainshocks + isolated kept), raw unix-second times to compute_family_II", 55741,
     [f"{CC}:314-319", "cross_substrate/coordinates/comcat-fingerprint.jsonl:1 (G2 scale_1.0 n_kept 55741)"],
     "L = matched_L(55741) = 50.0 s (raw time); mean spacing ~1.4e4 s -> L ~ 0.0035 mean spacings (approx)",
     [0.0035], "NONRIGID:legacy measured Poisson-like after declustering (ks_poisson 0.014, CV 1.04; findings_log.md:1750-1752)", [f"{FL}:1750-1752"],
     f"{CC}:main -> fingerprint(td, with_longrange=True only for scale 1.0) -> axes.compute_family_II -> {{site}}"),
]
for entry, site in (("cross_substrate.axes:II1_sigma2_at_L", "axes.II1_sigma2_at_L"),
                    ("cross_substrate.axes:II2_delta3_at_L", "axes.II2_delta3_at_L")):
    for inp, src, pre, n, nev, win, wms, rig, rev, cp in cc_inputs:
        R(C, entry, cp.format(site=site), inp, src, "data", pre, n, None, None, None, nev,
          win + ("; Sigma2 count variance" if "II1" in entry else "; Delta3 64 eval points per window"),
          wms, rig, rev, "no", [f"{CC}:128-135", f"{CC}:284-322", f"{AX}:355-414"] + nev,
          "Family II on RAW event times (no unfold), so L=50 s is far below one mean spacing; values banked in comcat-fingerprint.jsonl. Claim's 'clustering recovered / declustering Poisson-ward' reads mass<0.3, CV, ks_poisson (Family I + clustering readout), not Family II. Scales 0.5/2.0 and G3 fault run with_longrange=False (comcat_port.py:317, 332). Envelope claim cites the script as a pointer only.")

# ───────────────────────── IC_H1_STRUCTURAL_READING_WALKED_BACK ──────────────
C = "IC_H1_STRUCTURAL_READING_WALKED_BACK"
LA = "cross_substrate/longrange_allen_audit.py"
LP = "cross_substrate/longrange_allen_psth_audit.py"
ICF = "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md"
ALLEN_RIG = "NONRIGID:legacy measured super-Poissonian: 93/100 SUPER_POISSON pre-unfold (INSTRUMENT_CONFOUND_FINDINGS.md:363), 96/100 after PSTH unfold (longrange_allen_psth_results.json:5), 0/100 RIGID"
h1_inputs = [
    ("Allen V1 drifting-gratings trains, pre-unfold (smooth-poly lens)",
     "data ~/fmexplorer/allen_cache/session_*/session_*.nwb, units in data/phase24_results/h1_allen_comparison.parquet (OSI targets)",
     "data", "allen_osi_gap.gratings_train: spikes within each presentation, gap-removed concatenation; first 4000 spikes kept (CAP); units with >=200 spikes; longrange_verdict lens unfold_empirical deg 6 (verdict) and deg 3/6/10 (unfolding_sensitivity)",
     None, None, [233, 4000], "per unit (100 units; 46 at the 4000 cap)",
     [f"{LA}:49", f"{LA}:66-76", "cross_substrate/longrange_allen_cells.parquet (100 rows, n 233..4000)", "cross_substrate/longrange_allen_results.json:2"],
     ALLEN_RIG, [f"{ICF}:363", "cross_substrate/longrange_allen_results.json:8-10"], "yes",
     f"{LA}:main -> collect -> LD.longrange_verdict(tr, L=50, n_seeds=12, unfold_deg=6, ref_n=1500) and LD.unfolding_sensitivity(tr, degs=(3,6,10), ...) -> longrange_stats -> {{site}}",
     "Spearman(OSI, sigma2) = +0.135 over the 86 lens-INVARIANT units. Non-super units (5 POISSON_INDEP, 2 INTERMEDIATE pre) were not individually measured super-Poisson; none RIGID."),
    ("Allen V1 drifting-gratings trains, trial-PSTH-unfolded",
     "data ~/fmexplorer/allen_cache/session_*/session_*.nwb, same OSI target units",
     "data", "unit_presentations (per-presentation relative spike times, (orientation, TF) condition) -> trial_psth_unfold.psth_unfold (LOO condition PSTH, K=10, time-rescaling, then unit-mean renorm) ; no cap; unfold_deg=None",
     None, None, [233, 59924], "per unit (100 units)",
     [f"{LP}:40-52", f"{LP}:71-83", "cross_substrate/longrange_allen_psth_cells.parquet (100 rows, n 233..59924)", "cross_substrate/longrange_allen_psth_results.json:2"],
     ALLEN_RIG, ["cross_substrate/longrange_allen_psth_results.json:5", f"{ICF}:420"], "yes",
     f"{LP}:main -> psth_unfold -> LD.longrange_verdict(u_unf, L=50, n_seeds=12, unfold_deg=None, ref_n=1500) -> longrange_stats -> {{site}}",
     "Recorded n is the pre-unfold spike total; the site sees psth_unfold output, which drops zero-diff duplicates (size <= n). Spearman(OSI, sigma2_psth) = -0.077; 96/100 SUPER_POISSON."),
]
h1_refs = [
    ("pre-unfold GUE reference ensembles (lens deg 3, 6, 10)", f"generator {GUEGEN} gue_positions(1500, default_rng(90000+k)), k=0..11", "unfold_empirical(deg) for deg in {3,6,10}", "RMT", [GUEGEN], "yes",
     f"{LA}:collect -> longrange_verdict / unfolding_sensitivity -> _reference_ensembles(1500, 50.0, 12, deg, None) -> _ensemble -> longrange_stats -> {{site}}",
     "Feeds the pre-unfold verdicts (longrange column) joined into the post-PSTH comparison."),
    ("pre-unfold Poisson reference ensembles (lens deg 3, 6, 10)", f"generator {POIGEN} poisson_positions(1500, default_rng(92000+k)), k=0..11", "unfold_empirical(deg) for deg in {3,6,10}",
     "NONRIGID:Poisson generator (instrument_confound.py:211-213)", [POIGEN], "yes",
     f"{LA}:collect -> _reference_ensembles(1500, 50.0, 12, deg, None) -> {{site}}", "SUPER_POISSON line = 1.5 x Poisson mean."),
    ("post-PSTH GUE reference ensemble (no lens)", f"generator {GUEGEN} gue_positions(1500, default_rng(90000+k)), k=0..11", "none (unfold_deg=None)", "RMT", [GUEGEN], "yes",
     f"{LP}:main -> longrange_verdict -> _reference_ensembles(1500, 50.0, 12, None, None) -> {{site}}", "0/100 RIGID_GUE read against this band."),
    ("post-PSTH Poisson reference ensemble (no lens)", f"generator {POIGEN} poisson_positions(1500, default_rng(92000+k)), k=0..11", "none",
     "NONRIGID:Poisson generator (instrument_confound.py:211-213)", [POIGEN], "yes",
     f"{LP}:main -> _reference_ensembles(1500, 50.0, 12, None, None) -> {{site}}", "96/100 SUPER_POISSON = sigma2 > 1.5 x this band's mean."),
]
for entry, site, wtxt in (("cross_substrate.axes:II1_sigma2_at_L", "axes.II1_sigma2_at_L", W_II1),
                          ("cross_substrate.axes:II2_delta3_at_L", "axes.II2_delta3_at_L", W_II2)):
    is2 = "II2" in entry
    for (inp, src, sk, pre, n, nv, nr, nvo, nev, rig, rev, ovp, cp, note) in h1_inputs:
        R(C, entry, cp.format(site=site), inp, src, sk, pre, n, nv, nr, nvo, nev,
          f"L = 50.0 (fixed, {LA}:46 / {LP}:35), unit-mean coordinates after the lens -> ~50 mean spacings. {wtxt}",
          [50.0], rig, rev, "no" if is2 else ovp, nev + II_EV,
          note + (" Delta3 computed (cross-check) but the claim reads sigma2 only." if is2 else ""))
    for (inp, src, pre, rig, rev, ovp, cp, note) in h1_refs:
        R(C, entry, cp.format(site=site), inp, src, "generator", pre, 1500, None, None, "12 seeds, same n",
          [f"{LA}:47-48", f"{LP}:36-37", f"{LD}:310"], f"L = 50.0. {wtxt}", [50.0], rig, rev, "no" if is2 else ovp, II_EV,
          note + (" Delta3 not read." if is2 else ""))
    for inp, src, pre, rig, rev, rec in decoy_inputs:
        R(C, entry, DBCP.format(site=site), inp, src, "generator", pre, None, None, None,
          "one call per sampler (rng 7); Ntot set by the first session's presentation table", [f"{DB}:101-102"],
          f"L = 50.0. {wtxt}", [50.0], rig, rev, "no", dec_ev + II_EV,
          "Pre-deployment gate for the PSTH unfold (run from trial_psth_unfold.__main__, not from longrange_allen_psth_audit.main). n = int(Lambda_total) over the first session's drifting-gratings presentations; not recorded at the pin -> null. " + rec + ".")
    for inp, src, pre, n, rig, rev in decoy_refs:
        R(C, entry, DBCP.format(site=site), inp, src, "generator", pre, n, None, None, "10 seeds, same n",
          [f"{DB}:116", f"{DB}:124"], f"L = 50.0. {wtxt}", [50.0], rig, rev, "no", dec_ev + II_EV,
          "Decoy-battery references: ref_n=1500, n_seeds=10, no lens (different cache key from the audit's 12-seed band).")
R(C, "cross_substrate.longrange_discriminator:rate_aware_unfold",
  "not reached: longrange_allen_audit (unfold_deg=6 / 3,6,10), longrange_allen_psth_audit (unfold_deg=None) and decoy_battery (unfold_deg=None) never pass unfold_bw",
  "not run on the claim's path", "none", "none", "", None, None, None, None,
  [f"{LA}:73-75", f"{LP}:78-79", f"{DB}:124", f"{LD}:122-128"], "n/a", None, "UNCLEAR", [], "no",
  [f"{LA}:73-75", f"{LP}:78-79", f"{DB}:124", f"{LD}:122-128"],
  "rate_aware_unfold runs only when unfold_bw is not None (_apply_unfold); the audit's printed bound says rate-aware self-unfold is aliased and not used (longrange_allen_audit.py:149-151).")

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows))
from collections import Counter
print(Counter(r["rigidity"].split(":")[0] for r in rows))
for r in rows:
    if r["n"] is None or r["rigidity"] == "UNCLEAR":
        print(r["claim"], "|", r["entry"], "|", r["input"][:70], "|", r["rigidity"][:10], "| n", r["n"])

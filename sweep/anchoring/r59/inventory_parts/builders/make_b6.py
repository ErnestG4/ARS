import json

OUT = "/home/combust/fmexplorer/ARSv2/sweep/anchoring/r59/inventory_parts/B6.jsonl"
rows = []


def row(claim, entry, call_path, inp, source, source_kind, preprocessing, n, n_values, n_range,
        n_varies_over, n_evidence, windows, wms, rigidity, rig_ev, onv, evidence, notes):
    rows.append(dict(claim=claim, entry=entry, call_path=call_path, input=inp, source=source,
                     source_kind=source_kind, preprocessing=preprocessing, n=n, n_values=n_values,
                     n_range=n_range, n_varies_over=n_varies_over, n_evidence=n_evidence,
                     windows=windows, windows_mean_spacings=wms, rigidity=rigidity,
                     rigidity_evidence=rig_ev, on_verdict_path=onv, evidence=evidence, notes=notes,
                     grade="READER"))


S2D = "bridge.observer_b:sigma2_direct_1d"
S2AT = "holonomy.transitions:sigma2_at"
FS = "fullseq.transitions_1d:sigma2"
UNV = "universality:number_variance"
P7 = "phase32b.per_cell_decomposition:per_cell_per_window_p7"
DF = "derivflow.track0_harness:sigma2"
FANO = "arithmetic_toolkit:fano_curve"

# ---------------------------------------------------------------- bridge
row("BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE", S2D,
    "none: bridge/run_bridge_b.py (B2 section) and bridge/patch_b2_addenda.py import only WedgeWindow, pcf_2d, k_2d, k_inhom from observer_b; sigma2_direct_1d is never called",
    "not run on the claim's path", "none (claim's own input: Gaussian primes in the sealed annular wedge, bridge/gaussian_prime_annulus.py:build, R1=3000, R2=3600, 2-D)",
    "none", "n/a", None, None, None, None, [],
    "n/a", None, "UNCLEAR", [], "no",
    ["bridge/run_bridge_b.py:17", "bridge/run_bridge_b.py:95-97", "bridge/run_bridge_b.py:123",
     "bridge/patch_b2_addenda.py:24-26", "bridge/patch_b2_addenda.py:34", "bridge/observer_b.py:103-115",
     "bridge/observer_b.py:234-251", "bridge/gaussian_prime_annulus.py:25"],
    "The T22 static closure reaches sigma2_direct_1d only through the module-level ref 'function bridge/observer_b.py:WedgeWindow' (same module). grep of the pinned tree: sigma2_direct_1d is called only by bridge/run_bridge_a.py, pilot_tolerances.py, pilot2_gluing.py, test_sigma2_equality.py and holonomy/transitions.py:sigma2_at; none is on this claim's path. The claim's statistic is 2-D (pcf_2d, DPP/Thomas minimum-contrast). Its 2-D input is lattice-supported (checkerboard Z[i] sublattice, pcf comb, EPISTEMIC_STATE.md:2033-2045); rigidity left UNCLEAR because the site never runs.")

row("BRIDGE_FIX2_TWIN_SPATIAL", S2D,
    "none: bridge/fix2_replicates.py imports WedgeWindow, k_2d, k_inhom only; sigma2_direct_1d is never called",
    "not run on the claim's path", "none (claim's own input: synthetic 4.7x-gradient inhomogeneous point process in the sealed wedge, exact thinning sampler, 3 seeds, 2-D)",
    "none", "n/a", None, None, None, None, [],
    "n/a", None, "UNCLEAR", [], "no",
    ["bridge/fix2_replicates.py:14-17", "bridge/observer_b.py:103-115", "bridge/observer_b.py:234-251"],
    "Reached only via the module-level ref to WedgeWindow. The claim's statistic is K_inhom / k_2d (2-D). Site not run, so no n or class applies.")

row("BRIDGE_GLUING_IDENTITY_SNR_LAW", S2D,
    "bridge/pilot2_gluing.py (module level, 1-D GUE block) -> observer_b.sigma2_direct_1d(u, L_LIST)",
    "GUE N=4096 bulk, semicircle-CDF unfolded, 5% trimmed per edge",
    "generator bridge/bank_gue_pcf_anchor.py:gue_levels(4096, seed), seeds 800..805 (dense complex Hermitian (X+X^H)/2, X entries N(0,1)+iN(0,1))",
    "generator",
    "u = sort(semicircle_unfold(levels, 4096)) (u = 4096*F_sc, exact semicircle CDF, unit mean density); trim k = int(0.05*4096) = 204 per edge -> u[204:-204]; same u also feeds pcf_1d for the gluing identity",
    3688, None, None, "same n for each of the 6 seeds",
    ["bridge/pilot2_gluing.py:61-63", "bridge/bank_gue_pcf_anchor.py:32", "bridge/bank_gue_pcf_anchor.py:44-49"],
    "L_LIST = [2, 5, 10, 20] (unit-mean units); slide step max(0.1*L, 1.0); window positions arange(e0, e_end - L, step); ddof=1",
    [2.0, 5.0, 10.0, 20.0], "RMT", ["bridge/bank_gue_pcf_anchor.py:37-41"], "yes",
    ["bridge/pilot2_gluing.py:56-71", "bridge/observer_b.py:234-251", "bridge/bank_gue_pcf_anchor.py:37-49"],
    "The site output is the 'direct' Sigma^2 against which the gluing-identity Sigma^2 is compared (rel = |ident - direct|/direct), i.e. the measured SNR law's denominator. The 2-D arms of the SNR law (Thomas in pilot2_gluing.py, Ginibre/Poisson/Thomas in run_bridge_a.py) use sigma2_disk_direct / disk_counts_grid, not this site.")

row("BRIDGE_TRANSITIONS_GLUE", S2D,
    "bridge/run_bridge_a.py (module level, zeta window) -> observer_b.sigma2_direct_1d(u, L_LIST)",
    "zeta zeros, first 100,000 (Odlyzko zeros1), RvM-unfolded",
    "data/odlyzko_zeros1.txt (live tree; 100,000 lines, heights 14.134725142 .. 74920.827498994)",
    "data",
    "gam = np.loadtxt(...); u = arsrh/phase1_zeta_crossover.py:unfold_zeta(gam): N(t) = (t/2pi) log(t/2pi) - t/2pi + 7/8, u = N - N[0] (unit mean); no window, no trim",
    100000, None, None, None,
    ["wc -l data/odlyzko_zeros1.txt = 100000", "bridge/bridge_a_measured.json A1_zeta.n = 100000", "bridge/run_bridge_a.py:67-68", "bridge/run_bridge_a.py:83"],
    "L_LIST = [2, 5, 10, 20] (unit-mean units); slide step max(0.1*L, 1.0); ddof=1",
    [2.0, 5.0, 10.0, 20.0], "ZETA", ["bridge/run_bridge_a.py:67"], "unclear",
    ["bridge/run_bridge_a.py:44", "bridge/run_bridge_a.py:66-95", "arsrh/phase1_zeta_crossover.py:62-66", "bridge/observer_b.py:234-251", "bridge/RESULTS_BRIDGE.md:38", "bridge/RESULTS_BRIDGE.md:43-46"],
    "The site's output feeds the G-A3 1-D zeta gluing gate (gated at L <= 5) and the descriptive Sigma^2(20) = 0.584 in the dual-dialect row (RESULTS_BRIDGE.md:43-44). The claim's stated statistic (r-tilde, KS_GUE, pcf vs sine kernel, K agreement, dppm) does not use it, so 'unclear'.")

row("BRIDGE_TRANSITIONS_GLUE", S2D,
    "bridge/run_bridge_a.py (module level, A1 Poisson block) -> observer_b.sigma2_direct_1d(e, L_LIST)",
    "1-D homogeneous Poisson, unit intensity",
    "generator: np.sort(np.random.default_rng(s).uniform(0, 100000, 100000)), s in {1, 2, 3}",
    "generator", "none (lam = 1 by construction)",
    100000, None, None, "same n for each of the 3 seeds", ["bridge/run_bridge_a.py:47-49"],
    "L_LIST = [2, 5, 10, 20]; slide step max(0.1*L, 1.0); ddof=1",
    [2.0, 5.0, 10.0, 20.0], "NONRIGID:Poisson generator (iid uniform positions)", ["bridge/run_bridge_a.py:49"], "no",
    ["bridge/run_bridge_a.py:46-64", "bridge/observer_b.py:234-251"],
    "Feeds only the G-A3 1-D Poisson gluing gate, not the claim's stated statistic.")

row("BRIDGE_TRANSITIONS_GLUE", UNV,
    "bridge/run_bridge_a.py:77 -> universality.number_variance(np.arange(200, dtype=float), L_max=20.0, n_L=40)",
    "dummy integer lattice 0..199 (used only to pull the analytic reference curves)",
    "generator: np.arange(200, dtype=float)", "generator", "none",
    200, None, None, None, ["bridge/run_bridge_a.py:77"],
    "L = linspace(0.5, 20, 40); slide step max(0.1*L, 1.0); ddof=1 (observed sigma2 computed then discarded)",
    None, "LATTICE", ["bridge/run_bridge_a.py:75-77"], "no",
    ["bridge/run_bridge_a.py:75-77", "bridge/run_bridge_a.py:87", "universality.py:134-177"],
    "Only nv_ref['L'] and nv_ref['gue'] (data-independent analytic curve) are read (sigma2_L20_gue_ref, run_bridge_a.py:87); the observed sigma2 of the lattice is never used. Mean spacing 1, so the L grid is already in mean spacings (0.5..20, 40 points).")

# ---------------------------------------------------------------- fullseq
FS_PRE = ("apply_sequence(pts, order, u, partner): T1 window central 60% by rank (keeps int(0.6 n)); T2 deg-6 polyfit of ranks 1..n on rescaled positions (unit density); "
          "T3 thin keep u < 0.7 with PRE-DRAWN u (after T5 the pooled set has no u, so u is redrawn from default_rng(0)); T4 rescale spacings to unit mean; "
          "T5 pool: superpose the partner rescaled to the current span. Type rule T1 before T5. Site reads the final set at L_STAT = 20.")
FS_EV = ["fullseq/transitions_1d.py:29-91", "fullseq/transitions_1d.py:104-110", "fullseq/transitions_1d.py:115-125"]
FS_WIN = ("single L_STAT = 20.0 in the final set's coordinates; step max(0.1*20, 1) = 2; ddof=1. Final density depends on the ordering: "
          "about 1 per unit when T2 or T4 is last, about 2.2 per unit when T5 follows T2/T4 (unit-density set plus the 800 pooled partner points over the same span), "
          "about 0.7 per unit when T3 follows a density-setting step; so L=20 spans roughly 14 to 44 mean spacings across orderings")


def fs_row(claim, call_path, inp, src, n0, nv, onv, extra_ev, notes):
    row(claim, FS, call_path, inp, src, "generator", FS_PRE, None, nv, None,
        "per ordering (T3 before vs after T5) and per seed (binomial thinning, sd about sqrt(0.21 m), roughly 14-20 points)",
        ["fullseq/transitions_1d.py:32-33", "fullseq/transitions_1d.py:57", "fullseq/transitions_1d.py:84-87"] + extra_ev,
        FS_WIN, None, "RMT", ["fullseq/subadditivity_test.py:51-56"], onv, FS_EV + extra_ev,
        ("n is not recorded. From the code, with n0 GUE points and an n0/2 partner, the final n is about 0.6*0.7*n0 + n0/2 when T3 precedes T5 "
         f"(n0={n0}: about {nv[1]}) and about 0.7*(0.6*n0 + n0/2) when T3 follows T5 (about {nv[0]}); exact counts vary per seed with the binomial thinning, so n = null and n_values are the expected counts. " + notes))


fs_row("FM_PAIRWISE_HOLONOMY_NOT_BOUND",
       "fullseq/subadditivity_test.py:main -> transitions_1d.apply_sequence(pts, o, u, partner) -> transitions_1d.sigma2(p_o, 20.0) (all 59 admissible orderings + the reference + pairwise transpositions)",
       "GUE N=1600 semicircle-unfolded, transformed by the 5-transition stack",
       "generator fullseq/subadditivity_test.py:gue_unfolded(1600, default_rng(sd)) for sd in 0..23 (complex GUE, H=(A+A^H)/sqrt(2n), semicircle CDF * n); partner gue_unfolded(800, default_rng(sd+500)); u = rng.uniform(size=1600) from the same rng",
       1600, [1232, 1472], "yes",
       ["fullseq/subadditivity_test.py:47", "fullseq/subadditivity_test.py:68-74", "fullseq/subadditivity_test.py:96-103"],
       "H per ordering = mean(sigma2(ordering) - sigma2(reference)) - pairwise sum; the 6.9x is a ratio of subadditivity.json rows.")

fs_row("FULLSEQ_HIGHER_ORDER_MEASURED",
       "fullseq/run_fullseq.py (module level S2/S1) -> substrate(sd) -> transitions_1d.apply_sequence -> transitions_1d.sigma2(p, 20.0)",
       "GUE N=1600 semicircle-unfolded, transformed by the 5-transition stack",
       "generator fullseq/run_fullseq.py:substrate(seed) for seed 0..23: gue_unfolded(1600, default_rng(seed)); partner gue_unfolded(800, default_rng(seed+500)); u = rng.uniform(size=1600)",
       1600, [1232, 1472], "yes",
       ["fullseq/run_fullseq.py:33-35", "fullseq/run_fullseq.py:47-52", "fullseq/run_fullseq.py:118-133", "fullseq/run_fullseq.py:176-178"],
       "Orderings: sealed sample (4 adjacent transpositions, 3-cycles on T1..T3, reversal, 6 seeded random permutations, deduplicated, admissible) plus the reference and pairwise transpositions for S1.")

fs_row("FULLSEQ_SATURATION_MECHANISM",
       "fullseq/subadditivity_test.py:main -> transitions_1d.apply_sequence -> transitions_1d.sigma2(p_o, 20.0)",
       "GUE N=1600 semicircle-unfolded, transformed by the 5-transition stack (subadditivity run)",
       "generator fullseq/subadditivity_test.py:gue_unfolded(1600, default_rng(sd)), sd 0..23; partner gue_unfolded(800, default_rng(sd+500))",
       1600, [1232, 1472], "yes",
       ["fullseq/subadditivity_test.py:47", "fullseq/subadditivity_test.py:68-74", "fullseq/RESULTS_FULLSEQ.md:137"],
       "The 10 super-additive orderings and the pinned Delta ~ -3.20 are read from subadditivity.json rows (RESULTS_FULLSEQ.md:137).")

fs_row("FULLSEQ_SATURATION_MECHANISM",
       "fullseq/regime_law.py:main -> measure(1600, 24, 0) -> transitions_1d.apply_sequence -> transitions_1d.sigma2(., 20.0)",
       "GUE N=1600 semicircle-unfolded, regime-law run 1",
       "generator fullseq/regime_law.py:gue_unfolded(1600, default_rng(0+sd)), sd 0..23; partner gue_unfolded(800, default_rng(sd+5000)) (partners DIFFER from subadditivity_test's sd+500)",
       1600, [1232, 1472], "unclear",
       ["fullseq/regime_law.py:56-65", "fullseq/regime_law.py:103"],
       "regime_law.py is the post-hoc two-regime law built on the mechanism (its docstring restates 'pinned at ~ -3.20'); RESULTS_FULLSEQ.md:173-177 records that its 'floor' is not constant.")

fs_row("FULLSEQ_SATURATION_MECHANISM",
       "fullseq/regime_law.py:main -> measure(2400, 24, 700) -> transitions_1d.apply_sequence -> transitions_1d.sigma2(., 20.0)",
       "GUE N=2400 semicircle-unfolded, regime-law run 2 (fresh seeds)",
       "generator fullseq/regime_law.py:gue_unfolded(2400, default_rng(700+sd)), sd 0..23; partner gue_unfolded(1200, default_rng(700+sd+5000))",
       2400, [1848, 2208], "no",
       ["fullseq/regime_law.py:56-65", "fullseq/regime_law.py:125"],
       "Out-of-sample test of the regime law; not the source of the saturation statement.")

fs_row("FULLSEQ_UNFOLD_AFTER_POOL_RISK",
       "fullseq/subadditivity_test.py:main -> transitions_1d.apply_sequence -> transitions_1d.sigma2(p_o, 20.0)",
       "GUE N=1600 semicircle-unfolded, transformed by the 5-transition stack (run 1 = subadditivity.json)",
       "generator fullseq/subadditivity_test.py:gue_unfolded(1600, default_rng(sd)), sd 0..23; partner gue_unfolded(800, default_rng(sd+500))",
       1600, [1232, 1472], "yes",
       ["fullseq/subadditivity_test.py:47", "fullseq/subadditivity_test.py:68-74", "fullseq/verify_fullseq.py:76-84"],
       "Run-1 fractions (55% after vs 13% before) are recomputed from subadditivity.json by verify_fullseq.py:76-84.")

fs_row("FULLSEQ_UNFOLD_AFTER_POOL_RISK",
       "fullseq/regime_law.py:main -> measure(2400, 24, 700) -> transitions_1d.apply_sequence -> transitions_1d.sigma2(., 20.0)",
       "GUE N=2400 semicircle-unfolded, regime-law run 2 (fresh seeds)",
       "generator fullseq/regime_law.py:gue_unfolded(2400, default_rng(700+sd)), sd 0..23; partner gue_unfolded(1200, default_rng(700+sd+5000))",
       2400, [1848, 2208], "yes",
       ["fullseq/regime_law.py:56-65", "fullseq/regime_law.py:125", "fullseq/RESULTS_FULLSEQ.md:182-185"],
       "Run 2 (n=2400) is the replication giving 50% after vs 13% before (RESULTS_FULLSEQ.md:184-185).")

fs_row("FULLSEQ_UNFOLD_AFTER_POOL_RISK",
       "fullseq/regime_law.py:main -> measure(1600, 24, 0) -> transitions_1d.apply_sequence -> transitions_1d.sigma2(., 20.0)",
       "GUE N=1600 semicircle-unfolded, regime-law run 1",
       "generator fullseq/regime_law.py:gue_unfolded(1600, default_rng(sd)), sd 0..23; partner gue_unfolded(800, default_rng(sd+5000))",
       1600, [1232, 1472], "unclear",
       ["fullseq/regime_law.py:56-65", "fullseq/regime_law.py:103"],
       "regime_law run 1 uses different partners from subadditivity_test; the claim's run-1 figure is the subadditivity.json one, so this run's role is unclear.")

# ---------------------------------------------------------------- holonomy
P1_PRE = ("x = U_true^{-1}(u) with rho(x) = 1 + a sin(2 pi x / ell) (transitions.make_trend_maps), u = central n_keep of the truth-unfolded GUE re-zeroed; "
          "p1_apply(x, order, deg, n_W): 'unfold_then_window' = polyfit(x, 1..n_full, deg) on the full set then central n_W ranks; "
          "'window_then_unfold' = central n_W ranks then polyfit(x_w, 1..n_W, deg). Both outputs are on the count scale (unit mean spacing).")
P1_GEN_EV = ["holonomy/transitions.py:35-42", "holonomy/transitions.py:45-65", "holonomy/transitions.py:68-95", "holonomy/transitions.py:98-99", "bridge/observer_b.py:234-251"]


def both(claim, call_path, inp, src, pre, n, nv, nr, nvo, nev, win, wms, rig, rigev, onv, ev, notes, sk="generator"):
    for e in (S2D, S2AT):
        cp = call_path if e == S2AT else call_path + " -> bridge/observer_b.sigma2_direct_1d"
        row(claim, e, cp, inp, src, sk, pre, n, nv, nr, nvo, nev, win, wms, rig, rigev, onv, ev, notes)


T3_SRC = "generator holonomy/transitions.py:gen_trended_set(seed=90000+s, N=2048, n_keep=1200, a=0.25, ell=600/dial), s 0..23, dial in {1.5, 3.0}; GUE = gen_gue_unfolded(2048, seed) (complex GUE, semicircle CDF * N)"
T3_WIN = "L = L_fracs * n_W = [10, 20, 40] (count-scale units); slide step max(0.1 L, 1); ddof=1"
T3_EV = ["holonomy/run_p1_absorption_test.py:104-119", "holonomy/prereg_sealed.json:18-41"] + P1_GEN_EV
both("HOLONOMY_ADD7_ATTRIBUTION_REFUTED",
     "holonomy/run_p1_absorption_test.py (module level, T3 block) -> transitions.p1_apply -> transitions.sigma2_at(A or B, Ls)",
     "trended GUE (a=0.25), deg-5 poly-unfolded, central 600 ranks; OOS dials 1.5, 3.0", T3_SRC,
     P1_PRE + " deg = 5, n_full = 1200, n_W = 600.", 600, None, None, "same n for both orders, both dials, all 24 seeds",
     ["holonomy/prereg_sealed.json:22", "holonomy/transitions.py:77-79", "holonomy/run_p1_absorption_test.py:114-115"],
     T3_WIN, [10.0, 20.0, 40.0], "RMT", ["holonomy/transitions.py:35-42"], "yes", T3_EV,
     "T3 out-of-sample block of the ADD-7 test (trend-only vs trend+absorption z).")
both("HOLONOMY_ADD7_ATTRIBUTION_REFUTED",
     "holonomy/run_p1.py:main -> synth_leg(5, seeds 0..23) -> transitions.p1_apply -> transitions.sigma2_at(A or B, Ls); banked in holonomy/p1_measured.json, read by run_p1_absorption_test.py T1/T2",
     "trended GUE (a=0.25), deg-5 poly-unfolded, central 600 ranks; sealed dials 0.25..4",
     "generator holonomy/transitions.py:gen_trended_set(seed=s, N=2048, n_keep=1200, a=0.25, ell=600/dial), s 0..23, dial in {0.25, 0.5, 1.0, 2.0, 4.0}",
     P1_PRE + " deg = 5, n_full = 1200, n_W = 600.", 600, None, None, "same n for both orders, all dials and seeds",
     ["holonomy/prereg_sealed.json:21-22", "holonomy/run_p1.py:54-57"],
     T3_WIN, [10.0, 20.0, 40.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/run_p1.py:46-67", "holonomy/run_p1_absorption_test.py:37", "holonomy/run_p1_absorption_test.py:52-59", "holonomy/run_p1_absorption_test.py:84-91"] + P1_GEN_EV,
     "T1 (in-sample rescore) and T2 (dial-flatness chi^2) read the measured cells from p1_measured.json, produced by run_p1.synth_leg through this site.")

both("HOLONOMY_P1_LAW_OOS_CONFIRMED",
     "holonomy/run_p1_absorption_test.py (module level, T3 block) -> transitions.p1_apply -> transitions.sigma2_at(A or B, Ls)",
     "trended GUE (a=0.25), deg-5 poly-unfolded, central 600 ranks; OOS dials 1.5, 3.0", T3_SRC,
     P1_PRE + " deg = 5, n_full = 1200, n_W = 600.", 600, None, None, "same n for both orders, both dials, all 24 seeds",
     ["holonomy/prereg_sealed.json:22", "holonomy/run_p1_absorption_test.py:114-115"],
     T3_WIN, [10.0, 20.0, 40.0], "RMT", ["holonomy/transitions.py:35-42"], "yes", T3_EV,
     "6 cells = 2 dials x 3 L; z of measured Delta vs the sealed trend-only prediction.")

DEG_PRE = ("spectra[s] = central 1200 of gen_gue_unfolded(2048, s), re-zeroed; x = x_of_u(spectra[s]) with a = 0.25, ell = 600/dial; then p1_apply both orders with n_W = 600 (count-scale output)")
both("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR",
     "holonomy/p1_degree_diagnostic.py:main -> transitions.p1_apply(x, order, deg, 600) -> transitions.sigma2_at(., [10.0])",
     "trended GUE (a=0.25, dial 2.0), poly-unfolded at deg 5..15, central 600 ranks",
     "generator holonomy/transitions.py:gen_gue_unfolded(2048, s), s 0..23, warped by make_trend_maps(0.25, ell=300)",
     DEG_PRE + "; deg in {5, 7, 9, 11, 13, 15}, dial 2.0", 600, None, None, "same n for every deg and seed",
     ["holonomy/p1_degree_diagnostic.py:53-56", "holonomy/p1_degree_diagnostic.py:94-95"],
     "single L = N_W/60 = 10 (count-scale units); step 1; ddof=1", [10.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/p1_degree_diagnostic.py:53-56", "holonomy/p1_degree_diagnostic.py:75-100"] + P1_GEN_EV,
     "Verdict string UNDER_ORDERED_ESTIMATOR comes from this run (residual vs continuum prediction per deg).")
both("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR",
     "holonomy/ridge_stageA.py:main -> measure(deg, spectra, rng) -> transitions.p1_apply -> transitions.sigma2_at(., [10.0])",
     "trended GUE (a=0.25), poly-unfolded at deg 5/9/13, central 600 ranks, 11 dials",
     "generator holonomy/transitions.py:gen_gue_unfolded(2048, s), s 0..199, warped by make_trend_maps(0.25, ell=600/dial), dial in {1,1.5,2,2.5,3,4,5,6,8,10,12}",
     DEG_PRE + "; deg in {5, 9, 13}", 600, None, None, "same n for every deg, dial and seed",
     ["holonomy/ridge_stageA.py:44-48", "holonomy/ridge_stageA.py:80-81"],
     "single L = 10 (count-scale units); step 1; ddof=1", [10.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/ridge_stageA.py:44-48", "holonomy/ridge_stageA.py:71-90", "holonomy/ridge_stageA.py:97-102"] + P1_GEN_EV,
     "Seals the ridge(deg) predictions for held-out deg 7 and 11.")
both("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR",
     "holonomy/ridge_stageB.py:main -> ridge_stageA.measure(deg in {7, 11}, spectra, rng) -> transitions.p1_apply -> transitions.sigma2_at(., [10.0])",
     "trended GUE (a=0.25), poly-unfolded at held-out deg 7/11, central 600 ranks, 11 dials",
     "generator holonomy/transitions.py:gen_gue_unfolded(2048, s), s 0..199 (SEEDS imported from ridge_stageA), dials as stage A",
     DEG_PRE + "; deg in {7, 11}", 600, None, None, "same n for every deg, dial and seed",
     ["holonomy/ridge_stageB.py:29-30", "holonomy/ridge_stageB.py:45-55", "holonomy/ridge_stageA.py:44-48"],
     "single L = 10 (count-scale units); step 1; ddof=1", [10.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/ridge_stageB.py:29-55"] + P1_GEN_EV,
     "Held-out degree test (two sealed predictions hit).")
both("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR",
     "holonomy/p1_straddle_law.py:main -> transitions.p1_apply -> transitions.sigma2_at(., [10.0]); banked in holonomy/p1_straddle_law.json (a declared data dep of the claim)",
     "trended GUE (a=0.25), poly-unfolded at deg 5/9/13, central 600 ranks, 10 dials",
     "generator holonomy/transitions.py:gen_gue_unfolded(2048, s), s 0..23, dial in {0.5,1,2,3,4,6,8,10,12,16}",
     DEG_PRE + "; deg in {5, 9, 13}", 600, None, None, "same n for every deg, dial and seed",
     ["holonomy/p1_straddle_law.py:48-55", "holonomy/p1_straddle_law.py:92-93"],
     "single L = 10 (count-scale units); step 1; ddof=1", [10.0], "RMT", ["holonomy/transitions.py:35-42"], "unclear",
     ["holonomy/p1_straddle_law.py:48-55", "holonomy/p1_straddle_law.py:75-93"] + P1_GEN_EV,
     "Failure surface 3 deg x 10 dials; context for the closure, not the verdict computation itself.")

both("HOLONOMY_CENSUS_KAG",
     "holonomy/kag_holonomy.py:main -> null_1d() -> stat(y) -> transitions.p1_apply(y, 'unfold_then_window', 5, 600) -> transitions.sigma2_at(., [20.0])",
     "trended GUE seed 0 (x+1), under two exactly-commuting map pairs (dilations 0.7/1.3, powers 1.1/0.9) and identity, then deg-5 unfold on full set + central 600 ranks",
     "generator holonomy/transitions.py:gen_trended_set(seed=0, N=2048, n_keep=1200, a=0.25, ell=600.0)",
     "x = st['x'] + 1; map pairs applied in both orders; then p1_apply unfold_then_window (polyfit of ranks 1..1200, deg 5, central 600 ranks; count-scale output)",
     600, None, None, "same n for every map variant", ["holonomy/kag_holonomy.py:44-48"],
     "single L = 20 (count-scale units); step 2; ddof=1", [20.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/kag_holonomy.py:43-56", "holonomy/kag_holonomy.py:238-249"] + P1_GEN_EV,
     "Feeds the KAG worst relative Delta over commutation nulls (1.5e-16 vs FP_TOL 1e-12). Census coverage (53/53) is from ownership_map.py, which does not call the site.")
both("HOLONOMY_CENSUS_KAG",
     "holonomy/kag_holonomy.py:main -> red_p1() -> transitions.sigma2_at(cut(sq(x)) or sq(cut(x)), [20.0])",
     "trended GUE raw positions (NOT unfolded), nonlinear rescale y^2/span and absolute cut at span/2, both orders",
     "generator holonomy/transitions.py:gen_trended_set(seed=100+s, N=2048, n_keep=1200, a=0.25, ell=600.0), s 0..5",
     "x = sort(st['x']); span = x[-1]; sq(y) = y*y/span; cut(y) = y[y < span/2]; orders cut(sq(x)) and sq(cut(x)); no unfolding (density deliberately non-uniform)",
     None, None, [600, 892], "per order: sq(cut(x)) keeps x < span/2 (about 600 points); cut(sq(x)) keeps x < span/sqrt(2) (about 892 points); +-1-2 per seed",
     ["holonomy/kag_holonomy.py:99-110"],
     "single L = 20 in raw squared coordinates; step 2; ddof=1. Mean spacing about 0.5 (sq(cut)) and about 0.67 (cut(sq)), so roughly 40 and 30 mean spacings, with strongly varying local density",
     None, "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/kag_holonomy.py:90-116", "holonomy/kag_holonomy.py:252"] + P1_GEN_EV,
     "n not recorded; values derived from the code geometry (ell=600: U_true(span/2) ~ 600, U_true(span/sqrt 2) ~ 892 for span ~ 1199), so n = null and n_range is approximate. The replacement red construction; the inert first construction (rank window vs renormalise) is described in the docstring and not run.")

both("HOLONOMY_P1_UNFOLD_WINDOW",
     "holonomy/run_p1.py:main -> synth_leg(deg, seeds) -> transitions.p1_apply -> transitions.sigma2_at(A or B, Ls)",
     "trended GUE (a=0.25), poly-unfolded (deg 5; envelope deg 4, 6), central 600 ranks, sealed dials",
     "generator holonomy/transitions.py:gen_trended_set(seed=s, N=2048, n_keep=1200, a=0.25, ell=600/dial), dial in {0.25,0.5,1,2,4}; deg 5 with s 0..23, bandwidth envelope deg 4 and 6 with s 0..7",
     P1_PRE + " n_full = 1200, n_W = 600.", 600, None, None, "same n for both orders, every dial, deg and seed",
     ["holonomy/prereg_sealed.json:20-22", "holonomy/prereg_sealed.json:35-41", "holonomy/run_p1.py:54-57"],
     T3_WIN, [10.0, 20.0, 40.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/run_p1.py:46-67", "holonomy/run_p1.py:141-146"] + P1_GEN_EV,
     "Delta Sigma^2 per cell vs the sealed continuum prediction (14/15 within z_fam).")
both("HOLONOMY_P1_UNFOLD_WINDOW",
     "holonomy/run_p1.py:main -> synth_leg -> transitions.sigma2_at(T, Ls) with T = st['u_true'][central 600 ranks]",
     "truth-unfolded GUE window (no warp, no fit), central 600 of the 1200 kept",
     "generator holonomy/transitions.py:gen_trended_set(seed=s, N=2048, n_keep=1200, a=0.25, ell=600/dial)['u_true'] (= central 1200 of gen_gue_unfolded(2048, s), re-zeroed); same seeds/dials as the A/B row",
     "T = u_true[central_ranks(1200, 600)]; no further transform (unit mean spacing)", 600, None, None, "same n for every dial and seed",
     ["holonomy/run_p1.py:58"],
     T3_WIN, [10.0, 20.0, 40.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/run_p1.py:58-64", "holonomy/transitions.py:57-65"],
     "Truth reference for the correctness ruling (bias 0.09 vs 4.85 at dial 1.0, L 20).")
both("HOLONOMY_P1_UNFOLD_WINDOW",
     "holonomy/run_p1.py:main -> zeta_leg() -> transitions.sigma2_at(order_A(zeros) / order_B(zeros) / poly-unfold envelope variants, Ls)",
     "first 2000 zeta zeros, central 1000 ranks, RvM-unfolded + renormalised (both orders) and poly-unfolded deg 4/5/6 + renormalised",
     "data zeros_2000.npy (live tree; 16,128 bytes = 128-byte .npy header + 2000 float64)",
     "order A: u = renorm(rvm(z)) on all 2000 then central 1000 ranks; order B: central 1000 ranks then renorm(rvm(zw)); rvm(z) = (z/2pi) log(max(z/(2pi e), 1)) + 7/8; renorm divides by the mean spacing; envelope: unfold_poly(z, deg) for deg in {4,5,6} then renorm, both orders",
     1000, None, None, "same n for both orders and every envelope deg", ["holonomy/run_p1.py:90", "holonomy/run_p1.py:100-106", "holonomy/transitions.py:77-79"],
     "L = L_fracs * 1000 = [16.667, 33.333, 66.667] (unit-mean after renorm); step max(0.1 L, 1); ddof=1",
     [16.667, 33.333, 66.667], "ZETA", ["holonomy/run_p1.py:89"], "unclear",
     ["holonomy/run_p1.py:88-135", "holonomy/prereg_sealed.json:45-50"],
     "The zeta Sigma^2 Delta and its envelope feed envelope_ok; the claim's zeta statement is the compute_nns KS under both orders (Delta KS ~5e-14), which does not use this site.", sk="data")

both("INVARIANCE_DUAL_GRID_GUARD",
     "holonomy/invariance_demo.py:main -> measure_row(deg, spectra) -> transitions.p1_apply -> transitions.sigma2_at(., [10.0])",
     "trended GUE (a=0.25), poly-unfolded at deg 9 and 13, central 600 ranks, 11 dials (GRID_A subset of GRID_B)",
     "generator holonomy/transitions.py:gen_gue_unfolded(2048, s), s 0..199, central 1200 re-zeroed, warped by make_trend_maps(0.25, ell=600/dial), dial in {1,1.5,2,2.5,3,4,5,6,8,10,12}",
     DEG_PRE + "; deg in {9, 13}", 600, None, None, "same n for every deg, dial and seed",
     ["holonomy/invariance_demo.py:35-36", "holonomy/invariance_demo.py:79-80"],
     "single L = 10 (count-scale units); step 1; ddof=1", [10.0], "RMT", ["holonomy/transitions.py:35-42"], "yes",
     ["holonomy/invariance_demo.py:35-47", "holonomy/invariance_demo.py:71-90"] + P1_GEN_EV,
     "One measurement pass reused by the RAW and CONDITIONED prediction arms of dual_grid_statistic.")

# ---------------------------------------------------------------- R3
row("R3_ARTIFACT_BASELINES", UNV,
    "none: overnight_2026_08_23/*.py never call universality.number_variance",
    "not run on the claim's path",
    "none (the cited site universality.py:129 is in compute_nns; it receives np.cumsum of the sealed spacing vectors of overnight_2026_08_23/inputs.json)",
    "none", "n/a", None, None, None, None, [], "n/a", None, "UNCLEAR", [], "no",
    ["universality.py:103-130", "universality.py:134", "overnight_2026_08_23/capture_def_baselines.py:61-75"],
    "The CITED link 'script universality.py:129' points at `best = min([('poisson', ks_p), ...])` inside compute_nns; number_variance starts at universality.py:134. grep over overnight_2026_08_23/ finds no number_variance call, so the T22 entry is a mis-binding of line 129.")

# ---------------------------------------------------------------- phase32b per-cell p7
P7_SRC = ("data: Allen Brain Observatory Visual Coding Neuropixels NWB, /home/combust/fmexplorer/allen_cache/session_{sid}/session_{sid}.nwb via phase24/loader.py:load_session, "
          "sessions 732592105, 791319847, 760693773, 762602078, 797828357, 755434585; H1 and ARS-pass units (465 cells)")
P7_PRE = ("per unit: spikes inside each natural_movie_one chunk (chunks_for(rec, 'natural_movie_one'), chunk duration rounded up to 5 ms bins) shifted onto a concatenated time axis "
          "(total 600.5 s per session); site restricts to [0, total_dur) and splits into 5 equal windows (~120.1 s); per window with >= 30 events: padic_amplitude_v4(win, q_max=200) z(p=7) vs 3 uniform surrogates (seeds 98765..98767) generated inside the site")


def p7_row(claim, onv, notes):
    row(claim, P7,
        "phase32b/per_cell_decomposition.py:main -> per_cell_per_window_p7(sp_cat, 0.0, total_dur) (once per cell)",
        "Allen V1 single-unit spike trains, natural_movie_one (concatenated chunks)", P7_SRC, "data", P7_PRE,
        None, None, [46, 37666], "per cell (465 calls); per-window counts 1..8363, windows with < 30 events skipped",
        ["data/phase32b_results/per_cell_decomposition_merged.parquet column p7_total_events (min 46, max 37666, 465 rows; live tree)",
         "data/phase32b_results/per_cell_decomposition_merged.parquet columns n_w0..n_w4 (min 1, max 8363)",
         "phase32b/PHASE32B_PER_CELL_FINDINGS.md:279-280"],
        "5 equal-duration windows of total_dur/5 (600.5 s / 5 ~ 120.1 s); inside each window padic_v4 with q_max = 200",
        None, "UNCLEAR",
        ["cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:362-364", "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:429-433"],
        onv,
        ["phase32b/per_cell_decomposition.py:94-109", "phase32b/per_cell_decomposition.py:133-195",
         "phase32b/per_cell_decomposition.py:325-353", "phase32b/PHASE32B_PER_CELL_FINDINGS.md:20-35",
         "data/phase32b_results/per_cell_decomposition_verdict.json per_session (nmo_total_dur 600.51-600.54)"],
        "Window length in mean spacings is per cell (each window spans n_w mean spacings), so not a single number. "
        "PHASE32B_PER_CELL_FINDINGS.md:279 says per-cell totals 'ranged ~700-10000'; the banked merged parquet shows 46..37666, so the prose range is wrong. "
        "Rigidity UNCLEAR: no citation measures these natural_movie_one trains; the record measured Allen V1 DRIFTING-GRATINGS units SUPER_POISSON (93/100, INSTRUMENT_CONFOUND_FINDINGS.md:362-364) on a different cohort and condition. "
        "natural_movie_one is a repeated 30 s movie, concatenated, so a stimulus-repeat period exists. " + notes)


p7_row("CROSS_ENGINE_BOTH_ORTHOGONAL", "yes",
       "Entry CITED at per_cell_decomposition.py:173 (the surrogate loop inside the site). The per-cell p7_mean_z regressed on FA loadings gives the ORTHOGONAL call; claim WITHDRAWN-PENDING-RERUN.")

# ---------------------------------------------------------------- fano rows
FANO_PRE_COMMON = ("ars_classify.classify: unfold_unit_mean (spacings > 0, stride-decimated to <= ~1500 if longer, divided by their mean, cumsum) -> "
                   "arithmetic_toolkit.joint_q_profile(q_max=30): for each q, for each coprime a, passage = sort(t*a/q - 1)[> 0], spacings normalised to unit mean, pooled over a; "
                   "if pooled size >= 50: t_synth = cumsum(pooled_sp) -> fano_curve(t_synth)")
FANO_WIN = ("non-overlapping windows; T = geomspace(2*mean_sp, 0.5*duration, 30) plus F_at_1, F_at_5, F_at_20 (T in mean spacings); t_synth has unit mean spacing, so T runs from 2 to half the pooled count in mean spacings")

row("V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS", FANO,
    "phase24/run_per_session_h1.py:process_session -> phase24/run_h1.py:_classify_one -> phase22a/ars_classify.py:classify(sp, q_max=30) -> arithmetic_toolkit.joint_q_profile -> fano_curve(t_synth) (once per q band with >= 50 pooled spacings); rep_med / ks_gue_med banked in data/phase24_results/per_session_h1_ars.parquet and read by phase32b/per_cell_decomposition.py:main",
    "Allen V1 single-unit spike trains, drifting gratings pooled (presentations concatenated), q-band pooled passage spacings",
    "data: Allen Visual Coding Neuropixels NWB via phase24/loader.py:load_session; rec.concatenated_spikes_drifting(uid) for units with >= 400 spikes (H1_MIN_SPIKES)",
    "data", FANO_PRE_COMMON,
    None, None, None, "per unit and per q band (q = 1..30)",
    ["phase22a/ars_classify.py:37-48", "arithmetic_toolkit.py:760-791"],
    FANO_WIN, [1.0, 5.0, 20.0], "UNCLEAR",
    ["cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:362-364", "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:382-386"],
    "no",
    ["phase24/run_per_session_h1.py:51-60", "phase24/run_h1.py:49", "phase24/run_h1.py:57-65", "phase22a/ars_classify.py:78-124", "arithmetic_toolkit.py:458-516", "arithmetic_toolkit.py:786-819", "phase32b/per_cell_decomposition.py:303-305"],
    "n = null: the pooled spacing count per q is not recorded. Structurally it is about phi(q) x (n_used - 1) minus events with t < q/a, with n_used <= ~1501 after the decimation cap, so it ranges from about n_used to about 28 x n_used across q. "
    "Note that t_synth concatenates phi(q) near-copies of the SAME unit-mean spacing sequence (t*a/q is a rescaling), so it repeats with period ~n_used. "
    "fano_curve feeds only F_T1_q / F_T5_q; joint_quadrant_diagnostic and rep_med / ks_gue_med use rep_int_q (pair_correlation_full) and ks_gue_q, so the site is not on the verdict path. "
    "Rigidity UNCLEAR: the record measured Allen V1 drifting-gratings units SUPER_POISSON 93/100 (INSTRUMENT_CONFOUND_FINDINGS.md:362-364), but on a different cohort, and it flags that the presentation-concatenated train conflates clustering with stimulus drive (:382-386); the 2 s presentation concatenation is a candidate lattice.")
p7_row("V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS", "yes",
       "Per-window p=7 is one of the three axes; its per-cell R^2 on FA loadings gives ORTHOGONAL.")

PH28_SRC = ("data: Allen Visual Coding Neuropixels NWB via phase24/loader.py:load_session; units and probe positions from data/phase28_results/spatial_positions/session_{sid}.parquet")
PH28_PRE = ("natural_movie_one blocks binned at 5 ms per unit; cluster = anchor + units at distance in a spatial bin (fine-local 0-100, local 100-300, mid 300-800, distant 800-5000 um), >= 4 members; "
            "events = centres of 5 ms bins where >= 5 members fire ((bin_idx + 0.5) * 0.005 s); classify(events, q_max=30) if >= 30 events; then " + FANO_PRE_COMMON.split(" -> ", 1)[1])
row("V1_SIDE_CLOSURE_STATUS", FANO,
    "phase28/analysis1_spatial_scale_neuropixels.py:main -> classify_session -> cluster_events -> phase22a/ars_classify.py:classify(events, q_max=30) -> arithmetic_toolkit.joint_q_profile -> fano_curve(t_synth)",
    "Allen V1 spatial-cluster co-activation events (natural_movie_one), q-band pooled passage spacings",
    PH28_SRC, "data", PH28_PRE,
    None, None, None, "per (session, spatial bin, anchor) cluster and per q band",
    ["phase28/analysis1_spatial_scale_neuropixels.py:111-118", "phase28/analysis1_spatial_scale_neuropixels.py:175-190", "arithmetic_toolkit.py:788-791"],
    FANO_WIN, [1.0, 5.0, 20.0], "UNCLEAR", ["phase28/analysis1_spatial_scale_neuropixels.py:118"], "no",
    ["phase28/analysis1_spatial_scale_neuropixels.py:58-75", "phase28/analysis1_spatial_scale_neuropixels.py:137-230", "arithmetic_toolkit.py:458-516"],
    "n = null: pooled spacing counts per q per cluster are not recorded (>= 50 to reach the site; cluster events >= 30, decimated to <= ~1500 spacings). "
    "Rigidity UNCLEAR: the events are bin centres on an exact 5 ms grid, so the input is lattice-supported (a candidate lock), and no record measures these cluster trains. "
    "fano_curve is not used by the quadrant / rep_med / ks_gue_med readout, so not on the verdict path; the claim itself is a roll-up with no new statistic.")
row("V1_SIDE_CLOSURE_STATUS", FANO,
    "phase28/analysis1_spatial_scale_neuropixels.py:main -> classify_session -> rate_matched_surrogate(mat, members, 5, seed) -> classify(sur_events, return_full=False, q_max=30) -> joint_q_profile -> fano_curve(t_synth)",
    "rate-matched surrogate co-activation events (per-unit Poisson counts per 5 ms bin, >= 5 co-active), q-band pooled passage spacings",
    "generator phase28/analysis1_spatial_scale_neuropixels.py:rate_matched_surrogate(mat, members, k_thresh=5, seed), seed in {0, 1, 2}, per-unit rate = mean count per 5 ms bin of the real cluster members",
    "generator",
    "surrogate events = centres of 5 ms bins with >= 5 members having Poisson count > 0; classify if >= 30 events; then " + FANO_PRE_COMMON.split(" -> ", 1)[1],
    None, None, None, "per cluster, per seed and per q band",
    ["phase28/analysis1_spatial_scale_neuropixels.py:121-134", "phase28/analysis1_spatial_scale_neuropixels.py:202-217"],
    FANO_WIN, [1.0, 5.0, 20.0], "UNCLEAR", ["phase28/analysis1_spatial_scale_neuropixels.py:134"], "no",
    ["phase28/analysis1_spatial_scale_neuropixels.py:121-134", "phase28/analysis1_spatial_scale_neuropixels.py:200-229"],
    "A Poisson-per-bin surrogate, but its events sit on the same exact 5 ms grid (bin centres), so it has a lattice to lock to and does not qualify as NONRIGID under the rule; UNCLEAR. n = null (not recorded).")
p7_row("V1_SIDE_CLOSURE_STATUS", "yes",
       "Roll-up claim: it restates BOTH_ORTHOGONAL, which rests on this site's per-cell p=7 z.")

# ---------------------------------------------------------------- derivflow
DF_NV = {1024: [192, 196, 199, 200, 202, 203, 204, 205], 2048: [397, 400, 404, 405, 407, 408, 409, 410],
         4096: [807, 810, 813, 815, 816, 817, 818, 819]}
DF_PRE = ("one_flow: k repeated diff_step (roots of the derivative polynomial), k = 1..64; at each k in K_DENSE = 1..16, 24, 32, 48, 64: m = n - k, "
          "u = reference_cdf(F_empirical(seed), r, k/n, m)[0] * m (free-convolution reference CDF unfold, unit mean), site gets u[bulk_idx(m)] = central ceil(0.2 m) roots")
DF_WIN = "single L = 8 (unfolded units); window starts arange(u0, u_end - 8, 0.5); np.var ddof=0"
DF_EV = ["derivflow/track0_harness.py:32", "derivflow/track0_harness.py:104-107", "derivflow/track0_harness.py:114-120", "derivflow/science_rate_question.py:32-58"]


def df_rows(claim, which, extra_note=""):
    for sc in ("gue", "iid"):
        if sc == "gue":
            gen = "science_rate_question.py:gue_seed(n, default_rng(children[48 + NI*16 + i])) (DE beta=2 tridiagonal, /sqrt(n))"
            rig, rigev = "RMT", ["derivflow/science_rate_question.py:32-37"]
            rnote = ""
        else:
            gen = "np.sort(default_rng(children[0 + NI*16 + i]).uniform(-1, 1, n))"
            rig, rigev = "UNCLEAR", []
            rnote = ("Rigidity UNCLEAR: the seed is iid uniform (Poisson-like), but the site receives roots after k >= 1 differentiation steps (interlacing, repulsion builds with k); no record measures this as super-Poissonian. ")
        for tag in which:
            if tag == "3c":
                cp = (f"derivflow/stage3c_window_surface_alln.py (module level) -> _one(('{sc}', i, n, child, K_DENSE)) -> science_rate_question.one_flow -> track0_harness.sigma2(u[bulk_idx(m)], 8)")
                inp = f"{sc.upper()}-seeded derivative-flow roots, n in {{1024, 2048}} (recovered flows)"
                src = f"generator {gen}, children = SeedSequence(20260811).spawn(96), NI = 0 (n=1024) or 1 (n=2048), i = 0..15"
                nv = DF_NV[1024] + DF_NV[2048]
                vary = "per n (1024, 2048) and per k in K_DENSE (bulk size ceil(0.2 (n - k))); same for all 16 replicates"
                ev = ["derivflow/stage3c_window_surface_alln.py:92-93", "derivflow/stage3c_window_surface_alln.py:159-164", "derivflow/stage3c_window_surface_alln.py:171-187"]
                note = ("Same flows (same SeedSequence children) were first generated by derivflow/science_dense.py:34-44 (science_dense_grid.json); stage3c re-runs them for per-replicate curves. ")
            else:
                cp = (f"derivflow/stage3_commensurable_window.py:recover -> _one(('{sc}', i, child)) -> science_rate_question.one_flow(seed, 4096, K_DENSE) -> track0_harness.sigma2(u[bulk_idx(m)], 8); "
                      "curves banked in stage3_commensurable_window.json (also recovered identically by zbeta_correlated_error.py:recover and science_dense.py)")
                inp = f"{sc.upper()}-seeded derivative-flow roots, n = 4096"
                src = f"generator {gen}, children = SeedSequence(20260811).spawn(96), NI = 2 (n=4096), i = 0..15"
                nv = DF_NV[4096]
                vary = "per k in K_DENSE (bulk size ceil(0.2 (4096 - k))); same for all 16 replicates"
                ev = ["derivflow/stage3_commensurable_window.py:96-99", "derivflow/stage3_commensurable_window.py:137-151",
                      "derivflow/zbeta_correlated_error.py:119-125", "derivflow/zbeta_correlated_error.py:157-177", "derivflow/science_dense.py:18", "derivflow/science_dense.py:34-44"]
                note = ("The n=4096 per-replicate curves the claim refits come from these flows (stage3c_window_surface_alln.py:174, stage3e_identifiability.py:158). ")
            row(claim, DF, cp, inp, src, "generator", DF_PRE, None, nv, None, vary,
                ["derivflow/track0_harness.py:104-107", "derivflow/stage3_commensurable_window.py:99"] + ev[:1],
                DF_WIN, [8.0], rig, rigev, "no", DF_EV + ev,
                note + rnote + "sigma2_8 is computed at every k but one_flow's callers here keep only one_minus_rtilde; the verdict rests on F3 fits of the 1 - <r~> ladder, so the site is not on the verdict path. " + extra_note)


row("DERIVFLOW_TAU_UNSAFE_USE_KSTAR", DF,
    "none: gue_isoconfig_adapted.py, gue_isoconfig_kstar_amendment.py and tau_vs_kstar_census.py import KSTAR_LEVEL / fit_ladder / gue_seed from science_rate_question and diff_step / bulk_idx from track0_harness, but never call sigma2 or one_flow",
    "not run on the claim's path", "none", "none", "n/a", None, None, None, None, [], "n/a", None, "UNCLEAR", [], "no",
    ["derivflow/gue_isoconfig_adapted.py:132-136", "derivflow/gue_isoconfig_kstar_amendment.py:67", "derivflow/tau_vs_kstar_census.py:80", "derivflow/track0_harness.py:114-120"],
    "The entry's only ref is the threshold science_rate_question.py:KSTAR_LEVEL (module import). grep: sigma2 is called only in science_rate_question.one_flow, track0_ensemble, track0_harness, track0_jitter_floor and track0_iid_scaling; none is run by this claim's scripts, which read banked per-bin fits (gue_isoconfig_adapted.json, step2b_isoconfig*.json).")

df_rows("FM_SIGNIFICANCE_IS_WINDOW_DIAGNOSTIC", ["3c", "4096"])
df_rows("KSTAR_CONSTRAINED_EIGENVECTOR_SEPARATION", ["4096"],
        "stage3e_identifiability.py does not run flows; it refits the banked n=4096 curves.")
df_rows("RATE_SEED_DEPENDENT_SURVIVES_KSTAR", ["3c", "4096"])
df_rows("TAU_OVERPARAM_F3_WRONG_IID", ["4096"],
        "stage3e_identifiability.py does not run flows; it refits the banked n=4096 curves.")
df_rows("ZBETA_WINDOW_DIAGNOSTIC_NOT_RESULT", ["3c", "4096"])

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

from collections import Counter
print(len(rows))
print(Counter(r["rigidity"].split(":")[0] for r in rows))
print(Counter(r["claim"] for r in rows))
for r in rows:
    if r["n"] is None or r["rigidity"] == "UNCLEAR":
        print(r["claim"], r["entry"], r["input"][:60], "| n:", r["n"], "| rig:", r["rigidity"][:12])

"""Build census rows for RESULTS.md (TL;DR + s8) and README.md listed sections.
Every quoted string is asserted to occur verbatim in the joined source lines."""
import json, sys

PIN = "/home/combust/fmexplorer/ARS_legacy_main/"
OUT = "/home/combust/fmexplorer/ARSv2/ledger/census/"
DOCS = {}
for name in ("RESULTS.md", "README.md"):
    with open(PIN + name, encoding="utf-8") as f:
        DOCS[name] = f.read().split("\n")


def norm(l):
    l = " ".join(l.split())
    if l.startswith("> "):
        l = l[2:]
    return l


def joined(doc, a, b):
    lines = [norm(DOCS[doc][i - 1]) for i in range(a, b + 1)]
    if lines and lines[0].startswith("- "):
        lines[0] = lines[0][2:]
    return " ".join(l for l in lines if l)


def find_line(doc, a, b, s):
    """Line (within a..b) on which substring s starts."""
    txt = joined(doc, a, b)
    pos = txt.index(s)
    acc = 0
    for i in range(a, b + 1):
        l = norm(DOCS[doc][i - 1])
        if i == a and l.startswith("- "):
            l = l[2:]
        if not l:
            continue
        if pos < acc + len(l) + 1:
            return i
        acc += len(l) + 1
    return b


def Q(doc, a, b, s):
    txt = joined(doc, a, b)
    if s not in txt:
        sys.exit(f"NOT VERBATIM in {doc}:{a}-{b}: {s!r}")
    return f'"{s}" ({doc}:{find_line(doc, a, b, s)})'


rows = {"RESULTS.md": [], "README.md": []}
ERR = []


def unit(doc, cid, a, b, kind, legacy, substrate, stat, cites, notes="",
         segs=None, standing=True, sreason=None, downgrade=None):
    txt = joined(doc, a, b)
    if segs:
        for s in segs:
            if s not in txt:
                sys.exit(f"SEG NOT VERBATIM {cid}: {s!r}")
        text = " … ".join(segs)
    else:
        text = txt
    if len(text) > 500:
        ERR.append(f"{cid} text too long ({len(text)})")
    for c in cites:
        if c not in txt:
            sys.exit(f"CITE not in unit text {cid}: {c!r}")
    rows[doc].append(dict(cid=cid, text=text, source=f"{doc}:{a}",
                          legacy_status=legacy, kind=kind, standing=standing,
                          standing_reason=sreason, downgrade=downgrade,
                          substrate=substrate, statistic_stated=stat,
                          cites=cites, notes=notes))


R = "RESULTS.md"
M = "README.md"

# ---------------- RESULTS.md TL;DR (14-43) ----------------
unit(R, "TLDR_TOOLKIT_VALIDATED", 16, 19, "instrument", "unlabelled",
     "Riemann ζ, LMFDB elliptic curve L-functions, Dirichlet L-functions, GUE/GOE eigenvalue ensembles, USGS earthquakes",
     None, [],
     "TL;DR summary sentence; the per-claim accounting is §8 (RESULTS.md:25-26).")
unit(R, "TLDR_LLM_NO_MODEL_MEASUREMENT", 20, 23, "negative", "unlabelled",
     "LLM internal state", None, [],
     "The three retracted provisional findings it mentions are listed under §8 'Claims not made' (RESULTS.md:10763), which by rule yields no rows.")
unit(R, "TLDR_PLANAT_IMPLEMENTATION", 25, 28, "method", "unlabelled", None, None, ["§8"],
     "Framing statement (applied implementation, no analytical extension). Included as a TL;DR statement; flagged as possibly not a claim unit.",
     segs=["The ARS toolkit is an applied implementation of the Farey-rational PLL framework (Planat et al., 2002–2026) and does not extend that framework analytically."])
unit(R, "TLDR_RECON_MARGINAL_NOT_CLASS", 30, 36, "instrument", "Reconciliation (2026-06-05).",
     "deployed NNS / ks_gue / rep_med / quadrant outputs (all substrates)",
     None, ["`ks_gue`", "`rep_med`"],
     "Arc components named: Σ²/Δ₃ discriminator, trial-PSTH external-rate unfold, RF decoy battery, combined-quadrant marginal test.",
     segs=["**Reconciliation (2026-06-05).** A later instrument-confound + long- range arc (Σ²/Δ₃ discriminator, trial-PSTH external-rate unfold, RF decoy battery, combined-quadrant marginal test) established that the deployed NNS / `ks_gue` / `rep_med` / quadrant outputs certify the **marginal spacing distribution**, not the universality **class**."])
unit(R, "TLDR_RECON_NEURAL_DOWNGRADE", 34, 41, "bounded", "Reconciliation (2026-06-05).",
     "neural verdicts (§7.ter.30–40 and §8)", None, ["§7.ter.30–40", "§8"],
     "Points to the §8 subsection 'Reconciliation (2026-06-05): marginal-vs-class — downgrades and what remains' for per-claim accounting.",
     segs=["The neural verdicts in §7.ter.30–40 and §8 are therefore marginal-spacing classifications; their *class* and *selective-cell-special-structure* readings are downgraded."],
     downgrade=Q(R, 35, 37, "their *class* and *selective-cell-special-structure* readings are downgraded"))
unit(R, "TLDR_RECON_ZETA_CLASS_CONFIRMED", 37, 38, "finding", "confirmed at class level",
     "Riemann ζ zeros (arithmetic ζ classification)", None, [],
     "UNSURE: the TL;DR sentence itself carries no withdrawal marking; standing=false because §8's row history for the same ζ row marks the 2026-06-04 'GUE confirmed at class level' reading SUPERSEDED (2026-08-16) and replaces it with HYPER_RIGID. The TL;DR was not updated.",
     segs=["The arithmetic ζ classification is, conversely, **confirmed at class level**."],
     standing=False,
     sreason=Q(R, 10631, 10637, "(1) 2026-06-04 \"GUE confirmed at class level\" — the deployed one-sided rule returned RIGID_GUE and the prose read that as class confirmation; (2) 2026-08-16 SUPERSEDED"))

# ---------------- RESULTS.md §8 Validated outputs ----------------
IVO = '"They are reported as instrument-validation outputs." (RESULTS.md:10029-10030)'
POOLED = Q(R, 10643, 10648, "LMFDB EC / Dirichlet **pooled** spacings: the bulk-GUE *marginal* stands, but the **pooled long-range is MARGINAL_ONLY**")

unit(R, "ZETA_2000_GUE", 9966, 9967, "instrument", IVO,
     "Riemann ζ zeros (Odlyzko), first 2,000; heights ~10⁶",
     "KS_GUE_q = 0.041, rep_int_q = 0.425; KS_GUE_q = 0.012–0.015 at heights ~10⁶",
     ["§7.ter.7", "§7.ter.21"],
     "Reconciliation (RESULTS.md:10620-10642) relabels ζ long-range as HYPER_RIGID at the validity scale and states 'The **marginal** (NNS) GUE result stands untouched' (RESULTS.md:10629-10630); no downgrade of this marginal row.")
unit(R, "LMFDB_EC_BULK_GUE", 9969, 9970, "instrument", IVO,
     "LMFDB elliptic curve L-functions, 87 curves, ~10,000 zeros",
     "bulk GUE, edge separation by root number", ["§7.ter.4"],
     "Edge family signatures (root-number) stated untouched by the reconciliation (RESULTS.md:10647-10648).",
     downgrade=POOLED)
unit(R, "DIRICHLET_BULK_GUE_SPU", 9972, 9974, "instrument", IVO,
     "Dirichlet L-functions, q ≤ 149, 630 primitive non-trivial characters, 4.05M pooled spacings",
     "bulk GUE, conductor-normalised γ₁ Sp/U separation at p = 0.001", ["§7.ter.3"],
     "Edge family signatures (Sp–U γ₁) stated untouched by the reconciliation (RESULTS.md:10647-10648).",
     downgrade=POOLED)
unit(R, "PRIMES_SIGMA_HAT", 9976, 9977, "instrument", IVO,
     "Primes ≤ 10⁶ (log-density unfolding); twin primes ≤ 10⁷",
     "σ̂ = 0.048, 95% CI [0.023, 0.073]; σ̂ = 0.093, 95% CI [0.068, 0.118]",
     ["§7.ter.23 Tier 4"],
     "Reconciliation principle names primes among substrates where an order-scramble surrogate reproduces 0.87–1.00 of per-q quadrant labels (RESULTS.md:10611-10612); no downgrade is stated against this row.")
unit(R, "MERTENS_NULL_ORTHO", 9979, 9987, "negative",
     "NULL_IN_ORTHOGONAL_CHANNELS; q = 4 AMBIGUOUS_AT_BOUNDARY",
     "Mertens function sign-change positions, N ≤ 10⁷, 3866 events",
     "NNS-engine = BL Poisson (modal 30/30 q-bands, ks_gue_med = 0.904); real / squarefree-restricted-surrogate ratio = 0.76×, 0.90×, 1.59× at q = 2, 3, 4; p > 0.001 at all three q; q = 4 at p ≈ 0.03",
     ["§7.ter.47"], "Channels: NNS engine, RF indicator-mode, p-adic v4; null = squarefree-restricted surrogate.",
     segs=["Mertens function sign-change positions, N ≤ 10⁷, 3866 events: NNS-engine = BL Poisson (modal 30/30 q-bands, ks_gue_med = 0.904); RF indicator-mode and p-adic v4 orthogonal channels = featureless beyond the squarefree-filter density profile of the support set",
           "Verdict NULL_IN_ORTHOGONAL_CHANNELS — beyond the squarefree filter — with q = 4 reported AMBIGUOUS_AT_BOUNDARY at p ≈ 0.03 rather than asserted. (§7.ter.47.)"])
unit(R, "LIOUVILLE_NULL_ORTHO", 9989, 10002, "negative",
     "NULL_IN_ORTHOGONAL_CHANNELS — beyond the random-walk null — bounded as SAMPLE_SIZE_BOUNDED at q ≥ 30; cross-phase PARALLEL_SIGNAL_AT_q=2 against the wrong null + PARALLEL_NULL",
     "Liouville function sign-change positions, N ≤ 10⁹, 133 events (1 isolated + 132 in the Tanaka counterexample cluster [906,150,257, 906,488,081])",
     "q=2 spike survives p<0.001 vs rate-matched Poisson; vs ±1-random-walk null real |a_q| at q=2 is 0.56× of surrogate mean (p = 0.66); p=2 dominance modal random-walk outcome (99.0%); cross-phase Pearson r = 0.66 between RF spectra at n = 132",
     ["34a's squarefree-restricted null", "§7.ter.48"],
     "Cross-phase comparison with Mertens (matched-sample bootstrap).",
     segs=["Liouville function sign-change positions, N ≤ 10⁹, 133 events",
           "but against the ±1-random-walk null (constructed parallel to 34a's squarefree-restricted null) real |a_q| at q=2 is 0.56× of surrogate mean (p = 0.66) and p=2 dominance is the modal random-walk outcome (99.0%). Verdict NULL_IN_ORTHOGONAL_CHANNELS — beyond the random- walk null — bounded as SAMPLE_SIZE_BOUNDED at q ≥ 30.",
           "(§7.ter.48.)"])
unit(R, "LFN_ZEROS_NULL_BEYOND_RMT", 10004, 10026, "negative",
     "NULL_IN_ORTHOGONAL_CHANNELS_ BEYOND_RMT on 5 of 6 panels; AMBIGUOUS_AT_BOUNDARY at q=17 in EC root −1; cross-phase deep layer PARALLEL_NULL on 5/6, AMBIGUOUS on 1/6; surface layer MODE-DEPENDENT",
     "ζ zeros (Odlyzko first 2·10⁶, two height windows); Dirichlet L-zeros (630 primitive characters, q ≤ 149, 136k zeros, Sp/U strata); EC L-zeros (87 LMFDB curves, 168k zeros by root number)",
     "Pre-pilot adequacy 6/6 panels classify Wigner-TR; q=17 spike p < 0.001 ratio 4.10× / 5.43×",
     ["joint_q_profile", "Phase 34c", "mode-B (normalize=True)", "mode-A", "§7.ter.49"],
     "Right nulls: Dumitriu–Edelman β-tridiagonal Hermite ensembles, central-85% Tracy-Widom-edge bulk retention. q=K=N_pooled_curves called 'a systematic pooling artefact for any pool size K'. The reconciliation's pooled-spectra caveat (RESULTS.md:10643) names EC/Dirichlet pooled spacings but not this §7.ter.49 panel explicitly; not recorded as a downgrade here.",
     segs=["ζ zeros (Odlyzko first 2·10⁶, two height windows), Dirichlet L- zeros (630 primitive characters, q ≤ 149, 136k zeros stratified to real-character Sp class and complex-character U class), and EC L-zeros (87 LMFDB curves, 168k zeros stratified by root number).",
           "Verdict NULL_IN_ORTHOGONAL_CHANNELS_ BEYOND_RMT on 5 of 6 panels (ζ ×2, Dirichlet ×2, EC root +1); AMBIGUOUS_AT_BOUNDARY at q=17 in EC root −1",
           "(§7.ter.49.)"])
unit(R, "GAUSS_EISENSTEIN_RW_VARIANCE", 10033, 10062, "finding",
     "Gaussian RW_SHAPE_CONFIRMED + FINITE_X_CORRECTION_RATE_CONSISTENT_WITH_CHEN_2019_NLO; Eisenstein FIRST_MEASUREMENT_REPLICATES_GAUSSIAN_FINITE_X_BEHAVIOR",
     "Gaussian prime angles (Z[i]) and Eisenstein prime angles (Z[ω]), prime ideals of norm ≤ 10⁷ (664,361 Gaussian, 664,389 Eisenstein)",
     "σ²/(N/K) within 1σ of RW Conjecture 1.2 (β < 0.5); saturation 0.78–0.91 at X = 10⁷ (3–7σ deficit); X = 10⁸ β = 0.65 Eisenstein 1.000 ± 0.022, Gaussian 0.984 ± 0.025; 14/16 X-rate fit cells correct sign; NNS BL in 20/20 seeds, rep_med Gaussian 0.070 ± 0.016, Eisenstein 0.066 ± 0.014 (0.21σ Welch); RF CV = 0.644 (Gaussian q=3), 0.995 (Eisenstein q=8)",
     ["§7.ter.22"],
     "No § citation at the bullet's end; the apparent continuation of this bullet ('(no published Eisenstein RW exists per phase34d/lit/LIT_SUMMARY.md §6). Both substrates NULL_IN_ORTHOGONAL_CHANNELS_BEYOND_HECKE … (§7.ter.51.)') sits displaced at RESULTS.md:10090-10098 inside the Maass bullet. Contains a withdrawn earlier reading: 'The initial single-shot reading of \"Gaussian TR, Eisenstein BL\" was a §7.ter.22 threshold-crossing artifact' (RESULTS.md:10054-10055) — not a separate unit. Lit: Rudnick-Waxman Conjecture 1.2; Chen 2019 (arXiv:1901.07386).",
     segs=["Gaussian prime angles (Z[i], θ_π ∈ [0, π/2)) and Eisenstein prime angles (Z[ω], θ_π ∈ [0, π/3)), prime ideals of norm ≤ 10⁷",
           "**X-rate scan amendment** at X ∈ {10⁶, 10⁷, 10⁸} resolves this: deficit closes monotonically with X",
           "**BL in 20/20 seeds on both substrates** at X = 10⁶",
           "**Gaussian RW_SHAPE_CONFIRMED + FINITE_X_CORRECTION_RATE_CONSISTENT_WITH_CHEN_2019_NLO; Eisenstein FIRST_MEASUREMENT_REPLICATES_GAUSSIAN_FINITE_X_BEHAVIOR"])
unit(R, "MAASS_SARNAK_ANOMALY", 10064, 10098, "instrument",
     "SARNAK_ANOMALY_REPLICATED_AT_GAMMA0_N_SQUAREFREE; SATO_TATE_REPLICATED; (displaced text) NULL_IN_ORTHOGONAL_CHANNELS_BEYOND_HECKE; METHODOLOGICAL_CONSISTENCY_ACROSS_COORDINATES",
     "Maass forms on Γ₀(N), N ∈ {91, 95, 85, 77, 93, 87} (Seymour-Howell 2022 Zenodo dataset, 33,214 rigorous Maass forms)",
     "BL on all 6 levels in 20/20 seeds; rep_med 0.02–0.07; ks_gue_med 0.27–0.30; mean ρ_GOE = 0.126 ± 0.032 (fitter baseline ≈0.09); Sato-Tate KS p = 0.22–0.77 on all 6 levels",
     ["phase34f", "§7.ter.57", "§D.0", "§7.ter.52", "phase34d/lit/LIT_SUMMARY.md §6", "34c", "§7.ter.51"],
     "Corrected value inside: 'prior ρ≈0.46 was an un-normalized-PDF artifact caught by the phase34f synthetic-validation harness' (RESULTS.md:10071-10072), fitter corrected 2026-05-15 amendment. N = 1 pending LMFDB access. Lines 10090-10098 appear to belong to the Gaussian/Eisenstein (34d) bullet but sit structurally in this bullet; recorded here per the top-level-bullet rule. Cross-coordinate convergence claim 'reserved' (RESULTS.md:10096). Also cites 'SH 2022 §3' (literature section).",
     segs=["Δ-eigenvalue bulk NNS classifies BL (Poisson-leaning) on all 6 levels in 20/20 subsample seeds",
           "mean ρ_GOE across levels = 0.126 ± 0.032, just above the pure-Poisson fitter baseline ≈0.09",
           "**SARNAK_ANOMALY_REPLICATED_AT_GAMMA0_N_SQUAREFREE.**",
           "yields a(p) ∈ [-2, 2] with semicircular KS p = 0.22–0.77 on all 6 levels (SATO_TATE_REPLICATED).",
           "(§7.ter.52.)"])
unit(R, "BIANCHI_SATO_TATE_FINITE_DEPTH", 10100, 10122, "instrument",
     "COHOMOLOGICAL_H_SATO_TATE_CONSISTENT_TO_FINITE_ PRIME_DEPTH_DISCREPANCY; bounded instrument validation against a proven theorem (proven-theorem-calibration tier)",
     "Cohomological Bianchi modular newforms, Cremona bianchi-data corpus (40,030 over Q(i) + 42,343 over Q(√−3); ~16M Hecke eigenvalues), genuine-non-CM stratum",
     "KS ≈0.057→0.008 over depth 25→800; ~1.4–3× n-floor (E[Dₙ]≈0.87/√n) on depth-sufficient subpopulation; ~12–78×-floor residual on bulk (per-form depth ≈100)",
     ["`bianchi-data`", "§6/§4", "§7.ter.59"],
     "Earlier label retracted inside: 'the earlier `_METHODOLOGY_VALIDATED_AT_ FINITE_P` is retracted; §7.ter.59 amendment' (RESULTS.md:10121-10122) — the retracted label is not a separate unit. CM stratum is a one-sided discrimination control. Kind could be 'bounded'.",
     segs=["Cohomological Bianchi modular newforms, Cremona `bianchi-data` corpus",
           "the ARS Sato-Tate engine is **consistent with the BCGNT-2025-proven** semicircular SU(2) measure on the genuine-non-CM stratum **up to the effective-Sato-Tate finite-prime-depth discrepancy**",
           "Reported as **bounded instrument validation against a proven theorem** (proven-theorem-calibration tier)",
           "(§7.ter.59.)"])
THERMO_NOTE = "Thermo subsection intro: 'Full record: `thermo/THERMO_FINDINGS.md` (commits cd29c83→ccefe32).' (RESULTS.md:10128); extends Session-K CP2 from float64 to mpmath (RESULTS.md:10127)."
unit(R, "GKW_OPERATOR_PRECISION", 10130, 10143, "instrument", "GATE_PASS",
     "Gauss–Kuzmin–Wirsing transfer operator L_s (thermo/ arc)",
     "λ₀(s=1)=1 to 29.1 digits; λ₁ to 24.2 (N=32), 66.5 (N=88), 112.1 (N=148) digits vs Briggs 2003; −P′(1) = π²/(6 ln2) to 27.0 digits; dim E₂ to 29.6 digits; float64 CP2 6–8 digits; Δ=3.3e-38 at N=14",
     ["`thread3_constants.py`", "`thermo/gate_fixtures.py`"],
     THERMO_NOTE + " Calibrator audit found three corrupt reference constants 'none prior verdict-changing'.",
     segs=["GKW operator L_s (Chebyshev–Lobatto collocation, exact Hurwitz-zeta tail closure): leading eigenvalue λ₀(s=1)=1 to 29.1 digits; GKW constant λ₁ to 24.2 digits (N=32), 66.5 (N=88), 112.1 (N=148) vs Briggs 2003",
           "Calibrator audit surfaced three corrupt reference constants, none prior verdict-changing",
           "Gate: `thermo/gate_fixtures.py` GATE_PASS."])
unit(R, "GAUSS_PRESSURE_LARGE_PQ_TRANSITION", 10145, 10154, "mechanism",
     "§7 Manneville–Pomeau phase-transition attribution CORRECTED",
     "Gauss map pressure P(s)=log λ₀(L_s); Farey map orbits",
     "P(1)=0 to 25.8 digits; P(s)=−2s log φ to ≥22.9 digits; residual 0.0634→0.000115; λ_A(½)=1.0266·log A +0.134; golden orbit intermittent branch 0 of 400 steps, a=50 392/400",
     ["§7", "`thermo/pressure_sweep.py`", "`farey_orbit_check.py`"],
     THERMO_NOTE + " The superseded reading (golden-mean-dominated Manneville–Pomeau transition) is corrected inside this bullet, not a separate unit. '§7' presumably refers to THERMO_FINDINGS §7 (not stated).",
     segs=["Pressure P(s)=log λ₀(L_s), sealed then measured: P(1)=0 to 25.8 digits; golden subsystem closed form P(s)=−2s log φ to ≥22.9 digits; parameter-free divergence law P(s)+log(2s−1)→0 as s→½⁺",
           "§7 Manneville–Pomeau phase-transition attribution CORRECTED: the transition is **large-partial-quotient driven, not golden-mean dominated**",
           "(`thermo/pressure_sweep.py`, `farey_orbit_check.py`.)"])
unit(R, "MAYER_BRIDGE_MAASS_T1", 10156, 10163, "finding", "unlabelled",
     "Mayer transfer operator det(I±L_{½+ir}); first Maass eigenvalue (CP1↔CP2 weld)",
     "t₁ = 9.533695261353557554344235236, N-ladder self-consistent to 26.5 digits (was 3.7), matching Booker/LMFDB to 21.4 digits; |Im r| = 2.1e-36; second zero 13.77975135189073894424367328151771 to 32.4 digits",
     ["CP1↔CP2", "`thermo/maass_t1.py`"], THERMO_NOTE,
     segs=["Mayer bridge (CP1↔CP2 weld) at full precision: first Maass eigenvalue as a zero of det(I+L_{½+ir}), t₁ = 9.533695261353557554344235236, N-ladder self-consistent to 26.5 digits (was 3.7), matching Booker/LMFDB to its full 21.4-digit length; |Im r| = 2.1e-36 as a free, unimposed critical-line check.",
           "Parity convention (sym0=even/sym1=odd) independently corroborated by LMFDB even/odd labels. (`thermo/maass_t1.py`.)"])
unit(R, "TIER1_DIM_EA_PREDICTION", 10165, 10176, "finding", "Tier-1 sealed prediction; LINEAR_TRUNCATION",
     "Hausdorff dimension dim E_A of bounded-alphabet continued fractions",
     "{1,2}=E₂ to 30 digits both routes; {1,3}=0.454489077661…, {2,3}=0.337436780806… inside Falk–Nussbaum brackets (~10–11 digits); E₄ cross-route 30.3 digits at nmax=11",
     ["`thermo/ tier1_dim_EA.py`", "`tier1_compare.py`", "`tier1_plateau.py`"],
     THERMO_NOTE + " E₃/E₄/E₅ 'prediction-only (no full-length published value located)'.",
     segs=["Tier-1 sealed prediction of dim E_A (Hausdorff dimension of bounded-alphabet continued fractions), two independent routes (collocation + periodic-orbit cycle expansion), sealed before any literature lookup",
           "{1,3}=0.454489077661…, {2,3}=0.337436780806… land inside Falk–Nussbaum (arXiv 1612.00870) brackets",
           "(LINEAR_TRUNCATION). The apparatus predicts rather than reproduces for the first time.",
           "(`thermo/ tier1_dim_EA.py`, `tier1_compare.py`, `tier1_plateau.py`.)"])
unit(R, "MULTIFRACTAL_LYAPUNOV_SPECTRUM", 10178, 10189, "finding", "unlabelled",
     "Gauss-map Lyapunov spectrum L(α)",
     "peak L=1 at α=π²/(6 ln2) to 29.3 digits; golden edge α→2 log φ 7.2 digits at s=25, decay 0.32 digits/s; Good's asymptote L→½; filter no-op to 47 digits; pollution onset s≈4.5",
     ["`thermo/multifractal.py`", "`pollution_onset.py`", "`golden_edge_push.py`"],
     THERMO_NOTE,
     segs=["Multifractal f(α): the Gauss-map Lyapunov spectrum L(α)=dim_H{x : λ(x)=α}, parametric from the gated pressure (α=−P′(s), L=s−P/P′). Three exact landmarks from one pressure function: peak L=1 at α= π²/(6 ln2) to 29.3 digits",
           "Collocation spectral pollution at s≳4 (Nisoli's named failure mode) fixed by a Perron–Frobenius positivity-filtered leading eigenvalue",
           "(`thermo/multifractal.py`, `pollution_onset.py`, `golden_edge_push.py`.)"])
unit(R, "TIER2_WELD_NOT_FOUND", 10191, 10213, "negative",
     "no weld found; two-quantization wall unbreached (not proven impassable) — gate (a) evidence",
     "almost-Mathieu / trace-map door vs Selberg/Gauss trunk (period-q_n Sturmian approximant)",
     "θ_∞=L_a/C_a ~1.42 plateau; cruder extrapolation θ 0.61/1.10/1.40/1.53; C_a ~10% agreement band",
     ["Panel A", "`thermo/tier2_weld.py`", "ccefe32", "this turn"],
     THERMO_NOTE + " The ~1.42 plateau is stated 'an un-derived, extrapolation-gated empirical object, flagged wherever the repo leaned on it as a finding' (RESULTS.md:10210-10212). #bands = q_n non-degeneracy is 'a **theorem**' (Raymond 1995). Commit cite 'this turn' is unresolved.",
     segs=["Tier-2 weld test (does the almost-Mathieu / trace-map door weld to the Selberg/Gauss trunk?), clean-room sealed.",
           "That makes θ_∞=L_a/C_a **finite** (real derivation) but does **not** explain the ~1.42 plateau",
           "Verdict: **no weld found; two-quantization wall unbreached (not proven impassable)** — gate (a) evidence.",
           "(`thermo/tier2_weld.py`, amended commits ccefe32 and this turn.)"])
unit(R, "USGS_ETAS_CLUSTERED", 10217, 10218, "finding", "Poisson-clustered classification",
     "USGS earthquake catalog, M ≥ 4.5", "mass<0.3 = 0.33", ["§7.ter.4"],
     "Subsection close: 'These classifications reproduce or are consistent with prior characterisations … on the specific datasets tested' (RESULTS.md:10579-10582).")
unit(R, "FUNGAL_INTRINSIC_CLUSTERING", 10220, 10237, "finding",
     "Clustering INTRINSIC, confirmed against a correctly-constructed measure-preserving null; clip pathology confirmed and unfixed — DORMANT",
     "Adamatzky fungal mycelium spike pool, 1,470 events (35 units with ≥20 spikes)",
     "mass<0.3 = 0.654; null mass03 = 0.245 ± 0.010; z = 40; 194/194 BL q-band rows exact-0 on real, 0/2307 across B=12 nulls",
     ["§7.ter.5", "ARS-RH §3a port", "`arsrh/FUNGAL_PORT_FINDINGS.md`", "`joint_q_profile`", "`joint_quadrant_diagnostic`"],
     "Supersedes an earlier null: 'NOT the 153-unit Palm–Khintchine superposition an earlier null used' (RESULTS.md:10226-10227). Clip pathology 'live on any substrate whose null sits near-zero-negative'.",
     segs=["Adamatzky fungal mycelium spike pool, 1,470 events: super-Poissonian classification, mass<0.3 = 0.654. (§7.ter.5.) **Clustering INTRINSIC, confirmed against a correctly-constructed measure-preserving null (ARS-RH §3a port, `arsrh/FUNGAL_PORT_FINDINGS.md`).**",
           "null mass03 = 0.245 ± 0.010, observed 0.654 → **z = 40** (unreachable).",
           "⚠ The clip pathology (near-zero-*negative* rep pinned to 0.000 → read CLUSTERED) is **confirmed and unfixed — DORMANT**"])
unit(R, "SOLAR_INTRINSIC_RESIDUAL", 10239, 10272, "finding",
     "Clustering INTRINSIC — real beyond the solar cycle; RESIDUAL detection, not a clean one; quoted existentially with a magnitude floor, no z",
     "Solar X-ray flares (NOAA GOES M+X class, 1986–2023, 9,750 events)",
     "mass03 = 0.597; z = 10–21 at every bandwidth (15–90 d); null mass03 0.35–0.45 (homogeneous 0.259); 191/191 BL exact-0; nulls 0/196, 0/187, 0/193; excess floor ≈ 0.20; z spans 6–26",
     ["§7.ter.13", "ARS-RH §3a port", "`arsrh/SOLAR_PORT_FINDINGS.md`", "`solar_dedup_test.py`", "`multipleID`", "`solar_gap_checks.py`"],
     "'sealed prediction of envelope-driven/weak survival was *falsified*' (RESULTS.md:10242-10243) refers to a prediction, not this unit. 'no z is stable'. SOC-phase ground truth 'NOT independent corroboration' (same GOES Plutino catalog). Reconciliation principle names solar among order-scramble-confirmed substrates (RESULTS.md:10612); no downgrade stated against this row.",
     segs=["Solar X-ray flares (NOAA GOES M+X class, 1986–2023, 9,750 events): clustered. (§7.ter.13.) **Clustering INTRINSIC — real *beyond* the solar cycle**",
           "**This is a RESIDUAL detection, not a clean one**",
           "Quoted **existentially with a magnitude floor, no z**: solar M+X flares cluster beyond both the solar cycle and catalog sub-flare artifacts.",
           "**Fungal earned a magnitude; solar earns an existence with a floor.**"])
unit(R, "BINANCE_BTC_RANDOM", 10274, 10275, "finding", "essentially random (BL quadrant)",
     "Binance BTCUSDT trade timing (one trading day)", None, ["§7.ter.14"])
unit(R, "EEG_THETA_FILTER_ARTIFACT", 10277, 10279, "negative",
     "identified as bandpass filter artifact rather than a property of the underlying neural signal",
     "EEG θ-band zero-crossings (PhysioNet EEGMMIDB, 32 subjects)", "mass<0.3 ≈ 0.001", ["§7.ter.6"])

NEURAL_DG = ("; ".join([
    Q(R, 10651, 10652, "Per-unit BL/TR quadrant verdicts (pvc-11 1,144/1,159 BL; Allen TR-leaning cells): these are **marginal** classifications."),
    Q(R, 10658, 10661, "H1 (OSI ↔ `ks_gue`): the **marginal correlation STANDS** — cross-species, burst-orthogonal, rate-stratified, all-sessions-same-sign. **Downgraded:** the structural reading."),
    Q(R, 10667, 10670, "H2, F1/F0↔`rep_med`, p=7: these were surrogate-survival / correlational claims on marginal/RF observables, already bounded; no universality-class claim was attached, so they are unchanged except to inherit the explicit \"marginal-spacing, not class\" label."),
    Q(R, 34, 37, "The neural verdicts in §7.ter.30–40 and §8 are therefore marginal-spacing classifications; their *class* and *selective-cell-special-structure* readings are downgraded."),
]))
unit(R, "PVC11_V1_ARS_SUITE", 10281, 10435, "finding",
     "the H1 finding is locked; The H2 finding is locked at the LN-Poisson elimination floor; FIT-CEILING; NO MECHANISTIC MATCH; SURVIVES_STRATIFIED (H1); PARTIAL_SURVIVAL (DSI, F1/F0); SUBSTRATE_SYSTEMATIC_SURVIVES_STRATIFIED; P7_SUPPRESSED_IN_MOVIES; P7_PVC11_SPECIFIC; H2_TIME_VARYING; WINDOW_AWARE_LOCKED; WINDOW_MIXTURE; PER_WINDOW_NULL; PER_WINDOW_STATIONARY; SPATIAL-SCALE-DEPENDENT; PER_WINDOW_SUBSTRATE_CONSISTENT; INDEPENDENT_AXES; BOTH_ORTHOGONAL",
     "CRCNS pvc-11 macaque V1 (Smith & Kohn); also Allen Neuropixels sessions in the Phase 28/32/39 extensions",
     "1,144 / 1,159 H1-passing pairs BL; OSI ρ_partial = +0.720 with ks_gue_med (n=210, p < 1e-37); F1/F0 ρ_partial = +0.388 with rep_med (p = 6e-9); meta-fixed ρ = +0.742; SNR T1/T2/T3 = +0.672 / +0.742 / +0.532; 30 q-bands at 7 surrogate seeds; GLM history-kernel max ~+0.75, min ~+0.23; 156 / 160 rows no Kuramoto match; p=7 monkey1 z=+9.77, monkey3 z=+1.90, monkey2 z=+0.59; spontaneous mean z = +2.22; Allen spontaneous −0.87 / −0.14; 8/10 and 5/10 windows; Allen ρ = −0.086, p = 0.87 (n=6); R² = 0.113; Allen ks_gue_med R² = 0.126, OSI R² = 0.386",
     ["`ks_gue_med`", "`rep_med`", "Phase 22b", "Pass E", "Pass D", "Phase 25", "§7.ter.30", "§7.ter.31", "§7.ter.35", "Phase 30", "§7.ter.38", "Phase 31a + 31b", "`joint_q_profile`", "`pll_bank`", "Phase 31f", "Round 4", "§7.ter.39", "Phase 28", "Phase 27 Analysis 3", "Phase 27", "§7.ter.40", "Phase 32a", "§7.ter.41", "Phase 32b", "§7.ter.42", "§7.ter.50"],
     "UNSURE / SPLIT CANDIDATE: one top-level bullet (RESULTS.md:10281-10435) bundling ~20 phase results: per-unit BL verdicts (10282); H1 OSI↔ks_gue_med and F1/F0↔rep_med (10284-10291); H2 surrogate survival (10291-10298); Phase 22b Pass D / Phase 25 FIT-CEILING + positive-autocorrelation co-finding (10297-10311); Phase 30 Kuramoto NO MECHANISTIC MATCH (10311-10319); Phase 31a/31b architecture audit (10320-10334); rate-stratified H1/DSI/F1F0 (10334-10338); Allen F1/F0 stratified (10338-10343); p=7 'first p-adic class signal identified on biological data' (10343-10346), P7_SUPPRESSED_IN_MOVIES (10347-10351), P7_PVC11_SPECIFIC 'First cross-substrate-systematic p-adic-class signal from ARS' (10351-10356); H2 stationarity WINDOW_AWARE_LOCKED / WINDOW_MIXTURE (10356-10363); p=7 PER_WINDOW_NULL in 9/15 (10363-10367); movie suppression content-driven (10371-10373); Allen per-window inversion (10374-10379); DSI monkey2 not significant (10379-10380); Phase 28 spatial scale (10383-10393); Phase 32a PER_WINDOW_SUBSTRATE_CONSISTENT (10394-10406); Phase 32b INDEPENDENT_AXES (10406-10417); per-cell BOTH_ORTHOGONAL (10417-10435). Text is heavily elided. README.md:528-530 (same pin) marks '+0.388 is an unattributed constant (reproducible value +0.2983)'; not merged here.",
     segs=["CRCNS pvc-11 macaque V1 (Smith & Kohn): per-unit ARS spike-train classification produces predominantly BL (Poisson) verdicts (1,144 / 1,159 H1-passing pairs)",
           "(OSI: ρ_partial = +0.720 with `ks_gue_med`, n=210, p < 1e-37; F1/F0: ρ_partial = +0.388 with `rep_med`, p = 6e-9).",
           "the H1 finding is locked.",
           "The H2 finding is locked at the LN-Poisson elimination floor.",
           "**first p-adic class signal identified on biological data** — p=7 enrichment"],
     downgrade=NEURAL_DG)
unit(R, "NANOGRAV_STRUCTURAL_MISMATCH", 10437, 10462, "negative",
     "STRUCTURAL_MISMATCH at the published-product level",
     "NANOGrav 15-year PTA, 5 MSPs (B1855+09, J0030+0451, J0613-0200, J1909-3744, J0740+6620; 7,758–35,037 TOAs)",
     "raw TOAs CV = 9.7–14.7, mass<0.3 = 96–98%, KS_Poisson z = +405 to +746; epoch-collapsed CV = 1.2–2.5, KS_Poisson z = +5 to +25",
     ["Phase 33a", "`pilot_direct_stats.py`", "§7.ter.10", "§7.ter.19", "§7.ter.44"],
     "Generalises the §7.ter.19 dataset-selection discipline (method content inside the unit). Mentions PSRCHIVE/PRESTO preprocessing.",
     segs=["NANOGrav 15-year pulsar timing array (cross-domain substrate assessment): Phase 33a structural-match assessment on 5 representative millisecond pulsars",
           "**Verdict: STRUCTURAL_MISMATCH at the published-product level.**",
           "but the signature is entirely the radio-backend within-epoch clustering, not pulsar physics.",
           "folded-template TOAs are dataset-selection-incompatible for ARS",
           "(§7.ter.44.)"])
unit(R, "CERN_DIMUON_BOUNDED", 10464, 10491, "bounded", "STRUCTURAL_MATCH_BOUNDED",
     "CERN Open Data CMS Run2011A DoubleMu dimuon events (record 545 derived CSVs: Zmumu 10k, Jpsimumu 20k, Ymumu 20k, Dimuon_DoubleMu 100k)",
     "CV 3.4-82, mass<0.3 = 0.59-0.84, KS_Poisson z = +247 to +838",
     ["Phase 33b", "record 545", "Phase 33a", "NanoAOD", "§7.ter.45"],
     "Two method generalisations: (a) processing-level audit precedes structural-match assessment; (b) surrogate adequacy is domain-specific (RESULTS.md:10486-10491).",
     segs=["CERN Open Data CMS Run2011A DoubleMu dimuon events (Phase 33b cross-domain assessment).",
           "**Verdict: STRUCTURAL_MATCH_BOUNDED.**",
           "Time-domain framing: STRUCTURAL_ MISMATCH at the published-product level. Mass-spectrum framing (each dimuon event contributes one invariant mass to a point process in mass coordinate): STRUCTURAL_MATCH at the instrument- validation level only.",
           "No information above existing methods at this surrogate level.",
           "(§7.ter.45.)"])
unit(R, "SINGLE_MOLECULE_CONVERGENT_DISCIPLINE", 10493, 10518, "bounded",
     "STRUCTURAL_MISMATCH at the published-product level + INSTRUMENT_VALIDATION_BOUNDED at the event-sequence level; convergent-validation result from the literature",
     "Single-molecule fluorescence blinking (survey-level audit only, no pilot classifications)", None,
     ["Phase 33c", "§7.ter.19", "§7.ter.46"],
     "Substantive result is literature convergence on the binning-and-thresholding distortion problem (Crouch, Sauer, Schuette 2014; Houel et al. 2016). Calibrator zoo lacks a power-law-mixture class.",
     segs=["Single-molecule fluorescence blinking (Phase 33c cross-domain assessment). No pilot classifications; survey-level audit only. **Verdict: STRUCTURAL_MISMATCH at the published-product level + INSTRUMENT_VALIDATION_BOUNDED at the event-sequence level.**",
           "The substantive Phase 33c finding is a **convergent-validation result from the literature**: the single-molecule biophysics field has independently documented the §7.ter.19 failure mode",
           "(§7.ter.46.)"])
ALLEN_DG = "; ".join([
    Q(R, 10658, 10661, "H1 (OSI ↔ `ks_gue`): the **marginal correlation STANDS** — cross-species, burst-orthogonal, rate-stratified, all-sessions-same-sign. **Downgraded:** the structural reading."),
    Q(R, 10667, 10670, "H2, F1/F0↔`rep_med`, p=7: these were surrogate-survival / correlational claims on marginal/RF observables, already bounded; no universality-class claim was attached, so they are unchanged except to inherit the explicit \"marginal-spacing, not class\" label."),
    Q(R, 34, 37, "The neural verdicts in §7.ter.30–40 and §8 are therefore marginal-spacing classifications"),
])
unit(R, "ALLEN_SINGLE_SESSION_TRIAGE", 10520, 10530, "finding", "Triage findings",
     "Allen Brain Observatory Visual Coding Neuropixels, session 732592105 (wt/wt, P100, 111 V1 units after QC)",
     "partial ρ = +0.417, p < 1e-4, n=91 (~58% of pvc-11); F1/F0 Allen −0.222 vs pvc-11 +0.388; H2 BR_artifact rep_med 0.700 vs pvc-11 TR rep_med 0.250",
     ["Phase 22a", "Phase 24 (Full)", "§7.ter.33"],
     segs=["the Phase 22a interface configuration applied to Allen session 732592105",
           "replicates the H1 OSI ↔ ks_gue_med headline in direction at ~58% of pvc-11 magnitude (partial ρ = +0.417, p < 1e-4, n=91); the F1/F0 ↔ rep_med second-order finding shows opposite-sign correlation (Allen −0.222 vs pvc-11 +0.388); the H2 natural_movie_one finding does NOT replicate",
           "Triage findings; see Phase 24 (Full) for multi-session resolution. (§7.ter.33.)"],
     notes="Superseded for resolution by the Phase 24 (Full) multi-session row ('see Phase 24 (Full) for multi-session resolution'); not marked withdrawn.",
     downgrade=ALLEN_DG)
unit(R, "ALLEN_PHASE24_REPLICATION", 10532, 10548, "finding",
     "bounded substrate observation, not noise (F1/F0 sign-flip); H2 bounded",
     "Allen Brain Observatory Visual Coding Neuropixels, 12 sessions (5 wt + 4 Vip-Cre + 2 Sst-Cre + 1 Pvalb-Cre)",
     "H1 meta-fixed ρ = +0.363 (all 12 positive, 10 of 12 significant; I² = 43%); DSI +0.269 vs pvc-11 +0.223; F1/F0 meta-fix −0.183 vs pvc-11 +0.388, I² = 29%; H2 3/12 PASS default, 1/8 PASS rate-matched",
     ["Phase 24 (Full)", "Phase 22a", "§7.ter.34"],
     "'the substrate-rate-regime hypothesis is falsified' (RESULTS.md:10545-10546) refers to a hypothesis inside the unit, not to the unit. H2 'bounded to anesthetised macaque V1 + specific stimulus + specific recording'.",
     segs=["cross-species cross-state replication of the Phase 22a H1 OSI ↔ ks_gue_med headline at meta-fixed ρ = +0.363",
           "F1/F0 ↔ rep_med shows substrate-systematic sign- flip across all 12 sessions and all Cre lines (meta-fix −0.183 vs pvc-11 +0.388, I² = 29%) — bounded substrate observation, not noise.",
           "the substrate-rate-regime hypothesis is falsified, and the Phase 22a H2 claim is bounded to anesthetised macaque V1 + specific stimulus + specific recording. (§7.ter.34.)"],
     downgrade=ALLEN_DG + "; " + Q(R, 10545, 10548, "the Phase 22a H2 claim is bounded to anesthetised macaque V1 + specific stimulus + specific recording"))
unit(R, "GRB_909HZ_QPO_NOT_REPLICATED", 10550, 10577, "negative",
     "Phase 21's methodology-only verdict on the published QPO claim is reaffirmed; Phase 26 FALSIFIES the energy-band-sensitivity hypothesis",
     "GRB 230307A (Chen 2025 909 Hz QPO claim)",
     "100 ms sub-windows, q_max=50; mean ρ = +0.076; Spearman ρ(per-cell rate, TR fraction) = −0.48 in [26, 30) s and −0.89 in [10, 14) s; 0/11 detectors significant after FDR",
     ["Phase 23", "GRB_NEXT_STEPS", "Phase 21", "Phase 26", "§7.ter.32", "§7.ter.36"],
     "The 'broadband TR signature' side-finding is reframed as a per-cell rate-regime feature of the ARS metric (not withdrawn by name). CENSUS_RULE.md says the 909 Hz QPO is re-labelled non-evidence by DECISIONS 2026-10-16 — that is not pin text; standing recorded per pin.",
     segs=["CRCNS GRB 230307A (Chen 2025 909 Hz QPO claim): Phase 23 targeted replication",
           "detects no signature distinguishing the published 45–47 s claim window from surrounding sub-windows at the 909 Hz q-band",
           "FALSIFIES the energy-band-sensitivity hypothesis",
           "Phase 23's pooled-vs-surrogate failure was a rate-regime phenomenon, not the discovery of irreducible non-Poisson structure. Phase 23's primary verdict on the QPO claim is unchanged. (§7.ter.32, §7.ter.36.)"])
unit(R, "SYNTH_PURE_CLASS_RECOVERY", 10586, 10590, "instrument", "passes acceptance criteria",
     "synthetic Poisson, Wigner (β=1, 2, 4), periodic, uniform_jitter",
     "CI coverage ≥ 80%, median relative error ≤ 10% at n_events ≥ 200; Wigner n_events ≥ 1000",
     ["§7.ter.23 Tiers 1, 3"])
unit(R, "SYNTH_8CLASS_KNN", 10592, 10594, "instrument", "unlabelled",
     "8-class synthetic calibrator pool", "100% per-q accuracy (k=5; seeds {0,1,2} trained, {3,4} held out)",
     ["§7.ter.21"])

# ---------------- Reconciliation (2026-06-05) ----------------
unit(R, "RECON_PRINCIPLE_MARGINAL_NOT_CLASS", 10604, 10617, "instrument", "The principle.",
     "deployed NNS / ks_gue / rep_med / combined quadrant; order-scramble tested on zeta, primes, Allen V1, solar",
     "Wigner-renewal decoy separates >20× on Σ²(L)/Δ₃(L); order-scramble reproduces 0.87–1.00 of per-q quadrant labels; RF a_q fires on only 0–20% of bands",
     ["`ks_gue`", "`rep_med`", "`rep_int`", "`a_q`", "`cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md`", "`cross_substrate/nns_certifies_marginal_not_class` (memory)"],
     "Basis for the downgrades below; included as a unit although it is neither a downgrade nor a survivor itself (UNSURE). Arc dated 2026-06-04/05 (RESULTS.md:10598-10599).",
     segs=["**The principle.** NNS / `ks_gue` / `rep_med` and the combined quadrant certify the **marginal spacing distribution** (the gap histogram), not the universality **class** (the long-range correlation structure that defines GUE vs Poisson).",
           "reproduces 0.87–1.00 of per-q quadrant labels on every real substrate tested (zeta, primes, Allen V1, solar) — the quadrant is order-blind by construction",
           "See `cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md`"])
unit(R, "RECON_ZETA_HYPER_RIGID", 10620, 10642, "finding", "HYPER_RIGID at the validity scale (2026-08-16)",
     "Riemann ζ zeros, first 2000 (T ≲ 2.5×10³)",
     "L = 5.99 = ln(T/2π); z = −9.10; effect 3.6× the resolution floor; deg 3→15 (−8.94 … −9.53); deployed L=50 diluted 9σ to 2.3σ",
     ["`lcap/RESULTS_LCAP.md`", "`RIGID_GUE`"],
     "Row history inside (RESULTS.md:10631-10642): (1) 2026-06-04 'GUE confirmed at class level' (2) 2026-08-16 SUPERSEDED (3) HYPER_RIGID. The superseded reading is recorded as non-standing at TLDR_RECON_ZETA_CLASS_CONFIRMED and NET_ZETA_CLASS_CONFIRMED. 'The **marginal** (NNS) GUE result stands untouched.' Listed under 'Arithmetic — mostly CONFIRMED or caveated, not downgraded' (RESULTS.md:10619).",
     segs=["**ζ zeros — HYPER_RIGID at the validity scale (2026-08-16).** For the first 2000 zeros (T ≲ 2.5×10³), the number variance is **measurably more rigid than the finite-N GUE ensemble**: judged at ζ's own Berry validity scale (L = 5.99 = ln(T/2π); Berry 1988, Nonlinearity 1:399) the row reads **z = −9.10**",
           "this is a statement about *finite-N convergence at low height*, not about ζ asymptotically.",
           "The **marginal** (NNS) GUE result stands untouched."],
     downgrade=Q(R, 10620, 10630, "this is a statement about *finite-N convergence at low height*, not about ζ asymptotically."))
unit(R, "RECON_POOLED_LFN_MARGINAL_ONLY", 10643, 10648, "bounded", "MARGINAL_ONLY",
     "LMFDB EC / Dirichlet pooled spacings", None, [],
     "Edge family signatures (root-number / Sp–U γ₁) stated untouched.",
     downgrade=Q(R, 10643, 10648, "Caveat: a pooled universality claim is marginal-level unless per-component unfolded."))
unit(R, "RECON_NEURAL_PERUNIT_MARGINAL", 10651, 10657, "bounded", "Neural — DOWNGRADED from class to marginal",
     "pvc-11 per-unit verdicts; Allen V1 cells; hc-3 cells",
     "pvc-11 1,144/1,159 BL; 0/100 Allen V1 cells RIGID_GUE; 54/57 hc-3 NNS-exponential cells NOT process-Poisson",
     [],
     "Applies to the per-unit BL/TR verdicts in PVC11_V1_ARS_SUITE and the Allen rows.",
     segs=["Per-unit BL/TR quadrant verdicts (pvc-11 1,144/1,159 BL; Allen TR-leaning cells): these are **marginal** classifications.",
           "On real neural data **both NNS poles are marginal-only**: cells live in a clustered regime and the \"poles\" are gradients within it, not genuine RMT/Poisson classes."],
     downgrade=Q(R, 10651, 10657, "So \"BL/Poisson\" = marginal- Poisson, \"TR/GUE-leaning\" = marginal proximity."))
unit(R, "RECON_H1_MARGINAL_STANDS", 10658, 10666, "finding",
     "the marginal correlation STANDS; Downgraded: the structural reading",
     "pvc-11 and Allen V1 (H1: OSI ↔ ks_gue)",
     "OSI↔Σ²(clustering) collapses +0.135→−0.077 (null) under trial-PSTH external-rate unfold on Allen V1; 96/100 still super-Poisson",
     ["`ks_gue`"],
     "Contains a negative: selective cells 'are **not** a special universality class and do **not** lock to GUE'.",
     segs=["H1 (OSI ↔ `ks_gue`): the **marginal correlation STANDS** — cross-species, burst-orthogonal, rate-stratified, all-sessions-same-sign. **Downgraded:** the structural reading.",
           "Under the trial-PSTH external-rate unfold on Allen V1, OSI↔Σ²(clustering) collapses +0.135→−0.077 (null); the OSI-graded clustering was stimulus-driven rate-stepping."],
     downgrade=Q(R, 10658, 10666, "Selective cells correlate with the marginal spacing statistic but are **not** a special universality class and do **not** lock to GUE"))
H2LINE = "H2, F1/F0↔`rep_med`, p=7: these were surrogate-survival / correlational claims on marginal/RF observables, already bounded; no universality-class claim was attached, so they are unchanged except to inherit the explicit \"marginal-spacing, not class\" label."
for cid, sub, cites in (("RECON_H2_INHERITS_MARGINAL", "H2 (pvc-11 population-event surrogate survival)", []),
                        ("RECON_F1F0_INHERITS_MARGINAL", "F1/F0 ↔ rep_med (pvc-11 / Allen)", ["`rep_med`"]),
                        ("RECON_P7_INHERITS_MARGINAL", "p=7 p-adic enrichment (pvc-11 / Allen)", [])):
    unit(R, cid, 10667, 10670, "bounded", "unchanged except to inherit the explicit \"marginal-spacing, not class\" label",
         sub, None, cites,
         "One reconciliation bullet naming three survivors; split into three rows (H2 / F1F0 / p=7) with identical text (UNSURE whether to keep as one).",
         segs=[H2LINE],
         downgrade=Q(R, 10667, 10670, "inherit the explicit \"marginal-spacing, not class\" label"))
unit(R, "NET_ZETA_CLASS_CONFIRMED", 10673, 10674, "finding", "What remains (net).",
     "Riemann ζ zeros", None, [],
     "UNSURE: the 'What remains (net)' line carries no withdrawal marking itself; standing=false because the ζ row history in the same subsection marks the class-confirmation reading SUPERSEDED (2026-08-16). The net list was not updated.",
     segs=["Arithmetic: ζ class-confirmed"], standing=False,
     sreason=Q(R, 10631, 10637, "(2) 2026-08-16 SUPERSEDED — `RIGID_GUE` was one-sided and certified \"not floppier than GUE\", a label a perfect clock also earned"))
unit(R, "NET_LFN_BULK_EDGE_STAND", 10673, 10674, "instrument", "What remains (net).",
     "L-functions (LMFDB EC, Dirichlet)", "bulk-GUE + edge signatures", [],
     "Split from the single 'Arithmetic:' net bullet.",
     segs=["L-function bulk-GUE + edge signatures stand"])
unit(R, "NET_POOLED_LONGRANGE_CAVEAT", 10673, 10674, "bounded", "What remains (net).",
     "pooled L-function spacings", None, [],
     "Split from the single 'Arithmetic:' net bullet; same content as RECON_POOLED_LFN_MARGINAL_ONLY.",
     segs=["pooled long-range caveated to marginal-only."],
     downgrade=Q(R, 10673, 10674, "pooled long-range caveated to marginal-only."))
unit(R, "NET_NEURAL_MARGINAL_CORR_STAND", 10675, 10678, "finding", "What remains (net).",
     "neural (pvc-11, Allen)", None, [],
     "Split from the 'Neural:' net bullet; names H1 / DSI / F1F0 / p=7.",
     segs=["Neural: H1 / DSI / F1F0 / p=7 marginal correlations stand and replicate"])
unit(R, "NET_PERCELL_CLASS_DOWNGRADED", 10675, 10678, "bounded", "What remains (net).",
     "neural per-cell verdicts", None, [], "Split from the 'Neural:' net bullet.",
     segs=["the per-cell \"universality class\" reading is downgraded to \"a marginal- spacing gradient within a clustered regime\""],
     downgrade=Q(R, 10675, 10678, "the per-cell \"universality class\" reading is downgraded to \"a marginal- spacing gradient within a clustered regime\""))
unit(R, "NET_SELECTIVE_CELL_STRUCTURE_WALKED_BACK", 10675, 10678, "mechanism", "What remains (net).",
     "neural selective cells (OSI-graded)", None, [],
     "UNSURE: 'walked back' read as withdrawn, so standing=false for the selective-cell-special-structure interpretation; the alternative is to record the walk-back itself as a standing negative. Split from the 'Neural:' net bullet.",
     segs=["the selective-cell-special- structure interpretation is walked back (stimulus-driven)."], standing=False,
     sreason=Q(R, 10675, 10678, "the selective-cell-special- structure interpretation is walked back (stimulus-driven)."))
unit(R, "NET_DURABLE_METHOD_GAIN", 10679, 10682, "method", "What remains (net).", None, None, [],
     "Methods named: apparatus subtraction (dead-time/thinning), long-range Σ²/Δ₃ discriminator with Wigner-renewal decoy, trial-PSTH external-rate unfold (decoy-battery-gated), marginal-vs-class discipline.")

# ---------------- Failure modes ----------------
unit(R, "FM_FINDPEAKS_AUTOCORR_RHYTHM", 10690, 10700, "failure_mode", "Failure modes diagnosed during development",
     "autocorrelated continuous traces (transformer layers, Phase 11 panel)",
     "rep_int_q = 0.900, mass<0.3 = 0 at the embedding output",
     ["§7.ter.19", "`scipy.signal.find_peaks(prominence=0.3)`", "Phase 11 panel"], "",
     segs=["find_peaks autocorrelation rhythm (§7.ter.19) `scipy.signal.find_peaks(prominence=0.3)` applied to autocorrelated continuous traces produces quasi-uniformly-spaced events at the autocorrelation length of the input, regardless of the input's underlying dynamics.",
           "Diagnosis: layer-depth sweep on a transformer (Phase 11 panel) showed the classifying signature (rep_int_q = 0.900, mass<0.3 = 0) was already present at the embedding output, before any decoder block had fired."])
unit(R, "FM_REPINT_RESOLUTION_COLLAPSE", 10702, 10719, "failure_mode", "Failure modes diagnosed during development",
     "continuous synthetic uniform_jitter inputs; peak-detected continuous traces",
     "std(rep_int_q across q) ≈ 10⁻⁴", ["§7.ter.22 amendment", "`rep_int_q`", "joint_q_profile"], "",
     segs=["Metric-resolution collapse for σ̂ recovery (§7.ter.22 amendment) The repulsion integral (`rep_int_q`) is empirically a signal-level scalar on continuous synthetic uniform_jitter inputs.",
           "For inputs extracted from continuous traces via peak detection, the position reflects the extractor's gap distribution.",
           "Diagnosis: direct inspection of joint_q_profile output on synthetic uniform_jitter signals showed std(rep_int_q across q) ≈ 10⁻⁴"])
unit(R, "FM_THRESHOLD_UPCROSSING_TR", 10721, 10732, "failure_mode", "Failure modes diagnosed during development",
     "iid exponential noise; LLM extractors layer_kl_divergence, attention_sink_events",
     "rep_int_q ≈ 0.34", ["Finding F", "§7.ter.23", "Phase 16 Tier 1", "layer_kl_divergence", "attention_sink_events"], "",
     segs=["Threshold-upcrossing TR induction (Finding F, §7.ter.23) Threshold-style event extractors applied to iid exponential noise produce rep_int_q ≈ 0.34, which falls in the TR (Wigner-class) quadrant of the diagnostic. TR readings from threshold-style extractors must therefore be cross-checked by applying the same extractor to noise of equivalent statistical character.",
           "Diagnosis: induction-on-Poisson test (Phase 16 Tier 1 paradigm) applied to layer_kl_divergence and attention_sink_events"])

# ---------------- Application to LLM internal states ----------------
unit(R, "LLM_APPLICATION_SCOPE", 10736, 10744, "method", "unlabelled",
     "transformer residual stream / attention (Qwen 2.5 3B, Phi-3-mini-4k-instruct, TinyLlama 1.1B, Mistral 7B v0.1)", None,
     ["residual_norm_peaks", "attention_entropy_peaks", "attention_target_jumps", "attention_sink_events", "layer_kl_divergence", "attention_argmax_sink", "attention_sink_residency_runs", "attention_multi_head_sink_consensus", "§7.ter.19 through §7.ter.23"],
     "Descriptive scope statement; the retracted intermediate findings it mentions are in 'Claims not made' (no rows by rule).",
     segs=["The toolkit was applied to transformer residual stream activations and attention dynamics across four architectures (Qwen 2.5 3B, Phi-3-mini-4k-instruct, TinyLlama 1.1B, Mistral 7B v0.1) and eight extractor mechanisms",
           "The intermediate findings produced during this work, and the corresponding diagnoses that retracted them, are documented in §7.ter.19 through §7.ter.23."])
unit(R, "LLM_NO_MODEL_ATTRIBUTABLE_MEASUREMENT", 10746, 10748, "negative", "The negative result is bounded",
     "transformer internal state (four architectures, eight extractors)", None, [], "")
unit(R, "LLM_NEG_BOUND_TESTED_EXTRACTORS", 10750, 10751, "bounded", "The negative result is bounded",
     "transformer internal state, extractor mechanisms tested", None, [], "")
unit(R, "LLM_NEG_BOUND_NOT_WEIGHT_RMT", 10752, 10754, "bounded", "The negative result is bounded",
     "LLM weight matrices (out of scope)", None, [], "Lit: Staats et al. 2024; Martin & Mahoney 2018–2024.")
unit(R, "LLM_NEG_BOUND_OTHER_EXTRACTION", 10755, 10756, "bounded", "The negative result is bounded",
     "other extraction methodologies (untested)", None, [], "")
unit(R, "LLM_ATTN_TARGET_JUMPS_ARCH_DESCRIPTOR", 10758, 10761, "finding",
     "low-resolution architectural descriptor; it does not constitute a universality-class finding",
     "attention_target_jumps on Qwen vs Phi-3", "Qwen 0.70 vs Phi-3 0.35 in rep_int_q",
     ["`attention_target_jumps`"], "")

# ================= README.md =================
RVAL = Q(M, 483, 487, "They are reported as **instrument-validation outputs** — they reproduce statistics consistent with prior results in the corresponding literatures.")
unit(M, "ZETA_GUE_MARGINAL_HYPERRIGID", 491, 498, "instrument", RVAL + "; HYPER_RIGID",
     "Riemann ζ first 2,000 Odlyzko zeros; heights ~10⁶",
     "KS_GUE = 0.041, rep_int_q = 0.425; KS_GUE = 0.012–0.015; HYPER_RIGID, z = −9.10 (Berry window L ≈ 6)",
     ["§7.ter.7", "§7.ter.21", "`lcap/RESULTS_LCAP.md`"],
     "Scope stated: 'expected slow low-height convergence, not a claimed asymptotic GUE violation'.",
     downgrade=Q(M, 491, 498, "Marginal spacings consistent with the GUE conjecture."))
unit(M, "EC_BULK_GUE_ROOT_NUMBER", 499, 500, "instrument", RVAL,
     "LMFDB elliptic curve L-functions, 87 curves, ~10,000 zeros", "bulk GUE, edge separation by root number", ["§7.ter.4"])
unit(M, "DIRICHLET_GUE_KATZ_SARNAK", 501, 504, "instrument", RVAL,
     "Dirichlet L-functions, q ≤ 149, 630 primitive non-trivial characters, 4.05M pooled spacings",
     "bulk GUE, conductor-normalised γ₁ Sp/U separation at p = 0.001", ["§7.ter.3"])
unit(M, "PRIMES_TWIN_SIGMA_HAT", 505, 506, "instrument", RVAL,
     "Primes ≤ 10⁶ (log-density unfolding); twin primes ≤ 10⁷",
     "σ̂ = 0.048 [0.023, 0.073]; σ̂ = 0.093 [0.068, 0.118]", ["§7.ter.23 Tier 4"])
V1LBL = Q(M, 510, 514, "These are the load-bearing findings from the Phase 22a–32a sweep")
unit(M, "H1_OSI_KSGUE_GRADIENT", 516, 524, "finding", V1LBL,
     "CRCNS pvc-11 anesthetised macaque V1; Allen Neuropixels awake mouse V1 (12 sessions)",
     "pvc-11 partial ρ = +0.720; Allen meta-fixed ρ = +0.363 across 12 sessions (all positive sign)",
     ["`EPISTEMIC_STATE.md`"],
     segs=["**H1: OSI ↔ ks_gue_med.** Cellular orientation selectivity correlates with the global marginal-spacing statistic. Read as \"selectivity ↔ a marginal-spacing *gradient*\", not \"↔ a level-repulsion *class*\": the class reading collapsed under the external-rate unfold",
           "pvc-11 partial ρ = +0.720; Allen meta-fixed ρ = +0.363 across 12 sessions (all positive sign)."],
     notes="Disciplines listed: full-sequence surrogate, within-recording, within-SNR-tertile, cross-substrate, rate-stratified within-cell. Also points to 'The journey above'.",
     downgrade=Q(M, 516, 520, "Read as \"selectivity ↔ a marginal-spacing *gradient*\", not \"↔ a level-repulsion *class*\": the class reading collapsed under the external-rate unfold"))
unit(M, "F1F0_REPMED_SIGNFLIP", 525, 535, "finding",
     "RE-VERIFIED on the repaired instrument 2026-07-29 (R-181…R-184) — STAYS LOCKED",
     "pvc-11 vs Allen V1 (between-substrate contrast)",
     "4.70σ (Δρ 0.3590, p=2.6e−06); Allen −0.2502, 12/12 sessions negative; reproducible pvc-11 +0.2983 (quoted +0.388 is an unattributed constant); pvc-11 arm +0.1088, p=0.116; 82.4% of cells on the clip's rail; Allen meta-fixed −0.183",
     ["R-181…R-184"],
     "Struck-through value in source: '~~pvc-11 +0.388~~' (README.md:530). Hietanen 2013 deflation ruled out; Ibbotson 2005 deflation listed as a discipline.",
     segs=["**F1/F0 ↔ rep_med substrate-systematic sign-flip.** **RE-VERIFIED on the repaired instrument 2026-07-29 (R-181…R-184) — STAYS LOCKED.** The between-substrate contrast, which is the actual claim, survives at **4.70σ** (Δρ 0.3590, p=2.6e−06); the Allen arm *strengthens* to **−0.2502, 12/12 sessions negative**. But the quoted **+0.388 is an unattributed constant** (reproducible value **+0.2983**), and the **pvc-11 arm alone is no longer significant** (+0.1088, p=0.116)"],
     downgrade=Q(M, 525, 530, "the **pvc-11 arm alone is no longer significant** (+0.1088, p=0.116) — 82.4% of its cells sat on the clip's rail."))
unit(M, "H2_POP_EVENT_TRIPLY_BOUNDED", 536, 544, "bounded", "triply bounded",
     "specific pvc-11 recordings (monkey1_natural_movie, monkey2_gratings_movie)",
     "30/30 q-bands; WINDOW_AWARE_LOCKED 8/10 windows; WINDOW_MIXTURE 5/10",
     ["Phase 27", "Phase 28"], "",
     segs=["**H2 surviving population-event structure (triply bounded).** Population NNS structure on specific pvc-11 recordings survives the required Aitchison-null surrogate conjunction at 30/30 q-bands.",
           "Bounded to: (i) recording-wide aggregate (not local-cluster at any tested spatial scale, Phase 27 + Phase 28); (ii) two specific anesthetised macaque V1 recordings (Allen 12-session does not replicate at rate-matched); (iii) post-window-aware refinement"],
     downgrade=Q(M, 536, 544, "Bounded to: (i) recording-wide aggregate (not local-cluster at any tested spatial scale, Phase 27 + Phase 28); (ii) two specific anesthetised macaque V1 recordings (Allen 12-session does not replicate at rate-matched); (iii) post-window-aware refinement"))
unit(M, "DSI_KSGUE", 545, 549, "finding", V1LBL,
     "Allen V1 vs pvc-11", "Allen +0.269 vs pvc-11 +0.223; monkey2 NOT_SIGNIFICANT", ["`ks_gue_med`"], "")
unit(M, "P7_TEMPORAL_SCOPE_ASYMMETRY", 550, 561, "finding", V1LBL,
     "pvc-11 (spontaneous, gratings, natural-movie) vs Allen awake mouse V1 (natural_movie_one)",
     "pvc-11 mean z = +2.22 spontaneous, monkey1_gratings z = +9.77; Allen mean z = +3.49 across 4 Cre lines, 19/30 windows z>2; pvc-11 natural-movie per-window mean z = −0.25, 0/10 windows z>2",
     ["Phase 32a"],
     "No withdrawal marking in README.md:550-561. CENSUS_RULE.md lists 'p = 7 (withdrawn)' among the brief's named claims; that marking is not in this pin text, so standing=true here (UNSURE: the withdrawal may live in EPISTEMIC_STATE.md, outside this reader's sources). Macaque-vs-mouse and anesthetised-vs-awake remain confounded.",
     segs=["**p=7 cross-substrate temporal-scope asymmetry.** pvc-11 spontaneous + gratings carry p=7 enrichment at full-recording scope (mean z = +2.22 spontaneous, monkey1_gratings z = +9.77). Allen awake mouse V1 carries p=7 enrichment at per-window scope in natural_movie_one (mean z = +3.49 across 4 Cre lines, 19/30 windows z>2).",
           "The cross-substrate axis is **prime- specific** — both substrates carry per-window p=2 enrichment during movies; p=7 is the substrate-systematic prime."])
SMALL = Q(M, 565, 567, "These are single-dataset classifications on small samples.")
unit(M, "USGS_POISSON_CLUSTERED", 569, 570, "finding", SMALL, "USGS earthquake catalog M ≥ 4.5", "mass<0.3 = 0.33", [])
unit(M, "FUNGAL_SUPER_POISSONIAN", 571, 572, "finding", SMALL, "Adamatzky fungal mycelium spike pool, 1,470 events", "mass<0.3 = 0.65", [])
unit(M, "SOLAR_POISSON_CLUSTERED", 573, 573, "finding", SMALL, "Solar X-ray flares (NOAA GOES, M+ class)", None, [])
unit(M, "BINANCE_BL_RANDOM", 574, 575, "finding", SMALL, "Binance BTCUSDT trade timing (one trading day)", None, [])
unit(M, "EEG_BANDPASS_ARTIFACT", 576, 578, "negative", SMALL + "; identified as bandpass filter artifact",
     "EEG θ-band zero-crossings (PhysioNet EEGMMIDB, 32 subjects)", "mass<0.3 ≈ 0.001", [])
unit(M, "SYNTH_PURE_CLASS_RECOVERY_RM", 582, 585, "instrument", "passes acceptance criteria",
     "synthetic Poisson, Wigner (β=1, 2, 4), periodic, uniform_jitter",
     "CI coverage ≥ 80%, median relative error ≤ 10% at n_events ≥ 200; Wigner n_events ≥ 1000", [])
XLBL = Q(M, 614, 615, "These are **exploratory charting results — progress-log, with verdicts adjudicated separately; they are not folded into the validated set above.**")
unit(M, "KSGUEMED_UNBIASED_PROXY", 617, 619, "instrument", XLBL,
     "landscape substrates (q-banded harvest)", "slope ≈ 1, n ≥ 100, away from strong stimulus-locking", ["`ks_gue_med`"], "")
unit(M, "AM_FIB", 620, 633, "finding", XLBL,
     "almost-Mathieu operator vs Fibonacci Hamiltonian (golden frequency; Lagrange spectrum)",
     "AM box-dimension approximability-invariant near ½; Fibonacci approximability-graded; DEGT (2008) ln(1+√2): 1/ln(λ) form confirmed, constant not",
     [],
     "The DEGT constant check is a partial negative inside the unit: 'confirmed the 1/ln(λ) *form* but **not the constant**'; trace-map thermodynamic formalism 'deferred'.",
     segs=["**The almost-Mathieu operator and the Fibonacci Hamiltonian are empirically the same operator family up to an approximability-dependent reparametrization.**",
           "the matching coupling stratifies *continuously* by approximability (rational-approximation quality — combining continued-fraction quotient size and irrationality measure), not by a bounded/unbounded-CF step, indicating a single universality class.",
           "confirmed the 1/ln(λ) *form* but **not the constant**"])
unit(M, "ALLEN_PERCELL_COHERE_POP_FRAGMENT", 634, 641, "finding", XLBL,
     "Allen cell population (8,462 cells × 7 areas), visual areas and LGN",
     "correlation-matrix eigenspectrum GUE-like, avalanche onsets intermediate, synchrony-event times Poisson-like",
     ["`cross_substrate/population_fingerprint.py`"],
     "Contains 'H1 (OSI ↔ `ks_gue`) generalises beyond V1 to all visual areas and LGN' and 'Avalanche near-criticality is orthogonal to per-cell class'.",
     segs=["**Per-cell fingerprints cohere; population-level observables fragment.** Across the Allen cell population (8,462 cells × 7 areas), per-cell fingerprints behave as one \"visual cortex\" substrate and H1 (OSI ↔ `ks_gue`) generalises beyond V1 to all visual areas and LGN.",
           "so aggregation, not biology, sets the class and there is no single \"population fingerprint\" (`cross_substrate/population_fingerprint.py`). Avalanche near-criticality is orthogonal to per-cell class."])
NEGL = Q(M, 651, 652, "Each is a real result")
unit(M, "KURAMOTO_NO_V1_MATCH", 655, 662, "negative", "Four-way joint null",
     "Kuramoto (K, σ) parameter space vs real V1 / Allen data",
     "156/160 well-powered rows no Kuramoto-match; aggregate modal = BR_artifact uniformly; per-window p-adic q_max=200 null",
     ["Phase 30", "Phase 36", "`RESULTS_MATRIX.md`"], "Section label: " + NEGL,
     segs=["**Kuramoto-class formalism does not match cortical V1.** Across the canonical (K, σ) parameter space (Phase 30), real V1 / Allen data has no Kuramoto-match (156/160 well-powered rows; aggregate modal = BR_artifact uniformly).",
           "**Four-way joint null** across both engines and both timescales. (Phase 36's two-axis re-audit refines the reading: the null is clustering-type and repulsion-blind — a refinement, not an overturn; see `RESULTS_MATRIX.md`.)"],
     downgrade=Q(M, 655, 662, "the null is clustering-type and repulsion-blind — a refinement, not an overturn"))
unit(M, "H2_GLM_FIT_CEILING", 663, 669, "negative", "FIT-CEILING",
     "pvc-11 V1 (H2 elimination target: history-coupled GLM)",
     "24-cell grid, zero FIT-PROPER cells", ["Phase 25"],
     "Co-finding: V1 spike trains have positive temporal correlation beyond linear stim filtering. Section label: " + NEGL)
unit(M, "H2_NOT_LOCAL_SPATIAL", 670, 675, "negative", "CONTRA-OHIORHENUAN; SPATIAL-SCALE-DEPENDENT",
     "pvc-11 Utah array 400–600 µm; Allen Neuropixels <300 µm", "local 100–300 µm bin LEAST TR-structured",
     ["Phase 27", "Phase 28"], "Section label: " + NEGL)
unit(M, "GRB_909HZ_QPO_FAIL", 676, 681, "negative", "substantive fail",
     "GRB 230307A 909 Hz QPO (Chen 2025)", None, ["Phase 26"],
     "'(falsified)' applies to the energy-band-sensitivity reading of the side-finding, not to this unit. CENSUS_RULE.md's 'non-evidence' relabel (DECISIONS 2026-10-16) is not pin text. Section label: " + NEGL)
FMD = Q(M, 685, 685, "The toolkit has been characterised to fail in these specific ways.")
FM08 = Q(M, 731, 731, "Four further failure modes were characterised in the 2026-08 audit arcs")
FM09 = Q(M, 756, 757, "Three more from the 2026-09 derivflow re-certification, each now a construction-time guard")
unit(M, "FM_FINDPEAKS_CONTINUOUS_TRACE", 687, 691, "failure_mode", FMD, "continuous-trace inputs, peak-detection extraction", None,
     ["`scipy.signal.find_peaks(prominence=0.3)`", "§7.ter.19"])
unit(M, "FM_THRESHOLD_UPCROSSING_IID", 692, 697, "failure_mode", FMD, "iid exponential noise; threshold-upcrossing extractors", "rep_int_q ≈ 0.34",
     ["Finding F", "§7.ter.23"])
unit(M, "FM_REPINT_SIGNAL_LEVEL_SCALAR", 698, 703, "failure_mode", FMD, "continuous synthetic uniform_jitter inputs", "std ~10⁻⁴",
     ["§7.ter.22 amendment"])
unit(M, "FM_SIGMAHAT_GAP_POSITION", 704, 707, "failure_mode", FMD, "point processes vs peak-detected continuous traces", None, [])
unit(M, "FM_SAMPLE_SIZE_BY_CLASS", 708, 710, "failure_mode", FMD, "synthetic calibrator classes",
     "n_events ≥ 1000 for ≥ 80% CI coverage (Wigner); n_events ≥ 200 (others)", ["§7.ter.23 Tier 3"])
unit(M, "FM_INTEGER_SPACING_CONFOUND", 711, 715, "failure_mode", FMD, "integer-valued dense t_k", "mass<0.3 = 0", ["`joint_q_profile`"])
unit(M, "FM_QMAX30_PADIC_UNDERPOWERED", 716, 720, "failure_mode", FMD, "p-adic discrimination at q_max=30",
     "rate-matched Poisson surrogates pass the 1.5× threshold 95.6% of the time", ["§7.ter.13", "§7.ter.39"])
unit(M, "FM_RATE_MATCHED_NOT_SUFFICIENT", 721, 723, "failure_mode", FMD, "sub-modal dynamics-vs-rate isolation", None, ["§7.ter.39"])
unit(M, "FM_PERCELL_RATE_NONSTATIONARY", 724, 729, "failure_mode", FMD, "rate-evolving inputs (GRB lightcurves, BGP cascades)", None, ["§7.ter.36"],
     "Status stated: 'capability-uncertain territory'.")
unit(M, "FM_ARGMIN_NO_NULL_OPTION", 733, 738, "failure_mode", FM08, "deployed classifiers (`_classify`)",
     "7/7 non-member inputs confident label; perfect clock reads GUE at 15× the KS critical value; 9 of 11 implementations",
     ["`_classify`", "`gate_census/GATE_CENSUS.md`", "`gate_census/SWEEP_TRIAGE_TABLE.md`"])
unit(M, "FM_ONESIDED_THRESHOLD_FAR_SIDE", 739, 743, "failure_mode", FM08, "RIGID_GUE gate", "perfect clock earned the GUE pole at z = −5.09",
     ["`rigidgate/RESULTS_RIGIDGATE.md`"], "Fix stated: RIGID_GUE / HYPER_RIGID split.")
unit(M, "FM_BOUNDED_FITTER_RAIL", 744, 749, "failure_mode", FM08, "pvc-11 Brody-q coordinate",
     "identical positive constant for 1,152 of 1,159 cells; after repair clustered in 99.4% of cells, median q = −0.373",
     ["`cross_substrate/PROGRESS_REPORT.md`"],
     "Contains a repaired finding: 'after repair pvc-11 is clustered in 99.4% of cells with median q = −0.373'.")
unit(M, "FM_PAIRWISE_HOLONOMY_NOT_BOUND", 750, 754, "failure_mode", FM08, "pairwise holonomy tables (59 admissible orderings)",
     "underestimate composed transition holonomy by up to 6.9×", ["UNFOLD", "POOL", "`fullseq/RESULTS_FULLSEQ.md`"],
     "Sub-additivity stated 'falsified' — that is the content of the failure mode, not a withdrawal of this unit.")
unit(M, "FM_SIGNIFICANCE_IS_WINDOW_DIAGNOSTIC", 759, 763, "failure_mode", FM09, "derivflow seed-class separation z(β)",
     "z(β) swung 15–109× across 15 fit windows; k* separation moved 6–8%", ["`derivflow/RECERT_CORRECTIONS.md`", "paper §4"])
unit(M, "FM_RANKING_TWO_AXES", 764, 770, "failure_mode", FM09, "covariance error model vs bootstrap",
     "bootstrap extent along the flat direction 6.5× short", ["`errormodel.py`"])
unit(M, "FM_RECORD_BLIND_UNENUMERATED", 771, 776, "failure_mode", FM09, "guard-usage census; provenance checks",
     "fixed list of 11 while two guards sat dark",
     ["CHECKRUN", "EXIT=1", "`verify_guard_usage.py`", "`.githooks/commit-msg`", "`verify_declared_params.py`"])
RETR = Q(M, 794, 796, "Provisional findings retracted during development:")
for cid, a, b, sub, cites, s in (
        ("LLM_RESIDUAL_GUE", 798, 799, "LLM residual stream (residual_norm_peaks)", [], "retracted as find_peaks autocorrelation rhythm."),
        ("LLM_XARCH_SIGMA_INVARIANCE", 800, 801, "LLM internal states across architectures", [], "retracted as metric-blindness on integer-position event sequences."),
        ("LLM_BYCONSTRUCTION_WIGNER_034", 802, 803, "three by-construction LLM extractors", [], "retracted as threshold-upcrossing TR induction."),
        ("LLM_PRIMES_SHARED_NEIGHBOURHOOD", 804, 805, "LLM internal states and primes", [], "retracted as extractor-conditional comparison."),
        ("LLM_TWO_ATTENTION_FAMILIES", 806, 808, "LLM attention dynamics", [], "retracted after three additional state-based extractors classified as BR_artifact consistent with all change-based extractors.")):
    unit(M, cid, a, b, "finding", "retracted", sub,
         "rep_int_q ≈ 0.34" if cid == "LLM_BYCONSTRUCTION_WIGNER_034" else None, cites,
         "Retracted provisional finding listed in the LLM section; recorded as non-standing.",
         standing=False, sreason=RETR + "; " + Q(M, a, b, s))

if ERR:
    sys.exit("\n".join(ERR))
for doc, fn in (("RESULTS.md", "RESULTS_s8.jsonl"), ("README.md", "README.jsonl")):
    cids = [r["cid"] for r in rows[doc]]
    assert len(cids) == len(set(cids)), "dup cid"
    with open(OUT + fn, "w", encoding="utf-8") as f:
        for r in rows[doc]:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(doc, len(rows[doc]))
allc = [r["cid"] for d in rows for r in rows[d]]
assert len(allc) == len(set(allc)), "dup cid across files"

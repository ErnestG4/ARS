import json, re, sys

SRC = "/home/combust/fmexplorer/ARS_legacy_main/EPISTEMIC_STATE.md"
OUT = "/home/combust/fmexplorer/ARSv2/ledger/census/ES_part1.jsonl"
ES = "EPISTEMIC_STATE.md:"

lines = open(SRC, encoding="utf-8").read().split("\n")[:1437]
buf = ""
for ln in lines:
    s = re.sub(r"^>\s?", "", ln).strip()
    if not s:
        buf += " "
        continue
    if buf.endswith("-") or buf.endswith("_"):
        buf += s
    else:
        buf += " " + s
norm = re.sub(r"\s+", " ", buf)

def S(*ls):
    return "; ".join(ES + str(l) for l in ls)

R = []
def row(**kw):
    kw.setdefault("standing_reason", None)
    kw.setdefault("downgrade", None)
    R.append(kw)

row(cid="PREAMBLE_PLL_BANK_UNUSED", source=S(18, 32, 35),
    text="the parallel `pll_bank` infrastructure with K_p, K_i, IIR LP and lock detection has *never been called by the deployed **neural** analyses* and is not the basis of any deployed neural finding. [2026-08-31 fact-check: the unqualified \"never called\" was false — `run_analytical_nns.py:220` calls `pll_bank_gpu` to produce the measured ζ NNS in the canonical analytical-vs-measured comparison …]",
    legacy_status="unlabelled", kind="instrument", standing=True,
    downgrade="[2026-08-31 fact-check: the unqualified \"never called\" was false — `run_analytical_nns.py:220` calls `pll_bank_gpu` to produce the measured ζ NNS (EPISTEMIC_STATE.md:35-37)",
    substrate="ARS deployed pipeline (neural analyses; Riemann zeta NNS comparison)",
    statistic_stated="none (architectural claim); engines' outputs named: ks_gue_med, rep_med, p-adic v4 (|a_q|)",
    cites=["joint_q_profile", "Phase 22a", "p-adic v4", "§7.ter.39", "Phase 31a", "pll_bank", "run_analytical_nns.py:220", "pll_bank_gpu", "PLLParams", "audit/04-discrepancies.md", "arithmetic_toolkit.py", "farey_rationals", "Phase 31f", "Phase 27", "Phase 28", "METHODS.md", "§7.ter.19", "§7.ter.23", "§7.ter.10"],
    notes="## Preamble has no ### children and sits before line 1788; unitised as one row for its one dated-corrected factual claim (pll_bank never called by neural analyses). The Preamble also restates the two-engine architecture and the §7.ter.10 band-invariance proposition, which have their own ### units (TWO_ENGINE_ARCH, BAND_INVARIANCE_7TER10); not duplicated here. Fact-check also notes K_p=0.02/K_i=0.001 vs PLLParams defaults 0.10/0.005 (audit/04-discrepancies.md Bucket 4 §6).")

row(cid="H1", source=S(106, 157),
    text="The finding is that per-unit orientation selectivity index (OSI) of V1 single units correlates with `ks_gue_med`, the global NNS engine output on the recording. Numbers: pvc-11 anesthetised macaque V1 partial ρ = +0.720 (n=210 H1-passing pairs, p < 1e-37, controlling for mean firing rate); Allen awake mouse V1 meta-fixed ρ = +0.363 across 12 sessions (all 12 positive sign, 10 of 12 individually significant, I² = 43%).",
    legacy_status="Locked findings with multiple disciplines verified; SURVIVES_STRATIFIED, Phase 31b; Marginal-vs-class downgrade (2026-06-05)",
    kind="finding", standing=True,
    downgrade="Read H1 as \"selectivity ↔ a marginal-spacing gradient\", not \"↔ a level-repulsion *class*\". (EPISTEMIC_STATE.md:166-167); also \"Phase 27 Analysis 2 found `ks_gue_med` is SUBSUMED by 8-factor FA loadings (R² = 0.73–0.80) on H2 sessions, which weakens the *orthogonality-against-FA-specifically* claim\" (EPISTEMIC_STATE.md:145-148)",
    substrate="pvc-11 anesthetised macaque V1; Allen awake mouse V1 (12 sessions); extension: Allen full visual hierarchy (7 areas + LGN) and CA1 analogue",
    statistic_stated="ks_gue_med (KS-to-GUE on Farey-band analytical passages, Engine: NNS); partial ρ controlling for mean firing rate; meta-fixed ρ; I²",
    cites=["PVC11_REF", "phase24/run_meta_analysis.py:123–128", "phase37/crcns_pillar2_ratematch.py", "R-181", "data/phase22a_results/PHASE22A_FINDINGS.md:234", "RESULTS.md §7.ter", "RESULTS_MATRIX.md", "cross_substrate/findings_log.md", "Phase 22a", "Phase 22b", "Phase 24", "Phase 31b", "Phase 27 Analysis 2"],
    notes="Provenance caveat box at :116 — +0.720 lives in hardcoded PVC11_REF dict but traces to PHASE22A_FINDINGS.md:234 (partial-ρ column); other five PVC11_REF entries never swept by R-181; p-value stated three inconsistent ways (< 1e-37 here; 0.00e+00 in Phase 22a table; < 1e-300 in RESULTS.md §7.ter). Extension (:129, 2026-07): Allen hierarchy pooled ρ = +0.445 (n = 7,846), per-area 0.39–0.46, burst-orthogonal (OSI↔burst +0.029 n.s., burst-residual H1 +0.496), CA1 spatial information ↔ ks_gue ρ = +0.279 (RESULTS_MATRIX.md row 24). Phase 22b within-recording meta-fixed +0.742; SNR tertiles +0.672/+0.742/+0.532. Downgrade basis: OSI↔Σ²(clustering) +0.135→−0.077 under trial-PSTH external-rate unfold; 0/100 Allen V1 cells RIGID at long range. Mechanism status: open.")

row(cid="F1F0_REPMED", source=S(169, 171, 180, 195),
    text="**The substrate-systematic sign flip — the finding's actual claim — SURVIVES at 4.70σ**, attenuated ~28%. The Allen arm *strengthens* (11/12 → 12/12 sessions negative). … The finding is that the modulation index F1/F0 (a per-unit simple-vs-complex-cell marker) correlates with `rep_med` (repulsion integral median) in **opposite directions** across the two substrates",
    legacy_status="RE-VERIFIED ON THE REPAIRED INSTRUMENT, 2026-07-28/29 (R-181…R-184). STAYS LOCKED, with its evidential structure restated.",
    kind="finding", standing=True,
    downgrade="\"The pvc-11 arm alone is no longer significant** (+0.1088, p = 0.116)\" and \"The evidential structure is now Allen-arm-plus-contrast**, not two mutually-confirming arms. pvc-11 contributes direction, not significance.\" (EPISTEMIC_STATE.md:187-190); \"The quoted +0.388 is unattributed and unreproducible … ~30% overstated.\" (EPISTEMIC_STATE.md:184-186)",
    substrate="pvc-11 anesthetised macaque V1; Allen awake mouse V1 (12 sessions, 4 Cre lines)",
    statistic_stated="rep_med (repulsion integral median) vs F1/F0; per-substrate ρ; Δρ; Fisher z (+4.70, p=2.6e−06) on the repaired (signed) axis vs deployed (clipped)",
    cites=["R-181", "R-182", "R-184", "phase24/run_meta_analysis.py:127", "PVC11_REF", "data/phase27_results/analysis1_verdict.json", "Phase 27 Analysis 1", "Phase 31", "Phase 31b Follow-ups 2 and 4", "P7_PVC11_SPECIFIC"],
    notes="Reproduction gates: pvc-11 210/210 to 5 dp, Allen 910/910. Table (:177-178): deployed pvc-11 +0.2983 / Allen −0.2016 (11/12) / Δρ 0.4999 / z +6.59; repaired pvc-11 +0.1088 (ns) / Allen −0.2502 (12/12) / Δρ 0.3590 / z +4.70. R-182's 'remove from locked list' corrected by R-184. Rate-matched (Phase 27 Analysis 1): 210 pairs at median 3.9 sp/s, pvc-11 ρ=+0.298 vs Allen ρ=−0.222, Δρ=+0.520; survives Hietanen 2013 spike-count-bias deflation; Ibbotson 2005 phylogenetic-conservation deflation ruled out. Species and state confounded. Stratified pvc-11 PARTIAL_SURVIVAL sub-grade was computed on clipped rep_med, inherited not re-verified (:876-881). Mechanism status: open. Engine: NNS.")

row(cid="H2", source=S(233, 235, 241, 247, 273),
    text="The finding is that on specific pvc-11 recordings, population-event NNS structure on (q=30) Farey-band passages survives the required conjunction of Aitchison-null surrogates (rate-matched + cell-shuffle + LN-evoked, or rate-matched + cell-shuffle + state-modulated for spontaneous) at all q-bands. … H2 in its current form is **a very narrow finding**, and the publication framing has to say so. It is **triply bounded**",
    legacy_status="Locked findings with multiple disciplines verified; INSTRUMENT-EXPOSED 2026-07-28 (R-180) … Not downgraded — flagged; [Resolved 2026-07-29 (R-183)] Exposure: REAL. Direction: CONSERVATIVE. Downgrade: NOT WARRANTED.",
    kind="finding", standing=True,
    downgrade="It is **triply bounded**: (i) to *recording-wide aggregate* spatial scope … (ii) to *two specific anesthetised macaque V1 recordings* … (iii) to *post-window-aware* refinement (EPISTEMIC_STATE.md:275-281); marginal-vs-class note (:290) is stated as \"a labelling clarification, not a downgrade of the result\"",
    substrate="pvc-11 monkey1_natural_movie and monkey2_gratings_movie (anesthetised macaque V1); Allen Neuropixels 12-session cross-substrate check",
    statistic_stated="surrogate survival on `rep_int_per_q` (reported as `n_q_rep_survives`) — resolved from code, section does not name it (:236-238); 30/30 q-bands, 7 surrogate seeds; NNS at population resolution",
    cites=["rep_int_per_q", "phase22b/pass_e_tighten_seeds.py:111", "n_q_rep_survives", "R-180", "R-183", "rep_int_signed_q", "Phase 25", "Phase 22b Pass E", "Phase 31f", "Phase 27 Analysis 3", "Phase 28"],
    notes="H2 verdict is 30/30 q-bands at 7 seeds (Phase 22b Pass E). Clipped repulsion field sits on lower rail for ~79% of pvc-11 cells. R-183: 240/1,260 q-bands (19.0%) railed at 0.0 survive at 0.0% vs 57.7% for un-railed. Definitive Pass-E re-run on rep_int_signed_q still not done. Phase 31f: monkey1 WINDOW_AWARE_LOCKED 8/10; monkey2 WINDOW_MIXTURE 5/10. Spatial: pvc-11 CONTRA-OHIORHENUAN; Allen SPATIAL-SCALE-DEPENDENT. Allen 3/12 default PASS, 1/8 rate-matched PASS. Phase 25 GLM target FIT-CEILING. Mechanism status: open.")

row(cid="DSI_KSGUE", source=S(299, 318),
    text="The finding is that direction selectivity index (DSI) correlates with `ks_gue_med`, replicating in the same direction across substrates with *stronger* Allen magnitude: Allen meta-fixed +0.269 vs pvc-11 +0.223. … Publication framing should not lead with \"PARTIAL_SURVIVAL\" for DSI — the right label is \"SURVIVES_STRATIFIED, monkey2 underpowered.\"",
    legacy_status="Locked findings with multiple disciplines verified; Round 4 status upgrade; \"SURVIVES_STRATIFIED, monkey2 underpowered.\"",
    kind="finding", standing=True,
    substrate="pvc-11 anesthetised macaque V1; Allen awake mouse V1",
    statistic_stated="ks_gue_med vs DSI; meta-fixed ρ (Engine: NNS)",
    cites=["Round 4"],
    notes="Round 4 monkey2 sign-flip diagnostic: all monkey2_gratings DSI ↔ ks_gue_med correlations p > 0.12, unstratified p = 0.82 — underpowered, not contradicting; pvc-11 signal carried by monkey1 + monkey3. Rate-stratified within-cell on pvc-11 only; Allen stratified outstanding. Mechanism status: open. Elsewhere (:872-874) DSI pvc-11 still listed as PARTIAL_SURVIVAL.")

row(cid="P7_PVC11_FULLREC", source=S(333),
    text="The finding is that the RF-engine p-adic v4 measurement at q_max=200 shows enrichment of p=7 (q-multiples of 7) above the §7.ter.13 acceptance threshold (1.5× surrogate) in pvc-11 spontaneous (6/6 recordings above, mean z = +2.22, monkey4 z = +6.09) and gratings (3/3 above; monkey1 z = +9.77, monkey3 z = +1.90, monkey2 z = +0.59 — pvc-11 monkey2 marginal).",
    legacy_status="Newer findings still acquiring disciplines; Mechanism status: open; cross-substrate P7_PVC11_SPECIFIC",
    kind="finding", standing=True,
    substrate="pvc-11 anesthetised macaque V1 (spontaneous + gratings recordings); Allen 12-session cross-substrate comparison",
    statistic_stated="p-adic v4 (RF engine) at q_max=200; matched z-score against rate-matched Poisson; §7.ter.13 1.5× surrogate threshold",
    cites=["§7.ter.13", "P7_PVC11_SPECIFIC", "Round 4", "Phase 31"],
    notes="The census brief lists 'p = 7 (withdrawn)', but this section (333–369) does not mark p=7 withdrawn, and no 'withdrawn' wording attaches to p=7 anywhere in EPISTEMIC_STATE.md (grep); standing per the pin's own text. Scope: full-recording. Round 4: p=7 PER_WINDOW_NULL in 9/15 pvc-11 recordings; only monkey1_spontaneous per-window STATIONARY. Movie subsets suppress p=7 (mean z ≈ −0.4), content-driven not rate-driven (monkey1_gratings z=+9.77 vs monkey1_natural_movie z=−0.96 at matched rate). q_max=30 has 95.6% false-positive rate. q_max=200 surrogate calibration not yet run as a separate acceptance gate. Allen spontaneous mean z = −0.14 vs pvc-11 +2.22. Phase 31 monkey3_gratings showed p=2 dominance. p=7 at q=7 ↔ 35 ms = 28.6 Hz beta (unproven).")

row(cid="P7_ALLEN_NMO_PERWINDOW", source=S(371, 392, 445),
    text="The finding is that on Allen Neuropixels awake-mouse-V1 sessions, per-window p-adic at q_max=200 shows p=7 enrichment in natural_movie_one windows: mean z = +3.49 across 4 Cre lines (Pvalb +3.81, Sst +2.90, Vip +1.97, wt +1.75), 19/30 windows z>2 (63%), all 4 Cre lines positive. … The supported claim is: \"anesthetised macaque V1 and awake mouse V1 differ in per-window p=7 production during natural-movie viewing, with the difference *not* mediated by stimulus content.\"",
    legacy_status="Disambiguation status: DATA_PATHWAY_BOUNDED (Phase 32c, 2026-05-11); PER_WINDOW_SUBSTRATE_CONSISTENT verdict (Phase 32a)",
    kind="finding", standing=True,
    downgrade="Every external statement of the finding must say \"anesthetised-macaque vs awake-mouse\" and *not* \"anesthetised vs awake\" or \"macaque vs mouse\" until the disambiguating comparator is run. (EPISTEMIC_STATE.md:449-452)",
    substrate="Allen Neuropixels awake mouse V1 natural_movie_one (6-session Phase 32a cohort, 4 Cre lines); pvc-11 natural-movie comparison",
    statistic_stated="per-window p-adic (RF engine, p-adic v4) at q_max=200; window z-scores; windows z>2",
    cites=["data/phase32a_results/natural_movie_per_window_padic_verdict.json", "RESULTS.md §7.ter", "Phase 32a", "Phase 32c", "§7.ter.43", "§7.ter.19", "Round 4"],
    notes="Fact-check (:377): an earlier version spliced cohorts — '28/60 (47%)' and mean +2.19 belong to the Round-4 12-session cohort; +3.49 and 19/30 to the 6-session Phase 32a cohort. Full-recording null (−0.14 spontaneous, −0.44 natural_movie_one). Phase 32a: pvc-11 natural-movie per-window p=7 mean −0.253, 0/10 windows z>2 → stimulus content ruled out. Phase 32c: awake-macaque spike-sorted comparator does not exist publicly; Option 3 (pvc-5 state via Chu et al. 2014) pending. Also Allen per-window p=2 +7.92, p=3 +3.23, p=13 +2.64; pvc-11 p=2 +2.53, p=3 +2.20; 'cross-substrate axis is prime-specific'.")

row(cid="CROSS_ENGINE_INDEP_AXES", source=S(467, 479, 489, 496),
    text="On Allen: **ρ = −0.086, p = 0.872** (n = 6 sessions with per-window p-adic), robust across four scoring variants (|ρ| ≤ 0.093 all four). … **Verdict on Allen: INDEPENDENT_AXES.** Sessions that contribute most to the F1/F0 ↔ rep_med negative-direction Allen finding are **not** preferentially the same sessions that contribute most to the per-window p=7 Allen finding. … **Verdict on pvc-11: UNDERPOWERED at the per-recording level.**",
    legacy_status="INDEPENDENT_AXES (Allen); UNDERPOWERED at the per-recording level (pvc-11); Mechanism status: ruled-out-as-SHARED_AXIS on Allen; pvc-11 underpowered.",
    kind="finding", standing=True,
    downgrade="\"Phase 32b at session level reduced this to two independent findings about the same substrate.\" (EPISTEMIC_STATE.md:553-554)",
    substrate="Allen awake mouse V1 (6 sessions); pvc-11 anesthetised macaque V1 (3 gratings recordings)",
    statistic_stated="cross-session Spearman ρ between within-session F1/F0 ↔ rep_med ρ and per-session p=7 score; Pearson r",
    cites=["Phase 32b"],
    notes="Unitisation: the ### heading split into two rows because its two verdicts have different standing — this session-level INDEPENDENT_AXES verdict is not withdrawn; the per-cell BOTH_ORTHOGONAL verdict ('both axes novel' in the heading) is WITHDRAWN-PENDING-RERUN (see CROSS_ENGINE_BOTH_ORTHOGONAL). pvc-11 ρ = +1.000 on n=3 is uninformative (exact-permutation minimum p ≈ 0.167). Pearson r = −0.355 (p = 0.489).")

row(cid="CROSS_ENGINE_BOTH_ORTHOGONAL", source=S(502, 513, 521, 535),
    text="Verdict: BOTH_ORTHOGONAL — per-window p=7 and rep_med are both novel substrate-systematic axes outside the Williamson FA decomposition AND outside the standard per-cell tuning properties.",
    legacy_status="SUPERSEDED 2026-07-12 (Phase 38 reliability ledger), folded in 2026-08-31 … WITHDRAWN-PENDING-RERUN",
    kind="finding", standing=False,
    standing_reason="\"⚠ SUPERSEDED 2026-07-12 (Phase 38 reliability ledger), folded in 2026-08-31.\" (EPISTEMIC_STATE.md:521); \"the BOTH_ORTHOGONAL verdict above should be read as **WITHDRAWN-PENDING-RERUN**\" (EPISTEMIC_STATE.md:535-536)",
    substrate="Allen awake mouse V1, n=465 H1∩ARS cells across 6 sessions",
    statistic_stated="R² of per-window p=7 mean z, rep_med, ks_gue_med regressed on Williamson FA loadings (condition-matched FA, 200 ms bins, sqrt-stabilised, CV up to 8 factors) and on raw per-cell properties",
    cites=["Phase 32b", "phase32b/per_cell_decomposition.py:173", "default_rng(seed + 98765)", "p7_mean_z", "phase38/PHASE38_FINDINGS.md", "RESULTS.md §7.ter.50", "phase32b/PROPOSED_7TER50_RETROSCOPE.md", "Phase 38", "Phase 27 Analysis 2"],
    notes="Split from the CROSS_ENGINE ### heading (467). Leak: re-seeding inside window loop gives equal-n cells byte-identical surrogates; pure rate-matched-Poisson cell returns ρ = +0.257. Repaired at 100 surrogates p7_mean_z ρ = 0.281 [0.131, 0.401], INDETERMINATE ×3; disattenuation R²_true = 1.59. ks_gue_med FA-drift R² 0.126 → 0.238 under frozen unfold (INDETERMINATE, B4 flip); '~ raw props' NOT-ORTHOGONAL. 32b values from a different event set (median n_events 1,596 vs 3,153). §7.ter.50 retro-scope PROPOSED, NOT APPLIED. The 'substrate-specific FA decomposability' observation (:540) and the publication-framing paragraph (:551, 'two independent findings, each on an axis that the standard noise-correlation FA does not capture') rest on these 32b values. Pre-withdrawal numbers: p=7 ~FA-nmo R²=0.113, ~raw R²=0.045; rep_med ~FA-drift 0.113, ~raw 0.150; ks_gue_med ~FA-drift 0.126, ~raw 0.386 (OSI coef +0.493).")

row(cid="KURAMOTO_KAXIS_IEI", source=S(570),
    text="The Phase 30/31 finding is that the +0.10 ks_med drift observed in the Kuramoto K-sweep traces to **order-parameter-driven aggregate-IEI structure development under locking**, not rate-distribution narrowing per se. Across 3 seeds, ρ(|r|, agg_ks_med) = +0.925 vs ρ(rate_std, agg_ks_med) = −0.503; |r| (the Kuramoto order parameter) is the stronger predictor of aggregate ks_med than rate_std.",
    legacy_status="Mechanism status: known.",
    kind="mechanism", standing=True,
    substrate="simulated Kuramoto spike trains (Phase 30 K-sweep)",
    statistic_stated="agg_ks_med / ks_med (Engine: NNS); ρ(|r|, agg_ks_med); ρ(rate_std, agg_ks_med)",
    cites=["Phase 30", "Phase 31"],
    notes="Simulation-only; real-data Kuramoto match FALSIFIED (Phase 30 NO_MECHANISTIC_MATCH). Stationarity: 0/15 Analysis 1 cells and 0/54 Analysis 2 cells flagged. Phase-36 axis correction under the Phase 30 heading (:640) concerns the K-sweep classification, not this ρ result directly.")

row(cid="RATEMATCH_DKS_RESIDUAL_LOWRATE", source=S(592),
    text="The Phase 31b finding is that the +0.23 Δks_med residual that remains after rate-matched-Poisson surrogate correction is **carried by the low-rate oscillators within each (K, σ) cell**: ρ(Δks, rate) = −0.847 in modal-agreement band σ ∈ [0.4, 0.8]. High-rate oscillators within the same cell converge to rate-matched-Poisson surrogate.",
    legacy_status="Mechanism status: known",
    kind="mechanism", standing=True,
    substrate="simulated Kuramoto oscillators, (K, σ) cells",
    statistic_stated="Δks_med residual after rate-matched-Poisson correction; ρ(Δks, rate) (Engine: NNS)",
    cites=["Phase 31b", "Phase 31b Follow-ups 2, 4"],
    notes="Methodological consequence: rate-matched surrogate necessary but not sufficient → within-cell rate-stratified comparison required (see RATE_STRATIFIED_DISCIPLINE). H1, DSI, F1/F0 done; H2 spatial-scale, p=7 enrichment, GRB 230307A TR side-finding not re-examined.")

row(cid="P7_MONKEY1_SPONT_COHERENCE", source=S(613),
    text="The Round 4 finding is that pvc-11 monkey1_spontaneous is the *only* recording in the 15-recording pvc-11 cohort where p=7 is PER_WINDOW_STATIONARY (4/5 windows z>2 at q_max=200, full-recording z = +9.77 also satisfied). Window lengths are on the order of 60–120 seconds. This gives a coherence-time estimate for the p=7 structure on this specific recording.",
    legacy_status="Mechanism findings section; Mechanism status: open.",
    kind="mechanism", standing=True,
    substrate="pvc-11 monkey1_spontaneous (anesthetised macaque V1)",
    statistic_stated="per-window p-adic v4 (RF engine) at q_max=200; windows z>2; full-recording z",
    cites=["Round 4"],
    notes="Kind follows the doc's section ('Mechanism findings') though content is a coherence-time estimate with mechanism open. Tracer check: 'full-recording z = +9.77' here for monkey1_spontaneous is the same value :339 attributes to monkey1 gratings — possible conflation in the source. Other 14 recordings PER_WINDOW_NULL (cf. :358 '9/15'). 60–120 s is a coarse range; 10–600 s sweep outstanding.")

row(cid="PHASE30_KURAMOTO_NO_MECHANISM", source=S(638, 640, 728),
    text="Outcome triple: (1) classical K-sweep: INSENSITIVE — aggregate modal = BR_artifact at every K from 0 to 2 K_c; (2) (K, σ) phase-space: RATE_REGIME_CONFOUNDED … (3) real-data on map: NO MECHANISTIC MATCH — 156/160 well-powered real-data rows have no Kuramoto match; only 1 clean match. … The negative-elimination conclusion is that Kuramoto-class coupled-oscillator dynamics do not produce ARS signatures matching cortical V1 data.",
    legacy_status="Mechanism status: ruled out.; AXIS-INCOMPLETE CORRECTION (2026-05-31, Phase-36 two-axis audit); CENSORED-INSTRUMENT EXPOSURE (2026-07-12 …) FLAGGED",
    kind="negative", standing=True,
    downgrade="So \"INSENSITIVE\" refines to **`REPULSION-AXIS-INSENSITIVE / CLUSTERING-AXIS-SENSITIVE`** … The rate-confound (2) and no-real-data-match (3) conclusions STAND; only the \"insensitive\" framing is refined to name the axis. (EPISTEMIC_STATE.md:645-649); the Kuramoto \"repulsion-BLIND (upgraded from inconclusive)\" … verdicts rest on floored values and are **FLAGGED** (EPISTEMIC_STATE.md:718-720)",
    substrate="simulated classical and stochastic Kuramoto networks over (K, σ); located against pvc-11 / Allen / Phase 27 real-data rows",
    statistic_stated="NNS aggregate modal classification (rep_int/quadrant; BR_artifact); correction boxes: clustering axis CV / mass<τ vs order parameter R; rep_med on matched spatial snapshot",
    cites=["Phase 30", "Phase-36", "Phase 27", "Phase 33a", "arithmetic_toolkit: 744-801", "kuramoto_snapshot_repulsion.py", "AUDIT_TWO_AXIS_FINDINGS.md", "RE_AUDIT_CONFOUND_FINGERPRINT.md", "phase36/magnitude_vs_R.py", "MAGNITUDE_VS_R_FINDINGS.md", "phase36/falsification_calibrator.py", "FALSIFICATION_CALIBRATOR_FINDINGS.md", "ESTIMATOR_CLAIM_PROVENANCE.md", "np.maximum(0, 1−R₂)", "I_rep", "rep_int_q", "d20f2b9", "phase32b/RAIL_AS_DETECTOR.md", "[[torus_transition_rigidity_vs_clustering]]", "[[pooled_rhythmic_repulsion_confound]]"],
    notes="Heading unitised as one row though its correction boxes (:640-726) carry several separately stated sub-results a tracer may want: (a) Kuramoto repulsion-BLIND on matched snapshot N=2000 (later FLAGGED as resting on floored values); (b) pooled-rhythmic instrument confound, mechanism corrected 2026-06-01 to TEMPORAL-GRID QUANTIZATION (dt 0.005→0.0005 flips BR_artifact rep 0.75 → TR rep 0.16); (c) Phase 33a pulsar re-audit: NOT a confound suspect; (d) magnitude↔R within-substrate evidence (rank-corr +0.995, N-invariant mass<τ); (e) falsification calibrator Arm A/B confirmed — Arm B 'FLAGGED, NOT RETRACTED', must be re-run on unclipped I_rep, not done as of 2026-08-31; (f) BL verdict class RETIRED (d20f2b9); Kaneko REPULSION-AXIS-BLIND_CLASS-WIDE FLAGGED. 10.3× rate inflation drives (2).")

row(cid="KURAMOTO_PERWINDOW_PADIC_NULL", source=S(751),
    text="A Round 4 follow-up applied per-window p-adic v4 to the Phase 30 Kuramoto K-sweep cells and found no above-threshold p-adic class signal across the K-axis. … At q_max=200 (the validated threshold) the Kuramoto sweep does not produce per-window p-adic structure. … Kuramoto therefore fails to match cortical V1 **on both engines and at both timescales**",
    legacy_status="Mechanism status: ruled out for Kuramoto.; four-way joint null",
    kind="negative", standing=True,
    substrate="simulated Kuramoto K-sweep cells (Phase 30)",
    statistic_stated="per-window p-adic v4 (RF engine) above-threshold rate at q_max=200 (and q_max=30)",
    cites=["Round 4", "Phase 30", "Phase 30 Analysis 3"],
    notes="At q_max=30 above-threshold rate grows +13.4 pp K=0→2K_c but q_max=30 has 95.6% false-positive rate. Four-way joint null's two NNS legs are the Phase 30 unit (PHASE30_KURAMOTO_NO_MECHANISM), which carries the Phase-36 axis correction and censored-instrument flag.")

row(cid="PHASE28_H2_NOT_LOCAL", source=S(776),
    text="the H2 surviving structure is *not* a local-cluster phenomenon at any spatial scale we can test. **Engine: NNS spatial.** Ohiorhenuan 2010's high-order correlation finding (<300 µm local, not 600–2500 µm distant in anesthetised macaque V1) **does not extend** to the ARS H2 signal in either of the two spatial regimes available.",
    legacy_status="CONTRA-OHIORHENUAN (Phase 27 Analysis 3); SPATIAL-SCALE-DEPENDENT (Phase 28)",
    kind="negative", standing=True,
    substrate="pvc-11 Utah array 400–600 µm; Allen Neuropixels <300 µm (100–300 µm bin)",
    statistic_stated="TR-structured fraction by spatial bin (Engine: NNS spatial)",
    cites=["Phase 27 Analysis 3", "Phase 28"],
    notes="Local 100–300 µm bin LEAST TR-structured among three tested bins. Intermediate-scale (700–2000 µm) untested.")

row(cid="PHASE25_GLM_FIT_CEILING", source=S(793),
    text="A 24-cell grid (n_lags × bin_ms × variant) of history-coupled-GLM surrogates was tested as the next stricter elimination target after the Phase 22b Aitchison-null battery. Zero FIT-PROPER cells … **Outcome:** the H2 history-coupled-GLM elimination claim is **methodologically untestable** in the Phase 25 model family.",
    legacy_status="FIT-CEILING",
    kind="negative", standing=True,
    substrate="pvc-11 anesthetised macaque V1 spike trains (H2 recordings)",
    statistic_stated="GLM fit status (FIT-PROPER count); unconstrained-GLM history-kernel max (Engine: GLM null target, adjacent to NNS)",
    cites=["Phase 25", "Phase 22b"],
    notes="Canonical parameterisation collapses to kernel; unconstrained runs away with invariant kernel shape. Multi-frame STA does NOT reduce runaway (stim-mis-routing diagnostic FALSIFIED). Co-finding: positive temporal correlation, median history-kernel max ~+0.75, invariant across n_lags {1,4,8} and bin_ms {5,10,20,40}. Recommendation: canonical (non-positive) history parameterisation.")

row(cid="QPO_909HZ", source=S(814),
    text="Phase 23 targeted replication at the GRB_NEXT_STEPS-specified time-slice adjustment (100 ms sub-windows, q_max=50) detects no signature distinguishing the published 45–47 s claim window from surrounding sub-windows at the 909 Hz q-band; real and lightcurve-modulated Poisson surrogate both ~zero rep_int_q delta. **Engine: NNS.** Phase 21's methodology-only verdict on the published QPO claim is reaffirmed.",
    legacy_status="substantive fail",
    kind="negative", standing=True,
    substrate="GRB 230307A photon arrivals (Chen 2025 909 Hz QPO claim window 45–47 s)",
    statistic_stated="rep_int_q delta at the 909 Hz q-band (real vs lightcurve-modulated Poisson surrogate)",
    cites=["Phase 23", "GRB_NEXT_STEPS", "Phase 21", "Phase 26"],
    notes="Census rule: re-labelled non-evidence (DECISIONS 2026-10-16). Same heading also states the Phase 26 side-finding: broadband TR in t=26–30 s reframed as per-cell rate-regime feature of ARS classification — energy-band sensitivity FALSIFIED, not aspect-mediated, not unique to the window; Spearman ρ(per-cell rate, TR fraction) = −0.48 in [26,30) s and −0.89 in [10,14) s; lightcurve-modulated Poisson reproduces most of the TR signal.")

row(cid="BAND_INVARIANCE_7TER10", source=S(839, 86),
    text="Any p-adic profile engine with the architecture `{filter Farey rationals → analytical-passage → unit-mean-normalised NNS → KS}` is invariant under linear time scaling and **cannot** detect prime-base asymmetry on stationary signals. Three engine versions (v1, v2, v3) failed acceptance for this structural reason before v4 — which abandons unit-mean normalisation and routes through the RF engine on indicator functions — passed.",
    legacy_status="§7.ter.10 band-invariance proposition; Preamble: \"This is a proved theorem about the deployed engine's reach, not a benchmark result.\" (EPISTEMIC_STATE.md:90-91)",
    kind="method", standing=True,
    substrate="ARS NNS engine (architecture-level; stationary signals)",
    statistic_stated="unit-mean-normalised NNS → KS (invariance under linear time scaling)",
    cites=["§7.ter.10", "joint_q_profile"],
    notes="Restated in the Preamble (:86-100). Theorem about the engine, not data.")

row(cid="TWO_ENGINE_ARCH", source=S(853),
    text="The deployed classifier (`joint_q_profile`) produces per-q ks_gue_q and rep_int_q that are q-flat scalars under unit-mean normalisation (std ~10⁻⁵ across q), with per-q variation carried by the Ramanujan-Fourier amplitude axis only. This was derived in Phase 31a and verified empirically.",
    legacy_status="unlabelled",
    kind="instrument", standing=True,
    substrate="ARS deployed classifier (all substrates)",
    statistic_stated="per-q ks_gue_q and rep_int_q (std across q); Ramanujan-Fourier amplitude axis",
    cites=["joint_q_profile", "Phase 31a", "pll_bank.pll_bank_cpu"],
    notes="Implication: per-q discrimination (e.g. q=6 in monkey1_spontaneous H2 surviving) is RF-engine driven. Preamble cites §7.ter.39 / Phase 31a for formal distinctness of the engines.")

row(cid="RATE_STRATIFIED_DISCIPLINE", source=S(867, 876),
    text="Rate-matched Poisson surrogate is necessary but not sufficient for dynamics-only signal isolation. Phase 31b Follow-ups established that within-cell rate-stratified comparison is the right cleaner discrimination. H1 pvc-11 SURVIVES_STRATIFIED, DSI pvc-11 PARTIAL_SURVIVAL (monkey2 sign-flip in high-rate tertile, ultimately not-significant), F1/F0 pvc-11 PARTIAL_SURVIVAL, F1/F0 Allen SUBSTRATE_SYSTEMATIC_SURVIVES_STRATIFIED at session-aggregate.",
    legacy_status="Commitment (standard discipline)",
    kind="method", standing=True,
    downgrade="[2026-08-31 caveat: the F1/F0 pvc-11 PARTIAL_SURVIVAL sub-grade was computed on the clipped `rep_med` … The stratified grade is inherited, not re-verified.] (EPISTEMIC_STATE.md:876-881)",
    substrate="pvc-11 and Allen V1 (H1, DSI, F1/F0 stratified grades)",
    statistic_stated="within-cell rate-tertile comparison of the finding's statistic (ks_gue_med / rep_med)",
    cites=["Phase 31b", "rep_med", "R-180", "rep_int_signed_q"],
    notes="Commitment: every future finding resting on rate-matched surrogate should be checked at within-cell rate-stratified resolution before being claimed locked.")

row(cid="PERWINDOW_DISCIPLINE", source=S(886),
    text="The Phase 31f H2 finding established that full-sequence surrogate survival does not imply per-window surrogate survival (monkey2_gratings_movie passes full-sequence but is WINDOW_MIXTURE at per-window). Round 4 p-adic confirmed this generalises (Allen natural_movie p=7 visible per-window only; pvc-11 p=7 visible full-recording only). **Commitment:** every future ARS surrogate-survival claim must specify scope (full-sequence vs per-window)",
    legacy_status="Commitment (standard discipline)",
    kind="method", standing=True,
    substrate="pvc-11 monkey2_gratings_movie; Allen natural_movie; pvc-11 p=7",
    statistic_stated="surrogate survival at full-sequence vs per-window scope",
    cites=["Phase 31f", "Round 4", "data/phase31b_results/SURROGATE_SCALE_AUDIT.md"],
    notes="Per-finding scope-vs-claim audit lives in SURROGATE_SCALE_AUDIT.md.")

row(cid="QMAX200_REQUIRED", source=S(898),
    text="q_max=30 (the historical default) is **underpowered** for absolute-threshold p-adic discrimination: rate-matched-Poisson surrogates pass the §7.ter.13 1.5× threshold 95.6% of the time. The §7.ter.13 acceptance threshold is q_max=200-validated and only applies at q_max=200. At q_max=30, matched z-scores (real vs rate-matched surrogate) are the right metric; absolute thresholds are not.",
    legacy_status="unlabelled",
    kind="method", standing=True,
    substrate="RF engine p-adic v4 (rate-matched Poisson surrogates)",
    statistic_stated="p-adic v4 §7.ter.13 1.5× threshold pass rate; matched z-scores",
    cites=["§7.ter.13"],
    notes="Load-bearing for P7_PVC11_FULLREC, P7_ALLEN_NMO_PERWINDOW, KURAMOTO_PERWINDOW_PADIC_NULL. P7 section notes q_max=200 surrogate calibration not yet run as a separate acceptance gate.")

row(cid="CAPABILITY_APPLICATION_GAP", source=S(909),
    text="Whether *any given application* is in its capability envelope is a separate question that must be answered by calibrator-zoo runs, induction-on-noise tests, and extractor-invariance probes per METHODS.md. Several intermediate \"findings\" turned out to be artifacts of an extractor or pipeline rather than properties of the signal: LLM internal-state Wigner-class (§7.ter.19, threshold-upcrossing TR induction), EEG θ-band zero-crossings (§7.ter.6, bandpass filter artifact)",
    legacy_status="unlabelled",
    kind="method", standing=True,
    substrate="ARS applications generally (LLM internal states, EEG, primes-vs-LLM σ̂)",
    statistic_stated="none stated (calibrator-zoo runs, induction-on-noise, extractor-invariance probes)",
    cites=["METHODS.md", "§7.ter.19", "§7.ter.6", "find_peaks"],
    notes="Also lists 'σ̂ alignment between primes and LLM (find_peaks gap-distribution matching)' as an extractor artifact. Findings outside the tested-and-cleanly-applies envelope are exploratory.")

row(cid="DATASET_SELECTION_7TER19", source=S(927, 953),
    text="The generalization: a dataset's compatibility with the ARS pipeline is determined by **whether its native output is spike-sorted single units (compatible) or continuous-trace aggregate signal (forces peak-detection, §7.ter.19-flagged)**. This is a hard gate, not a soft preference.",
    legacy_status="unlabelled",
    kind="method", standing=True,
    substrate="public neural datasets (Chen 2022 1024-channel awake macaque V1+V4; Papale 2024 TVSD)",
    statistic_stated="none stated (extractor gap structure under scipy.signal.find_peaks)",
    cites=["§7.ter.19", "scipy.signal.find_peaks(prominence=0.3)", "Phase 32c", ".ns6"],
    notes="Chen 2022 and Papale 2024 TVSD (MUAe/MUA only) ruled out at dataset selection. User-side spike-sorting = 'compatible-after-substantial-preprocessing'.")

row(cid="CROSSDOMAIN_PULSAR_33A", source=S(977, 985, 1020),
    text="The verdict: **STRUCTURAL_MISMATCH at the published-product level.** … In both modes, ARS produces strong \"signal\" against rate-matched Poisson, but the signal sources are identifiable as apparatus structure (radio-backend grid; telescope-scheduling cadence) rather than substrate physics. … **ARS's compatibility envelope is determined by the published-product layer, not by the recording-resolution layer.**",
    legacy_status="STRUCTURAL_MISMATCH at the published-product level",
    kind="method", standing=True,
    substrate="NANOGrav 15-year pulsar timing array (B1855+09, J0030+0451, J0613-0200, J1909-3744, J0740+6620)",
    statistic_stated="CV, mass<0.3, median normalized spacing, z_KS (Mode A raw TOAs); CV, KS_Poisson z (Mode B epoch-collapsed); direct-statistics, no full Farey decomposition",
    cites=["Phase 33a", "§7.ter.19", "§7.ter.10", "PRESTO/PSRCHIVE"],
    notes="Kind = method per the doc's 'Methodological findings' section; the substantive pulsar verdict is negative (signal = apparatus). Mode A: CV 9.7–14.7, mass<0.3 96–98%, median spacing 0.0000; Mode B: CV 1.2–2.5, KS_Poisson z +5 to +25. 2026-06-01 re-audit under the Phase 30 heading (:679-686) found Phase 33a NOT a pooled-rhythmic confound suspect.")

row(cid="CROSSDOMAIN_PARTICLE_33B", source=S(1068, 1082, 1099, 1103),
    text="**Time-domain framing: STRUCTURAL_MISMATCH at the published-product level** … **Mass-spectrum framing: STRUCTURAL_MATCH at the instrument-validation level only.** Reproduces known physics but adds no measurement beyond histogramming. **Combined verdict: STRUCTURAL_MATCH_BOUNDED.** Particle physics event data is *not* in ARS's substantive cross-domain envelope at any bounded-effort published-product level.",
    legacy_status="STRUCTURAL_MATCH_BOUNDED",
    kind="method", standing=True,
    substrate="CERN Open Data (NanoAOD; record 545 derived CSVs: Zmumu 10k, Jpsimumu 20k, Ymumu 20k, Dimuon_DoubleMu 100k)",
    statistic_stated="CV, mass<0.3, KS_Poisson z vs rate-matched uniform-in-mass surrogate (direct-stats per §7.ter.10)",
    cites=["Phase 33b", "§7.ter.10", "CERN Open Data record 545", "NanoAOD", "CMSSW"],
    notes="CV 3.4–82, mass<0.3 0.59–0.84, KS_Poisson z +247 to +838 — the known resonance peaks. Two methodological generalisations: (1) processing-level audit precedes structural-match assessment; (2) surrogate adequacy is domain-specific (uniform-in-X surrogates give trivially-large z where data selected for known structure).")

row(cid="CROSSDOMAIN_SMF_33C", source=S(1152, 1167, 1179),
    text="**Verdict: STRUCTURAL_MISMATCH at the published-product level + INSTRUMENT_VALIDATION_BOUNDED at the event-sequence level.** … Two methodologically distinct fields (ARS / criticality_tool + single-molecule biophysics) reach the **same conclusion** about extractor-dependence of inferred event-level structure, by independent paths.",
    legacy_status="STRUCTURAL_MISMATCH at the published-product level + INSTRUMENT_VALIDATION_BOUNDED at the event-sequence level",
    kind="method", standing=True,
    substrate="single-molecule fluorescence blinking (published products: raw photon-count traces, state-detected event sequences, distributional summaries)",
    statistic_stated="none stated (survey/literature verdict; no ARS pilot statistic)",
    cites=["Phase 33c", "§7.ter.19", "WHYTHISEXISTS.md"],
    notes="Calibrator zoo lacks a power-law-mixture universality class (Kuno-Nesbitt α ≈ 1.5) — blocking step. Convergent validation cites Crouch, Sauer, Schuette 2014 (J Chem Phys 140, 114306) and Houel et al. 2016 (J Phys Chem C).")

row(cid="CROSSDOMAIN_SYNTHESIS_33", source=S(1202, 1281, 1298, 1303),
    text="**The substantive cross-domain extension finding**: ARS's compatibility envelope is structural to the published-data-product layer across domains, not incidental to any specific dataset. … These three pre-pilot audit questions are now standard discipline for cross-domain ARS phases.",
    legacy_status="standard discipline for cross-domain ARS phases; Convergent-validation finding (the cross-domain meta-result)",
    kind="method", standing=True,
    substrate="pulsar timing (NANOGrav), particle physics (CERN OD), single-molecule fluorescence",
    statistic_stated="none stated (synthesis of Phase 33a/b/c verdicts)",
    cites=["Phase 33a", "33b", "33c", "§7.ter.19", "Phase 32c", "§7.ter.32", "§7.ter.36", "WHYTHISEXISTS.md"],
    notes="Three pre-pilot audits: (1) published-product processing level; (2) natural no-structure prior; (3) predicted universality structure in calibrator zoo. Envelope as of 2026-05-11: IN = neural spike-sorted units, GRB / X-ray binary photon timing (§7.ter.32, §7.ter.36), arithmetic signal validation; BOUNDED = particle mass-spectrum, single-molecule event sequences if zoo extended; OUT = pulsar TOAs, particle time-domain, single-molecule summaries.")

row(cid="NT_INSTRUMENT_VALIDATION", source=S(1326, 1341),
    text="The toolkit reproduces statistics consistent with the GUE conjecture for Riemann ζ (first 2,000 Odlyzko zeros: KS_GUE_q = 0.041, rep_int_q = 0.425; heights ~10⁶: KS_GUE_q = 0.012–0.015) and consistent with Katz–Sarnak family-symmetry predictions for L-function families … These are reported as **instrument-validation outputs only**",
    legacy_status="instrument-validation outputs only; [Reopened 2026-08-19, gate census.]",
    kind="instrument", standing=True,
    downgrade="\"the tool reads what the literature predicts\" is now conditioned on the class space having no null option (EPISTEMIC_STATE.md:1349-1350); ζ long-range \"judged inside its Berry validity window it is **HYPER_RIGID, z = −9.10**\" (EPISTEMIC_STATE.md:1352-1353)",
    substrate="Riemann ζ zeros (Odlyzko); LMFDB 87 elliptic-curve L-functions; Dirichlet L-functions q ≤ 149 (630 characters); primes ≤ 10⁶; twin primes ≤ 10⁷",
    statistic_stated="KS_GUE_q, rep_int_q (Engine: NNS); bulk GUE / edge separation by root number; conductor-normalised γ₁ Sp/U separation; σ̂",
    cites=["arithmetic_toolkit._classify", "gate_census/GATE_CENSUS.md", "best_ks", "ks_crit_01", "fit_rejected"],
    notes="Relies on calibrator/classifier argmin over {Poisson, GOE, GUE} with no rejection region: 7/7 non-member inputs labelled confidently, perfect clock reads GUE at 15× KS critical value, 754 banked classifications fit no better than a known non-member. ζ / L-function marginal numbers 'trace and stand'. σ̂ primes 0.048 [0.023, 0.073]; twin primes 0.093 [0.068, 0.118]. Novel arithmetic-side measurements: 'still no'.")

row(cid="PHYSBIO_FIRSTPASS_CLASSIFICATIONS", source=S(1357, 1368),
    text="The tool classifies these test inputs as expected: - USGS earthquake catalog M ≥ 4.5: Poisson-clustered (mass<0.3 = 0.33), consistent with ETAS aftershock dynamics. - Adamatzky fungal mycelium spike pool (1,470 events): super-Poissonian (mass<0.3 = 0.65) on the dataset tested. - Solar X-ray flares (NOAA GOES, M+ class): Poisson-clustered. - Binance BTCUSDT trade timing (one trading day): essentially random (BL quadrant).",
    legacy_status="single-dataset classifications; ⚠ INVERTED / RELABELLED (2026-07-12 estimator-provenance audit, folded in 2026-08-31)",
    kind="bounded", standing=True,
    downgrade="The `BL` label used above is **retired** and two of these reads are **inverted** … the fungal pool is 194/194 exact-0 and solar flares 191/191 exact-0 on the censored repulsion axis — which the validated detector reads as **CLUSTERING DETECTIONS**, not \"Poisson noise\"; Binance is **0/185** exact-0, i.e. the one substrate here with **genuine weak repulsion**, not \"essentially random\". (EPISTEMIC_STATE.md:1369-1374); \"should be read as findings about the specific datasets tested rather than as findings about those domains broadly\" (EPISTEMIC_STATE.md:1377-1379)",
    substrate="USGS earthquakes M ≥ 4.5; Adamatzky fungal mycelium spikes; NOAA GOES solar X-ray flares M+; Binance BTCUSDT trade timing",
    statistic_stated="mass<0.3; quadrant label (BL); box: exact-0 counts on the censored repulsion axis",
    cites=["§7.ter.4", "§7.ter.18", "ESTIMATOR_CLAIM_PROVENANCE.md"],
    notes="Kept as one unit (one ### heading) but per-item standing differs: earthquake 'unaffected in direction'; solar (and fungal) re-read as clustering detections; Binance re-read as genuine weak repulsion. The box says 'two of these reads are inverted' without naming which two — likely solar ('Poisson-clustered'→clustering detection) and Binance ('random'→weak repulsion); fungal 'super-Poissonian' is consistent with clustering. Tracer should consider splitting.")

row(cid="EEG_THETA_ZEROCROSSINGS", source=S(1383, 1389),
    text="PhysioNet EEGMMIDB 32-subject cohort gave mass<0.3 ≈ 0.001 (Wigner-class reading), but this was diagnosed as a **bandpass filter artifact** rather than a property of the underlying neural signal: the zero-crossing extractor on bandpass-filtered noise produces the same signature. **Outcome:** retracted, classified as an extractor artifact.",
    legacy_status="falsified; retracted, classified as an extractor artifact",
    kind="finding", standing=False,
    standing_reason="heading \"EEG θ-band zero-crossings — falsified\" (EPISTEMIC_STATE.md:1383); \"**Outcome:** retracted, classified as an extractor artifact.\" (EPISTEMIC_STATE.md:1389)",
    substrate="PhysioNet EEGMMIDB 32-subject EEG, θ-band zero-crossings",
    statistic_stated="mass<0.3",
    cites=["§7.ter.6"],
    notes="Non-standing as a finding; its surviving content is the extractor-artifact diagnosis, cited as 'the canonical worked example of the capability-vs-application gap' (see CAPABILITY_APPLICATION_GAP).")

row(cid="LLM_CASCADE", source=S(1393, 1398),
    text="After three rounds of diagnosis (§7.ter.19 through §7.ter.23), **no measurement remains that can be attributed to the model rather than to the extraction methodology**. Retracted claims: LLM residual-stream Wigner-class, cross-architecture σ̂ invariance, LLM-primes parameter-space neighbourhood within BR_artifact, two distinct LLM attention-dynamics families, Wigner-class attention dynamics on three by-construction extractors",
    legacy_status="fully retracted",
    kind="finding", standing=False,
    standing_reason="heading \"LLM cascade — fully retracted\" (EPISTEMIC_STATE.md:1393); \"Retracted claims: LLM residual-stream Wigner-class, …\" (EPISTEMIC_STATE.md:1400-1401)",
    downgrade="The negative result is bounded: it applies only to extraction-via-the-tested-mechanisms; it does not address RMT analysis of LLM weight matrices (Staats 2024; Martin & Mahoney 2018–2024). (EPISTEMIC_STATE.md:1405-1408)",
    substrate="transformer residual-stream activations and attention dynamics (Qwen 2.5 3B, Phi-3-mini-4k-instruct, TinyLlama 1.1B, Mistral 7B v0.1); eight extractor mechanisms",
    statistic_stated="rep_int_q (attention_target_jumps: Qwen 0.70 vs Phi-3 0.35)",
    cites=["§7.ter.19", "§7.ter.23", "Phase 12", "attention_target_jumps"],
    notes="This is the retraction of the brief's named 'LLM residual-stream Wigner GUE' result. Retracted list also includes 'empirical validation of the Planat 2026 lock-in-phase prediction via Phase 12'. attention_target_jumps output is architecture-discriminating but reflects argmax-sequence autocorrelation, not a universality-class finding. The bounded negative ('no measurement remains…') is itself the standing content.")

row(cid="PHASE20_BGP_POC", source=S(1415),
    text="Cascade trajectory and topology-aware analysis on BGP route-event timing produced PoC-level classifications that have not been extended. See BGP_NEXT_STEPS.md. **Status: exploratory.**",
    legacy_status="Status: exploratory.",
    kind="bounded", standing=True,
    substrate="BGP route-event timing",
    statistic_stated="none stated",
    cites=["Phase 20", "BGP_NEXT_STEPS.md"],
    notes="")

row(cid="PHASE21_23_26_GRB_POC", source=S(1421),
    text="GRB 230307A is now bounded as described in the negative-elimination section. Phase 21's broader GRB PoC framework remains exploratory beyond the Chen-2025 909 Hz claim, which was substantively failed.",
    legacy_status="exploratory",
    kind="bounded", standing=True,
    substrate="GRB timing (GRB 230307A and broader GRB PoC)",
    statistic_stated="none stated",
    cites=["Phase 21", "Phase 23", "Phase 26"],
    notes="Points to QPO_909HZ for the 909 Hz substantive fail.")

row(cid="PLANAT_SCOPE", source=S(1427),
    text="The framework's analytical content is Planat's; ARS implements that framework as software. The toolkit does not extend Planat 2002–2026 analytically. The Phase 12 lock-in-phase prediction perturbation sweep ran cleanly but the Wigner-class baseline it was tested against was retracted, so Phase 12 is no longer interpretable as a Planat-prediction test.",
    legacy_status="unlabelled",
    kind="bounded", standing=True,
    downgrade="so Phase 12 is no longer interpretable as a Planat-prediction test. (EPISTEMIC_STATE.md:1433-1434)",
    substrate="Planat number-theoretic framework (ARS implementation); Phase 12 LLM lock-in-phase sweep",
    statistic_stated="none stated",
    cites=["Phase 12"],
    notes="Scope statement stands; the Phase 12 Planat-prediction test is non-interpretable because its Wigner-class baseline (LLM_CASCADE) was retracted.")

KEYS = ["cid", "text", "source", "legacy_status", "kind", "standing", "standing_reason", "downgrade", "substrate", "statistic_stated", "cites", "notes"]
KINDS = {"finding", "mechanism", "negative", "method", "instrument", "bounded"}
bad = 0
cids = set()
for r in R:
    assert r["cid"] not in cids, r["cid"]; cids.add(r["cid"])
    assert r["kind"] in KINDS
    if len(r["text"]) > 500:
        print("TOO LONG", r["cid"], len(r["text"])); bad += 1
    for frag in r["text"].split("…"):
        f = re.sub(r"\s+", " ", frag).strip()
        if f and f not in norm:
            print("NOT VERBATIM", r["cid"], repr(f[:120])); bad += 1
    if not r["standing"]:
        assert r["standing_reason"]
if bad:
    sys.exit(1)
with open(OUT, "w", encoding="utf-8") as fh:
    for r in R:
        fh.write(json.dumps({k: r[k] for k in KEYS}, ensure_ascii=False) + "\n")
print(len(R), "rows written")
print(", ".join(r["cid"] for r in R))

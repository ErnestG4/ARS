import json, re, sys

SRC = "/home/combust/fmexplorer/ARS_legacy_main/EPISTEMIC_STATE.md"
OUT = sys.argv[1]
LO, HI = 1438, 2608
lines = open(SRC, encoding="utf-8").read().split("\n")
norm = ""
off = {}
for n in range(LO, HI + 1):
    s = re.sub(r"\s+", " ", lines[n - 1].strip())
    off[n] = len(norm)
    if s:
        norm += s + " "
norm_end = len(norm)


def Q(line, start, end=None):
    """Verbatim (whitespace-normalised) quote starting at `start` on/after `line`, through `end`."""
    i = norm.find(start, off[max(LO, line - 2)])
    if i < 0 or (line + 1 <= HI and i > off.get(line + 4, norm_end)):
        raise SystemExit(f"start not found near {line}: {start!r}")
    if end is None:
        return start
    j = norm.find(end, i)
    if j < 0:
        raise SystemExit(f"end not found after {line}: {end!r}")
    return norm[i:j + len(end)]


def T(*parts):
    return " … ".join(Q(*p) for p in parts)


def D(line, start, end=None):
    return f'"{Q(line, start, end)}" (EPISTEMIC_STATE.md:{line})'


def S(*ls):
    return "; ".join(f"EPISTEMIC_STATE.md:{l}" for l in ls)


rows = []


def R(cid, src, text, status, kind, substrate, stat, cites, notes, standing=True,
      reason=None, downgrade=None):
    r = dict(cid=cid, text=text, source=src, legacy_status=status, kind=kind,
             standing=standing)
    if not standing:
        r["standing_reason"] = reason
    r.update(downgrade=downgrade, substrate=substrate, statistic_stated=stat,
             cites=cites, notes=notes)
    rows.append(r)


PRE = ("## preamble of an arc section that DOES have ### children; outside the strict one-unit-per-### rule, "
       "included for exhaustiveness (session may drop). ")

# ---------------- Arithmetic-spectral arc ----------------
R("ARITH_ARC_HONEST_HEADLINE", S(1438, 1440),
  T((1440, "**Honest headline.** The arithmetic-side arc produced **no substantive arithmetic discovery**.",
     "Nothing here is \"locked-positive.\"")),
  "Honest headline", "negative", "arithmetic substrates (Phases 34a–34f)", "none stated",
  ["Phases 34a–34f"], PRE + "Arc-level summary verdict over 34a–34f.")

R("P34AD_ARITH_ORTHOGONAL_SURVEY", S(1448),
  T((1450, "**Mertens / Liouville sign-changes (34a/b):** `NULL_IN_ORTHOGONAL_CHANNELS` beyond the support / random-walk null."),
    (1454, "**ζ / Dirichlet / EC L-zeros (34c):** 5/6 `NULL_BEYOND_RMT`; EC root-minus q=17 `AMBIGUOUS`"),
    (1457, "**Gaussian / Eisenstein prime angles (34d):** `RW_SHAPE_CONFIRMED_AT_FINITE_X`", "prime-angle variance shape,")),
  "NULL_IN_ORTHOGONAL_CHANNELS; NULL_BEYOND_RMT; AMBIGUOUS; RW_SHAPE_CONFIRMED_AT_FINITE_X; METHODOLOGICAL_CONSISTENCY",
  "negative",
  "Mertens/Liouville sign-changes; ζ/Dirichlet/EC L-zeros; Gaussian/Eisenstein prime angles (X=10⁸)",
  "RF + p-adic v4 / NNS orthogonal channels; dual-layer cross-phase; Rudnick-Waxman prime-angle variance shape (σ²(K,X)); BL-bulk",
  ["34a", "34b", "34c", "34d", "§7.ter.22", "RW Prop 5.3", "Rudnick-Waxman 2019"],
  "One ### unit holding four bullets: three substrate verdicts plus a 'Disciplines added (durable)' bullet "
  "(support-set-respecting nulls; right-null-is-substrate-specific; false-positive-equivalence-class typology; "
  "seed-replicate-near-boundary; bulk-vs-global-moment readout; stride-decimation destroys prime-angle structure). "
  "Notes in text: 'an earlier TR was a §7.ter.22 threshold artifact' (34d); 'Cross-phase = METHODOLOGICAL_CONSISTENCY, "
  "not \"convergent null.\"'; Mertens/Liouville dual-layer 'PARALLEL_SIGNAL@wrong-null + PARALLEL_NULL@right-null'. "
  "EC q=17 AMBIGUOUS attributed to a pooled-substrate right-null methodology gap.")

R("P34E_SARNAK_ANOMALY_REPLICATED", S(1473, 1475),
  T((1475, "`SARNAK_ANOMALY_REPLICATED_AT_GAMMA0_N_SQUAREFREE` across 6 squarefree levels",
     "**Instrument-validation, not discovery** (the Sarnak anomaly is 30+ yr lit-confirmed).")),
  "REPLICATED; SARNAK_ANOMALY_REPLICATED_AT_GAMMA0_N_SQUAREFREE", "instrument",
  "Γ₀(N) Maass forms, squarefree levels {91,95,85,77,93,87}",
  "bulk-Δ NNS BL on all 6 in 20/20 subsample seeds; corrected Berry-Robnik ρ_GOE ≈ 0.126; Sato-Tate semicircular KS p 0.22–0.77",
  ["34e", "phase34f synthetic-validation harness", "§7.ter.57", "Test-2"],
  "Berry-Robnik fitter bug caught (un-normalised PDF → pure Poisson fitted ρ≈0.44) and Test-2 numbers retroactively "
  "amended ('conclusion strengthened, not weakened'). N=1 SL(2,ℤ) trivial level pending LMFDB access.",
  downgrade=D(1479, "**Instrument-validation, not discovery**"))

R("P34FG_E_BIANCHI_PIPELINES", S(1486),
  T((1488, "3-D Bianchi Weyl-unfolding pipeline", "synthetic-validated (6/6 gates)"),
    (1493, "Substantive bulk-NNS is **DATA_ACQUISITION_BLOCKED** on both:", "no underpowered result was fabricated.")),
  "VALIDATED_READY_TO_FIRE; substantive DATA_ACQUISITION_BLOCKED", "instrument",
  "3-D Bianchi: Picard (34f-G) and Bianchi-Z[ω] (34f-E) Maass spectra (pipelines only; no data)",
  "6/6 synthetic-validation gates; Humbert-direct volumes self-test vs Then-2003 Picard anchor",
  ["34f-G", "34f-E", "Then 2003"],
  "Asymmetric-label discipline: 34f-E is 'first-measurement' leg, never 'replication'. Blocked: Then 2003's 13,950 "
  "Picard eigenvalues unpublished; no accessible Z[ω] Maass dataset.")

R("BCGNT2025_PROVEN_THEOREM_TIER", S(1499),
  T((1501, "Boxer–Calegari–Gee–Newton–Thorne 2025 proves Ramanujan + Sato-Tate **unconditionally**",
     "substrate (definitional;"),
    (1505, "Added a **third asymmetric-label tier to METHODS §1 — proven-theorem calibration**")),
  "unlabelled", "method", "cohomological Bianchi forms over CM fields (vs non-cohomological Bianchi-Maass)",
  "none stated (literature lock)", ["BCGNT-2025", "METHODS §1", "§B.4"],
  "Adds third asymmetric-label tier 'proven-theorem calibration' to METHODS §1; scope: does NOT cover the "
  "Bianchi-Maass substrate.")

R("P34F_COHOMOLOGICAL_H_SATO_TATE", S(1512, 1520),
  T((1520, "**Verdict (corrected, the original `METHODOLOGY_VALIDATED_AT_FINITE_P` RETRACTED): "
           "`COHOMOLOGICAL_H_SATO_TATE_CONSISTENT_TO_FINITE_PRIME_DEPTH_DISCREPANCY`.**",
     "**effective-Sato-Tate finite-prime-depth discrepancy**"),
    (1533, "**floor-level validation is not achieved and not achievable at this corpus depth**."),
    (1535, "Instrument-validation, bounded as stated; **not** a discovery; **does not touch the Q(√−3) Δ-closer**.")),
  "COHOMOLOGICAL_H_SATO_TATE_CONSISTENT_TO_FINITE_PRIME_DEPTH_DISCREPANCY (AMENDED)", "bounded",
  "Cremona bianchi-data newforms: 40,030 Q(i) + 42,343 Q(√−3) cohomological Bianchi forms",
  "KS vs semicircular judged as KS/(0.8687/√n) vs per-form prime depth; depth-sufficient (≥800 primes/form) ~1.4–3× n-floor; bulk (~100 primes/form) ~12–78×-floor residual",
  ["34f-cohomological-H", "Cremona `bianchi-data` `newforms/`", "§6 engine", "§4 decode", "§7.ter.57", "§7", "BCGNT"],
  "Original verdict METHODOLOGY_VALIDATED_AT_FINITE_P RETRACTED (line 1520) and replaced. Chen-2019/RW attribution "
  "called a misattribution (Thorner / Murty–Sinha instead). CM stratum = one-sided discrimination control only. "
  "Same ### holds the 'load-bearing methodological output (§7.ter.57 sharpening)' at line 1538: statistic only "
  "interpretable vs its own sample-size/regime floor; four instrument-regime errors caught within this cell.",
  downgrade=D(1533, "**floor-level validation is not achieved and not achievable at this corpus depth**"))

R("QSQRT3_DELTA_CLOSER_BLOCKED", S(1553, 1555),
  T((1555, "The substantive Q(√−3) three-coordinate joint statement (§D.4) remains **34f-E-Δ-Maass-data-acquisition-blocked**.",
     "only 34f-E-Δ blocks closure.")),
  "STILL BLOCKED", "bounded", "Q(√−3): Bianchi-Maass Δ, 34d-E angles, 34c χ₋₃ zeros",
  "none stated", ["§D.4", "34f-E-Δ", "34d-E", "34c χ₋₃"],
  "Blocked on data acquisition; cohomological-H explicitly does not advance it.")

R("ARITH_OPEN_FRONTIER", S(1561, 1563),
  T((1563, "**Phase 35 — Almost-Mathieu / quasi-periodic-Schrödinger arc** (queued, design-settled, not briefed).",
     "(nothing novel to find on AM spacing statistics)."),
    (1577, "the arithmetic arc has essentially no \"locked-positive\" entries to slot there, which is itself the honest signal.")),
  "queued, design-settled, not briefed", "method", "Almost-Mathieu operator (planned); Picard/Z[ω]/SL(2,ℤ) Maass (blocked)",
  "none stated", ["Phase 35", "35a", "35b", "35c", "[[phase35_am_arc_design]]", "Then 2003"],
  "### 'Open frontier' — forward plan + data blocks + EPISTEMIC_STATE refresh discipline; no measured result.")

# ---------------- Open questions preamble (has a ### child) ----------------
R("P32A_STIMULUS_CONTENT_RULED_OUT", S(1583, 1591),
  T((1591, "**Phase 32a ruled out stimulus content as the load-bearing axis** (pvc-11 natural-movie per-window p=7 is null at mean z = −0.253, 0/10 windows z>2, against Allen's +3.49 / 19/30).")),
  "unlabelled", "negative", "pvc-11 anesthetised macaque V1 natural-movie vs Allen awake mouse V1",
  "per-window p=7 enrichment z (mean z −0.253, 0/10 windows z>2 vs Allen +3.49, 19/30)",
  ["Phase 32a", "pvc-11", "natural_movie_one"],
  PRE + "Species and state remain confounded (line 1594). Same result labelled PER_WINDOW_SUBSTRATE_CONSISTENT at line 1751 (§7.ter.41). "
  "The p=7 cross-substrate framing depends on p-adic p=7; memory notes p = 7 is withdrawn elsewhere — not stated in this range.")

R("P32C_AWAKE_MACAQUE_DATA_PATHWAY", S(1597, 1601, 1613),
  T((1600, "Verdict: **MIXED, leaning DATA_AVAILABLE_BUT_INCOMPATIBLE for bounded-effort ingestion.**"),
    (1613, "The substrate-vs-state confound is **DATA_PATHWAY_BOUNDED**", "does not currently exist.\"")),
  "MIXED, leaning DATA_AVAILABLE_BUT_INCOMPATIBLE; DATA_PATHWAY_BOUNDED", "bounded",
  "public awake macaque V1 datasets (Chen 2022, TVSD/Papale 2024, Cadena 2019, Coen-Cagli 2015, CRCNS pvc-5)",
  "none (data-pathway audit; criteria: spike-sorted single units, ≥ ~30 V1 units/session, comparable conditions)",
  ["Phase 32c", "§7.ter.19", "§7.ter.43", "CRCNS pvc-5", "Chu et al. 2014"],
  PRE + "Four forward options; 'Option 3 is the cheapest next step (~1 hour of paper reading) and is currently pending.' "
  "Restated at line 1756.")

R("P32A_P2_SUBSTRATE_SHARED", S(1630),
  T((1630, "**A secondary observation from Phase 32a:** the cross-substrate axis is prime-specific, not presence-vs-absence",
     "p=2 is substrate-shared.")),
  "unlabelled (PER_WINDOW_STATIONARY cited for one recording)", "finding",
  "pvc-11 (natural-movie, monkey2_gratings_movie) and Allen V1",
  "per-window p=2 enrichment z (pvc-11 +2.53, +5.15; Allen +7.92)", ["Phase 32a", "monkey2_gratings_movie"],
  PRE)

R("P32B_SESSION_INDEPENDENT_AXES", S(1640),
  T((1640, "**Phase 32b ran the cross- engine correlation discipline on Allen at session aggregate (n = 6 sessions): ρ = −0.086, INDEPENDENT_AXES.**")),
  "INDEPENDENT_AXES", "finding", "Allen V1, n = 6 sessions",
  "cross-engine correlation ρ = −0.086 (F1/F0 substrate-systematic vs p-adic substrate-systematic) at session aggregate",
  ["Phase 32b", "§7.ter.42"],
  PRE + "The WITHDRAWN-PENDING-RERUN bracket at line 1648 is attached to the per-cell follow-up sentence, not this session-aggregate one (reader's reading; tracer should confirm). Restated at line 1752.")

R("P32B_PERCELL_BOTH_ORTHOGONAL", S(1642, 1648),
  T((1642, "**Phase 32b per-cell decomposition follow-up (2026-05-12) ran the within-session per-cell regression discipline on n = 465 H1∩ARS Allen cells: BOTH_ORTHOGONAL",
     "raw per-cell properties (R²=0.150).**"),
    (1648, "[WITHDRAWN-PENDING-RERUN", "INDETERMINATE on repair;")),
  "BOTH_ORTHOGONAL; WITHDRAWN-PENDING-RERUN", "finding", "Allen V1, n = 465 H1∩ARS cells",
  "per-cell regression R² (p=7 on FA-nmo 0.113, raw 0.045; rep_med on FA-drift 0.113, raw 0.150)",
  ["Phase 32b", "Phase 38", "§7.ter.50"],
  PRE + "Restated at line 1754 with 'secondary substrate-specific ks_gue_med decomposability finding'.",
  standing=False, reason='"[WITHDRAWN-PENDING-RERUN — the 32b per-cell estimator leaks surrogates and the verdicts grade INDETERMINATE on repair" (EPISTEMIC_STATE.md:1648)')

R("V1_PUB_FRAMING_TWO_INDEPENDENT_FINDINGS", S(1657),
  T((1657, "The publication framing is **two independent findings, each on a novel axis** — substrate differs on at least three FA-independent axes",
     "novel at per-cell resolution.")),
  "unlabelled", "finding", "Allen V1 / pvc-11 V1",
  "H1 OSI-ks_gue_med, F1/F0-rep_med, per-window p=7 (FA-independence)", ["H1", "F1/F0", "rep_med"],
  PRE + "Rests partly on the 32b per-cell result that line 1648 marks WITHDRAWN-PENDING-RERUN; text itself not marked withdrawn.")

R("NONSTATIONARY_RATE_CAPABILITY_UNCERTAIN", S(1703),
  T((1703, "The per-cell rate-regime structure of ARS classification on non-stationary signals (GRB Phase 26) is **a structural-decision question, not a per-finding question**"),
    (1707, "surrogate reproduces most of the TR signal at per-cell rate"),
    (1710, "Until it is, **every non-stationary-rate application is in capability-uncertain territory**")),
  "unlabelled", "bounded", "non-stationary-rate inputs (GRB, BGP, earthquakes, solar flares, Binance microstructure)",
  "lightcurve-modulated Poisson surrogate reproduces most of the TR signal at per-cell rate",
  ["Phase 26", "Phase 31b", "§7.ter.4", "§7.ter.18", "GRB 230307A"],
  PRE + "Open structural decision (a) ninth discipline vs (b) bound to stationary inputs. Other paragraphs of this ## preamble "
  "(OSI/DSI/ks_gue_med triangle, §7.ter.10 band-invariance, reach-out meta-question, rate-stratified back-application backlog) "
  "are open questions and were not unitised.")

R("V1_SIDE_CLOSURE_STATUS", S(1737, 1746),
  T((1746, "The V1 substrate-side has reached closure on what bounded-effort public data permits."),
    (1747, "**Closed (this consolidation window):** Phase 28 spatial-scale at <300 µm on Allen NP (SPATIAL-SCALE-DEPENDENT,"),
    (1757, "**Outstanding at the bounded-effort level:**", "for the cross-substrate p=7 asymmetry,")),
  "Closed (this consolidation window); DATA_PATHWAY_BOUNDED", "bounded",
  "V1: Allen NP, pvc-11, awake-macaque public data",
  "none new (restates SPATIAL-SCALE-DEPENDENT, PER_WINDOW_SUBSTRATE_CONSISTENT, INDEPENDENT_AXES, BOTH_ORTHOGONAL, DATA_PATHWAY_BOUNDED)",
  ["Phase 28", "Phase 32a", "Phase 32b", "Phase 32c", "Phase 33a", "Phase 33b", "Phase 33c", "Phase 38",
   "§7.ter.40", "§7.ter.41", "§7.ter.42", "§7.ter.43", "§7.ter.50", "PSRCHIVE/PRESTO", "CMSSW"],
  "Roll-up ###. Includes Phase 28 spatial-scale <300 µm on Allen NP SPATIAL-SCALE-DEPENDENT ('local bin LEAST TR-structured'). "
  "Per-cell 32b items WITHDRAWN-PENDING-RERUN per 2026-08-31 note.",
  downgrade=D(1739, "[2026-08-31 note: \"closure\" is dated", "WITHDRAWN-PENDING-RERUN per the Phase 38 box.]"))

# ---------------- Phase 36 ----------------
P36 = ["phase36/"]
R("P36_NOT_SPECTRALLY_SEPARABLE_DEFINED", S(1788, 1792),
  T((1792, "New vocabulary: **`NOT-SPECTRALLY-SEPARABLE`**", "not the substrate.")),
  "NOT-SPECTRALLY-SEPARABLE (vocabulary)", "method", "torus-breakdown transitions (discrete-map calibrators)",
  "none (definition)", ["transition_diagnostic", "Phase 36"],
  "Verdict-label definition; section header says '(2026-05-31, in progress)'.")

R("P36_TRACK0_REGRESSION_PASS", S(1797),
  T((1797, "**Track 0 regression gate — PASS.** All 5 banked verdicts reproduce bit-exact (deterministic AM leg)"),
    (1799, "NUANCE banked: the 35b auto-verdict is literally `UNRESOLVED`;", "and says so")),
  "PASS; NFP_NO_FLIP_REPRODUCED", "instrument", "Almost-Mathieu (AM) leg, logistic + MG",
  "bit-exact reproduction of 5 banked verdicts (IDS-leg ratio-free, zoo-gap 56× sub/sup contrast, 35b no-FP, sensitivity floor N≳5×10⁴, logistic+MG loci)",
  ["phase36/track0_regression.{py,md}", "35b"],
  "'VALIDATED' for 35b = human-adjudicated NO-FALSE-POSITIVE; sub-quadrant sensitivity certified separately (item 4).",
  downgrade=D(1799, "the 35b auto-verdict is literally `UNRESOLVED`; \"VALIDATED\" = human-adjudicated NO-FALSE-POSITIVE (no quadrant flip)"))

R("P36_TRACK11_CHIALVO", S(1804, 1844),
  T((1804, "**Track 1.1 Chialvo calibrator — `FAILED — NOT-SPECTRALLY-SEPARABLE` (refined; banked).**"),
    (1806, "But the torus→chaos transition is NOT robustly legible on `joint_q_profile`"),
    (1811, "The out-of-sample guard converted a would-be false `DETECTED` into an honest negative.")),
  "FAILED — NOT-SPECTRALLY-SEPARABLE (refined; banked)", "negative", "Chialvo map (b=0.45,k=0.06; oos slice b=0.35,k=0.08)",
  "joint_q_profile quadrant on spike-timing, IEI|Δx|, |Δpeak-amplitude| (rep_med 0.046→0.342 in-sample; oos sep −0.067)",
  ["phase36/TRACK1_1_CHIALVO_FINDINGS.md", "joint_q_profile", "Track 1.1", "Track-4"],
  "Later in the same ## (line 1843) 'This CORRECTS Track 1.1' — verdict re-read as AXIS-INCOMPLETE; honest verdict NOT-REPULSION-SEPARABLE but CLUSTERING-AXIS-DETECTABLE. Word used is 'CORRECTS', not superseded/withdrawn.",
  downgrade=D(1843, "This CORRECTS Track 1.1: its `FAILED / NOT-SPECTRALLY-SEPARABLE` was AXIS-INCOMPLETE (repulsion-axis only); honest verdict `NOT-REPULSION-SEPARABLE` but CLUSTERING-AXIS-DETECTABLE."))

R("P36_TRACK14_KANEKO_GCM", S(1818),
  T((1818, "**Track 1.4 Kaneko GCM — REOPENED as a positive-capable generalization test; verdict two-sided `REPULSION-AXIS-BLIND_CLASS-WIDE / CLUSTERING-AXIS-SEPARATES_OOS`.**"),
    (1823, "**repulsion axis (rep_med) FLAT at 0/BL across the whole transition — blind**"),
    (1828, "**clustering axis (CV/mass<τ) SEPARATES robustly** (in-sample +36.95, oos +25.89; mass<.3 0.30→0.9997)"),
    (1830, "Mechanism = the collective transition is a CLUSTERING transition (Poisson→super-clustered), not a repulsion one")),
  "REPULSION-AXIS-BLIND_CLASS-WIDE / CLUSTERING-AXIS-SEPARATES_OOS", "finding",
  "Kaneko globally-coupled circle maps (N=1500, K=1.0), snapshot spatial NNS",
  "rep_med (repulsion axis); CV / mass<τ (clustering axis), in-sample and out-of-sample; sync order parameter R marks regimes",
  ["phase36/TRACK1_4_KANEKO_FINDINGS.md", "Track 1.4", "Phase 30", "I_rep"],
  "FLAGGED 2026-08-31 on the repulsion-axis half; clustering half not flagged. Forced-HH + BGKM still deferred.",
  downgrade=D(1824, "[FLAGGED 2026-08-31: \"FLAT at 0/BL\" is a reading of the censored-at-null `I_rep`",
               "blindness is not established by a floored value]"))

R("P36_UNIFYING_TAXONOMY", S(1835),
  T((1835, "**Phase-36 UNIFYING TAXONOMY (earned by Track 1.4).** \"Quasiperiodicity↔chaos / torus-breakdown\" is NOT one ARS-class; it splits by which axis reads it:"),
    (1840, "**Cross-check DONE:** Chialvo re-read on the clustering axis", "taxonomy CONFIRMED, two members.")),
  "taxonomy CONFIRMED", "mechanism", "AM metal-insulator (Track 4); Chialvo; Kaneko",
  "repulsion/rigidity axis (W1δ) vs clustering axis (mass<τ/CV); Chialvo CV of |Δpeak-amp| +0.196 in-sample / +0.124 oos",
  ["Track 1.4", "Track 4", "Track 1.1", "F2"],
  "RIGIDITY-type vs CLUSTERING-type split; includes correction of Track 1.1 (see P36_TRACK11_CHIALVO).")

R("P36_TRACK31_PVC11_DEFERRED", S(1846),
  Q(1846, "**Track 3.1 pvc-11 — deferred**", "via event-spectral readout)."),
  "deferred", "bounded", "pvc-11", "none", ["Track 3.1", "Track-1"],
  "Status line; not a measured result. 'deferred' is not one of the non-standing words.")

R("P36_TRACK4_CONTINUOUS_FRONTEND", S(1848),
  T((1848, "**Track 4 continuous front-end — DONE; neither front-end PROMOTABLE, but the continuous arm demonstrably CARRIES the transition (positive falsification-gated result).**"),
    (1860, "NET: §7.ter.19 reaffirmed with positive, knob-named evidence;", "(b) O(N) spectral-weights to escape the α-confound.")),
  "DONE; neither front-end PROMOTABLE", "finding", "Almost-Mathieu operator (metal vs insulator), synthetic",
  "φ(t) bridge |φ| late/early 0.08 metal → 0.99 insulator; W1δ (F1, F2)",
  ["phase36/TRACK4_FINDINGS.md", "§7.ter.19", "Track 4"], "'No real continuous data run.' F1/F2 tags split into separate rows.")

R("P36_TRACK4_F1_HILBERT", S(1850, 1856),
  T((1850, "**F1** (Hilbert phase on wavepacket return amplitude → rotation-number NNS): at pinned α=0 gives a MONOTONE λ-bracket signal",
     "band-robust"),
    (1853, "BUT not α-robust at N=2584", "the inherited phase-knob confound;"),
    (1855, "Tag `CARRIES_TRANSITION_α-CONFOUND-UNRESOLVABLE_AT_REACHABLE_N`;")),
  "CARRIES_TRANSITION_α-CONFOUND-UNRESOLVABLE_AT_REACHABLE_N", "bounded", "Almost-Mathieu operator, N=2584",
  "W1δ 0.097→0.001 metal→insulator at α=0; sep −0.096 at α=0, ≈0 at α=0.13/0.27",
  ["Track 4", "F1"],
  "The 'UNRESOLVABLE_AT_REACHABLE_N' part is overtaken by the Lanczos follow-up at line 1865 (new tag "
  "α-CONFOUND_INTRINSIC_N-CONVERGED_NOT_PROMOTABLE); text says 'F1 blocker RESOLVED', not 'superseded'.")

R("P36_TRACK4_F2_KDE", S(1857, 1860),
  T((1857, "**F2** (KDE-DOS → IDS-unfold): separates robustly", "Tag `SEPARATES_ROBUST_BUT_NO_FLOOR`.")),
  "SEPARATES_ROBUST_BUT_NO_FLOOR", "bounded", "Almost-Mathieu operator", "insul−metal +0.35 across all bandwidths; metal W1δ 0.48–1.0 vs banked floor ≈0.005",
  ["Track 4", "F2"], "Followed up by KPM at line 1880.")

R("P36_LANCZOS_LOCAL_MEASURE_GATE", S(1865, 1867),
  T((1865, "**Track 4 FOLLOW-UP (Lanczos O(N) local measure) — F1 blocker RESOLVED definitively (answered, not punted).**"),
    (1867, "Calibrator gate PASSED ([[synthetic_validate_fitters]]):", "did NOT forge a false floor.")),
  "Calibrator gate PASSED", "instrument", "Almost-Mathieu operator, N=1200 / 8000",
  "bit-exact reproduction of exact φ(t) incl. insulator FLOOR (0.00135) at N=1200; convergence at m=1500, N=8000",
  ["phase36/lanczos_local_measure.py", "[[synthetic_validate_fitters]]"], "")

R("P36_TRACK4_F1_ALPHA_INTRINSIC", S(1870, 1875),
  T((1870, "High-N α-resolution at N=50000, m=2000", "**α-confound PERSISTS, INTRINSIC, N-converged.**"),
    (1875, "F1 DEFINITIVELY NOT promotable. New tag `α-CONFOUND_INTRINSIC_N-CONVERGED_NOT_PROMOTABLE`."),
    (1876, "Methodological gem: the two legs respond to α DIFFERENTLY", "limit-intrinsic)")),
  "α-CONFOUND_INTRINSIC_N-CONVERGED_NOT_PROMOTABLE", "negative", "Almost-Mathieu operator, N=50000",
  "α-sweep seps [−0.096,+0.002,−0.003,−0.112], bit-identical to N=2584",
  ["phase36/lanczos_local_measure.py"], "")

R("P36_TRACK4_F2_KPM_RIGIDITY", S(1880),
  T((1880, "**Track 4 F2 RESOLVED (KPM global-DOS, phase36/kpm_dos.py) — the floor is spectral RIGIDITY, not density.**"),
    (1885, "Together ⇒ the missing floor is a RESOLUTION limit, NOT an ergodicity failure."),
    (1889, "F2 tag `ERGODIC-SEPARATES_FLOOR-IS-RIGIDITY-NOT-DENSITY`.")),
  "RESOLVED; ERGODIC-SEPARATES_FLOOR-IS-RIGIDITY-NOT-DENSITY", "mechanism", "Almost-Mathieu operator, N=1200",
  "KPM metal W1δ α-spread 0.0088 (α-invariance check PASSED); floor not recovered (M=256→4096: W1δ 1.10→1.15)",
  ["phase36/kpm_dos.py", "TRACK4_FINDINGS.md"], "")

R("P36_TRACK4_CLOSED", S(1890),
  T((1890, "**Track 4 CLOSED — both front-ends mechanism-resolved:", "it buys the separation, not the rigidity.**")),
  "CLOSED", "bounded", "Almost-Mathieu operator", "F2 separation (phase-invariant); F1 not promotable",
  ["phase36/kpm_dos.py", "TRACK4_FINDINGS.md"], "")

# ---------------- Instrument-confound + long-range arc ----------------
R("IC_ARC_APPARATUS_BUILT", S(1897, 1914),
  T((1914, "**What the arc built** (`cross_substrate/`):", "(`quadrant_marginal_test.py`).")),
  "unlabelled", "instrument", "instrument toolkit (cross-substrate)", "none stated",
  ["cross_substrate/", "instrument_confound.py", "longrange_discriminator.py", "trial_psth_unfold.py",
   "rf_decoy_battery.py", "quadrant_marginal_test.py", "RESULTS.md", "cross_substrate/PROGRESS_REPORT.md",
   "arithmetic_toolkit", "axes"],
  "Preceded by the framing paragraph 'The repo is two interwoven programs sharing one engine.' (line 1902), not unitised (no verdict).")

R("IC_NNS_CERTIFIES_MARGINAL_NOT_CLASS", S(1922),
  T((1922, "**The load-bearing finding: NNS certifies the marginal, not the class.**",
     "but separates >20× on Σ²/Δ₃.")),
  "The load-bearing finding", "instrument", "GUE vs Wigner-renewal decoy (synthetic)",
  "NNS (ks_gue / rep_med / quadrant) vs Σ²(L)/Δ₃(L); separation >20× on Σ²/Δ₃",
  ["ks_gue", "rep_med", "longrange_discriminator.py"], "")

R("IC_QUADRANT_ORDER_BLIND", S(1927),
  T((1927, "Confirmed on the deployed quadrant itself", "the quadrant is **order-blind by construction**"),
    (1930, "the RF `a_q` leg is marginal-dominated, fires on 0–20% of bands")),
  "order-blind by construction", "instrument", "zeta, primes, Allen V1, solar (real substrates)",
  "order-scramble surrogate reproduces 0.87–1.00 of per-q quadrant labels",
  ["rep_int", "a_q", "quadrant_marginal_test.py"], "")

R("IC_ZETA_HYPER_RIGID", S(1935),
  T((1935, "**Arithmetic — ζ reads HYPER_RIGID at its validity scale; L-functions stand.**",
     "lens-invariant deg 3→15."),
    (1938, "**Scope, stated in the row:** a result about *finite-N convergence at low height*, NOT about ζ asymptotically")),
  "HYPER_RIGID", "bounded", "first 2000 Riemann ζ zeros (T ≲ 2.5×10³)",
  "number variance Σ² vs finite-N GUE ensemble, z = −9.10 at Berry validity scale L = 5.99 = ln(T/2π); effect 3.6× resolution floor",
  ["lcap/RESULTS_LCAP.md", "rigidgate/RESULTS_RIGIDGATE.md", "rigidgate/SINGLE_L_CENSUS.md", "RIGID_GUE"],
  "Row history: 'confirmed at class level' → SUPERSEDED → HYPER_RIGID (line 1942); the superseded labels are prior rows, the current HYPER_RIGID stands. "
  "Also states 'The marginal (NNS) GUE result and the L-function bulk GUE + edge signatures stand untouched.'",
  downgrade=D(1938, "**Scope, stated in the row:** a result about *finite-N convergence at low height*, NOT about ζ asymptotically"))

R("ARITH_POOLED_LONGRANGE_MARGINAL_ONLY", S(1947),
  Q(1947, "long-range is MARGINAL_ONLY — pooling Poissonizes the long-range statistic", "neural no-pooling rule)."),
  "MARGINAL_ONLY", "bounded", "pooled arithmetic substrates (unspecified in fragment)", "long-range statistic (Σ²/Δ₃ implied, not stated)",
  [], "Orphan fragment: begins mid-sentence after the ζ bullet's 'See also' line (line 1947); its subject is not stated in the text — tracer should check git history for the lost lead-in (likely L-functions pooled).")

R("IC_NEURAL_MARGINAL_DOWNGRADE", S(1949),
  T((1949, "**Neural — downgraded from class to marginal.** On real neural data *both* NNS poles are marginal-only:",
     "The per-unit BL/TR quadrant is a marginal classification.")),
  "downgraded from class to marginal", "bounded", "Allen V1 (100 cells); hc-3 (57 NNS-exponential cells); ibl-port, ret-1, allen-hpf",
  "0/100 Allen V1 cells RIGID_GUE; 54/57 hc-3 NOT process-Poisson; per-cell Σ²(L=5) class certifier (refinement)",
  ["NEGATIVE_HALFLINE_CLASSES.md"],
  "Refinement 2026-07-13: 'every neural substrate is clustered' was a SHORT-RANGE verdict; ibl-port 73%, ret-1 60% Poisson-indistinguishable at long range vs hc-3 6%, allen-hpf 0%.",
  downgrade=D(1953, "[Refined 2026-07-13,", "the uniform generalisation drawn from them is not.]"))

R("IC_H1_MARGINAL_STANDS", S(1960),
  Q(1960, "**H1 specifically.** The marginal correlation (OSI↔`ks_gue`) STANDS in full."),
  "STANDS", "finding", "V1 cells (H1; Allen/pvc-11 implied)", "OSI↔ks_gue marginal correlation",
  ["H1", "ks_gue"], "Brief-named claim H1. Paired with the structural walk-back row.")

R("IC_H1_STRUCTURAL_READING_WALKED_BACK", S(1961),
  T((1961, "The structural reading is walked back: trial-PSTH external-rate unfold collapses OSI↔Σ²(clustering) +0.135→−0.077 (null)",
     "selective cells are not a special class.")),
  "walked back", "negative", "Allen V1 (100 cells)",
  "OSI↔Σ²(clustering) +0.135→−0.077 after trial-PSTH unfold; 96/100 survive stimulus removal",
  ["trial_psth_unfold.py", "H1"],
  "This row is the standing NEGATIVE (selectivity not a clustering determinant). The walked-back positive structural reading itself lives earlier in the file (H1 entry inline downgrade note). Also restated at line 1990: 'H1 has a robust marginal correlate but **no mechanism**'.")

R("IC_CROSS_DOMAIN_ENVELOPE", S(1968),
  T((1968, "**Cross-domain envelope (unchanged, reaffirmed).** ARS reads event-level timing, so any pre-aggregated published product is structurally incompatible",
     "(clustering recovered; declustering moves it Poisson-ward in the known direction).")),
  "unchanged, reaffirmed", "bounded", "NANOGrav folded TOAs, CERN NanoAOD, single-molecule; earthquakes/solar flares",
  "none stated", ["§7.ter.19"], "")

R("IC_RF_AQ_MARGINAL_DOMINATED", S(1975),
  T((1975, "**RF engine (this arc).** Indicator-mode `a_q` is marginal-dominated and needs a *zoo-calibrated* noise floor",
     "thinning preserves a strong one).")),
  "unlabelled", "instrument", "RF engine on zoo / decoys", "a_q spectrum max over ~29 bands; floor ~6",
  ["a_q", "rigid_grid_jittered", "rf_aq_marginal_dominated (memory)"], "")

R("IC_DURABLE_METHODOLOGY", S(1983),
  Q(1983, "**The durable gain is the methodology**, not any single substrate verdict:", "now standard for every NNS verdict."),
  "unlabelled", "method", "all NNS verdicts", "none", [], "")

R("IC_RECONCILIATION_H1_NO_MECHANISM", S(1988),
  T((1988, "**Reconciliation status.** `RESULTS.md` §8 has a matching subsection", "§7.ter.30 and §7.ter.34."),
    (1990, "The open scientific gap is unchanged and now sharper: H1 has a robust marginal correlate but **no mechanism**",
     "is the part the audit removed.")),
  "unlabelled", "negative", "H1 (V1)", "none", ["RESULTS.md §8", "§7.ter.30", "§7.ter.34"],
  "Followed at line 1998 by an 'End of state document' vocabulary footer although the file continues; footer not unitised.")

# ---------------- Bridge arc ----------------
R("BRIDGE_TRANSITIONS_GLUE", S(2014, 2024),
  T((2017, "No new science claims (binding anti-claim);"),
    (2024, "**The transitions glue.** Zeta window read identically through both dialects", "agree to 3 decimals on the Ginibre KAG."),
    (2027, "New calibrator capability: true Ginibre sampler", "KAG-passed)")),
  "unlabelled", "instrument", "zeta window; Ginibre ensemble; spatstat cross-check",
  "⟨r̃⟩ 0.611 / KS_GUE 0.019; pcf on sine-kernel curve to 0.064 (sealed tol 0.091); K agreement ≤1.1%; dppm KAG 3 decimals",
  ["bridge/RESULTS_BRIDGE.md", "bridge/prereg_sealed.json", "bridge/TRANSLATION_TABLE.md", "TOOLKIT.md §11",
   "bridge/ginibre_sampler.py", "bridge/gue_pcf_anchor.json", "spatstat `dppm`"], "Arc carries a binding anti-claim.")

R("BRIDGE_GLUING_IDENTITY_SNR_LAW", S(2030),
  Q(2030, "**The gluing identity (Σ² from pcf) has a measured SNR law**", "large-window disagreement is the law, not a defect."),
  "unlabelled", "method", "pcf→Σ² gluing identity", "pcf baseline-offset amplification ~(λ|B|)²/Var",
  ["TOOLKIT §11.3"], "")

R("BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE", S(2033),
  T((2033, "**B2/B3 triangulation (Gaussian-prime wedge): AGREEMENT, scale-qualified — one fact, two clauses, both required in any quotation.**",
     "(coarse-grained, bins ≥ lattice pitch, r ≳ 2:"),
    (2037, "(ii) **Below spacing scale** the pcf is **by construction** a lattice comb"),
    (2041, "Filed as observable-binding capability, not a class claim.")),
  "AGREEMENT, scale-qualified", "bounded", "Gaussian primes in a wedge (checkerboard-Z[i] sublattice)",
  "best DPP beats Poisson by 2.3% only (r ≳ 2); Thomas degenerates; pcf comb g(√2)=3.07, g(√10)=3.66",
  ["B2", "B3", "Phase 34d", "bridge/RESULTS_BRIDGE.md"],
  "Registered follow-up: comb as 2D arithmetic calibrator candidate (closed by Comb micro-arc).",
  downgrade=D(2041, "Filed as observable-binding capability, not a class claim."))

R("BRIDGE_FIX2_TWIN_SPATIAL", S(2047),
  Q(2047, "**The FIX-2 twin fires on demand in the spatial dialect:**", "the quantitative safety margin behind TOOLKIT §11.2 option 2."),
  "unlabelled", "instrument", "synthetic 4.7×-gradient point process", "K_inhom wrong-intensity +14% clustering vs ±1–2% (3-seed replicate)",
  ["TOOLKIT §11.2", "K_inhom"], "")

R("BRIDGE_STANDING_INSTRUMENT_NOTES", S(2052),
  Q(2052, "Standing instrument notes: spatstat quarantined at `bridge/.rquarantine`", "(their-atlas gap, TRANSLATION_TABLE rows 6-7)."),
  "unlabelled", "bounded", "spatstat / Gaussian-prime wedge", "none", ["bridge/.rquarantine", "dppm", "dppPowerExp", "TRANSLATION_TABLE"], "")

# ---------------- Comb ----------------
R("COMB_WEIGHTS_MATCH_SINGULAR_SERIES", S(2056, 2058),
  T((2058, "**PASS (WEIGHTS_MATCH_SINGULAR_SERIES).** The Gaussian-prime constellation comb found by Bridge B2 is now a seated calibrator:"),
    (2061, "matches the computed ℤ[i] Hardy–Littlewood singular series"),
    (2063, "zero free parameters. 12/12 mandatory classes within 3σ;")),
  "PASS (WEIGHTS_MATCH_SINGULAR_SERIES)", "instrument", "Gaussian primes, fresh wedge θ∈[0.45,0.65], norms to 5.2·10⁷",
  "empirical comb weights vs ℤ[i] Hardy–Littlewood singular series (C′_G = 0.83829544) across 19 offset classes; 12/12 within 3σ; N=50 discriminator 53.9σ",
  ["comb/RESULTS_COMB.md", "comb/prereg_sealed.json", "9eb285a", "comb/lit/", "arXiv:2001.09513", "Bridge B2"], "")

R("COMB_CALIBRATOR_TIER_SCHEMA", S(2071),
  T((2071, "**Epistemic tier (binding): CONJECTURE-BACKED-COMPUTABLE** — and the tier is now SCHEMA:",
     "honestly reclassified `zeta_first_400` as conjecture-backed — Montgomery),"),
    (2076, "Validated norm range for gp_comb: [9·10⁶, 5.184·10⁷]; outside it, extend the validation first.")),
  "CONJECTURE-BACKED-COMPUTABLE", "method", "calibrator zoo (gp_comb, zeta_first_400, poisson2d, ginibre2d)",
  "none (schema); assert_sole_anchor_allowed verified to fire",
  ["calibrator_panel.py", "CALIBRATOR_TIERS", "assert_sole_anchor_allowed()", "CALIBRATORS_2D", "gp_comb", "zeta_first_400"],
  "Retroactive reclassification of zeta_first_400 to conjecture-backed is a tier downgrade of an existing calibrator.")

# ---------------- Survey (08-15) ----------------
R("SURVEY_DESI_LRG_CLASS_MEASURED", S(2083, 2085),
  T((2085, "**CLASS_MEASURED, both slices, no flags**", "exponents agree to three digits"),
    (2091, "Anti-claim binding: no cosmology, no 3D statements, no hyperuniformity-of-universe claims either way.")),
  "CLASS_MEASURED", "finding", "DESI DR1 LRG projected 2D slices (z 0.4–0.6, 0.6–0.8)",
  "F−1 ∝ L^s over L ∈ [0.1, 0.5]°: s = 1.190 ± 0.026 and 1.190 ± 0.033; super-Poissonian 28/28 tiles",
  ["survey/RESULTS_SURVEY.md", "93ce1d7"], "Same result re-filed at line 2459 (see SURVEY_DESI_CLASS_MEASURED_FILING).",
  downgrade=D(2091, "Anti-claim binding: no cosmology, no 3D statements, no hyperuniformity-of-universe claims either way."))

R("SURVEY_MASK_SELECTION_DISCIPLINE", S(2093),
  T((2093, "The durable output is the mask-and-selection discipline, now gate-covered end to end:"),
    (2095, "mask KAG that caught a real estimator-null bias on first contact", "+4%, algebraically forced"),
    (2101, "Live checker: survey/verify_survey.py.")),
  "unlabelled", "method", "DESI DR1 LRG (mask, randoms, weights)",
  "mask KAG randoms-shot-noise bias +4%; red path F(1°)=15–19; FIX-2 powered gate ≥5σ every tile; released weights shift F up to 4.47σ",
  ["TOOLKIT §11.1", "survey/verify_survey.py"], "")

# ---------------- Holonomy pilot ----------------
HOL = ["holonomy/canonical.py", "TOOLKIT §12", "holonomy/COMMUTATOR_TABLE.md", "holonomy/verify_holonomy.py", "a583d9f"]
R("HOLONOMY_PILOT_REGISTRY", S(2103, 2105),
  Q(2105, "The measurement stack's transition orders are now measured objects with a code-enforced registry", "on the standing green board)."),
  "COMPLETE", "instrument", "ARS measurement stack (transition orders)", "none", HOL,
  "Scope (line 2146): pairwise only; no full-sequence holonomy claim.",
  downgrade=D(2146, "Scope: pairwise only; no full-sequence holonomy claim;"))

R("HOLONOMY_P1_UNFOLD_WINDOW", S(2109),
  T((2109, "**P1 unfold↔window: ORDER_RULING_REQUIRED.**"),
    (2111, "Sealed continuum law confirmed in 14/15 cells"),
    (2115, "Ruled window-then-unfold (RULED_CORRECT; bias 0.09 vs 4.85 at the resonance).", "identical class calls (ΔKS ~5e-14),")),
  "ORDER_RULING_REQUIRED; RULED_CORRECT", "method", "zeta NNS rows; ARS unfold/window stages",
  "continuum law 14/15 cells; bias 0.09 vs 4.85; ΔKS ~5e-14",
  HOL + ["compute_nns", "C1", "C2"], "Residual cell later addressed by ADD-7 (see HOLONOMY_ADD7_* rows).")

R("HOLONOMY_P2_REWEIGHT_EDGE", S(2120),
  Q(2120, "**P2 reweight↔edge: COMMUTATOR_MEASURED**", "Ruling pre-positioned for future callers: edge-then-reweight."),
  "COMMUTATOR_MEASURED; STRUCTURAL_CLEAN", "method", "ARS reweight/edge stages", "law to 4.30× ladder top (max fam-z 2.16/3.58)",
  HOL + ["C3"], "")

R("HOLONOMY_P3_WEIGHT_THIN", S(2123),
  T((2123, "**P3 weight↔thin: POINT_CHECK_CLEAN**", "materiality clean vs survey margins."),
    (2127, "§7a promotion trigger did NOT fire")),
  "POINT_CHECK_CLEAN", "method", "ARS weight/thin stages (survey-margin materiality)",
  "32 u-draw pairs, sign −1 32/32 (dcount −10,003 vs −9,991); MDD 0.0018 ≤ 0.01",
  HOL + ["A1", "A3", "§7a"], "")

R("HOLONOMY_OP1_SURROGATE_UNFOLD", S(2129),
  T((2129, "OP1 surrogate↔unfold = real non-commutation (ΔΣ²(20)=+1.15±0.23, z 4.9)."),
    (2131, "*Post-banking audit (Will, seal ADD-1..5):", "the original bare-order ruling was a load-bearing coin flip"),
    (2136, "→ ruling revised to the MATCHED_LENS invariant", "RULED_CONSISTENT-with-leg-run;")),
  "RULED_CONSISTENT-with-leg-run (MATCHED_LENS)", "method", "ARS surrogate/unfold stages", "ΔΣ²(20)=+1.15±0.23, z 4.9; z −0.32 vs −0.04",
  HOL + ["ADD-1..5", "ADD-2", "ADD-5", "§2", "§3", "RIGID_GUE"],
  "Original bare-order ruling revised (called 'a load-bearing coin flip'); ADD-2 declares NONCOMMUTING_UNPREDICTED as pre-seal lattice completion.",
  downgrade=D(2133, "the original bare-order ruling was a load-bearing coin flip"))

R("HOLONOMY_OP2_DISATTENUATE_POOL", S(2141),
  Q(2141, "OP2 disattenuate↔pool = sealed Jensen-gap formula confirmed (z 0.64), ruled disattenuate-then-pool (RULED_CORRECT)."),
  "RULED_CORRECT", "method", "ARS disattenuate/pool stages", "Jensen-gap formula z 0.64", HOL, "")

R("HOLONOMY_CENSUS_KAG", S(2143),
  Q(2143, "Census: 53/53, coverage 1.000 vs 0.9 floor, committed denominator;", "(rank-window invariance — labeled in-code)."),
  "unlabelled", "instrument", "repo transition-order sites", "census 53/53 coverage 1.000; KAG nulls non-vacuous at 1.5e-16",
  HOL + ["C4"], "")

# ---------------- Overnight 08-16 ----------------
RG = ["rigidgate/"]
R("RIGIDGATE_CHARACTERIZED", S(2152, 2156),
  T((2156, "**1. RIGID_GUE gate characterized (`rigidgate/`, sealed; discharges holonomy ADD-5).** GATE_CONFIG_DEPENDENT + BOUNDED.",
     "at 1.5σ / 0.035**;")),
  "GATE_CONFIG_DEPENDENT + BOUNDED", "instrument", "RIGID_GUE gate on calibrated decoy family (n=343, n≥1200)",
  "margin 3.6–3.8σ, false-RIGID 0.000 at n≥1200; 1.5σ / 0.035 at n=343; bands vs Mehta and renewal asymptotes 0.2–10.6%",
  RG + ["holonomy ADD-5"], "ADD-5's 1.1σ figure called a small-sample artifact, corrected then re-vindicated.")

R("RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE", S(2162),
  Q(2162, "**The larger finding is not a margin: the rule is one-sided by design, so a perfect clock (a banked zoo calibrator) earns RIGID_GUE at z=−5.09.**"),
  "unlabelled", "instrument", "perfect clock (zoo calibrator)", "RIGID_GUE z=−5.09", RG, "Proposed fix: split into RIGID_GUE (|z|≤2.5) and HYPER_RIGID (z<−2.5); moves neither banked row.")

R("RIGIDGATE_SPLIT_ZERO_SPECIFICITY_COST", S(2164, 2292),
  T((2164, "Proposed minimal fix: split the branch into RIGID_GUE (|z|≤2.5) and HYPER_RIGID (z<−2.5) — ~~zero specificity cost~~")),
  "struck / corrected (RG-ADD-10)", "instrument", "GUE ensemble vs HYPER_RIGID branch", "gue_false_hyper_rate = 0/16 (95% bound ≤0.206)",
  RG + ["RG-ADD-10"], "The split itself stands; the 'zero specificity cost' clause is the retracted claim. Honest claim: 'below ~21%'.",
  standing=False,
  reason='"**[corrected 2026-08-18, RG-ADD-10: `gue_false_hyper_rate = 0/16` bounds only at ≤0.206 at 95% confidence — the honest claim is \"below ~21%\", not zero" (EPISTEMIC_STATE.md:2164); "The \"zero specificity cost\" of the HYPER_RIGID split was retracted in-place" (EPISTEMIC_STATE.md:2292)')

R("DELTA3_GROWTH_FIX_NOT_CANDIDATE", S(2167, 2293),
  T((2167, "Two growth-based fixes measured and rejected;"),
    (2168, "NOT a candidate instrument — FP(GOE) = 14/14 = 1.00 on both levers at n = 343/1200/2000;",
     "because logarithmic growth is what they share]**")),
  "closed FINAL", "negative", "GUE vs GOE (n = 343/1200/2000)", "FP(GOE) = 14/14 = 1.00 on Δ₃ growth test",
  RG + ["967fd6d", "rigidgate/delta3_n2000_confirm.json"],
  "Earlier clause '~~is well-powered~~' is struck in the text (line 2167). Same sentence: Δ₃ 'flags ζ for a physically real reason' (ζ variance flat in L, Berry saturation 5.99 vs matched-L 40). Restated at line 2293.")

R("SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF", S(2172),
  Q(2172, "A marginal-exact permutation spoof sits inside the band with identical NNS, so single-L Σ² is not adversary-proof"),
  "unlabelled", "negative", "marginal-exact permutation spoof vs RIGID_GUE band", "single-L Σ²; NNS identical", RG,
  "Five self-corrections filed as RG-ADD-1..5, including a lattice hole in this arc's own seal.")

R("C4_WINDOW_PROJECT_MATCHED", S(2177),
  T((2177, "**2. C4 window↔project closed (holonomy ADD-6).** Prediction-first continuum law q ≈ 0.79·θ² confirmed at tiles 10/20/30;",
     "(distinct from OP1's `UNDER_RESOLVED`).")),
  "ruled MATCHED; NO_TRUTH_BY_CONSTRUCTION", "method", "ARS window/project stages (survey tiles)", "continuum law q ≈ 0.79·θ² at tiles 10/20/30",
  ["holonomy ADD-6", "C4", "§9"], "Tile-5 miss banked then shown to be a quadrature artifact of the prediction.")

R("HOLONOMY_ADD7_ATTRIBUTION_REFUTED", S(2184),
  T((2184, "**3. P1 absorption term derived and tested (holonomy ADD-7).** Parameter-free derivation, correct sign, magnitude 0.003–0.027 — and **the seal's registered attribution is refuted**:",
     "fails.")),
  "refuted (the seal's registered attribution)", "negative", "holonomy P1 residual cell", "absorption term magnitude 0.003–0.027, ~80× too small; dial-independence falsifier fails",
  ["holonomy ADD-7", "P1"], "Row records the refutation (standing negative); the refuted attribution is the sealed P1 explanation.")

R("HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR", S(2188, 2308),
  T((2188, "**[Closed 2026-08-19: ADD-7 CLOSES with verdict `UNDER_ORDERED_ESTIMATOR` (`holonomy/COMMUTATOR_TABLE.md:332`)",
     "with every residual within 3 sem."),
    (2193, "the continuum form was re-graded RIDGE_PREDICTIVE / SLOPE_RESOLVED, OFFSET_UNRESOLVED", "slope 1/2, offset open.]**")),
  "UNDER_ORDERED_ESTIMATOR; RIDGE_PREDICTIVE / SLOPE_RESOLVED, OFFSET_UNRESOLVED", "bounded", "holonomy P1 unfold↔window residual",
  "measured Δ across deg 7–15 spans factor 403, residuals within 3 sem; two held-out degree predictions hit",
  ["holonomy/COMMUTATOR_TABLE.md:332", "holonomy/COMMUTATOR_TABLE.md", "np.polyfit", "invariance.py"],
  "Restated in the 2026-08-18/19 section at line 2308.")

R("HOLONOMY_SIGNED_GROWING_DEVIATION", S(2190),
  Q(2190, "En route, a numerics repair retracted an intermediate \"signed-and-growing deviation\" claim", "the measurement path is clean),"),
  "retracted", "negative", "holonomy P1 deg-13 anomaly", "deg-13 anomaly (96-sem per line 2311)", ["np.polyfit"],
  "Anomaly manufactured by ill-conditioned np.polyfit in prediction code (cond up to 2.9e40 per line 2310).",
  standing=False, reason='"a numerics repair retracted an intermediate \"signed-and-growing deviation\" claim" (EPISTEMIC_STATE.md:2190)')

R("HOLONOMY_P1_LAW_OOS_CONFIRMED", S(2196),
  Q(2196, "Independently, the sealed P1 law is **confirmed out-of-sample** at two new dial values (6/6, |z|≤1.51)"),
  "confirmed out-of-sample", "finding", "holonomy P1 continuum law", "6/6 cells |z|≤1.51 at two new dial values", ["P1"], "")

R("FULLSEQ_BRIEF_DRAFTED", S(2199),
  Q(2199, "**4. Full-sequence holonomy brief drafted, NOT run** (`FULL_SEQUENCE_BRIEF.md`).", "so the arc can be declined on evidence."),
  "drafted, NOT run", "method", "full-sequence holonomy (planned)", "none", ["FULL_SEQUENCE_BRIEF.md"],
  "Annotated '(Ran 2026-08-17 — see the overnight entry below; verdict HIGHER_ORDER_MEASURED.)'")

# ---------------- Overnight 08-17 ----------------
R("ESTIMAND_PER_REALIZATION_POLICY", S(2205, 2207),
  T((2207, "**Per-realization estimand policy (rescoped from a cap fix).**"),
    (2211, "The deployed *judges* were fine — the mismatch lived one level up, in what certifies them."),
    (2212, "Both repaired: `pole_sep` now rejects on the per-realization arm alone", "(it was a **live latent defect**")),
  "live latent defect (repaired)", "method", "fitter certification / lens-deployment gates",
  "per-realization arm vs ratio of ensemble means", ["validate_rate_unfold", "validate_fitters.py", "pole_sep", "INADEQUATE"], "")

R("ESTIMAND_OWN_ARM_TWO_DEFECTS", S(2215),
  Q(2215, "**Two defects in my own new arm, found by reading its first outputs:**", "rediscovers the rail finding it was not built to look for."),
  "unlabelled", "instrument", "validate_fitters per-realization arm (railed fitters, GOE ρ)", "sd = 0.0000 for railed fitters", ["validate_fitters"], "")

R("LCAP_CAPS_FP_BINDING", S(2221),
  Q(2221, "Caps re-derived at the correct estimand, both directions, disjoint reference band, 60 draws: **FP is the binding arm everywhere.**",
    "The earlier FN power caveat is discharged."),
  "unlabelled", "bounded", "L-policy caps grid (n=343/1200/2000; GOE)", "GOE admitted 32–90% at n=343; single admissible cell n=2000, L=5",
  ["matched_L"], "")

R("BROCOT_SETTLED_N343_MORE_DATA", S(2226),
  Q(2226, "[Resolution, 2026-08-19 (`967fd6d`): **BROCOT SETTLED — n=343 needs MORE DATA, not a different statistic**;", "reversing the earlier \"unmoved rows\" reading.]"),
  "BROCOT SETTLED", "bounded", "brocot/golden approximability rows at n=343", "only admissible cell n=2000/L=5",
  ["967fd6d", "LC-ADD-1"], "LC-ADD-1 reverses the earlier 'unmoved rows' reading.")

R("FULLSEQ_HIGHER_ORDER_MEASURED", S(2233),
  T((2233, "**Full-sequence holonomy — HIGHER_ORDER_MEASURED (`fullseq/`).**", "The criterion did not fire (Δ_max = 2.32σ vs 0.201σ)."),
    (2236, "The first-order predictor is exact for single transpositions by construction and **breaks at multi-inversion orderings**", "a BCH-shaped result.")),
  "HIGHER_ORDER_MEASURED", "finding", "ARS 1-D dialect transition stack, length 5", "H up to +0.785 at z = 10.0; Δ_max 2.32σ vs kill 0.201σ",
  ["fullseq/", "S0"], "The sub-additivity headline drawn from this sample was later retracted (separate row); HIGHER_ORDER_MEASURED itself is not marked retracted.")

R("FULLSEQ_SUBADDITIVE_UPPER_BOUND", S(2240, 2255),
  T((2240, "**The night's headline was then RETRACTED by this arc's own pre-registered exhaustive out-of-sample test.**",
     "the pairwise table can UNDERESTIMATE by up to 6.9×.**")),
  "RETRACTED; falsified", "negative", "all 59 admissible orderings (52 out-of-sample)", "12/52 H ≤ 0, 10 at z < −3; underestimate up to 6.9×",
  ["fullseq/"], "Retracted claim: H > 0 everywhere ⇒ sub-additive composition and conservative pairwise upper bound. Restated at line 2255 ('the sub-additivity claim was falsified').",
  standing=False, reason='"**The night\'s headline was then RETRACTED by this arc\'s own pre-registered exhaustive out-of-sample test.**" (EPISTEMIC_STATE.md:2240); "**the sub-additivity claim was falsified**" (EPISTEMIC_STATE.md:2257)')

R("FULLSEQ_SATURATION_MECHANISM", S(2245),
  T((2245, "The mechanism is clean: all 10 super-additive orderings place UNFOLD last or second-to-last", "a **saturation signature**")),
  "unlabelled", "mechanism", "full-sequence orderings", "measured Δ pinned ≈ −3.20", ["fullseq/"],
  "Line 2258 phrases it as 'every significantly super-additive ordering applies UNFOLD after POOL'.")

R("FULLSEQ_SURVEY_SIDE_CELL_MARGIN", S(2250),
  Q(2250, "Knock-on: the survey side cell's sum-as-upper-bound relied on the retracted premise", "verdict stays NO_RISK"),
  "NO_RISK", "bounded", "survey side cell", "margin 2.5× (was 17×)", [], "")

R("FULLSEQ_TWO_REGIME_REPAIR", S(2260),
  Q(2260, "A two-regime repair was derived and then **failed its own out-of-sample test**", "with the raw JSON left unedited);"),
  "failed its own out-of-sample test", "negative", "full-sequence orderings", "'floor' sd ≈ 2 vs mean ≈ −1", ["REGIME_LAW_SUPPORTED"],
  "Word is 'failed its own out-of-sample test' (treated as falsified).",
  standing=False, reason='"A two-regime repair was derived and then **failed its own out-of-sample test**" (EPISTEMIC_STATE.md:2260)')

R("FULLSEQ_UNFOLD_AFTER_POOL_RISK", S(2262),
  Q(2262, "what does replicate at a different n with fresh seeds is a **structural risk factor**", "not a corrected law."),
  "structural risk factor", "bounded", "full-sequence orderings (two runs)", "UNFOLD-after-POOL 55%/50% super-additive vs 13% otherwise", [], "")

R("ESTIMAND_CENSUS_CLOSED", S(2268),
  T((2268, "**Estimand census closed.** All 12 previously-unexamined directories scanned with an AST detector",
     "so the census is an explicit lower bound.**"),
    (2276, "Repo-wide: 4 confirmed instances, 2 repaired, 2 proposed-with-recipe", "none in a deployed judge.")),
  "Estimand census closed", "method", "repo directories (estimand mismatch)", "AST detector self-test 1 of 2; 8 candidates classified",
  ["run_phase17_limits.py", "run_phase17_pure_recovery.py", "validate_fitters", "aggre*gate*_fano"], "")

# ---------------- 2026-08-18/19 ----------------
R("DERIVFLOW_NOT_DERIVABLE_STRUCTURAL", S(2279, 2281),
  T((2281, "**derivflow: NOT_DERIVABLE — STRUCTURAL (`derivflow/`).**", "worst relative residual 6.8e-10 (`derivflow/cumulant_gate.py`)."),
    (2284, "along the same flow the invariant quantity is constant to 2.6e-14 while the measured statistic moves 4,492×", "the paper has zero local content.")),
  "NOT_DERIVABLE — STRUCTURAL", "negative", "AFPU differentiation flow (iid / GUE)", "cumulant invariance residual 6.8e-10 (42 cells); invariant constant to 2.6e-14 vs statistic moving 4,492×",
  ["derivflow/", "derivflow/cumulant_gate.py", "derivflow/DERIVABILITY_MEMO.md", "arXiv:2408.09337 Lemma 3.2"],
  "Prior internal reading that DBM universality supplies the bridge 'was judged wrong and removed'. SCALE-FLAT (k* ≈ 11 iid / 6 GUE) conceded as folklore's own prediction.")

R("RIGIDGATE_RATE_ANNOTATIONS", S(2290),
  Q(2290, "**rigidgate close-out (RG-ADD-10 + Δ₃ FINAL).** 22 of the 41 denominator-less banked boundary rates are this arc's;", "none uninformative."),
  "unlabelled", "instrument", "rigidgate banked boundary rates", "Clopper–Pearson intervals (sidecar)", ["rigidgate/rate_annotations.json", "RG-ADD-10"], "")

R("NEAREST_CONFUSABLE_SETS_REQUIREMENT", S(2295),
  Q(2295, "TOOLKIT gains the positive rule: **the nearest confusable class sets the requirement, not the spoof you tested.**"),
  "unlabelled", "method", "detector design (GUE vs GOE)", "none", ["TOOLKIT"], "")

R("LCAP_AQ_FLOOR_ONE_SIDED", S(2298),
  T((2298, "**lcap: the a_q floor is one-sided at its own operating point (`cross_substrate/aq_floor_sweep.json`).**",
     "CP on 36/40 gives a miss rate up to 24%."),
    (2302, "A third confirmed one-sided calibration alongside RIGID_GUE and `_classify`.")),
  "one-sided", "instrument", "a_q floor on zoo period/no-period classes", "floor 6.098 = 95th pct of no-period; detection plateau 0.90; CP 36/40 miss rate up to 24%",
  ["cross_substrate/aq_floor_sweep.json", "_classify", "RIGID_GUE", "boundary_rate.py"],
  "The sweep script's verdict logic was itself wrong (raw JSON keeps wrong string).")

R("ONESIDED_DETECTORS_NOT_GREPPABLE", S(2303),
  Q(2303, "Separately, both syntactic one-sidedness detectors failed their known-positive self-test", "the reliable sweep is manual enumeration."),
  "unlabelled", "negative", "syntactic one-sidedness detectors", "known-positive self-test", ["boundary_rate.py"], "")

R("INVARIANCE_DUAL_GRID_GUARD", S(2312),
  Q(2312, "The dual-grid guard (`invariance.py`) validated both sides: sensitivity 1/1, specificity 1/1."),
  "unlabelled", "instrument", "holonomy ADD-7 dual-grid guard", "sensitivity 1/1, specificity 1/1", ["invariance.py", "holonomy/COMMUTATOR_TABLE.md"],
  "Rest of the 'Holonomy ADD-7 closes' paragraph (line 2308) restates HOLONOMY_ADD7_UNDER_ORDERED_ESTIMATOR.")

# ---------------- Gate census ----------------
GC = ["gate_census/", "bounded_census/", "c2_acceptance/"]
R("CLASSIFY_ARGMIN_NO_NULL", S(2315, 2317),
  Q(2317, "**`arithmetic_toolkit._classify` — depended on by 93 files — is an ARGMIN WITH NO NULL OPTION**:", "(`gate_census/GATE_CENSUS.md`)."),
  "ARGMIN WITH NO NULL OPTION", "instrument", "arithmetic_toolkit._classify on non-members (incl. perfect clock)",
  "7/7 non-members confidently labelled; best fits KS-rejected at α=0.01; clock reads GUE at 15× critical",
  ["arithmetic_toolkit._classify", "gate_census/GATE_CENSUS.md"], "")

R("GATE_CENSUS_754_OVERCLAIMED", S(2319),
  Q(2319, "The 93-file sweep found **754 banked classifications fitting no better than a known non-member**", "(the record already contains the correct verdict from a better instrument in both worst cases)."),
  "overclaimed, not misdirected", "bounded", "93 files of banked _classify classifications", "754 rows fit no better than a known non-member (45 worse than clock)",
  ["Q3", "gate_census/"], "")

R("ONESIDED_9_OF_11_CLASSIFIERS", S(2323),
  Q(2323, "A sealed prediction of \"4–6 of 11 one-sided\" **missed high: 9 of 11** deployed classifier implementations", "*one-sidedness is what an unaudited classifier looks like; two-sidedness is an artifact of audit*."),
  "missed high", "instrument", "11 deployed classifier implementations", "9 of 11 one-sided (prediction 4–6)", [], "")

R("ARGMIN_COPIES_C3_RECONCILIATION", S(2326),
  Q(2326, "19 files define their own argmin copy", "`migration_may_begin()` still raises)."),
  "unlabelled", "instrument", "argmin copies across repo", "11 distinct implementations by content hash", ["gate_census/c3_rulings.py", "migration_may_begin()", "C3", "R1–R5"], "")

R("KS_PVALUES_COMPUTED_NEVER_COMPARED", S(2329),
  Q(2329, "Four of fifteen sites compute KS p-values and never compare them."),
  "unlabelled", "instrument", "15 classifier sites", "KS p-values computed, never compared (4/15)", [], "")

R("BRODY_Q_RAIL_BRENT_TERMINAL", S(2331),
  Q(2331, "**The rail recovery (C1/C2).** 73.8% of banked bounded `I.8_brody_q` values (15,174/20,558) sit on one bit-identical float,", "not a hardcoded constant."),
  "unlabelled", "instrument", "banked bounded I.8_brody_q values", "73.8% (15,174/20,558) at 6.610696135189609e-05",
  ["I.8_brody_q", "C1", "C2", "xatol"], "")

R("RAIL_IS_PILEUP_NOT_PROXIMITY", S(2333),
  Q(2333, "**A rail is a PILEUP, not a proximity**:", "— real measurements)."),
  "unlabelled", "method", "brody_q vs berry_robnik_rho banked values", "distinct-value ratio 0.0003 vs 0.9988",
  ["brody_q", "berry_robnik_rho"], "")

R("PVC11_CLUSTERED_UNBOUNDED_BRODY", S(2335),
  T((2335, "C2 repaired all 1,159 pvc-11 records", "**pvc-11 is 99.4% clustered, median Brody q = −0.373, range −0.634…+0.098, 0.0% railed**"),
    (2339, "The earlier 140-cell probe's 100%/−0.412 is explicitly not the finding.")),
  "unlabelled", "finding", "pvc-11, 1,159 records", "unbounded Brody q (I.8_brody_q_unbounded): 99.4% clustered, median −0.373",
  ["I.8_brody_q_unbounded", "c2_acceptance/", "ESTIMATOR_CLAIM_PROVENANCE.md"],
  "Brief-named Brody-q clustering. Prior claim 'pvc-11 forms an arc hugging the Poisson axis' is INVERTED (line 2340); bounded coordinate reported 1,152 cells as identical positive constant.")

# ---------------- Brocot re-indexed ----------------
R("BROCOT_PERCLASS_RHO_NOT_ERRORBARRED", S(2343, 2345),
  Q(2345, "The banked ρ(rank, q) = −0.909 reproduces exactly but was never error-barred:", "collapses the CI to include zero."),
  "unlabelled", "negative", "Stern–Brocot / Lagrange classes (per-class representatives)", "ρ(rank, q) = −0.909; within-class RMS sd 0.192 vs between-class 0.217",
  [], "Per-class reading superseded by the per-α re-index (next row); text marks 'Supersession markers were attached at the stale call sites'.")

R("BROCOT_PER_ALPHA_RESOLVED", S(2347),
  T((2347, "**RESOLVED at 28× the n**: per-α, D_Q = min_{q≤Q} q‖qα‖ gives ρ = +0.699 [+0.612, +0.768], n = 255, surviving both confound controls",
     "— mis-indexed, not underpowered.")),
  "RESOLVED", "finding", "FM/Stern–Brocot α values (n = 255)", "Spearman ρ(D_Q, q) = +0.699 [+0.612, +0.768]",
  ["cross_substrate/brocot_perAlpha.json"], "")

R("BROCOT_RAIL_OPPOSITE_END", S(2352),
  Q(2352, "Rail note: brocot rails at the *opposite* end from neural (39.6% at q=1, one distinct value);"),
  "unlabelled", "instrument", "brocot Brody q", "39.6% at q=1", [], "")

R("BROCOT_PERCLASS_RAIL_MEDIANS", S(2353),
  Q(2353, "the per-class rail medians were withdrawn (computed over cells selected by railing)."),
  "withdrawn", "negative", "brocot per-class rail medians", "per-class medians", [], "",
  standing=False, reason='"the per-class rail medians were withdrawn (computed over cells selected by railing)" (EPISTEMIC_STATE.md:2353)')

# ---------------- Overnights 08-22 / 08-23 ----------------
R("B1_METALLIC_ORDERING_SURVIVES", S(2356, 2359),
  Q(2359, "B1 SURVIVES: perfect monotone metallic-class ordering", "cell-level +0.658 over 255 α."),
  "SURVIVES", "finding", "metallic-mean α classes (golden … metallic5), 255 α", "ρ = −1.000 [−1.000, −0.800] ordering; cell-level +0.658",
  ["verify_seal_order.py", "B1"], "Criteria sealed before any generator existed.")

R("B2_REVERSAL_RANGE_RESTRICTION", S(2361),
  Q(2361, "B2 DOES NOT: the −0.209 reversal was a range-restriction artifact", "banked as ATTENUATION WITHOUT REVERSAL."),
  "DOES NOT; ATTENUATION WITHOUT REVERSAL", "negative", "brocot α cells (predictor terciles)", "ρ = +0.362 [+0.132, +0.565] under predictor terciles", ["B2"], "")

R("B3_BOUNDED_FIT_MISSED", S(2362),
  Q(2362, "B3 MISSED (69 BOUNDED_FIT vs sealed ≤15) and was **not rescaled**", "the actionable subset is five."),
  "MISSED", "bounded", "bounded-fit rows (bounded_census)", "69 BOUNDED_FIT vs sealed ≤15", ["B3", "BOUNDED_FIT"], "")

R("B4_COMPUTES_AND_IGNORES", S(2364),
  Q(2364, "B4: computes-and-ignores is four sites;", "hence `redpath.py`'s non-vacuity floor."),
  "unlabelled", "instrument", "repo sites computing and ignoring statistics", "4 sites", ["B4", "redpath.py"], "")

R("R3_ARTIFACT_BASELINES", S(2369),
  T((2369, "**08-23, R3 artifact baselines: CAPTURED AND DISCRIMINATING; the module stratum is blind to numerical drift. Nothing migrated.**",
     "95 applicable attacks, 92 detected,"),
    (2372, "Serialiser sensitivity: `%.17g` detects 16/16; `%.9g` and coarser 0/16;")),
  "CAPTURED AND DISCRIMINATING", "instrument", "R3 artifact baselines (def stratum, module stratum)", "92/95 attacks detected; %.17g 16/16; statistic_perturb 5/10 in module scripts",
  ["universality.py:129", "COMPUTED_UNUSED", "statistic_perturb", "R3"], "13 defects banked, three found by auditing the arc's own RESULTS.md.")

R("R3_P3_P5_PREDICTIONS_MISSED", S(2374),
  Q(2374, "P3 and P5 both MISSED as predictions; P5's one INERT verdict was a property of the instrument", "(`ast.get_source_segment` dropping decorators)"),
  "MISSED", "method", "R3 sealed predictions P3, P5", "none", ["ast.get_source_segment", "P3", "P5"], "")

# ---------------- Stern–Brocot synthesis arc ----------------
BS = ["cross_substrate/brocot_*", "cross_substrate/BROCOT_SYNTH_IMPLICATIONS.md", "BROCOT_SATURATION.md", "threadledger.py"]
R("BROCOT_DEPTHS_IS_MODULATION_INDEX", S(2380, 2384),
  Q(2384, "Governing correction first: `predict_partials`' `depths` parameter **is the modulation index, not a tree depth**", "the class-level result does not reach the instrument (power limit)."),
  "Governing correction", "instrument", "FM synthesis spectra (predict_partials), I=8 vs musical 0.1–3.0", "none stated", BS + ["predict_partials"],
  "All prior brocot measurements ran at I=8.",
  downgrade=D(2387, "the class-level result does not reach the instrument (power limit)."))

R("BROCOT_STRUCTURE_HORIZON_THEOREM", S(2389),
  Q(2389, "**The structure horizon is a theorem (MECHANISM_CONFIRMED):**", "they are the interesting region.*"),
  "MECHANISM_CONFIRMED", "mechanism", "two-sine FM ratios p/q", "exact at 508/508 node×index combinations; two-line proof", BS + ["order_bound"], "")

R("BROCOT_PERCEPTUAL_PARENT_THEOREM", S(2392),
  Q(2392, "Companion theorems: the perceptual parent is the denominator-weighted minimiser", "after the review de-laundered 7 out-of-scope failures;"),
  "theorem", "mechanism", "α ∈ (1/A, A)", "37016/37023 overall", BS + ["P2"], "Headline had laundered 7 failures (adversarial review, line 2430).")

R("BROCOT_PATH_TRUNCATION_FALSIFIED", S(2394),
  Q(2394, "path truncation FALSIFIED at 30.1% vs 90%"),
  "FALSIFIED", "negative", "Stern–Brocot path truncation hypothesis", "30.1% vs 90%", BS, "",
  standing=False, reason='"path truncation FALSIFIED at 30.1% vs 90%" (EPISTEMIC_STATE.md:2394)')

R("BROCOT_TIE_CASE_THEOREM", S(2395),
  Q(2395, "the tie case is a theorem (545/545 where a rational is named);"),
  "theorem", "mechanism", "Stern–Brocot tie cases", "545/545", BS,
  "Adversarial review (line 2430): the tie lemma's 'unconditional' was falsified at α=7, A=6 and renamed to carry its scope (separate row).")

R("BROCOT_MAP_VORONOI", S(2395),
  Q(2395, "the map field is a Voronoi tessellation of horizon nodes."),
  "unlabelled", "mechanism", "Stern–Brocot map field", "none stated", BS, "")

R("BROCOT_SCOPED_TWO_SINE", S(2396),
  Q(2396, "Scope: SCOPED_TO_TWO_SINE_OPERATORS", "horizon gone by N≈7–8."),
  "SCOPED_TO_TWO_SINE_OPERATORS", "bounded", "N-partial FM operators", "above-horizon coincidence fraction vs local-CLT curve, max error 0.076", BS, "")

R("BROCOT_PUNCTUATION_SCALE_FREE", S(2398),
  Q(2398, "Three linearisation attempts failed → PUNCTUATION_IS_SCALE_FREE;", "(REGION at mediants, EVENT at nodes)."),
  "PUNCTUATION_IS_SCALE_FREE", "negative", "Stern–Brocot map linearisation", "none stated", BS, "")

R("FUSION_DENSITY_EARNS_DIMENSION", S(2401),
  Q(2401, "**Shipped-code cells:** fusion density EARNS_A_DIMENSION; asymmetric corollary 4784/4784;"),
  "EARNS_A_DIMENSION", "finding", "shipped FM-explorer code (fusion density)", "asymmetric corollary 4784/4784", BS,
  "Two results in one clause (fusion density; asymmetric corollary).")

R("COHERENCESUGGEST_WRONG_IN_PRACTICE", S(2402),
  Q(2402, "CoherenceSuggest's stated criterion is WRONG_IN_PRACTICE for 97.5–100% of its own regime;"),
  "WRONG_IN_PRACTICE", "negative", "CoherenceSuggest (shipped code)", "97.5–100% of its own regime", ["CoherenceSuggest"], "")

R("COHERENCE_RANKING_ORDER_DEPENDENT", S(2403),
  Q(2403, "the ranking is ORDER_DEPENDENT_NO_CONVENTION_DETECTED (6.1% of unequal-index pairs swap-sensitive) and RANKING_PARTLY_DEPENDS_ON_EXACT_COINCIDENCE (64.9% of scored shared energy exactly coincident);"),
  "ORDER_DEPENDENT_NO_CONVENTION_DETECTED; RANKING_PARTLY_DEPENDS_ON_EXACT_COINCIDENCE", "negative", "CoherenceSuggest ranking (shipped code)",
  "6.1% of unequal-index pairs swap-sensitive; 64.9% of scored shared energy exactly coincident", ["CoherenceSuggest"],
  "Two labels on one ranking; could be split into two units.")

R("TRUNCATED_BUTTERFLY_NOT_SHIPPABLE", S(2405),
  Q(2405, "truncated butterfly weak/one-field, not shippable;"),
  "not shippable", "negative", "truncated butterfly (shipped-code candidate)", "none stated", [], "")

R("REACHABILITY_FILTER_INAUDIBLE", S(2405),
  Q(2405, "the reachability filter OPTIMISES AN INAUDIBLE PROPERTY at conservative width", "the C++ change did not ship."),
  "OPTIMISES AN INAUDIBLE PROPERTY", "negative", "reachability filter (C++ shipped code)", "+2.1% audible gain; σ-conditional +19.9% at ERB/2.5", ["reachable.py"], "")

R("EPS_HORIZON_OVERSTATES_AUDIBILITY", S(2409),
  Q(2409, "**The audible horizon and its corrections.** EPS_HORIZON_OVERSTATES_AUDIBILITY (13 structural regions are 3 audible at −40 dB);"),
  "EPS_HORIZON_OVERSTATES_AUDIBILITY", "negative", "FM structural regions vs audibility", "13 structural regions → 3 audible at −40 dB", [], "")

R("SEVENTEEN_DB_PER_RUNG_LAW", S(2410),
  Q(2410, "the \"17 dB per rung\" law was RETRACTED the next commit", "the argmax-without-an-error-bar shape)."),
  "RETRACTED", "negative", "audibility per Stern–Brocot rung", "read off six sorted rows", [], "",
  standing=False, reason='"the \"17 dB per rung\" law was RETRACTED the next commit" (EPISTEMIC_STATE.md:2410)')

R("MASKING_DERIVED_HORIZON", S(2411),
  T((2411, "Stage A replaced the chosen dB floor with Glasberg–Moore masking: MASKING_GIVES_A_DERIVED_HORIZON", "but not I≥2."),
    (2413, "correcting Stage A's headline to **zero of the 12 non-degenerate below-horizon ratios clear masking at any index**.")),
  "MASKING_GIVES_A_DERIVED_HORIZON", "bounded", "FM ratios under Glasberg–Moore masking", "0 of 12 non-degenerate below-horizon ratios clear masking", ["Stage A"],
  "Positive control α=1 found degenerate by a listener; headline corrected.",
  downgrade=D(2413, "correcting Stage A's headline to **zero of the 12 non-degenerate below-horizon ratios clear masking at any index**."))

R("PHASING_CUE_BIMODAL_NOT_IN_SIGNAL", S(2416),
  T((2416, "the phasing cue is bimodal in q, and the listener's skip pattern matched (97% answered where cue present vs 34% where absent) — then **CUE_IS_PRESENT_THROUGHOUT retracted its own predecessor**")),
  "retracted (predecessor)", "negative", "FM phasing cue vs listener skip pattern", "97% vs 34% answered", [],
  "Retracted predecessor: the 'not in the signal' claim; the 97-vs-34 correlation 'demoted to unexplained'.",
  standing=False, reason='"**CUE_IS_PRESENT_THROUGHOUT retracted its own predecessor**" (EPISTEMIC_STATE.md:2418)')

R("CUE_IS_PRESENT_THROUGHOUT", S(2418),
  Q(2418, "(beat-band SNR 21–101 dB in *every* non-degenerate ratio at every render floor;", "the 97-vs-34 correlation is demoted to unexplained)."),
  "CUE_IS_PRESENT_THROUGHOUT", "finding", "non-degenerate FM ratios", "beat-band SNR 21–101 dB", [], "")

R("SKIP_STRUCTURE_REAL_MECHANISM_UNRESOLVED", S(2421),
  Q(2421, "Terminal: SKIP_STRUCTURE_IS_REAL_MECHANISM_UNRESOLVED", "entered `modelparams.py`/`reachable.py` from this cell's self-audit)."),
  "SKIP_STRUCTURE_IS_REAL_MECHANISM_UNRESOLVED", "bounded", "listener skip pattern on FM ratios", "sealed arm vs plain total energy rival", ["modelparams.py", "reachable.py"], "")

R("BROCOT_ADVERSARIAL_REVIEW", S(2426),
  T((2426, "**Adversarial review (08-25, three batches).** Sixteen findings against the arc's own guards, the load-bearing ones:",
     "(board stayed green under a stubbed head);"),
    (2432, "\"468 flips\" was a 6× double count (234 distinct across 78 ratios).")),
  "unlabelled", "method", "Stern–Brocot arc guards", "none", ["verdictlattice.compose()", "queue.py", "threadledger.py"],
  "Includes correction '\"468 flips\" was a 6× double count (234 distinct across 78 ratios)' and the tie-lemma falsification (separate row).")

R("TIE_LEMMA_UNCONDITIONAL", S(2430),
  Q(2430, "the tie lemma's \"unconditional\" was falsified at α=7, A=6 and renamed to carry its scope;"),
  "falsified (\"unconditional\")", "negative", "Stern–Brocot tie lemma", "counterexample α=7, A=6", [], "Lemma renamed with scope; the scoped lemma is BROCOT_TIE_CASE_THEOREM.",
  standing=False, reason='"the tie lemma\'s \"unconditional\" was falsified at α=7, A=6" (EPISTEMIC_STATE.md:2430)')

# ---------------- Standing infrastructure ----------------
R("INFRA_RULINGS_AS_CODE", S(2434, 2436),
  T((2436, "`threadledger.py` (QUEUED/LANDED/DROPPED as data;"), (2456, "Board at 25/25.")),
  "unlabelled", "instrument", "repo guard infrastructure", "board 25/25",
  ["threadledger.py", "verdictlattice.py", "compose()", "reachable.py", "modelparams.py", "swept()", "redpath.py", "detector_spec.py", "ClassSpace",
   "boundary_rate.py", "existence.py", "countrecon.py", "ratiopinned.py", "checkrun.sh", "sealgen.sh", "verify_seal_order.py",
   ".githooks/commit-msg", "verify_frozen_blobs.py", "verify_pending_debt.py"],
  "Inventory of guard modules; redpath fired 3×; commit-msg hook 'refused its own installing commit, correctly'.")

R("MODELPARAMS_SELECTION_PENALTY", S(2444),
  Q(2444, "`swept()` reports the pre-registered configuration, not the maximum — on the real table a +0.331 selection penalty)."),
  "unlabelled", "instrument", "modelparams.swept() on the real table", "+0.331 selection penalty", ["modelparams.py", "swept()"], "")

# ---------------- Survey re-filing ----------------
R("SURVEY_DESI_CLASS_MEASURED_FILING", S(2459, 2466),
  T((2466, "**CLASS_MEASURED, SUPER-Poissonian on 28/28 tiles in both slices**", "and evolving amplitude.")),
  "CLASS_MEASURED", "finding", "DESI DR1 LRG NGC projected 2D, two tomographic slices",
  "F−1 ∝ L^s, s = 1.190 ± 0.026 (0.6–0.8) and 1.190 ± 0.033 (0.4–0.6); 28/28 tiles",
  ["93ce1d7", "survey/D1_LOG.md", "survey/RESULTS_SURVEY.md", "survey/verify_survey.py", "MANIFEST.json"],
  "Same measurement as SURVEY_DESI_LRG_CLASS_MEASURED (line 2085), filed 2026-09-07. Red path |z| = 130 from mask holes; D2 wrong-lens gate ≥5σ.",
  downgrade=D(2463, "claims attach to the projected process over the sealed scale range only"))

R("SURVEY_FILING_LATENESS", S(2480),
  T((2480, "**Lateness note, in the spirit of the record:** D4", "not executed for 23 days."),
    (2488, "the remedy applied to filing is that a brief's D-final filing stage is part of the arc, not an epilogue")),
  "Lateness note", "method", "DESI survey arc filing", "none", ["D4", "TOOLKIT §11"], "")

# ---------------- 09-08 overnight ----------------
R("FITTED_PARAM_STANDS_IN_PATTERN", S(2493, 2495),
  Q(2495, "Three cells and two amendments closed a pattern", "**a fitted parameter standing in for the quantity of interest.**"),
  "unlabelled", "method", "approximability + derivflow cells", "none", [], "")

R("APPROX_GENUS_EXPONENT_NOT_EMPIRICAL", S(2498, 2503),
  T((2503, "The exponent was never an empirical quantity: RH-for-curves fixes |α_i| = √p exactly, verified by our own gate on **212/212 curves at vmax 12**",
     "an identity holding to 2.8×10⁻³."),
    (2506, "Genus 2 beats two cosines against genus 1's one: **10.7× more trend**.")),
  "unlabelled", "negative", "curves over finite fields (genus 1, 2), vmax 12",
  "fitted decay-exponent ratio = 1 − trend(log oscillation)/(0.5 log p), identity to 2.8×10⁻³; 212/212 RH gate; 10.7× trend",
  ["F_reproduce", "F_genus_exponent", "F_window_exponent"],
  "Prior cells: F_reproduce 0.1138 (named estimator bias), F_genus_exponent bounded ~30% (0.0800), F_window_exponent excluded finite window (gap 0.0049 vs 0.01 bar).")

R("MORNING_F_NUMBERS_DO_NOT_REPLICATE", S(2507),
  Q(2507, "MORNING_F's genus-independence claim is correct about the arithmetic; its numbers still do not replicate."),
  "unlabelled", "bounded", "MORNING_F genus-independence", "none stated", ["MORNING_F"], "")

R("DERIVFLOW_TAU_UNSAFE_USE_KSTAR", S(2510),
  T((2510, "**In derivflow**, the same shape twice:"), (2512, "On k*, a level crossing, the reading reversed (1.009 / 1.042 against a 1.5 bar)."),
    (2513, "The census that followed found k* orders monotonically in **4 of 5** conditionings where τ reports it in 1", "No verdict moved; PROSE now quotes k*.")),
  "unlabelled", "method", "derivflow GUE iso-config conditionings", "k* (level crossing) vs τ ratio; 1.009 / 1.042 vs 1.5 bar; 4 of 5 vs 1",
  ["gue_isoconfig_adapted", "C2", "F2", "F3", "PROSE"], "")

R("PREMISE_ARMS_COST_OF_FINDING", S(2518),
  Q(2518, "**The cost of finding this** is the honest part.", "and because the misses were kept rather than tuned."),
  "unlabelled", "method", "09-08 night's cells", "premise re-derivations 0/80, 0/10, 0/16, 0/40", [], "")

R("BOARD_41_GUARD_CENSUS", S(2526),
  T((2526, "**Board 41/41.**"), (2529, "New standing guards worth naming:", "while a live rail sits unflagged in the bridge arc.")),
  "unlabelled", "instrument", "verification board", "board 41/41",
  ["verify_criterion_scope", "verify_zbeta_correlated_error", "verify_gue_isoconfig", "verify_tau_vs_kstar_census",
   "verify_F_window_exponent", "verify_normative_anchor", "verify_sieve_anchor", "verify_guard_usage", "railed.py"],
  "Mentions in passing a live rail sitting unflagged in the bridge arc (not otherwise detailed).")

# ---------------- derivflow recert arc ----------------
DF = ["derivflow/"]
R("RECERT_INSTRUMENT_SOUND_GATE_D", S(2534, 2540),
  T((2540, "**The instrument is sound where the science reads it.**"),
    (2542, "Against it the Richardson readout shows no resolvable bandwidth bias at the centre", "flat across ε/Δ 0.125–4.5)"),
    (2545, "The edge defect is a fixed ~2e-5 absolute offset", "rather than a property of the instrument.")),
  "unlabelled", "instrument", "derivflow Richardson readout on disordered known-answer configuration (Gate D)",
  "|bias| < 0.79% at 1σ, flat across ε/Δ 0.125–4.5; edge offset ~2e-5", DF + ["Gate D", "RATE-SEED-DEPENDENT"], "")

R("RECERT_STAGE2B_INVALID_2C_PARKED", S(2547),
  Q(2547, "Extending the gate to a finite GUE-seed reference (Stage 2c) took seven constructions;", "composed INVALID on its own premise."),
  "INVALID (2b); parked (2c)", "bounded", "finite GUE-seed reference (Stage 2b/2c)", "none stated", DF + ["Stage 2c", "2b"],
  "'parked' not one of the non-standing words; Stage 2c is halted-in-effect but not so labelled.")

R("RATE_SEED_DEPENDENT_SURVIVES_KSTAR", S(2554),
  Q(2554, "**The verdict survives; the number it led with does not.** Across 15 defensible fit windows,", "clears 5σ under every rule."),
  "RATE-SEED-DEPENDENT (verdict survives)", "finding", "derivflow iid vs GUE (n=1024/2048/4096)", "k* separation moves 6–8%, clears 5σ under all 15 window rules",
  DF + ["RATE-SEED-DEPENDENT"], "Verdict name from line 2537.")

R("ZBETA_WINDOW_DIAGNOSTIC_NOT_RESULT", S(2556),
  Q(2556, "z(β) — the number the paper led with — swings 15–109× over the same rules", "not two pieces of evidence."),
  "a diagnostic of the window rule, not a result", "negative", "derivflow iid vs GUE", "z(β) 3.80 / 3.11 / 9.31 at n=1024/2048/4096; swings 15–109×",
  DF, "z(β) demoted from headline; Section 4 of the paper now leads with the separation.",
  downgrade=D(2558, "It is a diagnostic of the window rule, not a result."))

R("TAU_OVERPARAM_F3_WRONG_IID", S(2563),
  T((2563, "**τ is the over-parameterization, and F3 is wrong as a function for iid.**", "intrinsic to (k/τ)^β."),
    (2569, "GLS with the across-k replicate covariance makes iid's χ²/dof *worse*", "the misspecification is in the parameterization, not the weighting.")),
  "unlabelled", "mechanism", "derivflow F3 fits (iid, GUE); exact synthetic", "corr(τ,β) 0.982 / 0.994 (rising 0.992 → 0.997); GLS χ²/dof 11.4 → 5.7 vs OLS 3.76",
  DF + ["F3"], "Successor form F3 in (λ,β,k*) motivated; not started (line 2604).")

R("KSTAR_CONSTRAINED_EIGENVECTOR_SEPARATION", S(2566),
  Q(2566, "Eliminating τ through the level crossing gives F3 in (λ,β,k\\*) with corr(β,k\\*) = 0.32 / 0.52;", "the marginals understated it."),
  "unlabelled", "finding", "derivflow iid vs GUE", "z = 50.9 (Mahalanobis 54.7) along constrained eigenvector; corr(β,k*) = 0.32 / 0.52", DF, "")

R("TWO_ERROR_MODELS_BRACKET", S(2575),
  T((2575, "**Two error models bracket; neither is right at both ends.**", "(absolute_sigma=True understates by ~1.9× at χ²/dof=3.76, growing with n);"),
    (2580, "Rescaling by χ²/dof is not a fix", "both values always recorded.")),
  "unlabelled", "method", "derivflow fit error models (covariance vs bootstrap)", "covariance understates ~1.9×; bootstrap cloud corr 0.93–0.99; extent 6.5× shorter",
  ["errormodel.py"], "")

R("BROCOT_PRIOR_ART_BERRY_TABOR", S(2584),
  Q(2584, "**Brocot has a prior-art position for the first time.**", "are unoccupied."),
  "unlabelled", "finding", "brocot_perAlpha object = 2D harmonic-oscillator spectrum", "none (literature positioning)", ["brocot_perAlpha", "Berry–Tabor 1977"], "")

R("BOSHERNITZAN_DYSON_THREAT_TESTED", S(2588),
  Q(2588, "The Boshernitzan–Dyson threat to the saturation was tested:", "Alphabet *weights* remain untested."),
  "unlabelled", "negative", "brocot saturation (343 spacings)", "median alphabet 12 symbols; retention 0.963", ["brocot_perAlpha"], "")

R("TWENTYONE_COMMIT_OVERSTATEMENTS", S(2593),
  T((2593, "**Twenty-one overstatements in my own commit messages** were found by two adversarial audits and one review,", "paper Appendix D)."),
    (2598, "Standing rules added:", "ranking is misattribution's cheapest disguise.")),
  "unlabelled", "method", "derivflow recert commit messages", "21 overstatements; board 47 → 54",
  ["derivflow/RECERT_CORRECTIONS.md", "knownanswer", "spacings", "lineage", "errormodel", "verify_declared_params"],
  "Closing paragraph 'Open, and deliberately not started' (line 2604; Stage 2c parked, (λ,β,k*) successor, dBN cross-flow; cubics-wilderness merged 2026-09-16) not unitised — no result.")

with open(OUT, "w", encoding="utf-8") as f:
    for r in rows:
        if len(r["text"]) > 500: print("LONG", r["cid"], len(r["text"]))
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
cids = [r["cid"] for r in rows]
assert len(set(cids)) == len(cids)
print(len(rows))
print(", ".join(cids))

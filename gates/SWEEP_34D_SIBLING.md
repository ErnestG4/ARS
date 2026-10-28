<!-- 34d sibling search: point-subsample statistics. Subagent report (read-only sweep, 2026-10-28), persisted verbatim on receipt; line numbers are against HEAD 93ec735. -->

# Phase 34d sibling search in ARSv2: subsample statistics used as the full-sample value or its error bar

Read-only search of `/home/combust/fmexplorer/ARSv2`. I modified no files.

## Summary

- **ARSv2's own code has no site of the 34d kind.** Nothing in `engine/`, `gates/`, `gates/diagnostics/`, `sweep/redpath`, `sweep/calibrators`, `sweep/checks`, `sweep/tierB` or `ledger/*.py` averages a statistic of a point set over random subsamples of the points. Nothing uses a point subsample's spread as an error bar either. `reread/` and `archaeology/` contain no `.py` files. Every random-subsample or thinning site I found falls into one of three groups:
  - **LEGIT-GENERATOR**: a thinning sampler, a planted-event generator, or a witness or control built on purpose.
  - **LEGIT-UNIT**: a bootstrap over independent replicate trains, a mean over independent seeds or trials, or sampling of audit records rather than points.
  - **Not a statistic**: a numeric self-check.
  
  There are 18 such sites; they are listed below.
- **One gap in the defect search tooling.** `sweep/families.py` F12 and `sweep/site_signatures.py` F12 (S12a–S12d) cover stride decimation, positional slicing and parity splits only. No family or signature matches a random subsample of points (`choice(N, m, replace=False)`, Bernoulli masks with p < 1) followed by a statistic that is then averaged. That is why the legacy 34d site passed the Task 0b and tier-B sweeps (details below).
- **The 34d-shaped sites are all legacy code** (not in this tree). ARSv2 records them only as text in ledger, trace and inventory records. The most important new finding is **legacy commit `82fac631`**, recorded in `sweep/classified.jsonl:30` and `sweep/defect_commits.tsv:31`:
  - The full-sample ℤ[i] result read TR (rep_med 0.101, just above the 0.10 TR/BL cut).
  - It was retracted as a "threshold artifact" on the strength of "BL 20/20" from twenty 80% subsamples.
  - Thinning pushes the nearest-neighbour statistic toward Poisson, i.e. toward BL. So the retraction may itself be a product of the thinning bias.
  - The ARSv2 sweep catalogued this commit as a *fix* (pattern `single_shot_verdict_near_boundary`).
- **Ledger.** Two claims import Phase 34d σ² verdicts: `GAUSS_EISENSTEIN_RW_VARIANCE` and `P34AD_ARITH_ORTHOGONAL_SURVEY`. Both are currently `flagged` (SESSION grade), but **only for unrelated reasons** (F22 suspected, calibrator, joint_q_profile, F16, tierB_F09).
  - No flag, dep note or status records the half-sample defect.
  - The schema's `status` enum has no "not established" value.
  - The 34d handover request (1), to mark imported 34d σ² verdicts as not established, is **not yet carried out** in `ledger.db` or `CLAIM_LEDGER.md`.

## A. Sites in ARSv2 code

| # | file:line | code (abridged) | what is subsampled | statistic | role of the subsampled value | class | reproducing test idea |
|---|---|---|---|---|---|---|---|
| 1 | `gates/negatives.py:51-62` (`plant`) | `keep = np.sort(g.choice(n, n - k, replace=False))`, then the dropped events are replaced by phase-locked ones | points of a synthetic train (replace a fraction eps) | none; the generator keeps count and span | the planted train is read once by `contrast_profile` (G4); the effect of eps is the object of study | LEGIT-GENERATOR | `plant(t, g, 0, ...) is t`; the size after plant is ≈ n; the G4 detection rate rises with eps from the null rate at eps = 0 |
| 2 | `gates/negatives.py:90-96` (`sched_train`) | `keep = g.uniform(0, lam_max, n) < sched_rate(sc, pref, c)` | Lewis thinning of a homogeneous λ_max = 60 Hz proposal | none (rate generator) | generator only | LEGIT-GENERATOR | the event count matches ∫λ dt within the Poisson sd; the PSTH matches `sched_rate` |
| 3 | `gates/g2_class.py:80-82` (`rate_trials`) | `keep = g.uniform(0,1,n) < r0*(1+0.5 exp(-c/0.1))/lam_max` | thinning sampler inside each synthetic trial | none | generator for the G2 rate negative | LEGIT-GENERATOR | same as row 2, per trial |
| 4 | `gates/nmin.py:68-69` (`rate_trials`) | same Lewis-thinning line | same | none | generator | LEGIT-GENERATOR | same as row 2 |
| 5 | `gates/negatives.py:181-194` (`tile_schedule`) | `g.permutation(sc["ori"].size)` | stimulus labels across tiled copies (not points) | none | D21 diagnostic trial scaling | LEGIT-GENERATOR | copy 0 equals the real table; every condition's count is ×k |
| 6 | `gates/g0_d14.py:28-33` (`lock_train`) | `base = uniform(..., 0.8n)`; `k = g.integers(0, n/per, 0.2n)` | superposition of 80% Poisson and 20% lattice-locked events (not thinning of data) | none | G0.lock positive control | LEGIT-GENERATOR | `max_Ch` at argmax 1/3 exceeds the null q99 (already the gate's test) |
| 7 | `gates/diagnostics/lock_d20_threshold.py:29-30` | `np.quantile(rng.choice(A, A.size), 0.99)` × 500 → `bootstrap_sd` | A = per-replicate max C_h (one value per independent train) | q99 of the calibrator | q99 is reported from the full A; the bootstrap gives its sd | LEGIT-UNIT | iid Exp(1) with n = 1000: bootstrap sd of q99 ≈ order-statistic SE √(p(1−p)/n)/f(q99) ≈ 0.31 |
| 8 | `gates/diagnostics/d21_diag.py:116-123` (`boot`) and `:172-176` | `i = g.integers(0, n, n)`; paired `a[i]` across arrays | replicate rows (independent trains; ii and the oracle read the same trains, so the pairing is correct) | q99 CIs, q99 difference, g95 difference | CI of the full-sample q99 | LEGIT-UNIT | 95% CI coverage of q99 on iid uniforms ≈ 0.95 over 1000 repeats |
| 9 | `gates/diagnostics/lock_d21_design_power.py:24-35, 47-56`; `gates/power.py:28-40` | Beta order-statistic thresholds plus Binomial or Uniform exceedances | nothing; analytic Monte Carlo of the gate | P(PASS \| exact) | design power | not a data resample (LEGIT) | p_pass at n_cal → ∞ tends to the binomial tail at the nominal q |
| 10 | `gates/g2_lock.py:183, 205`; `gates/g2_lock_d21.py:115` | `uniform(t[0], t[-1], t.size)` surrogates | fresh uniform surrogates, count matched | p-adic witness | witness or control | LEGIT-GENERATOR | — |
| 11 | `gates/g2_class_fresh.py:122-127` ("underpowered" check) | `Ng.STATIONARY[kind](nm // 2, rng)` | fresh trains of half length (generated, not subsampled) | the D18 UNDERPOWERED label | check that the label fires | LEGIT-GENERATOR | — |
| 12 | `gates/nmin.py:84-93` (`seg_template`) | `x[i:i+c] - x[i]`, consecutive slices of one β-Hermite spectrum | contiguous positional partition, not random | S(f) averaged over segments | calibrator matched to the rate negative's segment counts | LEGIT-GENERATOR (note: the segments come from one spectrum, so they are not independent) | the mean binned S of the segments matches K_GUE within the bin SE |
| 13 | `gates/g2_class.py:91-100`, `gates/nmin.py:75-79` (`seg_binned`) | `np.mean([structure_factor(x, ...) for x in segs])` | whole trials or segments | S(f) | the statistic is a trial average by design (PSTH unfold is per trial) | LEGIT-UNIT | — |
| 14 | `engine/sf.py:43-58` (`_phase_selfcheck`) | 64 random (f, x) pairs vs mpmath | index pairs | phase-reduction error | raises a refusal; not reported as a statistic | not a statistic | — |
| 15 | `sweep/redpath/common.py:107-110` (`sigma2`) | `a = rng.uniform(x[0], x[-1]-L, n_win)`; `c.var()` | random window **placements** over the full point set; every point is kept | Σ²(L) number variance | the full-sample estimator. Callers average over independent seeds: `sweep/redpath/witnesses.py:70` and `sweep/calibrators/radius_impact.py:43-48` (mean and sd over 10 seeds) | LEGIT (window Monte Carlo, not thinning; seed mean is LEGIT-UNIT) | GUE N = 2000 bulk at L = 10: matches a dense deterministic window grid and Mehta's formula (≈0.68), **not** (r+1)/2 ≈ 0.84 |
| 16 | `sweep/redpath/witnesses.py:226-227` (F11 green reference) | `keep = flatnonzero(rng.random(x.size) < pk.size/x.size)` | Bernoulli thinning of the sample-index grid | mass_below(0.3) | deliberate memoryless reference (must be GREEN) | LEGIT-GENERATOR | the gaps of the kept indices are geometric; mass < 0.3 is about 1 − e^{-0.3} ≈ 0.26 > 0.13 |
| 17 | `sweep/redpath/witnesses.py:234-242` (F12), and `sweep/redpath/sites.py:121-123, 384-398` (`t_F12_rtilde`) | `rtilde(sp[::2])` vs `rtilde(sp)` | stride-2 decimation of GUE bulk spacings | r̃ | the deliberate RED witness of the defect family | LEGIT-GENERATOR (control) | already split RED/GREEN. **Suggested sibling witness:** CUE_200, K = 10 count-variance ratio, full ≈ 0.033 vs half-sample mean ≈ 0.47 |
| 18 | `sweep/redpath/witnesses.py:100-105`; `sweep/redpath/sites.py:298-302` (F03) | `t[::7] = 7*round(t[::7]/7)`; `permutation(np.diff(t))` | injection into every 7th event, plus a spacing-shuffle surrogate | per-band KS | injection and matched surrogate | LEGIT-GENERATOR | — |
| — | `sweep/calibrators/radius_impact.py:45` | `np.array_split(np.arange(sp.size), 10)` | contiguous deciles | local mean spacing by decile | an unfold diagnostic, not a resample | LEGIT | — |
| — | `sweep/agreement_sample.py:37`; `sweep/tierB/sample.py:49` | `g.choice(len(pop), k, replace=False)` | audit **records** (sites), not points | reader agreement | audit sampling | LEGIT-UNIT (not applicable) | — |
| — | `sweep/tierB/t08_exceedance.py:29`; `sweep/tierB/t09_battery.py:37` | fresh null draws | — | — | null construction | LEGIT-GENERATOR | — |

Other code I checked and found clean of subsampling:
- engine: `contrast.py`, `verdict.py` (calibrate_radius and calibrate_d16 use quantiles over whole replicates), `unfold.py`, `rigidity.py`.
- gates: `g0_cue.py` (independent Haar replicates; the mean ± SE over replicates is LEGIT-UNIT), `g0_known.py`, `g0_spectral.py`, `g1_units.py`, `g1b_origin.py`, `g3_regression.py`, `g4_*.py`, `d20_*.py`, `d21_oracle_check.py`, `d22_power.py` (untracked), and `diagnostics/{hawkes_power, reconcile_hawkes, lock_fresh_const, d20_half_integer}.py`.
- The leave-one-out code (`engine/unfold.py:84-100`, `gates/negatives.py:99-124`) leaves out whole trials or presentations: LEGIT-UNIT.

## B. Legacy 34d-shaped sites recorded in ARSv2 records (the code is not in this tree)

| legacy site (as cited in ARSv2) | subsample | statistic | reported as | class | where ARSv2 records it | reproducing test idea |
|---|---|---|---|---|---|---|
| `phase34d/run_amendments.py:bootstrap_variance`, and `run_x_rate_scan.py` | 50 random half-samples of prime angles | σ²(K,X)/(N/K) | the **value** (mean) and the **±** (spread) | DEFECT-LIKE (the 34d defect itself) | ledger dep (READER) for `GAUSS_EISENSTEIN_RW_VARIANCE`; trace `ledger/traces/reader/builders/B4/e/GAUSS_EISENSTEIN_RW_VARIANCE.json` ("bootstrap (sub-sampling) error bars"); `inputs/handover/ARSV2_LEDGER_NOTE_34D.md` | CUE_200, K = 10: full ≈ 0.033 vs half-mean ≈ 0.47; mapping p·r + (1−p)(1−1/K)N/(N−1) |
| `phase34d/run_amendments.py:seed_replicate_nns` (lines 156-224) | 20 random 80% subsamples, rescaled by N_sub/sector, then `unfold_unit_mean` stride decimation (~every 41st spacing) | modal quadrant label ("BL in 20/20 seeds"); rep_med 0.070 ± 0.016 vs 0.066 ± 0.014 ("0.21σ Welch") | the verdict label, and the subsample sd as the error bar | DEFECT-LIKE. 80% retention shifts the nearest-neighbour statistic toward Poisson, i.e. toward BL, and the ± is the spread of 80% subsamples, not the full-sample error | `sweep/anchoring/r59/inventory_parts/builders/build_b1.py:340-354`; `.../gen_b2.py:326-341`; `ledger/traces/reader/builders/B1/b1_part2.py:73`; `sweep/tierB/H1.jsonl:69` (F08 disposition FP: "subsample replicates (not a null)"); `sweep/dispositions.jsonl:307` (F03 disposition FP) | on a GUE train with rep_med just above 0.10, compare the full-sample label with the modal label over 20×80% subsamples. Expect a drift toward BL |
| commit `82fac631` ("TR was threshold artifact") | same 20×80% | full-sample rep_med 0.101 (TR) overridden by BL 20/20 | a retraction of the full-sample verdict | DEFECT-LIKE (the retraction is biased in the direction of the thinning) | `sweep/classified.jsonl:30` (catalogued as a *fix*, pattern single_shot_verdict_near_boundary, F15); `sweep/defect_commits.tsv:31` | as above; also report the full-sample bootstrap over *independent X windows* instead |
| `phase34e/run_nns_classification.py:run_level` | 20×80% subsamples of Maass spectral parameters per level | modal label "BL on all 6 in 20/20 subsample seeds" | robustness of the label (the full sample is also classified) | UNCLEAR, leaning DEFECT-LIKE (same direction of bias toward BL) | claim `P34E_SARNAK_ANOMALY_REPLICATED` (flagged, SESSION); `gen_b2.py:599-620`; `ledger/traces/reader/builders/B1/b1_part3.py:6-8` | compare the full-sample rep_int with the subsample mean on a GOE spectrum of the same n (≈1000) |
| `phase33a/pilot_ars_runs.py:116-125` | `rng(0).choice(len, 3000, replace=False)` of NANOGrav TOAs (p ≈ 0.09–0.39) | joint_q_profile on one subsample | the pulsar's value | UNCLEAR (the inventory note says the claim's numbers come from `pilot_direct_stats.py`, which is not subsampled) | `build_b1.py:183-195` (`CROSSDOMAIN_PULSAR_33A`, flagged); `gen_b2.py:440-455` (`NANOGRAV_STRUCTURAL_MISMATCH`, re-scoped) | full vs 3000-subsample CV and mass<0.3 on one pulsar |
| `diagnose_phase17_sigma_saturation.py:94-98` | `choice(460, 124, replace=False)` | random-integer support | synthetic input | LEGIT-GENERATOR | `build_b1.py:257` | — |
| `cross_substrate/instrument_confound.py:random_thin` (p_keep 0.7, 0.4) | thinning of the periodic_q7 lattice | RF floor transfer | the thinning effect is the object of study | LEGIT-GENERATOR | `gen_forkB.py:196-198`; `gen_b5.py:739-742`; `b1_part6.py:8, 89, 96` | — |
| `survey/mask_kag.py:thin_to_data`; `holonomy/transitions.py:sample_inhom_poisson`, `thin_pre`; `fullseq/transitions_1d.apply_sequence` T3 thin (u < 0.7) | thinning of randoms, sampler, or a transition operator | DD/RR, F, K_inhom, Σ²(20) per ordering | the effect is studied (fullseq measures what T3 does to σ²) | LEGIT-GENERATOR | `b1_part7.py:55, 113, 117`; `build_B2.py:45, 56-58, 257`; `make_b6.py:93-107` | for fullseq, check that the measured T3 effect on Σ² matches p·r + (1−p) |

Stride decimation in the legacy code (`unfold_unit_mean` cap 1500, `_subsample`, `cap_events`) is already covered by F12 and its RED test. I list it only for completeness. It feeds `PRIMES_SIGMA_HAT`, `BINANCE_BTC_RANDOM` and `SOLAR_INTRINSIC_RESIDUAL`.

## C. Ledger: claims citing Phase 34d σ² or RW verdicts

I queried `ledger/ledger.db` read-only (240 claims) and grepped `CLAIM_LEDGER.md`, `census/*.jsonl` and `traces/`.

| claim id | status / grade | how it cites 34d | half-sample defect recorded? |
|---|---|---|---|
| **GAUSS_EISENSTEIN_RW_VARIANCE** | **flagged / SESSION**; trace TRACED; decided_in "brief Task 2 flags (ledger/build.py)" | legacy_status "Gaussian RW_SHAPE_CONFIRMED + FINITE_X_CORRECTION_RATE_CONSISTENT_WITH_CHEN_2019_NLO; Eisenstein FIRST_MEASUREMENT_REPLICATES…". The stated statistic includes "σ²/(N/K) within 1σ of RW Conjecture 1.2", "X = 10⁸ β = 0.65 Eisenstein 1.000 ± 0.022, Gaussian 0.984 ± 0.025", "BL in 20/20 seeds", "0.21σ Welch". Deps (READER): `run_amendments.py:bootstrap_variance`, `seed_replicate_nns`, `run_x_rate_scan.py:*`, `run_rw_variance_direct.py:variance_in_arcs`. Source RESULTS.md:10033; `CLAIM_LEDGER.md:76`; census `ledger/census/RESULTS_s8.jsonl:14` ("standing": true) | **No.** Flags are F22_suspected, F22_superseded_task3, F22_task3_trace, calibrator (arithmetic_toolkit.py:828), joint_q_profile (run_amendments.py:176). The verdict_statistic text mentions "bootstrap (sub-sampling) error bars", but no flag acts on it |
| **P34AD_ARITH_ORTHOGONAL_SURVEY** | **flagged / SESSION**; trace PARTIAL | legacy_status includes `RW_SHAPE_CONFIRMED_AT_FINITE_X`. The verdict statistic: "34d: sigma^2(K,X)/(N/K) … vs the RW asymptote with bootstrap errors and an X-rate scan; 'BL-bulk' = modal quadrant … over 20 seed subsamples". Deps (READER): `run_rw_variance_direct.py`, `run_amendments.py:main`, `seed_replicate_nns`, `run_x_rate_scan.py:main`. Source EPISTEMIC_STATE.md:1448; `CLAIM_LEDGER.md:116`; census `ledger/census/ES_part2.jsonl:2` | **No.** Flags are F16_fail_open, F22_suspected, F22_superseded_task3, F22_task3_trace, calibrator, calibrator_radius, joint_q_profile, tierB_F09 |
| P34E_SARNAK_ANOMALY_REPLICATED | flagged / SESSION | phase 34e, not 34d, but the same 20×80% subsample-seed construction ("BL on all 6 in 20/20 subsample seeds") | No (flags are F16, F22, calibrator, calibrator_radius, joint_q_profile) |
| QSQRT3_DELTA_CLOSER_BLOCKED | open / READER | mentions "34d-E angle … data are cached" (data only; it imports no σ² verdict) | n/a; not affected |
| COMB_WEIGHTS_MATCH_SINGULAR_SERIES; BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE | flagged / SESSION | import `phase34d.gaussian_primes` *code* (sieve, two-squares split) via tierB_F17 live-tree flags; no σ² verdict | n/a; not affected by the half-sample defect |

Phrase checks:
- **"RW_SHAPE_CONFIRMED"** appears only in the two claims above.
- **"within 1σ of the RW asymptote"**: the `within 1σ` text in `ledger.db` appears only in GAUSS_EISENSTEIN_RW_VARIANCE (as "within 1σ of RW Conjecture 1.2").
- **"rigidity regime matches RW"** has no hits in the ledger; it appears only in the handover note.

Process state:
- `DECISIONS.md:571` and `:596` file the note `inputs/handover/ARSV2_LEDGER_NOTE_34D.md` and say its three requests are "handled under D24's sweep".
- No ledger mutation for it exists yet. Nothing in `ledger/build.py` or the importers mentions it, and no flag such as a 34d or half-sample flag exists.
- `schema.sql`'s status CHECK enum (open, flagged, re-scoped, non-evidence, withdrawn, withdrawn · provenance-missing, cleared) has no "not established" value. Marking these two claims would need either a new flag row (for example `F_subsample_replicate` with evidence pointing to the handover note) or a schema decision.

## D. General rule (worth recording with the families)

Thinning a point process with retention p maps any count-variance ratio r to p·r + (1−p)(1−1/K)·N/(N−1), which is about (r+1)/2 at p = ½. More generally, thinning pushes every repulsion or rigidity statistic toward its Poisson value.

So a subsample replicate is a different statistic: it is not an error bar for the full-sample one. Valid error bars resample whole independent units: replicate trains, X-windows or sectors, sessions, units within a session, or trials.

Suggested addition to the sweep: an F12 sub-pattern `random_point_subsample_replicate`, with
- a signature such as `choice\([^)]*replace\s*=\s*False` or `random\([^)]*\)\s*<` near a variance, ratio or classify call;
- a RED witness: CUE_200 at K = 10, where the full-sample ratio is 0.033 and the half-sample mean is about 0.47;
- a GREEN reference: a bootstrap over independent CUE matrices.

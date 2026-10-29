# Engine v2 gates: status (synthetic data only; spec SEALED 2026-10-29, gates/SEAL.json)

Spec: `ENGINE_V2_SPEC.md`. D1 committed at `75cb3f9`, before any gate ran; amendments D2–D20 follow it (D9–D13 are the specarith session's G1b/F22 entries; D14 is the locking-mode entry, renumbered from a second "D9").
Every FAIL or VOID is kept in `gates/results/sealed_fail/`, with its attribution in the spec.

| gate | outcome | history |
|---|---|---|
| G0.CUE | **PASS** (D5) | D1 FAIL at all sizes: no equivalence power. The engine was within 1.4% throughout. |
| G0.COE | **PASS** (D5) | eq. (48), even N |
| G0.GUE-sc | **PASS** (D5) | |
| G0.GUE-local | **PASS** (D8) | D5 and D7 VOID: the witness bins/kernel could not fail. Both gate comparisons passed every time, and the measured high-pass matches the sealed formula. |
| G0.GOE | **PASS** (D5) | |
| G0.Poisson | **PASS** (D1 sizing) | 200/200 KS within Gamma(K, 1); mean S 0.9996 |
| G0.picket | **PASS** | leakage 1.5e−5 of the peak. The peak-value half is near-tautological. |
| G0.jitter | **PASS** (D5) | |
| G0.Fibonacci | **PASS** (D3) | D1 and D2 FAIL: the "unexplained peak" clause was wrong twice. Under D3, 418 maxima are within [0.986, 1.06] of the coherent known answer. |
| G0.circle | **PASS** (D2-c′) | D1 FAIL: Ω = 2/3 is outside its tongue **and** q did not divide n |
| G0.N | not applicable | no accelerator in use |
| G1.units | **PASS** (D16) | D1 FAIL (tolerance); PASS under D6, again under D14 after a unit-dependent rounding fix in the contrast, and under D16 |
| G1b.origin | **PASS** (D16) | (a) translation holds on renewal, Fibonacci and GUE (worst 1.8e−10). (b) engine v2 has no position-anchored window or grid (inventory; recorded, not passed). The T22 witness splits in arm N. Three harness import fixes; no outcome had been written before them. |
| G0.lock (D14) | **PASS** | physical mode detects a 20% lock at 1/3 (C_h 3.78 vs q99 1.42); the background alone is not detected; unfolded mode refuses (D = 67.6, 22.5× allowed) |
| G0.zeta-rigidity / G0.Fibonacci-rigidity (D14) | **PASS** | smear 0.43 / 0.48 of allowed; the planted-lock witness is 45× |
| G2 class half | **FAIL** (D16), was FAIL (D1) | renewal REJECT 1,000/1,000; the PSTH rate negative never reads GUE/GOE; **Hawkes 0.5 reads Poisson 191/1,000** (D1: 971). Hawkes 0.8 is fixed by D16 (997/1,000 REJECT). Diagnostic: Hawkes 0.5 acceptance is 14.5% at N = 2,000 and 0% at 4,000 and 8,000, a power limit. **Will's call.** |
| G2 locking half | **PASS** (D15 stationary, D17 schedule) | c\* = 1.460, c\*_sched = 1.371; the D15 schedule arms failed because harmonics inherited protocol lines, fixed by D17. The legacy witness reads prime 3 at z = +7.97 on a protocol-only train. |
| G3.regression | **PASS** (D16) | clock LATTICE 200/200, GUE 199/200, Poisson 199/200 |
| G4 | **PASS** (D15/D17) | ε = 0: 0/1,200 detections per background (Poisson, gamma(4), schedule). ε₅₀ at κ = 4: about 0.035 for 1/2 and 2/5 (stationary) and 1/2 (schedule); 0.043–0.049 for 1/3 (schedule, gamma(4)). **Two characterisations (reported, not graded).** (1) Detection is non-monotone at 1/3, κ = 4 (Poisson 0.18 → 0.22 → 0.10 for ε 0.05 → 0.2): a strong lock at 1/3 puts the argmax on its harmonic **2/3** (11/12 replicates; C_h 3.66 vs 3.61), so the readout identifies a lock's harmonic family, not its fundamental. (2) 2/5 is **untestable** on the schedule (too few controls at Q_max = 14), so no lock there can be seen. Restarted once after a plant-span harness bug (the engine refused, fail-closed). |

| G4.family (D18, fresh seeds, schedule session 754312389) | **PASS** | ε = 0: 0/1,200 (Poisson), 0/1,200 (gamma(4)), 2/800 (schedule). Counted at family level, every stationary curve is monotone (1/3 κ = 4 Poisson: 0.52 → 1.0 → 1.0). Schedule curves are flagged non-monotone only by one-replicate wiggles at small ε (strict count check). 2/5 on the schedule reads UNREADABLE (not 0). The named fundamental equals f0 in 40–100% of detected strong locks (not diagnosed). |
| G2.lock.fresh (D18) | **PASS on the D14-valid arms only** (D19); arm (i) **FAIL as sealed** | stationary battery c\* = 1.483; calibrators and arm (ii) (22/2,000) pass. Arm (i), constant rate: 35/2,000 (Wilson 99% upper 0.0268), attributed by Will to constant-rate subtraction being invalid for trial data under D14. From the seal on, arm (i) is not a permitted readout for trial data. |
| N_min (D18) | **N_min = 4,000** | Two independent calibrations per N, fresh seeds. At 4,000 the worst negative is Hawkes 0.5, 1/1,000 under each calibration (Wilson 99% upper 0.0085). Hawkes 0.5 fails at 3,000 (23 and 37/1,000) and at 2,000 (146 and 219/1,000). Every other negative is ≤ 1/1,000 at every N. |
| D20.lines.check | **PASS** | synthetic tables: a planted two-presentation alternation names all 6 half-integer lines in 20/20 tables; i.i.d. sequences name 0 off-harmonic lines in 50/50 tables |
| D20.lines (timing only; reported) | 754312389: 18 named lines (4 new over D17); 732592105: 21 | **Neither covers 9/2 or 11/2 × f_base.** The half-integer alias has S ≤ 2.96 against the threshold 4.87 (`diagnostics/d20_half_integer.json`). |
| G2.rate.row (D21, char) | **PASS** | The rate negative alone at n_tr = 28 (fresh seeds 20261031/2). Qualifying events: mean 5,019, SD 112, min 4,597, so every replicate clears N_min. Over all 1,000 replicates: 994 Poisson, 6 REJECT, **0 UNDERPOWERED, 0 GUE/GOE** (Wilson 99% upper 0.0066). This closes the G2.class.fresh rate-row gap. Run on char (python 3.14.4, numpy 2.5.3). |
| G2.lock.D20 | **FAIL** on arm (ii) | c\*_sched = 1.351. Calibrators pass at 18 and 9/2,000. Arm (ii) λ̂_LOO 33/2,000 (Wilson 99% upper 0.0256). Arm (i) diagnostic 31/2,000, not graded. Witness z = +16.5. **Attribution:** not the D20 lines (23/2,000 at D18's threshold 1.375). The threshold fell by about one bootstrap SD, and arm (ii)'s tail sits above its calibrators' in both runs (q99 1.38–1.39 vs 1.30–1.36), so its pass or fail turns on calibration noise. **Successor is Will's call.** |
| D21.diag (reported only) | **INTRINSIC**: adopt D21 | Oracle q99 1.367 vs λ̂_LOO 1.368 on the same trains (paired CI [−0.034, +0.047]); exceedances 24 vs 27/2,000. The location arm was structurally empty (0 near points in all trains: a dead arm). The tail shrinks with trials (g95 0.054 → 0.014 → −0.007). So the heavy tail is the finite protocol's, not λ̂_LOO's. The true rate sampled on λ̂'s 17 Hz grid aliases (q99 1.405). |
| G2.lock.D21 | **FAIL** (calibration 0); passes under calibration 1 | Calibration 0 c\* 1.325: gamma(4) 31 and λ̂_LOO 33/2,000 fail. Calibration 1 c\* 1.369: 15/21/19 pass. Witness z = +10.2. **Attribution: the design.** When exactly right, this gate structure passes only 55.6% of the time (`diagnostics/lock_d21_design_power.json`), because q99 thresholds sit too close to the 1.5%/Wilson-0.02 rule. More calibration replicates don't help; a q99.5 threshold passes 99.2% even at n = 1,000. D21 path stopped; no G4 re-run. **Successor is Will's call.** |
| G2.lock.D25 (stationary battery, D25) | **PASS** | c\* = **1.4929** (q99.5, from gamma(2)); the same calibration's q99 c\* = 1.4406; the old D15 c\* was 1.483. Validation exceedances per 4,000: Poisson 17, gamma(2) 24, gamma(4) 17, Hawkes 0.5 21, Hawkes 0.8 23 (Wilson 99% upper ≤ 0.0101). Witness: all 20 planted-lock trains exceed c\* (min 3.84). Power 0.9998. Run on spot (venv_arsv2). |
| G4.family.D25 (stationary cells under D25) | **PASS** | c\* 1.4929. ε = 0: 0/1,200 (Poisson), 0/1,200 (gamma(4)). Every curve is monotone; the m_f0 readout is consistent with family detection. **Sensitivity cost of q99.5 vs q99 on the same trains** (q99 c\* 1.4406): at most 1–7 points of detection at the borderline ε (e.g. Poisson 1/3 κ = 4 at ε 0.05: 0.485 vs 0.560; 2/5 κ = 4: 0.915 vs 0.960). ε₅₀ vs the old G4.family (c\* 1.483) moves by ≤ 0.003 (Poisson 1/3 κ = 4: 0.0515 vs 0.0488). |
| G2.lock.D22 (schedule threshold, D22) | **PASS** | q99.5, 2,000 / 4,000, two independent sets, session 754312389's actual order. Set 0: c\* 1.4738 (λ̂_LOO 1.4738, gamma(4) 1.3969, Poisson 1.3793); set 1: 1.4417. **c\*_sched = 1.4738** (the larger); the same calibrations' q99 c\* = 1.4433. Validation per 4,000 under both sets: Poisson 8/8, gamma(4) 8/14, λ̂_LOO 18/30 (Wilson 99% upper ≤ 0.0119). The legacy p-adic witness fires. Power 0.99925. As D21 found, the λ̂_LOO calibrator sets the threshold. |
| G4.sched.D22 (schedule cells under D20 lines and D22) | **PASS** | Threshold 1.4738 (q99 counterpart 1.4433; G4.family used 1.3753). ε = 0: 1/800 (Wilson 99% upper 0.0106); m_f0 consistent. **q99.5 vs q99 on the same trains:** at most 3–5 points at the borderline ε (1/2 κ = 4 at ε 0.05: 0.835 vs 0.865; 1/3 κ = 4: 0.570 vs 0.605). **vs G4.family's schedule cells:** κ = 4 ε₅₀ is nearly unchanged (1/2: 0.038 vs 0.036; 1/3: 0.0463 vs 0.0462). κ = 1 loses reach (1/2: 0.172 vs 0.150; 1/3: no longer reaches 50% by ε 0.2, was 0.20). 2/5 stays UNREADABLE. |
| G2.class.fresh (D18, N = 4,000) | **PASS as coded**; the rate row is **not certified** at the sealed bound | gamma(2), gamma(4), Hawkes 0.5 and Hawkes 0.8: 1,000/1,000 REJECT each, 0 misclassified (Wilson 99% upper 0.0066). UNDERPOWERED check: 100/100 trains of N_min/2 read UNDERPOWERED. Witness: legacy `_classify` labels gamma(4) GUE. **Rate negative:** 0 GUE/GOE, but 721/1,000 read UNDERPOWERED (qualifying events < 4,000), with 273 Poisson and 6 REJECT. The script's denominator counts the 721 non-evidence reads. On the 279 readable reads, 0 misclassified gives a Wilson 99% upper of 0.023 > 0.02. So the rate row is underpowered, not passed. **Will's call.** |

**Resolved by Will:**
- D4, applied as D14 (2026-10-19).
- The Hawkes power limit (N_min, D18), harmonic families (D18), and untestable fractions as UNREADABLE (D18), all
  2026-10-20.
- D19, D20 and the fundamental-naming limit (2026-10-21). Fundamentals are UNVALIDATED: report families only.

## Audit 2026-10-26: §7 convergence (sealed size and 2×) has not been run for G1–G4
- Spec §7 [S]: "Every gate reports the convergence of its own estimate at the sealed size and at 2× the size. A gate
  whose outcome changes between the two is void."
- The G0 gates compute it. These gate scripts write `convergence_agrees=True` as a **constant**, without a 2× run:
  `g1_units.py`, `g1b_origin.py`, `g2_class.py`, `g2_class_d16.py`, `g2_class_fresh.py`, `g2_lock.py` (both modes),
  `g3_regression.py`, `g4_family.py` and `g4_sensitivity.py`.
- So every committed G1–G4 result's `convergence_agrees: true` is **non-evidence**, not a check. The §7 clause is
  open for G1, G1b, G2, G3 and G4, and **the spec cannot be sealed** until it is closed or Will amends it.
- New scripts record it honestly (`g2_lock_d21.py`: `convergence_agrees=None`, "NOT RUN"). The committed results
  are left as written; this note supersedes their flag.

## Annotations 2026-10-28 (D23–D25, Will)
- **G2.lock.fresh stationary battery:** passed under the D15 design and is **superseded by D25**. That design's
  P(PASS | exact) was 0.62–0.80.
- **G2.lock.D21 FAIL:** its realistic P(PASS | exact) was 0.43, so the FAIL carries little information. It stays
  filed.
- **Six G0 rows** (picket, Fibonacci, circle, lock, zeta-rigidity, Fibonacci-rigidity) wrote convergence as a
  literal True. Their committed results count only once a fixed-code 1× / 2× pair exists.
- **G0.zeta-rigidity: PASS SUSPENDED.** It had no witness; the planted-effect witness under D25 must run and fail.
- **82fac631** is corrected from "fix" to "34d-type defect" (`sweep/CORRECTIONS.jsonl`).

## §7 convergence (D24), as pairs land (`gates/results/Convergence/result.json`)
- **AGREE:** G0.picket, G0.circle and G0.Fibonacci-rigidity (fixed-code 1× and 2×, spot venv_arsv2), and G1.units.
- **VOID: G0.Fibonacci.** It passes at 1× but **FAILs at 2×** (N = 20,000/ρ). The peak half is exact at both sizes;
  what fails is D3's "every strong maximum is explained" clause.
  - At 1×, all 418 maxima above 10× the median have measured/coherent ratios in 0.986–1.06.
  - At 2×, 5 of 839 maxima fall outside [0.8, 1.25] (range 0.60–1.34), at f = 0.448, 0.722, 0.894, 0.895 and 1.001.
  - Attribution pending, reported only: the candidates are the coherent model's truncated module (points with
    I ≥ 1e−12 of the top, band [−0.1, 2ρ + 0.1]) and the estimator.
  - Attribution (`diagnostics/fib_x2_attrib.json`, reported only):
    - Re-run at 2× with the reference module enlarged from amax = 200 to 400, then to 800: unexplained maxima go
      5 → 1 → 1.
    - **Four of the five are truncation of the D3 reference model**, which misses weak module points that become
      resolvable at 2×. They are not engine errors.
    - **One persists, at f = 0.72245**, with measured/coherent 0.673, stable from amax 400 to 800. Not explained by
      truncation; open (D3's nearest-maximum matching, or the engine).
  - **This blocks the seal** until Will rules on the successor: a larger amax, plus the open maximum.
  - **D26 (Will; post hoc): NOT_CONVERGED at both sizes, so the row is not graded under the committed rule**
    (`G0.Fibonacci.D26`, `.x2`).
    - The reference is every exactly enumerated module point with predicted height ≥ the background median. It is
      not converged:
      - at 1×, the coherent prediction moves 4.1% between M = 1,333 and 2M = 2,673 points (limit 2%), although all
        418 strong maxima are explained (ratios 0.986–1.046);
      - at 2×, it moves 32% between M = 2,669 and 2M = 10,647, and f = 0.72245 is again unexplained (0.672).
    - **f = 0.72245 diagnostic:** no single module point matches. The deep coherent sum (26,606 points down to 1/100
      of the floor) matches at 1.008, so the maximum is a cluster of ten sub-floor module points (|b| 755–5,023).
    - Reading: the detection-floor cutoff is the wrong reference rule for this quasicrystal, because many sub-floor
      points add coherently. **The G0.Fibonacci VOID stands, and its successor is Will's call** (for example, a
      floor lowered until M and 2M converge, committed first).
    - Note: the result files' outcome field reads FAIL; the row's own note reads NOT_CONVERGED, which is the
      operative label.
- **VOID: G0.lock.** PASS at 1× (N = 2×10⁴), FAIL at 2× (4×10⁴).
  - At 2× the planted lock **is** detected: C_h 4.60 > null q99 1.485, all harmonics positive.
  - But the argmax lands on the harmonic **2/3**, not 1/3, and the row's pre-D18 criterion requires argmax = 1/3.
  - That is a fundamental-naming criterion, which the D20 note rules unvalidated. At family level (D18, as G4) the
    row would pass. The red path (background only) and the unfolded refusal hold at both sizes.
  - **D27 (Will; post hoc, labelled): re-graded at family level (D18). AGREE: PASS at 1× and 2×.**
    - Same trains, and the row's committed nulls reused (q99 1.4169 at 1×, 1.4846 at 2×).
    - Both sizes find the family {1/3: 1/3, 2/3, 1}. The red path (background only) has no family at either size,
      and the unfolded refusal holds.
    - **Fundamental naming is unstable**, as Will directed us to record: the argmax is **1/3 at 1× and the harmonic
      2/3 at 2×** on the same planted lock.
    - Observed, not explained: at 2× a second above-threshold family **{1/2}** appears in this single read of a
      1/3-only train. It is a candidate false family (the threshold's per-read false-positive rate is about 1%),
      reported for the record.
- **G0.zeta-rigidity: AGREE, suspension lifted (D25 condition met).** PASS at 1× (2,000 zeros) and 2× (4,000). The
  planted-effect witness (2% of zeros deleted) fails **both** the rigidity criterion and A3 completeness at both sizes.
- **AGREE:** G1b.origin.
- **AGREE: G0.Poisson; G2.rate.row** at 56 trials: qualifying events min 9,312; 976 Poisson, 24 REJECT, 0 UNDERPOWERED, 0 GUE/GOE.
- **AGREE: G2.class.fresh** at N = 8,000: every renewal and Hawkes negative 1,000/1,000 REJECT; rate 986 Poisson, 14 REJECT, 0 UNDERPOWERED, 0 GUE/GOE.
  - The 1× rate row's certification is G2.rate.row's (PASS), and its own 2× pair is on char.
- Pending: G0.jitter (2×; G0.lock's fixed-code 1× is PASS); G3, D22 and both
  schedule pairs; the D25 battery and the G4 stationary pair.

## D28 dispositions and known limitations (2026-10-28, Will)
- **Fixed:** A5, A6 (segmented lattice detector computed; affected rate negatives re-run), A7, B1 and B2.
- **C1–C4:** dispositions in ENGINE_V2_SPEC D28. None touches H1.
  - C1: G1b's C_unf = 0.0 on non-rigid inputs is N/A, not measured.
  - C3: G3's clock row is 1 deterministic read standing for 200.
- **Known limitation:** under q99.5, weak κ = 1 locks at 1/3 do not reach 50% detection by ε = 0.2 on the schedule;
  2/5 is unreadable on the schedule.
- **2026-10-28 (late morning):**
  - **G2.lock.D22 AGREE.** At 2× replicates (4,000 / 8,000) it passes with c\*_sched 1.4614, every row ≤ 51/8,000.
  - **G2.class.fresh AGREE**, with both sizes from A6-fixed code (identical labels).
  - **G2.rate.row:** the 1× A6 re-run passes with identical labels (994 Poisson, 6 REJECT). The pair is shown AGREE
    against the pre-A6 2×; the A6 2× re-run is on char and the pair is re-compared when it lands.
  - **G0.lock.D27 AGREE** (family level).
  - Pending: G0.jitter, G3, G4.family.D25 and G4.sched.D22 (2×); the A6 re-runs of the rate row at 2× and of N_min;
    G0.Fibonacci D29.
  - **G4.sched.D22 AGREE.** At 2× replicates (400 per cell; threshold 1.4614 from G2.lock.D22.x2) it passes:
    ε = 0 4/1,600 (Wilson 99% upper 0.0084), m_f0 consistent.
    - The known limitation is **borderline**: 1/3 κ = 1 reaches 50% at ε₅₀ = 0.189 at 2× (the 1× run, threshold
      1.4738, does not reach it by ε 0.2). The limitation stands as recorded and is threshold-sensitive at that
      edge. κ = 4 ε₅₀: 1/2 0.0375, 1/3 0.047 (1× 0.038, 0.0463).
- **D29 (G0.Fibonacci successor): the VOID does not lift** (`G0.Fibonacci.D29`, `.x2`).
  - **1×: part 1 FAIL**, with 417 of 418 strong peaks (height ≥ 10× floor) detected.
    - The pre-check passes (M vs 2M at the strong points: 0.75%), and the detected ratios run 0.986–1.046.
    - **The one miss is k = 1.44721 = 2ρ, the band edge.** D29's code enumerates strong points on (0, 2ρ], but the
      measured grid is [5/T, 2ρ) and a detected maximum must be an interior local maximum. No point at the edge
      could be detected.
    - **This is a construction defect in D29's implementation (this session's), not an engine result.**
  - **2×: part 1 NOT_CONVERGED.** The strong subset's reference moves **2.89%** between M (2,669 points) and 2M
    (limit 2%); the same edge point is missed; 828 of 829 are detected (ratios 0.989–1.070).
  - **Part 2 (descriptive):** 1×, 0 of 418 maxima unexplained. 2×, 1 of 839 (f = 0.7224, ratio 0.672; explained by
    the coherent sub-floor sum, D29 record).
  - **Part 3 (descriptive), the lowered-floor study** (M → 2M max change at the candidate maxima):

    | floor | 1× | 2× |
    |---|---|---|
    | /10 | 3.7% (4,216 → 16,862) | 5.0% |
    | /100 | 1.3% | 2.25% |
    | /1000 | 0.65% | 1.6% (84,150 → 336,538) |

  - **G0.Fibonacci stays VOID.** The successor (restrict the strong set to grid-interior points; a converged
    reference at 2×) is Will's call.
- **2026-10-29 01:xx — collected after the pause:**
  - **AGREE:** G4.family.D25 (2×, N = 4×10⁴: ε = 0 0/1,200 per background, c\* 1.567), G0.jitter, G3.regression
    (2×, N = 4,000) and G2.rate.row (the A6 2× re-run: 976 Poisson, 24 REJECT, 0 GUE/GOE).
  - **N_min A6 re-run** (rate negatives recomputed with the detector computed; same seeds): **N_min = 4,000,
    unchanged**, and every per-N count is identical (the diff is key order only). The rate negatives' non-rate chunks
    came from the workstation run and the rate chunks from spot venv_arsv2 (a mixed environment, recorded).
  - **§7 tally: 16 pairs AGREE.** G0.lock is superseded by D27 (AGREE). G0.Fibonacci is the one VOID (D30 next).
- **D30 (G0.Fibonacci final successor): PASS at 1× and 2×, so the VOID LIFTS** (`G0.Fibonacci.D30`, `.x2`).
  - The strong set (H·I ≥ 10× floor, clipped to the grid interior; the band-edge point 2ρ = 1.44721 is listed as
    clipped) is detected in full: **417/417 at 1× and 828/828 at 2×**.
  - Measured/predicted spans **0.995–1.003 (1×) and 0.996–1.009 (2×)**, inside [0.8, 1.25].
  - The reference at floor/1000 re-confirms between M and 2M at the strong points: **0.65%** (1×; 42,188 → 168,745
    points) and **0.85%** (2×; 84,150 → 336,538).
  - The Sturmian witness fails as required at both sizes.
  - The D26 (NOT_CONVERGED) and D29 results stay filed.


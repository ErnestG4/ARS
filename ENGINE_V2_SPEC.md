# ENGINE_V2_SPEC — the structure-factor engine (SEALED 2026-10-29; gates/SEAL.json)

**Status: DRAFT D1 (2026-10-17).**
- Written from `briefs/ENGINE_REPAIR_BRIEF.md` (body and §Amendments), DECISIONS.md, the Task 0 lineage and
  the Task 0b / tier-B findings.
- Brief A3 ordering: this draft → gates G0–G4 run on **synthetic data only** → seal → Task 3 reading rules →
  Task 3 → Task 4.
- **No S(f) is computed on real data before the substrate's Task 3 reading rule is committed** (brief
  amendment). The only real data allowed before the seal are the pvc-11 and Allen stimulus tables (timings,
  no spikes) for G2 (brief A5).
- This draft, with its gate criteria, is committed **before any gate is run**. Any later change is a numbered
  amendment in §12, with its reason and with whether a gate result had been seen when it was made.
- `[SRC n]` marks a formula whose primary-source check is pending (`inputs/sources/SOURCES.md`). A gate that
  rests on one cannot be sealed while it is UNVERIFIED.
- `[S]` marks a sealed number: it becomes binding at the seal, and is fixed in this draft unless amended.

---

## 1. Objects and units
- **Events.** A sorted array t_1 < … < t_N in a declared physical unit.
  - Ties are a data defect, not spacings of zero. The engine **refuses** input with ties unless the call
    declares a tie policy (the tier-B pulsar and `rtilde` findings).
  - Every refusal is counted in the output.
- **Unfolded coordinate x_k** (§3), in mean-spacing units. The span T = x_N − x_1 is in the same units.
- **Two modes, recorded on every output.**
  - **Unfolded mode** (the default): f is in cycles per mean spacing, and every output is unit-free.
  - **Physical mode:** f is in cycles per declared unit. f_base is a **declared physical quantity** with its
    unit (for example the stimulus frame rate in Hz). There is no default: a missing f_base is an error, and
    `f_base = 1.0` in the file's unit is refused unless it is declared physical. That default was the p = 7
    bug.
- **Provenance.** Every output carries `Unfolding` (the method, parameters and estimator, reusing the legacy
  `spacings.py` tag semantics), mode, f_base (physical mode), taper, K, T, N, the input sha256 and the engine
  version. Outputs with different `Unfolding` tags cannot be combined: combining them raises.

## 2. The observable: S(f)

### 2.1 Estimator
For taper j = 1..K, with h_j a taper function on the record [x_1, x_N]:

  J_j(f) = Σ_k h_j(x_k) e^{−2πi f x_k} − λ̂ · H_j(f),    H_j(f) = ∫ h_j(x) e^{−2πi f x} dx

  S_j(f) = |J_j(f)|² / Σ_k h_j(x_k)²,    S(f) = (1/K) Σ_j S_j(f)

- **Unfolded mode:** λ̂ = (N − 1)/T, which is ≈ 1. H_j is the taper's own transform. This is the DC-leakage
  subtraction the brief requires.
- **Physical mode with a rate model:** λ̂·H_j(f) is replaced by ∫ h_j(t) λ̂(t) e^{−2πi f t} dt. λ̂(t) is the
  external expected rate (§3.2) [SRC 4, Jarvis & Mitra 2001].
- **Tapers:** sine tapers h_j(x) = √(2/T) sin(π j (x − x_1)/T), j = 1..K [SRC 5].
  - Their transforms are closed-form, so the subtraction is exact and needs no grid.
  - Default K = 5 [S]. "Untapered" means K = 1 with h ≡ 1/√T on the record (used by the CUE gate).
- **Normalisation.** For a unit-rate Poisson process, E|J_j|² = ∫ h_j² = 1, and Σ_k h_j(x_k)² is its
  unbiased estimate. So S(f) has mean 1 and, for f ≫ 1/T, follows the Gamma(K, 1/K) law
  [SRC 4: the stated asymptotic χ²_{2K}/2K].
- **Large phases (F14, construction rule).**
  - The phase f·x_k is reduced mod 1 before the exponential:
    - for a rational f = a/q, by exact integer arithmetic on ⌊x_k⌋ plus a long-double fractional part;
    - otherwise in `np.longdouble`.
  - A self-check compares 64 random (f, k) pairs against `mpmath` at 30 digits on every call. A phase error
    above 1e−9 cycles raises.
  - GPU or NUFFT acceleration is allowed only after it agrees with this direct sum to 1e−9 relative in S on
    the G0 frequency sets (gate G0.N).

### 2.2 Consistency identities (code checks, not evidence)
- **Phase moments.** With w_k = h_j(x_k), φ_k = {f x_k}, and m_n = Σ_k w_k e^{2πi n φ_k} / Σ_k w_k, the
  identity |m_n|² (Σw)² / Σw² = S_raw,j(n f) holds with the **same weight vector**.
  - S_raw is S before the λ̂H subtraction.
  - It is checked to 1e−10 relative on every gate input.
- **Symmetry and positivity.** S(−f) = S(f), and S ≥ 0.

### 2.3 What S is not
- K(τ) is S at unit density with τ = f, plotted under declared RMT smoothing conventions. It is never a
  second line of evidence (brief Task 1.4).
- Frequency bins or Farey points are samples of one spectrum. They are never counted as independent tests.
  Every multiple-comparison step uses the max statistic over the read set (§4.4).

## 3. Unfolding

### 3.1 Local unfold (the default)
- **Spacings** s_k = t_{k+1} − t_k.
- **Smoothed local spacing** m_k = Σ_j G_σ(j − k) s_j / Σ_j G_σ(j − k), with a Gaussian kernel **in event-index
  units**, σ_u events [S, default σ_u = 50]. Near the ends the kernel is truncated and renormalised; the
  first and last 2σ_u spacings are dropped from every statistic, and the drop is counted.
- **Unfolded coordinate** x_k = Σ_{j<k} s_j / m_j.
- **Unit invariance.** The bandwidth is in event counts, so unit invariance holds by construction (G1).
- **The unfold is a high-pass** (brief amendment). To first order in the density fluctuation, the unfolded
  spectrum is S_unf(f) ≈ |1 − G(f)|² S(f), with G(f) = exp(−2π² σ_u² f²) the kernel's transfer function in
  index space.
  - The sealed read floor is f_min = √(ln 200 / (2π²)) / σ_u ≈ 0.518/σ_u, where |1 − G|² ≥ 0.99 [S].
  - **Nothing below f_min is read**, in any gate or any reading rule.
  - The first-order derivation is checked by G0.GUE-local (§9).
- **Stated limit** (brief amendment): within a single spike train, a rate change and clustering on the same
  timescale cannot be told apart. Both are removed below f_min and confounded above it. Only trial structure
  (§3.2) separates them.

### 3.2 External-rate (PSTH) unfold, for trial-structured data
- **Rate:** λ̂_LOO(t) for the event's own condition, from all **other** trials of that condition
  (leave-one-trial-out, so a trial never unfolds itself).
  - It is smoothed with a Gaussian kernel whose width is the time containing k_p pooled events [S, k_p = 20].
  - So this bandwidth is also in event-count units.
- **Coordinate:** x(t) = ∫_{trial start}^{t} λ̂_LOO(s) ds, within each trial.
- **Never across trials.** S is computed per trial segment, each with its own tapers, and averaged over
  segments. It is **never** computed on concatenated trials: junctions create structure (F10 lesson). The
  segment span T_seg sets the resolution (§4.2).
- A trial with fewer than N_seg,min = 30 events [S] is dropped, and the drop is counted.
- **Physical-mode alternative:** the Jarvis & Mitra subtraction in §2.1, with the same λ̂_LOO.

### 3.3 Forbidden constructions (from 0b and tier B; construction-time rules)
- **F02:** global-mean normalisation of a non-stationary train.
- **F03:** any map `t·f − 1` followed by per-band normalisation.
- **F10:** pooling trains, trials or objects before S.
- **F12:** stride decimation, caps and positional slicing before any statistic.
- **F01:** clipping a quantity that can be negative.
- **F22:** a bin or window grid anchored on the data's own origin and not averaged over the phase, read against a
  calibrator that randomises the phase (G1b).
- **F22, by default (D11):** any lattice-sensitive shape (positional cells anchored at the data's origin or a fixed
  coordinate) without phase averaging, at any window length, whatever its calibrator.
- **F22, by construction (D12, narrowed by D13):** any position-anchored windowed or gridded statistic without phase
  averaging built in, lattice-sensitive or not. A G1b (b) result does not stand in for the averaging. Blocks of
  exactly k consecutive events (index-anchored) are exempt; they take the start-index check of D13.

## 4. The arithmetic axis

### 4.1 Grid
- **Read band:** f ∈ [f_lo, f_max].
  - f_lo = max(f_min, 5/T) [S]. The 5/T excludes DC leakage.
  - f_max = 1 in unfolded mode [S]; declared per substrate in physical mode.
- **Dense grid:** spacing W_res/2, where W_res is the resolution width (§4.2). This is for display and for the
  class templates.
- **Farey points:** f = (a/q)·f_base for the reduced fractions a/q of order ≤ Q_max inside the read band.
  f_base = 1 in unfolded mode, so the points are fractions of the mean rate.

### 4.2 Resolution and Q_max
- **Resolution width:** W_res = (K + 1)/T [SRC 5]. This is the full main-lobe width of the K-sine-taper
  estimate; c_W = K + 1.
- **Q_max:** adjacent fractions in the Farey sequence of order Q are at least 1/Q² apart. So
  Q_max = ⌊√(T / c_W)⌋ [S].
- **No per-fraction exceptions** in v2.0 [S]. A low-q fraction is not read beyond Q_max.

### 4.3 Contrast statistic (the arithmetic readout)
- **Controls for a/q.**
  - Candidate frequencies f_c lie in the two Farey gaps adjacent to a/q.
  - Each f_c is at least W_res from **every** Farey point of order Q_max, and from every harmonic image
    n·(a/q), n ≤ n_h, inside the read band.
  - Controls are spaced W_res apart, so they are roughly independent.
  - a/q is **testable** only if it has at least M_min = 8 controls [S]. So mostly low-q fractions are
    testable (brief amendment); the testable set is reported.
- **Contrast at one frequency:** C(f) = ln S(f) − median_c ln S(f_c).
- **Harmonics judged together** (brief amendment). Locking at f0 = a/q produces lines at n·f0. The readout
  is C_h(a/q) = (1/n_h) Σ_{n=1}^{n_h} C(n f0), over the harmonics inside the read band, with
  n_h = min(4, ⌊f_max q / a⌋) [S]. Each harmonic uses its own controls.

### 4.4 Decision threshold (committed before computing on real data)
- **Statistic:** the max of C_h over the testable set.
- **Threshold c\*(T):** the 0.99 quantile [S, α_fw = 0.01] of that statistic under the **worst** member of the
  G2 negative battery. It is computed at the substrate's T and K with 1,000 replicates [S].
- The procedure is sealed here; the number at a given T is computed under it in the Task 3 reading rule,
  before any real S is computed.
- **Locking is read only as:** max C_h > c\*, with the attributing fraction named. Its harmonics must all be
  positive [S].

## 5. Short-range witness
- ⟨r̃⟩ and the NNS histogram are computed on the same unfolded x, with references from
  `sweep/tierB/constants.json` (Atas 2013, sourced).
- They are witnesses only, never a verdict.
- Large-N values apply to large-N data, and the surmise value is never used as a large-N reference (tier-B
  F09).

## 6. Verdicts

### 6.1 Readouts
1. **Class distance.** Band-average S in bins of width 0.05 over [max(f_lo, 0.05), 2] in unfolded mode.
   - d_T = mean over bins of (ln S̄_bin − ln T_bin)², for each template T:
     - Poisson: 1;
     - GOE: the form factor [SRC 3];
     - GUE: the form factor [SRC 3].
   - **Acceptance radius:** d_accept,T(N) is the 0.99 quantile of d_T over 1,000 replicates of T itself, at
     the same N, unfold and K [S].
2. **Lattice detector.** It fires if S(m) at any integer m in [1, 2] exceeds 10× the median of S over the
   dense grid at distance ≥ 3W_res from all integers [S]. A firing lattice detector forbids every class
   template.
3. **Locking** (§4.4).

### 6.2 Decision lattice
- A class label is assigned only if:
  - exactly one template is accepted (d_T ≤ d_accept,T), and
  - the lattice detector is silent.
- Two or more accepted templates give **AMBIGUOUS**, with both named.
- None accepted gives **REJECT**.
- **A perfect clock must read LATTICE, never GUE** (G3).
- **Every detector is a `DetectorSpec`** (legacy `detector_spec.py` semantics), with:
  - a declared positive set;
  - a declared negative set, including the nearest confusable;
  - both rates measured in G2 / G4 before it is certified.

## 7. Implementation rules (construction-time; from the 0b, tier-B and tier-C families)
- **One implementation per estimator** (F09). Gates import the same functions that reading rules use. No
  copies.
- **Fail closed** (F16).
  - Every exception propagates.
  - Every drop (ties, short trials, edge spacings, untestable fractions) is counted in the output.
  - Nothing returns a substituted value.
- **No absolute paths and no `sys.path` edits** (F17).
  - Inputs are passed by path plus sha256 and verified at open.
  - The engine imports nothing from the legacy tree.
  - The T17-self audit runs on every gate run: every module's file must resolve inside ARSv2, the stdlib or
    the venv.
- **Nulls and replicates** (F08). No z-score against fewer than 100 draws. Empirical p-values use
  (1 + #)/(1 + N) and are never read below 1/(1 + N).
- **Reference formulas** (F19, F20). Each sits in one module, with its `[SRC n]` citation, and is
  numerically tested against an independent evaluation (quadrature or exact finite-N) in G0.
- **Precision and grids** (F14 tier B, never swept). Every gate reports the convergence of its own estimate
  at the sealed size and at 2× the size [S]. A gate whose outcome changes between the two is void.
- **Error models** (F13). Gate tolerances use the replicate SE, and replicates are independent by
  construction. No fit covariance is used as an error bar.
- **Runtime guards** (brief Compute, A7):
  - a per-worker memory cap (`RLIMIT_AS`);
  - the worker count set from `MemAvailable`;
  - chunked checkpoints, written per chunk, with resume byte-identical;
  - GPU only on the workstation;
  - char for long, light batteries.
- **Pinned environment.** Interpreter, numpy, scipy and cupy versions are recorded in every gate and read
  output. A double read runs on a single pinned environment and must be bit-identical.

## 8. Gate conventions
- **Passing is by equivalence, not by failing to reject** (the review's "pass-by-not-rejecting"). A gate
  passes only when the 99% confidence interval of the estimate lies **inside** the declared margin around the
  known answer.
- **Every gate has a witness that must fail**: an input on which the same test must come out FAIL. A gate
  whose witness passes is void.
- **Simultaneous intervals.** A gate with several bins or blocks uses Bonferroni-simultaneous 99% intervals over its bins. Without that, about 1% of the bins of a correct engine would fail.
- **Calibration and validation are separate.** Any threshold calibrated from replicates (c\*, d_accept) is validated on a disjoint replicate set with different seeds. Its false-positive rate is read only on the validation set.
- **Seeds:** `np.random.default_rng([20261017, gate_id_crc32, replicate])` [S]; the validation sets add 1 to the first word.
- **Sizes:** the sealed size and 2× it (the convergence rule in §7).

## 9. G0 — known answers

| id | input | estimator | pass (equivalence) | witness that must FAIL |
|---|---|---|---|---|
| G0.CUE | Haar U(N) (QR of complex Ginibre with the phase correction), N ∈ {64, 256, 1024}; 4,000 / 1,000 / 250 replicates. x = Nθ/2π. | **Untapered** (brief amendment), f = n/N, n = 1..2N, in 32 blocks of N/16 consecutive n | For every block: the simultaneous 99% CI of mean(S/exact) lies within 1 ± 0.03, with exact = min(n, N)/N [SRC 1] | The same test on i.i.d. uniform phases (Poisson on the circle) must fail in every block with n ≤ N/4 |
| G0.COE | COE(N) (U = VᵀV, V Haar), same N, replicates and blocks | untapered | The simultaneous 99% CI of mean(S/exact) within 1 ± 0.03, with the exact finite-N value [SRC 2] | CUE eigenphases scored against the COE answer must fail in the blocks with n ≤ N/4 |
| G0.GUE-sc | GUE(N) with the generator's stated variance, and its semicircle radius checked first (the F19 radius lesson); N ∈ {400, 1600}; 2,000 / 500 replicates; semicircle-unfolded, central 80% by index [S] | K = 5 | In 0.05-wide bins over τ ∈ [0.1, 0.9] ∪ [1.1, 2]: the simultaneous 99% CI of the bin mean within ±0.04 of K_GUE [SRC 3] | Poisson scored against K_GUE fails in every bin τ < 0.6 |
| G0.GUE-local | GUE N ∈ {1600, 3200}, 500 / 250 replicates, central 80%, then the local unfold (§3.1) with σ_u = 50 | K = 5 | As GUE-sc, for τ ≥ max(0.1, f_min); and the bin-wise difference from the semicircle unfold of the same matrices within ±0.03 | A σ_u = 2 unfold (f_min ≈ 0.26) must fail the K_GUE comparison in the bins τ ∈ [0.1, 0.2] |
| G0.GOE | GOE, as GUE-sc | K = 5 | ±0.04 of K_GOE [SRC 3] | GUE scored against K_GOE fails at τ ∈ [0.1, 0.5] |
| G0.Poisson | rate-1 Poisson, N = 10⁴, 200 replicates | K = 5 | K·S(f) at frequencies thinned to spacing ≥ W_res over [max(5/T, 0.01), 1]: KS against Gamma(K, 1) with D ≤ 1.63/√n in ≥ 190/200 replicates; and the 99% CI of the mean of S within 1 ± 0.02 | GUE scored the same way fails in ≥ 190/200 |
| G0.picket | x_k = k, N = 10⁴ | K = 5 | S(m) at m = 1, 2 equals the value computed from the taper weights, (1/K) Σ_j \|Σ_k h_j(k) − λ̂H_j(m)\|² / Σ_k h_j(k)², to 1e−6 relative (even-index sine tapers contribute ≈ 0 at the integers); and S ≤ 1e−3 × S(1) at every grid f at distance ≥ 3W_res from the integers | The peak test on the jittered clock with σ = 0.2 must fail |
| G0.jitter | x_k = k + ε_k, ε ~ N(0, σ²), σ ∈ {0.05, 0.1, 0.2}, N = 10⁴, 200 replicates | K = 5 | Off-integer bins (≥ 3W_res from the integers): the simultaneous 99% CI within ±0.03 of 1 − e^{−(2πσf)²} [SRC 7]; at the integers m where e^{−(2πσm)²}·S_picket(m) ≥ 100, the peak ratio S(m)/S_picket(m) within ±5% of e^{−(2πσm)²} | The σ = 0.1 data scored against the σ = 0.2 answer must fail |
| G0.Fibonacci | Fibonacci cut-and-project chain, N = 10⁴ [SRC 6] | K = 5 | The 10 strongest predicted Bragg wave numbers in (0, 2] carry peaks within ±5% of the predicted relative intensities; no peak > 10× background outside the predicted module | A Sturmian chain with a different slope scored against the Fibonacci module must fail |
| G0.circle | Circle map θ_{n+1} = θ_n + Ω − (κ/2π) sin 2πθ_n, κ = 0.9, Ω at the midpoint of the p/q tongue (found by bisection on the rotation number) for p/q ∈ {1/2, 2/3, 3/5}. Events are the **linearly interpolated** integer crossings of the lift θ (brief amendment), N = 10⁴. | K = 5 | Physical mode (f_base = drive frequency): a line (S > 100× the median of S at grid frequencies ≥ 3W_res from every predicted line) at every multiple of 1/q ≤ 2, and S ≤ 1e−3 × the strongest line at every such grid frequency. Unfolded mode (density p/q): the same with lines at multiples of 1/p. The gate is tagged with its mode. | A p/q prediction scored against p'/q' data must fail |
| G0.N | — | GPU or NUFFT acceleration (if used) | Equal to the direct sum to 1e−9 relative in S on every G0 frequency set | A float32 accelerator path must fail |

**Sources gate the seal.** A G0 row whose answer carries an UNVERIFIED `[SRC n]` cannot be sealed.

## 10. G1–G4

**G1 — unit invariance.**
- The same events in s and in ms (×1000) give unfolded-mode outputs (S on the grid, every readout, every
  verdict) equal to 1e−12 relative.
- Physical-mode outputs transform exactly: f → f/1000, with S unchanged.
- **Witness:** the same check on legacy `padic_amplitude_v4` must fail. (It is imported from a pinned scratch
  archive under the T17-self audit.)

**G1b — origin / translation invariance** (added by D9, Will's round 56; part (b)'s threshold recalibrated by
D10, round 57; applied by default to every lattice-sensitive shape at every window length, arm N units, and a
powered-control requirement on (b), by D11, round 59; every windowed statistic phase-averaged by construction,
with (b) a check read only where the positive control is powered, by D12, round 61; D12 narrowed to
position-anchored windows, with index-anchored blocks exempt and checked on the starting index, by D13, round 62;
not yet run).
- **By construction (D12, narrowed by D13).** Every position-anchored windowed or gridded output is phase-averaged
  by construction (offsets spread uniformly over a full cell, or a random origin per window or per call). Neither a
  declared dependence nor a pass of (b) replaces the averaging. (b) checks the averaging and is read only at an
  (n, L) where the A9.5 positive control is powered (round 59's power map, D12); elsewhere its result is reported
  as unpowered.
- **Index-anchored blocks (D13).** A block of exactly k consecutive events (block m holds events m·k + j …
  (m + 1)·k − 1 + j) is exempt from phase averaging. It must pass an origin-shift check on the starting index j
  wherever the positive control has power. That control is round 63's (PATTERNS.md A9.6; power map in D13).
  It is powered for 3 ≤ k ≤ 200 at n ≥ 100 (and at n = 50 for k = 5). It is unpowered at n = 25, at n = 50 for
  k = 3, and at k = 2 at every n, the last by the symmetry erratum (Will: no post-hoc plant change). The check
  covers exactly structure phase-tied to the start index; other index structure is start-invariant by definition
  (D13).
- **Requirement.** Outputs must not depend on the grid origin or the window phase unless the dependence is
  declared. A declared dependence names its anchor (first event, a fixed coordinate, an event index) and its cell
  (bin width or window length), and is carried in the output's provenance.
- **(a) Translation.** The same events shifted by u ∈ {0, 1/8, …, 7/8} mean spacings, in unfolded mode, give
  outputs (S on the grid, every readout, every verdict) equal to the unshifted ones: S within 1e−9 relative;
  C_h and template distances within 1e−9 absolute; the lattice decision identical (the D6 (b) tolerances; a
  shift by k/8 is not exact in binary once added to large coordinates). S(f), the contrast and the lattice
  detector read |Σ_k h(x_k) e^{2πif x_k}|², which a common shift does not change, so a failure here is a defect,
  not a tolerance question.
- **(b) Any gridded or windowed output** (binned counts, count variance, Fano factor, block sums, per-window
  statistics that re-origin events) is tested by the T22 origin-shift red path (`sweep/anchoring/t22.py`,
  PATTERNS.md A9–A9.4): the same input with the grid origin moved by u (translation, and a sentinel event that
  moves a first-event anchor), on a realistic rigid spectrum (GUE bulk, semicircle-unfolded), output by output.
  - Statistic: per replicate, the maximum shift m = max_u |stat(u) − stat(0)|; the output's statistic T is the
    median of m over 20 replicates.
  - Threshold (D10): θ = the larger of the 99th percentiles of the same m under two translation-invariant nulls,
    Poisson and CUE with a random rotation per sample (R = 400 each), at the output's own window length(s) and
    sample size.
  - An undeclared output with T > θ fails G1b.
  - Units follow the arm that T22's A9.4 witness selects: the output's own units (arm A), or else each input's
    replicate SE (arm N).
  - (Before D10, the A9.3 rule was T / SE ≤ 1, SE = sd over the 20 replicates.)
- **Witness (must fail).** A jittered lattice x_k = k + 0.3·N(0, 1) counted in integer windows of L = 10 anchored
  at 0 (and, separately, at the first event).
  - Under D10 its count variance must read RED against the null threshold, and the same count variance averaged
    over 64 grid phases must not.
  - The A9.3 measurements were D = 9.97 on the lattice, 0.67 on Poisson and 0.42 for the 64-phase average.
  - A G1b run whose witness does not split is void.
- **Calibrator rule.** The calibrator for any windowed statistic must reproduce the real data's anchoring (the
  same grid rule, anchored the same way on each calibrator sample as on the data, e.g. on the sample's own first
  event or its own N̄(t₀)), **or** the estimator must average over the phase (offsets spread uniformly over a full
  cell, or drawn at random). A calibrator that rotates or translates its samples at random while the estimator
  fixes the grid on the data's origin is refused: the calibrator then averages over a phase the data does not,
  and cannot see a phase-locked grid.
- **Limit (A9.3; kept by D10).** For windows of ≲ 3 mean spacings the A9.3 per-replicate rule had a stationary
  floor of about one SE (measured 1.3–1.5 at L = 3). Such an output must average over the phase; D10 keeps this
  requirement whatever the recalibrated threshold reads.
  - The L = 10 at which T22 and this witness run was chosen post hoc. It was picked after the L = 3 witness void,
    on synthetic controls only (D10).

**G2 — nuisance known-negatives.** N and protocol are matched to the real substrates; 1,000 replicates each.

| negative | construction | must NOT happen | attribution required |
|---|---|---|---|
| G2.rate | Inhomogeneous Poisson whose rate follows an OSI-like tuning over stimulus conditions (8 orientations, rate ratio up to 10 [S]), trial-structured | Locking above c\*; a class label other than Poisson / REJECT under the PSTH unfold | Rate structure is removed by the PSTH unfold; it lives below f_min under the local unfold |
| G2.renewal | Gamma renewal (shapes 2, 4) with a refractory dead time of 0.1 mean spacing | Locking; a GUE or GOE label (the nearest confusable: its low-f dip resembles the ramp) | A smooth renewal spectrum, attributed |
| G2.schedule | Poisson whose rate follows the real pvc-11 and Allen protocol timings (brief A5: timing tables only) | Locking at non-protocol fractions | Protocol lines named in physical mode |
| G2.hawkes | Exponential-kernel Hawkes, branching ratio 0.5 and 0.8 | Locking; a class label | Broad low-f excess |

- **Pass:** on the **validation** replicates (§8), the false-positive rate of each forbidden outcome is
  ≤ 0.01, with its 99% Wilson upper bound ≤ 0.02.
- The worst negative sets c\* (§4.4).
- **Witness:** the same battery read with legacy `joint_q_profile` / `_classify` must produce a forbidden
  class label on G2.renewal (expected from the 0b F06 RED).

**G3 — defect regression.**
- **v1 must show its defects:**
  - legacy `joint_q_profile`'s ks_gue_med per band is flat across bands **up to truncation** (brief amendment
    wording), with every band pairwise KS ≤ the α = 0.01 critical value;
  - legacy `_classify` labels a perfect clock and a jittered clock as a class.
- **v2 must separate them:** the clock reads LATTICE, GUE reads GUE, and Poisson reads Poisson.
- v1 is imported from a pinned scratch archive under the T17-self audit.

**G4 — sensitivity.**
- **Plant locking:** a fraction ε of events is phase-locked to f0 = a/q, for a/q ∈ {1/2, 1/3, 2/5}. Their
  phase {f0 x} is drawn from a von Mises distribution with κ ∈ {1, 4}; the rest is background. Backgrounds:
  Poisson, gamma(4) renewal and G2.rate.
- **Report** the detection probability at c\* against ε ∈ {0, 0.01, 0.02, 0.05, 0.1, 0.2}: the detection
  curve.
- **Pass:**
  - at ε = 0, the FPR ≤ 0.01 (the witness that the threshold holds);
  - the curve is reported with Wilson intervals;
  - ε₅₀ (50% detection) is stated per background.
- There is no minimum-power requirement. G4 characterises; it does not certify locking.

## 11. Where it lives and how it runs
- **Code:** `ARSv2/engine/`. Modules: `sf.py` (estimator, tapers, phase reduction), `unfold.py`,
  `farey.py` (grid, Q_max, controls), `contrast.py`, `verdict.py`, `refs.py` (reference formulas with
  `[SRC]`), `audit.py` (T17-self, refusals, provenance).
- **Gates:** `ARSv2/gates/`. Results go to `gates/results/<gate>/` with plots, per-chunk JSON and the pinned
  environment.
- **Compute:**
  - workstation CPU and GPU for CUE/GUE replicates;
  - char for the G2 batteries and the c\* calibration;
  - memory guards as in §7.

## 12. Amendments

**Numbering note (2026-10-19, before the seal; Will).** Two sessions wrote amendments here.
- D9–D13 come from the specarith session (G1b and F22: rounds 56–62). They are kept exactly as written.
- The D4 locking-mode entry applied on 2026-10-19 was first written as a **second "D9"**. It is now **D14**.

Old → new:

| was | now | where the old number also appears |
|---|---|---|
| D9 (2026-10-19): "D4 applied with Will's scoping rule" | **D14** | commit messages `892e751`, `da67660` ("G1 under D9 FAIL"), `457cb69` ("G1 PASS under D9"), `b18b212` ("per D9"); these are immutable, so read their "D9" as D14 |
| `gates/results/sealed_fail/G1.units.D9.json` | `G1.units.D14.json` | — |
| `gates/g0_d9.py` | `gates/g0_d14.py` | the G0.lock run started from the old filename (same code apart from its docstring) |

Every other "D9" in this repository is the specarith session's G1b entry.

### D2 (2026-10-17)
- **D2-a, sources** (`inputs/sources/SOURCES.md`; made before any gate that uses them ran).
  - [SRC 1] VERIFIED: Diaconis & Evans 2001, Thm 2.1(b), confirmed by Haake et al. 1996 eq. (45).
  - [SRC 2] VERIFIED: Haake, Kuś, Sommers, **Schomerus**, Życzkowski 1996 (chao-dyn/9603006) eq. (48).
    It is derived for even N, so `refs.coe_S` refuses odd N; the gate sizes are even.
  - [SRC 3] VERIFIED from Guhr, Müller-Groeling & Weidenmüller 1998 eq. (3.42), with the convention
    K = 1 − b and τ in Heisenberg units. Mehta is not read.
  - [SRC 4] VERIFIED (physics/0002053). Jarvis & Mitra use Slepian tapers, and χ²_{2K} is asymptotic: their
    eqs. (37)/(39) lower the degrees of freedom for finite spike counts. So the Gamma(K, 1/K) reference in
    §2.1 is an asymptotic statement for the sine tapers.
    - G0.Poisson tests it directly at N = 10⁴.
    - Task 3 reading rules on short trains must use the finite-count correction or a simulated null at the
      train's own N.
  - [SRC 5] VERIFIED (author preprint). The source states per-taper window locations, not a bandwidth formula.
    W_res = (K + 1)/T is a **reading** of those locations (taper j concentrated at ±j/(2T), so the K-taper
    estimate spans about (K + 1)/(2T) on each side). It is labelled derived, not quoted.
  - [SRC 6] VERIFIED: Baake & Grimm 2012 eq. (13); Grimm & Baake 2014 eq. (11).
  - [SRC 7] VERIFIED for the general displacement formula (Baake, Birkner & Moody 2010, Example 8). The Gaussian
    unit-lattice case is a one-line derivation: |ν̂(f)|² = e^{−(2πσf)²}.
- **D2-b, G0.Fibonacci "unexplained peak" clause** (made **after** seeing the D1 FAIL, kept in
  `gates/results/sealed_fail/`).
  - The D1 implementation judged visibility on an absolute scale, and marked as unexplained 5+ maxima that sit
    within 0.25 W_res of module points whose predicted relative intensity matches the measured height to ~3%.
  - The engine read those peaks correctly; the clause's implementation was wrong.
  - Successor: a local maximum above 10× the median is explained when a module point within W_res has
    predicted I/I0 within a factor 2 of the measured S/S0.
- **D2-c, G0.circle tongue search** (made **after** seeing the D1 FAIL).
  - The D1 harness assumed Ω = p/q lies inside the p/q tongue. At κ = 0.9 it does not for 2/3: both
    bisections collapsed onto Ω = 2/3, where the orbit is not locked.
  - Successor: scan Ω ∈ p/q ± 0.05 for an inside point, then bisect each edge from it. The midpoint rule is
    unchanged.
  - **Correction to D2-c's stated cause** (found when the successor raised "no Ω with rotation number 2/3").
    The rotation estimate (θ_n − θ_0)/n is exact for a locked period-q orbit only when q | n. D1 used
    n = 20,000, so a locked q = 3 orbit read about 1e−4 off and never passed the 1e−7 "inside" test. This is
    why 1/2 and 3/5 passed (2 and 5 divide 20,000) and 2/3 did not. Fix: n is rounded down to a multiple of q.
  - **And the correction overstated.** The successor run found the 2/3 tongue at κ = 0.9 to be
    [0.639560, 0.662422], so Ω = 2/3 **is** outside it. Both defects were present, and either alone would have
    failed the row. Both fixes (the scan and q | n) are needed.
  - The successor passes (`gates/results/G0.circle/result.json`).
- **D2-d, harness:** the T17-self audit judges the Debian `sitecustomize` symlink by its unresolved stdlib path.

### D3 (2026-10-17): G0.Fibonacci successor, after seeing the D2 FAIL
- **What D2 left.** One "unexplained" maximum, at f = 1.17306 (`gates/results/sealed_fail/G0.Fibonacci.D2.json`).
  It is a genuine module peak (predicted I/I0 = 3.7e−6) plus the sidelobe of the strongest peak 5.2 W_res
  away. Measured 8.3e−6 is just outside D2-b's factor-2 band.
- **Why not another tolerance.** A third ad-hoc tolerance would fit the gate. D3 replaces the peak-by-peak
  clause with the full coherent known answer, which includes leakage.
- **The known answer.** J_pred,j(f) = Σ_{k∈M} A(k) H_j(f − k) − λ̂ H_j(f), where:
  - A(k) is the complex Fourier–Bohr amplitude of Baake & Grimm 2012 eq. (13), including its phase
    e^{πik⋆(τ−2)}. It was code-checked against its definition (1/L) Σ_x e^{−2πikx} on a separate
    L = 2·10⁵ set: ratio 1.00001 at 6 peaks; k = τ extinct.
  - M is the module points in [−0.1, 2ρ + 0.1] with I ≥ 1e−12 I0, and A(−k) = conj A(k).
  - S_pred = mean_j |J_pred,j|² / Σ_x h_j(x)².
- **Pass:**
  - the top-10 relative-intensity clause, unchanged;
  - every local maximum of the measured S above 10× the median lies within W_res of a local maximum of
    S_pred, and S/S_pred there is in [0.8, 1.25].
- **Witness:** unchanged.

### D4 — PROPOSED (2026-10-17); applied by Will 2026-10-19 with a scoping rule as **D14**: where the locking readout may run
- **Finding** (synthetic only, 2026-10-17). The local unfold divides by a spacing mean estimated from the same
  train. On a noisy train that estimate has relative noise σ_m ~ 1/√σ_u, and integrating it is a random time
  warp.
  - Its displacement over the record is a random walk with variance ∝ T, **independent of σ_u**: measured
    sd ≈ 50 units at T = 2·10⁴ for σ_u = 10, 50 and 200, and 40 for σ_u = 1,000.
  - It erases phase-coherent lines. A planted 20% lock at f0 = 1/3 (von Mises κ = 4) reads S(1/3) = 126 on
    physical times with constant-rate subtraction, and 0.6–2.6 after any local unfold.
  - Regular trains are unaffected (G0.circle passes): their spacing estimate has no noise.
- **Consequence.** In a noisy train, locking at a fraction of the train's **own** mean rate cannot be read
  through a self-estimated unfold at any bandwidth.
- **Proposed amendment:**
  - (i) The arithmetic contrast and the locking detector run **in physical mode only**, with:
    - f = (a/q)·f_base and f_base a declared physical quantity;
    - the rate handled by the Jarvis & Mitra subtraction of an **external** rate (constant for a
      stationary train; λ̂_LOO from the other trials for trial data);
    - no warp of the time axis.
  - (ii) Unfolded mode keeps the class templates and the short-range witness, where G0.GUE-local decides
    whether the warp is tolerable.
  - (iii) G2's c\* and G4's planted locking move to physical mode accordingly.
  - (iv) The limit is stated in every reading rule.

### D5 (2026-10-17): equivalence power rule, after seeing the G0.CUE D1 FAIL at N = 64 and 256
- **What D1 did.** The engine matched every CUE block to within 1.4%: block means 0.986–1.012, SE ≈ 0.0055
  at 2R. The gate failed because D1 sized R so that the simultaneous CI half-width (z ≈ 3.4 over 32 blocks)
  was **just** inside the ±0.03 margin.
  - That leaves about 0.003 for the block mean's own scatter, which has sd ≈ 0.008 at R.
  - So a correct engine fails with high probability: the gate had no equivalence power.
  - D1's results are kept in `gates/results/sealed_fail/`.
- **Rule** (all equivalence rows):
  - Each row first runs a **pilot** of 50 replicates with replicate words 10⁶ … 10⁶ + 49. These are disjoint from
    the gate replicates (0 … 2R − 1) and from the validation seed base. (Set before any D5 run, replacing a
    separate seed base, so that every row's own generator is reused unchanged.)
  - The replicate count is R = max(R_D1, ⌈(2 · z_sim · SE₁ / δ)²⌉). SE₁ is the pilot's per-replicate sd of
    the row's worst bin and δ is the row's margin, so z_sim·SE ≤ δ/2 at R.
  - Margins are unchanged. They state the accuracy the engine must have; only R moves.
  - The pilot's numbers are written to the result before the gate replicates run.
- **Convergence** (§7) still compares R with 2R.

### D6 (2026-10-17): G1 tolerances, after seeing the G1 D1 FAIL
- **What D1 measured** (`gates/results/sealed_fail/G1.units.D1.json`). D1 required every output equal to
  1e−12 relative between t and 1000·t.
  - Measured: binned S 3e−12, physical S 5.7e−12, distances 1.2e−13, contrast 4.4e−10.
  - The legacy witness changed by 228%.
- **Attribution.**
  - ×1000 is not exact in binary. Phases f·t reach ~10⁴ cycles, so float64 rounding alone gives about
    10⁴ × 2.2e−16 × 2π ≈ 1e−11 in S.
  - The contrast error is a relative measure of quantities near 0. C is a log-ratio, and its absolute error
    was ~1e−13.
  - So these are rounding, not unit dependence; the tolerance was set without error propagation.
- **Successor.**
  - (a) Scaling by 1024 is exact in binary, so every output must be **bit-identical** (the unit-free path is
    exactly invariant).
  - (b) Scaling by 1000 (the brief's s→ms): S within 1e−9 relative; C_h and template distances within 1e−9
    absolute; the lattice decision identical.
  - The witness is unchanged.

### D7 (2026-10-17): G0.GUE-local witness bins, after seeing the D5 VOID
- **What D5 showed** (`gates/results/sealed_fail/G0.GUE-local.D5.json`). The gate itself passed at N = 1600
  and 3200, at R and 2R: vs K_GUE within ±0.04, and vs the semicircle unfold of the same matrices within ±0.03.
  The row was VOID because the σ_u = 2 witness failed in [0.10, 0.15] but not in [0.15, 0.20].
- **The sealed §3.1 high-pass formula predicts exactly this.** With |1 − G(f)|², G = exp(−2π²σ_u²f²), the
  predicted bin means are 0.0627 and 0.145, against 0.064 and 0.145 measured. The [0.15, 0.20] shortfall
  (0.03) is inside the 0.04 margin, so that bin could never fail. That is a witness-design error, and the
  formula itself is confirmed.
- **Successor.** The witness must fail in every bin where the sealed formula's predicted shortfall
  |K − K·|1 − G|²| exceeds 2× the margin. For σ_u = 2 that is [0.10, 0.15].
- The result is recomputed from the same deterministic replicates.

### D8 (2026-10-17): G0.GUE-local witness kernel, after seeing the D7 VOID
- **D7's error** (`gates/results/sealed_fail/G0.GUE-local.D7.json`). D7 stated that its rule selects
  [0.10, 0.15] for σ_u = 2. It does not: the predicted shortfall there is 0.061, under 2 × 0.04. So no bin was
  required to fail, and the row is VOID again. The gate's own comparisons passed again on the same replicates.
- **Successor.** The witness kernel is chosen so that the sealed high-pass formula predicts a shortfall above
  2 margins in **both** bins of τ ∈ [0.10, 0.20]: σ_u = 1.
  - Predicted: 0.0096 against 0.125, and 0.0372 against 0.175. The D8 text first gave hand estimates of 0.0088 and 0.036; these are the computed values.
  - The code computes this before running and refuses if it does not hold.
  - The rule is otherwise D7's.

### D9 (2026-10-18): G1b, origin / translation invariance (Will, round 56; DECISIONS.md)
- Added before any G1b run, and no gate result bears on it. Source: the specarith cs4 (B) failure, where a window
  grid anchored at the data's own origin was phase-locked to the near-lattice of the unfolded zeros and the CUE
  calibrator, rotating each sample at random, averaged over that phase (count variance vs cos 2πφ of the grid
  phase, r = −0.99 over 12 files).
- The gate text is in §10 (G1b), next to G1. Its part (b) uses the Task 0b F22 red path (T22, PATTERNS.md
  A9–A9.3) unchanged; its witness numbers are T22's measured values at L = 10.
- §3.3 gains the F22 construction rule.

### D10 (2026-10-18): G1b recalibration and records (Will, round 57; DECISIONS.md)
- Written before the T22 re-grade ran (PATTERNS.md A9.4). No G1b run exists, so no gate result bears on it.
- **(b)'s threshold.**
  - Before: the output's own SE (D ≤ 1).
  - Now: the larger of two null 99th percentiles of the same per-replicate maximum shift, under Poisson and
    under CUE with a random rotation per sample. Window length and sample size are matched to the output, with
    R = 400 per null and a bootstrap 95% interval on the threshold.
  - Units, in sealed order: the output's own units (arm A) if T22's witness splits under them; otherwise the
    replicate-SE units (arm N) if it splits there; otherwise the recalibration is void.
  - Reason: under the A9.3 rule a stationary input already moves by about one SE (the A9.3 floor). A threshold
    fixed at 1 SE therefore calls resampling a phase dependence, and cannot be met by a correct estimator at short
    windows.
- **Post hoc, recorded.** The L = 10 used by T22 and by the G1b witness replaced L ∈ {3, 10} after the L = 3
  witness void (A9.3). It was chosen on synthetic controls only (jittered lattice, Poisson, GUE), before any
  legacy site or real data was read.
- **Kept.** Windows of L ≤ 3 must average over the phase (G1b Limit); the calibrator rule; part (a).

### D11 (2026-10-18): G1b by default; arm N (Will, round 59; DECISIONS.md)
- Written before any round-59 ledger change, inventory, rerun or control statistic (PATTERNS.md A9.5). No G1b run
  exists, so no gate result bears on it.
- **G1b applies by default.** A lattice-sensitive shape enters engine v2 only with phase averaging, at every
  window length, not only L ≤ 3. A lattice-sensitive shape is a windowed or gridded statistic whose cells are
  positional and anchored at the data's origin or a fixed coordinate (the A9.5 tag: "lattice-sensitive: locks on
  rigid input"). Phase averaging means offsets spread uniformly over a full cell, or a random origin per window or
  per call. A fixed sub-cell stride is not phase averaging.
  - Such an output may not instead be "declared" (G1b Requirement) and carried with a fixed anchor, and passing
    G1b (b) does not exempt it.
  - The G1b Limit (L ≤ 3 must average) is subsumed.
  - The calibrator rule still holds for any statistic engine v2 computes. The "reproduce the data's anchoring"
    branch is no longer enough for a lattice-sensitive shape: it must average.
- **Arm N grades (b).** Will accepted arm N (round 59): each input's replicate-SE units. It supersedes round 57's
  literal "raw units" wording, which A9.4 carried as arm A. Arm N was registered in A9.4 (`087c0e7`) before any
  null, witness or site statistic was computed. A9.4 stated before the run that arm A was expected to be blind on
  count statistics, because Poisson sets its threshold. G1b (b)'s units are therefore arm N's, with no arm order.
- **(b) needs power at the output's (n, L).** A G1b (b) pass counts only where a positive control is RED at the
  output's sample size and window length (A9.5: integer windows anchored at the first unfolded zeta zero; its
  jittered-lattice witness RED and its 64-phase average not). A WITHIN_NULL at a (n, L) without a powered control
  is reported as unpowered, not as a pass.

### D12 (2026-10-19): G1b amended, phase averaging by construction; the offset test is a check where powered (Will, round 61; DECISIONS.md)
- **When written.** This amendment was written after round 59's positive control and reruns (PATTERNS.md A9.5,
  A9.5a; `sweep/anchoring/RESULTS_R59.md`). It was written before any G1b run: no G1b result exists, and no gate
  result bears on it. The power map below is the round-59 control's result, read from
  `sweep/anchoring/r59/control/*.json`. It is not a gate result.
- **Every windowed statistic is phase-averaged by construction.** This covers any windowed or gridded output
  engine v2 computes: binned counts, count variance, Fano factor, Δ3, block sums, and per-window statistics that
  re-origin events.
  - The output must average over the grid phase: offsets spread uniformly over a full cell, or a random origin per
    window or per call. This extends D11 from the lattice-sensitive shapes to every windowed statistic.
  - A fixed sub-cell stride is not phase averaging (D11).
  - A declared dependence (G1b Requirement) does not replace the averaging for a windowed output.
  - A pass of G1b (b) does not replace it either.
  - **Reading (round 61), superseded by round 62 (D13).** As first written, D12 applied a conservative reading to
    windows anchored on the event index: they also averaged over their starting index within a block. Round 62
    replaces that reading. Index-anchored blocks are exempt from phase averaging and take a start-index check
    instead (D13). D12 now covers position-anchored windows only.
- **G1b (b), the origin-shift test, is a check, not the gate.** It checks that the averaging is in place, and it
  is read only at an (n, L) where the positive control (A9.5) is powered at the output's own sample size and window
  length. Powered means all three hold there:
  - the control reads RED: count variance of integer windows anchored at the first unfolded zeta zero, under the
    A9.4 rule with arm N;
  - its jittered-lattice witness reads RED;
  - its 64-phase average reads WITHIN_NULL.
- **Reading the check.**
  - Where it has power, T > θ fails G1b. That means a defect in the averaging.
  - At an (n, L) outside the map below, the control is run at that (n, L) before the check is read.
  - Where it has no power, the result is reported as unpowered. It is neither a pass nor evidence of invariance.
  - D11's powered-control requirement on (b) is kept, and it now covers every windowed statistic.
- **Reason: round 59's power map.** The offset test cannot certify origin invariance at small n. So invariance
  has to be built in.
  - There is no power at n ≤ 50.
  - At n = 1,600 there is power only at L = 2, 3, 5, 6, 8, 10, 12, 20, 30 and 31. It is not powered at L = 1,
    40, 50, 70 or 100.
  - There is no power at any non-integer L: 0 of the 96 non-integer points tested.
  - At L = 1 the control is VOID below n = 12,800. The 64-phase average itself reads RED there, and under A9.5 a
    failed witness voids the control.

  The table lists, for each n, the window lengths that are powered and the ones that were tested but are not
  powered. The letters give the reason:
  - c: the control is not RED;
  - w: the jittered-lattice witness is not RED;
  - a: the 64-phase average is not WITHIN_NULL;
  - v: a result is VOID (for example, a window longer than the stretch).

  Positive control at n, S = 20 zeta stretches (`odlyzko_zeros6.txt`, N̄-unfolded), R = 400 per null (200 at
  n = 25,600, 100 at n = 51,200).

<!-- generated by sweep/anchoring/r61_powermap.py from 190 files in r59/control/ -->
| n | tested | powered at L | tested, not powered: L (reason) |
|---|---|---|---|
| 25 | 3 | none | 1 (a), 5 (cw), 20 (v) |
| 50 | 3 | none | 1 (a), 5 (cw), 20 (cw) |
| 100 | 5 | 2 | 1 (a), 5 (w), 8 (cw), 20 (cw) |
| 200 | 17 | 2, 3, 5, 8 | 1 (a), 5.6 (cw), 6 (w), 6.86 (cw), 7.42 (cwa), 7.8 (cw), 12 (cw), 17.48 (cw), 20 (cw), 30 (w), 40 (w), 50 (cw), 70 (cw) |
| 400 | 23 | 2, 5, 8 | 0.243 (cwa), 0.269 (cwa), 0.271 (cwa), 1 (a), 6.83 (cw), 7.022 (cw), 7.42 (cw), 8.41 (cwa), 8.439 (cw), 10 (w), 10.92 (cw), 13.88 (cw), 15.34 (cw), 17.48 (cw), 20 (cw), 40 (cw), 50 (cw), 110.686 (cw), 304 (v), 349 (v) |
| 800 | 43 | 2, 3, 5, 6, 8, 10, 12, 24, 31 | 0.0026 (cw), 0.25 (cwa), 0.623 (cw), 1 (a), 6.83 (cw), 6.86 (cw), 7.42 (cw), 14.986 (cw), 16.667 (cw), 17.24 (cw), 17.48 (cw), 20 (c), 20.86 (cw), 21.8 (cw), 22.81 (cw), 23.12 (cw), 26.06 (cw), 26.34 (cw), 30 (c), 30.24 (cw), 30.38 (cw), 30.72 (cw), 30.82 (cw), 32.12 (cw), 33.1 (cw), 33.333 (cw), 40 (cw), 50 (cw), 66.667 (cw), 70 (cw), 100 (cw), 110.686 (cw), 121.552 (cw), 1355.12 (v) |
| 1,600 | 32 | 2, 3, 5, 6, 8, 10, 12, 20, 30, 31 | 0.0377 (cwa), 0.25 (cw), 1 (a), 5.99226 (cw), 6.83 (cw), 6.86 (cw), 14.986 (cw), 22.81 (cw), 30.24 (cw), 30.38 (cw), 30.72 (cw), 30.82 (cw), 32.12 (cw), 33.1 (cw), 40 (c), 50 (c), 70 (c), 100 (cw), 110.686 (cw), 121.552 (cw), 999.5 (v), 1355.12 (v) |
| 3,200 | 11 | 2, 5, 10, 20 | 0.0193 (cwa), 1 (a), 14.986 (cw), 22.81 (cw), 50 (c), 121.552 (cw), 1355.12 (cwa) |
| 6,400 | 12 | 2, 5, 20, 50 | 1 (a), 14.986 (cw), 22.81 (cw), 49.176 (cw), 99 (c), 121.552 (cw), 1355.12 (cwa), 4874.5 (v) |
| 12,800 | 11 | 1, 2, 5, 20, 50, 99 | 22.81 (cw), 49.176 (cw), 52.422 (cw), 1355.12 (cwa), 2710.01 (cwa) |
| 25,600 | 17 | 1, 2, 5, 20, 50, 99 | 0.002787 (a), 5.5 (cw), 17.499 (cw), 20.695 (cw), 22.81 (cw), 24.999 (cw), 49.176 (cw), 52.422 (cw), 1355.12 (cwa), 2710.01 (ca), 18640.5 (v) |
| 51,200 | 13 | 1, 2, 5, 10, 20, 50 | 0.0035 (a), 0.00353 (a), 22.81 (cw), 52.422 (cw), 1355.12 (cwa), 2710.01 (ca), 49999.5 (v) |

(Generator: `python3 -I sweep/anchoring/r61_powermap.py`.) Powered at a non-integer L: 0 of 96 non-integer points.
L = 1: n = 25 not powered (a); n = 50 not powered (a); n = 100 not powered (a); n = 200 not powered (a); n = 400 not powered (a); n = 800 not powered (a); n = 1,600 not powered (a); n = 3,200 not powered (a); n = 6,400 not powered (a); n = 12,800 powered; n = 25,600 powered; n = 51,200 powered.

### D13 (2026-10-19): D12 narrowed to position-anchored windows; index-anchored blocks exempt, with a start-index check (Will, round 62; DECISIONS.md)
- **When written.** This was written after D12 and after round 59's control. It was written before any G1b run: no
  gate result bears on it.
- **Scope of D12, narrowed.** Phase averaging by construction is required for position-anchored windows. These are
  cells defined in the coordinate, with a width in position units (bins or windows of length L anchored at the
  first event, at a fixed coordinate or at 0). D12's averaging rule, its check-only reading of G1b (b) and its
  power map stand for them unchanged.
- **Index-anchored blocks are exempt.** These are blocks of exactly k consecutive events (block m holds events
  m·k + j … (m + 1)·k − 1 + j).
  - **Reason (Will, round 62):** no lattice mismatch is possible when every block holds exactly k events.
  - A positional cell locks to a near-lattice because its count depends on where its edges fall between the
    lattice points. That is the phase the round-59 control detects.
  - A block that holds exactly k events by definition has no edge falling between events, so the count cannot
    lock. This is the same reason round 61 left phase22a's index anchor untagged.
  - The only origin left is the starting index j ∈ {0, …, k − 1}.
- **The check on the starting index.** An index-anchored block statistic must pass an origin-shift check on the
  starting index wherever the positive control has power.
  - **Reading:** the check is the A9.4 rule with arm N units and the starting index as the offset. The same input
    is read at j = 0 … k − 1, the per-replicate maximum is taken over j of |stat(j) − stat(0)|, and θ comes from
    the Poisson and rotated-CUE nulls at the same n and k. This is A9.5's T-index transform.
- **How "the positive control has power" is read for it: not settled; open for Will.**
  - Round 59's power map is in position units. Its control is integer windows of L mean spacings, origin moved by
    u ∈ [0, 1) of a spacing, on N̄-unfolded zeta zeros.
  - It does not cover a shift of the starting index of k-event blocks. Its control statistic, a count in a
    positional window, is not an index-anchored block statistic.
  - No mapping from its (n, L) to an (n, k) is assumed here.
  - Until a positive control for start-index shifts is defined and shown powered, the start-index check has no
    demonstrated power at any (n, k). Defining it means a known input that the start index is known to move, with
    witnesses like A9.5's.
  - Its result is therefore reported as unpowered (D11, D12): neither a pass nor a failure.
  - The consequence, stated plainly: until that control exists, an index-anchored block enters engine v2 under
    the exemption with no check that has shown power. Whether that is acceptable, or which control to use, is
    Will's call.
- **The start-index control (round 63; PATTERNS.md A9.6).** This is the control the bullet above asked for. It
  was designed and committed before it ran.
  - Round 59's zeta stretches carry a planted index modulation of period 2k, phase locked to index 0, at a
    block-level signal-to-noise of 1.
  - The nulls are round 59's Poisson and rotated-CUE pools, matched in n and k.
  - Witnesses: a strong plant must read RED; the start-index average must read WITHIN_NULL; the unplanted zeta
    stretches must read WITHIN_NULL.
  - The start-index check counts only where this control is powered. Elsewhere it is reported as unpowered (Will,
    round 63).
  - Its power map follows.
- **Power map (round 63, computed after the design commit; `sweep/anchoring/r63/`, table from
  `python3 -I sweep/anchoring/r63_index_control.py table`).**
  - The run took 1 min 44 s on the workstation (one process, `nice -n 19`), using round 59's null pools and zeta
    stretches.
  - A cell is VOID (marked "void") where k-event blocks give fewer than 5 blocks.
  - Each cell shows the control result as T / θ in arm N units; "(strong_red fails)" means witness (i) did not
    fire.

| n | k = 2 | k = 3 | k = 5 | k = 10 | k = 20 | k = 50 | k = 100 | k = 200 |
|---|---|---|---|---|---|---|---|---|
| 25 | no: WIT 0.852/3.69 (strong_red fails) | no: WIT 2.41/4.2 | void | void | void | void | void | void |
| 50 | no: WIT 1.35/3.54 (strong_red fails) | no: WIT 2.7/3.81 | **powered**: RED 6.18/4.53 | void | void | void | void | void |
| 100 | no: WIT 0.974/3.23 (strong_red fails) | **powered**: RED 4.37/3.42 | **powered**: RED 5.94/4.67 | **powered**: RED 8.6/4.75 | void | void | void | void |
| 200 | no: WIT 0.965/3.3 (strong_red fails) | **powered**: RED 5.4/3.33 | **powered**: RED 5.51/4.26 | **powered**: RED 11.6/5.29 | **powered**: RED 8.76/5.76 | void | void | void |
| 400 | no: WIT 0.68/3.23 (strong_red fails) | **powered**: RED 9.46/3.42 | **powered**: RED 6.09/3.88 | **powered**: RED 16/4.03 | **powered**: RED 12.7/4.61 | **powered**: RED 14.9/6.96 | void | void |
| 800 | no: WIT 0.849/3.33 (strong_red fails) | **powered**: RED 8.6/3.8 | **powered**: RED 7.39/3.91 | **powered**: RED 20.6/4.36 | **powered**: RED 16.2/4.88 | **powered**: RED 16.6/5.87 | **powered**: RED 23.1/6.91 | void |
| 1,600 | no: WIT 0.815/3.2 (strong_red fails) | **powered**: RED 11.9/3.63 | **powered**: RED 9.1/3.82 | **powered**: RED 16.4/4.51 | **powered**: RED 10.4/5.07 | **powered**: RED 17.8/6.11 | **powered**: RED 9.06/7.1 | **powered**: RED 11.9/7.95 |
| 3,200 | no: WIT 0.825/3.43 (strong_red fails) | **powered**: RED 19.3/3.69 | **powered**: RED 11.2/4.55 | **powered**: RED 19.9/4.33 | **powered**: RED 8.8/4.56 | **powered**: RED 19.7/4.86 | **powered**: RED 10.9/5.88 | **powered**: RED 14.2/6.09 |
| 6,400 | no: WIT 0.794/3.23 (strong_red fails) | **powered**: RED 15.9/3.19 | **powered**: RED 15.5/3.68 | **powered**: RED 22.3/4.32 | **powered**: RED 10.7/4.36 | **powered**: RED 14.5/4.79 | **powered**: RED 15.4/5.66 | **powered**: RED 15.9/5.68 |
| 12,800 | no: WIT 1.04/3.27 (strong_red fails) | **powered**: RED 18.3/3.92 | **powered**: RED 17.2/3.8 | **powered**: RED 17.9/3.93 | **powered**: RED 15.3/4.43 | **powered**: RED 11.9/5.03 | **powered**: RED 18.6/5.62 | **powered**: RED 16/5.3 |
| 25,600 | no: WIT 0.71/4.18 (strong_red fails) | **powered**: RED 24.2/3.75 | **powered**: RED 22.7/4.29 | **powered**: RED 17.7/4.24 | **powered**: RED 20/4.34 | **powered**: RED 14.1/4.78 | **powered**: RED 14.1/5.27 | **powered**: RED 18.9/5.05 |
| 51,200 | no: WIT 0.8/3 (strong_red fails) | **powered**: RED 37.8/2.98 | **powered**: RED 24.4/2.97 | **powered**: RED 19.4/4.12 | **powered**: RED 27.2/4.1 | **powered**: RED 13.3/4.38 | **powered**: RED 17.3/4.61 | **powered**: RED 19.3/4.94 |

  - **Powered:**
    - for 3 ≤ k ≤ 200 wherever the cell is not VOID and n ≥ 100;
    - also at n = 50 for k = 5.
  - **Not powered:**
    - n = 25 at any k;
    - n = 50 at k = 3;
    - k = 2 at any n.
  - **k = 200** (the window of `phase22a/ars_classify.unfold_unit_mean_windowed`): powered at every n ≥ 1,600 on
    the grid. It is VOID below, because there are fewer than 5 blocks.
  - **The witnesses held in every non-VOID cell except at k = 2:**
    - the start-index average read WITHIN_NULL in 75 of 75 cells;
    - the unplanted zeta stretches (the negative witness) read WITHIN_NULL in 75 of 75;
    - the strong plant read RED in 63 of 75. All 12 exceptions are k = 2.
  - **k = 2 is a defect of the construction, not of the test.** This was recognised after the run.
    - With period 2k and phase 0, the deterministic block amplitude is |sin(π(r − ½)/k)| / sin(π/2k). Its maximum
      is at r = (k + 1)/2. For k = 2 the two start indices are mirror images, so V(0) and V(1) have the same
      expectation and no start index matters.
    - A9.6's sentence "reaches ε / sin(π/2k) at j = k/2" holds only approximately for larger k.
    - So the control is not a case where the start index matters at k = 2. The k = 2 cells read unpowered by the
      rule.
    - A k = 2 control would need another phase (e.g. π/4). That would be a post-hoc change, and it is not made
      (listed for Will).
  - **Reported, not grading:**
    - signal-to-noise 2 read RED in 62 of 75 cells; 0.5 in 33 of 75.
    - Signal-to-noise 1 with a random phase per stretch read RED in 0 of 75 cells. A lock whose phase is not tied
      to the start index moves stat(0) across realizations by as much as any shift does, so arm N cannot see it at
      that amplitude. The power map above covers phase-locked index structure only.
  - **Recheck of the actual site's inputs: not run.** The index-anchored F22 site has no dependent claim in the
    ledger and no round-59 inventory row, so no claim input exists to recheck at its (n, k).
- **D12's round-61 reading is superseded.** D12 as first written applied a conservative reading that
  index-anchored windows average over their starting index. That reading is replaced by this amendment, and
  D12's text says so.
- **Will's rulings after round 63 (2026-10-19, DECISIONS.md), recorded by the engine session.**
  - **k = 2 is unpowered, with the symmetry erratum.** The k = 2 start-index control is recorded as unpowered.
    The reason is the erratum above: the phase-0 period-2k plant makes the two start indices mirror images, so the
    construction carries no start-index dependence at k = 2. **No post-hoc plant change** (no other phase) is
    made. An index-anchored block with k = 2 therefore enters engine v2 under the exemption with an unpowered
    check, and is reported so.
  - **What the check covers.** The start-index check covers exactly the class the exemption concerns: structure
    phase-tied to the start index. Index structure not tied to the start index is start-invariant by
    definition, so no start-index shift can move it. So the random-phase variant's blindness (RED in 0 of 75,
    reported only) is not a gap in the check. That variant lies outside the class the exemption creates.

### D14 (2026-10-19): D4 applied with Will's scoping rule (DECISIONS.md 2026-10-19; governs §4 and §10)
- **Physical mode is the default for the locking readout** (contrast and c\*).
  - f = (a/q)·f_base, with f_base a declared physical base frequency: a stimulus or protocol frequency, or a
    named band.
  - The rate is handled by the Jarvis & Mitra subtraction of an external expected rate. That rate is constant
    for a stationary train, and λ̂_LOO (leave-one-trial-out) for trial data.
  - With no declared base: S(f) on a dense physical grid, and **no Farey axis**. The engine refuses a Farey or
    contrast call without f_base.
- **Unfolded-mode Farey/contrast is allowed only for rigid substrates.**
  - Criterion: D = max |N(t) − (a + ρt)| over the span, after the least-squares linear fit, on the raw train
    or on a declared deterministic unfold. It must satisfy D·f_max ≤ c_rig·(K + 1), c_rig = ½ [S]. That is,
    the residual's frequency smear D·f_max/T is at most half a resolution width.
  - Self-estimated unfolds (local, PSTH) are refused for the contrast.
  - **Why:** for a non-rigid train, count time diffuses from clock time as about √(ρt), regardless of kernel
    width. Measured: displacement sd ≈ 50 at T = 2·10⁴ for σ_u = 10–1,000 (D4 finding).
- **Class templates and the spacing witness stay in unfolded mode.**
- **New G0 rows:**
  - **G0.lock-phys (positive).** 20% of events locked at f0 = 1/3 (von Mises κ = 4) on a rate-1 Poisson
    background, N = 2·10⁴. Physical mode, declared f_base = 1 (the plant's protocol frequency).
    - It must be detected: argmax C_h = 1/3, all its harmonics positive, and C_h(1/3) above the 0.99
      quantile of max C_h over 1,000 pure-Poisson replicates at the same N.
    - Witness (red path): the same train with its locked events removed (its 80% Poisson background alone) must
      **not** be detected: max C_h ≤ the same quantile. (This replaces a first-draft witness that was
      tautological, because the quantile comes from those replicates. Changed before any D14 row ran.)
  - **G1 is re-run under D14.** The physical-mode contrast is part of the readouts: f_base is declared in Hz,
    and is f_base/1000 in ms.
  - **G0.lock-unfolded-refused (red path).** The same train in unfolded mode must be **refused** by the
    rigidity criterion. A refusal that does not fire voids the row.
  - **G0.zeta-rigidity.**
    - Input: the first 2,000 ζ zeros (mpmath), with the A3 completeness check, unfolded with
      N_smooth(T) = (T/2π) log(T/2π) − T/2π + 7/8.
    - It must pass the rigidity criterion with f_max = 1. S is reported, not gated.
  - **G0.Fibonacci-rigidity.** The Fibonacci chain must pass the rigidity criterion with f_max = 2 (its gate
    band). Witness: the planted-lock Poisson train must fail it.
- **D14 engine fix, found by G1** (`gates/results/sealed_fail/G1.units.D14.json`).
  - The physical-mode contrast rounded physical frequencies to 12 decimals before de-duplicating. That
    rounding is unit-dependent: the result was not bit-identical at ×1024 and differed by 2.2e−8 at ×1000.
    This is an F04-shape defect in v2's own code.
  - Fixed: de-duplication is done in unit-free Farey units (f/f_base). G1 is re-run.

### D15 (2026-10-19): G2 locking half and G4, in physical mode (D14); written before either runs
- **Readout.** The physical-mode contrast (D14): K = 5; the max of C_h over the testable set; a lock is read only
  above c\*, with its harmonics all positive (§4.4).
- **Stationary battery** (rate 1, N = 2·10⁴, declared f_base = 1, f_max = 1, constant external rate = N/T):
  - Poisson;
  - gamma renewal, shapes 2 and 4, with dead time 0.1;
  - exponential-kernel Hawkes, branching 0.5 and 0.8, decay 5.
- **c\*.** c\* = the largest, over the stationary battery, of each negative's 0.99 quantile of max C_h on 1,000
  **calibration** replicates.
- **Validation.** 2,000 replicates per negative on the validation seeds. Pass: forbidden rate (max C_h > c\*)
  ≤ 0.015 with Wilson 99% upper bound ≤ 0.02.
  - The D1 text ("≤ 0.01, upper ≤ 0.02 on 1,000") would fail a correct engine about 12% of the time: the worst
    negative sits at about 1% by construction. With 2,000 replicates and a 0.015 point bound, the chance is
    about 1.5%. Changed before any run.
- **G2.schedule and G2.rate, merged onto the real protocol clock.**
  - **Schedule:** session 732592105's 628 drifting-grating presentations (`inputs/stimulus/allen/…`, sha256 in
    `inputs/stimulus/MANIFEST.json`), on their real times (span 3,806 s).
  - **Rate model:** 5 Hz in blanks and gaps. During a presentation, r(θ)·(1 + 0.5 cos 2π·TF·(t − start)), with
    r(θ) OSI-like von Mises tuning over orientation, 4–40 Hz (ratio 10), and a random preferred orientation per
    replicate. A blank presentation (orientation nan) is 5 Hz.
  - **Declared f_base** = 1 / (median start-to-start interval) = 1/3.0025 Hz (presentation rate). f_max = 2 Hz.
  - **Named protocol lines:** every k·f_base, and every m·TF of the TFs present, within the band.
  - **Arms:**
    - (i) **constant** external rate: protocol lines are expected, and must be **named**;
    - (ii) **Jarvis & Mitra with λ̂_LOO:** for each presentation, the PSTH of the other presentations of the
      same (orientation, TF) condition, Gaussian kernel of width 20 pooled events (§3.2), placed at the
      presentation's times; between presentations, the mean leave-one-out gap rate.
  - **Forbidden:** max C_h, over testable fractions farther than W_res from every named line, above c\*_sched.
  - **c\*_sched:** calibrated as c\* but on stationary Poisson and gamma(4) trains with the schedule's span, its
    mean rate (fixed before the run: the mean over 20 pilot schedule trains, replicate words 10⁶…), the same f_base
    and f_max. That gives 1,000 calibration and 2,000 validation replicates each, plus
    2,000 validation replicates of each schedule arm.
  - **Reported:** the C_h of every named protocol line in arm (i), and in arm (ii) (it should be removed).
- **Witness (must fail).** The legacy p-adic engine (`padic_amplitude_v4`, pinned archive, live trees blocked)
  on the schedule train reports a "dominant prime" with z > 2 against its own 5-surrogate null in arm (i)'s
  data: the p = 7 shape, as a red path for "protocol read as arithmetic". If it does not, the witness is
  reported as not firing, and G2 is void only if v2 also reads a lock.
- **G4 (sensitivity).**
  - A fraction ε of events is locked at f0 = (a/q)·f_base (von Mises κ ∈ {1, 4}), for a/q ∈ {1/2, 1/3, 2/5},
    ε ∈ {0, 0.01, 0.02, 0.05, 0.1, 0.2}.
  - Backgrounds: Poisson and gamma(4) at N = 2·10⁴ (threshold c\*), and the schedule-rate train in arm (ii)
    (threshold c\*_sched; the plant uses the schedule's f_base). 200 replicates per cell.
  - Detection: max C_h > the threshold, at the planted fraction, with all harmonics positive.
  - Reported: the detection probability with Wilson intervals, and ε₅₀ per (background, a/q, κ).
  - Pass: at ε = 0, detection ≤ 0.015 with Wilson 99% upper ≤ 0.03 (200 replicates). There is no power
    requirement (§10).
- **Compute.** Workstation, a worker pool sized from MemAvailable (≤ 8 workers, `RLIMIT_AS` per worker),
  chunked per-replicate checkpoints, `nice`.

### D16 (2026-10-19): class-template distance, after seeing the G2-class D1 FAIL on Hawkes (post hoc; Will informed)
- **What D1 showed** (`gates/results/sealed_fail/G2.class.D1.json` once the run ends).
  - The renewal negatives read REJECT in 1,000/1,000 at both shapes, never GUE or GOE.
  - Hawkes with branching 0.5 read **Poisson** in 971/1,000, and 0.8 in 902/1,000. A class label is forbidden
    there.
- **Attribution** (synthetic only).
  - The Hawkes excess is a Lorentzian of half-width 1/(2πτ) ≈ 0.032 (τ = 5). Exact S is 2.6, 1.7 and 1.3 at
    f = 0.015, 0.03 and 0.045, and only 1.07 at 0.1.
  - After the local unfold, S over [f_lo = 0.0104, 0.05) measured 1.77 (branching 0.5) and 3.40 (0.8), against
    0.96 for Poisson. That tracks the exact spectrum.
  - D1's template band starts at **0.05**, a choice made in §6.1, above the read floor f_lo = max(f_min, 5/T).
    So the band excluded the whole signature.
  - A second weakness: D1's d_T is a **mean** over about 40 bins, so one strongly departing bin is diluted. Even
    with the band extended, Hawkes 0.5 would sit at about the radius.
- **Successor (engine change, §6.1):**
  - (a) the template band is [f_lo, 2], with a first bin [f_lo, 0.05) and then the 0.05-wide bins;
  - (b) the distance is d_T = max over bins of (ln S̄_bin − ln T_bin)² / v_T,bin, where v_T,bin is the variance
    of ln S̄_bin over the template's own calibration replicates (same N, unfold, K, segment structure). It is a
    simultaneous, every-bin test.
  - The acceptance radius is the 0.99 quantile of that max over the template's calibration replicates, as
    before. Validation stays on disjoint seeds.
- **Re-runs under D16:** G3 (radii recalibrated), the G2 class half, and G1 and G1b (they test the distances'
  invariance). The locking readout (G0.lock, G2-lock, G4) is untouched.

### D17 (2026-10-19): protocol lines are calibrated out of C_h, after seeing the G2-lock D15 FAIL (post hoc)
- **What D15 showed** (`gates/results/sealed_fail/G2.lock.D15.json`).
  - The stationary battery passed: c\* = 1.460 (gamma(2)'s q99), with every negative's validation rate between
    0.5% and 1.05%.
  - The schedule calibrators passed: c\*_sched = 1.371.
  - Arm (i), constant rate: forbidden in 1,999/2,000.
  - Arm (ii), λ̂_LOO: forbidden in 26/2,000. That is within the point bound, but the Wilson upper bound 0.0213
    is above 0.02.
  - The legacy p-adic witness fired.
- **Attribution: the readout, not the trains.**
  - C_h averages a fraction's harmonics. Every fraction a/q shares its q-th harmonic, a·f_base, with a named
    protocol line. Several share more (for example 1/2: harmonics at 1 and 2 × f_base).
  - D15's forbidden filter checked only the fraction's own frequency, so off-line fractions inherited the
    protocol lines' contrast through their harmonics. In arm (i) the named lines carry C_h ≈ 3.1 (median), in
    arm (ii) ≈ 1.75 (residual after λ̂_LOO).
- **Successor** (the brief's physical mode: known protocol frequencies "listed and calibrated out").
  - When named protocol lines are declared, any harmonic n·f0 within W_res of a named line is **excluded** from
    C_h. A fraction with no harmonic left is untestable, counted as "excluded by protocol lines".
  - The forbidden statistic is then the max of C_h over the remaining testable fractions. D15's
    fraction-distance filter is subsumed.
  - The schedule calibrators and both schedule arms are re-run with the same exclusion (same lines, same W_res).
  - The stationary half has no named lines and is unchanged; its D15 result stands, c\* = 1.460.

### D18 (2026-10-20): N_min, harmonic families, testable set, fresh-seed re-runs (Will 2026-10-20; DECISIONS.md)
Written before any run it governs.

**(1) Reconciliation: 191/1,000 vs 29/200** (`gates/diagnostics/reconcile_hawkes.py`, result in
`gates/results/diagnostics/reconcile_hawkes.json`).
- The two Hawkes generators give identical trains on identical seeds.
- The difference is the **calibration**:

  | | gate calibration (G3-D16, 500 replicates; radius 14.03) | diagnostic's own (300 replicates; radius 13.92) |
  |---|---|---|
  | gate's 1,000 trains | 19.1% [16.8, 21.7] | 14.5% [12.5, 16.8] |
  | diagnostic's 200 trains | 17.5% | 14.5% |

  The gate's first 200 trains alone read 18.5%.
- **Which is right.** Both are correct for their own calibration; neither number is wrong. 19.1% is the sealed
  gate's figure under its sealed calibration.
- **The lesson:** finite-sample noise in the D16 per-bin variances and radius moves a borderline acceptance rate by
  about 5 points. Hence the calibration replication in (2).

**(2) N_min for class labels** (`gates/nmin.py`).
- Grid N ∈ {2,000, 3,000, 4,000, 6,000, 8,000, 12,000}. Seed base 20261020 (FRESH_DERIVE), disjoint from every
  earlier run.
- Per N: the templates (Poisson; GOE and GUE from the β-Hermite tridiagonal, central 80%) under the local unfold
  and the D16 readout. That is two **independent** calibrations of 500 replicates each, single-train and
  segment-matched.
- The G2 negatives at that N, 1,000 replicates each:
  - gamma(2) and gamma(4) with dead time 0.1: misclassified = GUE or GOE;
  - Hawkes with branching 0.5 and 0.8, decay 5: misclassified = any class;
  - the trial-structured OSI-tuned rate under the PSTH unfold, trials scaled to about N qualifying events:
    misclassified = GUE or GOE.
- **Sealed rate:** misclassified ≤ 0.01 with Wilson 99% upper ≤ 0.02, under **both** calibrations.
- **N_min** = the smallest grid N at which every negative meets the rate, with every larger grid N meeting it too.
- **Label rule.** A class read on a train (or segmented read) with fewer than N_min events (qualifying events, for
  segmented reads) is **UNDERPOWERED**, never a class. UNDERPOWERED is neither REJECT nor a label.
- The scope of "every G2 negative" is G2's battery as defined (Hawkes branching 0.5 and 0.8). A weaker branching
  is not in the battery, and the class reading of a weakly clustered train is not certified by N_min.

**(3) Harmonic families** (`contrast.lock_readout`).
- A fraction is above threshold when C_h > threshold and all its harmonics are positive.
- Families: the lowest-frequency above-threshold fraction is a **fundamental**. Its family is every above-threshold
  fraction that is an integer multiple of it. Repeat on the rest.
- The locking readout reports every family, each with its fundamental and members.

**(4) Testable set.**
- Every contrast read publishes its testable fractions and its **unreadable** fractions, with the reason ("fewer
  than M_MIN controls", "all harmonics on protocol lines").
- An unreadable fraction is never reported as null.
- In G4, a cell whose planted fraction is unreadable is reported UNREADABLE, not as a detection rate of 0.

**(5) Fresh-seed re-runs** (Will: only these count toward the seal).
- **Seed bases:** 20261021 (FRESH_CAL) for calibration, 20261022 (FRESH_VAL) for validation. Committed with each
  gate's code before it runs.
- **Fresh instance:** the schedule gates use **session 754312389**'s drifting-grating presentations
  (`inputs/stimulus/allen/session_754312389/`, sha256 in `MANIFEST.json`), not session 732592105.
- **G2 class half at N_min.** Calibration on FRESH_CAL, negatives on FRESH_VAL, the D2 pass rule. Plus an
  UNDERPOWERED check: a train of N_min/2 events reads UNDERPOWERED.
- **G2 locking half.** The stationary battery and the fresh schedule instance, recalibrated (c\*, c\*_sched) on
  FRESH_CAL and validated on FRESH_VAL, with D15/D17's rules.
- **G4.**
  - Thresholds from the fresh G2-lock run; FRESH_VAL seeds; the fresh schedule instance.
  - **Detection at family level:** detected iff some above-threshold family contains a member of the planted
    fraction's harmonic set {n·f0}.
  - Also reported: the rate at which the named fundamental equals the planted f0, and monotonicity in ε per curve.
  - Pass: as D15 (ε = 0 detection ≤ 0.015, Wilson 99% upper ≤ 0.03).

**(6) pvc-11** (`inputs/stimulus/pvc11/TIMING.md`). The files carry only EVENTS, CHANNELS, MAP and SNR, with no
onset or blank timing. So H1 on pvc-11 is unreadable under v2 (Will's rule), and the H1 rule is scoped to Allen.

### D19 (2026-10-21, Will): G2-lock fresh arm (i) is a sealed FAIL; arm (i) is not a permitted readout
The record as proposed on 10-20 is kept below. Will's decision (DECISIONS.md 2026-10-21) replaces the proposal.
- **Fresh result** (`gates/results/G2.lock.fresh/result.json`, `7b779fa`).
  - Arm (i), constant external rate on session 754312389, is forbidden in 35/2,000 (Wilson upper 0.0268). Every
    other row passes, including arm (ii) (λ̂_LOO) at 22/2,000.
  - On session 732592105 (D17), arm (i) read 19/2,000 and passed.
- **Attribution** (`gates/diagnostics/lock_fresh_const.py`, reported only).
  - The exceeding replicates' argmax sits at half-integer multiples of the presentation rate: 11/2·f_base
    (1.83 Hz) in 5 of 12 checked, 9/2·f_base (1.50 Hz) in 2, and others nearby.
  - That is a 6 s, two-presentation structure. Its source is the session's stimulus **sequence**, not the
    engine. The blank-presentation alternation power is 2.24 on 754312389 against 0.00 on 732592105 (about 1 for
    an i.i.d. sequence; elevated, not significant on its own).
  - Arm (i) subtracts a constant rate, so sequence structure shows up as lines. D17 names only k·f_base and
    m·TF. Arm (ii)'s expected rate follows the actual sequence and removes it.
- **Proposed (10-20, not adopted as worded).** D14 already requires the Jarvis & Mitra expected-rate subtraction for trial data. Arm (i) is
  therefore not a D14-valid reading of protocol data. It would be **reported only**, as the naive-subtraction
  contrast, not graded, and arm (ii) would carry the schedule pass.
  - Alternative: name every line of the schedule's own expected-rate spectrum. That is what arm (ii) does by
    subtraction.
- **Decided (Will 2026-10-21).**
  - Arm (i) is recorded as **FAIL as sealed**. It is attributed to constant-rate subtraction being invalid for
    trial data under D14: the excess at 9/2 and 11/2 × f_base is protocol leakage.
  - From the seal on, arm (i) (constant external rate) is **not a permitted readout for trial data**.
  - G2-lock (fresh) is recorded as **passed on the D14-valid arms only**: the stationary battery, the two schedule
    calibrators and arm (ii). It is not passed on all arms.

### D20 (2026-10-21, Will): protocol lines come from the timing table's own spectrum
Written before any run it governs. Code: `engine/protocol.py` (`timing_lines`), `gates/negatives.py`
(`named_lines_d20`).
- **Rule.** For every physical-mode read on trial data, the named protocol lines are derived from the stimulus
  timing table's own spectrum: all its periodicities, including sub-harmonics of f_base. They are not derived
  from f_base alone. D17's harmonic exclusion applies to the full list. Timing data only, never spikes.
- **Signals** (from the presentation table only):
  - the onset train (every start time);
  - the offset train (every stop time);
  - for each condition column (orientation, temporal frequency) and each value (NaN = blank), the onsets of the
    presentations with that value.
  - A signal with fewer than 10 events is skipped and listed.
- **Spectrum.** The engine's S(f) (K = 5 sine tapers, the table's record [first start, last stop] declared) on a
  grid from W to f_max in steps of W/4, with W = (K + 1)/T.
- **Line criterion.**
  - With no periodicity, S/1 ~ χ²_{2K}/2K at each frequency.
  - Threshold: its 1 − α/(M·J) quantile. Here α = 0.01, M = ⌈(f_max − W)/W⌉ independent frequencies, and J is
    the number of signals read (Bonferroni).
  - Each maximal above-threshold run names one line, at its argmax.
- **Named list** = the timing lines ∪ D17's declared k·f_base and m·TF. So D20 only adds lines.
- **Known-answer check** (`gates/d20_lines_check.py`, synthetic tables only, committed before it runs).
  - (A) A planted two-presentation alternation must name all six (2k+1)·f_base/2 below 2 Hz, in each of 20 tables.
  - (B) i.i.d. sequences: at most 2 of 50 tables may name a timing line off the k·f_base harmonics.
- **Re-run** (`gates/g2_lock.py --d20`; gate `G2.lock.D20`).
  - The arms that carry protocol lines: the Poisson and gamma(4) schedule calibrators (1,000 calibration +
    2,000 validation each; new c\*_sched) and arm (ii) (2,000).
  - Fresh instance session 754312389. New seed bases 20261024 (calibration) and 20261025 (validation), disjoint
    from every earlier run.
  - D17's pass rule: forbidden ≤ 0.015 with Wilson 99% upper ≤ 0.02, for each calibrator and arm (ii).
  - The stationary battery declares no lines and is not re-run; c\* = 1.483 is carried from G2.lock.fresh.
  - Arm (i) is run as a **diagnostic, reported only and never graded** (D19). It shows whether the D20 list absorbs
    the 9/2 and 11/2 excess.
  - The result also reports the named list, whether it covers 9/2 and 11/2 × f_base, and the median testable
    fraction, since more lines mean fewer testable fractions.
- **Fundamental naming (Will 2026-10-21).**
  - Family detection is validated (G4.family). Fundamental naming is **not**: the named fundamental equals the
    planted f0 in 40–100% of strong locks.
  - No result may name a specific fundamental until a post-seal diagnostic validates it.
  - In code, `lock_readout` labels every read `fundamental_status = UNVALIDATED`.

#### D20 results (2026-10-21; reported after the runs, nothing above amended)
- **Line check** (`D20.lines.check`): PASS. The planted alternation names all 6 half-integer lines in 20/20
  tables. i.i.d. sequences name no off-harmonic line in 50/50 tables.
- **Lines on the gate instance** (`D20.lines`, timing only): 754312389 has 18 named lines. 10 are timing lines;
  the 4 not in D17 sit at 0.005, 2.993, 4.007 and 4.993 × f_base.
  - **9/2 and 11/2 × f_base are not covered.** The onset lattice makes every label train's S periodic in
    f_base, so the two are one half-integer alias.
  - Its largest S is 2.96 (TF = 15 onsets; pointwise p = 1e−3), against the threshold 4.87. Among M·J ≈ 21,600
    tests that is chance-sized (`diagnostics/d20_half_integer.json`).
  - Reading: the arm (i) excess is driven by the protocol, but it is not a periodicity of the table. It is a
    fluctuation of this one fixed stimulus order, and it recurs in every replicate because all replicates share
    the table.
- **G2.lock.D20: FAIL as sealed on arm (ii)** (`sealed_fail/G2.lock.D20.json`).
  - c\*_sched = 1.351 (gamma(4)'s q99; Poisson 1.318).
  - Calibrators: 18/2,000 and 9/2,000, both pass.
  - **Arm (ii), λ̂_LOO: 33/2,000** (rate 1.65%, Wilson 99% upper 0.0256): fails both clauses.
  - Arm (i) diagnostic, not graded: 31/2,000.
  - Witness: prime 3 at z = +16.5.
  - Testable set per train: 24 of 384 Farey points; 6 excluded by lines, the rest unreadable for controls.
- **Attribution** (`diagnostics/lock_d20_threshold.json`, reported only).
  - **Not the D20 lines.** At D18's threshold 1.375, D20's arm (ii) reads 23/2,000, against D18's 22/2,000.
  - **The threshold moved.** c\*_sched fell from 1.375 to 1.351 with the new calibration seeds; the bootstrap SD
    of a calibrator q99 is 0.024–0.034.
  - **Underneath:** in both runs, arm (ii)'s tail sits above its calibrators'. Its validation q99 is 1.38–1.39,
    against 1.30–1.36 for the calibrators. Over 1.351, arm (ii) reads 25 and 33 per 2,000, against 9–23 for the
    calibrators.
  - So arm (ii) passes or fails on calibration noise. D18's pass (22/2,000, Wilson 0.0188) was within that
    noise.
  - Not diagnosed: whether the excess is residual leakage after λ̂_LOO, or the extra variance the λ̂_LOO
    estimate adds.
- **Open for Will:** the successor (a new rule, fresh seeds).

### D21 (2026-10-26, Will): the schedule threshold, gated by a diagnostic
Written before any run it governs; post hoc to G2.lock.D20, so every run below has fresh seeds.

**Diagnostic** (`gates/diagnostics/d21_diag.py`; reported only; synthetic; seed base 20261027).
- Instance: session 754312389 (timing only), f_max = 2 Hz. Every read uses the D20 lines of the table it reads.
- Known-answer checks of the new code first (`gates/d21_oracle_check.py`; it must PASS before the diagnostic
  runs):
  - the closed-form expected-rate path equals the DC subtraction for a constant rate;
  - the closed-form schedule-rate integral equals a fine trapezoid sum to 1e−4;
  - the tiling multiplies every condition's presentations exactly.
- **(a) Oracle.** 2,000 schedule-locked negatives (`sched_train`, no lock). Each is read through λ̂_LOO (arm
  (ii)) and through the **true generating rate**, integrated in closed form (`negatives.sched_rate_integral`).
  - The λ̂_LOO grid samples at 17 Hz and cannot carry the 15 Hz TF modulation, so a sampled oracle would alias.
  - Reported only, outside the reading: the true rate sampled on λ̂_LOO's own grid.
- **(b) Location.** Over arm (ii) exceedances of the banked c\*_sched = 1.3513:
  - observed = the number whose argmax fraction is **near** a line;
  - expected = the sum, over the same trains, of the share of that train's testable fractions that are near.
  - **Near:** some harmonic the fraction's C_h uses lies within 2W of a D20 named line. D17 already removes
    harmonics within W, so this is the first resolution ring outside the exclusion.
  - "Line or harmonic": the D20 list already holds the k·f_base and m·TF harmonics.
  - Ratio = observed / expected.
- **(c) Trial scaling.** k = 1, 2 and 4 copies of the table (`negatives.tile_schedule`).
  - Copy 0 is the real table. Copies 1 and up keep the timing slots, with their labels permuted under a fixed
    seed. An identical repeat would add a comb of lines at multiples of 1/(copy period); a timing check found
    262 lines at 4×.
  - 1,000 arm (ii) trains at k = 2 and 4 (k = 1 is (a)'s arm (ii)). 1,000 Poisson and 1,000 gamma(4) calibrator
    trains at every k.
  - Tail gaps: g95_k = q95(arm ii) − max over calibrators of q95, and g99_k likewise.
- **Reading** (Will's three, made a lattice; bootstrap 95% CIs, B = 2,000, fixed seeds):
  1. **INTRINSIC** if the paired CI of q99(arm ii) − q99(oracle) reaches 0 or below, i.e. the oracle is as heavy as
     arm (ii). Adopt D21; record that schedule-locked trains have a heavier tail.
  2. Otherwise the oracle **matches** the calibrators iff its q99 CI meets [1.30, 1.36]. If it does not, the result
     is **NO BRANCH**: stop and report to Will.
  3. Location is **INAPPLICABLE** if expected < 1: stop and report.
  4. **LEAKAGE** if the ratio > 2. Do not adopt D21: diagnose and draft a λ̂_LOO repair (reported only, no gate run),
     and report back.
  5. **ESTIMATION VARIANCE** if the ratio ≤ 2 **and** the tail shrinks. Shrinks means: the CI of g95_1 − g95_4
     lies above 0, g99_4 < g99_1, and g95_2 ≤ g95_1. Adopt D21.
  6. Ratio ≤ 2 without shrinkage: **NO BRANCH**: stop and report.

**D21 rule** (applied only if the reading is INTRINSIC or ESTIMATION VARIANCE; `gates/g2_lock_d21.py`, committed
before it runs).
- c\*_sched = the max of the 99th percentiles of three calibrators on the protocol:
  - Poisson and gamma(4) at the schedule's span and mean rate (as before);
  - schedule-locked trains read through λ̂_LOO (new).
  - Each has 1,000 replicates, with D20 lines.
- **Two independent calibrations**: seed bases 20261028 and 20261029.
- **Validation** on 20261030: 2,000 each of Poisson, gamma(4) and arm (ii) trains.
- Pass: every validation row ≤ 1.5% with Wilson 99% upper ≤ 0.02, under **both** calibrations' thresholds.
- The threshold used downstream is the larger of the two calibrations' c\*_sched.
- The stationary battery is unchanged (c\* = 1.483). Arm (i) is not read (D19).

**G2 rate row** (`gates/g2_rate_row.py`; seed bases 20261031 calibration, 20261032 negatives).
- The rate negative only, at **n_tr = 28 trials per orientation** (×1.27).
- The banked run at 22 trials had qualifying events of mean 3,944 and SD 98 (minimum 3,538), so 28 trials put
  N_min about 9 SD below the mean.
- A segment-matched calibration at the new structure, 500 per template. 1,000 negatives.
- Counts are reported over **all** replicates. The row passes iff **no** replicate is UNDERPOWERED **and**
  misclassified (GUE or GOE) ≤ 0.01 with Wilson 99% upper ≤ 0.02 at n = 1,000.

**G4 schedule cells** (`gates/g4_sched_d21.py`; seed base 20261033). G4.family's schedule cells are re-run once
under the D20 lines and the D21 threshold:
- fractions 1/2, 1/3 and 2/5; κ = 1 and 4; ε = 0 to 0.2; 200 per cell.
- Pass as G4: ε = 0 detection ≤ 0.015 with Wilson 99% upper ≤ 0.03.
- Reported: ε₅₀ and detection against G4.family's schedule cells (the change in sensitivity).

**Then** the seal, then the H1 rule commit (N_min = 4,000), then H1 on Allen. The original G2-lock FAIL stays in
`sealed_fail/`.

#### D21 diagnostic result (2026-10-27; reported after the run, nothing above amended)
`gates/results/D21.diag/result.json`. Branch **INTRINSIC**, so D21 is adopted under its committed rule.
- **(a) Oracle.** On the same 2,000 schedule-locked trains:
  - q99 is 1.3672 with the true rate (CI 1.324–1.398) and 1.3678 through λ̂_LOO.
  - The paired CI of the difference is [−0.034, +0.047], so it includes 0.
  - Over the banked 1.3513: oracle 24/2,000, λ̂_LOO 27/2,000.
  - The heavier tail belongs to the schedule-locked trains themselves, not to λ̂_LOO.
  - Reported only: the true rate *sampled on λ̂_LOO's 17 Hz grid* reads q99 1.405 (29/2,000). That is the aliasing of
    the 15 Hz modulation that the closed-form oracle avoids.
- **(b) Location was structurally empty.**
  - No testable fraction of any train has a C_h harmonic within 2W of a D20 line. Observed = expected = 0 in all
    2,000 trains.
  - So the location arm could not fire as designed. Lattice step 3 (INAPPLICABLE) would have stopped the run had it
    been reached; step 1 decided first.
  - Recorded as a dead arm: this design cannot detect leakage near lines on this protocol. Leakage from λ̂
    estimation is excluded by (a) instead.
- **(c) The tail shrinks with trials.**

  | k | g95 | g99 |
  |---|---|---|
  | 1 | 0.054 | 0.040 |
  | 2 | 0.014 | −0.023 |
  | 4 | −0.007 | 0.020 |

  - The CI of g95_1 − g95_4 is [0.008, 0.119].
  - With (a), the excess is a property of the finite protocol: one fixed sequence of about 600 presentations, as in
    D20's half-integer finding. It dilutes as presentations are added (copies 1 and up have their labels permuted).
- **Recorded, as Will directed:** schedule-locked trains themselves have a heavier max-C_h tail than stationary
  calibrators at the schedule's span and rate. At k = 1 the q99 gap is about 0.04.

#### G2.lock.D21 result (2026-10-27): FAIL as sealed; the D21 path stops (reported after the run)
`sealed_fail/G2.lock.D21.json`.
- **Calibration 0** (base 20261028): q99 Poisson 1.325, gamma(4) 1.324, λ̂_LOO 1.283; c\*_sched = 1.325.
  - Validation: Poisson 21/2,000 passes. **gamma(4) 31/2,000** (Wilson 0.0244) and **λ̂_LOO 33/2,000** (0.0256) fail.
- **Calibration 1** (base 20261029): q99 1.317, 1.304 and 1.369; c\*_sched = 1.369.
  - Validation: 15, 21 and 19 per 2,000, all pass.
- Witness: prime 3 at z = +10.2.
- §7 convergence: NOT RUN (recorded as such).
- **Attribution: the gate's design, not the instrument** (`gates/diagnostics/lock_d21_design_power.py`, reported
  only).
  - Under exact exchangeability (every family drawn from one distribution, so every threshold is exactly right), the
    committed structure passes with probability **0.556**. That structure is: q99 of 1,000, max over 3 families,
    2 sets, and 2,000 validation draws judged by ≤ 1.5% and Wilson 99% ≤ 0.02, which allows k ≤ 23.
  - A single row passes with probability 0.879. A D20-like single set passes with 0.632.
  - So the pass rule sits too close to the threshold's nominal 1% rate: a correct instrument fails about half the
    time. The same holds for G2.lock.D20's FAIL and D18's narrow pass.
  - The two calibrations' λ̂_LOO q99 differ by 0.086. That is a 1.8-SD draw under the bootstrap SD of 0.034.
- **Successor grid** (reported only; P(PASS | exact) for the D21 structure):

  | calibration n | q99 | q99.5 | q99.9 |
  |---|---|---|---|
  | 1,000 | 0.556 | 0.992 | 1.000 |
  | 2,000 | 0.534 | 0.997 | 1.000 |
  | 5,000 | 0.487 | 0.999 | 1.000 |

  - More calibration replicates do not help at q99. The threshold quantile does.
  - The cost of q99.5 or higher is a higher c\*_sched, so lower G4 sensitivity. Not measured.
- **Per the plan:** no G4 schedule-cell re-run. The successor is Will's call.

### D22 (2026-10-28, Will): the schedule threshold at q99.5, sized by the power check
Written before any run it governs. Code: `gates/g2_lock_d22.py`; power check `gates/d22_power.py`, which passed at
`gates/results/D22.power`.
- **Design.** D21's: three calibrator families on the protocol (Poisson and gamma(4) at the schedule's span and mean
  rate; schedule-locked trains through λ̂_LOO), with c\*_sched = the max over families.
  - **Changes:** the threshold quantile is **0.995**. There are 2,000 calibration replicates per family per set and
    4,000 validation per family.
  - Two independent calibration sets (bases 20261041 and 20261042); validation on base 20261043.
  - Pass: every row ≤ 1.5% with Wilson 99% upper ≤ 0.02 under both sets. The threshold used downstream is the
    larger of the two.
- **Stimulus order.** Calibration trains use session 754312389's **actual** order (`sched_train` on the real table),
  as D21's did. D21 never randomised the order, so the 0.086 between its two sets was sampling noise, and no
  across-order spread is owed (DECISIONS 2026-10-28, reading 1).
- **Why the sizes changed** (the pre-commit check, D23).
  - The D21 design at q99.5 (1,000 / 2,000) passes **0.994** if the families are exchangeable, but only **0.919** if
    one family sets the threshold. The second case is realistic after D21's INTRINSIC finding. That fails D22's
    ≥ 0.99.
  - At 2,000 / 4,000 it passes 1.000 and **0.99925**.
  - The D21 design as run (q99, 1,000 / 2,000) had a realistic pass probability of **0.426**.
- **Sensitivity cost against q99** (`gates/g4_sched_d22.py`). Every G4 replicate stores m_f0, the largest C_h over f0's
  harmonic set, so detection is reported on the same trains at the D22 threshold and at the q99 threshold of the
  same calibration.

### D23 (2026-10-28, Will): standing rule — a calibrated gate's pass probability is simulated first
- **No calibrated gate is committed until its P(PASS | instrument exactly right) is ≥ 0.95**, simulated for the
  committed structure: rows, sets, max-over-families and both clauses. A gate's own rule may demand more (D22:
  0.99).
- The simulation is `gates/power.py`. It brackets the families between **exchangeable** and **dominant** (one family
  sets the threshold), and the minimum of the two is the number that counts.
- **Retro-check of the committed calibrated gates** (2026-10-28):

  | gate | P(PASS \| exact) | meets D23 |
  |---|---|---|
  | G2-lock stationary battery (D15: q99, max of 5, 1,000 / 2,000) | 0.62–0.80 | **No** |
  | G3 acceptance (q99 of 500, 200 validation, ≥ 0.95 with Wilson lower ≥ 0.90) | 0.998 | Yes |
  | G4 ε = 0 rule (n = 800, ≤ 1.5% with Wilson ≤ 0.03), true rate ≤ 0.5% | 0.999 | Yes |
  | G4 ε = 0 rule, true rate 1% | 0.889 | — |

  - The battery's committed PASS stands: a pass from a low-power design is still a pass, and the defect is the
    false-fail side.
  - But its 2× run under the same design would be uninformative, and D23 forbids committing it. **For Will:** a
    D23-compliant battery (q99.5, 2,000 / 4,000 per negative: P = 0.999) changes c\* and so G4's stationary
    thresholds.

### D24 (2026-10-28, Will): §7 convergence, and the set-but-never-computed sweep
- **Defect logged.** Ten gate scripts wrote `convergence_agrees=True` with no run (audit 5a0ce5d). All of them now
  write `convergence_agrees=None` with a pointer. Convergence is decided only by `gates/convergence.py`, which
  compares each gate's committed result with its `.x2` result row by row.
  - Committed results keep their old field; this entry supersedes it.
- **"2×"** (`--x2`, `common.X2`; seed bases shifted by 1000, disjoint from every earlier base):
  - stationary gates: 2× train length. G1 (12,000 events), G1b (GUE 5,000, renewal 8,000, Fibonacci 8,000/ρ), G3
    (N = 4,000), G2 class (N = 8,000; labels still gate at N_min), the G2 rate row (56 trials: its protocol is
    synthetic, so it is a train length), the G2-lock stationary battery (N = 4×10⁴), and G4's stationary cells
    (N = 4×10⁴, threshold from the 2× battery);
  - schedule gates: 2× replicates at the fixed protocol. G2.lock.D22.x2 (4,000 / 8,000) and G4.sched.D22.x2 (400
    per cell).
  - The doubled-presentation reading (D21 diagnostic (c)) is descriptive only.
  - Legacy witnesses on fixed-size inputs are not re-run at 2×.
- **Agreement:** every row's pass flag and the gate outcome are the same at 1× and 2×; otherwise the gate is **void**
  (§7).
- **The sweep** for other set-but-never-computed verdict fields, each with a reproducing test, is in
  `gates/SWEEP_UNCOMPUTED.md`.
  - Already found and fixed: `witness_fails_as_required=True` as a constant in `g4_family.py`, which now reads None
    ("none run").
- **Order.** G1, G1b and G3 at 2× now. Then the G2 class half and the rate row at 2×. The G2-lock battery and G4
  stationary 2× runs wait on Will's D23 call. The schedule gates wait for D22.

**Seed-base registry from D21 on:**
- 20261027 (D21 diagnostic);
- 20261028–30 (G2.lock.D21);
- 20261031–2 (G2 rate row);
- 20261033 (G4.sched.D21, not run);
- 20261040 (D22 power);
- 20261041–3 (G2.lock.D22);
- 20261044 (G4.sched.D22);
- every base + 1000 under `--x2`.

**Construction rule: thinning (from the 34d handover, 2026-10-28).**
- Thinning a point process with retention p maps any count-variance ratio r to p·r + (1−p)(1−1/K)·N/(N−1), about
  (r + 1)/2 at p = ½. More generally, thinning pushes every repulsion or rigidity statistic toward its Poisson
  value.
- So a subsample replicate is a **different statistic**, not an error bar for the full-sample one. Error bars
  resample whole independent units: trains, matrices, X-windows, sectors, sessions, units, trials.
- Known-answer test: `gates/tests/test_thinning_rule.py`, on CUE(200), K = 10:
  - full sample 0.0327;
  - half-sample mean 0.4688, against the mapping's 0.4686;
  - a bootstrap over whole matrices recovers the full-sample value.
- ARSv2's own code has no such site (`gates/SWEEP_34D_SIBLING.md`). The ledger marks the imported 34d σ² verdicts
  as not established (`ledger/F34D_IMPORT.md`).

### D25 (2026-10-28, Will): the stationary battery's successor
Written before any run it governs; post hoc, fresh seeds.
- **Design.** The D15 battery's five stationary negatives at N = 2×10⁴. Per negative: **2,000 calibration** (base
  20261045) and **4,000 validation** (base 20261046).
  - c\* = the max over negatives of **q99.5**. Each negative passes at ≤ 1.5% with Wilson 99% ≤ 0.02.
  - The q99 c\* of the same calibration values is reported.
  - Power (D23, `gates/results/D25.power`): P(PASS | exact) is 1.000 exchangeable and **0.9998** dominant. The D15
    design was 0.81 / 0.61.
  - Code: `g2_lock.py --d25`, gate G2.lock.D25.
- **Witness**, v2, able to fail: 20 planted-lock trains (20% at 1/3, κ = 4, at the battery's N) must all exceed c\*.
- **The old battery** (G2.lock.fresh, D15 design) is recorded as **passed under the old design and superseded by
  D25**. Its P(PASS | exact) was 0.62–0.80.
- **G4 stationary cells under D25** (`g4_family.py --d25`, gate G4.family.D25, base 20261047). Each replicate stores
  m_f0, so detection is reported at the D25 c\* and at the same calibration's q99 c\*, on the same trains.
- **2×:** both runs with `--x2` (N = 4×10⁴, bases + 1000), compared by `gates/convergence.py`.
- **G0 sweep rows.** The six convergence rows count only once their 1× **and** 2× results come from the fixed code
  (both re-run in spot's venv_arsv2).
  - G0.zeta-rigidity's PASS is **suspended** until its planted-effect witness has run and failed. The witness is
    2% of the zeros deleted at random (seeded); it must fail both the rigidity criterion and A3 completeness.
- **D21 annotation.** The G2.lock.D21 FAIL had a realistic P(PASS | exact) of 0.43, so it carries little
  information. It stays filed in `sealed_fail/`.
- **82fac631** is classified a 34d-type defect (`sweep/CORRECTIONS.jsonl`; ledger flag
  F34d_82fac631_subsample_retraction, SESSION). The catalogue rows that called it a fix are left as written and
  superseded by the record.

**D24 sweep: reproducing tests** (`gates/tests/test_uncomputed.py`; table in `gates/tests/RESULTS_uncomputed.md`).
- One test per finding reproduces the defect on the code that produced the committed results (93ec735).
- Companions show the live state:
  - **fixed:** A1 (the six G0 rows), A2 (zeta witness), A3 (both G4 scripts), A4 (G1–G4 convergence);
  - **still present, strict xfail:** A5 (UNDERPOWERED check built from constants), A6 (lattice detector hard-coded
    silent on segmented reads; conservative for the pass rule), A7 (G4 passes vacuously on an all-UNREADABLE
    background), B1 ("witness did not fire" skips D15's v2 clause), B2 (G4.sensitivity PASS over a partial
    background list), C1–C4.
- Suite: 51 passed, 9 xfailed (2026-10-28, with the thinning test).

### D26–D28 (2026-10-28, Will) — record as they land
- **D27 G0.lock (family level, post hoc):** AGREE, PASS at 1× and 2×. The argmax moved from 1/3 (1×) to the harmonic
  2/3 (2×): evidence that fundamental naming is unstable (D20 note stands). A second family {1/2} appears at 2× in a
  single read (recorded).
- **D28 A6:** H1's arm A2 reads segmented trains through decide(), so the segmented lattice detector is now computed
  (`verdict.lattice_fires_segments`; check PASS). Re-run with the same seeds (a corrected re-read of the same trains):
  the rate negatives of N_min, G2.class.fresh (1× and 2×) and G2.rate.row (1× and 2×).
- **D28 A5, A7, B1, B2:** fixed; tests flipped.
- **Known limitation (Will):** under q99.5, weak κ = 1 locks at 1/3 do not reach 50% detection by ε = 0.2 on the
  schedule. Borderline: at 2× replicates under that run's own threshold (1.4614) they reach it at
  ε = 0.189. 2/5 is unreadable on the schedule (too few controls at Q_max = 14).

- **D28 C1–C4 dispositions** (recorded before the seal; each states whether it touches H1).
  - **C1** (G1b reports C_unf = 0.0 as a measured worst deviation on its non-rigid inputs, where the unfolded
    contrast is never computed).
    - **Does not touch H1.** H1 reads no unfolded-mode contrast (its arms are spacing KS, PSTH spacings and D16
      template distances).
    - Disposition: the 0.0 is N/A, not a measurement. G1b's committed 1× and 2× results are annotated to that effect.
      The translation clause is graded on the rigid input only, where it was computed (3.4e−14).
  - **C2** (G0.jitter's peaks_pass would be vacuously true if no Bragg peak qualified).
    - **Does not touch H1.**
    - Not triggered: every σ in the committed 1× result has 1–2 peak rows. Disposition: recorded. A vacuous case will
      be reported as None on any future run.
  - **C3** (G3's clock validation is one deterministic read reported as LATTICE 200/200).
    - **Does not touch H1.** H1 uses no G3 label.
    - Disposition: the result is read as "1 deterministic read (LATTICE) standing for 200 identical inputs". RESULTS.md
      says so. The GUE and Poisson rows are real 200-replicate reads.
  - **C4** (the ledger upgrades the 24 sampled claims' grades to SESSION when TRACE_AGREEMENT.md exists, without
    reading it).
    - **Does not touch H1's read.** H1's rule reads no ledger grade; the ledger records H1's status (re-scoped)
      separately.
    - Disposition: recorded as a ledger construction note. The upgrade's intent is documented in
      TRACE_AGREEMENT.md. A content-keyed upgrade is queued for the Task 2 follow-up; it is not a seal blocker.

### D29 (2026-10-28, Will): G0.Fibonacci successor
Written before any run it governs; post hoc. Code: `g0_known.py fibonacci_d29`, gate G0.Fibonacci.D29.
- **Part 1 (graded, at 1× and 2×): the predicted strong peaks are detected.**
  - Strong peaks are every exactly enumerated module point with predicted height H·I ≥ 10× the detection floor
    (the background median).
  - Each must have a measured local maximum of S within one W_res, with measured/predicted in **[0.8, 1.25]**
    (stated in advance; the coherent prediction from the M reference).
  - Pre-check first: the strong subset's reference changes by < 2% between M and 2M. Otherwise part 1 is
    NOT_CONVERGED.
- **Part 2 (descriptive):** whether every detected maximum is explained (D3 against the M reference).
- **Part 3 (descriptive):** the lowered-floor study at floor/10, floor/100 and floor/1000, reporting the
  M-against-2M change at the candidate maxima at each. Then stop.
- **f = 0.72245** is recorded as explained by a coherent sum of ten sub-floor module points (ratio 1.008). The
  single-point test design was wrong for a dense module.
- **Engine false-positive control** rests on G2's negatives, not on this row.
- **Labels:** the D26 result stays filed as NOT_CONVERGED. G0.Fibonacci's VOID lifts only if part 1 passes at both
  sizes.

### D30 (2026-10-28, Will): G0.Fibonacci, final successor
Written before any run it governs; post hoc. Code: `g0_known.py fibonacci_d30`, gate G0.Fibonacci.D30.
- **Strong set:** module points with H·I ≥ 10 × floor (floor = the background median), **clipped to the open interior
  of the measured grid** (fg[0] + W_res < k < fg[−1] − W_res). Clipped points are listed, not graded.
- **Reference:** every module point with H·I ≥ floor/1000 (M), and its doubling (2M).
  - Re-confirmed before grading: the change between M and 2M at the strong points must be < 2%, else NOT_CONVERGED.
  - The D29 study measured this at 0.65% (1×) and 1.6% (2×), at the candidate maxima.
- **Tolerance [0.8, 1.25]: stated to exceed the reference uncertainty plus measurement noise.**
  - The Fibonacci chain is deterministic, so S carries no sampling noise. The χ²₂ₖ/2K spread applies only to random
    trains; the note in NEXT_STEPS_2026-10-28 mis-stated this.
  - What separates a measured strong peak from its prediction is:
    - the reference uncertainty, < 2% by the re-confirmation;
    - the sub-floor and background content under the peak, ≤ floor/(10·floor) = 10% for the weakest strong point by
      construction.
  - The total is ≤ 12%, inside the window's narrower side (−20%). **No widening is needed.**
- **Graded at 1× and 2×.** Every strong point must have a measured interior local maximum within W_res with
  measured/predicted (the M reference, evaluated at that maximum) in the window. The Sturmian witness must fail.
  **The VOID lifts only if both sizes pass.**
- **Fallback (committed 2026-10-28):** if D30 does not lift the VOID, G0.Fibonacci is an unresolved known limitation
  (quasicrystal pure-point readout uncertified). The seal proceeds without it only if H1's verdict does not rest on
  quasicrystal or LATTICE templates, and any such class in H1 output is labelled uncertified.

## SEAL (2026-10-29)
- **§7 closed.** Every convergence pair AGREEs. The recorded exceptions are G0.lock, superseded by G0.lock.D27 (AGREE),
  and G0.Fibonacci, lifted by D30 (PASS at 1× and 2×).
- **Conditions R1–R4 of `gates/seal.py` are met:**
  - every required gate PASSes;
  - every power check and known-answer check PASSes;
  - the engine, gate code and this spec are committed.
- **Nothing is uncertified** (the D30 fallback was not needed).
- **`gates/SEAL.json`** records the sha256 of this spec (as sealed), DECISIONS.md, every engine file and the 28 gate
  results the seal relies on, with the environment.
- From here the spec is binding. Changes need an amendment through Will, after the seal, and any rule that selects,
  weights or thresholds is committed before it is computed.
- **Next, in order:** the H1 rule commit (N_min = 4,000), then H1 on Allen only.

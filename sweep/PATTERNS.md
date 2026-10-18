# Task 0b — defect-family catalogue (sealed before any site is searched)

This file, `families.py`, `family_map.tsv` and `site_signatures.py` are committed together, **before** the
first site search. They select which code gets tested and how, so under the standing rule they precede the
quantities they act on.

## What came before
1. **Step 1** (`list_defect_commits.py`): a keyword screen over all 1,852 deduplicated legacy commits →
   803 selected.
2. **Step 2** (`classify/`, `merge_classify.py`): six classifiers read every selected commit's message and
   diff → `classified.jsonl`.
   - Kinds: CODE_DEFECT 318, CLAIM_RETRACTION 162, PROCESS_DEFECT 91, DOC_DEFECT 59, NOT_DEFECT 173.
   - The classifiers' output is **model-written**. It is a candidate list, not a finding. Every site the
     sweep reports is re-read in the legacy source before it is called a defect.
3. **Step 2b** (`families.py`): 246 code-bearing raw pattern names (396 rows) → 21 families. The mapping
   refuses to run if any name is unmapped or mapped twice.

## Families and tiers

| family | tier | rows | shape |
|---|---|---|---|
| F01 | A | 46 | clipped / railed / truncated bounded estimators |
| F02 | A | 13 | unfolding mismatched to density or scale |
| F03 | A | 3 | Farey-band / RF axis collapse |
| F04 | A | 7 | output tied to the unit of t |
| F05 | A | 14 | counting-function fit unfolds |
| F06 | A | 6 | argmin-to-surmise classifier, no reject option |
| F10 | A | 7 | superposition / pooling before a spacing or RF statistic |
| F11 | A | 6 | event extraction that manufactures repulsion |
| F12 | A | 4 | stride decimation / positional slicing before a pair statistic |
| F19 | A | 20 | RMT / arithmetic generators and reference formulas |
| F20 | A | 8 | data completeness and input pinning |
| F14 | B (A for large phase) | 41 | numerical precision, grids, convergence |
| F08 | B | 17 | null / surrogate calibration |
| F09 | B | 16 | copy drift of estimators and constants |
| F13 | B | 29 | error models, weights, rates, denominators |
| F16 | B | 13 | fail-open lookups |
| F17 | B | 26 | harness, shell, paths |
| F07 | C | 18 | one-sided calibration; calibrator realism |
| F15 | C | 34 | verdict and inference design |
| F18 | C | 44 | checker and audit tooling |
| F21 | C | 24 | arc-local or external code |
| F22 | A | 0 | anchoring / origin: a windowed or gridded statistic whose grid origin is tied to the data (added by A9, round 56) |

- **Tier A:** grep every site, dispose of each hit, and run the family's red-path test at every testable
  site.
- **Tier B:** grep inventory; a mechanical test where one exists, otherwise dispose by reading.
- **Tier C:** no grep. These become ARSv2 construction-time rules and ledger inputs.

## Site universe and signatures
- **Universe:** the tip of every legacy branch (local and origin), via `git grep`, deduplicated by
  (blob, line).
- **Files:** `*.py`; F17 also searches `*.sh`.
- **Exclusions:** `archive_v1grid/` and `.claude/`.
- **Signatures:** in `site_signatures.py`. They are recall-oriented PCREs: they find candidates and decide
  nothing.

## Disposition rule for each hit (sealed)
1. **FP**: the hit does not instantiate the family's defective shape. One-line reason required.
2. **SHAPE**: it does. Then exactly one of:
   - **RED**: the family's red-path test was run on this site's code and reproduced the original symptom.
   - **GREEN**: it was run and did not.
   - **UNTESTABLE_INLINE**: the shape sits in driver code with no callable entry point. The reason is stated;
     the site stays a shape finding and is **not** promoted to RED.
3. Each SHAPE site is also tagged:
   - **FIXED_SITE**: the place an earlier commit already fixed;
   - **KNOWN_UNFIXED**: a classifier row says `not_fixed`;
   - **MISSED**: neither. These are the sweep's product.
4. Linking a SHAPE site to the standing claims it feeds is Task 2's job. The sweep records the path only.

A test is run on legacy code only by **importing** it from the read-only worktree (`ARS_legacy_main`, pinned
`fe91766`) or from a blob at a recorded hash, with `PYTHONDONTWRITEBYTECODE=1`. Legacy drivers without a
`__main__` guard are never imported (importing them runs them). Their sites are UNTESTABLE_INLINE unless the
shape is a single expression that can be evaluated verbatim. In that case the verbatim text and its blob are
recorded.

## Red-path tests for tier A (sealed numbers)

Shared settings:
- synthetic n = 10,000 events, 20 seeds;
- KS critical value at n = 10⁴, α = 0.01: 1.628/√n = 0.0163;
- every test carries a **witness pair**: a known-defective legacy site that must turn RED, and a correct
  reference implementation in the test that must stay GREEN. A test whose witness pair does not split is
  void.

**F01 (rail).**
- Input: gamma-renewal spacings, shape 0.3 (clustered, so R₂ > 1 near 0 and ∫₀¹(1 − R₂) < 0), plus a Brody
  fit on the same spacings.
- RED if ≥ 19 of the 20 seeds return exactly the bound value (a pileup; the legacy TOOLKIT §9.C
  distinct-ratio rule needs n ≥ 100, so at n = 20 the exact-bound count is used instead).
- Witness: `arithmetic_toolkit.pair_correlation_full`'s clipped `repulsion_integral` must be RED; the
  unclipped reference GREEN.

**F02 (unfold).**
- (i) Inhomogeneous Poisson with rate 1 + 0.9·sin(2πt/2000). After the site's unfold, the KS of spacings
  against Exp(1) must be ≤ 0.0163 in ≥ 18/20 seeds. RED otherwise.
- (ii) GUE N = 2000, semicircle density. After the site's unfold, Σ²(L = 10) must lie within ±20% of the GUE
  formula. RED if it is outside, or above the Poisson value 10.
- Witness: `unfold_unit_mean` (global mean) must be RED on (i); a local unfold with k = 50 event-count
  bandwidth GREEN.

**F03 (band collapse).**
- Input: Poisson with a period-7 component (every 7th event displaced onto a lattice).
- RED if the per-band pooled spacing samples are pairwise indistinguishable (max two-sample KS between
  bands ≤ the α = 0.01 critical value for the band sizes) **and** no band separates the injected period from
  a matched pure Poisson.
- Witness: `joint_q_profile` must be RED; a mod-1 phase readout (|m₁| at f = 1/7) GREEN.

**F04 (units, = G1).**
- Run the site on t and on 1000·t. A unit-free output that changes by more than 1e-9 relative is RED.
- An output that declares physical units is exempt only if the declared transform holds exactly.
- Witness: `padic_amplitude_v4` must be RED; any unfolded-spacing statistic GREEN.

**F05 (counting-function unfold).**
- (i) GUE N = 2000, unfolded by the site. The binned unfolded density (20 bins) must have χ² p ≥ 0.01
  against flat, and mean spacing 1 ± 0.01.
- (ii) Synthetic degree-2 L-function heights drawn from the degree-2 density. Unfolded with the site's
  counting function, the mean spacing must be 1 ± 0.02. RED otherwise.
- Witness: `run_second_order.py`'s degree-1 formula on degree-2 heights must be RED (mean ≈ 0.72); the
  degree-2 formula GREEN. Expression evaluated verbatim: the driver has no guard.

**F06 (no reject).**
- Inputs: a perfect clock t_k = k, and a jittered clock with σ = 0.05.
- RED if the classifier returns Poisson, GOE or GUE for either input.
- Witness: `arithmetic_toolkit._classify` must be RED; a classifier with a reject option GREEN.

**F10 (superposition).**
- (i) K = 10 independent gamma(shape 4) renewal trains. Each train alone has a mass < 0.3 fraction below
  Poisson's 0.259. The site's pooled statistic is RED if it is read as the per-train class while sitting
  within 0.0163 KS of Exp(1).
- (ii) RF on K = 10 concatenated unfolded GUE sequences of equal length: RED if |a_K| exceeds the 99th
  percentile of the other |a_q|, q ≤ 50.
- Witness: (ii) on `ramanujan_fourier` with concatenation must be RED; per-object RF averaged GREEN.

**F11 (extraction).**
- Input: AR(1) Gaussian noise, φ = 0.9, 10⁵ samples, with no events in it.
- RED if the events extracted by the site's rule have a mass < 0.3 fraction below 0.13, i.e. half of
  Poisson's 0.259: repulsion manufactured from noise.
- Witness: `scipy.signal.find_peaks` with prominence must be RED; Poisson thinning of the same samples
  GREEN.

**F12 (decimation).**
- Input: GUE N = 2000 bulk. ⟨r̃⟩ on the full sequence ≈ 0.60 (the reference value is fetched from Atas et al.
  2013 before the run, and is UNVERIFIED until then).
- After the site's decimation or slice, RED if ⟨r̃⟩ moves by more than 0.02.
- Witness: stride-2 decimation must be RED; a contiguous bulk window (the central 80% of eigenvalues by
  index) GREEN.

**F14 (large phase).**
- Compute Σ_k e^{2πi f t_k} in float64 for f·t up to 10¹⁰, against an evaluation with the phase reduced
  mod 1 in exact integer + fractional arithmetic.
- The phase error threshold is 1e-6 rad, which is reached at |argument| ≈ 4.5·10⁹ in float64.
- RED if the site's banked inputs reach |argument| ≥ 10⁹. The magnitudes are read from the site's inputs and
  recorded.

**F19 (generators and references).** The known answers:
- **GUE generator:** semicircle radius 2 ± 0.02 at the code's normalisation; diagonal variance matches the
  stated β.
- **β-Hermite tridiagonal (β = 2):** diagonal ~ N(0, 2).
- **Σ² reference formulas:** match the numerically integrated exact two-point function within 1% at
  L ∈ {1, 5, 10}.
- **erfc-as-Φ:** Φ(1) = 0.8413 ± 1e-4.
- **Wigner surmise constants:** unit mean and unit norm to 1e-10.
- A disagreement at a site is RED.

**F20 (completeness).** For every zero list a site loads (the file is located and hashed):
- for ζ, the count must match the Riemann–von Mangoldt N(T) at the top of the list within ±2;
- no gap is below 10⁻³ or above 5 mean spacings;
- RED otherwise.
- L-function lists must state their degree and conductor; if they don't, the site is UNTESTABLE.

## Tier B
- **F08:** the null exceedance rate implied by the site's draw count and SD convention is computed by
  simulation: P(z > 2) with N draws, ddof = 0 or 1. It is RED if > 5% where the site reads z > 2 as
  significant.
- **F09:** AST-normalised body hashes per canonical estimator name across sites (distinct hashes =
  drift); reference constants against one table, with the values fetched from primary sources.
- **F13, F16, F17:** disposition by reading, with the rule above.
- **F14** apart from large phase: disposition by reading.

## What this sweep can and cannot show
- It finds other sites of shapes that were already found once. It cannot find a defect class nobody ever
  reported.
- A RED site shows the shape reproduces its symptom on a constructed input. Whether that changed a banked
  result is a separate question, for Task 2's trace and Task 3's re-reads.

## Amendments (before any red-path test was written or run)

- **A1 — recall (signatures).** The first search recalled 7 F06 paths against the 19 in the legacy
  `gate_census/GATE_CENSUS.md` duplicate hunt. Three signatures were added and none removed, and that census
  is now a recall witness the search must satisfy (`site_signatures.py`). Recall witnesses for other
  families are added wherever an independent legacy census exists.
- **A2 — F03 "matched pure Poisson".**
  - As written, the injected train and a fresh Poisson train differ in their spacing **marginal** (moving
    every 7th event changes spacings). Every band would then separate them for a non-arithmetic reason, and
    the test could not tell axis collapse from a marginal shift.
  - "Matched" is therefore the **spacing-shuffle of the injected train**: the same multiset of spacings,
    with the phase alignment destroyed.
  - `q_max = 30`, the deployed Phase 22a value (`phase22a/ars_classify.py:30`).
  - The per-band samples are captured by wrapping `arithmetic_toolkit._classify` during the call, so the
    test reads the site's own data path rather than a re-implementation.
- **A3 — F20 criterion replaced.** The sealed rule (top-of-list count within ±2, gaps in [10⁻³, 5]) cannot
  detect a single missing zero: the count moves by 1 and the gap is about 2 mean spacings. Its witness pair
  could never split.
  - Replacement (Turing-style). With N(T) = θ(T)/π + 1 + S(T), and at T = γ_k⁺, N = k, the quantity
    k − N_smooth(γ_k) equals S(γ_k⁺), whose mean is +½.
  - A missing zero shifts every later value by −1; a duplicate shifts them by +1.
  - Rule: in every window of 50 consecutive zeros, the mean of k − N_smooth(γ_k) must lie in [0, 1].
    The band is the midpoint between complete (½), missing (−½) and duplicate (1½), so it is derived,
    not tuned. The window of 50 is a noise control.
  - Here N_smooth(T) = (T/2π)·log(T/2π) − T/2π + 7/8, valid for ζ.
  - Witness: the first 200 ζ zeros from mpmath (GREEN), and the same list with zero #100 removed (RED).
- **A4 — F04 input size.** One-unit bins on t in milliseconds need about 10⁷ bins at n = 10⁴. F04 uses
  n = 2,000 with mean spacing 0.05 s (T ≈ 100 s → 10⁵ bins in ms).
- **A5 — legacy code without a `__main__` guard.** A function definition is extracted verbatim from the
  pinned blob with `ast` and executed on its own, with numpy in its namespace, only when it is
  self-contained. The blob hash is recorded. This is how F05's witness (`run_second_order.py`
  `unfolded_spacings_lfunction`) is reached.
- **A6 — site tests (written before any site test is run).**
  - **Where code runs.** Writable scratch copies made by `git archive <rev>` (rev recorded in `.ARCHIVED_REV`
    and checked before use). The read-only pinned trees refused the imports: many `cross_substrate` modules
    `mkdir` at import time.
  - **Each site test is the family's sealed test applied to that site's own output,** through an adapter
    registered in `redpath/sites.py`. Adapter kinds, and where a site's output is not the sealed test's
    object:
    - **F02 scalar outputs** (CV, burst fraction, I_rep, mass<0.3 …). Input: the inhomogeneous train
      (rate 1 + 0.9·sin) and its oracle-unfolded twin Λ(t) (the same events made homogeneous), both scaled to
      a 10 Hz mean rate. RED if any numeric output differs between the two by more than
      max(3·SE of the paired difference over 20 seeds, 5% of the oracle mean). The 5% floor keeps a
      statistic's small, legitimate sensitivity from counting as the defect.
    - **F04 scalar outputs** use the sealed G1 rule (A4 input). Outputs that declare a unit, or that are
      counts of bins, are exempt only where named in the adapter.
    - **F05 unfolds** are tested on the sealed GUE (i) flatness criterion only: 20 bins, χ² p ≥ 0.01, GREEN if
      at least 18 of 20 seeds pass. Mean spacing is reported but not scored, because several unfolds return
      a scaled coordinate by contract. F05 counting functions for L-functions use sealed (ii).
    - **F11 functions that take events rather than a trace** (avalanche onsets, phase-randomised
      surrogates): the "no-structure" input is a Poisson train, and the sealed mass<0.3 < 0.13 rule applies to
      the events they return.
    - **F12 with a cap of 5,000** needs more than 10,000 bulk levels before the stride exceeds 1. The input
      is a β = 2 Dumitriu–Edelman tridiagonal GUE, N = 16,000 (12,800 bulk levels), unfolded at its own
      radius 2√N. The harness self-test refuses unless its edge, ⟨r̃⟩ and flatness agree with the dense GUE.
      (Corrected from N = 12,000 before any run: 9,600 bulk levels give stride 1 at cap 5,000, so the test
      would have passed vacuously.)
    - **F19 Σ² references** are scored at L ∈ {5, 10} against the exact Σ² from the GUE/GOE two-point
      functions (numerical integration). L = 1 is reported only: there the correct asymptotic GOE form itself
      deviates 1.0% from exact, so a 1% bar cannot separate correct from wrong.
  - **UNTESTABLE** is recorded with a reason where a callable needs a driver's parameter set or real data, has
    no event input, or writes outside its arguments. **F10** sites are UNTESTED (test defective).
- **A7 — tier B (2026-10-17, committed before any tier-B hit is disposed or any tier-B test is run on a site).**
  - **Population.** The 1,021 tier-B hit lines in `sites.tsv`:
    - 69 F09 estimator-definition hits (S09a) go to the mechanical drift inventory (T09 below);
    - the other 952 are grouped by (family, path, blob) into 753 reader groups (`tierB/build_inputs.py`):
      F08 93, F09 16 (constants), F13 10, F16 153, F17 424.
    - 19 F16 hits were already disposed on the ledger's traced paths (`ledger/failopen/`) at the pinned blob.
      They carry that label and grade, and are not re-disposed.
  - **F14 tier B (grids, convergence, tolerances) was never inventoried.** `site_signatures.py` has no
    signature for it. It is recorded **NOT_SWEPT**, not swept-and-clean. Its commits go to Task 1 as
    construction-time rules (a convergence check at the sealed scale).
  - **Labels.** FP / SHAPE, as sealed. A tier-B SHAPE then carries one of:
    - **RED / GREEN**, where a mechanical test below exists and ran on the site;
    - **BY_READING**, where tier B disposes by reading. That is a shape finding, never RED.
  - **F08, what counts as SHAPE.** Any of:
    - (a) a z-score against N null draws, read as significant at a threshold c. The reader records N, ddof,
      c, sidedness, and the line where the reading is made. The site then goes to T08.
    - (b) an empirical p from N draws, where the reading needs p < 1/(N+1), or where p = 0 can be reported
      (no +1).
    - (c) a z or p extrapolated beyond the range the null actually sampled, and read as a probability.
    - (d) an RNG re-seeded inside a loop so surrogates repeat across iterations or units, or null and data
      (or two arms) drawing from overlapping seed streams.

    A draw count that is not a null (replicate seeds, sweep sizes) is FP.
  - **T08 (the sealed simulation, made exact).**
    - Construction: x and N null draws are iid N(0, 1); z = (x − mean)/std(ddof). 10⁶ replicates per
      (N, ddof, c, sidedness), seed 20261019.
    - RED if the exceedance rate is > 0.05. A7 extends the sealed "z > 2" to the site's own c; the 5% bar is
      unchanged.
    - Witnesses: the simulation must agree within 5 SE with the exact Student-t rate at N = 12, ddof 0,
      c = 2, one-sided. N = 4, ddof 0, c = 2, one-sided must be RED. N = 1000, c = 2, one-sided must be
      GREEN.
    - Limit: the null is Gaussian. A skewed or heavy-tailed null has a different rate, and that rate is not
      shown.
  - **T09 (copy drift, mechanical).**
    - Every definition hit by S09a, across all branch-tip blobs, is hashed after normalisation: docstring
      removed, `ast.dump(include_attributes=False)`, and argument and local names renamed to positional
      placeholders.
    - **Drift** means more than one normalised hash for one name.
    - Each name with drift is disposed by the session:
      - **SHAPE**: the variants differ in a guard, filter, constant or formula;
      - **FP**: they differ cosmetically (print, message, a dead branch), or the same name computes a
        different quantity by design.
    - Where every variant of a name is self-contained (A5) and takes one 1-D array, the variants are also
      run on a common battery:
      - unfolded GUE spacings, N = 2,000;
      - Poisson spacings, n = 10⁴;
      - n = 5 spacings;
      - spacings that contain a 0.

      All seeds are fixed. A relative difference > 1e-9 on any input is RED; otherwise the result is the
      reading.
  - **F09 constants (S09b), by reader.** One reference table (`tierB/constants.json`), with every value
    fetched from its primary source before any hit is scored, and UNVERIFIED until then:
    - Atas et al. 2013 (PRL 110, 084101) for ⟨r̃⟩, surmise and large N;
    - Poisson 2 ln 2 − 1, exact.

    SHAPE if a constant has a wrong digit, is mislabelled (surmise vs large N), or is used as the reference
    for data at a precision where the surmise / large-N difference (≈ 0.003 for GUE) matters.
  - **F13, what counts as SHAPE (by reading, by the session; 10 groups).**
    - `absolute_sigma=True` where sigma is not an independently known measurement error (estimated,
      nominal, or under a misspecified model);
    - fit covariance from replicates that are shared across points, treated as independent;
    - a max(1, χ²/dof) rescale applied to only one of two compared arms, or whose effect differs
      between them.
  - **F16, what counts as SHAPE.** FAIL_OPEN under the `ledger/failopen_on_path.py` rule:
    - the label goes on the **shape**; whether it fired is recorded separately (fired / not shown to fire /
      unknown);
    - COUNTED and BENIGN are FP;
    - also SHAPE: `.get('verdict')` where a missing, None or amended verdict is read as a pass or as
      unamended.
  - **F17, what counts as SHAPE, with a severity.**
    - **LIVE_TREE**: an absolute path to a legacy checkout put on `sys.path` or read as code. The banked
      number's code is then whatever was checked out at run time, not the blob.
    - **SILENT**: can change a result without an error. Examples:
      - an unexpanded `'$HOME/'` literal in Python that reaches a glob, an `exists` check, or a polite skip;
      - a tree walk that descends nested worktrees or `.claude/`;
      - an exit status read through a pipe;
      - a `pgrep -f` self-match.
    - **LOUD**: fails with an error on a clean clone or another machine (an absolute data path, or a
      `'$HOME'` literal, opened directly).
    - FP: `$HOME/` that the shell expands, `expandvars` / `expanduser` applied, a path in a comment,
      docstring or print.
  - **T17-self (ARSv2's own evidence).**
    - Every 0b site test that imported legacy code is re-run in import-only mode, under an import audit
      (`sys.addaudithook` plus a final `sys.modules` scan).
    - RED if any module's file resolves outside the run's scratch archive, the stdlib, or the venv's
      site-packages.
    - A RED voids that site's TEST grade until it is re-run with the path blocked.
    - Witness: a constructed scratch package that, at import, puts a decoy directory with a shadow module on
      `sys.path` must be RED; a plain numpy import must be GREEN.
  - **Session check (DECISIONS grade rule).** Seed 20261019.
    - Per (family, reader label) stratum: k = min(N, max(5, ⌈0.10 N⌉)).
    - Re-read regardless of sampling:
      - every reader SHAPE in F16;
      - every F17 SHAPE tagged LIVE_TREE or SILENT;
      - every F08 SHAPE (its N, ddof, c and sidedness are re-read before T08 runs on them, so T08's input is
        SESSION grade).
    - Agreement is scored on FP / SHAPE (and on F17 severity), with Wilson 95%, per family and pooled.
    - The draw is committed before anything is re-read.
  - **Ledger.** Tier-B SHAPE sites at the pinned blob link to claims through `claim_site` (path:enclosing),
    as tier A does. A linked claim gets a graded flag, and its status becomes flagged (not re-scoped):
    - `tierB_F08` (RED);
    - `tierB_F09` (RED, or BY_READING drift);
    - `tierB_F13`;
    - `tierB_F17_live_tree` or `tierB_F17_silent`.

    F16 stays `F16_fail_open`. LOUD-only F17 does not flag: it cannot move a banked number.
- **A8 — ledger linking of module-level F17 (2026-10-17, Will's decision in DECISIONS.md; applied after the
  A7 results were seen, at Will's direction).**
  - A tier-B F17 SHAPE site whose `enclosing` is `<module>` acts on every import made in its file. So it links
    to every function / unfolding / script dep in that file at the pinned blob.
  - All other sites keep the A7 path:enclosing rule.
  - Before and after counts are both reported in `sweep/tierB/RESULTS.md`.
- **A9 — F22, anchoring / origin (2026-10-18, round 56; committed before the F22 search runs and before any
  F22 site is read or tested).**
  - **Why.** In specarith cs4, candidate (B) (the third cumulant of zero counts in integer-length windows whose
    grid starts at the data's own origin) failed. The grid was phase-locked to the near-lattice of the unfolded
    zeros, while the CUE calibrator rotated every sample at random and so averaged over that phase and could not
    see it. Across 12 files the count variance tracked cos 2πφ of the grid phase with r = −0.99. Will's round 56
    (DECISIONS.md) asks for the sibling sweep over the legacy tree. The specarith items themselves (Stage 1/2
    block pair sums) are handled by the specarith session; F22 hits under `specarith/` are inventoried here and
    labelled OUT_OF_SCOPE, not disposed.
  - **Family.** F22, tier A. No classified legacy commit carries the shape, so its `MAP` entry is empty and
    `family_map.tsv` is unchanged. The nearest record is F04's `absolute_vs_relative_time_origin`
    (f7e58d6c18: window edges from 0 on times offset by a transient), which is the same object seen from the
    other side (a grid not aligned with the data). Its file is a recall witness below.
  - **Shape.** A statistic of event counts or positions on a grid (bins, windows, blocks) whose origin is set by
    the data or by an arbitrary fixed coordinate, and is not averaged over:
    - `floor((x − x0)/L)`, `(x − x[0]) // L`, `np.floor(x / L)`, `((x − x0)/L).astype(int)` binning of event times
      or levels;
    - `np.histogram` / `np.bincount` with edges from the data minimum or first event, or from 0 to the span;
    - window or segment loops starting at the first event or index 0 with a fixed stride: counting windows,
      Σ² / number variance, Fano factor, count statistics, block sums, rate in window.
    A grid whose origin is drawn at random per window, or averaged over the phase, is FP for the shape. A
    histogram of spacings or of a non-positional value is FP.
  - **Universe.** As step 2c, but over the **frozen** tips in `sites.meta.json` (the 0b universe), not the
    current refs. Search: `sweep/anchoring/f22_search.py` → `sweep/anchoring/sites_F22.tsv`.
  - **Signatures** (recall-oriented, in the script): S22a `floor(` with a division; S22b `(a − b) //`;
    S22c an int cast of `(a − b)/…`; S22d `np.bincount(`; S22e `np.histogram(` of a position-named array;
    S22f `np.arange` / `np.linspace` from a data start (`[0]`, `.min()`, `t0`, `x0`, `start` …); S22g the same
    from 0 to a data span; S22h `def` names of windowed count statistics (number_variance, sigma2, fano,
    count_var, counts_in, block_sum, pair_sum …); S22i block reshape-and-reduce; S22j fixed-stride window loops;
    S22k `searchsorted(… + L)` window counts.
    **A9.1** (after the first search, before any disposition): S22a–k missed recall witness (a); its windows are
    `t_w0 = w * win_dur` plus a boolean mask. Added, none removed: S22l a window start that is an index times a
    width; S22m a boolean window mask `(x >= lo) & (x < hi)`.
  - **Recall witness** (the search refuses if any path is missed):
    - (a) the `.py` file fixed by f7e58d6c18;
    - (b) every ledger traced `function` dep whose function name is a windowed-count estimator (sigma2,
      number_variance, fano, variance_in, longrange_stats), taken from `ledger/ledger.db` as it stood before F22.
    (b) partly overlaps S22h's def names. The output records which signature caught each witness path; the
    informative ones are those S22h cannot match (`longrange_stats`, `variance_in_arcs`).
  - **Disposition.** The sealed rule (FP / SHAPE; RED / WITHIN_SE / VOID / UNTESTABLE_INLINE; FIXED_SITE /
    KNOWN_UNFIXED / MISSED), by the session at the blob. SHAPE also records the anchor: `first` (first event or
    data min), `zero` (a fixed coordinate such as 0), or `index` (window k starts at event k·m).
  - **Red-path test T22 (origin shift; sealed numbers).** Code in `sweep/anchoring/t22.py`.
    - Offsets u ∈ {0, 1/8, …, 7/8}, in units of the input's mean spacing (= 1 for every input below; a site
      whose grid cell is a declared bin width b is shifted by u·b instead).
    - Two origin transforms; both run, and the site's deviation is the larger:
      - T-abs: translation x → x + u (moves the data against a grid fixed in absolute coordinates);
      - T-first: a sentinel event prepended at round(x₁) − 1 − u (moves a grid anchored on the first event or the
        data minimum against the data, at a phase that is the same for every replicate).
      An `index` anchor (block k holds events k·m … (k + 1)·m − 1) is moved by neither. For it the offsets are
      j = 0 … 7 events, applied by dropping the first j events (T-index), in place of the two transforms.
    - Inputs, unit mean spacing, 20 seeds each:
      - **G (realistic):** GUE N = 2,000 (`common.gue_eigs`), semicircle-unfolded, central 80% (1,600 levels): a
        rigid spectrum, the class of the zeros;
      - **P (stationary control):** Poisson, n = 10,000;
      - **J (jittered lattice):** x_k = k + 0.3·N(0, 1), n = 10,000. Reported for every site; it decides only the
        witness.
    - Score per input and transform: stat_s(u) for each seed s. SE = sd over seeds of stat_s(0) (ddof 1), the
      statistic's replicate SE at this n. D = median over seeds of max_u |stat_s(u) − stat_s(0)| / SE. A site
      with several numeric outputs is scored on each leaf (as the F04 adapter does) and D is the max over leaves;
      a leaf with SE = 0 and no deviation is skipped; SE = 0 with a deviation reads D = ∞.
    - **Site outcome:**
      - **RED** if D_G > 1 and D_P ≤ 1;
      - **WITHIN_SE** if D_G ≤ 1 and D_P ≤ 1;
      - **VOID** if D_P > 1: on the stationary control the shift alone moves the statistic beyond its SE (the
        windows are resampled), so the test cannot attribute a movement to the anchor at the site's parameters.
    - **Witness pair** (references written in the test, not legacy code), at L = 3 and L = 10:
      - defective: count variance in integer windows anchored at 0 (and, separately, at the first event) must
        be RED on J (D_J > 1) and must stay within SE on P (D_P ≤ 1);
      - correct: the same count variance averaged over 64 grid phases (offsets jL/64) must stay within SE on J.
      A test whose witness pair does not split is void.
    - **Pilot disclosure.** The witness pair and the T-first sentinel were piloted on the reference functions
      only, before this text was written (no site was run): at L = 3 / 10 the anchored references read D_J =
      39.9 / 25.6 (zero) and 57.7 / 21.8 (first event), D_P = 0.93 / 0.64 and 0.80 / 0.79, D_G = 2.2 / 1.3 and
      1.8 / 1.5; the 64-phase average read D_J = 0.14 / 0.73. A first sentinel at x₁ − 1 − u (a random phase per
      seed) was replaced by round(x₁) − 1 − u after the pilot showed it diluted the first-event witness to 2.3.
    - **Limit.** D_P near 1 at small L is resampling, not anchoring: a grid shifted by a fraction of a window is a
      partly new sample. The VOID rule keeps that from reading RED; it does not make the test sensitive there.
  - **A9.2 (2026-10-18, after the dispositions, before any site test ran).**
    - **Input size.** P and J are n = 1,600 (was 10,000), the size of G. `universality.number_variance` counts
      each window with a boolean mask over all events (O(windows × n)); at n = 10,000 its 960 calls per site would
      take hours. The witness pair runs at n = 1,600 inside `t22.py` before any site and voids the run if it does
      not split.
    - **Site parameters.** Window lengths L ∈ {3, 10} (the witness lengths) where a site takes L; a site's own
      defaults otherwise. Declared per site in `t22.py` SPEC, with every unscored output leaf and its reason
      (input descriptors that follow the record span; declared height coordinates).
    - **A5 sites that call the Riemann–von Mangoldt counting function** (`arsrh` phase6 `measure`, phase7
      `sampled_var`, scout8/9 `varS`) get `exact_N` injected as the identity: the inputs are already unfolded,
      so the site computes exactly its estimator on u = x − x₀.
    - **Branch variants.** A SHAPE row on a blob that is not at the pin inherits the pin result only if its
      enclosing function's AST equals the pin's; otherwise it is UNTESTABLE (branch variant, T22 runs at the pin).
    - **Import audit** (T17-self rule): a module resolving outside the archive, the stdlib or the venv makes the
      entry UNTESTABLE.
  - **A9.3 (2026-10-18), after seeing the A9 witness VOID** (`sweep/anchoring/t22/sealed_fail/_witness.A9.json`;
    no site test had run).
    - **What was seen** (n = 1,600). At L = 3 the stationary control read D_P = 1.51 (zero anchor) and 1.31
      (first-event anchor), above 1, so the witness pair did not split. At L = 10 every witness clause held:
      D_J = 9.97 / 9.71, D_P = 0.67 / 0.74, the 64-phase average D_J = 0.42; D_G = 1.34 / 1.46. The pilot at
      n = 10,000 had read D_P = 0.93 / 0.80 at L = 3.
    - **Attribution.** This is the resampling floor A9's Limit bullet describes: an offset of up to 7/8 of a
      spacing in a window of 3 replaces about a third of each window's content, so for a stationary process
      max_u |stat(u) − stat(0)| is about one SE by construction. A "within SE" threshold cannot be met by a
      correct estimator there, at any n.
    - **Successor.** (i) L = 10 for the witness and for every site that takes L. (ii) The rule is applied per
      numeric leaf (D of a leaf = its max over the transforms): a leaf whose D_P > 1 is VOID; the site is RED if
      some non-void leaf has D_G > 1, WITHIN_SE if every non-void leaf has D_G ≤ 1, VOID if no leaf is non-void.
      A site's fixed short-window outputs (T or L of 1–3 spacings) are therefore VOID leaves, not silent passes.
    - **Consequence, stated.** T22 cannot test anchoring at windows of ≲ 3 mean spacings, which is the specarith
      (B) case (L = 3). There, phase dependence has to be shown against a floor calibrated on the control, or by
      averaging over offsets, not by a per-realization "within SE" rule. The L = 10 witness rows were seen before
      this amendment was written.
  - **Ledger.** F22 SHAPE sites at the pinned blob link to claims through `claim_site` (path:enclosing), as tier A
    does. A RED site raises the flag `F22_anchoring` (TEST grade) on every claim it links to, and the claim's
    status becomes flagged. WITHIN_SE, VOID and UNTESTABLE_INLINE SHAPE sites are linked but raise no flag.
  - **A9.4 (2026-10-18, Will's round 57, DECISIONS.md).** Committed before the re-grade: after the frozen-import
    probe (imports only, no statistic computed) and before any null pool, witness or site statistic was computed
    under it.
    - **Post hoc, recorded.** A9.3's move to L = 10 (the witness pair, and every site that takes L) was post hoc. It
      was made after seeing the L = 3 witness VOID, and chosen on synthetic controls only: the jittered lattice,
      Poisson and GUE inputs of the witness pair. No legacy site and no real data had been looked at. The A9.3
      grades were therefore read at a window length chosen after one look at the controls. G1b's requirement
      stays: a windowed output with L ≤ 3 must average over the phase (ENGINE_V2_SPEC §10).
    - **Frozen imports.** `t22.py` installs a meta-path finder (`FrozenFinder`) in every worker. A `sys.path`
      entry inside the live tree, the archive or the frozen worktree is read *as the pin's tree* at the same
      relative directory, so a file the pin does not have there does not exist. A module found there is executed
      from its pin blob (`git cat-file`), with `__file__` at the archive copy. Other entries are searched as usual.
      The frozen audit fails closed (the entry is UNTESTABLE) unless every loaded module with a file is either
      in the stdlib, the venv or `sweep/`, or was served by the finder: its file must be the archive copy of the
      served path, and the file's git blob sha must equal the pin's.
      - Red path, run once: one appended line in the archive copy of `bridge/observer_b.py` is reported as a sha
        mismatch.
      - Probe (`t22/_frozen_probe.json`): `rigidgate.gate_probe`, `lcap.policy_rederive`,
        `lcap.policy_rederive60` and `holonomy.transitions` import cleanly at the pin (10, 12, 12 and 2 modules
        from the pin).
      - `rf_lenses.threadA_wiener_khinchin` does not. The pinned `signal_gen.py` imports `scanner`, which exists
        only in `$HOME/fmexplorer/riemann_explorer` (not in the commit, not a git repo), so no frozen version
        exists. Its `rate_variability` def is numpy-only, so it is extracted verbatim from the pinned blob (A5,
        declared in SPEC before its rerun, as for `_density_cv`).
    - **Recalibrated RED rule.** Per site, leaf and realization:
      - m = max over the origin transforms and over the offsets u ∈ {1/8, …, 7/8} (index j = 1 … 7 for T-index)
        of |stat(u) − stat(0)|. A finite → non-finite flip counts as ∞; a realization whose stat(0) is not
        finite is excluded.
      - Site statistic: T = the median of m over the 20 G seeds (the realistic input, unchanged: GUE N = 2,000,
        semicircle-unfolded, central 1,600).
      - Nulls, translation-invariant, n = 1,600 at unit density, R = 400 realizations each:
        - (i) Poisson;
        - (ii) CUE(1,600) eigenphases (`engine/refs.cue`, Haar via QR with the phase fix), rotated by a uniform
          random angle per realization and unfolded as x = 1,600 · phase / 2π.
        Each null is run through the site's own call, with the site's own window lengths (L = 10 or the site's
        defaults, as SPEC declares) and exempt leaves.
      - Threshold: θ = max(q99_Poisson, q99_CUE), the larger of the two nulls' 99th percentiles of the same m
        (linear interpolation between order statistics; an ∞ order statistic at that point makes θ = ∞).
      - Uncertainty: the 95% interval of θ from 1,000 bootstrap resamples of each null's realizations. A leaf
        whose T falls inside that interval is annotated MARGIN; its grade still follows the point rule.
      - **Leaf RED iff T > θ** (a tie is not RED).
      - A leaf is live if stat(0) is finite in at least 10 of the 20 G seeds and in at least half of each null's
        realizations (per transform), and θ is finite. Otherwise it is a VOID leaf: it cannot fire.
      - **Site:** RED if any live leaf is RED; WITHIN_NULL if it has live leaves and none is RED; VOID if no leaf
        is live; UNTESTABLE on a failed frozen audit; ERROR on an exception.
      - Comparing the median of 20 realistic replicates with a per-realization 99th percentile keeps the rule
        conservative across many leaves. If the realistic input behaved like a null, a leaf could read RED only
        if at least 10 of its 20 m values exceeded the null's 99th percentile.
    - **Units: two arms, sealed order.** Arm A reads m in the statistic's own units (the literal reading of
      round 57). Arm N reads m / SE, with SE = the sd of stat(0) over that input's own realizations (20 G seeds;
      R per null): A9.3's per-replicate D, with its fixed threshold of 1 replaced by the null 99th percentile.
      - Arm A grades if its witness splits. Otherwise arm N grades if its witness splits. Otherwise the re-grade is
        VOID: the A9.3 grades stand as filed and the ledger is not changed. Both arms are reported for every site
        either way.
      - **Expectation, stated before running** (a hand estimate, not a measurement). For count statistics, arm A's
        θ is set by Poisson, whose count variance (≈ L) is about 15 times CUE's at L = 10. For the witness, the
        jittered lattice's anchored count variance at L = 10 moves by about 0.3 (about 0.5 with a lattice point on
        each window edge, about 0.18 half a spacing off). Poisson resampling over about 160 windows moves it by
        about 0.7 per offset, so its q99 of m is about 2. So arm A's witness is not expected to split. Arm N puts
        each input in its own SE units, which makes the floor commensurable across inputs: this is A9.3's stated
        consequence, a floor calibrated on the controls.
    - **Witness (per arm), at L = 10.** The realistic input is J (the jittered lattice), against the same two null
      pools. Both anchored references (zero, first event) must read RED, and the 64-phase average must read
      WITHIN_NULL. The A9.3 witness is rerun unchanged and must still split (it gates the run as before).
    - **Re-grade.** Every T22 entry is rerun, the 33 testable entries (36 pin rows) and the five former
      import-audit failures, in one worker per entry. [Count corrected after the run, by counting `t22/`: 34
      testable entries plus 5, so 39 in all. The rule is unchanged.] Each JSON records `A9_3` (the A9.3 rule recomputed from the
      same evaluations, which must reproduce the committed A9.3 numbers; this is checked and reported), `A9_4`
      (both arms), the grading arm and the frozen audit. `RESULTS.md` lists old → new per site.
    - **Ledger.**
      - A RED under the grading arm raises `F22_anchoring` (TEST) on the linked claims, as before.
      - WITHIN_NULL is TEST grade and raises no flag.
      - `F22_suspected` lifts only by the clearing rule in `ledger/f22_suspected.py`: all three rigidgate/lcap
        SHAPE sites WITHIN_NULL under A9.4, with a clean frozen audit.

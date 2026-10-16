# CC Brief — ARS engine repair: from the spacing histogram to the spectrum (final)

Filed verbatim as received 2026-10-16. The amendments agreed in discussion the same day follow in
§Amendments at the end; where an amendment and the body disagree, the amendment governs.

---

**Status.** Final, superseding v0 and v1. Changes from v1:
- All compute is on this machine and char.
- Protocol lessons from the route (a) read are now standing rules: an attested timestamp before any decode; pinned environments with a double read; valid model families; selection rules committed before computing.

**Purpose.** Understanding, not publication: rebuild the cross-substrate instrument so it measures what the project is about, then re-read the old data through it.

**Standing rules:**
- seal before reading;
- red paths, and witnesses that must fail;
- FAIL-as-sealed, with attribution;
- primary sources or UNVERIFIED;
- check which slot owns each fact;
- nothing pushed or published without Will;
- any rule that selects, weights or thresholds is committed before computing the quantity it acts on;
- any model family used for sensitivity, attribution or templates must be a valid point process (ρₙ ≥ 0 and p(s) ≥ 0 on the grid used) before its numbers are used;
- every sealed read of data not yet seen:
  - the seal's OpenTimestamps receipt is Bitcoin-attested and verified **before** any decode;
  - the environment (interpreter and library versions) is pinned in the seal;
  - the read runs twice in separate processes and must be bit-identical, or it is void.

**Compute.** Everything runs on this machine (the 4090 workstation: GPU and CPU) and on char (CPU). No other hosts.
- **Workstation GPU:** structure factors on long sequences (FFT/NUFFT), and generation of CUE/GUE replicates.
- **Char:** gate replicates, nuisance-calibrator batteries and the Task 3 re-reads.
- **Guards** (heavy numerics have frozen the local machine before):
  - cap memory per worker, and size the worker count to the RAM that is actually free;
  - checkpoint every job, so resume is byte-identical;
  - write results per chunk, not at the end;
  - nothing may assume the machine stays up overnight.
- This arc does not wait on any other.

**Legacy tree:** frozen. Where engine v2 lives is Will's call; the proposal is the first module of the greenfield shared core.

## Inputs (read first)
- `ARS_INDEPENDENT_REVIEW_2026-10-14.md` (the outside review plus Part B supervisor annotations).
- `CC_RECS_REVIEW_RESPONSE.md`, and your `REVIEW_RESPONSE_2026-10.md` (e77e2b06).
- History, from the public repo:
  - `15d2b7c` (2026-05-07) diagnosed band invariance. `passage = t·f − 1` is a linear rescaling of t, so pooled band spacings cannot discriminate. Its commit message names the fix: "a metric … sensitive to which integers events align with".
  - The fix went only into p-adic v4 (`be68540`: Ramanujan–Fourier in 1-unit bins).
  - The same day, `joint_q_profile` (`98d0b36`) reused the passage → NNS pooling. Neither line has changed on any branch since.
  - `scanner.py` (the GPU PLL) never entered public history.

## What was wrong, in one paragraph
- **The classifier.** Its q-axis collapsed to one point: the globally normalised spacing histogram. It never read the frequency-resolved structure the name promises.
- **The p-adic engine.** Correct on integer-indexed data; tied to seconds on physical time.
- **The zoo.** Every member is stationary and unit-density. So it tested whether classes can be told apart, never robustness to each substrate's nuisances (rate modulation, refractoriness, stimulus protocol).
- **The intended object.** A PLL bank reads phase, {t·f} mod 1, and its locking strength is the structure factor S(f). Phase 6's S(τ) on the zeta side is already a correct instance of this instrument.

## Task 0 — Archaeology (no compute)
- Search Forgejo dev history before 2026-05-07, and any copy of `scanner.py`, for a band engine whose output is not a linear rescaling of t (for example, phase-based or mod 1).
- Report what it computed, which results used it, and when and why `analytical_passage` replaced it.
- The aim is understanding the lineage, not restoring code.

## Task 0b — Missed-everywhere sweep (before any reruns)
1. List every commit whose message says a defect was found, fixed, repaired or retracted (pathology, bug, erratum, withdrawn).
2. For each:
   - name the defective code pattern;
   - grep the whole tree for other places it occurs;
   - write a small test that reproduces the original symptom, and run it at every site, not only the one that was fixed.
3. For every "fixed" claim in the docs, link the test that would have failed before the fix. If there is no such test, mark the fix UNVERIFIED.
4. Results go into the claim ledger (Task 2).

## Task 1 — Engine v2 spec (seal before any real data is read)

### Observables
1. **Structure factor.**
   - Definition: S(f) = |Σ_k w_k e^{2πi f t_k}|² / Σ_k w_k², with a sealed taper w (multitaper allowed and preferred). Subtract the taper's DC leakage.
   - **Unfolded mode (the default).** t is locally unfolded, and f is in units of mean density, so the result is unit-free.
   - **Physical mode.** Units are declared, and known protocol frequencies are listed and calibrated out. For rate-modulated data, subtract the transform of the expected rate (Jarvis & Mitra 2001, *Neural Computation* 13; fetch the primary source).
2. **The arithmetic axis.** Sample S at the Farey / Stern–Brocot rationals f = (a/q)·f_base, on top of a dense grid.
   - Bands are samples of one spectrum; never count them as independent.
   - **Resolution limit (seal it).**
     - With span T (mean-spacing units, unfolded mode) and taper bandwidth W, frequencies closer than about W/T are not resolved.
     - Neighbours of a/q in the Farey sequence of order Q are about 1/(q·Q) apart, so the closest pairs are about 1/Q² apart.
     - Seal Q_max ≲ √(T/c_W), with c_W from the taper. Leakage is worst between pairs of high-q neighbours.
     - Report any per-fraction exception (a low-q fraction can stay resolved beyond Q_max) only under a sealed rule.
   - **Contrast statistic (the arithmetic readout).** Compare S at a/q with S at matched irrational controls nearby: frequencies whose distance to their nearest Farey neighbours (order Q_max) matches the gap around a/q. Without this, "a peak at a rational" can't be told apart from "a broad bump that happens to cover rationals".
3. **Per-band phase distribution.**
   - φ_k = {t_k·f} mod 1, and its circular moments m_n = Σ_k w_k e^{2πi n φ_k} / Σ_k w_k.
   - Consistency identity: |m_n|²·(Σw)²/Σw² = S(nf), with the **same weight vector** in both. This is a code check, not new evidence.
4. **The form factor is S under RMT conventions, not a second observable.**
   - For a stationary process at unit density, S(f) = 1 − Ŷ₂(f), where Y₂ is the two-level cluster function. That is K(τ) with τ = f.
   - The flat-weight estimator (1/N)|Σ_n e^{2πiτx_n}|² is the S estimator.
   - Report K(τ) only as S plotted with RMT smoothing/ensemble conventions (declare them). **Never count S and K as two lines of evidence.**
5. **Short-range witness.** NNS / ⟨r̃⟩ is kept as a witness only, never as the classifier.

### Unfolding
- Local, with the estimator declared. **The bandwidth is in event-count units** (for example, k nearest neighbours), so unit invariance holds for the right reason.
- Trial-structured data use the external-rate (PSTH) unfold.
- Spacings carry their `Unfolding` tag (`spacings.py`).

### Verdicts
- Distances to class templates through `DetectorSpec`, with declared negative sets and a reject option.
- A perfect clock must not read as GUE.

### Gates (all pass before any real data is read)

**G0 — known answers**
- **CUE(N): primary RMT gate.** Eigenphases are exactly stationary on the circle, so no unfolding is needed, and the frequencies are integers. Exact finite-N result: ⟨|Tr Uⁿ|²⟩ = min(n, N), so K(n/N) = min(n, N)/N. Add COE(N) using its exact finite-N form factor (fetch the source).
- **GUE: the unfolding gate.** Use semicircle-unfolded finite-N GUE, bulk only. Expected: K(τ) = τ for τ < 1, then 1, with the edge excluded under a sealed rule. If CUE passes and GUE fails, the unfolding is at fault, not the engine.
- **GOE:** K(τ) = 2τ − τ·ln(1 + 2τ) for τ ≤ 1, and 2 − τ·ln((2τ + 1)/(2τ − 1)) for τ > 1.
- **Poisson.**
  - The per-frequency periodogram is exponential with mean 1. It never equals 1 at any single frequency.
  - Gate on the distribution: a KS test of S(f)/1 against Exp(1) over the declared band, or band-averaged / multitaper estimates within their sealed χ² spread.
  - Exclude f below a few/T (DC leakage).
- **Picket fence:** Bragg comb at the integers, nothing in between.
- **Jittered clock** t_k = k + ε_k, with ε ~ N(0, σ²): diffuse background 1 − e^{−(2πσf)²}, plus Bragg peaks weighted by e^{−(2πσf)²}.
- **Fibonacci cut-and-project chain:** pure-point peaks on its Fourier module, with amplitudes given by the window transform.
- **Circle map locked at rotation number p/q.**
  - Events are the integer crossings of θ, indexed by drive period.
  - Physical mode, with f in drive-frequency units: lines at multiples of 1/q.
  - Unfolded mode, where the density is p/q: lines at multiples of 1/p.
  - Tag the gate with its mode.

**G1 — unit invariance.** The same events in seconds and in milliseconds give identical unfolded-mode output, and physical-mode output transforms exactly. With bandwidths in event-count units, this passes for the right reason.

**G2 — nuisance known-negatives.** None may read as locking or as a spurious class, and each feature must be attributed.
- Rate-modulated Poisson with OSI-like tuning. Ties to the expected-rate subtraction above.
- Gamma renewal with a refractory period.
- Schedule-locked trains with the real pvc-11 and Allen protocol timings.
- A Hawkes (bursty) process.

**G3 — defect regression.** Show that engine v1 gives a flat q-profile and confuses a clock with GUE, and that v2 separates them.

**G4 — sensitivity.** Plant locking at known strengths and produce the detection curve, using the contrast statistic.

## Task 2 — Claim ledger and dependency trace
This is the first job of the planned SQLite inventory DB.

**Rows:** one per claim currently standing in the README, EPISTEMIC_STATE.md and RESULTS.md. That includes at least:
- H1 and DSI ↔ `ks_gue`;
- F1/F0 ↔ `rep_med`;
- H2;
- the Brody-q clustering result;
- the cross-substrate fingerprints;
- the LLM residual-stream "Wigner GUE" result;
- AM ≡ Fibonacci;
- p = 7 (already withdrawn).

**Columns:** claim → producing script → functions called → data → engine version → unfolding → the statistic the verdict actually rests on.

**Flags:** any dependence on `joint_q_profile`; on `padic_amplitude_v4` or `ramanujan_fourier` applied to physical time; or on global-mean normalisation of nonstationary data.

**Scope rule.** A claim whose verdict rests only on spacing statistics is re-scoped to "local spacings are [class]-like" and loses classifier-verdict status. It does not just get a flag. Apply this to the residual-stream claim once the trace confirms which statistic it rests on.

## Task 3 — Re-reads (targeted)
- Only live, flagged claims.
- For each, seal a short reading rule before running it.
   - These data have been seen before, so an external timestamp adds little here; the internal seal is enough.
   - Any read of new, unseen data follows the full standing rule: attested stamp, pinned environment, double read.
- Run v1 and v2 side by side, and attribute every change to one of: engine, unfolding, or data.
- H1 first: it is decisive, and runs with the PSTH unfold.
- Report what each spectrum shows mechanistically, not just a verdict:
  - bursts: broad low-f excess;
  - oscillation: a peak;
  - protocol: named lines;
  - locking: contrast peaks at rationals.

## Task 4 — Exploratory: the spectra gallery (no verdicts)
- Plot S(f), with its K(τ) view, for every substrate with banked data, on shared axes in unfolded mode, in the style of Phase 6's plots.
- This is the "what did we miss" view.
- End with an Open leads section. That section includes the deferred comparison across hybrid-model layer types, which waits until the instrument passes its gates.

## Outputs
- `ENGINE_V2_SPEC.md` (sealed).
- Gate results with plots.
- The sweep table from Task 0b.
- `CLAIM_LEDGER`: a DB table plus a markdown export.
- `REREAD_FINDINGS.md`.
- The spectra gallery.
- Open leads.

---

## Amendments (2026-10-16, agreed in discussion; these govern over the body)

Received from Will verbatim after CC's first-pass check of the brief (history checked against git and the
legacy code; maths checked):

> **My history was wrong in one place.** A real phase-locking bank, `pll_bank.py`, is in public history. It
> was bypassed on purpose, because it pushed results about 0.13 KS toward GOE. The shortcut formula made
> sense in its original setting, where zeta zeros were treated as chirp frequencies and each band had its
> own selection window. When the toolkit moved to event times, the formula came along and the window was
> dropped, which is where band discrimination was lost. G3 now says the old engine's bands are "flat up to
> truncation", not "exactly flat".
>
> **The local unfold acts as a high-pass filter.** This is the most important catch. Smoothing over k events
> removes everything below a frequency f_min(k) of about 1/k. That band is exactly where GUE's small-τ ramp
> and burst structure live. The brief now seals f_min per substrate, tests the GUE gate's slope only above
> it, and reads nothing below it. It also states plainly that in a single spike train, rate changes and
> clustering on the same timescale can't be told apart; only trial structure separates them.
>
> **No S(f) on real data before the reading rule is committed.** The spike data have been seen before, but
> never as a spectrum. Looking at the spectra first would mean every rule was written after the look.
>
> **Tighter gates:**
> - The CUE gate runs without a taper; otherwise it would be testing the taper.
> - The Poisson reference is Gamma(K, 1/K), tested on thinned, independent frequencies.
> - The circle map uses interpolated crossing times, because integer event times make the spectrum repeat.
> - The base frequency in physical mode must be a declared physical quantity, never a default of 1.0 in
>   whatever unit the file happens to use. That default was the p=7 bug.
> - Control frequencies for the arithmetic contrast must sit at least one resolution width from every Farey
>   point, and harmonics are judged together. As a consequence, mostly low-q rationals are testable.
>
> **H1 is re-scoped now** to "orientation selectivity ↔ local spacing shape", ahead of any rerun.

Further points from the same discussion, carried as amendments:

- **A1 — Inputs.** All three are filed verbatim under `inputs/`, pinned by sha256 in `inputs/MANIFEST.md`.
  (`ARS_INDEPENDENT_REVIEW_2026-10-14.md` arrived 2026-10-16, after the founding commit.) The review's three
  test scripts are not on this machine; numbers attributed to them are UNVERIFIED until re-derived.
- **A2 — History.** There is no development history before ~2026-05-05 (Will). The legacy git history starts
  2026-05-07. Task 0's sources are therefore: the legacy history itself, the pre-scrub bundle
  (`criticality_tool/internaldocs/ARS-prescrub-20260603-010118.bundle`), `pll_bank.py`, `RESULTS.md`
  §6.3–6.5, and the two `scanner.py` copies (`riemann_explorer/`, `fm_explorer/`; a waveform PLV scanner,
  not a point-process engine). §6.4 writes the passage map as `t_n / f_pll − 1`; the code multiplies — Task 0
  settles which.
- **A3 — Ordering.** Tasks 0, 0b and 2 (no compute) → `ENGINE_V2_SPEC.md` draft → G0–G4 on synthetic data
  → seal → Task 3 reading rules → Task 3 → Task 4. **Task 4 comes after Task 3's rules for that substrate are
  committed.**
- **A4 — Task 0b scope.** A keyword grep finds ~650 defect-like commit messages across all legacy branches
  (180 on `derivflow-modes`). Commits are clustered into defect patterns first; the clustering and grep
  patterns are committed before any site is tested (they select what gets tested). One red-path test per
  pattern, run at every site; existing legacy guard modules are reused as the test where they cover the
  pattern.
- **A5 — G2 data access.** The schedule-locked known-negative needs the real pvc-11/Allen stimulus timings.
  The seal names those stimulus tables (timings only, no spikes) as allowed pre-gate reads.
- **A6 — Where things live (Will's call, 2026-10-16).** Engine v2 and the claim ledger live in this repo,
  `ARSv2` (greenfield). The legacy repo is read through a clean, read-only worktree pinned to legacy `main`
  (see `LEGACY.md`; pinned to `origin/main` `fe91766`, not the stale local `main` `79a79208`). A Forgejo remote is Will's to create and push.
- **A7 — Compute guards.** Memory cap per worker (`systemd-run --user -p MemoryMax=` or RLIMIT_AS), worker
  count set from `MemAvailable`, chunked checkpoints with byte-identical resume. Char (4-core i5) gets the
  long, light gate batteries; heavy work stays on the workstation.

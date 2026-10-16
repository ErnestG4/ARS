# Independent review of the ARS repository (2026-10-14)

**Reviewer.** An AI agent with no memory of the project's history, given a neutral brief: review the public repo `ErnestG4/ARS` critically, as an independent research project. It worked read-only on a fresh clone and ran small checks outside the clone.

**Commits reviewed.**
- `main` at `fe91766` (2026-10-12).
- `specarith` at `0f0c5f7` (2026-10-13).
- `llm-spectra`, `derivflow-modes`/`worktree-ring-stage0` and `demod-ret1`: commit logs only.

**Not reviewed:** derivflow, most of cross_substrate, ph1, and most of RESULTS.md (10.8k lines).

**Supervisor annotations.** Part B records which claims were spot-checked against the code, and where the reviewer is wrong or overstated. Part A is the reviewer's report, lightly edited for format only.

**Scripts.** The reviewer's three test scripts are in `scripts/`. Each takes the repo root as `argv[1]`.
- `bandcheck.py`: the Farey-band invariance check.
- `p7units.py`: which time units the p=7 statistic reads, and how it aliases.
- `p7null.py`: the null calibration of the p=7 statistic.

---

## Part A — Reviewer's report

### Summary
- The `specarith/` zeta-zero work is a careful, well-designed confirmatory chain with modest novelty.
- The ARS classifier and its neural findings have basic problems:
   - the central "instrument" does almost nothing;
   - the p=7 finding has a units/aliasing confound.
- On a fresh clone, the verification board passes 47 of 61 checks.

### 1. What the project claims

There are three largely separate programmes, and the release metadata advertises all three.

**A. The ARS toolkit** (README, CITATION.cff)
- A "calibrated multi-scale random-matrix-theory readout": a Farey-rational phase-locked-loop bank whose spacing statistics are compared with Poisson/GOE/GUE.
- A Ramanujan–Fourier "p-adic" engine gives per-prime structure.
- It claims validation against the zeta zeros and the Katz–Sarnak symmetry types. The README itself says this only reproduces known results.

**B. Neural findings on V1 spike trains** (README "Cortical-V1", EPISTEMIC_STATE.md), listed as "load-bearing":
- **H1:** orientation selectivity (OSI) correlates with `ks_gue_med`: partial ρ = +0.72 in pvc-11, +0.36 in Allen.
- **F1/F0 ↔ `rep_med`:** a sign flip between the two datasets.
- **H2:** population-event structure.
- **DSI ↔ `ks_gue_med`.**
- **p=7:** a "cross-substrate temporal-scope asymmetry".
- An exploratory cross-substrate programme. It includes the claim that the almost-Mathieu operator and the Fibonacci Hamiltonian are "the same operator family up to an approximability-dependent reparametrisation".

**C. `specarith/`** (the main subject of the Zenodo text)
- **Phase 6:** a sealed prime-spectroscopy instrument that checks the explicit formula and the Selberg trace formula numerically. Each published xp-type model fails to produce prime lines.
- **Phase 2:** the O(N⁻²)-truncated finite-size law under-describes the zeros' spacing law at 0.5–1% precision.
- **PH2R2:** the amplitude of the Conrey–Snaith lower-order pair-correlation term is μ̂ = 1.003 ± 0.006.
- **PH2S Stage 1:** across-block variance of a local pair statistic is suppressed relative to the sine kernel, at 10²–10⁴ levels, on heights not seen before.
- **PH2S Stage 2:** the size of the suppression matches a parameter-free prediction from the CS08 ratios-conjecture n ≤ 4 correlations.
   - Measured/predicted = 1.01 [0.89, 1.14].
   - The prediction was tagged before the test data were downloaded.
- **Two errata claimed in CS08** (`specarith/cs4/CS08_ERRATUM.md`):
   - A*'s local factor;
   - the sign of the prime-sum term in J*({a},{b₁,b₂,b₃}).
- **Novelty claim:** no published work measures how this block variance depends on block length; Coram & Diaconis (2003) is named as the closest precedent.

**D. `llmspec/`:** pre-registered singular-value-spectrum statistics over training (Pythia, OLMo, and five of the author's own 70M runs comparing AdamW and Muon).

### 2. The three weakest claims

**(1) p=7 "enrichment" and its 35 ms / 28.6 Hz beta-band reading** (README:550-561, EPISTEMIC_STATE.md:341)

*Units and aliasing:*
- `extract_events` returns event times in seconds on a 5 ms grid (`phase22a/population_events.py:118-130`).
- `padic_amplitude_v4` → `ramanujan_fourier(normalize=False)` then bins with `floor(t − t_min)`, i.e. 1-second bins (`arithmetic_toolkit.py:203`).
- So q=7 is a 7-second period in 1-s count bins, not 35 ms.
- A 35 ms train still produces p=7, but only by aliasing: 1000/35 = 28 + 4/7 Hz, so the per-second counts repeat every 7 s.
- Confirmed by test: a 35 ms train and a 7 s rate modulation both read p=7 dominant (3.05 and 13.15).
- So the statistic reads the fractional part of event frequencies in Hz, tied to the arbitrary choice of seconds. It cannot separate a beta-band rhythm from stimulus-protocol timing.

*The null is badly calibrated:*
- The surrogate is a uniform Poisson process (`phase31b/pvc11_all_qmax200.py:99`). It does not keep the stimulus schedule.
- The z-scores use only `N_SEEDS = 5` surrogate draws (line 43).
- Under a pure null (40 draws), the p=7 statistic has mean 1.44 and SD 0.93. So the "1.5× threshold" is crossed routinely by noise.
- With a 5-draw SD, z > 2 occurs 12.7% of the time under the null, not about 2.3%.

*Other problems:*
- Units are pre-selected by passing a previous test (`h2_pass`, line 58).
- p=7 was picked post hoc from six primes across many recordings, windows and conditions. A p=2 result was waved off as "recording-specific".
- No pre-registration, no multiplicity correction.

*Needed:* correct time units; a scan over bin width; surrogates that keep stimulus timing (trial-shuffled or PSTH-modulated); ≥1000 draws; correction across primes; pre-registration on held-out sessions.

**(2) H1 (OSI ↔ `ks_gue_med`) as a "validated, load-bearing" finding**

*`ks_gue_med` is a relabelled ISI-shape statistic:*
- `joint_q_profile` computes `t·f − 1`, differences it, then normalises to unit mean (`arithmetic_toolkit.py:769-775`). The band frequency f cancels.
- Every Farey band therefore contains the same globally normalised raw spacings, duplicated across numerators.
- Confirmed by test: across all well-powered bands, `ks_gue_q` equals the direct KS of the raw spacings to four decimals (Poisson 0.2879; jittered clock 0.1161 vs 0.1164).
- `n_events_q` overstates the real sample by about 20× (61,493 vs 3,000).
- The README partly admits this ("band-invariance proposition") but still presents the PLL bank as the instrument.

*H1 is plausibly mechanical:*
- Selective cells have large rate modulation across stimulus conditions. That makes their pooled ISI distribution a mixture, which is further from the Wigner surmise.
- Partialling out *mean* rate does not remove *rate variance*.
- The repo's own trial-PSTH external-rate unfold killed the OSI-graded Σ² clustering (+0.135 → −0.077; `cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:427`).
- The same unfold has not been applied to `ks_gue`. Yet README:657 says the "marginal correlation STANDS".

*The repo's own audit flags the axis:*
- `ESTIMATOR_CLAIM_PROVENANCE.md:21` marks `ks_gue` with "three independent defects". For example, a value trim moves Allen `ks_gue` from 0.854 to 0.416.
- H1 is not on that file's recompute list.

*Reporting error:* RESULTS.md:4932 gives p < 1e-300 and line 4941 gives p < 1e-37, for ρ = 0.72 and n = 210. The correct value is about 1e-34.

*Needed:* recompute `ks_gue` on PSTH-unfolded or per-condition spike trains; control for CV2/Lv and rate variance; treat recordings or animals, not cells, as the unit of replication.

**(3) "The almost-Mathieu operator and the Fibonacci Hamiltonian are the same operator family"** (README:620-633)
- This is inferred because a one-parameter coupling sweep of one operator's low-dimensional fingerprint passes through the other's.
- A one-dimensional curve crossing a point in a few-coordinate summary space is expected behaviour, not evidence of identity.
- The two operators differ qualitatively. The almost-Mathieu operator is analytic, with a localisation transition at λ = 1. The Fibonacci Hamiltonian is Sturmian, with purely singular-continuous spectrum at every coupling.
- The closest prior result goes uncited: Kraus & Zilberberg (2012), "Topological equivalence between the Fibonacci quasicrystal and the Harper model", arXiv:1204.3517.
- *Needed:* a precise definition of "same family"; a test that could fail (e.g., matching held-out gap labels, IDS, transport exponents); engagement with that literature.

*Close runner-up:* Stage 2 described as "evidence for higher-order structure" of the ratios conjecture. See §3 and §4.

### 3. What a domain expert would object to straight away

**Random-matrix theory / signal processing**
- The Farey-PLL bank is cosmetic for the spacing engine. "30/30 q-bands survive" (H2, RESULTS.md:5430) counts 30 copies of one test.
- Spacings are normalised to the global mean, not unfolded against local density.
- Classification uses KS against the 2×2 Wigner surmise and an argmin with no reject option. The repo later admits this: a perfect clock reads GUE (`arithmetic_toolkit.py:105-150`).
- The release abstract still advertises "chirp embedding + GPU-parallel PLL bank". The implementing module `scanner.py` is not in the repo.

**Neuroscience**
- Comparing ISI distributions with GUE/GOE surmises has no generative rationale. Refractory renewal processes produce "repulsion" trivially.
- Neural phases 22–32 have no pre-registration files.
- Many metrics, substrates, primes and windows are tested with essentially no family-wise correction.
- Strong claims rest on two to three animals or recordings.

**Number theory**
- *Phase 6:* the explicit-formula and Selberg checks are code validation, not findings.
   - 6.1 restates the cited papers' own conclusions. BK11 §6: "absence of connection with the primes is shared by all variants of xp".
   - "The one-dimensional xp family is exhausted" generalises from four models.
- *Phase 2:* an O(N⁻²) truncation was not expected to be accurate to 1% at small N_eff, so rejecting it is low-information.
- *Stage 1/2 mechanism is known in kind:* the effect is non-decaying arithmetic long-range correlation.
   - The repo's own L3 says the CS08 connected function is almost periodic with constant RMS out to 4.8·10⁴ spacings.
   - The obvious antecedents are Odlyzko's long-range spacing autocovariances and their explanation by Bohigas–Leboeuf–Sánchez (2001).
   - These are in the internal literature check (`ph2s/lit/PAIRSUM_VARIANCE_LIT.md` §0) but not in the release novelty paragraph, which names only Coram–Diaconis.
- *Stage 2's discrimination is narrow:*
   - Flipping the sign of an entire 4-point prime-sum term moved the prediction by ≤ 1.2e-9 (`CS08_ERRATUM.md` §4.1).
   - Almost all of the b-dependence sits in I₄,long (`GS_ZETA_RESULTS.md` §1).
   - So the test separates CS08 from the sine kernel (0.68 vs 0.96). It has not been shown to separate CS08 from simpler arithmetic models: the diagonal approximation, Bogomolny–Keating, or the few-prime model from Stage 1.
   - The stated limits ("conditional on the ratios conjecture, ±13%, one statistic") are honest. "Evidence for higher-order structure" goes beyond them.
- *CS08 errata:* the J₁₃ sign argument is plausible. It is derived from CS08's own definition, and the printed sign gives a negative 4-point density near coincidence. Not confirmed against the PDF (arXiv:0803.2795; the fetch truncated before §5.6). An expert would want it checked independently and reported to the authors.

### 4. Methodology

**What is good** (mainly in specarith; llmspec and derivflow have seal folders too):
- Hash-pinned seals: data md5/sha checked before decoding, code hashes, read scripts that refuse on mismatch.
- "Red paths" that must fail on deliberately wrong inputs.
- Known-answer gates, e.g. the U(N) assembly reproduces exact CUE results.
- Stage 2 has calibrated false-FAIL (5.5%) and power (0.76–0.88 against a 20% error).
- Stage 1 used seen bins only for exploration; F1 and F2 were held out.

**Gaps:**
- **Self-attested pre-registration.** Seals are git tags with author-controlled timestamps, and history was rewritten once (2026-09-21; `PROVENANCE.md:27`). "Pushed before download" is not externally verifiable. A Zenodo/OSF deposit of each seal before its read would fix this.
- **Pass-by-not-rejecting.** Stage 2 passes when |z| ≤ 2. The precision guard partly mitigates this, but a formal equivalence margin would be cleaner.
- **Many amendment rounds.** Pooling changed from inverse-variance to fixed weights after calibration; seal versions run to 2.1; rule errata appear (e.g. PH2 §6). All are disclosed and pre-data, but the analysis has a lot of forking.
- **The ARS/neural side** has the multiplicity, circularity and null problems in §2. Its default verdict uses only marginal-spacing statistics (`audit/03-claims.md`).
- **Per-claim status drifts across documents:** "validated" in the README, "three defects" in the provenance table.

### 5. Reproducibility

- **Fresh clone:** `verify_all.py` passes 47 of 61 checks, even after installing mpmath. The failures:
   - hard-coded `/home/combust/...` paths (121 .py/.sh files);
   - `scanner.py` is missing, but 6 modules import it, including `signal_gen.py` (the calibrator zoo);
   - sealed freeze commit `9eb285a8d426` "missing" (see Part B: this one is mapped);
   - undeclared llmspec dependencies (`pyarrow`, `huggingface_hub`).
- **specarith is not on the verify board at all**, even though it carries the Zenodo headline.
- **Contradictions in the docs:**
   - REPRODUCE.md:7-8 says "no data downloads are needed for any arithmetic arc", but specarith needs gitignored Odlyzko and Platt/LMFDB files. These are hash-pinned in `specarith/DATA_MANIFEST.md`, which is good, and downloaded by hand.
   - `paths.example.toml:4` says source code "NEVER contains a location". 121 files do.
- **Environment:** `requirements.txt:20` makes `cupy-cuda12x` a hard requirement. Neural data must be obtained separately.
- **Compute:** the Stage 2 prediction needed hundreds of tasks on a many-core server.
- **Mitigating:** cross-machine bit-identical recomputes and 30–60-digit spot checks in `cs4/`.
- **Audit cost:** volume and internal jargon ("twenty-ninth round", "Will's call", "red paths") make an outside audit very costly.

### 6. Novelty

- **ARS engines:** the Farey/Ramanujan–Fourier framework is Planat's (2002–2006), as the README says, and the arithmetic validations only reproduce Odlyzko and Katz–Sarnak. That leaves little novel in the toolkit.
- **PH2R2:** the lower-order term was compared with data by Bogomolny–Keating and Berry–Keating, and was used in BBLM's N_eff work. A sub-percent amplitude fit at fresh heights is a modest quantitative replication, which the repo says.
- **Stage 1/2:** the narrow claim seems defensible: this statistic, its block-length dependence, and a comparison with a theory-fixed CS08 prediction. The internal literature check is unusually thorough. But the phenomenon is known: arithmetic long-range correlations at finite height (Odlyzko 1987; Bohigas–Leboeuf–Sánchez 2001; Berry 1988). The novelty is in the measurement, not a new effect.
- **CS08 errata:** potentially the most concrete new contribution, if confirmed.
- **AM ≡ Fibonacci:** the closest prior work (Kraus–Zilberberg 2012) is not cited.
- **llmspec:** most "replicates" items reproduce known results (induction heads around step 1000, MP departure, bulk randomness). The AdamW-vs-Muon Q/K rank-collapse difference is new but rests on five 70M runs.

### 7. Overall assessment

**Strengths**
- Rare transparency: retractions are kept in place with banners, and the project audits itself.
- In specarith: careful numerical verification, honest scoping of limits, and a genuinely confirmatory chain (explore on seen bins → confirm direction on F1 → test a parameter-free size prediction on F2).

**Most serious problems**
1. The toolkit's main "instrument" is mathematically a no-op wrapped around a KS-to-surmise test, and the release text still sells the PLL bank.
2. The neural headline findings (H1, p=7) have unaddressed mechanical confounds; p=7 also has the units/aliasing issue and a miscalibrated null.
3. Release metadata and README overstate maturity relative to the repo's own internal audits.
4. Reproducibility is broken on a fresh clone, and pre-registration can't be verified externally.

**Priorities if advising**
1. Split specarith Stage 1+2 (plus the CS08 errata) into a short, self-contained preprint with a single-script reproduction from public LMFDB data. Add a term-by-term ablation and comparisons with BLS 2001 and the diagonal/few-prime models. Send the errata to Conrey and Snaith.
2. Rewrite the ARS description to state plainly that the spacing engine is "KS of mean-normalised spacings". Fix `n_events_q`.
3. Rerun H1 on PSTH-unfolded spike trains, and p=7 with correct units, schedule-preserving surrogates, ≥1000 draws and correction across primes — or retire both.
4. Make `verify_all.py` green on a fresh clone: remove hard-coded paths, commit `scanner.py`, make cupy optional, add specarith to the board. Deposit each seal externally before its read.
5. Publish a one-page outsider ledger of at most ten claims with their current status, and archive the process logs.

---

## Part B — Supervisor annotations

### Spot-checked against the code: confirmed
- **The Farey band is a no-op.** `arithmetic_toolkit.py` (in `joint_q_profile`) computes `passage = sort(t·f_pll − 1)`, `sp = diff(passage)`, then appends `sp / sp.mean()`. `diff(t·f)` = f·diff(t), and the mean normalisation cancels f.
   - Every band carries the same spacings, apart from the few early events dropped by `passage > 0`.
   - `n_events_q` sums over numerators, so it multiplies the true count.
- **p-adic binning is in seconds.** `bin_idx = floor(t − t.min())` with `n_bins = ceil(t.max() − t.min()) + 1`. The bin width is one unit of t, which is seconds for the neural event extractor. The aliasing argument follows.
- **p-value.** For ρ = 0.72 and n = 210, t ≈ 15.0 on 208 df, so p ≈ 1e-34 two-sided. Both of RESULTS.md's figures are wrong.

### Where the reviewer is wrong or overstated
- **"Sealed freeze commit `9eb285a8d426` is missing from history": wrong.**
   - `provenance/cited_commits.tsv` line 92 maps `9eb285a` → `8c2d7cebea48…` (2026-08-14, "comb arc: package + KAGs green — code-freeze commit"). It is a pre-2026-09-21 hash, changed when author emails were normalised.
   - The real fault is narrower: `verify_all.py` doesn't look up the map.
- **The p=7 null rate of 12.7% depends on the SD convention.** `p7null.py` uses numpy's default `std` (ddof=0) over 5 draws, which makes small-sample z-scores larger than ddof=1 would. The qualitative point stands either way: 5 draws cannot calibrate a z > 2 threshold. The exact rate depends on the repo script's convention, which was not checked here.
- **"Phase 2 is low-information": partly fair.** Finite-size CUE(N_eff) has been presented in the literature as a good description of the zeros at Odlyzko heights. Locating where the O(N⁻²) law breaks at sub-percent precision is a real result, if a modest one.
- **"Pre-registration can't be verified."** True for git tags. The pinned data files were downloaded after the seals, but that is also self-attested. The fix the reviewer proposes (an external deposit or timestamp before each read) is the right one.

### Added by the supervisor: Stage 2 is likely a test of two-point arithmetic
- The reviewer notes that Stage 2 hasn't been shown to separate CS08 from simpler arithmetic models. The mechanism is probably stronger than that.
- For long blocks, the variance of a block pair sum is dominated by pair–pair terms. Those are products of two-point correlations: the two-point arithmetic part (Bogomolny–Keating level), plus disconnected and sine-kernel pieces.
- That would explain why flipping the sign of a whole irreducible J₁₃ prime-sum term moved the prediction by ~1e-9.
- So the PASS most likely confirms two-point arithmetic at fresh heights, not the ratios conjecture's genuinely 3- or 4-point structure.
- This is inference, not yet measured. A term-by-term ablation of the existing prediction settles it with compute only; no new data is read.
- Until then, the release wording should be "consistent with the CS08 prediction", not "evidence for higher-order structure".

### Not reviewed
derivflow, most of cross_substrate, ph1 (the E₁₁ arc) and the route (a) prediction (not yet tested) are unreviewed, not cleared.

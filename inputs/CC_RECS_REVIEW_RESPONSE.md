# For CC — response to the independent review (2026-10-14)

**Context.** An outside reviewer read the public repo (`main` at `fe91766`, `specarith` at `0f0c5f7`). The full report is in ARS_INDEPENDENT_REVIEW_2026-10-14.md. The items below are the actions it supports, in priority order. Standing rules apply throughout: heavy numerics on spot; nothing pushed or published without Will.

**Do not let these displace the route (a) calibration or the E₁₁ fresh-range run.** Both keep priority on spot.

## 1. Before the F3 decode: timestamp outside git (now)

- Seals are git tags with author-controlled timestamps, and history was rewritten once (2026-09-21). So "tagged before download" can't be checked from outside, and route (a) is the next real confirmation.
- **Steps:**
   1. Stamp the commit hash of the `route-a-prediction` tag and the sha256 of the rule commit `fd143231`'s rule file, using OpenTimestamps (`ots stamp`). This sends only hashes, no content.
   2. Do the same for the route (a) seal file once it is drafted and approved, **before** F3 is decoded.
   3. Commit the `.ots` receipts beside the seal.
   4. If Will prefers, a Zenodo deposit of the seal does the same job. That one is his call, since it publishes content.
- Record in the seal which external timestamp covers it.

## 2. Stage 2 term ablation (compute only, data-free)

**Why.** Flipping the sign of a whole J₁₃ prime-sum term moved the Stage 2 prediction by ≤ 1.2e-9, and the dependence on b sits in I₄,long. The suspicion is that the long-block variance is dominated by products of two-point correlations. If so, the PASS confirms two-point (Bogomolny–Keating-level) arithmetic, not CS08's irreducible 3- and 4-point structure. This decides how the Stage 2 claim is worded.

**Step 0.** Report whether `cs4lib` already keeps a per-term ledger of the ĝ_B(b) prediction, so we know whether this is cheap.

**Models.** State each one as an exact formula before computing:
- **M0:** sine kernel (existing; it must reproduce the existing ≈0.96 value, as a known-answer gate).
- **M1:** two-point arithmetic only. Use the CS08/Bogomolny–Keating R₂ in every pair–pair and two-point term; take connected 3- and 4-point terms from the sine kernel.
- **M2:** full CS08, with the irreducible arithmetic 3-point and 4-point terms set to zero.
- **M3:** full CS08 (existing; must reproduce 0.6830 pooled).
- **Optional:** the diagonal approximation, and Stage 1's few-prime model, if they are cheap in the existing code.

**Output.** The predicted shrink per b for each model, and the pooled value with the Stage 2 fixed weights. Report the differences M1−M3 and M2−M3 in units of Stage 2's CI half-width (≈ 0.125).

**Reading rule** (declare it in the output file before computing):
- If |M1−M3| and |M2−M3| are both < 0.25 half-widths, Stage 2 is worded as "confirms two-point arithmetic correlations at fresh heights; does not discriminate CS08's higher-order terms".
- Otherwise, report which term class carries the separation.

**Constraints.**
- This is descriptive, model against model. **Do not re-read F2 data and do not change the Stage 2 verdict.**
- Run it on spot when cores are free.

## 3. Before any CS08 erratum is sent to the authors

The reviewer couldn't check the J₁₃ sign against the paper (the PDF fetch truncated before §5.6). Before outreach:
- Confirm which version the erratum quotes: arXiv v1, a later arXiv version, or the journal version (Comm. Number Theory Phys., 2008).
- Check each later version for the J₁₃ sign and A*'s local factor. If a later version already fixes either, the erratum must say so.
- Quote the exact printed lines for each version in `CS08_ERRATUM.md` §1.

## 4. Text for the J₁₃ re-release (additive; Will publishes)

Put this in **one new file**, e.g. `REVIEW_RESPONSE_2026-10.md`, with banners pointing to it from the affected sections. Do not rewrite existing text, which keeps the house style of correcting in place under a banner. Whether README/Zenodo text is edited directly is Will's call.

- **Stage 2 novelty paragraph:** add Odlyzko's long-range spacing correlations, Bohigas–Leboeuf–Sánchez (2001), and Berry (1988). Take the exact references from `ph2s/lit/PAIRSUM_VARIANCE_LIT.md` §0 and check them against the primary sources.
- **Stage 2 wording:** "consistent with the CS08 prediction (conditional on the ratios conjecture; one statistic; ±13%)". Drop "evidence for higher-order structure" until item 2 says otherwise.
- **ARS toolkit description:**
   - The spacing engine is a KS test of mean-normalised spacings against the Wigner surmises.
   - The Farey bands are band-invariant by construction: `diff(t·f)/mean` cancels f.
   - `n_events_q` sums over numerators, so it is not a sample size.
   - Withdraw "chirp embedding + GPU-parallel PLL bank" from the abstract text; `scanner.py` is not in the repo.
- **Status changes:**
   - **H1 (OSI ↔ `ks_gue_med`):** "confound unaddressed". Rate variance across stimulus conditions mechanically moves a pooled-ISI KS statistic, and the same PSTH unfold killed the Σ² analogue. Move it off "load-bearing".
   - **p=7:** "withdrawn". `padic_amplitude_v4` bins in 1-second units, so q=7 reads a 7 s period, and 35 ms appears only by aliasing (1000/35 = 28 + 4/7). The surrogate is schedule-free, uses 5 draws, and has no correction across primes.
   - **AM ≡ Fibonacci:** "exploratory; a 1-parameter sweep crossing a point is not identity". Cite Kraus & Zilberberg, arXiv:1204.3517.
- **Erratum lines:**
   - RESULTS.md:4932 and :4941. For ρ = 0.72, n = 210, p ≈ 1e-34, not < 1e-300 or < 1e-37.
   - REPRODUCE.md:7-8. specarith does need data downloads, per `specarith/DATA_MANIFEST.md`.

## 5. Optional, Will's call: one decisive H1 rerun

- **Test:** recompute `ks_gue` on PSTH-unfolded (or per-condition) spike trains for pvc-11 and Allen. Replicate at recording or animal level, and add CV2/Lv as covariates.
- **Seal first:** the rule and a red path, e.g. a rate-modulated Poisson process with OSI-like tuning, which must reproduce the correlation before the unfold and lose it after.
- **Cost:** CPU only.
- **Why only H1:** it decides whether the one remaining neural headline survives. **No p=7 rerun**: the statistic depends on the choice of time unit, so it gets retired, not repaired.

## 6. Greenfield-migration items (not now; legacy repo stays frozen)

- `verify_all.py` should resolve cited hashes through `provenance/cited_commits.tsv`. Note: the reviewer's "missing" `9eb285a` is mapped there (→ `8c2d7ce`).
- Add specarith to the verify board.
- Make cupy optional, and declare `pyarrow` and `huggingface_hub`.
- Either commit `scanner.py` or remove the 6 imports of it, including `signal_gen.py`.
- Replace the hard-coded `/home/combust/...` paths (121 files) with `paths.toml`.
- Add a one-page outsider claim ledger: ≤ 10 claims, each with its current status.

# Reader claims re-checked by hand (Task 0b)

The dispositions in `dispositions.jsonl` are model-written. The claims below were the most consequential;
each was re-checked here against the legacy source at the pin (`fe91766`, read-only worktree) and, where a
number was involved, by an independent numeric check written in this session. A claim not on this list is
still a reader's disposition, not a verified finding.

| # | site | reader's claim | check | result |
|---|---|---|---|---|
| V1 | `signal_gen.py:118-150` `make_beta_ensemble_eigenvalues` | unfolds at R = √(2βn); the matrix (diag √2·N(0,1), off χ_{βk}) has radius 2√(βn) | read the code; n = 1250, β = 2 tridiagonal: max\|eig\| 99.9, code R 70.7, 2√(βn) = 100.0 | **CONFIRMED**. The semicircle CDF clips everything beyond 0.71 of the true edge. The trimmed bulk is unfolded with the wrong CDF. |
| V2 | `run_phase9.py:55` `gen_goe_unfolded` (same in `run_phase9_extended.py:40`) | off-diagonal variance ½ → radius √(2N); code uses 2√N | read; N = 1000: max\|eig\| 44.6, code R 63.2, √(2N) = 44.7 | **CONFIRMED**. The spectrum fills only the central 71% of the assumed semicircle. |
| V3 | `universality.py:174-175` GOE Σ² reference | spurious +ln 2 | own GOE N = 2000, correctly unfolded, 8 seeds: Σ²(10) = 0.907 ± 0.017; formula without ln 2: 0.909; with: 1.049 | **CONFIRMED**. The +ln 2 is about 8σ off the simulation. |
| V4 | `phase34e/run_berry_robnik.py:67` `br_pdf` | the cubic term is written (π/2)ρ²s; Berry–Robnik has (π/2)ρ³s; numerical renormalisation hides it | numeric integration at ρ = 0.44: ρ² form → norm 1.1901, mean 1.3103; ρ³ form → norm 1.0000, mean 1.0000 | **CONFIRMED**. The fitted family is not Berry–Robnik. It feeds `cross_substrate/axes.I9_berry_robnik_rho`. |
| V5 | `scanner.ZETA_ZEROS` (riemann_explorer) | 98 entries, not 100; differs from mpmath by up to 2.2e-4 | parsed the literal: 98 entries, exactly the first 98 zeros, max distance 2.23e-4 (entry 85) | **CONFIRMED (minor)**. Complete through the top, but at ~1e-4 precision. Whether anything labels it "100" is not checked here. |
| V6 | `phase23/run_phase23_targeted.py:259-285` 909 Hz QPO test | reads `rep_int_q`, `rf_amplitude_q` and the quadrant at q ≈ rate/909 Hz | read | **CONFIRMED**. With the F03 band collapse (witness: bands indistinguishable), `rep_int_q` carries no frequency information. `rf_amplitude_q` is the 1-unit-bin RF (bins of 1 s on these times), which reads a q-second period, not 909 Hz. The banked "substantive fail" was measured by a probe that could not see 909 Hz in either column. |
| V7 | `cross_substrate/comcat_port.py:128-135` → `axes.compute_family_II` | `spectral_form_factor` phase reaches ~2e10 rad on unix-second times (F14) | read: `fingerprint(cat["t"])` passes raw unix seconds; `compute_family_II` does not unfold; `II3_K_at_tau` reads K at τ = 1 **in Hz** | **CONFIRMED, RE-ATTRIBUTED**. The float64 phase error at 1e10 rad is only ~3e-6 rad. The real defect is F02/F04: Σ²(L), Δ₃(L) and K(τ) are computed on raw seconds with no unfolding, so the banked family-II coordinates for the earthquake substrate depend on the unit and are not the RMT quantities their names say. |
| V8 | legacy `audit/05-runtime.md:45-58` (RUNTIME-2), `audit/06-fix-list.md:105` | the audit's "GUE Σ² 107 > Poisson 55" inversion is caused by the generator's radius, not by `unfold_unit_mean` (calibrator trace, `calibrators/consumers.jsonl`) | re-ran the audit's own path (`make_beta_ensemble_eigenvalues(3000, 2, s)` → `unfold_unit_mean` → `compute_family_II`, 4 seeds) on a writable copy of the pin, with the legacy generator and with only its radius line corrected | **CONFIRMED**. Legacy 107.44 reproduces the audit's 107.4 exactly; radius-corrected 0.62. The global unfold only rescales an input the generator had already (mis)unfolded. The audit's general recommendation (a local unfold) would also have removed the gradient, but its stated cause is wrong. |
| V9 | `run_phase13_solar.py:131-132` "q ≈ 27 Carrington" | `n_bins` set in days, binning in seconds | read: `n_bins = int(mx_t[-1] / 86400) + 1` (days); `ramanujan_fourier` bins `floor(t − t.min())` in t's unit (seconds, since `mx_t / 86400` is days) and clips to `n_bins − 1` | **CONFIRMED**. Every event later than `n_bins` seconds after the first lands in the last bin. The banked "q = 27 ≈ Carrington rotation" reading was not computed on a day grid. |
| V10 | `cross_substrate/axes.py` `V1_lyapunov` | stride decimation, then the time step from the undecimated series | read: `Y = Y[::s]` with s = len(Y)//max_pts; divergence followed per decimated index; slope returned as `slope / dt` with the original dt | **CONFIRMED, with a correction to the reader.** λ₁ is inflated by the stride factor s whenever len(Y) > max_pts. The Theiler window (`theiler = lag`, in decimated indices) **widens** to lag·s original samples; it does not shrink as the reader said. |

Reader claims not yet re-checked but marked for it, in order of consequence for the ledger:
- `cross_substrate/sturmian_hamiltonian_run.py:66` (degree-12 staircase polyfit on a Cantor spectrum; feeds
  AM ≡ Fibonacci). **Checked 2026-10-16, sealed check VOID** (`checks/sturmian_unfold_dependence.py`): the GUE
  control was also unfold-dependent (Σ² 2.39 at deg 6 vs 0.64–0.88 at deg 9–18). *Descriptive only, not a
  verdict:* the Fibonacci Hamiltonian (λ = 2, N = 8000) reads Σ²(L) of 4,000–7,400 and spacing CV of 12–19
  at **every** degree 6–18. The poly-unfolded sequence is nowhere near unit density. A successor test needs
  its degree range sealed before running.
- `cross_substrate/population_fingerprint.py:109-118` avalanche onsets: **now TEST grade RED**
  (`redpath/SITE_RESULTS.md`).
- `run_calibration.py:261,348-358` and `run_decisive.py:173` (argmin verdicts in the Phase 0–3 calibration
  chain);
- `run_calibration.py` / `run_decisive.py` argmin verdicts: F06 shape, Phase 0–3 (E0-era) results only; low ledger
  weight, not re-checked.

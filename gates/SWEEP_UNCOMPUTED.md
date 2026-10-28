<!-- D24 sweep: verdict fields set but never computed. Subagent report (read-only sweep, 2026-10-28), persisted verbatim on receipt; line numbers are against HEAD 93ec735. -->

# Sweep: verdict fields that are set but never computed (ARSv2)

Read-only sweep of `engine/`, `gates/`, `gates/diagnostics/`, `ledger/`, `sweep/` and `reread/` (`reread/` has no code). Line numbers are against **HEAD (`93ec735`)**, the code that produced the committed `gates/results/**` JSONs.

**Working tree changed during the sweep.** Edits that are not yet committed (D24 work) already change some of the cited lines:
- `convergence_agrees=True` becomes `None` in the G1–G4 scripts.
- `g4_family.py`'s witness becomes `None`.
- `gates/common.py` gains `--x2`.
- New untracked files: `g2_lock_d22.py`, `g4_sched_d22.py`, `power.py`, `d22_power.py`.

At the time of the sweep, `g4_sensitivity.py` in the working tree **still writes `witness_fails_as_required=True`**. The G0 rows (A1, A2) are untouched in the working tree. No committed JSON has been changed.

## Summary
- **14 distinct findings at 34 code sites.**
  - **A (gate verdict clause, enters or stands in for `passed`/`outcome`):** 7 findings, 26 sites.
  - **B (latent outcome-logic gaps; no committed JSON affected):** 2 findings, 4 sites.
  - **C (cosmetic or documented-but-misleading):** 4 findings, 4 sites. (C5 lists exclusions and is not counted.)
- **New against `gates/RESULTS.md`'s 2026-10-26 audit.** The audit says "The G0 gates compute it". That is false for **six G0 rows**: G0.picket, G0.Fibonacci, G0.circle, G0.lock, G0.zeta-rigidity and G0.Fibonacci-rigidity. Each returns a literal `True` that flows straight into the outcome expression (A1).
- **Confirmed suspicion.** `witness_fails_as_required=True` is a literal in both `g4_family.py` and `g4_sensitivity.py` (A3).
- **New.** G0.zeta-rigidity has no witness at all, yet it writes `witness_fails_as_required: true` (A2).
- Spec basis for treating convergence and witness as outcome clauses:
  - §7: "A gate whose outcome changes between the two [sizes] is void."
  - §8: "Every gate has a witness that must fail … A gate whose witness passes is void."

---

## (A) Gate verdict clauses: the constant enters, or stands in for, `passed`/`outcome`

### A1. G0 rows: convergence returned as a literal `True` and ANDed into the outcome (6 sites) — NEW
Each `row_*()` returns `(gate, out, ok, wfail, conv)`. `main()` writes `convergence_agrees=bool(conv)` and `outcome = "PASS" if ok and wfail and conv else "VOID" if not (wfail and conv) …`. For these rows `conv` is the literal `True`. There is no 2×-size run, so the VOID branch for convergence can never be reached. `git log` shows the literal has been in every revision of these three files.

| file:line (HEAD) | exact line | row |
|---|---|---|
| `gates/g0_known.py:133` | `return gate, out, ok, w_fail, True` | G0.Fibonacci (single chain of 10,000/ρ points) |
| `gates/g0_known.py:213` | `return gate, out, ok_all, not okw, True` | G0.circle (single 10,000-event train per p/q) |
| `gates/g0_spectral.py:130` | `return gate, out, ok, w_fail, True` | G0.picket (N = 10,000) |
| `gates/g0_d14.py:63` | `return gate, out, ok, bool(red_ok and refused), True` | G0.lock (N_LOCK = 20,000) |
| `gates/g0_d14.py:98` | `return gate, out, bool(rig["passes"] and complete), True, True` | G0.zeta-rigidity (2,000 zeros); the 5th value is convergence |
| `gates/g0_d14.py:108` | `return gate, out, bool(rig["passes"]), bool(not w["passes"]), True` | G0.Fibonacci-rigidity |

- **Field:** `convergence_agrees`.
- **What it claims:** the outcome agrees between the sealed size and 2× it (§7, §8 "Sizes").
- **What the code computes:** one size only. These are deterministic or single-train rows, but §7 asks for 2× the *size* (N), not 2× the replicates, so the 2× run is still owed.
- **Committed JSONs carrying `"convergence_agrees": true`:**
  - `gates/results/G0.Fibonacci/result.json`, `gates/results/sealed_fail/G0.Fibonacci.D1.json`, `gates/results/sealed_fail/G0.Fibonacci.D2.json`
  - `gates/results/G0.circle/result.json`, `gates/results/sealed_fail/G0.circle.D1.json`
  - `gates/results/G0.picket/result.json`
  - `gates/results/G0.lock/result.json`
  - `gates/results/G0.zeta-rigidity/result.json`
  - `gates/results/G0.Fibonacci-rigidity/result.json`
- **Reproducing test:** monkeypatch `engine.sf.structure_factor` (or `engine.rigidity.rigidity` for the D14 rows) with a size-dependent bias, e.g. multiply by `1 + 1e-3*len(x)`, so the 2N input would fail. Call each `row_*()`: the 5th return value is still `True`, and `main()` still writes `convergence_agrees: true` / `PASS`.

### A2. G0.zeta-rigidity: a witness that does not exist is reported as failing as required (1 site) — NEW
- **Location:** `gates/g0_d14.py:98`: `return gate, out, bool(rig["passes"] and complete), True, True`. The 4th value is `wfail`.
- **Field:** `witness_fails_as_required`.
- **What it claims:** a must-fail witness was run and failed.
- **What the code computes:** no witness input is generated, and `out` has no `witness` key. The spec's D14 text gives the zeta row no witness, but §8 requires one, so the honest value is `None` / "no witness".
- **Effect:** the VOID-on-witness branch of the outcome can never fire.
- **Committed JSON:** `gates/results/G0.zeta-rigidity/result.json`, `"witness_fails_as_required": true` (no `witness` block).
- **Reproducing test:** monkeypatch `engine.rigidity.rigidity` to return `passes=True` for every input, so any witness would pass. `row_zeta()` still returns `wfail=True` and the outcome is `PASS`, not VOID.

### A3. G4: `witness_fails_as_required=True` as a literal (2 sites) — confirmed
| file:line (HEAD) | exact line |
|---|---|
| `gates/g4_family.py:132` | `out.update(passed=bool(ok), witness_fails_as_required=True, convergence_agrees=True, outcome="PASS" if ok else "FAIL")` |
| `gates/g4_sensitivity.py:116` | `out.update(passed=bool(ok), witness_fails_as_required=True, convergence_agrees=True,` |

- **What it claims:** a must-fail witness was run and failed.
- **What the code computes:** no witness run. Spec §10 calls the ε = 0 FPR clause "the witness that the threshold holds", and that clause *is* computed, as `ok`. But the field is not tied to `ok`: on a FAIL run it would still read `True`. So "witness failed as required" is asserted for an input that was never tested.
- **Committed JSONs:** `gates/results/G4.family/result.json` and `gates/results/G4.sensitivity/result.json`, both `"witness_fails_as_required": true`.
- **Working tree:** `g4_family.py` is fixed to `None`; `g4_sensitivity.py:116` still writes `True`.
- **Reproducing test:** point `C.RESULTS` at a temp directory holding the needed upstream `result.json` and synthetic chunk `.npy` files. Make every ε = 0 replicate detected (column 1 = 1 in g4_family; columns > thr, 1, 1 in g4_sensitivity). Run `main()`: it writes `passed=false, outcome=FAIL` and still `witness_fails_as_required: true`.

### A4. G1–G4: `convergence_agrees=True` as a literal, with no 2× run (10 sites in 9 scripts) — known (RESULTS.md audit)
In all of these the `outcome` expression ignores convergence, so the §7 VOID clause is dropped while the JSON asserts it holds.

| file:line (HEAD) | exact line (abridged) |
|---|---|
| `gates/g1_units.py:75` | `witness_fails_as_required=bool(w_err > 1e-9), convergence_agrees=True,` |
| `gates/g1b_origin.py:133` | `passed=bool(ok), witness_fails_as_required=w_ok, convergence_agrees=True,` |
| `gates/g2_class.py:180` | `out.update(passed=bool(ok_all), witness_fails_as_required=bool(w_fail), convergence_agrees=True,` |
| `gates/g2_class_d16.py:111` | same as above |
| `gates/g2_class_fresh.py:136` | `out.update(passed=bool(ok and under_ok), witness_fails_as_required=bool(w), convergence_agrees=True,` |
| `gates/g2_lock.py:191` | `out.update(passed=bool(ok), witness_fails_as_required=bool(fires), convergence_agrees=True,` (default and `--fresh`) |
| `gates/g2_lock.py:269` | same, in `main_d20` (`--d20`) |
| `gates/g3_regression.py:131` | `out.update(passed=bool(v1_ok and v2_ok), witness_fails_as_required=bool(v1_ok), convergence_agrees=True,` |
| `gates/g4_family.py:132` | see A3 |
| `gates/g4_sensitivity.py:116` | see A3 |

- **Committed JSONs carrying `"convergence_agrees": true`:**
  - `G1.units/result.json`, `sealed_fail/G1.units.D1.json`, `sealed_fail/G1.units.D14.json`
  - `G1b.origin/result.json`
  - `G2.class/result.json`, `sealed_fail/G2.class.D1.json`, `sealed_fail/G2.class.D16.json`
  - `G2.class.fresh/result.json`
  - `G2.lock/result.json`, `sealed_fail/G2.lock.D15.json`
  - `G2.lock.fresh/result.json`
  - `G2.lock.D20/result.json`, `sealed_fail/G2.lock.D20.json`
  - `G3.regression/result.json`, `superseded/G3.regression.D1.json`
  - `G4.family/result.json`, `G4.sensitivity/result.json`
  - All paths are under `gates/results/`.
- **Excluded:** `gates/g2_lock_d21.py:125`, `convergence_agrees=None` with a "NOT RUN" note. `G2.lock.D21/result.json` and `sealed_fail/G2.lock.D21.json` carry `null`.
- **Reproducing test:** run each script with its size constant doubled (`N_ST`, `N_EV`, train length) and a size-dependent defect injected, so the 2× outcome differs. The sealed-size script still writes `convergence_agrees: true`. A static check also works: no code path in these files ever builds a 2×-size input.

### A5. G2.class.fresh UNDERPOWERED check: a pass clause computed from constants (1 site)
- **Location:** `gates/g2_class_fresh.py:127`: `under.append(verdict.decide_n({k: 0.0 for k in cal}, {k: 1.0 for k in cal}, False, t.size, nm)[0])`.
- **Fields:** `underpowered_check.all_underpowered` → `under_ok` → `passed` (line 136).
- **What it claims:** 100 real trains of N_min/2 events, when *read*, come out UNDERPOWERED. RESULTS.md says "100/100 trains of N_min/2 read UNDERPOWERED".
- **What the code computes:** the read is computed and thrown away. `b2, Sb = verdict.binned_S_d16(...)` at line 126 is unused. `decide_n` gets constant distances (0.0), constant radii (1.0) and a literal lattice flag (`False`), so `under_ok == all(t.size < nm)`, which is a tautology for trains of `nm // 2` events.
- **Mitigation:** the module docstring calls it "a code-path check of the label rule", so this is partly documented. The JSON field name and RESULTS.md wording still overstate it.
- **Committed JSON:** `gates/results/G2.class.fresh/result.json`, `"underpowered_check": {"n": 100, "all_underpowered": true}`.
- **Reproducing test:** monkeypatch `verdict.binned_S_d16` to return `(bins, np.full(nb, np.nan))`, or `verdict.distances_d16` to raise. The check still returns 100/100 UNDERPOWERED and `under_ok=True`.

### A6. Lattice detector hard-coded "silent" for segmented (rate) reads (5 sites)
Spec §6.2 says a class label needs "exactly one accepted template and a silent lattice detector". For PSTH-segmented reads, the detector is never run; its input is a literal.

| file:line (HEAD) | exact line |
|---|---|
| `gates/g2_class.py:169` | `return verdict.decide(verdict.distances(BINS, Sb), seg_radii, False)[0]` |
| `gates/g2_class_d16.py:102` | `return verdict.decide(verdict.distances_d16(bins, Sb, seg_cal), seg_radii, False)[0]` |
| `gates/g2_class_fresh.py:73` | `rows.append(np.concatenate([[0.0, sum(x.size for x in segs)], M.seg_binned(segs, f_lo)[1]]))` (col 0 = lattice) |
| `gates/g2_rate_row.py:59` | `rows.append(np.concatenate([[0.0, sum(x.size for x in segs)], M.seg_binned(segs, f_lo)[1]]))` |
| `gates/nmin.py:143` | `rows.append(np.concatenate([[0.0], seg_binned(rate_trials(n, g), f_lo)[1]]))` |

- **Fields:** the lattice flag feeding the label; through the labels, the misclassified count, `passed` and `N_min`.
- **Direction is conservative for the pass rule.** Forcing silence can only turn a would-be LATTICE into a template label (possibly GUE/GOE, which is forbidden). So it cannot make a FAIL into a PASS.
- **But the published label counts are uncomputed.** Every "Poisson" label on a rate row asserts a silent detector that was never evaluated.
- **No documenting comment** at any of the five sites.
- **Committed JSONs whose rate-row labels rest on it:**
  - `gates/results/G2.class/result.json` and `sealed_fail/G2.class.D1.json`, `sealed_fail/G2.class.D16.json`: `rows."G2.rate.psth".counts` = {Poisson 978, REJECT 22}.
  - `gates/results/G2.class.fresh/result.json`: `rows.rate.counts`.
  - `gates/results/G2.rate.row/result.json`: `counts` = {Poisson 994, REJECT 6}.
  - `gates/results/Nmin/result.json`: `per_N.*.rows."rate|cal0/1"`.
  - Chunk `.npy` files are not committed.
- **Reproducing test:** feed `rate_label` / `decide_n` segments cut from a perfect clock (`np.arange(n)` split into trial-length pieces), on which `verdict.lattice_fires` fires on the segment-averaged S. The label is never `LATTICE`, because the flag is the literal `False` / `0.0`.

### A7. G4.family: `ok = True` never updated when a background is wholly UNREADABLE (1 site, latent)
- **Location:** `gates/g4_family.py:96` `ok = True`, and lines 125–131:
  ```
  if n0: ... ok &= pas
  else:  out["eps0"][bg] = dict(status="UNREADABLE")
  ```
- **Fields:** `passed`, `outcome`.
- **What it claims:** PASS = the ε = 0 FPR holds on every background.
- **What the code computes:** a background whose ε = 0 cells are all UNREADABLE adds nothing to `ok`, so it passes vacuously. Spec D18 says UNREADABLE "is not a detection rate of 0", but here it is effectively scored as a pass.
- **Committed JSON:** `gates/results/G4.family/result.json` does not trigger the whole-background case. It does show the partial version: schedule `eps0.n = 800`, not 1,200, because the `schedule 2/5` κ = 1 and κ = 4 ε = 0 cells are UNREADABLE (testable_fraction 0.0) and silently leave the pooled test.
- **Reproducing test:** give one background synthetic chunks with column 3 (testable) = 0 in every ε = 0 cell. `main()` writes `eps0[bg] = {"status": "UNREADABLE"}`, `passed: true`, `outcome: PASS`.

---

## (B) Reported clauses or outcome branches that skip a clause they claim (latent; no committed JSON affected)

### B1. `"PASS (witness did not fire)"`: the D15 voiding clause is never computed (3 committed sites, plus 1 uncommitted)
| file:line (HEAD) | exact line |
|---|---|
| `gates/g2_lock.py:192` | `outcome="PASS" if ok and fires else ("FAIL" if not ok else "PASS (witness did not fire)"))` |
| `gates/g2_lock.py:270` | same |
| `gates/g2_lock_d21.py:127` | same |
| `gates/g2_lock_d22.py:145` (untracked) | same |

- D15 says: "If it does not [fire], the witness is reported as not firing, and G2 is void only if v2 also reads a lock."
- The clause "v2 reads a lock on the witness train" is never evaluated: no `contrast_profile` / `lock_readout` call on the witness train. So the outcome is PASS whatever v2 reads.
- **Committed JSONs:** none affected. Every committed G2.lock* JSON has `witness.fires: true`.
- **Reproducing test:** monkeypatch the legacy `padic_amplitude_v4` to return identical `per_prime` for the real train and the surrogates (z = 0), and plant a lock in the witness train that v2 detects. The outcome is `"PASS (witness did not fire)"`, not VOID.

### B2. G4.sensitivity: PASS over a partial background list (1 site)
- **Location:** `gates/g4_sensitivity.py:219` `bgs = sys.argv[2].split(",") if len(sys.argv) > 2 else BGS`, with `ok = True` at line 88.
- **Fields:** `passed`, `outcome`. The pass rule is "per background", but a run like `g4_sensitivity.py 4 poisson` writes `PASS` to the canonical `G4.sensitivity/result.json` with gamma4 and schedule never read. Nothing in the JSON records that the list was partial, beyond `eps0` missing keys.
- **Committed JSON:** not affected. `G4.sensitivity/result.json` has all three backgrounds in `eps0`.
- **Reproducing test:** run with `argv[2] = "poisson"` on poisson-only chunks. The outcome is PASS and `eps0` has one key.

---

## (C) Cosmetic, or documented but misleading

- **C1. G1b `C_unf` worst deviation reported as a measured 0.0 on non-rigid inputs.**
  - `gates/g1b_origin.py:93` initialises `worst = dict(..., C_unf=0.0)`, and it is updated only `if rigid:` (lines 101–102).
  - The 0.0 then enters `okk` (`worst["C_unf"] <= 1e-9`) as vacuously true. The quantity is legitimately N/A, since unfolded mode refuses non-rigid trains, so it should be `None`.
  - JSON: `gates/results/G1b.origin/result.json`, `a_translation.renewal_gamma4.worst.C_unf = 0.0` and `a_translation.gue_bulk.worst.C_unf = 0.0`.
  - Test: monkeypatch `contrast.contrast_profile` so `mode="unfolded"` output depends on the shift. Those two entries still read 0.0, because the function is never called for them.
- **C2. G0.jitter `peaks_pass` vacuous when no Bragg peak qualifies.**
  - `gates/g0_spectral.py:165`: `okp, rowp = True, []`.
  - Not triggered in `gates/results/G0.jitter/result.json`: every σ has 1–2 peak rows.
  - Test: use a σ where `bragg_weight(m, σ) * picket[m-1] < 100` for m = 1, 2. `peaks_pass` is `true` with `peak_rows: []`.
- **C3. G3 clock: one read reported as 200/200.**
  - `gates/g3_regression.py:117`: `labels = labels * N_VAL  # deterministic input: one read stands for all`.
  - Documented in the comment, but the JSON shows `v2.validation.clock = {"counts": {"LATTICE": 200}, "n": 200}`, which reads like 200 validation reads (`gates/results/G3.regression/result.json`).
  - Test: give `gen("clock", r, True)` a tiny r-dependent perturbation that flips the label for r ≥ 1. The count still reads LATTICE 200/200.
- **C4. Ledger grade upgrade keyed on file existence, not on a per-claim check record.**
  - `ledger/build.py:222–227`: if `traces/reader/SAMPLE.json` and `TRACE_AGREEMENT.md` both *exist*, every sampled claim's `dep` rows (kinds script, function, unfolding, statistic) and *all* its `flag` rows are set to `grade = 'SESSION'`.
  - Nothing is read from the agreement's content. Flags added or relabelled later via `CORRECTIONS.json` are upgraded too. `unfolding` deps are upgraded although TRACE_AGREEMENT.md lists only "script, function, statistic and flag rows".
  - The intent is documented in TRACE_AGREEMENT.md ("What the grades mean after the check"). Output: `ledger/ledger.db` and `ledger/CLAIM_LEDGER.md`.
  - Test: put an empty `TRACE_AGREEMENT.md` in a temp root and rebuild. The 24 sampled claims still come out SESSION.
- **C5. Exclusions (checked and judged legitimate; not counted).**
  - `g2_lock_d21.py:125` `convergence_agrees=None` with NOT RUN.
  - `g2_lock.py` arm (i) `graded=False`, with its D19 note on the next line.
  - G1b `b_result` "recorded, not a pass".
  - `d21_diag.py` `adopt_D21`: computed from the branch logic. The 1.30 / 1.36 band is committed config.
  - Every `sweep/` status literal is conditional and carries a `why`: VOID / UNTESTABLE / NOT_RUN / NO_TEST_AT_C / ERROR in `r59_run.py`, `r63_index_control.py`, `t22.py`, `t22_summary.py`, `step3b_prefix.py`.
  - `grade="READER"` in the r59 builders and `ledger/tierb_import.py`, `trace_status` in `ledger/traces/reader/builders/B3/*`, and `legacy_status` text in `ledger/census/builders/*`: hand-authored records whose literal *is* the datum.
  - `engine/`: verdict labels and `rigidity.passes` are all computed.

---

## Notes outside the brief (not counted)
- **Import audit.** `g4_family.py`, `g4_sensitivity.py`, `g2_lock_d21.py`, `g2_rate_row.py`, `nmin.py` and `g4_sched_d21.py` call neither `C.audit_imports()` nor `legacy.audit()`. `g1_units.py` loads legacy code but never calls `legacy.audit()`. Spec §7 says the T17-self audit "runs on every gate run". No JSON field claims it ran, so this is an omission rather than a set-but-never-computed field.
- **G2.class.fresh rate row.** It is scored `passed: true` with 721/1,000 UNDERPOWERED reads in the denominator. This is computed, not constant, and RESULTS.md already records it as "not certified".
- **Hard-coded absolute path.** `gates/g1b_origin.py:28` hard-codes an absolute `/tmp/claude-1000/...` scratch path (spec F17 forbids absolute paths). That is not a verdict field.

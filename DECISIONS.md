# Decisions (Will), in order

## 2026-10-16 — after the Task 0b checkpoint (ARSv2 `54afcbd`)

Filed verbatim, then the operational reading CC applies.

> Order agreed: 0b items 1, 2 and 4 → Task 2 ledger → rest of tier B. Adjustments:
>
> Item 2 priority. The β-ensemble and Phase 9 GOE semicircle-radius errors come first. Find every verdict
> calibrated against those calibrators and flag it in the ledger.
> Tier B split. Fail-open lookups on a ledger claim's call path (from the Task 2 trace) are checked before the
> ledger is closed. Hard-coded paths and off-path fail-open sites come after.
> Evidence grade column. Each ledger row records whether its supporting evidence is test-confirmed,
> hand-verified or model-read. Claims resting on model-read evidence can't be marked cleared. For each family,
> hand-verify a random sample of model-read sites (seeded, sample size committed first) and report the
> agreement rate.
> F10. Its test never fails on the defective code, so record the family as UNTESTED (test defective). The
> stride-decimation hypothesis is an open lead, not a finding.
> Open lead. The 0.13 KS E0 "PLL bias" comparison was confounded by the 2π window mismatch, so the stated
> reason for abandoning the real PLL is unverified. Revisit it after the v2 gates pass.
> The 909 Hz QPO result is re-labelled from "substantive fail" to non-evidence in the ledger.

**Operational reading:**
- **Sequence:** 0b item 2 (calibrator trace first) → item 1 (tests at importable SHAPE sites) → item 4
  (step 3b) → Task 2 ledger, including tier-B fail-open checks on ledger call paths → the rest of tier B.
- **Evidence grades.** Three values, stated exactly:
  - `TEST` — a sealed red-path test ran on the site's code and the result is banked.
  - `SESSION` — "hand-verified": re-checked by the main CC session directly against the pinned source, with
    the check recorded (`sweep/VERIFIED.md`). It is a model check, not a human one, and is labelled as such.
  - `READER` — a subagent reader's disposition only.
  - A claim whose supporting evidence includes only READER rows cannot be marked cleared.
- **Agreement sample.** The plan is committed in `sweep/agreement_sample.py` before any sampled site is
  re-checked. It is seeded and its sizes are fixed in that file.
- **F10** is recorded UNTESTED (test defective) wherever its result appears. The stride-decimation reading of
  the legacy q = K artefact is filed under `OPEN_LEADS.md`.
- **E0 PLL bias.** The stated reason for abandoning the real PLL (§6.5, "adds ~0.13 KS toward GOE") is
  UNVERIFIED, because the comparison used different zero sets per band (the 2π window mismatch, Task 0). Filed
  under `OPEN_LEADS.md`, to revisit after the v2 gates pass.
- **909 Hz QPO** (`EPISTEMIC_STATE.md`, "GRB 230307A 909 Hz QPO (Chen 2025) — substantive fail"): in the
  ledger it is NON-EVIDENCE, not a fail (`sweep/VERIFIED.md` V6).

## 2026-10-17: after the tier-B close-out (ARSv2 `b148044`)

Filed verbatim:

> Apply the linking amendment, then start Task 1.

**Operational reading:**
- The amendment proposed in `sweep/tierB/RESULTS.md` is PATTERNS.md **A8**. Under it, a tier-B F17 SHAPE site
  whose enclosing scope is `<module>` (an import-path or root change at file level) links to **every** traced
  function, unfolding or script dep in that file at the pinned blob, not only to script-level deps.
- Scope is F17 only, which is what was proposed. The other unlinked tier-B pairs (F08 2, F13 4, F16 2,
  F09 17) are function-level mismatches, not file-level shapes, and stay under the sealed rule.
- Then Task 1.

## 2026-10-18: round 56 (grid anchoring)

Filed verbatim:

> Grid-anchoring sibling sweep. Add an "anchoring/origin" defect family to Task 0b. Grep for windowed or gridded
> statistics whose window origin is tied to the data: specarith Stage 1/2 block pair sums, legacy Σ²/Fano/count
> statistics, and any floor((x − x0)/L) patterns. Test each with an origin-shift red path: the same data at grid
> offsets u ∈ [0, 1) must give the same statistic within SE. Failures are flagged in the ledger.
>
> Engine v2 spec. Add G1b, an origin/translation-invariance gate: outputs must not depend on the grid origin or
> the window phase unless declared, in the same way G1 tests units. The calibrator for any windowed statistic
> must reproduce the real data's anchoring, or the estimator must average over it.

**Operational reading:** family F22 (PATTERNS.md A9), legacy sweep in `sweep/anchoring/` (the specarith items are
handled in the specarith session); ledger flag `F22_anchoring`; gate G1b in ENGINE_V2_SPEC §10 (D9).


## 2026-10-18: round 57 (the five untestable Σ² sites; recalibrated offset test)

Filed verbatim:

> The five untestable Σ² sites.
> Ledger: flag every claim traced through rigidgate and lcap as "F22-suspected (untestable at the frozen
> commit)". The flag stays until a test clears it.
> Make them testable: load the imported live-tree modules at their frozen-commit versions inside the test
> harness, without editing the live tree, then rerun the origin-shift test.
> Recalibrate the offset test.
> RED means the maximum shift across offsets exceeds the 99th percentile of that maximum under
> translation-invariant nulls (Poisson, and CUE with random rotation). Match each site's window length and
> sample size.
> Re-grade all 36 testable sites under this rule, including the 7 marginal ones.
> Record that the witness move to L = 10 was post-hoc, made on synthetic controls only.
> The G1b requirement to average over phase for L ≤ 3 stays.

**Operational reading:**
- **Ledger first.** `ledger/f22_suspected.py` raises the flag `F22_suspected` ("F22-suspected (untestable at the
  frozen commit)", SESSION grade) on every claim with a traced code dependency under `rigidgate/` or `lcap/`,
  before any new test runs. It is lifted only by the clearing rule in that file, read from the T22 summary: every
  F22 SHAPE site at the pin under `rigidgate/` or `lcap/` must have a result under the recalibrated rule (A9.4)
  that is not RED, with a clean frozen-commit import audit.
- **Frozen imports.** T22 serves every legacy module a site imports from the blobs of the pin `fe9176617e13`
  (a meta-path finder), whatever directory the site puts on `sys.path`; the import audit checks every loaded
  legacy module's path and blob sha against the pin and fails closed. The live tree is not read for code and
  not edited.
- **Recalibrated rule** (PATTERNS.md A9.4, ENGINE_V2_SPEC D10), committed before the re-grade: the statistic is
  the per-realization maximum shift over the offsets; the threshold is the larger of the two nulls' 99th
  percentiles of that maximum (Poisson, CUE with a random rotation per sample), at the site's own window lengths
  and n = 1,600. All testable sites are re-graded under it, old grade → new grade.
- **Records.** PATTERNS.md A9.4 and ENGINE_V2_SPEC D10 state that the L = 10 witness move (A9.3) was post hoc,
  made after seeing the L = 3 void, on synthetic controls only. G1b keeps its requirement that windows of
  L ≤ 3 average over the phase.


## 2026-10-18: round 59 (arm N accepted; coverage of the F22 clearance; lattice-sensitive shapes)

Filed verbatim:

> Accept arm N. Record that it supersedes the literal "raw units" wording, that it was registered before running,
> and that arm A was predicted to be blind on count statistics.
> Before the F22 flags count as cleared:
> For each of the 39 entries, list the inputs and sample sizes the dependent claims actually used, and whether any
> of those inputs is rigid: zeta zeros, GUE/GOE calibrators, clocks or jittered lattices, metallic or Fibonacci
> chains.
> Wherever a claim used rigid input, or n much larger than 1,600, rerun the offset test on that input at that n,
> with the nulls matched to that n.
> Add a real positive control: a Σ² or windowed-count statistic with an integer grid on an already-read zeta-zero
> stretch. It is known to lock (as with (B)), so the test must fire there. If it can't fire at the relevant n, the
> test has no power at that n and the flags stay.
> Ledger. The F22 flags stay "suspected" for any claim whose rigid, large-n inputs haven't been tested. Lift them
> only for claims whose actual inputs were covered. In the ledger, tag each of the lattice-sensitive shapes with
> "lattice-sensitive: locks on rigid input". Any claim that ran them on rigid data gets traced in Task 3.
> In the engine v2 spec, those shapes don't get carried into the new engine without phase averaging. That's G1b
> applied by default.

**Operational reading** (order = commit order; nothing in steps 4–5 is computed before steps 1–3 are committed):
1. **Records.** PATTERNS.md A9.5 and ENGINE_V2_SPEC D11: arm N grades. It supersedes round 57's literal "raw units"
   wording; it was registered in A9.4 (087c0e7) before any null, witness or site statistic was computed; and A9.4
   stated before running that arm A was expected to be blind on count statistics (Poisson sets its threshold).
2. **Ledger before any new test.** The round-57 clearance (dcaaa43) does not count as cleared. `F22_suspected` is
   raised again on every claim that depends on one of the 39 entries (claim_site links, traced dependencies, and the
   nine rigidgate/lcap claims) and on the six claims whose `F22_anchoring` was lifted, until the clearing rule below
   is met. Every F22 SHAPE site whose output is a windowed or gridded statistic not averaged over the phase is
   tagged "lattice-sensitive: locks on rigid input" (a structural rule from the source, committed with the tags).
   Every claim that ran a tagged shape on rigid input gets a Task 3 trace obligation.
3. **Inventory, then the rerun plan (no compute).** For each of the 39 entries: the dependent claims, the inputs
   and sample sizes they actually used (from the claims' own scripts and records at the pin), and a rigidity class.
   The rigid classes are zeta zeros; GUE/GOE (and other β-ensemble or CUE/COE) calibrators; clocks or jittered
   lattices; and metallic or Fibonacci chains. Any other input known to be sub-Poissonian (Farey, Sturmian,
   quasicrystal) is listed with its reason. An unclear case is classed rigid. "n much larger than 1,600" is
   declared as n > 6,400, which doubles √n. A rigid input is rerun at its own n whatever n is. The plan lists the
   rerun cells (site, input, n, window lengths).
4. **Positive control and reruns** under the A9.4 rule with arm N, nulls matched to each cell's n.
   - The positive control is the count variance of integer windows anchored at the first unfolded zero, at each
     cell's n and window lengths, on an already-read zeta stretch. Nothing unread is touched.
   - The control must read RED at an (n, L) for the test to count as powered there. Where it does not, the flags
     on claims at that (n, L) stay.
5. **Clearing rule.** A claim's `F22_suspected` lifts only if every rigid or large-n input it used was rerun at its
   n, the positive control is RED at that (n, L), and the site reads WITHIN_NULL. A RED raises `F22_anchoring`.
   Lifting by input class alone (no rigid input and n ≤ 6,400, so nothing for a lattice to lock to) is not done;
   it is listed for Will.
6. **ENGINE_V2_SPEC D11: G1b by default.** A lattice-sensitive shape enters engine v2 only with phase averaging, at
   every window length, not only L ≤ 3.

## 2026-10-19: round 61 (round-59 dispositions; G1b amendment)

Filed verbatim:

> ARSv2 round 59 dispositions.
> No further compute.
> All 101 claims stay F22-suspected, marked “superseded by Task 3 (engine v2, G1b)”. The 11 claims with no rerun row get the same disposition and are listed by name.
> Cited-only claims are in scope.
> Phase22a’s index anchor stays untagged: anchoring to the event index doesn’t depend on a position origin.
> The rigidgate generators’ live-tree imports are marked “audit-incomplete”.
> Engine v2 spec, an amendment to G1b. Every windowed statistic is phase-averaged by construction. The origin-shift test is a check only where the positive control shows power at the statistic’s (n, L). Record round 59’s power map as the reason.

Will's review note, filed with round 61 (verbatim, the ARSv2 part):

> ARSv2 round 59 dispositions (the same as round 60, now applied to the final tally):
>
> Unrun cells: narrow the scope, no more compute. All 101 claims stay F22-suspected, marked “superseded by Task 3 (engine v2, G1b)”. No claim’s status depends on clearing the flag.
> The 11 claims with no rerun row: the same disposition, listed by name.
> Readings:
> Cited-only claims count as in scope; that’s the conservative reading.
> Leave phase22a’s index anchor untagged. Blocks anchored to the event index don’t depend on any position origin, so F22 doesn’t apply.
> Mark the rigidgate generators’ live-tree imports “audit-incomplete” on top of the F22 flag.
>
> A lesson for engine v2, from the positive control. The offset test has no power at n = 1,600 at several window lengths, and none at all at non-integer L. So at small n, origin invariance can’t be tested in; it has to be built in. G1b should require phase averaging by construction for every windowed statistic, and use the test only as a check where it has power.

**Note on "round 60".** The review calls these dispositions "the same as round 60". No round 60 is filed in this
log or in the specarith decision log (`criticality_tool` `specarith/ph2/PH2_DECISIONS_2026-10-07.md`, where round 61
is filed in `e74d3798`), and this session has no record of one. Round 61 is applied as written. Nothing is taken
from a round 60.

**Operational reading** (order = commit order):
1. **No compute.** No cell, control, null pool or statistic is run or rerun. The 1,866 NOT_RUN cells of round 59
   stay NOT_RUN. `r59/clearing.json` and `RESULTS_R59.md` are unchanged, and `r59_clear.py` is not run again. The
   only things run are two ledger rebuilds and small scripts that read committed files.
2. **Disposition of the 112 round-59 scope claims (ledger).** All 112 keep `F22_suspected` with its round-59
   reason. These are the 101 `kept` and the 11 `not_lifted_by_class` of `sweep/anchoring/r59/clearing_summary.json`.
   - A new ledger flag `F22_superseded_task3` (SESSION) records Will's disposition, with effect text beginning
     "superseded by Task 3 (engine v2, G1b)". Its evidence is this entry and `clearing_summary.json`.
   - It is not a brief flag, so no claim's status, status reason or status grade changes. "No claim's status
     depends on clearing the flag": `F22_suspected` already sets the status of every one of the 112, and it is
     not cleared.
   - `ledger/f22_suspected.py` applies it and fails closed in each of these cases:
     - the lists do not have 101 and 11 names;
     - the lists overlap;
     - their union is not the round-59 scope;
     - a name is not a ledger claim;
     - a name does not carry `F22_suspected`.
   - **The 11 with no rerun row** get the same disposition. By name: BAND_INVARIANCE_7TER10,
     BRIDGE_B2B3_GAUSSIAN_PRIME_WEDGE, BRIDGE_FIX2_TWIN_SPATIAL, DERIVFLOW_TAU_UNSAFE_USE_KSTAR,
     ESTIMAND_CENSUS_CLOSED, FM_BOUNDED_FITTER_RAIL, LIOUVILLE_NULL_ORTHO, PHASE25_GLM_FIT_CEILING,
     PREAMBLE_PLL_BANK_UNUSED, R3_ARTIFACT_BASELINES, RIGIDGATE_RATE_ANNOTATIONS.
3. **Readings (A9.5 "Readings for Will").**
   - **Cited-only claims are in scope.** This ratifies A9.5 step 2 (c) as applied. Three claims are in the
     round-59 scope through CITED references only (`r59/scope.json`), and they stay in it with the same
     disposition:
     - CROSS_ENGINE_BOTH_ORTHOGONAL (`phase32b.per_cell_decomposition:per_cell_per_window_p7`);
     - ESTIMAND_CENSUS_CLOSED (`arithmetic_toolkit:fano_curve`);
     - R3_ARTIFACT_BASELINES (`universality:number_variance`).
   - **Phase22a's index anchor stays untagged.** The group `F22:phase22a/ars_classify.py:82ea8a494521#unfold_unit_mean_windowed`
     (block k holds events k·m … (k+1)·m − 1) keeps no "lattice-sensitive" tag. Blocks anchored to the event
     index do not depend on any position origin, so F22 does not apply. The ledger does not change: `site_tag`
     never carried it.
   - **Audit-incomplete.** The rigidgate and lcap generator and driver scripts at the pin set
     `ROOT = "/home/combust/fmexplorer/criticality_tool"` (the live tree) and insert paths under it on `sys.path`
     before they import `gate_probe`, `policy`, `proposed_rule`, `longrange_discriminator`, `instrument_confound`
     and the rest. So the code that produced the banked numbers was the live checkout at run time, not
     necessarily the pin. The round-57 frozen-import audit checks only what T22 loads now (the pin's blobs), so it
     cannot certify what ran then.
     - A ledger flag `audit_incomplete` (SESSION; "audit-incomplete", on top of `F22_suspected`) goes on every
       claim that meets both conditions:
       - (i) it has a traced code dependency on a `rigidgate/` or `lcap/` script that does this at the pin (the
         round-57 rule, checked against the pin's blob);
       - (ii) its round-59 inventory has a FROZEN_GENERATOR row on its run path.
     - That gives eight claims: BROCOT_SETTLED_N343_MORE_DATA, DELTA3_GROWTH_FIX_NOT_CANDIDATE,
       FM_ONESIDED_THRESHOLD_FAR_SIDE, LCAP_CAPS_FP_BINDING, RECON_ZETA_HYPER_RIGID, RIGIDGATE_CHARACTERIZED,
       RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE, SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF.
     - The round-59 inventory reader recorded this on the B4 rows (BROCOT, DELTA3, FM_ONESIDED: "Generators
       insert ROOT=… paths (live tree) for gate_probe/policy/longrange_discriminator imports"). The same imports
       are in the drivers of the other five (`rigidgate/run_gate.py`, `kag_gate.py`, `lcap/policy_rederive60.py`,
       `policy.py`, `run_lcap.py`, `validity.py`, `zoo_validate.py`, through `rigidgate/gate_probe.py`).
     - Not a brief flag; no status change.
     - **Question for Will (left unmarked).** RIGIDGATE_RATE_ANNOTATIONS is one of the nine
       rigidgate/lcap claims. Its script `rigidgate/annotate_rates.py` also inserts the live tree on `sys.path`
       (it imports `boundary_rate`). But it generates no input to a T22 site: its one inventory row is not on the
       run path. Should "the rigidgate generators" include it?
   - Readings round 61 does not address stay as applied in A9.5:
     - a sub-spacing or `linspace` stride is not a phase average;
     - `F22_task3_trace` is not a brief flag;
     - a zeta cell whose unfolding cannot be reproduced from frozen code does not count.
4. **ENGINE_V2_SPEC D12 (amends G1b).**
   - Every windowed or gridded statistic engine v2 computes is phase-averaged by construction, not only the
     lattice-sensitive shapes of D11.
   - The origin-shift test (G1b (b)) is a check only at the (n, L) where the round-59 positive control is
     powered. It is not a gate for admitting a statistic.
   - The reason is round 59's power map, recorded as a table in D12 and computed from `sweep/anchoring/r59/control/*.json`:
     - there is no power at n ≤ 50;
     - there is no power at any non-integer L;
     - L = 1 is VOID below n = 12,800;
     - several integer L are unpowered at n = 1,600 (for example 1, 40, 50, 70, 100).

## 2026-10-19: round 62 (audit-incomplete sibling search; D12 narrowed)

Filed verbatim (the whole round):

> Round 62:
>
> RIGIDGATE_RATE_ANNOTATIONS gets audit-incomplete, because the flag is about provenance, not windowing. Sibling search: scan the producing scripts of every ledger claim for live-tree path manipulation before import, and mark each hit audit-incomplete. Report the count.
> Narrow D12’s scope:
> Phase averaging by construction is required for position-anchored windows.
> Index-anchored blocks are exempt, because no lattice mismatch is possible when every block holds exactly k events. They must pass an origin-shift check on the starting index wherever the positive control has power.
> Record the reason in ENGINE_V2_SPEC.md.
> Corrected (B): after Will pushes the branch and tag, verify that GitHub matches → stamp → attested and verified on two explorers → tell Will to download F6.

The corrected (B) item is the specarith session's. It is filed and handled in the specarith decision log
(`criticality_tool` `8ff23ddd`) and is not applied here.

**Operational reading** (order = commit order; no compute: static reads of pinned blobs and two ledger rebuilds):
1. **RIGIDGATE_RATE_ANNOTATIONS gets `audit_incomplete`.** This resolves the question left open in round 61. The
   reason recorded is provenance, not windowing. At the pin, `rigidgate/annotate_rates.py` sets
   `ROOT = "/home/combust/fmexplorer/criticality_tool"` (the live tree), puts it on `sys.path` and then imports
   `boundary_rate` from it. The claim has no FROZEN_GENERATOR row, and none is needed: the flag concerns which
   code ran, not a window.
2. **Sibling search** (`ledger/live_tree_scan.py`, applied by `ledger/build.py`).
   - **Scope.** Every ledger claim (240), not only the round-59 scope.
   - **Producing scripts.** The distinct `.py` / `.R` files in each claim's code dependency rows (kinds script,
     function, statistic, calibrator, threshold, unfolding). Census rows "cited by the document (not traced)" are
     included and labelled as cited, following round 61's cited-only reading.
   - **How each file is read.** Each file is read as its pinned blob (`git show <rev>:<path>` in
     `ARS_legacy_main`; every rev is the pin `fe9176617e13`). The live files are never read.
   - **What counts as a hit.** A path manipulation whose path resolves outside the frozen archive, followed by an
     import. Paths are resolved statically: through string constants, and through name bindings at the nearest
     binding before the use, including `for` loops over path tuples. The patterns are:
     - (P1) `sys.path.insert` / `append` / `extend` of a path in the live legacy tree;
     - (P2) the same for another working tree outside the legacy repo (`$HOME/fmexplorer/brocot`,
       `~/fmexplorer/riemann_explorer`), which no pin covers;
     - (P3) `site.addsitedir`;
     - (P4) `PYTHONPATH` set through `os.environ`, `putenv` or a subprocess env;
     - (P5) `os.chdir` into such a path, then an import;
     - (P6) loading a file from such a path: importlib `spec_from_file_location` / `SourceFileLoader`,
       `runpy.run_path`, or `exec(open(…))`;
     - (P7) in R, `source()` / `.libPaths()` / `library(lib.loc=)` of such a path.
   - **What does not count, with each case counted and listed.** A path derived from the script's own location
     (`__file__`, which follows the script into whatever tree runs it). A relative path or `os.getcwd()`. A live
     path with no import after it.
   - **Each hit claim gets `audit_incomplete`** (SESSION, on top of any F22 flag; not a brief flag, so no status
     changes). The evidence lists script, line and pattern. The eight claims marked in round 61 keep their round-61
     row and gain a round-62 scan row.
   - **Fails closed.** A claim whose producing scripts cannot be resolved is not passed silently. It gets the flag
     `live_tree_scan_incomplete` (SESSION, "scan incomplete") in two cases:
     - it has no producing script in the ledger;
     - one of its dependency refs does not resolve to a blob at the pin (a bare basename, or a path outside the
       legacy repo).
   - **Limit, stated.** The scan reads the claims' own dependency files, not their import closure. A driver that
     imports a module which itself puts the live tree on `sys.path` is found only if that module is a dependency
     row of the claim. This is listed for Will.
3. **ENGINE_V2_SPEC D13 narrows D12** (round 62).
   - Phase averaging by construction is required for position-anchored windows.
   - Index-anchored blocks are exempt. No lattice mismatch is possible when every block holds exactly k events.
   - They must pass an origin-shift check on the starting index wherever the positive control has power.
   - D12's conservative reading for index-anchored windows (an average over the starting index) is superseded by
     round 62.
   - **How "the positive control has power" is read for a start-index shift.** Round 59's power map is in position
     units: integer windows of L mean spacings, origin moved by u ∈ [0, 1) of a spacing, on zeta zeros. It does not
     cover a shift of the starting index of k-event blocks. No mapping from (n, L) to (n, k) is assumed. Until a
     positive control for start-index shifts is defined, the index-anchored check has no demonstrated power at any
     (n, k), and its result is reported as unpowered (D11, D12), not as a pass. This is listed for Will.

## 2026-10-19: round 63 (ARSv2 open questions: start-index control, scan depth, provenance-missing)

Filed verbatim (the ARSv2 part of the round):

> ARSv2 open questions. Unless the details change things, apply these defaults and report back:
> Start-index control (index-anchored blocks): use the same nulls as round 59 (Poisson and rotated CUE, matched in n and k), and check only where the positive control has power. Otherwise report it as unpowered.
> Scan depth for live-tree imports: follow transitive imports to the first module outside the repo. Report direct and transitive hits separately.
> Producing scripts that can’t be found: flag the claim “provenance-missing”. Like audit-incomplete, it can’t be cleared until the script is found, and it is listed by name.
> Pushes: list for Will every unpushed commit and tag on both repos, in order.

Only the ARSv2 part of round 63 is in hand here; it is quoted as relayed. The specarith items of round 63 (findings
§10) and the push listing ("Pushes: …") are the main session's. The push list is compiled there from this session's
final commits. Nothing in this entry pushes.

**Operational reading** (order = commit order):
1. **Start-index control (D13; PATTERNS.md A9.6).** This is the one item for which compute is allowed. It runs on
   the workstation only, under `nice`, and its design is committed before any statistic is computed.
   - **Rule.** A9.4 arm N, with the starting index j as the offset. For a block statistic read in blocks of exactly
     k consecutive events starting at index j:
     - per realization, m = max over j = 1 … k − 1 of |stat(j) − stat(0)| / SE, with SE the sd of stat(0) over that
       input's realizations;
     - T = the median of m over the realistic realizations;
     - θ = max(q99 Poisson, q99 CUE);
     - RED iff T > θ.
     - Every j uses the same number of blocks, so a shift changes only the alignment.
   - **Nulls.** Round 59's Poisson and rotated-CUE pools at the same n, read with the same k. They are reused from
     the round-59 scratch pools; no new null is drawn where a pool exists.
   - **Positive control.** A constructed case where the start index truly matters. Round 59's zeta stretches (the
     same N̄-unfolded `odlyzko_zeros6` stretches) get an index-periodic spacing modulation s_i → s_i·(1 + ε cos(πi/k
     + φ)) of period p = 2k, with φ random per stretch. The amplitude ε is fixed by a declared block-level
     signal-to-noise of 1.
   - **Powered at (n, k)** iff all of these hold:
     - the control reads RED;
     - a strong plant (block-level signal-to-noise 4) reads RED;
     - the start-index average of the control statistic reads WITHIN_NULL;
     - the unplanted zeta stretches (the negative witness, a translation-invariant input) read WITHIN_NULL.
     Elsewhere the check is reported as unpowered.
   - **Grid.** The k of the one index-anchored F22 site (`phase22a/ars_classify.unfold_unit_mean_windowed`,
     window = 200 spacings) and a generic set for engine v2, at round 59's n bins. The site has no dependent claim
     (no round-59 inventory row), so there are no claim inputs to recheck.
2. **Scan depth.** `ledger/live_tree_scan.py` follows transitive imports from each producing script, at the pinned
   blobs, until the first module outside the repo.
   - Modules resolve inside the archive in this order: the importer's directory; archive directories the importer
     puts on `sys.path`; the repo root; then a unique basename in the pinned tree.
   - Stdlib, site-packages and paths outside the archive end the chain.
   - Hits are reported separately as direct (in a producing script) and transitive (only through an imported
     module, with the chain), both in the ledger evidence and in the counts.
   - Transitive-only claims are also marked `audit_incomplete`, labelled transitive.
3. **Provenance-missing.** The flag is `provenance_missing` (SESSION). Like `audit_incomplete`, it is not cleared
   until the script is found, and the claims are listed by name. A claim is flagged in two cases:
   - (a) A listed producing-script ref does not resolve at the pin. A bare file name that matches exactly one file
     in the pinned tree is resolved to it, and the resolution is recorded as evidence. A name that matches none or
     several, or a path outside the archive (e.g. `$HOME/fmexplorer/brocot/…`), is flagged.
   - (b) A claim lists no producing script and the reader trace does not affirmatively record that it has no
     computation. A verdict statistic beginning "[code, reader] none" marks a method, scope, summary or literature
     statement, which needs no script. Other claims with no script are flagged, withdrawn ones included (a
     withdrawn number still had a producer). The doubtful cases are flagged and listed.
   - The 26 reader-declared non-computational claims stay `live_tree_scan_incomplete` only.
4. **Pushes.** The main session compiles this.

## 2026-10-19: D4 (where the locking readout runs)

Filed verbatim:

> ARSv2: D4 approved, with a scoping rule:
>
> The locking readout (contrast and c*) runs in physical mode by default.
> Frequencies are fractions of a declared physical base frequency (stimulus or protocol frequency, or a named band).
> Expected-rate subtraction per Jarvis & Mitra, leave-one-trial-out for trial data.
> With no declared base: S(f) on a dense physical grid, no Farey axis.
> Unfolded-mode Farey/contrast is allowed only for substrates that pass a sealed rigidity criterion: max |N(t) − (a + ρt)| over the span, after the best linear fit, ≤ a sealed fraction of the resolution width. Record why: for non-rigid trains, count time diffuses from clock time as about √(ρt), regardless of kernel width.
> Class templates and the spacing witness stay in unfolded mode.
> Add G0 rows: the planted 20% lock at f = 1/3 must be detected in physical mode (positive), and must be refused in unfolded mode on that non-rigid train by the rigidity criterion (red path). The zeta and Fibonacci rows must pass the rigidity criterion.
> Then run items 1–4 in your order:
> Class-label half of G2.
> Pin the stimulus timing tables by sha256 (timings only, never spikes).
> Tidy the code and re-run the Fibonacci row unchanged.
> Draft the H1 rule; commit it only after the spec seal.
> Then the locking half of G2 → G4 → seal the spec → H1.

**Operational reading** (ENGINE_V2_SPEC D14; first written as a second "D9", renumbered, see the spec's §12 note):
- **On which coordinate the rigidity criterion runs.** It is evaluated on the train **before** any
  self-estimated unfold: on the raw times, or on the output of a declared **deterministic** unfold (zeta's
  smooth N, the semicircle CDF). On a local-unfold output it would pass trivially (x ≈ index by
  construction). So the contrast refuses self-estimated unfolds (local, PSTH) outright.
- **"A sealed fraction of the resolution width"** is read as a frequency smear. A residual D = max |N − (a + ρt)|
  in counts smears a line at f_max (cycles per mean spacing) by about D·f_max/T. The criterion is
  D·f_max/T ≤ c_rig·W_res, i.e. D·f_max ≤ c_rig·(K + 1), with c_rig = ½ sealed a priori (half a resolution
  cell).
- **The unfold used once rigidity passes:** the best linear fit itself, or the declared deterministic map. Never a
  noisy estimate.
- **The zeta row** is new (G0.zeta-rigidity): the first 2,000 ζ zeros, computed with mpmath, unfolded with the
  Riemann–von Mangoldt smooth N, completeness-checked with the A3 Turing-style rule. Its sealed check is the
  rigidity criterion; S is reported only, because finite-height corrections mean K_GUE is not an exact answer
  there.

## 2026-10-19: after round 63 (single writer; k = 2; D13 coverage; provenance-missing split; renumbering)

Filed verbatim:

> You are now ARSv2's only writer; the specarith session has stopped committing there. Apply these from round 63:
>
> k = 2 start-index control: record it as unpowered with the symmetry erratum. No post-hoc plant change.
> D13: record that the start-index check covers exactly the class the exemption concerns (structure phase-tied to the start index). Other index structure is start-invariant by definition.
> Provenance-missing: split the 14 withdrawn claims into "withdrawn · provenance-missing", and leave them out of open-work counts.
> ENGINE_V2_SPEC.md: renumber your D4 locking-mode entry (currently a second "D9") to the next free D-number, fix every cross-reference, and add an old-to-new note before the spec seal. D12 and D13 came from the other session; keep them as they are.
> Before continuing, check git log for commits the other session made since you last pulled state, and reconcile anything you hold in memory about the ledger or spec with what's actually committed.

**Operational reading:**
- **Reconciliation.** The other session's commits from `5061155` (round 57) to `847922b` (round 63) were read
  from the log and the files. They are rounds 56–63, PATTERNS.md A9–A9.6, ENGINE_V2_SPEC D9–D13 (G1b, F22), and
  the ledger flags F22_*, audit_incomplete, live_tree_scan_incomplete and provenance_missing.
  - The ledger now stands at flagged 130, open 50 (before this split). The engine session's last note,
    flagged 117 / open 63, predates the F22 flags.
  - G1b (§10) is not yet run. It runs before the seal.
- **k = 2 and D13 coverage.** These are recorded in ENGINE_V2_SPEC D13, the G1b index-anchored bullet and
  PATTERNS.md A9.6, as Will's rulings. D12 and D13's own texts are unchanged.
- **Provenance-missing split.**
  - `ledger/schema.sql` gains the status `withdrawn · provenance-missing`.
  - `ledger/build.py` moves every withdrawn claim that carries `provenance_missing` into it: 14 claims, listed
    by name in the build output.
  - Open-work counts exclude them. `provenance_missing` open work is 7 claims, listed by name; the flag stays on
    all 21.
- **Renumbering.** The locking-mode entry becomes **D14**, the next free number after the other session's D13.
  Cross-references are fixed in the spec, DECISIONS.md, `engine/`, `gates/` and the H1 draft, with file renames
  `G1.units.D9.json` → `G1.units.D14.json` and `g0_d9.py` → `g0_d14.py`. The old-to-new note heads §12.

## 2026-10-20: before the seal (N_min, harmonic families, testable set, fresh-seed re-runs, pvc-11 timing)

Filed verbatim (Will's review and the decision list):

> Strong round. Two details stand out as the gates doing their job: G1 caught a units leak in the new contrast code, and the legacy p-adic engine reproduces the p=7 bug on the protocol clock (period 3.0025 s, reads prime 3). That's the old failure, reproduced on demand.
>
> The three decisions: all approved, with tightening.
>
> A sealed minimum N for class labels: yes. Two conditions.
> Reconcile the numbers first. 191 of 1,000 is 19.1%, but the power curve says 14.5% at the same N = 2,000. Either the runs differ (seeds, configuration) or one number is wrong. Find out which before either goes into a seal.
> Derive N_min from every negative, not just Hawkes 0.5. Take the smallest N at which every G2 negative (gamma renewal, Hawkes across its branching ratios, rate-modulated Poisson) is misclassified at or below a sealed rate, using fresh seeds. Trains below N_min read UNDERPOWERED.
> Report the harmonic family: yes. Name the fundamental, meaning the lowest-frequency member above threshold, and list the family alongside it. Re-define G4's detection at family level, then re-run it. The curve should be monotone once it's counted that way.
> Publish the testable set with every read, and treat untestable fractions as unreadable: yes. This is the unpowered-isn't-clear rule again, built into the output.
>
> One condition on D16 and D17. Both were changed after a gate failed, then the same gates were re-run. If those re-runs used the same synthetic seeds, the gate has partly been tuned to its own test. Before sealing, re-run every gate D16 or D17 touches (the G2 class half, the G2 locking half, G4) on fresh seeds and fresh instances. Only results from those runs count as passes.
>
> pvc-11 matters for H1. H1's strongest number (partial ρ = 0.72) came from pvc-11, and the PSTH unfold needs stimulus times. If pvc-11's blank interval and onset times can't be recovered from the data files themselves (event codes or a stimulus channel), then H1 on pvc-11 is unreadable under engine v2, and the H1 re-read covers Allen only. Settle that before the H1 rule is committed, so the rule doesn't promise something the data can't give.

> Decisions before the seal:
>
> N_min.
> First reconcile 191 of 1,000 (19.1%) with the power curve's 14.5% at N = 2,000 (seeds or configuration) and record which is right.
> Then commit the rule: N_min is the smallest N at which every G2 negative (gamma renewal, Hawkes across branching ratios, rate-modulated Poisson) is misclassified at or below a sealed rate. Fresh seeds.
> Below N_min the label is UNDERPOWERED.
> Harmonic families. The locking readout reports the family and names the fundamental (the lowest-frequency member above threshold). G4 detection is counted at family level; re-run it.
> Testable set. Every read publishes its testable fraction set. Untestable fractions are reported as unreadable, never as null.
> D16/D17 fresh-seed re-run. Re-run every gate they touch (G2 class half, G2 locking half, G4) on fresh seeds and fresh instances, committed before running. Only those runs count toward the seal.
> pvc-11 stimulus timing. Try to recover onset and blank timing from the pvc-11 data files themselves (event codes or stimulus channels), reading timing fields only, never spikes. If they can't be recovered, mark H1 on pvc-11 as unreadable under v2 and scope the H1 rule to Allen.
> Then seal the spec → commit the H1 rule → start H1.

**Operational reading:** recorded in ENGINE_V2_SPEC D18 (written before any of its runs), in this order:
1. reconcile 19.1% / 14.5%;
2. the N_min rule;
3. harmonic families and the testable set in the readout;
4. the fresh-seed re-runs;
5. pvc-11 timing;
6. the seal;
7. the H1 rule.

## 2026-10-21: D19, D20 (protocol lines), fundamental naming

Filed verbatim:

> D19. Arm (i) is recorded as FAIL as sealed, attributed to constant-rate subtraction being invalid for trial data under D14 (excess at 9/2 and 11/2 × f_base = protocol leakage). From the seal on, arm (i) is not a permitted readout for trial data. G2-lock is recorded as passed on the D14-valid arms only, stated explicitly.
> D20, protocol lines. For every physical-mode read on trial data, derive the named protocol lines from the stimulus timing table’s own spectrum (all of its periodicities, including sub-harmonics of f_base), not from f_base alone. D17’s harmonic exclusion applies to that full list. Timing data only. Re-run G2-lock’s valid arms under D20 on fresh seeds before the seal.
> Fundamental naming. State in the spec: family detection is validated; fundamental naming is not (40–100% agreement with f0 in strong locks). No result may name a specific fundamental until a post-seal diagnostic validates it.
> Then, once N_min and the G2 class fresh run are in: seal the spec → commit the H1 rule with N_min filled in → H1 on Allen only.

**Operational reading** (ENGINE_V2_SPEC D19, D20; written before the D20 run):
1. D19 is applied as Will worded it, not as proposed. Arm (i) stays a sealed FAIL with its attribution. It is
   not downgraded to "reported only". G2-lock (fresh) is recorded as passed on the D14-valid arms only: the
   stationary battery, the two schedule calibrators and arm (ii).
2. D20's "valid arms" are read as the arms that carry protocol lines: the two schedule calibrators and arm (ii).
   - The stationary battery is not trial data and declares no lines, so D20 does not touch it. Its fresh
     result (c\* = 1.483) stands and is not re-run.
   - Arm (i) is run once more under D20 as a **diagnostic, reported only and not graded**. It checks whether
     the D20 list absorbs the 9/2 and 11/2 × f_base excess that D19 attributes to protocol leakage. It is not
     a readout.
   - New seed bases (20261024 calibration, 20261025 validation), disjoint from every earlier run.
3. The fundamental-naming limit is enforced in code. `lock_readout` labels every fundamental UNVALIDATED.
4. N_min arrived before these decisions: 4000 (`4719d93`).

## 2026-10-26: D21, gated by a diagnostic; the G2 rate row; G4 schedule cells

Filed verbatim:

> D21, gated by a diagnostic. Everything here is post hoc, so fresh seeds throughout.
> Diagnostic first (reported-only, synthetic, its own seeds). On schedule-locked negatives:
> (a) Oracle arm: read the same trains with the true generating rate in place of λ̂_LOO. Compare the 99th percentile with the calibrators’ (1.30–1.36).
> (b) Location: for the arm (ii) exceedances, the fraction that fall within the resolution ring of a D20 protocol line or harmonic, against the fraction expected from point counts.
> (c) Trial scaling: the arm (ii) tail at 1×, 2× and 4× trials.
> Reading, committed before running:
> Leakage: the oracle matches the calibrators, and the exceedances are > 2× over-represented near lines. Do not adopt D21; repair λ̂_LOO and report back.
> Estimation variance: the oracle matches, the exceedances sit uniformly, and the tail shrinks with trials. Adopt D21.
> Intrinsic: the oracle’s tail is as heavy as arm (ii)’s. Adopt D21, and record that schedule-locked trains themselves have a heavier tail.
> D21 (if the diagnostic allows it).
> c*_sched is calibrated per protocol on schedule-locked trains read through λ̂_LOO, together with the two stationary calibrators.
> Two independent calibrations on separate seeds must both pass, as for N_min.
> Then validate on fresh seeds against the 1.5% limit and the Wilson 0.02 bound.
> Report the threshold, expected near 1.38–1.39, and the change in G4 sensitivity.
> G2 rate row: re-run only the rate negative, with enough trials that every replicate clears N_min = 4,000. Report the counts over all replicates.
> G4 schedule cells: re-run once under the final D20 lines and the D21 threshold.
> Then: seal the spec → commit the H1 rule (N_min = 4,000) → H1 on Allen. The original G2-lock FAIL stays filed in sealed_fail/. Nothing is pushed without Will.

Also 2026-10-26 (chat): an overnight run on the workstation and char (spot is in use), with check-ins every 30
minutes until 8:30am.

**Operational reading:** ENGINE_V2_SPEC D21, written before the diagnostic runs. It turns the three readings into
a decision lattice with the cases they leave open: oracle lighter than arm (ii) but outside the calibrator band;
uniform location but no shrinkage; too few near points to test location. Each of those **stops and goes back to
Will**; none adopts D21. Under LEAKAGE, the repair is diagnosed and drafted as reported-only work, and no gate is
run with it before Will sees it.

## 2026-10-28: D22 (q99.5 schedule threshold), D23 (standing pass-probability rule), D24 (§7 convergence); 34d note; later items

Filed verbatim:

> Schedule threshold: D22, the successor to D21.
>
> Same D21 design, but calibrated at q99.5 instead of q99. The q99 gate passed only about 56% of the time even with correct thresholds. q99.5 passes at least 99% of the time.
> Calibrate per protocol on schedule-locked trains read through λ̂_LOO, in the session’s actual stimulus order, not randomised orders. Finding (c) showed the tail depends on the specific order, which may also explain why the two calibrations differed by 0.086. If the existing calibrations randomised the order, report the spread of q99.5 across orders.
> Before committing, simulate the gate’s pass probability with the instrument exactly right; it must be at least 0.99. Use fresh seeds.
> Then re-run the G4 schedule cells under D22 and report the sensitivity cost against q99.
>
> D23, a new standing rule. No calibrated gate is committed until its pass probability, simulated with the instrument exactly right, is at least 0.95. It goes in the spec and the TOOLKIT.
>
> §7 convergence: D24.
>
> Log convergence_agrees=True (written without any run) as a defect. Sweep ARSv2 for other verdict fields that are set but never computed, with a reproducing test for each.
> Definition of “2×”:
> Stationary gates: 2× train length.
> Schedule gates: 2× replicates at the fixed protocol (same order, same trial count). Doubled presentations are descriptive only, because extra presentations dilute the tail.
> Run on: the workstation and char, since spot was busy. G0, G1, the stationary G2 rows and G3 can start right away. The schedule gates wait for D22.
>
> Then: seal the spec → commit the H1 rule (N_min = 4,000) → run H1 on Allen. The D21 and G2.lock.D21 FAILs stay filed in sealed_fail/.
>
> Spot has free capacity now (only the ℤ[ω] archive and the small GEO-TOT2 run). If the ARSv2 run hasn’t started yet tonight, spot can take part of the convergence load.
>
> Hand over now (no compute, but the session should file it): The 34d ledger note. It’s specarith/rq1/ARSV2_LEDGER_NOTE_34D.md, written for you to pass along. It asks the ARSv2 session to mark any imported Phase 34d verdicts as not established (the half-sample bias), run the same thinning search over ARSv2’s own code, and record the thinning rule.
>
> After H1 on Allen: The G0 legacy rows. All eight are in ARSv2_G0_LEGACY_ROWS.md: zeros, primes, Mackey–Glass, three-gap, Liouville, Lagrange, plus Maass CP1 (must not read GOE) and the Beatty √2 primes (irrational lines with exact heights). Each enters v2 fresh, with its v2 known answer committed first. Two candidate rows that came out of the geometry work: the prime-angle archives as a known-answer substrate: rigid at low frequency, near-Poisson higher up, with the crossover near K = N^½; the zigzag readout, which compares a substrate’s run lengths against Gauss–Kuzmin. Both are ideas to scope after H1, not yet commitments.
>
> [Will's own actions, recorded, not this session's:] Push ARSv2 and add the Forgejo remote as a backup, if that isn’t done yet. The merger at the H1 milestone: old main becomes a frozen legacy branch, and ARSv2’s history becomes main.
>
> Scope reminder: H1 is Allen only, because the pvc-11 timing is still unverified.

**Operational reading** (written before any run it governs):
1. **D22 ordering.** The D21 calibrations did **not** randomise the order. `g2_lock_d21.py` draws every λ̂_LOO
   calibration train from `sched_train` on session 754312389's actual table (`Ng.schedule(SESSION)`). Only the
   unit's preferred orientation and the spikes are random. The permuted copies existed only in the D21
   diagnostic's trial-scaling part (c), at k > 1.
   - So the 0.086 spread between the two D21 calibrations is **not** an order effect. It is sampling noise of a
     q99 from 1,000 replicates: about 1.8 SD under the bootstrap SD of 0.034.
   - No across-order spread is owed. D22 keeps the actual order.
2. **D22/D23 power check.** P(PASS | instrument exactly right) is simulated for the committed structure in two
   cases, and both must be ≥ 0.99 before the gate is committed:
   - every family exchangeable;
   - one family dominating the threshold, the realistic case after D21's INTRINSIC finding.
   - It is a shared module (`gates/power.py`), so later gates reuse it (D23).
3. **D24's "2×".** Stationary gates double the train length (N, or the trial count for the synthetic G2 rate
   negative, whose protocol is synthetic and not fixed). Schedule gates double the replicates at the fixed Allen
   protocol. The doubled-presentation reading (D21 diagnostic part (c)) is descriptive only.
4. **Will's own actions** (push, Forgejo remote, merger) are recorded here, not done by this session.
5. **34d note** filed as `inputs/handover/ARSV2_LEDGER_NOTE_34D.md` (from the specarith worktree at commit
   099c348b). Its three requests are handled under D24's sweep.

## 2026-10-28 (later): D25 (stationary battery successor); D21 annotation; G0 sweep rows; 82fac631

Filed verbatim:

> D25: G2-lock stationary battery successor. Post hoc, fresh seeds.
> Adopt the compliant design: q99.5, with 2,000 calibration and 4,000 validation replicates per negative. Confirm its simulated pass probability when exactly right (≥ 0.95 under D23; you report 0.999).
> The old battery's PASS is filed as passed under the old design and superseded by D25. Note that the old design's pass probability when exactly right was 0.62–0.80.
> New stationary c* → re-run the G4 stationary cells under it. Report the sensitivity cost of q99.5 against q99 on the same trains, as for the schedule cells.
> Then run the battery and the G4-stationary 2× checks under D25.
> D21 FAIL annotation: realistic pass probability 0.43, so the FAIL carries little information. It stays filed.
> G0 rows hit by the sweep:
> the six convergence rows count only once their 1× and 2× results both come from the fixed code;
> G0.zeta-rigidity's PASS is suspended until a real planted-effect witness is built and run.
> Ledger: correct 82fac631's entry from "fix" to "34d-type defect".
> Then: §7 closed → seal → H1 rule → H1 on Allen. Nothing pushed without Will.

**Operational reading** (ENGINE_V2_SPEC D25, written before any D25 run):
1. Battery: `g2_lock.py --d25` (gate G2.lock.D25).
   - Stationary negatives as D15 (N = 2×10⁴).
   - Per negative: 2,000 calibration (base 20261045) and 4,000 validation (base 20261046).
   - c\* = the max over negatives of q99.5. Pass ≤ 1.5% with Wilson 99% ≤ 0.02 per negative.
   - The q99 c\* of the same calibration values is reported, for the sensitivity comparison.
2. G4 stationary cells: `g4_family.py --d25` (gate G4.family.D25; base 20261047).
   - Each replicate stores m_f0, so detection is read at the D25 threshold and at the same calibration's q99
     threshold, on the same trains.
3. 2×: both with `--x2` (N = 4×10⁴; bases +1000), compared by `gates/convergence.py`.
4. The six G0 convergence rows are re-run at 1× **and** 2× with the fixed code, in the same environment (spot's
   venv_arsv2), and only that pair counts.
5. G0.zeta-rigidity gets a planted-effect witness, committed before it runs:
   - 2% of the zeros deleted at random (seeded) from the same list;
   - it must fail the rigidity criterion, and it must also fail the A3 completeness check.
   - Its PASS stays suspended until that witness has run at 1× and 2× and failed as required.
6. 82fac631: the sweep's catalogue entry is corrected through a committed correction record, so the original
   classification stays visible, and the correction is carried into the ledger note.

## 2026-10-28 (morning): D26 (G0.Fibonacci), D27 (G0.lock), D28 (sweep fixes and dispositions)

Filed verbatim:

> D26 to D28.
> D26, G0.Fibonacci (post hoc).
> Enlarge the reference model under a convergence rule committed before running: include every module point whose exact amplitude exceeds the detection floor, and check that the reference agrees at size M and 2M.
> For f = 0.722: test whether it is a module point whose exact amplitude matches the reading. If yes, attribute it to truncation. If no, the VOID stands; investigate it as leakage or an engine artifact and report.
> Re-grade at 1× and 2×.
> D27, G0.lock. Re-grade at family level (the D18 rule) at both 1× and 2×; post hoc, labelled. Record that the argmax moved from 1/3 at 1× to the harmonic 2/3 at 2×, as evidence that fundamental naming is unstable.
> D28, the sweep.
> Fix A5, A7, B1 and B2 now and flip their xfails.
> A6: determine whether H1 reads segmented trains with the lattice/REJECT template in its verdict. If yes, fix it and re-run the affected gates before the seal. If no, relabel its output NOT_EVALUATED and record it as a known limitation. "Silent" may not be reported for an uncomputed state either way.
> C1–C4: a recorded disposition for each, stating whether it touches H1, before the seal.
> Known limitation to record: under q99.5, weak κ = 1 locks at 1/3 don't reach 50% detection by ε = 0.2; 2/5 is unreadable.
> Then: the pending pairs agree → §7 closes → seal → H1 rule (N_min = 4,000) → H1 on Allen. Nothing pushed without Will.

## 2026-10-28 (later): D29 (G0.Fibonacci successor)

Filed verbatim:

> D29: G0.Fibonacci successor. Post hoc, committed before running.
> Graded (both 1× and 2×): predicted strong peaks are detected.
> Take the module points whose exact amplitude is ≥ 10× the detection floor.
> Each must be detected within one resolution width, with amplitude within a tolerance stated in advance.
> First, show that this subset’s reference changes by < 2% between M and 2M; it should, since the sub-floor sum can’t move these peaks.
> Descriptive: whether every detected maximum is explained.
> Run the lowered-floor study at floor/10, floor/100 and floor/1000, reporting the M-against-2M change at each, then stop.
> Record 0.722 as explained by a coherent sum of ten sub-floor points (ratio 1.008), with the note that the single-point test design was wrong for a dense module.
> False-positive control for the engine rests on G2’s negatives, not this row.
> Labels: the D26 result stays filed as NOT_CONVERGED. G0.Fibonacci’s VOID lifts only if part 1 passes at both sizes.
> Continue with the pending pairs. Then §7 → seal → H1 rule → H1 on Allen.

**Operational reading** (ENGINE_V2_SPEC D29, written before the run):
- Detection floor = the measured background median `med`, with height scale H = S(k0)/I0, as in D26.
- Strong set = every exactly enumerated module point with H·I ≥ 10·med.
- The **tolerance stated in advance** is D3's window: measured S at the detected maximum / the coherent prediction there
  (M reference) ∈ [0.8, 1.25].
- **Pre-check:** at every strong point's nearest grid point, the coherent prediction from M (floor med) and from 2M
  (the D26 doubling) differ by < 2%. Otherwise part 1 is NOT_CONVERGED.
- **Part 1 passes** iff the pre-check holds and every strong point has a measured local maximum within W_res whose
  ratio is in the window.
- **Part 2 (descriptive):** D3's unexplained maxima against the M reference.
- **Part 3:** floors med/10, med/100 and med/1000, reporting the M-against-2M max relative change at the candidate maxima
  (S > 10·med), coherent sums evaluated at those frequencies only.
- The Sturmian witness is unchanged (its peak test must fail).

## 2026-10-28 (afternoon): D30 (G0.Fibonacci final successor) — plan committed; work paused

Filed verbatim:

> D30: G0.Fibonacci, final successor. Post hoc, committed before re-grading.
>
> Strong set: module points with amplitude ≥ 10× the detection floor, clipped to the open interior of the measured grid. Saved lesson: clip known-answer targets to what the detector can report.
> Reference: built down to floor/1000, the level where the descriptive study converged below 2% at both sizes (0.65% and 1.6%). Re-confirm the < 2% M-against-2M change for the strong-set reference before grading.
> Amplitude tolerance: state that it exceeds the reference uncertainty plus measurement noise. Widen it now, with the reason recorded, if it doesn’t.
> Grade at 1× and 2×; the VOID lifts only if both pass.
> Fallback, committed now: if D30 doesn’t lift the VOID, G0.Fibonacci is recorded as an unresolved known limitation (quasicrystal pure-point readout uncertified). The seal proceeds without it, provided H1’s verdict doesn’t rest on quasicrystal or LATTICE templates and any such class in H1 output is labelled uncertified.
> Continue with the pending pairs. Then §7 → seal → H1 rule → H1 on Allen.

Will: "Commit this as the next step plan, but we'll pause here until later." No D30 code is written or run yet.

## 2026-10-29: H1 answers (Will), committed before A0b, A1, A2

Filed verbatim:

> H1 answers (commit before A0b, A1, A2):
> 0. Order: state the spec-seal tag and the H1-rule commit, and confirm both precede 804f3bc.
>
> Segmented lattice: labels read NOT_EVALUATED (D28), fixed before A2. Add to the H1 rule: H1’s verdict may not rest on LATTICE/REJECT templates at Allen segment lengths.
> A1 scale:
> Characterise the ≈ 0.95 offset on synthetic Poisson and gamma trains with the PSTH unfold before A1 reads.
> Run A1 literal (primary) and renormalised to unit mean (declared diagnostic).
> Attribution: literal blames unfolding and renormalised doesn’t → “unfolding: scale normalisation”.
> Units: the legacy ≥ 20 governs the v1/v2 comparison (data held fixed); ≥ 5 is a descriptive sensitivity arm. If the committed rule says ≥ 5, record the change as a labelled post-hoc amendment. N_min = 4,000 in both.
> A2 calibration: 2,000 calibration / 4,000 validation, D23 pass probability ≥ 0.95 checked before A2 computes, new seed base, committed now.
> Protocol-line accessor: read-only; test that outputs are byte-identical with and without it.
> If A0 fails, stop and write the attribution record as planned. Nothing pushed without Will.

**0. Order (verified with `git merge-base --is-ancestor`):**
- The spec-seal tag `engine-v2-seal` points to `4a409cf` (gates/SEAL.json, 2026-10-29 01:18:42), on top of `3805981`
  (spec marked SEALED, 01:18:41).
- The H1 rule commit is `ddd0145` (01:19:06).
- All three precede the pipeline build `804f3bc` (01:41:57), and the seal precedes the rule.

## 2026-10-29: A2 calibration design (Will), committed before A2 computes

Filed verbatim:

> A2 calibration design. Commit before A2 computes.
> Measure the real per-replicate time first and report the projected total.
> If the total is ≤ 500 CPU-h: per-unit calibration as planned (2,000 + 4,000 per template).
> Otherwise, a shared design:
> One calibration per session × stratum, with strata committed now: event-count bins (for example quartiles over N_min-qualified units) × modulation-depth bins. The calibration trains use the session's actual stimulus order (D22).
> Validation subset: about 10% of units (at least 2 per session), seeded and committed, get full per-unit calibrations. The shared c* must agree with each subset unit's own within 2 × its calibration SE.
> If more than 10% of the subset fails, split the failing strata once. If they still fail, those strata go to per-unit calibration.
> Check the D23 pass probability (≥ 0.95) for the shared design before running.
> Report the chosen design, its cost and the validation-subset results before A2 reads.
> The RQ1-c read on spot (~75 core-h) keeps its place in the queue. Nothing pushed without Will.

**Operational reading:**
- The per-replicate time is measured by the build agent (Amendment-1 task item 4) on an Allen-like synthetic
  structure. The projected total is that time × 18,000 × the number of N_min-qualified units.
- Counting the qualified units reads per-unit event counts from the real data. That is allowed under the committed
  rule; it is A2's own selection step.
- The chosen design is written into H1 Amendment 2 and committed before any A2 compute.
- A2 reads nothing until Will has the report.

## 2026-10-29 (morning): H1 decisions (Will)

Filed verbatim:

> H1 decisions:
>
> Ledger: H1 → “not supported”. Wording: “legacy ρ = +0.363 reproduces exactly (A0, 939/939); mostly data handling (A0b +0.083 without stitched spacings or stride); does not survive the PSTH unfold (A1 −0.267, A1r −0.089). Sign under the unfold not interpreted: the unfold does not track the 15 Hz modulation.”
> A2:
> Use the per-segment template construction. The equivalence check is committed and run before any A2 read, with criteria stated in advance.
> If the check fails: exact construction on a stratified, seeded subset of units (strata by session × event count × modulation depth), sized to ≤ 400 CPU-h. A2 is a report; no full-cost fallback.
> D23 pass-probability check as before.
> Mechanistic report after A2: for each unit or stratum, report bursts (broad low-f), oscillation (peaks), protocol lines (named) and locking (contrast at rationals, family-level per D18). LATTICE/REJECT are not evaluated at these segment lengths.
> Nothing pushed without Will. The merger waits for him.

## 2026-10-29: A2 budget (Will)

Filed verbatim:

> A2 budget: 4 strata per session (~610 CPU-h), on the workstation, char and spot.
>
> Strata: committed now (for example event-count halves × modulation-depth halves per session), calibrated on the session’s actual stimulus order (D22).
> Validation subset as in the shared design: about 10% of units (≥ 2 per session), seeded and committed, with full per-unit calibration. The shared c* must agree with each subset unit’s own within 2 × its calibration SE. Over 10% failing → split those strata once; still failing → per-unit for those strata.
> D23 pass-probability check (≥ 0.95) for this design before A2 runs.
> Cost model and first-wave rule apply. Spot’s per-process slowdown is known (2.2× at 48 processes); size the worker count to match.
> A2 reads under the readout rules already committed in the H1 rule (locking at family level per D18; LATTICE/REJECT not evaluated). Then the mechanistic report.
> Nothing pushed without Will.

## 2026-10-30 (night): A2 rulings (Will)

Filed verbatim:

> Agreement criterion: |c_shared − c_unit| ≤ 3 × SE of the difference (combining both calibrations’ SEs). Note that the earlier 2 × unit-SE rule had P(pass) ≈ 0 when exactly right (a D23 failure in the design brief).
> Power: plant known threshold shifts in the subset units and report the smallest mismatch the criterion detects at ≥ 90%. Commit this before A2 reads.
>
> f_lo: the stratum maximum, confirmed for all calibrated (gated) readouts.
> Descriptive per-unit spectra go down to each unit’s own floor, labelled “uncalibrated below the stratum f_lo”.
> Report the band lost per unit. If more than a quarter of units lose more than a factor of 2 in low-frequency band, split those strata by floor once, before reading.
>
> Compute: OK we're going to set a timer for every 30 minutes until 8:30am. We'll do plan #2 where you keep it extremely low at first (it's in heavy use) but watch and see when the current jobs ease up. If you see they've eased, set a separate 5 minute timer and if it's still clear it's all yours. Should happen in the next few hours.

## 2026-10-30: A2 option (b), the verdict-level equivalence check (Will)

Filed verbatim:

> A2: option (b), the verdict-level equivalence check. Synthetic only, committed before running.
>
> Data: each subset unit’s existing validation replicates (schedule-locked synthetic trains). Use no real spikes; doing so would be part of A2’s read.
> Statistics: for each replicate, the distance to GUE and the verdict class under the unit’s own calibration and under its stratum’s.
> Criteria (fixed now):
> verdict-class agreement ≥ 98% per subset unit;
> the median absolute difference in distance ≤ 0.25 of the median distance from the decision boundary.
> Power: plant per-bin variance mismatches of known size (for example 5%, 10%, 20%). Report the smallest mismatch that flips ≥ 5% of verdicts, and confirm the check detects that size at ≥ 90%. Check the D23 pass probability when exactly right (≥ 0.95).
> If it passes, read A2 with the shared calibrations. If it fails, report it; affected strata go to per-unit calibration for the verdict statistic only.
> Record the radius-check limit: it resolves mismatches of only 15–20%, and it governs descriptive labels only.
> Nothing pushed without Will.

**Operational reading:**
- "Validation replicates" are each subset unit's existing 4,000 × 3 template validation trains: per-segment Poisson,
  GOE and GUE on the unit's own segment structure, in the session's actual stimulus order. Their binned S is
  already in the calibration chunks. No real spikes are read.
- Both calibrations use the same (stratum-f_lo) bins.
- The verdict class is the D18 label from decide() with the lattice NOT_EVALUATED, as in A2.
- The decision boundary for d_GUE is the GUE acceptance radius, so "distance from the boundary" is |d_GUE − r_GUE|.
- **The radius-check limit is recorded:** the c\* agreement check resolves mismatches of only about 15–20%, and it
  governs descriptive labels only.

## 2026-10-30: A2 labels, the count-clause lesson, the mechanistic report (Will)

Filed verbatim:

> Labels:
> A2 = UNPOWERED (3 governing sessions; CI width ≈ 0.53; on the same 3 sessions A1 can’t be distinguished from 0 either).
> H1 ledger: “not supported”, resting on A1; A2 adds no evidence either way.
> Rule lesson (record for future rules; this rule is not amended): count clauses are proportional, carry a power precondition, and get the D23 pass-probability check. The fixed “≥ 9 sessions” clause had pass probability 0 at 3 readable sessions.
> Record as a descriptive finding: 221/221 readable units are rejected by every v2 template, so no class template describes these units at these lengths. The −0.43 partial correlation controlling for stimulus rate variance stays uninterpreted.
> Record the power limit: 717/939 units are below N_min; future neural reads need longer recordings or a committed pooling design.
> Mechanistic report: go, with detector thresholds committed and the D23 check passed before computing. Locking at family level (D18); LATTICE/REJECT not evaluated.
>
> Plan but hold off for now as we're using spot. Char is available.

**Operational reading:**
- "UNPOWERED" is the A2 arm's label in REREAD_FINDINGS and the ledger reason. The committed result files are not
  edited; they keep holds = false, and the label sits above them.
- The rule lesson binds every rule written from now on (see "Standing lesson for future rules" in
  REREAD_FINDINGS.md). H1_RULE.md is not amended.
- The mechanistic report is designed and committed as a plan (`reread/H1_MECH_PLAN.md`). Nothing computes, and no
  calibration runs, until Will releases compute. The D23 pass probabilities of its structures are simulated now: a
  few seconds of `gates/power.py` on the workstation.

## 2026-10-31: mechanistic report decisions (Will)

Filed verbatim:

> Mechanistic report decisions:
>
> Units: the 221 readable only.
> Seeds: fresh for the F1/F2 baselines.
> Locking: 24 calibration groups (session × event count).
> Gamma: a display-only uncalibrated full-frequency spectrum, if it costs ≤ ~5 CPU-h. Each figure is labelled “uncalibrated, not read for any verdict”. Otherwise skip it.
> Run now on spot and char. Measure locking’s per-read time in the first wave; the cost model and first-wave rule apply. Coexist with GEO1’s small Peter-seal job on spot, sizing workers to the free cores.
> Double read and cmp as usual, with timings in a sidecar (§9.F). Nothing pushed without Will.
>
> Spot is very busy atm so actually it would be best to use this machine and char.

**Operational reading:**
- Compute runs on the workstation and char only. Spot is not used, so GEO1's spot job is untouched.
- The rule is `reread/H1_MECH_RULE.md`: the plan (37d6973) with these choices filed. One addition is flagged in it, a
  member check of the shared nulls, made before any compute.

## 2026-11-04: seal timestamps and the pre-read checklist (Will)
> Going forward: the standing OTS rule applies to every ARSv2 seal, and the pre-read checklist checks for a receipt.

> Disclosure for the earlier H1 reads (A0, A0b, A1, A2): add to each report and to OPEN_LEADS, and carry it into the
> Zenodo record: “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on
> local git history only.” No verdict changes.

**Operational reading:**
- Every ARSv2 seal gets a tag, and a stamp manifest (the tag object, its commit and every pinned file's sha256) under
  `reread/timestamps/` or the arm's own `timestamps/`. It is stamped with OpenTimestamps at seal time, and the `.ots`
  receipt is committed.
- No read of sealed data until the receipt is upgraded and its Bitcoin attestation is verified on two explorers
  (blockstream.info and mempool.space). The verify record, with the block height, is committed first. Calendar
  submission alone is not enough.
- The pre-read checklist (`runs/preread_check.py` for H1 mech) refuses without a receipt and a passing verify
  record. It also checks the read code against the seal, the §9.F dry run and the store backup.
- The read report states the seal commit and its git date, and the block height and date of the external timestamp.
- Earlier H1 reads (A0, A0b, A1, A2) carry the disclosure above: `reread/REREAD_FINDINGS.md`, `OPEN_LEADS.md` item 3,
  `ZENODO_RECORD_NOTES.md`.

## 2026-11-05: Zenodo version, title, licence headers (Will)
- **Zenodo.** ARSv2 goes in as a new version of the legacy ARS record (concept 10.5281/zenodo.23074108), published
  after the merger.
  - The record is linked through the Zenodo GitHub integration. Exactly one GitHub release is made, after the merger,
    with `.zenodo.json` final on `main`. Will checks the integration toggle first.
  - The version notes state that v1 results are provenance, not v2 passes.
- **Title** (the legacy record's, exactly): “ARS — Arithmetic Resonance Spectrograph”. Licence `AGPL-3.0-or-later`
  (Zenodo `agpl-3.0-or-later`), creator `combust`, in `.zenodo.json`, `CITATION.cff` and the README. LICENSE kept
  (9a86f64).
- **SPDX headers.** Never on sealed or hashed files (a header changes the hash). Add
  `SPDX-License-Identifier: AGPL-3.0-or-later` to new files and to non-hashed files from now on.
- **Product names.** Word-level mentions in non-sealed, non-record files are reworded ("what the monitor watches";
  a generic trailer regex). Path and tmux strings stay in logs, records and sealed files. The merger session may
  rewrite non-sealed, non-record files only.

## 2026-11-11: pvc-11 power check: no statistic reaches registered power; the 10-20 ruling stands (Will's 11-09 rule)
- **Will's conditional ruling (2026-11-09):** "If none reaches the registered power, the 10-20 ruling stands and
  pvc-11 work stops there."
- **Outcome** (`reread/pvc11/POWER_CHECK_RESULT.md`; criterion `bb8a465`, run `b11558c`): none of d_GUE, P or B
  reaches it. pvc-11 work stops: no hash pins, no loader, no Stage 1.
- **For Will's review (no action taken).** The failed clauses are construction defects:
  - EXPLAINED is unreachable under the brief's covariates (rate variance ≡ OSI, Spearman +1.000).
  - The shuffled ceiling was set at the rule's nominal rate.
  - d_GUE detects the planted structure at power 1.000 in both directions.
  - Any successor is a new registration and Will's call.

## 2026-11-11: H1 closed; pvc-11 "stopped: criterion defect"; reopen conditions (Will)
- **pvc-11.** The stop stands, with no re-scoring. Recorded as **"stopped: criterion defect"**:
  1. EXPLAINED BY RATE is unreachable under the brief's covariates (rate variance across conditions is collinear with
     tuning, Spearman +1.000);
  2. the shuffled false-positive ceiling sat at the rule's nominal rate.

  Recorded separately: **d_GUE's sensitivity to the planted structure was 1.000 with no wrong signs.** The 10-20
  ruling is unchanged.
- **Allen.** H1 is closed as **"not supported; the per-condition sign is reproduced by rate-only surrogates
  (post-hoc)"**, with the surrogate-bias caveat kept beside it. No fresh-session download.
- **Reopen conditions for H1, all three required:**
  - (a) a rate-only surrogate validated on planted rate-only cells under the same unfold, within a stated tolerance;
  - (b) a criterion with no covariate collinear with tuning, where "explained by rate" is decided by surrogate
    equivalence;
  - (c) false-positive ceilings set from a simulated null.
- **Zoo item, cost estimate first:** a known-answer test that the rate-only surrogate of a synthetic rate-only cell
  reproduces that cell's statistic, with a witness that must fail. The estimate is
  `gates/ZOO_ITEM_RATE_SURROGATE_COST.md` (about 130 worker-h, about 3.5 h on spot). Not built.
- **Ledger row (legacy H1 claim):** legacy values withdrawn as evidence (band-invariant engine); Allen not supported;
  pvc-11 unread under v2. Flags `pvc11_stopped_criterion_defect` and `rate_surrogate_unvalidated`.

## 2026-11-14: two ARSv2 rulings (Will, verbatim; filed in the specarith session's PH2_DECISIONS, forwarded here 2026-11-21)
> ARSv2: zoo surrogate validity test (with the refractory variant) comes before any pvc-11 successor. A2 agree_min: leave as coded, record as inert.

- **Zoo item** (`gates/ZOO_ITEM_RATE_SURROGATE_COST.md`): its scope now includes the S-psth-refr variant. It is a
  precondition for any pvc-11 successor, as well as H1 reopen condition (a).
- **A2 `agree_min`:** left as coded and recorded as inert. As an absolute count (≥ 9 sessions) it had pass
  probability 0 at A2's 3 governing sessions (REREAD_FINDINGS, "Standing lesson"). No amendment is made.

## 2026-11-22: zoo rate-surrogate test, result (for Will; no ruling taken)
`gates/results/zoo_rate_surrogate/RESULT.md` (gate `b833976`).
- **Allen / A1:** S-psth and S-psth-refr are NOT VALIDATED, so H1 reopen condition (a) is not met.
- **pvc:** S-psth is VALIDATED for P and UNDERPOWERED for d_GUE and B (EXACT 0.72 and 0.69); S-psth-refr is VALIDATED
  for P and NOT VALIDATED for d_GUE and B.
- Every witness failed, so every cell could fire.
- **Process miss:** the precommit null used surrogate draws as the exchangeable stand-in, which understated the null
  spread. The in-gate EXACT arm caught it.

## 2026-11-23: zoo test accepted; H1 record; pvc route (a)–(d); TOOLKIT (Will)
- **Zoo test:** accepted (a1f8c65).
- **H1 stays closed.** Recorded verbatim:
  > "The rate-only surrogate is biased on A1's statistic (KS −3.3 within-cell SD, OSI correlation 0.11 more negative),
  > larger than the post-hoc real-versus-surrogate gap of 0.074. So the post-hoc comparison is uninformative. Reopen
  > condition (a) is not met. Descriptive: rate-only synthetic cells give Spearman(OSI, KS_A1) = −0.41 from the true
  > process. A1's negative sign is therefore no evidence of structure. It isn't directly comparable to the real
  > per-session partial −0.267."

  The other reopen conditions are unchanged. No new surrogate is built for H1 unless a separate question needs one.
- **pvc route:**
  - (a) P is validated and usable for both surrogates.
  - (b) d_GUE and B under S-psth are UNDERPOWERED. Rerun the zoo with enough exact draws and cells for the exactness
    check to reach its bar, sized from a power simulation on independent exact draws. The simulation and the sizing
    are committed before the run; the rule is unchanged.
  - (c) The refractory variant is NOT VALIDATED and not usable. The dead-time estimator is tested on zoo cells with a
    known dead time and its bias reported: method committed first, descriptive.
  - (d) The pvc-11 inputs that depend on (b) or (c) wait; anything resting on P alone may proceed. See
    `reread/pvc11/ZOO_DEPENDENCIES.md`.
- **TOOLKIT §9.G addition** (specarith `ce244d72`): "Pre-commit power and exactness simulations must use independent
  draws from the true process, not surrogate draws. Surrogates of one unit share its fitted parameters and understate
  the variance."
- Will does all pushes.

## 2026-11-24: zoo rerun b result (for Will; no ruling taken)
`gates/results/zoo_rate_surrogate_b/RESULT.md`.
- **Result:** pvc S-psth is **VALIDATED for log d_GUE, B and P** at N = 3000, M = 10 (sizes from SIZING.json, committed
  before the run; rule unchanged; fresh seeds).
- **Checks:** EXACT is 1.00 on all three, and both witnesses fail.
- **What waits on you:** whether this releases the (b)-dependent pvc-11 inputs (`reread/pvc11/ZOO_DEPENDENCIES.md`).
  S-psth-refr, the U-global reads and the Allen route are unchanged.

## 2026-12-01 rulings (Will; delivered 2026-12-24 via the merger brief)
- **U-global zoo validation comes before any pvc-11 successor rule.** The zoo tested U-cond only
  (`reread/pvc11/ZOO_DEPENDENCIES.md`, "Not covered by the zoo").
- **A2's `agree_min` = 9 stays as coded, inert.** This reconfirms the 2026-11-14 ruling.
- **The pvc-11 release stays pending.** It is answered after the merger, on the new main.

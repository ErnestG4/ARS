# Next steps (paused 2026-10-28 afternoon, Will) — resume here

## State at the pause (HEAD after this commit; nothing pushed)
- **§7 pairs AGREE (15):**
  - G0: Poisson, picket, circle, zeta-rigidity, Fibonacci-rigidity, lock.D27 (family level);
  - G1, G1b;
  - G2.class.fresh, G2.rate.row (1× is the A6 re-run; the 2× A6 re-run is pending on char);
  - G2.lock.D25, G2.lock.D22, G4.sched.D22.
- **VOID:** G0.Fibonacci (D26 NOT_CONVERGED; D29 had a band-edge construction miss at 1× and a 2.89% 2× pre-check).
  D30 below is the final successor. G0.lock is superseded by D27 (AGREE).
- **Still running when paused** (they finish on their own; collect, commit and run `gates/convergence.py`):
  - spot (`ssh spot`, tmux `claude`; venv `~/tmp/claude/venv_arsv2`; code `~/tmp/claude/ARSv2`):
    - G4.family.D25 at 2× (window `arsv2_d25b`);
    - G0.jitter at 2× (window `arsv2_g0x2`);
    - the A6 N_min rate re-run (window `arsv2_a6`; its non-rate chunks came from the workstation — record the mixed
      environment).
  - char (tmux `claude:a6rate`): the A6 G2.rate.row 2× re-run.
  - Workstation: G3.regression at 2× (single-threaded GUE calibration, slow; PID found with
    `pgrep -f "^/home/combust/fmexplorer/bin/python3 g3_regression.py --x2"`).

## D30 (Will 2026-10-28) — to implement, commit, then run
1. **Strong set:** module points with H·I ≥ 10 × floor (floor = background median), **clipped to the open interior of
   the measured grid** (k > fg[0] + W and k < fg[-1] − W). Saved lesson: reference-set-inside-detectable-region.
2. **Reference:** built down to floor/1000, where the D29 study converged at 0.65% (1×) and 1.6% (2×). Before
   grading, re-confirm that the strong-set reference changes by < 2% between M and 2M at that floor.
3. **Amplitude tolerance:** show that the window (currently [0.8, 1.25]) exceeds the reference uncertainty (the
   M → 2M change at the strong points) plus the measurement noise (the χ²₂ₖ/2K spread of a multitaper S estimate at
   K = 5: about ±0.45 at 1σ per point, less at peaks dominated by the coherent line). **Widen it now, with the
   reason recorded, if it does not.** This is a pre-commit computation, written into the spec before grading.
4. Grade at 1× and 2×. The VOID lifts only if both pass.
5. **Fallback (committed now):** if D30 does not lift the VOID, G0.Fibonacci is recorded as an **unresolved known
   limitation** (quasicrystal pure-point readout uncertified). The seal proceeds without it, provided:
   - H1's verdict does not rest on quasicrystal or LATTICE templates. H1's arm A2 uses the D18 class label (Poisson /
     GOE / GUE / LATTICE / REJECT) on PSTH-segmented spacings; check before the seal that its decision rule does not
     depend on a LATTICE label;
   - any such class appearing in H1 output is labelled **uncertified**.

## Then
- The pending pairs AGREE → §7 closes → seal the spec → commit `reread/H1_RULE.draft.md` (N_min = 4,000 filled in;
  apply the D30 fallback's LATTICE labelling if the fallback is taken) → H1 on Allen only.
- H1 still needs its pipeline written (arms A0, A0b, A1, A2; A0 reproduction gate first).

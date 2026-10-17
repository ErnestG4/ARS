# Engine v2 gates: status (synthetic data only; spec not sealed)

Spec: `ENGINE_V2_SPEC.md`. D1 committed at `75cb3f9`, before any gate ran; amendments D2–D8 follow it.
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
| G1.units | **PASS** (D6) | D1 FAIL: the tolerance was below float64 propagation. ×1024 is bit-identical; ×1000 is within 1e−11. The legacy p-adic witness moves 228%. |
| G2 | **not run** | waits on D4 (where the locking readout runs) and on the stimulus tables (brief A5) |
| G3.regression | **PASS** | v1: 30 flat bands; clock and jittered clock read GUE. v2: clock LATTICE 200/200, GUE 198/200, Poisson 199/200, no false GUE. |
| G4 | **not run** | waits on D4 |

**Open design question (D4, proposed, not applied).** The local unfold is a random time warp on noisy trains.
Its displacement sd is ≈ 50 at T = 2·10⁴, independent of σ_u, and it erases phase-coherent lines. So the
locking readout must run in physical mode with an external-rate subtraction. Will's decision.

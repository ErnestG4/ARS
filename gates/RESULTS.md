# Engine v2 gates: status (synthetic data only; spec not sealed)

Spec: `ENGINE_V2_SPEC.md`. D1 committed at `75cb3f9`, before any gate ran; amendments D2–D17 follow it (D9–D13 are the specarith session's G1b/F22 entries; D14 is the locking-mode entry, renumbered from a second "D9").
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
| G1.units | **PASS** (D16) | D1 FAIL (tolerance); PASS under D6, again under D14 after a unit-dependent rounding fix in the contrast, and under D16 |
| G1b.origin | **PASS** (D16) | (a) translation holds on renewal, Fibonacci and GUE (worst 1.8e−10). (b) engine v2 has no position-anchored window or grid (inventory; recorded, not passed). The T22 witness splits in arm N. Three harness import fixes; no outcome had been written before them. |
| G0.lock (D14) | **PASS** | physical mode detects a 20% lock at 1/3 (C_h 3.78 vs q99 1.42); the background alone is not detected; unfolded mode refuses (D = 67.6, 22.5× allowed) |
| G0.zeta-rigidity / G0.Fibonacci-rigidity (D14) | **PASS** | smear 0.43 / 0.48 of allowed; the planted-lock witness is 45× |
| G2 class half | **FAIL** (D16), was FAIL (D1) | renewal REJECT 1,000/1,000; the PSTH rate negative never reads GUE/GOE; **Hawkes 0.5 reads Poisson 191/1,000** (D1: 971). Hawkes 0.8 is fixed by D16 (997/1,000 REJECT). Diagnostic: Hawkes 0.5 acceptance is 14.5% at N = 2,000 and 0% at 4,000 and 8,000, a power limit. **Will's call.** |
| G2 locking half | **PASS** (D15 stationary, D17 schedule) | c\* = 1.460, c\*_sched = 1.371; the D15 schedule arms failed because harmonics inherited protocol lines, fixed by D17. The legacy witness reads prime 3 at z = +7.97 on a protocol-only train. |
| G3.regression | **PASS** (D16) | clock LATTICE 200/200, GUE 199/200, Poisson 199/200 |
| G4 | running | D15/D17; restarted after a plant-span harness bug (the engine refused, fail-closed) |

**Resolved:** D4, applied as D14 (Will 2026-10-19).
**Open:** the G2 Hawkes power limit at N = 2,000 (above).

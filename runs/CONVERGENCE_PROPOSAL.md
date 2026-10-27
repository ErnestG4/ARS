# PROPOSAL (not applied; for Will): closing spec §7's convergence clause for G1–G4 before the seal

**The gap** (audit 5a0ce5d). §7 [S] requires every gate to report its estimate at the sealed size and at 2× the
size, and a gate whose outcome changes between the two is void. The G0 gates do this. Nine G1–G4 scripts instead
write `convergence_agrees=True` as a constant. So the clause is open for G1, G1b, G2, G3 and G4, and the seal waits on it.

**Proposed reading of "size"** (the quantity the gate's estimate depends on). "2×" means that size doubled, with
everything else fixed: replicate counts, pass rules, and fresh seed bases (20261034 onward, one per gate, committed
before running). The outcome must match: PASS stays PASS, and every FAIL row stays FAIL.

| gate | sealed size | 2× | est. cost, 12 workers (measured per-read times) |
|---|---|---|---|
| G1.units | the gate's input trains | each input at 2× events | minutes |
| G1b.origin | renewal, Fibonacci and GUE (2,500) inputs | 2× events each | minutes |
| G2 class (G2.class.fresh + the D21 rate row) | N = N_min = 4,000; rate row n_tr = 28 | N = 8,000; n_tr = 56 | ~1 h |
| G2 lock, stationary | N = 2×10⁴ | 4×10⁴ (12.6 s per read vs 3.2 s) | ~4.4 h |
| G2 lock, schedule (D21) | session 754312389 | the table ×2 (`tile_schedule(sc, 2)`, copy 1 with labels permuted; 10 s per read) | ~1.4 h |
| G3.regression | N = 2,000 | 4,000 | ~0.5 h |
| G4, stationary | N = 2×10⁴ | 4×10⁴ | ~4.2 h |
| G4, schedule (D21) | session 754312389 | the table ×2, with the D21 threshold calibrated at ×2 | ~1.8 h |

Total: about 14 h on the workstation's 12 workers, or roughly 3–4 h on spot (56 threads) when it is free.

**Two choices for Will.**
1. **Is "the schedule ×2" the right 2× for a protocol gate?** A real protocol cannot simply be lengthened. The
   tiled table (copy 0 real, copy 1 permuted) is the nearest thing that doubles the record and the trials while
   keeping the protocol's timing. The alternative is to treat the schedule gates' size as fixed by the protocol and
   apply §7 only to their stationary halves. That would be an amendment to §7.
2. **Where it runs:** spot when free, or the workstation over about two nights.

Until §7 is closed or amended, the spec stays unsealed, so the H1 rule is not committed and H1 does not run.

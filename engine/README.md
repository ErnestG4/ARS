# engine v2: which readout runs where

Normative text: `ENGINE_V2_SPEC.md`; the mode rules are in D14 and DECISIONS.md 2026-10-19.

| readout | mode | input | refused when |
|---|---|---|---|
| S(f) (`sf.structure_factor`) | either | sorted events; record and rate declared or defaulted | ties, unsorted input, non-finite values, phase-check error > 1e−9 cycles |
| Locking / arithmetic contrast (`contrast.contrast_profile`) | **physical** (default) | physical times, declared `f_base` and `f_max` | no `f_base` (read S on a dense physical grid instead; there is no Farey axis) |
| | unfolded | raw times, or a **deterministic** unfold (zeta smooth N, semicircle CDF) | a self-estimated unfold (local, PSTH); a train that fails the rigidity criterion (`rigidity.rigidity`) |
| Class templates (`verdict`) | unfolded | local unfold (σ_u = 50), or segment-averaged S under the PSTH unfold | acceptance radii not calibrated at the same N, unfold, K and segment structure |
| Protocol lines (`protocol.timing_lines`, D20) | physical | the stimulus timing table only (starts, stops, condition columns) | — (never reads spikes) |
| Short-range witness (⟨r̃⟩, NNS) | unfolded | same as the templates | never a verdict |

**Why the locking readout is physical.** A self-estimated unfold divides by a spacing mean estimated from the
same train. On a noisy train that is a random time warp whose displacement grows like √(ρt), whatever the
kernel width, and it erases phase-coherent lines. Rigid trains (bounded counting residual) are exempt by the
D14 criterion.

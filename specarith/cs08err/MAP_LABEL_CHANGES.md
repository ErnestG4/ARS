# Label changes for the CS08 errata packet (draft list; no doc is edited)

Will, 2026-11-14: "Labels come from 'One Torus, Many Shadows', not the Atlas. Keep MAP_LABEL_CHANGES.md as a list;
don't edit either doc." The earlier draft against the ARS Work Atlas is withdrawn.

**Source vocabulary.** The legend table of "One Torus, Many Shadows" (Claude Docs, read 2026-11-14, rev 118):
- Theorem: proved, with a citable source;
- Established: standard results or measurements, widely reproduced;
- Derived, unchecked: worked out here, not independently checked;
- Measured, registered: observed in a run with a pre-registered verdict;
- Measured: observed in a run whose registration the doc doesn't record;
- Observed, unregistered: seen in a run, with no sealed verdict;
- Hypothesis, Framing, Analogy.

In use, the doc also writes "✓ primary" for a source read in full, and "re-derived" beside a derivation.

**The gap.** The legend has nothing between "Derived, unchecked" and "Established". Brief B says a sign stays
"Derived, unchecked until the blind re-derivation and one other support agree", but does not name the label it moves
to. Items 1 and 2 need Will's choice.

## Changes (packet label → proposed label)

1. **E1, the corrected A* bracket: "ESTABLISHED (2/3)" → "Derived, re-derived".** The blind re-derivation and the
   definition-limit check agree, and an independent third party derives it too (the preprint, ✓ primary). This is not
   "Established" in the doc's sense, which needs "widely reproduced". Alternative: "Established", if Will counts three
   independent derivations as enough.
2. **E2, the corrected J₁₃ prime-sum sign: "NOT ESTABLISHED (Supported 1/3)" → "Derived, unchecked".** The blind
   re-derivation agrees, but no second support holds, so by brief B it stays here.
3. **"Supported (k/3)"** → not a label. Proposed: state the support count in the text beside the label.
4. **"Already corrected in X"** → not a label. Proposed: cite the source with "✓ primary", as the doc does.
5. **"Located (checked)"**, for a fact about the printed text → "✓ primary" (the PDF and source were read).
6. **"Search (negative)"** → not a label. Proposed: plain text naming what was searched.
7. **"Convention-dependent (C)"** → not used, so it is dropped.
8. **Each support's result:**
   - S1-E1, S1-E2 (blind re-derivations) → "Derived, re-derived";
   - S3-E1 (definition limit, rule committed before the run) → "Measured, registered";
   - S3-E2 (positivity, FAILED at ℓ = 30) → "Measured, registered" (FAIL);
   - S2-E2 (zero data; gate FAILED, underpowered, 1.42 SE < 3; no data read) → "Measured, registered" (FAIL,
     underpowered); the gate's numbers are model and CUE only;
   - S2-E1 (the divergent product, scoping numbers) → "Measured".
9. **Read after the fact:** the S3-E2 fractions at ℓ = 8–20 → "Observed, unregistered".
10. **The preprint's own claims** (Remarks 1–3, tests A–I) → "Derived, unchecked" (its derivations; ✓ primary). Only
    the parts our own supports reproduce are re-derived.
11. **E1 check script** (`cs08_e1_check.py`, quadrature of eq. (Aptheta)) → "Measured" (its rule was not registered
    before it ran).

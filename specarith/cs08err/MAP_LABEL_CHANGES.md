# Map-doc label changes for the CS08 errata packet (draft list; the map doc is not edited)

Will, 2026-11-14: "Map doc: draft the label changes as a list. Don't edit the doc."

**Which doc.** No map doc is in the repo. I take it to be the **ARS Work Atlas** (claude.ai artifact
7FKHDPrCKFGBGchaWhAG6s, state of play 27 Oct). Its status legend: sealed pass, sealed fail, void, stopped, in progress,
open lead, candidate, done, bannered. If another doc is meant, this list is re-keyed to it.

**The gap.** The Atlas labels arcs, not single claims. The packet's claim labels, which brief B and brief C also use
("Derived, unchecked"), are not in it.

## Packet labels → Atlas (proposed)

1. **Derived, unchecked** → no Atlas equivalent. Proposed: add it as a claim-level label.
2. **Supported (k/3)** → no equivalent. Proposed: add it, with k shown.
3. **ESTABLISHED** (≥ 2/3 with the blind re-derivation, and convention ruled out) → nearest is "done". Proposed: add
   it; "done" says nothing about evidence.
4. **NOT ESTABLISHED** (< 2/3; left out of the note) → nearest is "void". Proposed: add it. "Void" means a defective
   check, which is a different thing.
5. **Convention-dependent (C)** → no equivalent. Proposed: add it (unused so far).
6. **Already corrected in X** → no equivalent. Proposed: add it as a tag beside a status, not as a status.
7. **Located (checked)** and **Search (negative)** → facts, not statuses. Proposed: keep them out of the Atlas legend.
8. **Support outcomes** (holds / FAILED / not evaluated / degenerate) → map onto "sealed pass", "sealed fail", "stopped"
   and "void" only loosely, since no packet support was sealed. Proposed: show them inside the card, not as its status.

## Card changes the Atlas would need (proposed)

9. A new Specarith card **"CS08 errata packet"**, status **in progress**:
   - E1 (A* bracket) ESTABLISHED (2/3), already corrected in Monteiro de Carvalho 2026 (preprint);
   - E2 (J₁₃ prime-sum sign) NOT ESTABLISHED (Supported 1/3): S1 holds, S3 FAILED, S2 pending Will's cost decision.
10. The existing "n = 6 prediction" and "L6" cards are unaffected: both errata were already corrected in the repo's
    evaluators (SIGN_USES.md).

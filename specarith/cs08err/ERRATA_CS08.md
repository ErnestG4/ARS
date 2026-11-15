# Two signs in Conrey–Snaith (2008), §5: errata packet

J. B. Conrey, N. C. Snaith, "Correlations of eigenvalues and Riemann zeros", CNTP 2(3) (2008) 477–536,
doi:10.4310/CNTP.2008.v2.n3.a1; arXiv:0803.2795 (v1 is the only version). Prepared 2026-11-09. Nothing has been sent.
The labels are provisional (ERRATA_CS08_DESIGN.md, "Status labels"): no map doc was found. Details are in STEP1.md,
LIT_SEARCH.md and results/.

## E1. The bracket in A*: ESTABLISHED (2/3); already corrected in a preprint

- **Where.** arXiv v1 eqs. (206) p. 42 and (211) p. 43; journal eqs. (5.40) p. 532 and (5.45) p. 533. The same sign
  appears in both versions and in both copies. *Located (checked).*
- **Printed:** A* = Π_p [Z_p-ratio]·p^{−a₁−a₂−b₁−b₂}·(1 **+** T₁ **+** T₂). **Proposed:** (1 **−** T₁ **−** T₂), with
  T₁, T₂ (STEP1.md §2) and the prefactor unchanged.
- **Not a convention.** The printed form is inconsistent with the paper's own definition, eqs. (Azeta) and
  (Aptheta), under all 32 relabelings of the shifts (16 sign patterns, with and without swapping A and B).
- **S1, blind re-derivation: holds.**
  - A fresh agent was given only the paper's general-theory section and was not told which sign was in question.
    Its closed form was recorded (blind/e1/REPORT.md) before the comparison.
  - It equals the proposed factor to 3.8e-15 relative at all 18 (point, p) values, and differs from the printed
    factor by ≥ 36% (results/s1_e1_compare.json).
  - Isolation, audited from its transcript (results/blind_isolation_audit.json): 11 tool calls (Bash, Write), no web
    call, no path outside its own directory, no mention of the preprint or any URL. It ran 2026-11-09 22:29–22:35 UTC.
- **S2, zero data: degenerate, not counted.** The printed product has no finite value: log|Π_{p≤P}| = 26.6, 97.6,
  1095.9 and 7059.1 at P = 10², 10³, 10⁴ and 10⁵. The proposed product is 1.384 at every P.
- **S3, internal consistency: holds.**
  - By the definition, each local factor tends to 1. With the printed bracket it tends to 2p^{−Σ} − 1 instead, at
    3 points under the 32 relabelings (n = 96).
  - Printed: median distance from 1 ≥ 0.83 at p > 10⁹. Proposed: within 6.5e-14 of the definition
    (results/s3_e1.json).
- **Already corrected in:** L. Monteiro de Carvalho, "Two sign corrections in the explicit four-point correlation
  formula of Conrey and Snaith", Zenodo 10.5281/zenodo.23653491 (25 Oct 2026; not peer-reviewed). Its correction
  (C1) is this one. No erratum by the authors or the journal was found (Crossref, zbMATH, MR Lookup).
  *Search (negative).*
  - **Primary opened** 2026-11-14 (PDF sha256 4f1a9d5a…, 7 pp.). On E1 it derives the bracket by residues (Prop. 1).
    It shows the printed Euler product diverges (Rem. 1), and that the printed bracket breaks the reduction
    A*(−b₁,a₂,b₁,b₂) = A(a₂+b₂) used in the proof of Lemma 4, leaving a double pole that Theorem 9 excludes (Rem. 2).
    These are its claims; they are not counted as supports here.

## E2. The prime-sum sign in J*({a},{b₁,b₂,b₃}): NOT ESTABLISHED (Supported 1/3); left out of the note

- **Where.** arXiv v1 eq. (202) p. 41; journal eq. (5.36) p. 531. **Printed:** −Σ_p z_p(1+a+b₁)z_p(1+a+b₂)
  z_p(1+a+b₃) log⁴p / p^{3+3a+b₁+b₂+b₃}. **Proposed:** +Σ_p, with the rest unchanged. *Located (checked).*
- **Not a convention.** The printed form is inconsistent with the paper's definition (Theorem Jzeta) under its own
  conventions. J₁₃ misses it by exactly −2× this term, while J₁₁, J₁₂ and J₂₂ match it to 3.5e-16 (STEP1.md §4).
- **S1, blind re-derivation: holds.** The blind J equals the proposed form to 1.3e-12 relative and differs from the
  printed one by 1.8–5.2%. Its single prime sum is +Σ_p (results/s1_e2_compare.json).
- **S2, zero data: FAILED (underpowered)**, by the committed gate. No zero was read.
  - Rerun on 2026-11-14 (pueue 6248, limit 66 core-h): 10.2 core-h, 1.9 h wall, all stages rc 0. The first run
    (2026-11-09) had been stopped by the stop rule.
  - The best statistic, R-coinc⁺ at δ = 0.05, separates printed from corrected by 1.42 SE; the gate needs 3. The other
    eight are at 0.32–1.02 SE (results/s2_e2.json, from results/s2run/gate.json).
  - So the data cannot tell the two signs apart at this size. The planted-sign witness is not run, because the check
    is already declared to have no power.
- **S3, positivity: FAILED** (Will, 2026-11-14: no patch; failed unless the check itself is shown to be wrong).
  - The rule requires the printed minimum to be below −10·floor at every ℓ ∈ {12, 16, 20, 30}. At ℓ = 30 (floor
    1.85e-6) no finite grid point is below −1.85e-5 (results/s3_e2.json).
  - Known defects: 28 coincident grid points gave NaN; at ℓ = 16 and 20 the floor omits a NaN truncation term.
    Neither touches the ℓ = 30 failure on the finite points, so the check is not shown to be wrong.
  - **Failed to discriminate, not evidence against the plus sign.** At ℓ = 30 the corrected (plus-sign) form is
    ≥ −floor at every finite point. The failure is that the printed form did not go below −10·floor.
- The same preprint states this correction too, as its (C2), by a cumulant computation (Prop. 2). Its Remark 3 says the
  same computation gives the printed signs of Q in (192) and of −B₄ in (205).

## Deliverables

- **Note to the authors:** AUTHOR_NOTE.md (E1 only). Whether and when to send it is Will's decision.
- **E1 check script:** `cs08_e1_check.py` (Python + numpy, under a second), attached to the note. It evaluates the
  θ-integral of eq. (Aptheta) by quadrature: the corrected bracket matches to 4.5e-15 and the printed one misses by
  ≥ 5.5% (results/e1_check.json).
- **Support-2 script:** not produced. S2 for E1 is degenerate, and S2 for E2 failed its power gate, so no data
  were read.
- **Where each sign is used in this repo:** SIGN_USES.md.
- **Checker:** check_errata_packet.py.

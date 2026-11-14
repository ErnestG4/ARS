# Draft note to the authors (not sent; Will decides whether and when)

Scope: E1 only. E2 is NOT ESTABLISHED in this packet (ERRATA_CS08.md) and is left out.
Framed as confirming the preprint's correction (Will, 2026-11-14). The preprint is named because its primary was opened
(2026-11-14) and it bears on E1's sign (its C1, Prop. 1). Attachment: `cs08_e1_check.py` (results/e1_check.json).
The text of the note is between the two rules; check_errata_packet.py counts its words.

---

Dear Professors Conrey and Snaith,

A recent preprint by L. Monteiro de Carvalho (Zenodo, doi:10.5281/zenodo.23653491) proposes that the bracket in
A*(a₁,a₂,b₁,b₂) of "Correlations of eigenvalues and Riemann zeros" (CNTP 2 (2008); arXiv:0803.2795), printed as
(1 + T₁ + T₂) in eqs. (5.40) and (5.45) (arXiv (206), (211)), should read (1 − T₁ − T₂). We confirm this independently.
Evaluating your eqs. (Azeta) and (Aptheta) by quadrature, the Euler factor equals the minus form to 5·10⁻¹⁵ and tends
to 1; with the printed bracket it tends to 2p^{−a₁−a₂−b₁−b₂} − 1, so the product diverges. A separate re-derivation,
made without the preprint and without knowing which sign was in question, agrees. The attached script (Python and
numpy, under a second) reproduces the check.

Is this a known correction or a convention we have misread?

---

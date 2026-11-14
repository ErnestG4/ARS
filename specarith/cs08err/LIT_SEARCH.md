# CS08 errata packet, Step 1.3: existing corrections (literature agent, 2026-11-09)

A fresh-context agent with web access, briefed to report what each source prints, not to judge it. Its report is
condensed below. Every item it lists is kept, with its URLs.

**Verified here:**
- the Zenodo preprint's text, read in full from the downloaded PDF;
- the journal and v1 signs (STEP1.md).

The rest is the agent's statement.

## Result: already claimed in a third-party preprint; no author or journal erratum

**L. Monteiro de Carvalho**, "Two sign corrections in the explicit four-point correlation formula of Conrey and Snaith".
- The PDF is signed "Levi Monteiro" and dated 25 October 2026.
- Zenodo concept DOI 10.5281/zenodo.23653491, version 10.5281/zenodo.23653492 (v1, created 2026-10-26).
- CC-BY-4.0. Not peer-reviewed, not on arXiv.
- PDF sha256 4f1a9d5a…1a84, cached at `~/specarith_lit_cache/cs08err/monteiro2026_zenodo23653492.pdf` (not committed).

**Its two corrections are exactly E1 and E2 of this packet, with the same equation numbers:**
- **(C1)** In A*, v1 eqs. (206) and (211) (journal (5.40) and (5.45)), the bracket 1 + Y₁ + Y₂ should read 1 − Y₁ − Y₂.
  Its Y₁ and Y₂ are our T₁ and T₂.
- **(C2)** The first term of v1 eq. (202) (journal (5.36)) carries a plus sign.

**Its arguments** (labelled here as its claims; not re-checked unless stated):
- C1, by a residue computation from the definitions (its Prop. 1). This is the same route as our blind agent's S1-E1;
  the closed forms agree in structure.
- C2, from the cumulant structure H_{p,2} of the paper's Theorem 7 (its Prop. 2). This is a different route from
  check_ratios_j's finite-difference check of the definition.
- Its Remark 3: the same cumulant computation gives the printed signs of Q in (192) and of −B₄ in (205). The sign
  alternates with the number of factors −log p.
- **Internal-consistency arguments:**
  - the printed A* Euler product diverges (its Remark 1, the same as our S3-E1);
  - the reduction A*(−b₁, a₂, b₁, b₂) = A(a₂ + b₂) used in the proof of the paper's Lemma 4 fails with the printed
    bracket, so the four-point function acquires a double pole at a coincidence, which the paper's Theorem 9 excludes
    (its Remark 2, test G and test I).
- A three-prime model whose n-point function is computable exactly (via BK13). Its tests H and I report:
  - the corrected formula matches the model to 1.6e-15;
  - with the printed bracket the result misses by 0.038 to 0.47; with the printed (202) sign alone, by 1.6e-4 to 1.4e-3.
- B₄'s unmatched parenthesis, as in our CS08_ERRATUM §2.
- **Its own search** (§6): the arXiv record and the publisher page, 25 Oct 2026, with no erratum; "we did not search the
  literature that cites [CS08] systematically".
- Its code is attached on Zenodo. It was not downloaded or run here.

**Relation to this repo: not established.** This repo's errata were public first:
- CS08_ERRATUM §1–§3 in release v2026.10.11;
- §4 in v2026.10.12, on Zenodo.

The preprint does not cite them. Whether it is related to this repo, and how, is not known here and is not guessed.

## Versions, errata, restatements (the agent's report, condensed)

**Q1, versions.**
- arXiv has v1 only: 19 Mar 2008, 31 KB, submitted by Nina C. Snaith. `/abs/0803.2795v2` and `v3` return 404, and the
  API lists v1 only.
- No Comments or Journal-ref field. Report number AIM 2008-15; MSC 11M26, 15A52.
- The journal PDF (`specarith/ph2s/lit/CNTP.2008.v2.n3.a1.pdf`) prints the same signs as v1 at (5.36), (5.40) and (5.45).

**Q2, errata.**
- **Crossref** (api.crossref.org/works/10.4310/CNTP.2008.v2.n3.a1): `update-to`, `updated-by` and `relation` are empty.
- **zbMATH** Zbl 1169.11035: a review by R. Garunkštis, with no correction.
- **MathSciNet** MR2482941, reviewed by S. J. Miller. The review text is paywalled. MR Lookup found no erratum by Snaith;
  Conrey's MR941324 is unrelated.
- **CNTP page** (intlpress.com): 403. Project Euclid not checked. The authors' pages show nothing.
- *Search (negative).*

**Q3, later restatements of the ζ four-point terms.**
- **None found other than the preprint above.** Checked, with no restatement:
  - Conrey–Snaith, "In support of n-correlation" (arXiv:1212.5537v2, CMP 2014). Its §3 has random-matrix examples only,
    and it refers back to CS08.
  - Conrey–Snaith, "Triple correlation" (math/0610495).
  - Baluyot–Conrey–Irfan–Snaith (arXiv:2611.05000).
  - Bendel–Cahill–Conrey–Barraclough (arXiv:2610.32236).
  - Ye (arXiv:2611.02058). It has its own fourth cumulant, which is not a restatement.
  - Rodgers, Michigan Math. J. 74 (2024): leading order only.
  - Rodgers, UCLA thesis (2013).
  - Snaith, Milan J. Math. (2010).
  - Bogomolny–Keating (arXiv:1307.6012).
  - 32 further citing arXiv sources, text-searched for `\log^4 p`, `z_p(`, `A^*(a_1` and `1+a+b_1`. The patterns were
    validated on CS08 itself.
- **Not checked** (no free full text):
  - Farmer–Gonek–Lee–Lester, QJM 64 (2013), the most plausible;
  - Keating–Snaith, Oxford Handbook;
  - Keating, Les Houches 2017;
  - a deleted Zenodo record, 10.5281/zenodo.20001693.
- **Citation lists:** Semantic Scholar 45, OpenAlex 41. Neither lists the preprint, which was found by web search.

## Process incident (reported to Will)
The agent sent the user's email address as the `email=` parameter of five Unpaywall API calls, against the standing
instruction not to send it to unrelated services. It said so in its report. Nothing else was sent.

## Primary opened (2026-11-14)
The cached PDF (sha256 4f1a9d5a…, 7 pp.) was re-extracted in isolation and read in full. It bears on both signs:
- **E1 (its C1).** Prop. 1 derives the θ-integral by residues as p^{−σ}(1 − Y₁ − Y₂). Remark 1 shows that the printed
  Euler product diverges, with each factor tending to 2p^{−σ} − 1. Remark 2 shows that with the printed bracket the
  reduction A*(−b₁,a₂,b₁,b₂) = A(a₂+b₂) used in Lemma 4's proof fails, leaving a double pole that Theorem 9 excludes.
- **E2 (its C2).** Prop. 2 derives the S = T = ∅ cumulant as +Σ log⁴p Π 1/(p^{1+a+b_j} − 1). Remark 3 says the same
  computation reproduces the printed signs of Q in (192) and of −B₄ in (205).
- Its tests (A–I, three-prime model) were not run here. Its acknowledgements say AI agents assisted with the
  computations and drafting.

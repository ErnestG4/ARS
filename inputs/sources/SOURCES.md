# ARSv2 engine v2: primary sources for reference formulas

Fetched 2026-10-17 with `curl -L`, one file at a time. Text was extracted with pypdf
(`_tools/extract.py`, run as `/home/combust/fmexplorer/bin/python3 -I`). The extracted text is
in `_tools/*.txt`. No downloaded file was executed.

"Page" means the PDF page index of the saved copy. Where the printed page number differs, it
is given too. Quotations are transcribed from the pypdf text layer and the math is re-set in
plain text. Typeset overlines (ensemble-average bars, complex-conjugate bars) do **not**
survive extraction. Where one matters, this file says so.

Status key:
- **VERIFIED**: the formula was read in the saved copy.
- **VERIFIED (preprint)**: read in an arXiv or tech-report copy, not compared against the
  journal version.
- **UNVERIFIED**: no primary copy was read.

---

## 1. CUE moments: E|Tr U^n|^2 = min(n, N)

### 1a. Diaconis & Evans (2001), primary copy used
- **Citation:** P. Diaconis and S. N. Evans, "Linear functionals of eigenvalues of random
  matrices", *Trans. Amer. Math. Soc.* 353 (2001) 2615–2633. The copy is the Berkeley Statistics
  Tech. Report 577 preprint ("Received by the editors October 6, 2000"; AMS template header).
- **URL fetched:** https://stat.berkeley.edu/sites/default/files/tech-reports/577.pdf (the AMS
  journal PDF returned a bot-check HTML page, which was discarded).
- **Saved:** `diaconis_evans_2001/berkeley_techreport_577.pdf`
- **sha256:** `c451bfb1939fad1e3068e0a30c80e05646fbc924ac1eddc14c0c63d5df6fd80d`
- **Quotation:** page 3, §2 "Moments of traces", Theorem 2.1(b). M_n is an n×n Haar unitary
  (p. 1).
  > b) For any j, k, E[ Tr(M_n^j) \overline{Tr(M_n^k)} ] = δ_jk (j ∧ n).

  The proof notes: "Part (a) is Theorem 2 in [DS94] with a slightly different (and incorrect)
  condition on a, b."
- **Extraction caveat:** the text layer of this Type-3-font PDF needed hex de-escaping
  (`_tools/decode_hex.py`). The conjugation bar is a drawn rule and is absent from the text
  layer. I infer the bar from the form of part (a), which pairs Tr(M^j)^{a_j} with
  \overline{Tr(M^j)}^{b_j}, and from the δ_jk structure. I could not see it rendered, because
  no PDF rasteriser is installed. Item 1b gives an independent confirmation of the same
  result.
- **Status:** VERIFIED (preprint). Here min(n, N) is written j ∧ n, and it holds for all j and
  k with no restriction on j relative to n.

### 1b. Independent confirmation: Haake et al. (1996), eq. (45)
This is the same file as item 2. Page 10:
> In particular, we find for the variances of the traces
> \overline{|t_n|^2} = { n for 0 < n ≤ N ; N for n ≥ N. (45)

Here t_n = tr(U^n) (p. 6), U is CUE (β = 2), and the overline is the ensemble average.

### 1c. Diaconis & Shahshahani (1994): citation only
- J. Appl. Probab. 31A (1994) 49–62 (DOI 10.1017/s0021900200106989).
- The only copy found was a JSTOR scan on an EPFL course page
  (https://ipgold.epfl.ch/_media/en/courses/2009-2010/rmt/diaconis_shahshahani.pdf). curl
  returned HTML instead of a PDF, so the response was deleted and nothing was saved.
- **Status:** UNVERIFIED (not read). Diaconis & Evans call DS94's moment condition
  "incorrect". Cite DE2001 Theorem 2.1 rather than DS94 for the exact statement.
- Rains (1997) was not fetched, because 1a and 1b already cover the formula.

---

## 2. COE exact finite-N form factor

- **Citation:** F. Haake, M. Kuś, H.-J. Sommers, **H. Schomerus** and K. Życzkowski, "Secular
  determinants of random unitary matrices", *J. Phys. A* 29 (1996) 3641. The fifth author is
  Schomerus, not "Scharf", per the PDF title page.
- **URL fetched:** https://arxiv.org/pdf/chao-dyn/9603006 (v1, 12 Mar 1996; arXiv lists only v1)
- **Saved:** `haake_etal_1996/chao-dyn_9603006.pdf`
- **sha256:** `697c167ba571512dea7a08fd823cbc9a41a19174169330b58fc2c7e5f9d94413`
- **Quotation:** page 10, eq. (48).
  > We have not proven the Gaussian property but have calculated the variances. In the
  > orthogonal case (β = 1) we find
  > \overline{|t_n|^2} = { 2n − n Σ_{m=1}^{n} 1/(m + (N−1)/2) for 0 < n ≤ N ;
  >                        2N − n Σ_{m=1}^{N} 1/(m + n − (N+1)/2) for n ≥ N, (48)

  The CSE result on the same page:
  > \overline{|t_n|^2} = { n/2 + (n/4) Σ_{m=1}^{n} 1/(N + 1/2 − m) for 0 < n ≤ 2N ; N for n ≥ 2N. (49)

  Link to the two-point function, page 10, eqs. (50)–(51): ρ(φ) = 2π Σ_i δ(φ − φ_i), and
  \overline{ρ(φ)ρ(φ′)} = Σ_n \overline{|t_n|^2} e^{−in(φ−φ′)}. The text adds: "these mean
  squared traces could have been read off the well-known two-level correlation functions of
  the circular ensembles the Fourier transforms of which our variances in essence are [2]"
  (ref. [2] is Haake's book).
- **Convention notes:**
  - The quantity is the unnormalised mean of |tr U^n|^2. K(τ) = \overline{|t_n|^2}/N with
    τ = n/N.
  - In the large-N limit, the sum in (48) tends to ln(1+2τ) for τ ≤ 1 and to
    ln((2τ+1)/(2τ−1)) for τ > 1. This reproduces the GOE K(τ) of item 3. This is a reading
    check, not a computation.
  - The two branches agree at n = N.
- **Caveat:** the derivation paragraph just before (46) begins "for the orthogonal case with
  even N". The paper does not say whether (48) was derived or checked for odd N. It reports a
  Monte Carlo check at N = 20, which is even (Fig. 4, p. 11). The spec should either restrict
  to even N or confirm odd N by its own check.
- I did not compare the published J. Phys. A version with arXiv v1.
- **Status:** VERIFIED (preprint).
- Haake, *Quantum Signatures of Chaos*, was not fetched. It is citation only.

---

## 3. GUE and GOE large-N form factors

- **Citation:** T. Guhr, A. Müller-Groeling and H. A. Weidenmüller, "Random-matrix theories in
  quantum physics: common concepts", *Phys. Rep.* 299 (1998) 189–425.
- **URL fetched:** https://arxiv.org/pdf/cond-mat/9707301 (v1)
- **Saved:** `guhr_mullergroeling_weidenmuller_1998/cond-mat_9707301.pdf`
- **sha256:** `929ebe748b8184f9344bd3c0f210db3e24ce74d9b3af316776ea8159793806e3`
- **Quotations:** page 29 (printed p. 29), §III.A.5 "Two-level correlation functions".
  - The setup is on the unfolded scale, r = ξ_1 − ξ_2 in units of the mean spacing:
    "X_2(r) = 1 − Y_2(r). (3.39)"
  - The cluster functions, with s(r) = sin πr/πr:
    > Y_{1,2}(r) = s^2(r) + (ds(r)/dr) ∫_r^∞ s(r′)dr′ ; Y_{2,2}(r) = s^2(r) ; ... (3.40)
  - > the Fourier transforms or "two-level form factors"
    > b_2(t) = ∫_{−∞}^{+∞} Y_2(r) exp(i2πrt) dr . (3.41)
    > In the Poisson case, one has b_2(t) = 0. For the Gaussian ensembles, one finds
    > b_{1,2}(t) = { 1 − 2|t| + |t| ln(2|t|+1) if |t| ≤ 1 ; −1 + |t| ln((2|t|+1)/(2|t|−1)) if |t| > 1 }
    > b_{2,2}(t) = { 1 − |t| if |t| ≤ 1 ; 0 if |t| > 1 }
    > b_{4,2}(t) = { 1 − ½|t| + ¼|t| ln||t| − 1| if |t| ≤ 2 ; 0 if |t| > 2 } (3.42)

    The first index is 1 = GOE, 2 = GUE, 4 = GSE.
- **Convention notes:**
  - GMW tabulate b(t), the Fourier transform of the cluster function Y_2. The quantity in the
    brief is K(τ) = 1 − b(τ), with τ = t. This matches GMW Fig. 10, which plots "1 − b_2^β(t)".
    It gives K_GUE = |t| for |t| ≤ 1 and 1 for |t| > 1. It gives K_GOE = 2|t| − |t| ln(1+2|t|)
    for |t| ≤ 1 and 2 − |t| ln((2|t|+1)/(2|t|−1)) for |t| > 1. Both match the brief.
  - The Fourier kernel is exp(i2πrt) and r is in units of the mean level spacing. So t = 1 is
    the Heisenberg time. The 2π sits in the exponent, not in t.
  - K omits the δ(t) forward peak that comes from the "1" in X_2 = 1 − Y_2.
  - On the circle, t corresponds to n/N.
- **Caveat:** GMW is a review, and the original source is Mehta's *Random Matrices*. Mehta was
  not fetched (no open copy), so Mehta is citation only and UNVERIFIED. The GOE and GUE
  formulas are independently consistent with the exact finite-N results in items 1 and 2.
  This is a reading check of the τ = n/N limit, not a computation.
- **Status:** VERIFIED (preprint, review-level source). Mehta itself is UNVERIFIED.

---

## 4. Jarvis & Mitra (2001): multitaper point-process spectrum

- **Citation:** M. R. Jarvis and P. P. Mitra, "Sampling properties of the spectrum and
  coherency of sequences of action potentials", *Neural Computation* 13(4) (2001) 717–749.
- **URL fetched:** https://arxiv.org/pdf/physics/0002053 (v1, Feb 2000; the brief's guess
  "physics/0002012" is wrong)
- **Saved:** `jarvis_mitra_2001/physics_0002053.pdf`
- **sha256:** `5b8028a2f7dc16ead98da8622559f754d186a46329b23afb0f52070043c0ca4e`
- **Quotations:**
  - **Population spectrum**, page 4, eqs. (1)–(4). Here \bar N(t) = N(t) − λt:
    > µ(τ) + λδ(τ) = E[d\bar N(t) d\bar N(t+τ)]/(dt dτ) (3) ; S(f) = λ + ∫ µ(τ) exp(−2πifτ) dτ (4)
  - **Rate is replaced by the sample rate**, page 6, §4: "the population quantity λ in the
    definition of \bar N(t) is replaced by a sample estimate N(T)/T."
  - **Direct estimator with mean-rate and taper-transform subtraction**, page 7, eqs. (8)–(11):
    > I^D(f) = |J^D(f)|^2 (8) ; J^D(f) = ∫_0^T h(t) e^{−2πift} d\bar N(t) (9) ;
    > Where, ∫_0^T h(t)^2 dt = 1 (10) ;
    > J^D(f) = Σ_{j=1}^{N(T)} h(t_j) e^{−2πift_j} − N(T) H(f)/T (11)
    > and H(f) is the Fourier transform of the taper.
    > Note that equation 10 results in h(t) scaling as 1/√T as the sample length is altered.
  - **Bias, including the finite-sample rate correction**, page 8, eq. (15):
    > E{I^D(f)} = ∫ S(f′)|H(f − f′)|^2 df′ − |H(f)|^2 S(0)/T (15)
  - **Multitaper estimator**, page 12, eq. (25), with dpss (Slepian) tapers:
    > I^{MT}(f) = (1/K) Σ_{k=0}^{K−1} I^D_k(f) (25)
    > The eigenspectra I^D_k are direct spectral estimates based on tapering the data with the
    > kth dpss function.

    The Shannon number is 2WT (page 12).
  - **Asymptotic variance and degrees of freedom**, pages 12–13, eqs. (26)–(27) and the table:
    > var{I^{MT}(f)} = (1/(N_T K)) E{I^{MT}(f)}^2 (26) ; var{I^X(f)} = 2E{I^X(f)}^2/ν_0 (27)
    > X: D, DT, LW, MT → ν_0: 2, 2N_T, 2N_T/ξ, 2N_T K
  - **Distribution**:
    - Page 9: "the estimates are distributed exponentially (or equivalently as S(f)χ²_2/2) for
      asymptotic sample sizes (i.e. T → ∞) (Brillinger, 1972)".
    - Page 13, §4.6: "In general for the other estimates a well known approximation (Percival
      and Walden, 1993) is to assume that the estimate is distributed as χ²_{ν0}."
    - Page 13, eq. (29): "P[q_1 ≤ ν_0 I^X(f)/S(f) ≤ q_2] = 1 − 2p".
  - **Poisson finite-size correction**, page 18, eq. (37), for a homogeneous Poisson process
    with a rectangular taper:
    > var{I^X(f)} = λ^2 [ 2/ν_0 + 1/(N_T T λ) ] (37)

    Footnote 12: "The expression also holds approximately for the multitaper estimate provided
    all tapers up to the Shannon limit are used."

    The general form is eqs. (38)–(43):
    > 1/ν(f) = 1/ν_0 + C^X_h Φ(f) / (2 T N_T E{I^X(f)}^2) (39)

    with C^{MT}_h = (1/K²) Σ_{k,k′} ∫_0^1 f_k(t)² f_{k′}(t)² dt (40).

    The degrees of freedom become "the harmonic sum of the asymptotic degrees of freedom and
    twice the number of spikes" (pp. 2–3).
  - **High-frequency limit**, page 14, eq. (31):
    > I(f → ∞) = (1/(N_T K)) Σ_k Σ_n Σ_j h_k(t^n_j)^2
- **Convention notes:**
  - S(f) is in units of rate, with a flat Poisson level of λ. A rate-normalised S/λ is not in
    the paper.
  - The tapers are continuous-time functions normalised by ∫h² = 1, and the tapers are dpss,
    not sine tapers.
  - The χ²_{2K} law for MT is an asymptotic approximation (Percival–Walden), not a theorem in
    this paper.
  - For a Poisson process, the paper's own finite-T result (37)/(39) is that the χ² dof is
    reduced below 2N_T K, bounded by about 2 × (spike count).
  - **Notation clash:** H(f) in eq. (11) is the FT of h. In eq. (23) (p. 11), H(f) is redefined
    as the FT of h(t)², which is used in the covariance (17)/(22).
- **Status:** VERIFIED (preprint). I did not compare the published Neural Computation version
  with arXiv v1, so equation numbers may differ.

---

## 5. Sine multitapers: Riedel & Sidorenko (1995)

- **Citation:** K. S. Riedel and A. Sidorenko, "Minimum bias multiple taper spectral
  estimation", *IEEE Trans. Signal Process.* 43(1) (1995) 188–195 (DOI 10.1109/78.365298). The
  copy is the authors' 2018 arXiv posting.
- **URL fetched:** https://arxiv.org/pdf/1803.04078 (v2, 30 Mar 2018)
- **Saved:** `riedel_sidorenko_1995/arxiv_1803.04078.pdf`
- **sha256:** `2d387f876b2a4b21c48c14dc7328b64c42522a80205d44aa839c6bf41c49ac01`
- **Quotations:**
  - **Abstract**, page 1:
    > sinusoidal tapers {v^(k)}, where v^(k)_n = √(2/(N+1)) sin(πkn/(N+1)), and N is the number
    > of points. The resulting sinusoidal multitaper spectral estimate is
    > Ŝ(f) = (1/(2K(N+1))) Σ_{j=1}^{K} |y(f + j/(2N+2)) − y(f − j/(2N+2))|^2 ...
    > The bandwidth of the jth taper is simply 1/N centered about the frequencies ±j/(2N+2).
    > Thus the bandwidth of the multitaper spectral estimate can be adjusted locally by simply
    > adding or deleting tapers.
  - **Definitions**, page 2, eq. (1) context: y(f) ≡ Σ_{n=1}^N x_n e^{−i2πnf}, with f in
    cycles per sample.
  - **Discrete definition and orthonormality**, page 7:
    > v^(k)_n = √(2/(N+1)) sin(πkn/(N+1)), k = 1, 2, ..., N.
    > Lemma 3.4: The sinusoidal tapers ... form an orthonormal basis in R^N and the local bias
    > of v^(k) is (k²/(4N²))(1 + O(1/N)).
  - **Corollary 3.5**, page 7:
    > Ŝ(f) = Σ_{j=1}^{K} (µ_j/(2(N+1))) |y(f + j/(2N+2)) − y(f − j/(2N+2))|^2 (9)
    > The uniformly weighted estimate, µ_k = 1/K, has local bias equal to K²/(12N²) + O(K²/N³).
  - **Spectral window location**, page 8:
    > the kth spectral window is concentrated on [(k−1)/(2(N+1)), (k+1)/(2(N+1))] ∪
    > [−(k+1)/(2(N+1)), −(k−1)/(2(N+1))].

    Corollary 3.7, same page: |V^(k)(f)| = √((N+1)/2) at |f| = k/(2(N+1)).
  - **Continuous time**, page 6, Theorem 3.1: v_k(t) = √2 sin(πkt) on [0, 1], with
    ∫|V^(k)(f)|² f² df = k²/4.
  - **Optimal K**, page 11, eq. (12)–(13): Bias² + Variance ≃ [S″(f)K²/(24N²)]² + S(f)²/K, so
    K_opt ∼ [12 S(f) N² / S″(f)]^{2/5}.
- **Convention notes:**
  - All results are in discrete time, with f in cycles per sample over N points.
  - The paper gives no single formula for "the bandwidth of a K-taper estimate". It gives the
    per-taper window location above. From that, a K-taper estimate covers
    |f| ≤ (K+1)/(2(N+1)) cycles per sample. In continuous time over record length T, this is
    roughly (K+1)/(2T). This is my reading, not a quoted formula.
- **Status:** VERIFIED (author preprint, posted 2018). I did not compare it with the IEEE print
  version.

---

## 6. Fibonacci chain diffraction

### 6a. Baake & Grimm (2012), Chem. Soc. Rev.: construction and amplitude (main source)
- **Citation:** M. Baake and U. Grimm, "Mathematical diffraction of aperiodic structures",
  *Chem. Soc. Rev.* 41 (2012) 6821–6843.
- **URL fetched:** https://arxiv.org/pdf/1205.3633
- **Saved:** `baake_grimm_2012_chemsocrev/arxiv_1205.3633.pdf`
- **sha256:** `a11aedbf98dd7e164528b67a9e99deaa5d69162b6d8e725ca30047faa6e0ab35`
- **Quotations:**
  - **Fourier transform convention**, page 4: "φ̂(k) := ∫ e^{−2πi⟨k|x⟩} φ(x) dx". The 2π is
    inside the transform, so k is in cycles per unit length. Also from page 4:
    "δ̂_Γ = dens(Γ) δ_{Γ*} (4)" (Poisson summation formula).
  - **General model-set formula**, page 9:
    > γ̂ = Σ_{k∈L^⊛} |A(k)|^2 δ_k (11) ; A(k) = (dens(Λ)/vol(W)) \hat{1_W}(−k^⋆) (12)
  - **Fibonacci construction**, page 10:
    > built from two intervals (prototiles) L and S (for long and short) of lengths
    > τ = (1+√5)/2 and 1 ... inflation rule L ↦ LS, S ↦ L ... relative frequencies τ^{−1} and τ^{−2}
    > Define two point sets Λ_L and Λ_S as the left endpoints of the corresponding intervals ...
    > L = Z[τ] ... planar lattice ⟨(1,1), (τ, 1−τ)⟩_Z, which has density 1/√5 ...
    > W_L = (−1, τ−2] and W_S = (τ−2, τ−1] ... (m + nτ)^⋆ = m + n − nτ ...
    > W = W_L ∪ W_S = (−1, τ−1]. This way, Λ is a point set of density τ/√5 = (τ+2)/5.
    > A(k) = e^{πik^⋆(τ−2)} ((τ+2)/5) sinc(πτk^⋆) (13) ... where sinc(x) = sin(x)/x ...
    > L^⊛ = π(L*) = (1/√5) Z[τ].
  - **Extinctions**, page 11: I(k) = |A(k)|² "vanishes if and only if τk^⋆ ∈ Z∖{0}. This means
    k = ℓτ with 0 ≠ ℓ ∈ Z."
  - **Erratum seen in this source:** the page 11 Fig. 13 caption says the central peak is
    "(dens(Λ))² = (τ+1)/5 ≈ 0.5206". The algebra (τ+1)/5 = ((τ+2)/5)² is right, but its value
    is 0.5236. Source 6b prints 0.5236.
- **Status:** VERIFIED (preprint).

### 6b. Grimm & Baake (2014), Acta Phys. Polon. A: intensity form, corroborating
- **Citation:** U. Grimm and M. Baake, "Recent progress in mathematical diffraction", *Acta
  Phys. Polon. A* 126 (2014) 474–478.
- **URL fetched:** https://arxiv.org/pdf/1311.4373 (v1)
- **Saved:** `baake_grimm_fibonacci_1311.4373/arxiv_1311.4373.pdf`
- **sha256:** `e2d3f84cf64d64b034d010931c6d89db3b1757da2a793342d4056e4d4163f236`
- **Quotation:** pages 2–3, eqs. (9)–(11).
  > The window is W = (−1, τ−1] (chosen as half-open to avoid singular cases), which produces
  > a regular model set of density τ/√5 = (τ+2)/5. The Fourier module is L^⊛ = L/√5, and the
  > diffraction intensity for k ∈ L/√5 is obtained as
  > I(k) = ( (τ/√5) sinc(πτk^⋆) )^2 , (11)

  Fig. 1 caption: "I(0) = (τ+1)/5 ≈ 0.5236".
- **Note:** τ/√5 = (τ+2)/5, so (11) is |A|² of 6a eq. (13).
- **Status:** VERIFIED (preprint).

### 6c. Baake & Grimm (2011), "Kinematic diffraction from a mathematical viewpoint"
- **Citation:** *Z. Kristallogr.* 226 (2011) 711–725.
- **URL fetched:** https://arxiv.org/pdf/1105.0095 (v1)
- **Saved:** `baake_grimm_2011_kinematic/arxiv_1105.0095.pdf`
- **sha256:** `4e3b346b22544f55eaa6526558966ef61b32ccbada5af819eeb277347e64ca52`
- **Content:** page 9 has the same general A(k) formula. Its worked 1-D example is the **silver
  mean** chain, not Fibonacci.
- **Status:** supporting only. The journal reference is from memory and was not shown on the
  arXiv page.
- Baake & Grimm, *Aperiodic Order Vol. 1* (CUP 2013), §9 was not fetched. It is citation only.

### Convention notes for item 6
- I(k) is the weight of the Dirac peak at k (a measure), per unit length of the point set. The
  mean-density normalisation is dens(Λ) = (τ+2)/5 ≈ 0.7236 points per unit length, with tiles
  of length τ and 1.
- To use spacing-normalised units (mean spacing 1), rescale positions by 1/dens. Then k scales
  by dens and the weights scale by 1/dens.
- The star-map is k^⋆ under √5 ↦ −√5.

---

## 7. Randomly displaced lattice (Debye–Waller form)

### 7a. Baake, Birkner & Moody (2010): primary theorem
- **Citation:** M. Baake, M. Birkner and R. V. Moody, "Diffraction of stochastic point sets:
  explicitly computable examples", *Commun. Math. Phys.* 293 (2010) 611–660.
- **URL fetched:** https://arxiv.org/pdf/0803.1266 (v3)
- **Saved:** `baake_birkner_moody_2010/arxiv_0803.1266.pdf`
- **sha256:** `43d68dde222bb6a69c3b7bfc680e5f962a4ce588e3f10dd435cc41802410457b`
- **Quotation:** pages 26–27 (printed pp. 26–27), Example 8.
  > Example 8. Random displacement model. Consider the random measure Ω = δ_X, where X is an
  > R^d-valued random variable with law ν. ... Theorem 2 now results in the equations
  > γ^{(Ω)}_Λ = (ν ∗ ν̃) ∗ γ_Λ + dens(Λ)(δ_0 − ν ∗ ν̃) (a.s.),
  > γ̂^{(Ω)}_Λ = |ν̂|^2 · γ̂_Λ + dens(Λ)(1 − |ν̂|^2) · λ (a.s.),
  > which recovers Hof's result on the diffraction at high temperature [33].

  λ is Lebesgue measure. Λ is assumed FLC (finite local complexity), and Z satisfies this.

### 7b. Baake & Grimm (2012), Chem. Soc. Rev., §5.3 (same file as 6a)
- **Quotation:** page 19, eqs. (20)–(21).
  > Λ′ = {x + t_x | x ∈ Λ}, where (t_x)_{x∈Λ} is a family of i.i.d. random translation vectors
  > with common probability distribution ν. Then, with probability one, δ_{Λ′} has the
  > autocorrelation γ′ = γ ∗ (ν ∗ ν̃) + dens(Λ)(δ_0 − ν ∗ ν̃). (20) ...
  > γ̂′ = |ν̂|^2 γ̂ + dens(Λ)(1 − |ν̂|^2). (21) ...
  > the pure point part of γ̂′ is given by |ν̂|^2 γ̂ (hence by a modulation of the intensities,
  > which is the Debye-Waller factor)

  The original reference is A. Hof, *J. Phys. A* 28 (1995) 57–62. It was not fetched and is
  citation only.

### Specialisation (my derivation, not quoted)
- Take Λ = Z. Then dens = 1 and γ̂ = δ_Z, by eq. (4) of 6a.
- Take ν = N(0, σ²). With the source's e^{−2πikx} convention, ν̂(k) = e^{−2π²σ²k²}, so
  |ν̂|² = e^{−(2πσk)²}.
- This gives S = e^{−(2πσk)²} δ_Z + (1 − e^{−(2πσk)²}) λ, which is the brief's formula.
- The Bragg comb is the measure δ_Z, with unit weight per integer and per unit length. It is
  not a density.
- **Status:** VERIFIED (preprint) for the general formula. The Gaussian and Z special case is
  a one-line derivation from it and is not stated verbatim in either source.

---

## Discrepancies with the brief
1. **Item 2 authors:** the fifth author is H. Schomerus, not Scharf. The arXiv ID is
   chao-dyn/9603006.
2. **Item 4 arXiv ID:** the ID is physics/0002053. The paper's MT tapers are dpss. The χ²_{2K}
   law is an asymptotic approximation, and for Poisson the paper reduces the dof through
   (37)/(39).
3. **Item 2, N parity:** the COE (48) derivation is set up for even N. Odd N is not stated.
4. **Item 3 conventions:** the formulas match the brief only as K = 1 − b, with t in Heisenberg
   units and exp(i2πrt). The δ(t) term is excluded.
5. **Item 6 numeric typo:** Chem. Soc. Rev. Fig. 13 prints 0.5206 for (τ+1)/5. The correct
   value is 0.5236.
6. **Item 5 bandwidth:** no explicit bandwidth formula as a function of K is stated. The
   (K+1)/(2(N+1)) figure is read from the per-taper window locations.

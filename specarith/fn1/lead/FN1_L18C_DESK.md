# L18c desk: cross-term magnitudes, the lattice scale k*, K, and Rudnick–Waxman's range

**Accepted (Will, 2026-11-05).** The lattice explanation for L18 is withdrawn: with K = N^β, the cross term appears
at K ≪ k* and is absent nearest k*. β 0.40 / 0.45 are the coarser windows (fewer sectors), β 0.55 the finer.

**Brief:** Will, 2026-11-05, filed verbatim in `ph2/PH2_DECISIONS_2026-10-07.md`. Desk only.
- No angle data was read.
- The numbers come from `lead/fn1_l18c_desk.py` → `lead/FN1_L18C_DESK.json` (sha256 99a74753…).
- The L18b counts n⁺ and n⁻ were already reported.
- Rudnick–Waxman is quoted from the arXiv PDF of 1705.07498v2, text extracted locally.

## (a) Magnitudes of the two named cross-term candidates

Measured: e_diff = +0.039 to +0.054 (L18b, β 0.45 / 0.40).

| Candidate | Estimate | Size |
|---|---|---|
| Chebyshev diagonal, Σχ′(p)/N = (n⁺ − n⁻)/N, N = 2·n_full | from the L18b counts, 27 field × D′ cases | \|·\| ≤ 1.8·10⁻⁵ (mean 9·10⁻⁶) |
| Prime squares, E\|Σ_{p ≤ √X} λ_{2k}(𝔭)\|²/N ≈ π(√X)/N | π(141,421) = 13,132; N ≈ 8.82·10⁸ | 1.5·10⁻⁵ |

**Both are about 3,000× below the measured cross term, so both are recorded as too small.** That holds even
allowing a factor 2–4 for how a diagonal term enters R⁺ − R⁻ (2Σ_k w_K(k)·c(k), with Σ_k w_K(k) ≈ 1).

## (b) The lattice angular scale k*(X, D)

**Set-up.**
- O_K ⊂ ℂ is a lattice of covolume A = √|D|/2. Its shortest vector is 1, so the lattice lines parallel to 1 are the
  most widely spaced family, at spacing h = A/|1| = √|D|/2. That is Im ω for D ≡ 1 mod 4 and √(|D|/4) for D ≡ 0 mod 4.
- Primes of norm ≤ X lie in the disc of radius R = √X.
- The angle is θ = w·arg(α)/(2π) mod 1, so a θ-window of width 1/K is a φ-sector of width 2π/(wK). Its arc at radius
  R is 2πR/(wK).

**Resolution.**
- The sector can resolve individual lattice lines once its arc at the outer radius is narrower than the line spacing.
- That happens for K > k* with

  **k*(X, D) = 2πR / (w·h) = 4π√X / (w√|D|).**

**Fourier form.**
- A lattice-line family with dual vector ξ (spacing 1/|ξ|) enters the angular coefficient of frequency ℓ = wk
  through J_ℓ(2π|ξ|R).
- That factor is exponentially small for ℓ > 2π|ξ|R and peaks at its turning point ℓ ≈ 2π|ξ|R.
- So the widest family (|ξ| = 1/h) switches on at ℓ* = 2πR/h, which is k* = ℓ*/w. Finer families follow above it.
- Lattice structure is therefore expected to rise around k ~ k* and to be negligible well below.
- Primes are a subset of the lattice, so the row structure persists; points on rows through 0 are mostly not prime.

**What enters.**
- **The covolume:** through h = √|D|/2.
- **The units:** through w, since k = ℓ/w.
- **The mirror:** pairs θ with −θ, i.e. 𝔭 with 𝔭′. It is frequency-preserving: S_k becomes 2 Re Σ e(kθ). So it leaves
  k* unchanged and only doubles N.

**Check against Rudnick–Waxman (ℤ[i]: w = 4, |D| = 4).**
- k* = (π/2)√X.
- Their §1.1 (verbatim): "there are no Gaussian integers (let alone primes) in the sector {a, b > 0 : a² + b² ≤ x,
  0 < arctan b/a < x^{−1/2}}".
- The sector width x^{−1/2} in their arcs of [0, π/2) (width π/(2K)) gives K = (π/2)√x, which is k*.

**Relation to (★).** (★)'s min(1, (C + 2 log k)/log X) saturates at k_sat = √X·e^{−C/2} = 2√X/(w√|D|). So
**k* = 2π·k_sat**: the conductor scale and the lattice scale have the same D- and w-dependence and differ by 2π.

| Field | −7 | −8 | −11 | ℤ[i] | −19 | ℤ[ω] | −43 | −67 | −163 |
|---|---|---|---|---|---|---|---|---|---|
| k* at X* | 335,850 | 314,159 | 267,916 | 222,144 | 203,853 | 171,007 | 135,507 | 108,557 | **69,599** |
| k_sat = k*/2π | 53,452 | 50,000 | 42,640 | 35,355 | 32,444 | 27,217 | 21,567 | 17,277 | 11,077 |

## (c) K, and K/k* for every L18 / L18b cell

**K = round(N₁^β), not N^(1−β).**
- N₁ = 455,049,934 is FN1 stage 1's matched N. The recomputation gives 57,801 / 7,873 / 2,906, equal to K_P.
- N/K = N^(1−β) is the mean count per window.
- At X* the full h = 1 sets have N ≈ 8.82·10⁸ and the halves N ≈ 4.41·10⁸; K is the fixed K_P for all of them.

| Field | K/k*: β 0.40 | β 0.45 | β 0.55 |
|---|---|---|---|
| −7 | 0.0087 | 0.0234 | 0.172 |
| −8 | 0.0093 | 0.0251 | 0.184 |
| −11 | 0.0108 | 0.0294 | 0.216 |
| ℤ[i] | 0.0131 | 0.0354 | 0.260 |
| −19 | 0.0143 | 0.0386 | 0.284 |
| ℤ[ω] | 0.0170 | 0.0460 | 0.338 |
| −43 | 0.0214 | 0.0581 | 0.427 |
| −67 | 0.0268 | 0.0725 | 0.532 |
| −163 | 0.0418 | 0.1131 | **0.831** |

- D′ does not enter K, so each row covers all D′ = 5, 13, 17 cells.
- K/√N on the halves is 0.14 (β 0.40), 0.37 (β 0.45) and 2.75 (β 0.55): Rudnick–Waxman's crossover is at K = N^½.

**What this says before any new data (seen data, desk reading).**
- Every L18 / L18b cell where the cross term appears (β 0.40 and 0.45) has **K/k* between 0.009 and 0.113**, the
  regime where the lattice mechanism predicts no cross term.
- The β 0.55 cells are nearest the lattice scale (K/k* 0.17–0.83) and show none.
- On the seen cells, the cross term follows the RW crossover instead: present for K < N^½, absent above.
- The lattice-scale test still runs as briefed. Its harmonic arm (b) locates the cross term in k directly.

## (d) Rudnick–Waxman's stated range (verbatim, 1705.07498v2)

- §1.1: "N := #{𝔭 prime : Norm 𝔭 ≤ x} ∼ x/log x". Arcs I_K(θ) of length π/(2K) on [0, π/2), so K is the number of
  arcs, the same K as ours on θ ∈ [0, 1).
- §1.2: "For the interesting range, when K ≪ N^{1−ε}, we expect: **Conjecture 1.2.** For 1 ≪ K ≪ N^{1−o(1)},
  Var(𝒩_{K,x}) ∼ (N/K) min(1, 2 log K / log N)."
- §1.2: "there is a crossover from purely random behaviour for very short intervals (K ≫ N^{1/2}), to a saturation for
  moderately short intervals (1 ≪ K ≪ N^{1/2}), where the variance is smaller than that of random angles".
- §1.1: under GRH the equidistribution (1.1) "holds for intervals with length(I) ≫ x^{−1/2+o(1)}. This regime is the
  limit of what can be expected to hold for individual sectors … Hence for smaller sectors we can only hope for a
  statistical theory".

**Relative to √X:**
- The conjecture's stated range is 1 ≪ K ≪ N^{1−o(1)}, with N ∼ X/log X. It runs far past √X.
- Its crossover is at K = N^{1/2} ≈ √(X / log X), not at √X.
- The lattice scale K ≈ (π/2)√x for ℤ[i] (individual sectors) lies inside the conjecture's range. RW claim the
  variance formula there; they give up only individual-sector asymptotics below arc width x^{−1/2}.
- All our K (≤ 57,801 at X*) are well inside the stated range: K/√X ≤ 0.41, and K/N^{1/2} ≤ 2.75.
- Only Proposition 2.2's "trivial" regime N = o(K) is proved unconditionally. The variance formula is conjectural.

## RQ1 and RQ1-c verdict cells (recorded only; no relabelling)

K = round(N^β) at each X's matched N (455,049,934; 4,118,052,228; 37,607,890,106).
- K/k* is derived for ℤ[i] and ℤ[ω].
- For ℤ[√2] it is **by analogy only**: the angle lives in a hyperbolic region, not a disc, and k* = 2π·k_sat is taken
  from the conductor scale (k_sat = R√X/(π√8), R = log(1 + √2)), i.e. k* = 2R√X/√8.

| Cell | X | β | K | K/√X | K/N^½ | K/k* ℤ[√2] (analogy) | K/k* ℤ[i] | K/k* ℤ[ω] |
|---|---|---|---|---|---|---|---|---|
| RQ1 B2 | 10¹⁰ | 0.40 | 2,906 | 0.029 | 0.14 | 0.047 | 0.019 | — |
| RQ1 B2 | 10¹⁰ | 0.45 | 7,873 | 0.079 | 0.37 | 0.126 | 0.050 | — |
| RQ1 B2 | 10¹¹ | 0.40 | 7,013 | 0.022 | 0.11 | 0.036 | 0.014 | — |
| RQ1 B2 | 10¹¹ | 0.45 | 21,213 | 0.067 | 0.33 | 0.108 | 0.043 | — |
| RQ1-c P1 | 10¹² | 0.40 | 16,987 | 0.017 | 0.09 | 0.027 | 0.011 | — |
| RQ1-c P1 | 10¹² | 0.45 | 57,395 | 0.057 | 0.30 | 0.092 | 0.037 | — |
| RQ1-c P3 grid | 10¹² | 0.45 → 0.65 | 57,395 → 7,480,512 | 0.057 → 7.48 | 0.30 → 38.6 | 0.092 → 12.0 | 0.037 → 4.76 (at aK: = ℤ[√2] column) | — |
| RQ1-c P3, window [0.51, 0.54] | 10¹² | 0.51–0.54 | 247,396–513,630 | 0.25–0.51 | 1.28–2.65 | 0.40–0.82 | 0.16–0.33 | — |
| RQ1-c P4 | 10¹⁰ | 0.55 | 57,801 | 0.578 | 2.71 | 0.927 | 0.368 | 0.478 |
| RQ1-c P4 | 10¹¹ | 0.55 | 194,125 | 0.614 | 3.03 | 0.985 | 0.391 | 0.508 |
| RQ1-c P4 | 10¹² | 0.55 | 655,245 | 0.655 | 3.38 | **1.051** | 0.417 | 0.542 |

**Cells at or beyond the lattice scale (noted; no relabelling):**
- **RQ1-c P3 fine grid:**
  - for ℤ[√2] (by analogy), and for ℤ[i] at aK (the collapse comparator), K/k* ≥ 1 from β 0.55 up (1.05 → 12.0);
  - for ℤ[i] at its own K, from β 0.59 up (1.10 → 4.76);
  - K > √X from β 0.57.
  - The P3 window [0.51, 0.54], where the crossing was predicted and sealed, lies below the lattice scale (ℤ[√2]
    0.40–0.82). Grid points above it enter only the "no crossing in [0.45, 0.65]" clause.
- **RQ1-c P4 at 10¹²:** ℤ[√2] at K/k* = 1.05 (by analogy). At 10¹⁰ / 10¹¹ it is 0.93 / 0.99, at the scale. ℤ[i] and
  ℤ[ω] are at 0.37–0.54.
- **RQ1 B2 and RQ1-c P1:** all K/k* ≤ 0.13; below.

## L16 / −163 against k*(D)

- −163 has the smallest k* of the nine (69,599; k_sat 11,077): w√|D| is largest (25.5).
- Its β 0.55 cell has **K/k* = 0.83, the only L18 cell near the lattice scale.**
- That is the cell where −163 shows its β 0.55 anomalies:
  - a negative χ′ ΔR for every D′ (−0.064 to −0.074 against (★)N);
  - R_X > R_N while the other eight fields have R_X < R_N, which is the X* / matched-N slope difference of
    FN1H2_READ_REPORT §3 (e).
- Post hoc, labelled, not tested. The sum excess −163 and −67 carry at β 0.40 / 0.45 stays recorded under the
  split-start candidate (L16), kept for a fresh field set.

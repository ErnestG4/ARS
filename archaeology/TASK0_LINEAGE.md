# Task 0 — Archaeology: the band engine's lineage

Question (brief, Task 0): was there ever a band engine whose output is **not** a linear rescaling of t
(for example phase-based, or mod 1)? What did it compute, which results used it, and when and why did
`analytical_passage` replace it? The aim is understanding the lineage, not restoring code.

**Answer in one paragraph.** There were three engines in sequence, all on 2026-05-07 or just before it.
- **E0, the measured PLL bank.** This was the only band engine whose output was not a linear rescaling of
  t. It was a real second-order phase-locked loop, run on a **waveform**. Arithmetic lists reached it only
  as a chirp: each zero became a tone. Its lock/slip output depended on the chirp's phase coherence, but
  what it reported was spacing statistics of lock onsets, never phase or locking strength.
- **E1, the analytical passage in the chirp setting.** It replaced E0 because E0 did not reproduce the
  input's spacing distribution: it "adds ~0.13 KS in the GOE direction". E1 kept only E0's selection
  function, and that function differed per band.
- **E2, the toolkit's `_analytical_passage`.** It inverted the map from `t/f` to `t·f`, dropped the
  selection function, and applied the result to event times of any substrate. With nothing per-band
  left, the bands became identical up to truncation.

No engine ever applied a phase or mod-1 readout to point-process input. E2's `t·f` is exactly the unwrapped
phase that `{t·f} mod 1` would need. The code took differences and normalised them instead, and that step
cancels f.

## Sources

| source | where | pin |
|---|---|---|
| Original instrument spec `CRITICALITY_BRIEF.md` (removed from the tree 2026-05-11) | legacy `git show 29992b40:CRITICALITY_BRIEF.md` (also in the pre-scrub bundle, commit `43f4885`) | blob sha256 `35ca6032…d1d3e` (identical in both) |
| `pll_bank.py` (CPU reference + CuPy kernel) | legacy pin | `fe91766` |
| `RESULTS.md` §2–§6 (Phases 0–4 record) | legacy pin | `fe91766` |
| `run_analytical_nns.py`, `run_phase4.py`, `run_phase5.py` | legacy pin; first committed in `56e7baeb` (initial release, 2026-05-07 03:08) | `fe91766` |
| `arithmetic_toolkit.py` first version | legacy `61423ad2` (2026-05-07 13:32, "Phase 9: arithmetic_toolkit") | — |
| `scanner.py` | `riemann_explorer/scanner.py` (sha256 `e5ffeb28…2f52`), `fm_explorer/scanner.py` (sha256 `54975183…a9`); never in ARS git history | — |
| Pre-scrub bundle | `criticality_tool/internaldocs/ARS-prescrub-20260603-010118.bundle` (252 commits, first 2026-05-07 03:08) | — |

No development history exists before ~2026-05-05 (Will). Phases 0–8 predate git: the initial release commit
(`56e7baeb`, 2026-05-07 03:08) already contains the E0 and E1 drivers and `RESULTS.md` through Phase 8.

## E0 — the measured Farey PLL bank (Phases 0–3, pre-git)

**What it computed** (`CRITICALITY_BRIEF.md` Module 1; `RESULTS.md` §3.1–3.3; `pll_bank.py`):
- **Input: a sampled waveform.** For an arithmetic list t_n (ζ zeros, eigenvalues), the waveform is a chirp,
  `x(t) = Σ_n cos(t_n·log(t+1)) / √t_n` (`scanner.make_zeta_signal`, `RESULTS.md` §3.5).
- **Per band,** f_pll = fc_ref·p/q over a Farey set (fc_ref = 115.55 Hz at the anchor cell):
  1. Quadrature-mix the signal at f_pll.
  2. Low-pass filter (1-pole IIR at 0.05·f_pll).
  3. Take the baseband phase φ_sig = atan2(Q, I).
  4. Track it with a second-order loop: e = sin(φ_sig − φ_osc), PI integrator.
- **Lock** means |e| < π/6 **and** narrowband power ≥ 0.03·RMS², held for N_lock samples. A lock/slip
  binary series comes out per band.
- **Readout** (`intermittency.py`, `universality.py`): lock onsets → per-band spacings normalised to the
  band's mean → pooled across bands → NNS KS to the Wigner surmises, plus pair correlation, Σ² and SFF.
  The spec's SFF unfolds by the **global** mean spacing (`unfolded = lock_events / mean_spacing`), so the
  global-unfold defect is present from the founding spec onward.

**Is it a linear rescaling of t?** No. Whether a band locks depends on the chirp's narrowband
**envelope coherence** at f_pll. `RESULTS.md` §6.3 says so directly:

> "the chirp/PLL stack is **not** measuring eigenvalue NNS directly. It's measuring **temporal regularity
> of coherent envelope peaks** at f_pll, which depends on phase structure and not just spacing structure."

In §6.3, GUE/GOE eigenvalue chirps qualify only 4–5 of 43 bands, against 43 for ζ. The record attributes
this to ζ's "Riemann–Siegel type" phase structure creating peaks "tied to prime-related positions". That
attribution was never tested in the legacy record: **UNVERIFIED**.

**Results that used it** (all pre-git, in `RESULTS.md`):
- §4, the 3,000-cell parameter sweep (`sweep_results.h5`, `run_full_sweep.py`), which chose the anchor cell;
- §5.1–5.7, the ζ measurement evolution, ending at "ζ measured NNS lands at GOE" (§5.6, `run_decisive.py`);
- §5.4–5.5, the selection-bias and time-reversal controls (`run_controls.py`);
- §6.3, the envelope diagnosis (`run_envelope_per_pll.py`);
- §6.5, the "PLL projection" bias.

Drivers that call `pll_bank_gpu`/`pll_bank_cpu`/`single_pll_cpu` at the pin: `run_full_sweep.py`,
`run_phase3.py`, `run_decisive.py`, `run_controls.py`, `run_per_pll_nns.py`, `run_zeta_phase2.py`,
`run_calibration.py`, `run_gue_calibration.py`, `fix_gue_generator.py`, `run_analytical_nns.py`, and the
tests `tests/test_pll*.py`, `tests/test_intermittency.py`. Every later ARS module imports `pll_bank` only
for `farey_rationals` (`arithmetic_toolkit.py:34`, `run_fungal_nns.py:35`,
`verify/tier1_lfunction_guard.py:30`).

## E1 — analytical passage, chirp setting (Phases 4–5; `RESULTS.md` §6.4)

**What it computed** (`run_analytical_nns.py:83-110`, same code in `run_phase4.py`, `run_phase5.py`):

```
eligible :  t_n ∈ [(transient+1)·f_pll, (dur+1)·f_pll]           # "time band": t* = t_n/f_pll − 1 ∈ [transient, dur]
dwell cut:  t_n ≥ lock_confirm·f_pll / (tongue_prefac·(2/(p+q))²)  # per-band, depends on p+q
spacings :  diff(qualifying) / f_pll  →  / mean  →  pooled across bands
```

**Why it replaced E0** (`RESULTS.md` §6.4–6.5). The goal was the spacing distribution of the **input
levels**. E0 did not deliver it: GUE chirps read Poisson (§6.3), and on ζ "the PLL detector adds ~0.13 KS
in the GOE direction" (analytical gap +0.065 GUE vs measured −0.066 GOE). E1 was defined as "the PLL's
selection function … *without* the PLL detection" (§6.4). On those terms it worked: GUE → KS 0.022,
GOE → 0.021, ζ → GUE at 0.034.

**Is it a linear rescaling of t?** Yes, per band: spacings are Δt_n/f_pll, then mean-normalised. Bands
**did** differ, but only through selection: each band admits a different **height window** of the list, plus
a (p+q)-dependent lower cut. That is a window/density effect, not an arithmetic one.

**Finding (determinate from the code, not run): E1's selection is off by a factor of 2π from E0's.** Tone n
of the chirp has phase t_n·log(t+1) **radians**, so its instantaneous frequency is t_n / (2π(t+1)) **Hz**. It
crosses a PLL mixing at f_pll Hz (`cos(2π·f_pll·n/sr)`, `pll_bank.py`) at t = t_n/(2π·f_pll) − 1, not at
t_n/f_pll − 1. No 2π appears anywhere in `run_analytical_nns.py`. So E1's band windows admit
t_n ∈ [(tr+1)·f, (dur+1)·f], while the band E0 actually ran saw [(tr+1)·2πf, (dur+1)·2πf]. The dwell cut is
affected the same way.
- Consequence for §6.5: "analytical vs measured" compares **different zero sets per band**. The 0.13-KS
  "instrument bias" is therefore not cleanly the PLL's contribution.
- What it does not change: E1's own calibration (GUE/GOE/ζ read correctly), since spacings are
  mean-normalised and those are stationary lists.
- Not re-run here: the legacy tree is frozen, and this is lineage, not a re-read.

## E2 — `_analytical_passage` in the toolkit (Phase 9 onward)

First version (`61423ad2`, 2026-05-07 13:32, the commit that created `arithmetic_toolkit.py`):

```python
f_pll   = fc_ref * p / q                 # fc_ref default 1.0, in whatever unit t has
passage = np.sort(t_k * f_pll - 1.0)     # MULTIPLIES (E1 divided)
passage = passage[passage > 0]           # the only per-band selection left
sp      = np.diff(passage);  pooled.append(sp / sp.mean())
```

Three changes from E1, made in one commit **whose message gives no reason for any of them**:
1. The map inverted, from `t/f` to `t·f`.
2. The time-band window and the dwell cut were dropped.
3. The input changed meaning, from a list of frequencies to the event times of any substrate (fungal
   spikes, earthquakes, primes in the same commit).

**What `t·f` is.** For event times, `t_k·f` is the unwrapped phase, in cycles, at event k of a free-running
oscillator at f. The brief's per-band observable φ_k = {t_k·f} mod 1 is one operation away. The code took
`diff` and divided by the mean instead, which turns f into a common scale factor that cancels. The only
per-band difference left is which leading events `passage > 0` drops (t_k < 1/f).

**What followed (same day, all legacy):**

| commit | time | what |
|---|---|---|
| `15d2b7c4` | 14:25 | p-adic v3 fails; band invariance diagnosed. The message names the fix: "a metric that … is sensitive to *which integers* events align with". |
| `be685405` | 14:41 | p-adic v4 routes per-prime structure through Ramanujan–Fourier on 1-unit bins (correct for integer-indexed data; tied to the unit of t on physical time). |
| `98d0b367` | 21:11 | `joint_q_profile` reuses E2's pooling, by denominator. That is the deployed NNS engine, unchanged since on every branch. |

## `scanner.py`

`scanner.py` is the FM coherence scanner of the sibling tool `riemann_explorer`. It works on waveforms:
Goertzel probes at fc + n·fm, inter-sideband PLV, a Bessel-envelope similarity check and an energy-capture
gate, aggregated over a Farey (fc, fm) map. It is phase-based, but it is not a point-process band engine,
and ARS never used it as one. ARS imports from it only signal generators and a constant: `ZETA_ZEROS` (8
uses), `make_zeta_signal` (9), and one use each of `make_pure_fm`, `make_pure_tone`, `make_white_noise`,
`make_prime_gap_signal` and `make_mobius_signal`. The two copies differ in one constant
(`ENERGY_RATIO_FLOOR` 0.10 in `fm_explorer` vs 0.05 in `riemann_explorer`).

## What this means for engine v2

1. **The brief's "what was wrong" is sharper with the lineage.** On point processes, the q-axis was never a
   frequency axis. In E1 each band was a different selection window over one linearly rescaled list; E2
   removed even that. G3's wording holds: "flat up to truncation".
2. **v2 completes E2's arithmetic.** φ_k = {t_k·f} mod 1, with m_n and S(nf), is the step E2 omitted. It is
   the instrument the "PLL bank" name always implied for impulse-train input.
3. **E0's discarded "bias" was phase sensitivity,** which is the kind of thing v2 sets out to read.
   But E0 read a **chirp-embedded waveform**. Its phase structure belongs to the embedding, not to a point
   process, so nothing from E0 transfers to v2 as evidence. The §6.3 "prime-related positions" reading stays
   UNVERIFIED.
4. **Every legacy engine has the units defect.** Its base frequency is fixed in the unit of t: fc_ref =
   115.55 "Hz" applied to zero heights in E0/E1, fc_ref = 1.0 in E2, 1-unit bins in v4. This is the f_base
   amendment's target.
5. **Task 0b candidates surfaced here:**
   - **2π units mismatch** between a modelled selection function and the device it models (E1 vs E0).
   - **An undocumented change of a load-bearing map in a packaging commit** (E1 → E2, `61423ad2`).
   - **Global-mean unfolding in the founding spec's SFF.**

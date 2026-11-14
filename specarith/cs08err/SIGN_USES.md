# Where each CS08 sign is used in the repo (for one-pass propagation)

Branch `specarith`, as of 2026-11-09. If the authors say a sign is a convention, or that the printed form is right, change
every **defining site** below. Then rerun the checks listed, and re-read each dependent result. Paths are relative to
`specarith/`. Located by grep for `def S13`, `def Astar`, `(1 - T1 - T2)` and the importers of the cs4 evaluators.

## E1: A*'s local factor, used as p^{−Σ}(1 − T₁ − T₂) (the corrected form)

**Defining sites** (every implementation of A*):

| file | line | what |
|---|---|---|
| `cs4/cs4lib.py` | 244–271 (`Zeta.Astar`, factor at 254) | reference transcription, mpmath near the removable pole |
| `cs4/cs4fast.py` | 129–163 (`FastZeta.Astar`, factor at 138) | vectorised; θ-integral at the resonance |
| `cs4/cs4ref.py` | 108–120 (`ZetaRef.Astar`, factor at 118) | 50-digit reference |
| `cs4/route_a_gpu.py` | 57–75 (`GPUZeta.Astar`, factor at 72) | GPU copy |

**Inherit a defining site:**
- `cs4fastc.FastZetaCached.AstarK` (memoises `FastZeta.Astar`);
- `cs4lr.LongRangeZeta`;
- `cs4split.Zetap` (from `cs4lib.Zeta`).

**Checks to rerun:**
- `cs4/check_zeta.py` Z3 (results/check_zeta.json; line 91 holds both forms: its red path);
- `cs4/check_ratios_j.py` (J₂₂ against the definition);
- `cs08err/s3_internal.py e1`;
- `cs08err/cs08_e1_check.py` (standalone; encodes both brackets and the definition; attached to the author note).

**Dependent results.** Every ζ ρ₄ in the repo: the Stage 2 prediction (tag `ph2s-stage2-prediction`, `gs_zeta*`,
`results/gs_zeta_fix4/`), route (a), L3's C(r), the follow-ups. The corrected form was used from the start (CS08_ERRATUM
§3), so a ruling for the printed form would change all of them. Note that the printed product has no finite value
(ERRATA_CS08_DESIGN.md, S2 for E1).

## E2: J₁₃'s prime-sum term, used as +Σ_p (the corrected sign; fixed 2026-10-11)

**Defining sites:**

| file | line | what |
|---|---|---|
| `cs4/cs4lib.py` | 236–242 (`Zeta.S13`) | reference transcription; comment names the erratum |
| `cs4/cs4fast.py` | 122–127 (`FastZeta.S13`) | vectorised |
| `cs4/cs4ref.py` | 100–106 (`ZetaRef.S13`) | 50-digit reference |

**Inherit a defining site:**
- `cs4fastc.FastZetaCached.S13K`;
- `cs4lr.LongRangeZeta`;
- `cs4split.Zetap`;
- `route_a_gpu.GPUZeta` (from `FastZeta`, no override).

**Sign flipped on purpose** (red paths, leave as they are):
- `cs4/check_ratios_j.py` 111–127 (monkey-patches `FastZeta.S13` to the printed sign);
- `cs08err/scoping_probe.py`;
- `cs08err/s3_internal.py` (`S13Printed`).
- `cs08err/deltalib.py` (`delta_rho4` = printed − corrected = −2·ΣS13/ℓ⁴; it assumes the corrected sign is +, and is used by `s2_power.py` and `s3_internal.py e2one`).

**Checks to rerun:**
- `cs4/check_ratios_j.py` (J₁₃ against the definition, and the coincidence probe);
- `cs4/check_s13_stage2.py`;
- `cs4/compare_fix4.py`;
- `cs08err/s3_internal.py e2one` (stage-1 run defective; see ERRATA_CS08_DESIGN.md "Stage 1 outcome");
- `cs08err/check_errata_packet.py` (and `--red`).

**Dependent results:**
- Stage 2's sealed prediction. It was computed with the printed sign, then recomputed with the corrected one:
  `results/gs_zeta_fix4/` and `compare_fix4.json`. Nothing moves by more than 1.2e-9 (CS08_ERRATUM §4.1).
- L3's C(r): +1.5e-6 to +5.4e-6 RMS.
- Route (a)'s spacing law. It evaluates ρ₄ unwindowed at short range, and this is where the sign matters.

## Documents that state either erratum (text to update with any reply)

- `cs4/CS08_ERRATUM.md` (the record)
- `cs08err/` (this packet)
- `cs4/GS_ZETA_RESULTS.md`
- `cs4/STAGE2_ABLATION_DESIGN.md`
- `ph2s2/PH2S_STAGE2_FINDINGS.md` (post-release note)
- `OPEN_LEADS.md`
- `MORNING_2026-10-10.md` (journal check, 14:30)
- `RELEASE_NOTES_DRAFT.md`
- `RELEASE_NOTES_v2026.10.29_DRAFT.md`
- `ph2/PH2_DECISIONS_2026-10-07.md` (rulings)
- Released metadata that carries the errata: release v2026.10.11 (§1–§3) and v2026.10.12 (§4), whose CITATION.cff and
  .zenodo.json name "the CS08 erratum".
- **Not checked here:** published Zenodo records and the GitHub/Forgejo release pages. Updating those is Will's.

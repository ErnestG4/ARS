# ARS — Arithmetic Resonance Spectrograph

ARSv2: the greenfield successor to the original ARS line.

The legacy instrument's frequency axis collapsed to one point: every Farey band read the same globally
normalised spacing histogram. ARSv2 rebuilds the instrument around the object a phase-locking bank actually
reads: the structure factor S(f), sampled along the arithmetic (Farey) axis. It then re-reads the legacy
claims through it. The purpose is understanding, not publication.

- `briefs/ENGINE_REPAIR_BRIEF.md` — the founding brief, filed verbatim, with the 2026-10-16 amendments.
- `LEGACY.md` — the frozen legacy tree, the read-only worktree, and the commit it is pinned to.

Nothing is pushed or published without Will.

## History of this repository

- **Until 2026-10-30, this repository (GitHub `ErnestG4/ARS`, Forgejo `Combust/ARS`) held the original ARS line.**
  - That line is frozen on the `legacy` branch, at tag `legacy-final` = `fe91766`.
  - Every cited legacy hash still resolves there, including the `LEGACY.md` pin.
- **`main` is now ARSv2.** It is a separate history, started 2026-10-16, with its engine seal at tag `engine-v2-seal`.
  - The H1 mechanistic read's seal is tag `h1-mech-seal`.
  - Legacy results are provenance, not v2 passes.
- **`specarith` is a standalone branch with no merge target.** It shares no history with this `main`, so do not open
  pull requests from it into `main`.

## License

AGPL-3.0-or-later. See `LICENSE`. Author: combust.

# Text the ARSv2 Zenodo record must carry

`.zenodo.json` and `CITATION.cff` were drafted on 2026-11-05 (Will: "Then the Zenodo record"), following
`ARS_switch_tools/REBUILD_SESSION_REQUESTS.md` item 4: AGPL-3.0-or-later, author combust, combust@thespot.chat in
`CITATION.cff`. **The wording is Will's call.** The record is made only after Will pushes; nothing here is uploaded.
The `notes` field of `.zenodo.json` carries items 1 and 2 verbatim.

1. **H1 reads A0, A0b, A1, A2** (Will 2026-11-04): “Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.” This holds for each of the four reads. No verdict changes.
   (`reread/REREAD_FINDINGS.md`, `OPEN_LEADS.md` item 3.)
2. **H1 mechanistic report** (Will 2026-11-04): “Seal commit 1f948bc, git date 2026-10-31 14:59:04 −0700. The git date is not externally verified. Externally timestamped at block 974615 (2026-11-05 03:00 UTC), five days after the git date. The timestamp proves the seal’s content existed by that block, before the read. No gate statistic or verdict was computed or viewed on the production replicates or on real spikes between the seal and the read. After the seal, gate statistics and verdicts were computed only on synthetic inputs, by the M4 witness (eb8bca5) and the §9.F dry runs (c168750, dryrun_M10) that the rule requires. The chunk store holds replicates only.”
   (`reread/H1_MECH_REPORT.md`; the receipts and their verification are in `reread/timestamps/`.)
3. **Third-party material.** `inputs/stimulus/allen/` holds stimulus presentation tables exported from the Allen
   Brain Observatory Visual Coding Neuropixels dataset (Siegle et al. 2021, doi:10.1038/s41586-020-03171-x; the Allen
   Institute's terms of use apply). No spike data and no literature PDFs are tracked. `inputs/sources/SOURCES.md` lists
   the sources read; the PDFs and their extracted text are git-ignored.

**Will's rulings (2026-11-05).**
- **Title:** the legacy record's, exactly: “ARS — Arithmetic Resonance Spectrograph” (em dash U+2014, as served by the Zenodo API for 23322177). It is
  used in `.zenodo.json`, `CITATION.cff` and the README.
- **Release:** exactly one GitHub release, after the merger, with `.zenodo.json` final on `main`. Will checks the
  Zenodo integration toggle first.
- **A new version of the legacy ARS record**, published after the merger. The version notes (`.zenodo.json` `notes`,
  first sentence) state that v1 results are provenance, not v2 passes.
- **LICENSE kept** (9a86f64).
- **SPDX identifier and creator match legacy ARS.**
  - The legacy record: `agpl-3.0-or-later`, creator `combust`.
  - The legacy repo: `CITATION.cff` `AGPL-3.0-or-later`, author `combust`; README "See `LICENSE`".
  - Now `.zenodo.json` reads `agpl-3.0-or-later` / `combust`, `CITATION.cff` `AGPL-3.0-or-later` / `combust`, and
    README "AGPL-3.0-or-later. See `LICENSE`. Author: combust."

**The legacy record is linked through Zenodo's GitHub integration** (checked 2026-11-05 on the public API).
- **The record.** Concept DOI 10.5281/zenodo.23074108, six versions (2026.09.30, .10.07, .10.09, .10.09.1, .10.11,
  .10.12).
- **The evidence.** Each version holds exactly one file, `ErnestG4/ARS-<tag>.zip`: the archive the integration makes
  from a GitHub release of `ErnestG4/ARS`. The first version is also archived in Software Heritage.
- **No later version exists,** so the 2026-10-29 hand-built bundle was never uploaded.
- **So publishing a GitHub release on `ErnestG4/ARS` after the merger creates the ARSv2 version automatically.**
  - It lands under the same concept DOI, and nothing is uploaded by hand.
  - The integration reads `.zenodo.json` at the release's tag. The file must therefore be final on `main` before the
    release is published.
  - Any published release triggers a version, so no other release is made in the meantime.
- **Not checkable from here:** whether the repository's toggle is still on in Will's Zenodo account (GitHub settings
  in Zenodo). Will confirms it before the release.

**Pre-push grep (2026-11-05).** The metadata files (`.zenodo.json`, `CITATION.cff`, this file, `README.md`,
`LICENSE`) have 0 matches. The tracked-file result is in `runs/PREPUSH_GREP_2026-11-05.md`.

**Open for Will.**
- **Title and description:** Will's wording.

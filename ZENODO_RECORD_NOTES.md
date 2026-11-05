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

**Open for Will.**
- **New record or new version?** Is ARSv2 a new version under the legacy ARS concept DOI, or a separate record? The
  legacy `.zenodo.json` (version 2026.10.12) stays on `legacy`.
- **LICENSE file.** ARSv2 had no `LICENSE` file. One is added in its own commit: the AGPL-3.0 text from Kyklophoria,
  byte-identical to the legacy ARS `LICENSE`. It can be dropped before the push if Will prefers.
- **Title and description:** Will's wording.

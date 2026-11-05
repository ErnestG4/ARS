# H1 mech pre-read, 2026-11-04 (Will: F12conf and F4 accepted as complete at 8c9ec03)

- **M9 witness**, recorded in `m9_split/M9_final_check.json`. Both chunks are byte-identical by whole-file `cmp`
  when char runs with the workstation's labels. They were accepted under the M7 sha `2f11bdce…`, which is kept for
  F12conf.
- **M10**, the cost checkpoints counted per launch:
  - code `060bb59`, record `62bea88`; the diff guard is exactly the two `jobs.py` lines;
  - sha `6fc7cd25` is kept for every block; manifest `64bb194e`;
  - verify: 52,768 chunks, 0 missing;
  - specarith's queue doesn't share the logic.
- **(b) Stamps:**
  - tag `h1-mech-seal` (object `ae4a4fb`, created today) on the seal commit `1f948bc` (2026-10-31 14:59:04 -0700);
  - seal stamp submitted 17:30, receipt committed in `bc15cc5`;
  - pre-read stamp (HEAD `34bac43`, chunk-store hash list `2a71529b`) submitted 17:38, receipt in `358c99e`;
  - both are pending Bitcoin attestation. `runs/h1mech_ots_verify.py --upgrade` refuses until then (seen 17:3x).
- **(a)** PASS (`runs/preread_check.py`):
  - 25 read-path files are byte-identical to the seal;
  - `config.py` and `jobs.py` differ only in the recorded M5–M10 lines. The read sets its own cap (6 GB) and never
    runs the worker or the cost model.
- **(c)** PASS:
  - the §9.F dry run reran on the M10 code into `dryrun_M10/` (`runs/dryrun_m10_2026-11-04.sh`); synthetic
    stand-ins only;
  - `cmp`: 5 files, 5 identical; timings only in the sidecars;
  - its 17 assembled and read files equal the sealed dry run's, except the provenance labels (code sha, manifest
    sha, code commit, rule commit) in `ASSEMBLED.json` and the two `summary.json` files.
- **(d)** PASS: the store (105,536 files) is backed up to `spot:/mnt/data/backups/arsv2_h1mech_chunks_2026-11-04/`.
  `sha256sum -c` passes on spot and locally.
- **The read-report sentence is not true as worded, so it is not written; reported to Will.**
  - After the seal, gate statistics and verdicts were computed and seen on synthetic inputs, as the rule requires:
    - the M4 witness (`eb8bca5`): `max_Ch` thresholds and PASS/INERT verdicts on synthetic trains;
    - the §9.F dry runs (`c168750` and `dryrun_M10`): assembly plus a verdict tally on 4 synthetic stand-in units.
  - None has been computed on the production replicates or on real spikes.
- **Disclosures:** A0, A0b, A1 and A2 in `REREAD_FINDINGS.md`, `OPEN_LEADS.md` item 3, and `ZENODO_RECORD_NOTES.md`.
  ARSv2 has no `.zenodo.json` yet. Standing OTS rule: `DECISIONS.md` 2026-11-04.
- Gate assembly and the read have **not** started: they wait for (b) and for Will's ruling on the sentence.

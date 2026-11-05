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

## 20:17 PST: both receipts Bitcoin-attested; checklist (b) passes

- The watch saw both receipts attested at 20:17 (it upgraded every 20 min from 17:31).
- `runs/h1mech_ots_verify.py --upgrade` on each stamp: all four checks true. Records are in `*_VERIFY.json`.
  - Earliest attestation for both: block **974615**, hash
    `00000000000000000000ea11b5840eb737cfc610e99f8f23ba41900257e2f03b`, 2026-11-05 03:00:14 UTC
    (2026-11-04 19:00:14 PST). The merkle root `717bde5f…` matches on blockstream.info and mempool.space.
  - A second attestation at block 974617 (03:31:45 UTC) also matches on both.
  - The seal manifest re-derives at `h1-mech-seal` (36 of 36 paths); the pre-read manifest at `34bac43` (36 of 36).
- `runs/preread_check.py`: (a) (b) (c) (d) all PASS, exit 0.
- `ots upgrade` left `.bak` copies of the pending receipts; each was byte-identical to the committed version, so
  they were removed.
- Gate assembly and the read are still **not** started: they wait for Will's ruling on the read-report sentence.

## 21:07–21:38 PST: the read (Will's "Go", 2026-11-04)

- Will accepted the read-report sentence with one clause added; it is in `REREAD_FINDINGS.md` verbatim.
- `runs/read_h1mech_2026-11-04.sh`: the sealed launcher's `assemble` (exit 0; sections all true; 0 chunks missing),
  then `read` (doubleread exit 0). All output went to `reread/results/H1/mech/read_logs/`, and only the exit codes
  were seen until `compare.json` was read.
- **`cmp: 222 files, 222 identical, 0 differ, 0 unpaired`.** Outcome READ. Read 1 took 996 s, read 2 813 s.
- "Through the queue": spot's queue cannot run this read, because the real spikes (the Allen cache) are on the
  workstation only. So the read ran locally through the sealed launcher, read 1 then read 2. Will confirmed the
  workstation is open.
- Verdicts as sealed and the post-hoc observations: `reread/REREAD_FINDINGS.md`, "H1 mechanistic report READ".

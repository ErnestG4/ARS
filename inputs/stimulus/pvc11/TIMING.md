# pvc-11 stimulus timing: what the data files contain (Will 2026-10-20: timing fields only, never spikes)

**Method.** `fieldnames.py` reads each spike file's MAT-v5 header and decompresses only the first 8 KiB of each
variable's zlib stream. That covers the array header, the name and the struct field-name block. No field's data is
decoded.

**Result** (`fieldnames.json`).
- Every gratings file (monkeys 1–3) and every spontaneous file (monkeys 1–6) holds one struct, `data`, with
  exactly four fields:
  - `EVENTS`: spike times per neuron, grating and trial;
  - `CHANNELS`;
  - `MAP`: the electrode map;
  - `SNR`.
- There is no event-code field, no stimulus channel, and no trial-onset or trial-time field.
- The six movie files did not parse with this header reader (a different MAT layout). They are not needed for H1
  (gratings) and were not pursued.

**What can and cannot be recovered.**
- **Trial-relative onset is implicit.** The dataset's own script (`script_mean_firing_rates_gratings.m`) bins
  `data.EVENTS{neuron, grating, trial}` with `edges = 0.28:0.001:1.28` and states "each gratings was shown for
  1.28s". So EVENTS is aligned to grating onset at t = 0, with a 1.28 s presentation. CRCNS confirms the 1.28 s.
- **Absolute onset times and the blank interval are not in the files.** They are not in the local documentation
  or on the CRCNS About page either.

**Ruling applied (Will 2026-10-20): H1 on pvc-11 is unreadable under engine v2,** and the H1 rule is scoped to
Allen. Recorded for Will, not acted on: a within-trial PSTH unfold (ENGINE_V2_SPEC §3.2) needs only the
trial-relative onset and duration, which the alignment gives. The missing items (absolute onsets, blank interval)
are what a session-clock physical-mode read would need. Whether the within-trial alignment is enough to make
pvc-11 readable for H1's class readout is Will's call. Until then pvc-11 stays unreadable.

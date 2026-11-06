# Open leads (not findings)

Each lead says what it is, why it is only a lead, and what would settle it.

1. **The legacy "q = K pooling artefact" may be a stride artefact (F12), not pooling (F10).**
   - *Why only a lead.* The F10 red-path test never fails on the defective code: K = 10 merged GUE bulks
     show no q = K spike in normalize=True RF. So F10 is UNTESTED (test defective).
   - *Observation behind the hypothesis.* The legacy survey path stride-decimates the merged sequence
     (`phase34c/survey_engine.py:cap_events`) with a stride of about the pool size. That was not part of the
     F10 construction.
   - *Settle by:* a sealed test that adds the `cap_events` decimation to the F10 construction, and a version
     with pooling but no decimation.
2. **The reason the real PLL (E0) was abandoned is unverified.**
   - `RESULTS.md` §6.5 says the measured PLL "adds ~0.13 KS in the GOE direction". But the analytical path
     (E1) it was compared against admits each band's zeros through a window that omits 2π relative to the
     Hz-mixing PLL (`archaeology/TASK0_LINEAGE.md`). The two paths therefore saw different zero sets per band.
   - *Settle by:* after the v2 gates pass, re-running E0 against an E1 window corrected by 2π, on the same
     zeros.
3. **The H1 reads A0, A0b, A1 and A2 have no external timestamp** (disclosure, Will 2026-11-04; not a lead).
   - Each was Sealed in git before the read; not externally timestamped. ‘Seal before read’ for this read rests on local git history only.
   - *Why it stays open.* It cannot be settled after the fact. No verdict changes.
   - *Since 2026-11-04:* every ARSv2 seal is OpenTimestamps-stamped and Bitcoin-attested before its read (DECISIONS.md,
     2026-11-04). The H1 mechanistic seal (`h1-mech-seal`) is the first.
4. **H1 mech: 11/221 units have the F4 statistic above c*_g, every family at an odd multiple of f_base/2** (post-hoc,
   descriptive; Will 2026-11-05).
   - F4 reads INAPPLICABLE as sealed (a dead 2/5 power cell), so this is a statistic in the record, not a finding.
   - The metadata check (`reread/H1_MECH_REPORT.md` III.2) finds no period-two structure in conditions, blanks,
     durations or frame counts.
   - The onsets alternate at the microsecond level (≤ 18 µs). That alternation appears in sessions with and without
     the 11 units.
   - Recorded (Will 2026-11-05): “stimulus tables ruled out; unit-level alternation (e.g. adaptation) remains,
     untested, fresh data only.”
   - *Why it stays open.* No successor is read on these data. Any F4 successor is sealed for fresh data only (Will).
5. **The F4 confound arms R2/R4 refuse about half their replicates by construction** (H1_MECH_REPORT.md III.4).
   - `gen.span_gamma` draws a fixed count from t0, so the train overruns the epoch about half the time, and λ̂_LOO's
     grid then refuses.
   - *Before reuse:* generate on the span and stop at t1, then re-seal.

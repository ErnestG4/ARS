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

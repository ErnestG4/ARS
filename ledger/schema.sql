-- ARSv2 claim ledger (Task 2), SQLite. DRAFT schema -- committed before any row is written.
-- One row per claim currently standing in the legacy README / EPISTEMIC_STATE.md / RESULTS.md at the pin
-- (fe9176617e13), plus the claims the brief names. Every dependency and flag carries an evidence grade:
--   TEST    a sealed test ran on the code and its result is banked in this repo
--   SESSION re-checked by the main CC session against the pinned source, check recorded (a model check)
--   READER  a subagent reader's disposition only
-- A claim whose support includes only READER-grade rows cannot reach status 'cleared' (DECISIONS 2026-10-16).

PRAGMA foreign_keys = ON;

CREATE TABLE claim (
  id              TEXT PRIMARY KEY,           -- e.g. 'H1', 'DSI', 'F1F0', 'H2', 'BRODY_CLUSTER', 'AM_FIB', 'P7', ...
  text            TEXT NOT NULL,              -- the claim as the legacy record states it (quoted)
  source          TEXT NOT NULL,              -- doc:line at the pin where it stands
  legacy_status   TEXT NOT NULL,              -- the legacy label (LOCKED, load-bearing, exploratory, withdrawn, ...)
  verdict_statistic TEXT,                     -- the statistic the verdict actually rests on (traced, not assumed)
  scope_rule      TEXT,                       -- brief Task 2 scope rule outcome, e.g. 're-scoped: local spacings are X-like'
  status          TEXT NOT NULL DEFAULT 'open'
                  CHECK (status IN ('open','flagged','re-scoped','non-evidence','withdrawn','withdrawn · provenance-missing','cleared','not supported')),
  status_reason   TEXT,
  status_grade    TEXT CHECK (status_grade IN ('TEST','SESSION','READER')),
  decided_in      TEXT,                       -- commit or DECISIONS.md entry that set the status
  trace_status    TEXT CHECK (trace_status IN ('TRACED','PARTIAL','NO_CODE','NOT_APPLICABLE'))
);

-- claim -> producing script -> functions -> data -> engine version -> unfolding -> statistic
CREATE TABLE dep (
  claim_id  TEXT NOT NULL REFERENCES claim(id),
  kind      TEXT NOT NULL CHECK (kind IN ('script','function','data','engine','unfolding','statistic','calibrator','threshold')),
  ref       TEXT NOT NULL,                    -- path[:function], data path + sha256, engine name, ...
  rev       TEXT,                             -- legacy commit the ref is read at
  note      TEXT,
  grade     TEXT NOT NULL CHECK (grade IN ('TEST','SESSION','READER')),
  PRIMARY KEY (claim_id, kind, ref)
);

-- Brief flags plus Task 0b families. A flag points at the evidence that raised it.
CREATE TABLE flag (
  claim_id  TEXT NOT NULL REFERENCES claim(id),
  flag      TEXT NOT NULL,                    -- 'joint_q_profile', 'rf_physical_time', 'global_mean_nonstationary',
                                              -- 'calibrator_radius', 'F01'..'F21', 'fail_open_on_path', ...
  evidence  TEXT NOT NULL,                    -- file in this repo (e.g. sweep/redpath/sites/<id>.json, VERIFIED.md#V3)
  grade     TEXT NOT NULL CHECK (grade IN ('TEST','SESSION','READER')),
  effect    TEXT,                             -- what the flag can move (marginal / long-range / threshold / verdict)
  PRIMARY KEY (claim_id, flag, evidence)
);

-- Task 0b sites, imported from sweep/dispositions.jsonl + redpath results
CREATE TABLE site (
  id          TEXT PRIMARY KEY,               -- family:path:blob
  family      TEXT NOT NULL,
  path        TEXT NOT NULL,
  blob        TEXT NOT NULL,
  disposition TEXT NOT NULL CHECK (disposition IN ('FP','SHAPE')),
  record      TEXT,                           -- REPORTED / MISSED (READER grade, clears nothing)
  test_result TEXT,                           -- RED / GREEN / UNTESTABLE / UNTESTED / NULL
  test_ref    TEXT,
  grade       TEXT NOT NULL CHECK (grade IN ('TEST','SESSION','READER'))
);

CREATE TABLE claim_site (
  claim_id TEXT NOT NULL REFERENCES claim(id),
  site_id  TEXT NOT NULL REFERENCES site(id),
  how      TEXT,                              -- on the producing call path / calibrator of / threshold source
  PRIMARY KEY (claim_id, site_id)
);

-- Guard: 'cleared' needs at least one non-READER dependency and no unresolved TEST-grade RED flag.
CREATE TRIGGER no_reader_only_clear BEFORE UPDATE OF status ON claim
WHEN NEW.status = 'cleared' AND NOT EXISTS (SELECT 1 FROM dep WHERE claim_id = NEW.id AND grade != 'READER')
BEGIN SELECT RAISE(ABORT, 'cannot clear a claim supported only by READER-grade evidence'); END;
CREATE TRIGGER no_insert_cleared BEFORE INSERT ON claim
WHEN NEW.status = 'cleared'
BEGIN SELECT RAISE(ABORT, 'insert claims as open; clear them by UPDATE after their dependencies exist'); END;

-- Round 59 (PATTERNS.md A9.5): structural tags on sites, e.g. 'lattice-sensitive: locks on rigid input' on F22
-- SHAPE groups whose positional cells are anchored at the data's origin and not averaged over a full cell.
CREATE TABLE site_tag (
  site_id  TEXT NOT NULL REFERENCES site(id),
  tag      TEXT NOT NULL,
  rule     TEXT NOT NULL,                     -- the structural rule and its clauses as applied
  note     TEXT,                              -- stride / anchor detail; readings for Will
  PRIMARY KEY (site_id, tag)
);

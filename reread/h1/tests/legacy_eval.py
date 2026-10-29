"""Subprocess helper: evaluate the PINNED legacy _partial_spearman (phase24/run_h1.py) and meta_analyse
(phase22b/pass_a_recording_blocked.py) on synthetic arrays read from stdin (JSON), live trees blocked, audit run.
Prints JSON. Never touches data."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1 import config as CF  # noqa: E402
from reread.h1 import legacy_h1 as LH  # noqa: E402

archive, _ = LH.ensure_archive(CF.PIN, CF.ALLEN_CACHE)
LH.install_blocker(archive, archive / "phase24")
sys.path.insert(0, str(archive / "phase22b"))
import run_h1  # noqa: E402
import pass_a_recording_blocked as PA  # noqa: E402

LH.audit(archive)
req = json.loads(sys.stdin.read())
out = dict(partial=[list(run_h1._partial_spearman(*c)) for c in req["partial"]],
           partial_pa=[list(PA._partial_spearman(*c)) for c in req["partial"]],
           meta=[PA.meta_analyse(r, n) for r, n in req["meta"]],
           files=dict(run_h1=run_h1.__file__, pass_a=PA.__file__))
print(json.dumps(out, default=float))

"""H1 re-read pipeline (reread/H1_RULE.md). The one place the import path is set: ARSv2 (engine/, gates/ as a
namespace package) and gates/ itself (gates/nmin.py and gates/negatives.py import their siblings top-level)."""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(_ROOT), str(_ROOT / "gates")):
    if _p not in sys.path:
        sys.path.append(_p)

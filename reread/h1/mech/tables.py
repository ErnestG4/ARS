"""The session's drifting-grating table, opened two ways (timing only; never spikes):

  pres  reread.h1.data.load_presentations (pandas; sha256 checked against inputs/stimulus/MANIFEST.json): A2's path,
        used for the unfolded features (F1, F2) and F5, so their objects are A2's exactly.
  sc    gates/negatives.schedule (csv module, exact float parse): the D22 path, used for F3 and F4 so the λ̂_LOO read is
        byte-identical to gates/g2_lock_d22.py's arm (ii). The same CSV file, whose sha256 is checked here too.

The two parsers differ by <= 1 ulp in some start/stop times (BUILD_NOTES I3); each feature uses one of them throughout.
`first_n` truncates the table to its first n presentations (tests and the cheap dry-run input only).
"""
import hashlib
from functools import lru_cache
from pathlib import Path

import numpy as np

from reread.h1 import config as H1, data as D
from reread.h1.mech import config as CF
import negatives as Ng  # noqa: E402  (gates/negatives.py)


class Table:
    def __init__(self, session_id, pres, sc, sha256, path, first_n=None):
        self.session_id = int(session_id)
        self.pres = pres
        self.sc = sc
        self.sha256 = sha256
        self.path = path
        self.first_n = first_n
        self.labels = list(pres["condition"])
        st, sp = sc["start"], sc["stop"]
        if np.any(sp[:-1] > st[1:]):
            raise RuntimeError(f"session {session_id}: presentations overlap")
        self.gaps = [(float(a), float(b)) for a, b in zip(sp[:-1], st[1:]) if b > a]
        self.span = float(sc["t1"] - sc["t0"])
        self._lines = None

    @property
    def lines(self):
        """F3's named list at f_max = 2 Hz: D20 timing lines ∪ D17's k·f_base, m·TF (gates/negatives.named_lines_d20)."""
        if self._lines is None:
            self._lines = Ng.named_lines_d20(self.sc, CF.F_MAX)
        return self._lines

    def lines_full(self):
        return Ng.named_lines_d20(self.sc, CF.F_MAX, full=True)

    def tf_lines_above(self, f_lo=CF.F_MAX, f_hi=CF.F3_LIST_MAX_HZ):
        """m·TF above 2 Hz (listed and marked by F3, never read), up to f_hi."""
        out = []
        for tf in sorted(set(self.sc["tf"][~np.isnan(self.sc["tf"])].tolist())):
            m = 1
            while m * tf <= f_hi + 1e-9:
                if m * tf > f_lo + 1e-9:
                    out.append(dict(f=float(m * tf), tf=float(tf), m=m))
                m += 1
        return sorted(out, key=lambda d: (d["f"], d["tf"]))

    def record(self):
        return dict(session_id=self.session_id, csv=str(self.path), sha256=self.sha256, n=len(self.labels),
                    first_n=self.first_n, t0=float(self.sc["t0"]), t1=float(self.sc["t1"]), f_base=float(self.sc["f_base"]))


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@lru_cache(maxsize=16)
def load_table(session_id, first_n=None, stimulus_dir=str(H1.STIMULUS)):
    sid = int(session_id)
    pres, rec = D.load_presentations(sid, Path(stimulus_dir))
    ng_path = Ng.ROOT / f"inputs/stimulus/allen/session_{sid}/drifting_gratings_presentations.csv"
    if Path(rec["path"]).resolve() != ng_path.resolve():
        raise RuntimeError(f"A2's table {rec['path']} is not the D22 path's {ng_path}")
    if _sha(ng_path) != rec["sha256"]:
        raise RuntimeError(f"{ng_path}: sha256 differs from the MANIFEST-checked table")
    sc = Ng.schedule(f"session_{sid}")
    if len(sc["start"]) != len(pres):
        raise RuntimeError(f"session {sid}: the two parsers read different row counts")
    if first_n is not None:
        n = int(first_n)
        pres = pres.iloc[:n].reset_index(drop=True)
        sc = {k: (v[:n] if isinstance(v, np.ndarray) else v) for k, v in sc.items()}
        sc["f_base"] = 1.0 / float(np.median(np.diff(sc["start"])))
        sc["t0"], sc["t1"] = float(sc["start"][0]), float(sc["stop"][-1])
    return Table(sid, pres, sc, rec["sha256"], rec["path"], first_n)


def condition_rates_needed(tab):
    """The (orientation, TF) conditions of the table, as reread.h1.data.condition_labels names them."""
    return sorted({lab for lab in tab.labels if lab != "blank"})

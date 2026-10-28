"""Gate harness (ENGINE_V2_SPEC.md §7-§8): seeds, simultaneous equivalence intervals, chunked checkpoints with
byte-identical resume, a memory cap, the pinned environment and the T17-self import audit."""
import hashlib
import json
import os
import platform
import resource
import sys
import sysconfig
import zlib
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "gates" / "results"
sys.path.insert(0, str(ROOT))


def cap_memory(gb):
    """RLIMIT_AS cap for this process (brief Compute guards). Sets the soft limit only: a pool worker that runs tasks
    of different sizes must be able to move its cap (2026-10-27: setting the hard limit too made a worker that had run
    a 4 GB task refuse a 6 GB one, which crashed the D21 diagnostic's pass 1)."""
    lim = int(gb * 2 ** 30)
    hard = resource.getrlimit(resource.RLIMIT_AS)[1]
    resource.setrlimit(resource.RLIMIT_AS, (lim if hard == resource.RLIM_INFINITY else min(lim, hard), hard))


def mem_available_gb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) / 2 ** 20
    raise RuntimeError("MemAvailable not found")


# D18 fresh-seed bases (Will 2026-10-20): 20261020 N_min derivation; 20261021 fresh calibration; 20261022 fresh
# validation. The D1 bases (20261017 gate, 20261018 validation) are unchanged, so committed runs reproduce.
FRESH_DERIVE, FRESH_CAL, FRESH_VAL = 20261020, 20261021, 20261022
# D20 (Will 2026-10-21): the G2-lock re-run under timing-derived protocol lines; 20261023 is the H1 bootstrap's.
FRESH_D20_CAL, FRESH_D20_VAL = 20261024, 20261025


# D24 (Will 2026-10-28): the spec section 7 convergence run at 2x size. `--x2` on a gate's command line doubles its
# size (train length for stationary gates; replicates for schedule gates), writes to "<gate>.x2", and shifts every seed
# base by X2_SEED_SHIFT so the 2x run is disjoint from every earlier run (all earlier bases are 2026101x-2026104x).
X2 = "--x2" in sys.argv
SIZE = 2 if X2 else 1
X2_SEED_SHIFT = 1000


def x2_gate(name):
    return name + ".x2" if X2 and not name.endswith(".x2") else name


def rng(gate, *words, validation=False, base=None):
    if base is None:
        base = 20261018 if validation else 20261017
    if X2:
        base += X2_SEED_SHIFT
    return np.random.default_rng([base, zlib.crc32(gate.encode())] + [int(w) for w in words])


def environment():
    import scipy
    env = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
           "machine": platform.node()}
    try:
        import cupy
        env["cupy"] = cupy.__version__
    except ImportError:
        env["cupy"] = None
    return env


def audit_imports():
    """T17-self: every loaded module's file must be inside ARSv2, the stdlib or the venv. Raises otherwise."""
    p = sysconfig.get_paths()
    allowed = [str(ROOT.resolve()), p["stdlib"], p["platstdlib"], p["purelib"], p["platlib"]]
    bad = {}
    for name, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if not f:
            continue
        # the platform's sitecustomize lives in the stdlib dir as a symlink to /etc (Debian); judge the
        # unresolved path for that one module, resolved paths for everything else
        cand = Path(f) if name == "sitecustomize" else Path(f).resolve()
        if not any(str(cand).startswith(a.rstrip("/") + "/") for a in allowed):
            bad[name] = f
    if bad:
        raise RuntimeError(f"T17-self audit: modules outside ARSv2/stdlib/venv: {bad}")


def z_simultaneous(n_tests, conf=0.99):
    return float(stats.norm.ppf(1 - (1 - conf) / (2 * n_tests)))


def equivalence(means, ses, targets, margin, relative=False, conf=0.99):
    """Bonferroni-simultaneous `conf` intervals over all entries; pass iff every interval lies inside
    target +- margin (or target*(1 +- margin) when relative). Returns (passed, per-entry dict list)."""
    means, ses, targets = map(lambda a: np.asarray(a, float), (means, ses, targets))
    z = z_simultaneous(means.size, conf)
    lo, hi = means - z * ses, means + z * ses
    if relative:
        ok = (lo >= targets * (1 - margin)) & (hi <= targets * (1 + margin))
    else:
        ok = (lo >= targets - margin) & (hi <= targets + margin)
    rows = [dict(mean=float(m), se=float(s), target=float(t), lo=float(a), hi=float(b), ok=bool(o))
            for m, s, t, a, b, o in zip(means, ses, targets, lo, hi, ok)]
    return bool(ok.all()), rows, z


class Checkpoint:
    """Per-chunk results on disk; a rerun skips finished chunks, so resume is byte-identical."""

    def __init__(self, gate, tag):
        self.dir = RESULTS / x2_gate(gate) / "chunks" / tag      # D24: a 2x run never reuses 1x chunks
        self.dir.mkdir(parents=True, exist_ok=True)

    def run(self, n_chunks, fn):
        out = []
        for c in range(n_chunks):
            p = self.dir / f"chunk_{c:04d}.npy"
            if not p.exists():
                arr = np.asarray(fn(c))
                tmp = p.with_suffix(".tmp.npy")
                np.save(tmp, arr)
                os.replace(tmp, p)
            out.append(np.load(p))
        return np.concatenate(out, axis=0)


def write_result(gate, payload):
    d = RESULTS / gate
    d.mkdir(parents=True, exist_ok=True)
    payload = dict(payload, environment=environment())
    txt = json.dumps(payload, indent=1, default=float) + "\n"
    (d / "result.json").write_text(txt)
    return hashlib.sha256(txt.encode()).hexdigest()


PILOT_OFFSET = 1_000_000


def powered_R(per_rep, R_d1, margin, n_bins_hint=None, pilot_n=50):
    """D5: R = max(R_D1, ceil((2 z_sim SE1 / margin)^2)), SE1 = the pilot's worst per-replicate sd over bins.
    per_rep(r) returns the row's per-replicate bin vector. Returns (R, pilot record)."""
    P = np.array([np.atleast_1d(per_rep(PILOT_OFFSET + i)) for i in range(pilot_n)])
    sd = P.std(axis=0, ddof=1)
    nb = P.shape[1] if n_bins_hint is None else n_bins_hint
    z = z_simultaneous(nb)
    R = int(max(R_d1, np.ceil((2 * z * sd.max() / margin) ** 2)))
    return R, dict(pilot_n=pilot_n, worst_sd=float(sd.max()), z_sim=z, margin=margin, R_d1=R_d1, R=R)

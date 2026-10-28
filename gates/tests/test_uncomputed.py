"""Reproducing tests for gates/SWEEP_UNCOMPUTED.md (verdict fields SET BUT NEVER COMPUTED; D24 sweep, 2026-10-28).

One reproducing test per finding (A1..A7, B1, B2, C1..C4; A1 and A4 are parametrised over their sites). A reproducing
test DEMONSTRATES THE DEFECT on the code as it was at commit 93ec735 (the code that produced the committed
gates/results/** JSONs): it PASSES while the defect exists, i.e. it asserts the defective behaviour.

Harness.
  * Each gate script is loaded from `git show 93ec735:gates/<file>` into a pytest tmp directory, under a unique module
    name. Its sibling imports negatives / nmin / g0_cue are loaded from 93ec735 too (written next to it); common.py
    and engine/ come from the live tree (engine/ is byte-identical to 93ec735, checked by
    test_harness_engine_is_rev; common.py only gained the D24 --x2 flag, which must be off: '--x2' not in sys.argv).
  * Every test runs with common.RESULTS -> tmp_path, common.cap_memory / common.audit_imports -> no-ops (a pytest
    process must not get an RLIMIT_AS cap; the tmp-loaded scripts live outside ARSv2 and would trip the T17-self
    audit), and a stub `legacy` module in sys.modules (the pinned legacy archive is never imported).
  * No worker pools: where main() uses ProcessPoolExecutor it is replaced by an executor that runs nothing; the chunk
    .npy files it would have produced are written synthetically under the temporary RESULTS (or the script's `load`
    is monkeypatched). Nothing is written to the real gates/results/.

Live companions. For each finding a companion test runs the same check against the CURRENT working-tree gates/*.py
(or ledger/build.py) and asserts the defect is GONE. Where the live code is fixed the companion is a plain test; where
it is not, the companion is marked xfail(strict=True, reason='defect present in live code; fix pending'), so it
turns into a hard failure (XPASS strict) the day the fix lands and the marker has to be removed.

Single process; run with OMP_NUM_THREADS=2. About 3-4 minutes in all.
"""
import ast
import importlib.util
import itertools
import json
import shutil
import sqlite3
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
GATES = ROOT / "gates"
REV = "93ec735"
for _p in (str(GATES), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

assert "--x2" not in sys.argv, "gates/common.py reads --x2 from sys.argv at import; it must be off for these tests"
import common as C  # noqa: E402  (live gates/common.py)

assert not getattr(C, "X2", False)
from engine import contrast, refs, rigidity, sf, unfold, verdict  # noqa: E402

SIBLINGS = ("negatives", "nmin", "g0_cue")
XFAIL = pytest.mark.xfail(strict=True, raises=AssertionError, reason="defect present in live code; fix pending")
_COUNT = itertools.count()
_REV_CACHE = {}


# ----------------------------------------------------------------------------------------------------------- harness
def rev_text(rel):
    if rel not in _REV_CACHE:
        _REV_CACHE[rel] = subprocess.run(["git", "-C", str(ROOT), "show", f"{REV}:{rel}"], check=True,
                                         capture_output=True, text=True).stdout
    return _REV_CACHE[rel]


def live_text(rel):
    return (ROOT / rel).read_text()


def _exec(path, rev_siblings):
    """Execute a gate script as a fresh module. rev_siblings: its sibling imports resolve to the 93ec735 copies next
    to it (the live ones are hidden from sys.modules during the import and restored after)."""
    name = f"uncomputed_{path.stem}_{next(_COUNT)}"
    saved_path, saved = list(sys.path), {}
    if rev_siblings:
        for s in SIBLINGS:
            saved[s] = sys.modules.pop(s, None)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved_path                 # the script inserts its own directory at sys.path[0]
        if rev_siblings:
            for s in SIBLINGS:
                sys.modules.pop(s, None)
                if saved[s] is not None:
                    sys.modules[s] = saved[s]
    return mod


@pytest.fixture(scope="session")
def rev_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("gates_at_93ec735")
    for s in SIBLINGS:
        (d / f"{s}.py").write_text(rev_text(f"gates/{s}.py"))
    return d


@pytest.fixture
def load_rev(rev_dir):
    def _load(stem, text=None, as_name=None):
        p = rev_dir / f"{as_name or stem}.py"
        p.write_text(rev_text(f"gates/{stem}.py") if text is None else text)
        return _exec(p, True)
    return _load


def load_live(stem):
    return _exec(GATES / f"{stem}.py", False)


class NoPool:
    """Stands in for ProcessPoolExecutor: runs nothing (the chunks it would write are prebuilt by the test)."""

    def __init__(self, *a, **k):
        self.jobs = []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def map(self, fn, jobs, chunksize=1):
        jobs = list(jobs)
        self.jobs += jobs
        return iter(jobs)


def fake_legacy(classify="Poisson"):
    """Stub for gates/legacy.py: load() returns light stand-ins for the pinned toolkit; audit() is a no-op."""
    tk = types.SimpleNamespace()
    tk._classify = lambda sp: {"best": classify}

    def jqp(u, q_max=30):                      # calls tk._classify through the attribute, so G3's spy sees the bands
        band = np.linspace(0.1, 3.0, 200)
        return [tk._classify(band), tk._classify(band)]
    tk.joint_q_profile = jqp
    # p-adic v4 stub: identical per-prime values for every input, so the z of the real train vs surrogates is 0
    tk.padic_amplitude_v4 = lambda t, q_max=200: {"per_prime": {p: {"normalised": 1.0} for p in (2, 3, 5, 7)}}
    ac = types.SimpleNamespace(unfold_unit_mean=lambda t: np.asarray(t, float))
    m = types.ModuleType("legacy")
    m.load = lambda name: tk if name == "arithmetic_toolkit" else ac
    m.audit = lambda: None
    m.tk = tk
    return m


@pytest.fixture(autouse=True)
def sandbox(monkeypatch, tmp_path):
    res = tmp_path / "results"
    res.mkdir()
    monkeypatch.setattr(C, "RESULTS", res)
    monkeypatch.setattr(C, "cap_memory", lambda gb: None)
    monkeypatch.setattr(C, "audit_imports", lambda: None)
    monkeypatch.setitem(sys.modules, "legacy", fake_legacy())
    monkeypatch.setattr(sys, "argv", ["pytest"])
    assert not C.X2
    return res


def result(gate):
    return json.loads((C.RESULTS / gate / "result.json").read_text())


def write_json(gate, payload):
    d = C.RESULTS / gate
    d.mkdir(parents=True, exist_ok=True)
    (d / "result.json").write_text(json.dumps(payload))


def func_node(src, name, cls=ast.FunctionDef):
    tree = ast.parse(src)
    hits = [n for n in ast.walk(tree) if isinstance(n, cls) and n.name == name]
    assert hits, f"{name} not found"
    return hits[0]


def returns_of(fn):
    """The function's own `return` statements (not those of functions nested inside it)."""
    out, stack = [], list(ast.iter_child_nodes(fn))
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        if isinstance(n, ast.Return) and n.value is not None:
            out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def is_const(node, value):
    return isinstance(node, ast.Constant) and node.value is value


class SizeProbe:
    """Wraps an engine primitive: records the size of every input; for inputs of at least 1.9x the row's sealed size
    (i.e. the 2x run of spec section 7) it injects a defect, so an outcome read at 2x would differ."""

    def __init__(self, fn, sealed_n, defect):
        self.fn, self.sealed_n, self.defect = fn, sealed_n, defect
        self.sizes, self.fired = [], 0

    def __call__(self, x, *a, **k):
        n = int(np.asarray(x).size)
        self.sizes.append(n)
        r = self.fn(x, *a, **k)
        if n >= 1.9 * self.sealed_n:
            self.fired += 1
            r = self.defect(r, n)
        return r


DEFECTS = {
    "sf": (sf, "structure_factor", lambda S, n: np.asarray(S) * (1 + 1e-3 * n)),
    "rigidity": (rigidity, "rigidity", lambda r, n: dict(r, passes=not r["passes"])),
    "contrast": (contrast, "contrast_profile", lambda cp, n: dict(cp, argmax="0/1", max_Ch=-np.inf)),
}


def test_harness_engine_is_rev():
    """The live engine/ stands in for 93ec735's: every top-level function and class that existed in engine/ at 93ec735
    is source-identical in the live tree (additions such as D28's lattice_fires_segments are allowed; nothing the
    93ec735 scripts call may differ)."""
    import ast
    files = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", REV, "engine/"], capture_output=True,
                           text=True).stdout.split()
    for f in (x for x in files if x.endswith(".py")):
        old = subprocess.run(["git", "-C", str(ROOT), "show", f"{REV}:{f}"], capture_output=True, text=True).stdout
        live = (ROOT / f).read_text()
        def defs(src):
            t = ast.parse(src)
            return {n.name: ast.get_source_segment(src, n) for n in t.body
                    if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
        o, l = defs(old), defs(live)
        changed = [k for k in o if o[k] != l.get(k)]
        assert not changed, f"{f}: {changed} changed since 93ec735: the reproducing harness would not be faithful"


# ================================================================================================================== A1
def fake_circle_events(p, q, N, kappa=0.9):
    """Light stand-in for g0_known.circle_events (pure-Python tongue bisection, ~60 s): a period-q train with p
    unevenly placed crossings per period, i.e. a p/q-locked orbit. Size N, as the real one."""
    off = (np.arange(p) + 0.5) * q / p + 0.2 * np.sin(2 * np.pi * np.arange(p) / max(p, 1) + 1.0)
    k = np.arange(N)
    return (k // p) * q + off[k % p], p / q, (p / q - 1e-3, p / q + 1e-3)


A1_ROWS = [
    # gate, script, row function, argv row, sealed size of the row's input, probed primitive
    ("G0.Fibonacci", "g0_known", "row_fibonacci", "fibonacci", 10_000, "sf"),
    ("G0.circle", "g0_known", "row_circle", "circle", 10_000, "sf"),
    ("G0.picket", "g0_spectral", "row_picket", "picket", 10_000, "sf"),
    ("G0.lock", "g0_d14", "row_lock", "lock", 20_000, "contrast"),
    ("G0.zeta-rigidity", "g0_d14", "row_zeta", "zeta", 2_000, "rigidity"),
    # the witness here is the 20,000-event planted-lock train, the row's largest sealed input
    ("G0.Fibonacci-rigidity", "g0_d14", "row_fibonacci", "fibonacci", 20_000, "rigidity"),
]


def _a1_setup(gate, mod, monkeypatch):
    if gate == "G0.circle":
        monkeypatch.setattr(mod, "circle_events", fake_circle_events)
    if gate == "G0.lock":       # the 1,000-replicate null as prebuilt chunks at the committed q99 (read-only source)
        q99 = json.loads((GATES / "results" / "G0.lock" / "result.json").read_text())["null_q99"]
        d = C.RESULTS / "G0.lock" / "chunks" / "null"
        d.mkdir(parents=True)
        for c in range(1000 // 25):
            np.save(d / f"chunk_{c:04d}.npy", np.full((25, 1), q99))
    if gate == "G0.zeta-rigidity":
        d = C.RESULTS / "G0.zeta-rigidity"
        d.mkdir(parents=True, exist_ok=True)
        shutil.copy(GATES / "results" / "G0.zeta-rigidity" / "zeta_zeros_2000.npy", d / "zeta_zeros_2000.npy")


@pytest.mark.parametrize("gate,script,fn,row,n_sealed,prim", A1_ROWS, ids=[r[0] for r in A1_ROWS])
def test_A1_g0_convergence_literal_true(gate, script, fn, row, n_sealed, prim, load_rev, monkeypatch):
    """A1: the G0 row returns convergence as the literal True and main() ANDs it into the outcome.

    Static: every `return` of the 93ec735 row function has the literal True as its 5th value. Dynamic: the row's engine
    primitive is wrapped with a defect that fires only on inputs of >= 1.9x the sealed size (the 2x run of spec
    section 7). main() runs, never builds a 2x input (the probe never fires), and still writes
    convergence_agrees: true with a non-VOID outcome. For G0.picket a 2x replay (the 93ec735 source with N = 20,000,
    in the tmp copy) shows the injected defect is powered: at 2x the row FAILS, so an honest convergence check would
    have voided the row. G0.circle uses a light stand-in for circle_events (see fake_circle_events)."""
    src = rev_text(f"gates/{script}.py")
    rets = returns_of(func_node(src, fn))
    assert rets and all(isinstance(r.value, ast.Tuple) and is_const(r.value.elts[4], True) for r in rets)

    mod = load_rev(script)
    _a1_setup(gate, mod, monkeypatch)
    owner, attr, defect = DEFECTS[prim]
    probe = SizeProbe(getattr(owner, attr), n_sealed, defect)
    monkeypatch.setattr(owner, attr, probe)
    monkeypatch.setattr(sys, "argv", [f"{script}.py", row])
    mod.main()
    out = result(gate)
    assert out["convergence_agrees"] is True
    assert out["outcome"] == "PASS"
    assert probe.sizes and max(probe.sizes) < 1.9 * n_sealed and probe.fired == 0      # no 2x input ever built

    if gate == "G0.picket":     # powered: the same defect at 2x flips the row
        src2 = src.replace('gate, N = "G0.picket", 10_000', 'gate, N = "G0.picket", 20_000')
        assert src2 != src
        mod2 = load_rev("g0_spectral", text=src2, as_name="g0_spectral_2x_replay")
        _, _, ok2, _, _ = mod2.row_picket()
        assert probe.fired > 0 and ok2 is False


def _a1_live_static(script, fn):
    rets = returns_of(func_node(live_text(f"gates/{script}.py"), fn))
    return all(isinstance(r.value, ast.Tuple) and not is_const(r.value.elts[4], True) for r in rets)


@pytest.mark.parametrize("gate,script,fn,row,n_sealed,prim", A1_ROWS, ids=[r[0] for r in A1_ROWS])
def test_A1_live_fixed(gate, script, fn, row, n_sealed, prim, monkeypatch):
    """A1 live (fixed in the working tree, D24): no live G0 row returns a literal True for convergence; main() writes
    convergence_agrees None for a row whose conv is None (checked by running live main() on the picket row, the cheap
    one; the other rows are checked statically)."""
    assert _a1_live_static(script, fn)
    if gate == "G0.picket":
        mod = load_live(script)
        monkeypatch.setattr(sys, "argv", [f"{script}.py", row])
        mod.main()
        assert result(gate)["convergence_agrees"] is None


# ================================================================================================================== A2
def _always_pass(real):
    return lambda x, f_max, K=5: dict(real(x, f_max, K), passes=True)


def test_A2_zeta_rigidity_phantom_witness(load_rev, monkeypatch):
    """A2: G0.zeta-rigidity has no witness, yet reports witness_fails_as_required = True.

    rigidity.rigidity is patched to pass every input (so any must-fail witness would pass, e.g. the planted-lock
    train). row_zeta() still returns wfail = True, `out` has no witness block, and main() writes PASS with
    witness_fails_as_required: true -- the VOID-on-witness branch is unreachable."""
    mod = load_rev("g0_d14")
    _a1_setup("G0.zeta-rigidity", mod, monkeypatch)
    monkeypatch.setattr(rigidity, "rigidity", _always_pass(rigidity.rigidity))
    assert rigidity.rigidity(mod.lock_train(0), 1.0)["passes"] is True       # a witness would not fail
    gate, out, ok, wfail, conv = mod.row_zeta()
    assert wfail is True and "witness" not in out
    monkeypatch.setattr(sys, "argv", ["g0_d14.py", "zeta"])
    mod.main()
    j = result("G0.zeta-rigidity")
    assert j["witness_fails_as_required"] is True and j["outcome"] == "PASS" and "witness" not in j


def test_A2_live_fixed(monkeypatch):
    """A2 live (fixed in the working tree): wfail is no longer asserted without a witness. Accepted fixes: no witness,
    reported as None with an outcome marked '(no witness)' (D24, d47c008); or a witness that is actually computed (D25,
    ef0fad5: 2% of the zeros deleted, must fail rigidity AND completeness). With rigidity.rigidity patched to pass
    every input the computed witness can no longer fail both, so wfail must come out False and main() VOID -- the
    VOID-on-witness branch is reachable. Either way, never the literal True and never a plain PASS."""
    mod = load_live("g0_d14")
    _a1_setup("G0.zeta-rigidity", mod, monkeypatch)
    monkeypatch.setattr(rigidity, "rigidity", _always_pass(rigidity.rigidity))
    _, out, _, wfail, _ = mod.row_zeta()
    assert wfail is None or (wfail is False and "witness" in out)
    monkeypatch.setattr(sys, "argv", ["g0_d14.py", "zeta"])
    mod.main()
    j = result("G0.zeta-rigidity")
    if wfail is None:
        assert j["witness_fails_as_required"] is None and "no witness" in j["outcome"]
    else:
        assert j["witness_fails_as_required"] is False and j["outcome"] == "VOID"


# ================================================================================================= G4 chunk builders
def g4_chunks(mod, bgs, row):
    """Synthetic chunk files for g4_family / g4_sensitivity: row(bg, eps) -> one replicate row (CH replicates/chunk)."""
    for bg in bgs:
        for a, q in mod.FRACS:
            for kappa in mod.KAPPAS:
                for e in mod.EPS:
                    d = C.RESULTS / mod.GATE / "chunks" / f"{bg}_{a}-{q}_k{kappa:g}_e{e:g}"
                    d.mkdir(parents=True, exist_ok=True)
                    for c in range(mod.R // mod.CH):
                        np.save(d / f"chunk_{c:04d}.npy", np.array([row(bg, e)] * mod.CH, float))


def g2_lock_fresh_json():
    write_json("G2.lock.fresh", {"rule": "D15 stationary; D17 schedule; D18 fresh seeds and instance",
                                 "session": "session_754312389", "c_star": 1.48, "c_star_sched": 2.0})


def g2_lock_json():
    write_json("G2.lock", {"rule": "D15 stationary; D17 schedule", "c_star": 1.46, "c_star_sched": 2.0})


def run_g4_family(mod, monkeypatch, row):
    g2_lock_fresh_json()
    g4_chunks(mod, mod.BGS, row)
    monkeypatch.setattr(mod, "ProcessPoolExecutor", NoPool)
    monkeypatch.setattr(sys, "argv", ["g4_family.py", "1"])
    mod.main()
    return result(mod.GATE)


def run_g4_sensitivity(mod, monkeypatch, row, argv=("g4_sensitivity.py", "1")):
    g2_lock_json()
    bgs = argv[2].split(",") if len(argv) > 2 else mod.BGS
    g4_chunks(mod, bgs, row)
    monkeypatch.setattr(mod, "ProcessPoolExecutor", NoPool)
    monkeypatch.setattr(sys, "argv", list(argv))
    mod.main()
    return result(mod.GATE)


ALL_DETECTED_FAMILY = lambda bg, e: [5.0, 1.0, 1.0, 1.0]       # [max C_h, detected, fundamental ok, f0 testable]
ALL_DETECTED_SENS = lambda bg, e: [5.0, 1.0, 1.0]               # [max C_h > thr, argmax = a/q, harmonics positive]


# ================================================================================================================== A3
def test_A3_g4_witness_literal_true(load_rev, monkeypatch):
    """A3: g4_family.py and g4_sensitivity.py write witness_fails_as_required = True as a literal.

    Synthetic chunks make every eps = 0 replicate detected (g4_family column 1 = 1; g4_sensitivity columns > thr, 1, 1),
    so the eps = 0 FPR clause -- the only thing that could stand for a witness -- fails. Both main()s write
    passed: false, outcome: FAIL and still witness_fails_as_required: true (and convergence_agrees: true, A4)."""
    fam = run_g4_family(load_rev("g4_family"), monkeypatch, ALL_DETECTED_FAMILY)
    assert fam["passed"] is False and fam["outcome"] == "FAIL"
    assert fam["witness_fails_as_required"] is True and fam["convergence_agrees"] is True
    sen = run_g4_sensitivity(load_rev("g4_sensitivity"), monkeypatch, ALL_DETECTED_SENS)
    assert sen["passed"] is False and sen["outcome"] == "FAIL"
    assert sen["witness_fails_as_required"] is True and sen["convergence_agrees"] is True


def test_A3_live_g4_family_fixed(monkeypatch):
    """A3 live, g4_family.py (fixed in the working tree, D24): the same FAIL run writes witness_fails_as_required None."""
    fam = run_g4_family(load_live("g4_family"), monkeypatch, ALL_DETECTED_FAMILY)
    assert fam["outcome"] == "FAIL" and fam["witness_fails_as_required"] is None


def test_A3_live_g4_sensitivity_fixed(monkeypatch):
    """A3 live, g4_sensitivity.py (fixed in the working tree, D24 commit d47c008): the same FAIL run writes
    witness_fails_as_required None."""
    sen = run_g4_sensitivity(load_live("g4_sensitivity"), monkeypatch, ALL_DETECTED_SENS)
    assert sen["outcome"] == "FAIL" and sen["witness_fails_as_required"] is None


# ================================================================================================================== A4
A4_SITES = [   # file, line at 93ec735
    ("g1_units", 75), ("g1b_origin", 133), ("g2_class", 180), ("g2_class_d16", 111), ("g2_class_fresh", 136),
    ("g2_lock", 191), ("g2_lock", 269), ("g3_regression", 131), ("g4_family", 132), ("g4_sensitivity", 116),
]


def _conv_keywords(src):
    return [(n, k) for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call)
            for k in n.keywords if k.arg == "convergence_agrees"]


@pytest.mark.parametrize("script,line", A4_SITES, ids=[f"{s}:{l}" for s, l in A4_SITES])
def test_A4_g1_g4_convergence_literal_true(script, line):
    """A4 (STATIC: a faithful dynamic reproduction would run each full gate at 1x and 2x; impractical here).

    At the cited line the 93ec735 source passes convergence_agrees=True as a literal; the `outcome=` expression of the
    same call never reads any convergence value; and no name or string anywhere in the module refers to a 2x run or a
    convergence computation (no identifier containing 'conv', no 'x2' / 'SIZE'), i.e. no 2x-size path exists.
    The G4 sites are also shown dynamically in test_A3 (convergence_agrees: true written on synthetic chunks)."""
    src = rev_text(f"gates/{script}.py")
    hits = [(call, k) for call, k in _conv_keywords(src) if k.value.lineno == line]
    assert len(hits) == 1
    call, kw = hits[0]
    assert is_const(kw.value, True)
    outcome = [k.value for k in call.keywords if k.arg == "outcome"]
    assert outcome and not any("conv" in n.id.lower() for n in ast.walk(outcome[0]) if isinstance(n, ast.Name))
    tree = ast.parse(src)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | \
            {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not any("conv" in s.lower() or s in ("X2", "SIZE", "x2_gate") for s in names)
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert not any("--x2" in s or ".x2" in s for s in strings)


@pytest.mark.parametrize("script,line", A4_SITES, ids=[f"{s}:{l}" for s, l in A4_SITES])
def test_A4_live_fixed(script, line):
    """A4 live (fixed in the working tree, D24): no live G1-G4 script passes convergence_agrees=True; every
    convergence_agrees keyword is None (convergence is decided by gates/convergence.py)."""
    kws = _conv_keywords(live_text(f"gates/{script}.py"))
    assert kws and all(is_const(k.value, None) for _, k in kws)


# ================================================================================================================== A5
D16_BINS = verdict.band_bins_d16(0.05)        # f_lo = 0.05 exactly: 39 bins of 0.05 to 2.0


def _a5_run(mod, monkeypatch, sabotage=True):
    """g2_class_fresh.main() on synthetic chunks; the under-check's binned-S read is sabotaged (all NaN)."""
    M = mod.M
    nm = 4000
    write_json("Nmin", {"N_min": nm})
    g = np.random.default_rng(5)
    nb = len(D16_BINS)
    tb = verdict.template_bins(D16_BINS)

    def save(what, n_rep, row):
        d = C.RESULTS / mod.GATE / "chunks" / what
        d.mkdir(parents=True, exist_ok=True)
        for c in range(n_rep // mod.CH):
            np.save(d / f"chunk_{c:04d}.npy", np.array([row() for _ in range(mod.CH)]))
    for k in ("Poisson", "GOE", "GUE"):
        save(f"cal_{k}", mod.N_CAL, lambda k=k: tb[k] * np.exp(g.normal(0, 0.05, nb)))
        save(f"segcal_{k}", mod.N_CAL, lambda k=k: tb[k] * np.exp(g.normal(0, 0.05, nb)))
    for name in M.NEG:
        scale = 3.0 if name.startswith("hawkes") else 1.0
        save(f"neg_{name}", mod.N_VAL, lambda s=scale: np.concatenate([[0.0, nm], s * tb["Poisson"] * np.exp(g.normal(0, 0.02, nb))]))
    monkeypatch.setattr(M, "rate_trials", lambda n, g, n_tr=None: [np.linspace(0.0, 100.0, 101) for _ in range(30)])
    monkeypatch.setattr(M, "single_binned", lambda t: (D16_BINS, None))
    monkeypatch.setattr(mod, "ProcessPoolExecutor", NoPool)
    nan_reads = []

    def binned_nan(x, f_lo, K=5, seed=0):
        nan_reads.append(len(x))
        if not sabotage:      # D28 live companion: a well-formed read on the calibration's bins, so it can be used
            return D16_BINS, tb["Poisson"] * np.exp(g.normal(0, 0.02, nb))
        bins = verdict.band_bins_d16(f_lo)
        return bins, np.full(len(bins), np.nan)
    monkeypatch.setattr(verdict, "binned_S_d16", binned_nan)
    calls, real_decide_n = [], verdict.decide_n

    def spy(dist, radii, lattice, n_events, n_min):
        calls.append((dict(dist), dict(radii), lattice, n_events, n_min))
        return real_decide_n(dist, radii, lattice, n_events, n_min)
    monkeypatch.setattr(verdict, "decide_n", spy)
    monkeypatch.setattr(sys, "argv", ["g2_class_fresh.py", "1"])
    mod.main()
    under = [c for c in calls if c[3] == nm // 2]
    return result(mod.GATE), under, nan_reads


def test_A5_underpowered_check_from_constants(load_rev, monkeypatch):
    """A5: the G2.class.fresh UNDERPOWERED check is computed from constants, not from the read.

    The binned-S read of the 100 N_min/2 trains is sabotaged (verdict.binned_S_d16 returns all-NaN S). main() still
    writes underpowered_check = {n: 100, all_underpowered: true}, because every under-check decide_n call receives
    constant distances 0.0, constant radii 1.0 and the literal lattice flag False (under_ok == all(t.size < N_min))."""
    out, under, nan_reads = _a5_run(load_rev("g2_class_fresh"), monkeypatch)
    assert out["underpowered_check"] == {"n": 100, "all_underpowered": True}
    assert len(under) == 100 and len([n for n in nan_reads if n < 4000]) == 100       # the NaN reads were made
    assert all(set(d.values()) == {0.0} and set(r.values()) == {1.0} and lat is False for d, r, lat, _, _ in under)


def test_A5_live(monkeypatch):
    """A5 live (fixed, D28): the under-check decides on the computed read, not on constants."""
    out, under, _ = _a5_run(load_live("g2_class_fresh"), monkeypatch, sabotage=False)
    assert out["underpowered_check"] == {"n": 100, "all_underpowered": True}
    assert not all(set(d.values()) == {0.0} and set(r.values()) == {1.0} and lat is False for d, r, lat, _, _ in under)


# ================================================================================================================== A6
CLOCK_SEGS = [np.arange(400, dtype=float) for _ in range(6)]       # segments cut from a perfect clock


def _a6_rows(fresh, rate_row, nm_mod, monkeypatch):
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in CLOCK_SEGS]))
    for M in {id(m): m for m in (fresh.M, rate_row.M, nm_mod)}.values():
        monkeypatch.setattr(M, "rate_trials", lambda n, g, n_tr=None: [s.copy() for s in CLOCK_SEGS])
    rows = []
    fresh.t_neg((4000, "rate", 0, f_lo))
    rows.append(np.load(C.RESULTS / fresh.GATE / "chunks" / "neg_rate" / "chunk_0000.npy"))
    rate_row.t_neg((0, f_lo))
    rows.append(np.load(C.RESULTS / rate_row.GATE / "chunks" / "neg_rate" / "chunk_0000.npy"))
    nm_mod.task_neg((4000, "rate", 0, f_lo))
    rows.append(np.load(C.RESULTS / nm_mod.GATE / "chunks" / "N4000_neg_rate" / "chunk_0000.npy"))
    return rows


def _a6_static_ok(src):
    """g2_class / g2_class_d16: rate_label's decision passes the literal False as the lattice flag."""
    fn = func_node(src, "rate_label")
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "decide"]
    return bool(calls) and all(len(c.args) == 3 and is_const(c.args[2], False) for c in calls)


def test_A6_rate_lattice_detector_hardcoded_silent(load_rev, monkeypatch):
    """A6: the lattice detector is never run on segmented (rate) reads; its input is a literal.

    Dynamic (g2_class_fresh.t_neg, g2_rate_row.t_neg, nmin.task_neg at 93ec735): the rate generator is replaced by
    segments cut from a perfect clock, on which verdict.lattice_fires fires. Every stored row has lattice column 0.0,
    so verdict.decide_n can never return LATTICE (with the detector's real answer it does). Static (g2_class.py,
    g2_class_d16.py, whose rate_label is nested inside main()): the decide call passes the literal False."""
    fresh, rate_row, nm_mod = load_rev("g2_class_fresh"), load_rev("g2_rate_row"), load_rev("nmin")
    assert all(verdict.lattice_fires(s)[0] for s in CLOCK_SEGS)              # the detector fires on this input
    rows = _a6_rows(fresh, rate_row, nm_mod, monkeypatch)
    rad = {"Poisson": 1.0, "GOE": 1.0, "GUE": 1.0}
    dist = {"Poisson": 0.5, "GOE": 9.0, "GUE": 9.0}
    for A in rows:
        assert A.shape[0] == 25 and np.all(A[:, 0] == 0.0)
        assert all(verdict.decide_n(dist, rad, bool(r[0]), 10 ** 6, 4000)[0] != "LATTICE" for r in A)
    assert verdict.decide_n(dist, rad, True, 10 ** 6, 4000)[0] == "LATTICE"
    for script in ("g2_class", "g2_class_d16"):
        assert _a6_static_ok(rev_text(f"gates/{script}.py"))


def test_A6_live(monkeypatch):
    """A6 live: the five sites still hard-code a silent detector (xfail until fixed)."""
    rows = _a6_rows(load_live("g2_class_fresh"), load_live("g2_rate_row"), load_live("nmin"), monkeypatch)
    assert all(np.all(A[:, 0] == 1.0) for A in rows)
    assert not any(_a6_static_ok(live_text(f"gates/{s}.py")) for s in ("g2_class", "g2_class_d16"))


# ================================================================================================================== A7
def _unreadable_gamma4(bg, e):
    if bg == "gamma4" and e == 0:
        return [5.0, 1.0, 1.0, 0.0]      # every eps = 0 replicate detected, but f0 never testable -> UNREADABLE
    return [0.5, 0.0, 0.0, 1.0] if e == 0 else [5.0, 1.0, 1.0, 1.0]


def test_A7_g4_family_unreadable_background_passes(load_rev, monkeypatch):
    """A7: in g4_family.py a background whose eps = 0 cells are all UNREADABLE never updates `ok`.

    Synthetic chunks: gamma4's eps = 0 cells have testable = 0 in every replicate (and detected = 1, which would fail the
    FPR clause if it were counted); poisson and schedule read 0 detections. main() writes
    eps0.gamma4 = {status: UNREADABLE}, passed: true, outcome: PASS -- an unread background scored as a pass."""
    out = run_g4_family(load_rev("g4_family"), monkeypatch, _unreadable_gamma4)
    assert out["eps0"]["gamma4"] == {"status": "UNREADABLE"}
    assert out["passed"] is True and out["outcome"] == "PASS"


def test_A7_live(monkeypatch):
    """A7 live: g4_family.py still passes a wholly UNREADABLE background (xfail until fixed)."""
    out = run_g4_family(load_live("g4_family"), monkeypatch, _unreadable_gamma4)
    assert out["eps0"]["gamma4"].get("status") == "UNREADABLE"
    assert out["outcome"] != "PASS"


# ================================================================================================================== B1
def _b1_run(mod, monkeypatch):
    """g2_lock.main() (default D15/D17 path): synthetic per-replicate loads that pass every rate clause, a witness
    train with a planted lock at 1/3, and the legacy p-adic stub giving z = 0 on every prime (witness does not fire)."""
    g = np.random.default_rng(11)
    cal = {}

    def load(kind, name, which, n):
        key = (kind, name, which)
        if key not in cal:
            hi = 0.5 if which == "cal" else 0.4                     # validation below every calibration q99
            cal[key] = np.column_stack([g.uniform(0, hi, n), g.uniform(0, 1, n)])
        return cal[key]
    g_w = np.random.default_rng(3)
    witness_train = mod.Ng.plant(mod.Ng.poisson(20_000, g_w), g_w, 0.3, 1 / 3, 4.0)
    sc = dict(f_base=1.0, t0=0.0, t1=float(witness_train[-1]))
    monkeypatch.setattr(mod, "load", load)
    monkeypatch.setattr(mod, "sched_ctx", lambda: (sc, np.array([]), 1.0))
    monkeypatch.setattr(mod.Ng, "sched_train", lambda sc_, g_, pref=None: (witness_train.copy(), None))
    monkeypatch.setattr(mod, "ProcessPoolExecutor", NoPool)
    v2_calls = []
    real_cp = contrast.contrast_profile
    monkeypatch.setattr(contrast, "contrast_profile", lambda *a, **k: v2_calls.append(1) or real_cp(*a, **k))
    monkeypatch.setattr(sys, "argv", ["g2_lock.py", "1"])
    mod.main()
    monkeypatch.setattr(contrast, "contrast_profile", real_cp)
    return result(mod.GATE), witness_train, v2_calls


def test_B1_witness_did_not_fire_skips_v2_clause(load_rev, monkeypatch):
    """B1: 'PASS (witness did not fire)' -- the D15 voiding clause (v2 reads a lock on the witness train) is never
    evaluated.

    With the witness not firing (p-adic stub, z = 0) and a planted 1/3 lock in the witness train that v2 reads
    (contrast_profile max C_h above the committed G2.lock c* and lock_readout returns a family), main() writes
    outcome 'PASS (witness did not fire)', not VOID, and makes no contrast_profile call at all."""
    out, wt, v2_calls = _b1_run(load_rev("g2_lock"), monkeypatch)
    assert out["witness"]["fires"] is False and out["passed"] is True
    assert out["outcome"] == "PASS (witness did not fire)"
    assert out["convergence_agrees"] is True                       # A4, dynamically
    assert v2_calls == []                                           # v2 never read the witness train
    cstar = json.loads((GATES / "results" / "G2.lock" / "result.json").read_text())["c_star"]
    cp = contrast.contrast_profile(wt, "physical", f_base=1.0, f_max=1.0)
    assert cp["max_Ch"] > cstar and contrast.lock_readout(cp, cstar)["families"]      # v2 does read a lock


def test_B1_live(monkeypatch):
    """B1 live (fixed, D28): with the witness silent, the v2 clause is evaluated and a v2 lock voids the gate."""
    mod = load_live("g2_lock")
    v2 = []
    monkeypatch.setattr(mod.Ng, "v2_witness_lock", lambda t, sc, thr: v2.append(thr) or True)
    out, _, v2_calls = _b1_run(mod, monkeypatch)
    assert v2 and out["outcome"].startswith("VOID")
    assert out["outcome"] != "PASS (witness did not fire)" or v2_calls


# ================================================================================================================== B2
POISSON_ONLY_CLEAN = lambda bg, e: [0.5, 0.0, 0.0] if e == 0 else [5.0, 1.0, 1.0]


def test_B2_g4_sensitivity_partial_background_list(load_rev, monkeypatch):
    """B2: `g4_sensitivity.py 1 poisson` writes PASS to the canonical G4.sensitivity/result.json with gamma4 and
    schedule never read, and nothing in the JSON records that the background list was partial."""
    out = run_g4_sensitivity(load_rev("g4_sensitivity"), monkeypatch, POISSON_ONLY_CLEAN,
                             argv=("g4_sensitivity.py", "1", "poisson"))
    assert (C.RESULTS / "G4.sensitivity" / "result.json").exists()
    assert out["outcome"] == "PASS" and out["passed"] is True
    assert list(out["eps0"]) == ["poisson"]
    txt = json.dumps(out)
    assert "gamma4" not in txt and "schedule" not in txt


def test_B2_live(monkeypatch):
    """B2 live (fixed, D28): a partial background list writes G4.sensitivity.partial, never the canonical PASS."""
    mod = load_live("g4_sensitivity")
    g2_lock_json()
    g4_chunks(mod, ["poisson"], POISSON_ONLY_CLEAN)
    monkeypatch.setattr(mod, "ProcessPoolExecutor", NoPool)
    monkeypatch.setattr(sys, "argv", ["g4_sensitivity.py", "1", "poisson"])
    mod.main()
    assert not (C.RESULTS / "G4.sensitivity" / "result.json").exists()
    out = result("G4.sensitivity.partial")
    assert out["outcome"].startswith("PARTIAL") and out["passed"] is False
    assert out["outcome"] != "PASS" or "gamma4" in json.dumps(out)


# ================================================================================================================== C1
def _c1_run(mod, monkeypatch, tmp_path):
    """g1b_origin.main() with light engine stand-ins: binned S / lattice / distances constant (translation-invariant),
    physical contrast constant, UNFOLDED contrast shift-dependent (C_h = x_0), recording every unfolded call."""
    write_json("G3.regression", {"v2": {"rule": "D16", "radii": {k: {"v": [1.0], "d_accept": 1.0}
                                                                 for k in ("Poisson", "GOE", "GUE")}}})
    unf_calls = []

    def fake_cp(x, mode, **k):
        if mode == "unfolded":
            unf_calls.append((len(x), float(x[0])))
            return {"rows": [{"C_h": float(x[0])}]}
        return {"rows": [{"C_h": 0.25}]}
    monkeypatch.setattr(contrast, "contrast_profile", fake_cp)
    monkeypatch.setattr(verdict, "binned_S_d16", lambda x, f_lo, K=5, seed=0: (D16_BINS, np.ones(len(D16_BINS))))
    monkeypatch.setattr(verdict, "lattice_fires", lambda x, K=5, seed=0: (False, {}))
    monkeypatch.setattr(verdict, "distances_d16", lambda bins, Sb, cal: {k: 0.0 for k in cal})
    t22 = types.ModuleType("t22")
    t22.C = types.SimpleNamespace(SEEDS=1)
    t22.make_inputs, t22.make_nulls = (lambda: {}), (lambda: {})
    t22.witness_a94 = lambda X: ({"N": True}, {})
    sites = types.ModuleType("sites")
    sites.C = types.SimpleNamespace(SEEDS=1)
    for k, v in (("t22", t22), ("sites", sites), ("t22_common", None)):
        monkeypatch.setitem(sys.modules, k, v)
    monkeypatch.setattr(mod, "SCR", tmp_path / "g1b_t22")
    saved_path = list(sys.path)
    try:
        mod.main()
    finally:
        sys.path[:] = saved_path
    return result(mod.GATE), unf_calls


def test_C1_g1b_c_unf_reported_as_measured_zero(load_rev, monkeypatch, tmp_path):
    """C1: G1b reports worst C_unf = 0.0 on the non-rigid inputs, where the unfolded contrast is never computed.

    The unfolded-mode contrast_profile is made shift-dependent (C_h = x_0), so any computed translation check would
    read a non-zero deviation (it does on the rigid Fibonacci input). For renewal_gamma4 and gue_bulk
    contrast_profile(mode='unfolded') is never called, yet worst.C_unf is the number 0.0 (not None) and their rows
    pass the C_unf <= 1e-9 clause vacuously."""
    out, unf_calls = _c1_run(load_rev("g1b_origin"), monkeypatch, tmp_path)
    a = out["a_translation"]
    assert len(unf_calls) == 8                                     # Fibonacci only: base + 7 shifts
    assert a["fibonacci"]["worst"]["C_unf"] > 1e-9                  # the shift-dependent read IS visible when made
    for name in ("renewal_gamma4", "gue_bulk"):
        assert a[name]["worst"]["C_unf"] == 0.0 and a[name]["passed"] is True


@XFAIL
def test_C1_live(monkeypatch, tmp_path):
    """C1 live: g1b_origin.py still reports C_unf = 0.0 for non-rigid inputs (xfail until fixed)."""
    out, _ = _c1_run(load_live("g1b_origin"), monkeypatch, tmp_path)
    assert all(out["a_translation"][n]["worst"]["C_unf"] is None for n in ("renewal_gamma4", "gue_bulk"))


# ================================================================================================================== C2
def _c2_run(mod, mp, no_bragg):
    """row_jitter() with two_sizes() replaced by synthetic replicate rows: binned S on its sigma's diffuse target,
    and NO Bragg peak at all (the S(m)/picket columns are 0). no_bragg: refs.bragg_weight patched to 0, so no peak
    qualifies (weight x picket < 100 for m = 1, 2)."""
    from engine import farey
    W = farey.resolution_width(10_000 - 1.0, mod.K)
    bins = [(a, b) for a, b in mod.bins_tau([0.05], [2.0]) if min(abs(a - round(a)), abs(b - round(b))) >= 3 * W
            and not (a < round((a + b) / 2) < b)]

    def fake_two_sizes(gate, tag, R, per_rep, specs=None):
        sigma = float(tag.replace("sigma", ""))
        tgt = np.array([refs.jitter_diffuse(np.linspace(a, b, 101), sigma).mean() for a, b in bins])
        g = np.random.default_rng(int(sigma * 1000))
        full = C.Checkpoint(gate, tag).run(int(np.ceil(2 * R / mod.CHUNK)), lambda c: np.array(
            [np.concatenate([tgt * (1 + g.normal(0, 1e-4, tgt.size)), [0.0, 0.0]]) for _ in range(mod.CHUNK)]))
        return full[:R], full
    mp.setattr(mod, "two_sizes", fake_two_sizes)
    if no_bragg:
        mp.setattr(refs, "bragg_weight", lambda m, sigma: np.zeros_like(np.asarray(m, float)))
    return mod.row_jitter()


def test_C2_jitter_peaks_pass_vacuous(load_rev, monkeypatch):
    """C2: G0.jitter's peaks_pass is True when no Bragg peak qualifies (okp, rowp = True, []).

    The synthetic replicates carry no Bragg peak at all (S(m)/picket = 0). With refs.bragg_weight patched so that no
    peak qualifies, every sigma reads peaks_pass: true with peak_rows: [] and the row passes. Powered: with the real
    bragg_weight the same data fail peaks_pass (the clause is live when a peak qualifies)."""
    with monkeypatch.context() as mp:
        gate, out, ok, wfail, conv = _c2_run(load_rev("g0_spectral"), mp, no_bragg=True)
    for s in (0.05, 0.1, 0.2):
        r = out[f"sigma={s}"]["R"]
        assert r["peaks_pass"] is True and r["peak_rows"] == [] and r["passed"] is True
    assert ok is True
    with monkeypatch.context() as mp:
        _, out2, ok2, _, _ = _c2_run(load_rev("g0_spectral"), mp, no_bragg=False)
    assert any(out2[f"sigma={s}"]["R"]["peaks_pass"] is False for s in (0.05, 0.1, 0.2)) and ok2 is False


@XFAIL
def test_C2_live(monkeypatch):
    """C2 live: g0_spectral.py's jitter row still passes the peak clause vacuously (xfail until fixed)."""
    _, out, _, _, _ = _c2_run(load_live("g0_spectral"), monkeypatch, no_bragg=True)
    assert all(out[f"sigma={s}"]["R"]["peaks_pass"] is not True for s in (0.05, 0.1, 0.2))


# ================================================================================================================== C3
class Tagged(np.ndarray):
    pass


def _c3_run(mod, monkeypatch):
    """g3_regression.main() with gen() replaced by tagged trains (the clock is perfect at r = 0 and a Poisson train
    for r >= 1 -- a perturbation that flips the label) and v2_binned() by a light reader that reads the tag (lattice
    iff the train is an exact clock). Every gen call is recorded."""
    calls = []
    N = mod.N_EV

    def fake_gen(kind, r, validation):
        calls.append((kind, r, validation))
        g = np.random.default_rng([r, int(validation), len(kind)])
        t = np.arange(N, dtype=float) if (kind == "clock" and r == 0) else np.cumsum(g.exponential(1.0, N))
        t = t.view(Tagged)
        t.kind, t.r = kind, r
        return t
    tb = verdict.template_bins(D16_BINS)

    def fake_v2_binned(t):
        kind = getattr(t, "kind", "Poisson")
        lat = bool(np.all(np.diff(np.asarray(t)) == 1.0))
        ref = "Poisson" if kind in ("clock", "jclock") else kind
        g = np.random.default_rng([getattr(t, "r", 0), len(kind)])
        return D16_BINS, tb[ref] * np.exp(g.normal(0, 0.05, len(D16_BINS))), lat
    monkeypatch.setattr(mod, "gen", fake_gen)
    monkeypatch.setattr(mod, "v2_binned", fake_v2_binned)
    mod.main()
    return result(mod.GATE), calls, fake_gen, fake_v2_binned


def test_C3_g3_clock_one_read_reported_as_200(load_rev, monkeypatch):
    """C3: G3 reads the validation clock once and reports it as 200/200.

    gen('clock', r, True) is perturbed for r >= 1 so that the label flips (r = 1 reads Poisson, not LATTICE, through
    the same reader). main() still writes v2.validation.clock = {counts: {LATTICE: 200}, n: 200}, and gen was called
    for the validation clock at r = 0 only."""
    mod = load_rev("g3_regression")
    out, calls, gen, rd = _c3_run(mod, monkeypatch)
    assert out["v2"]["validation"]["clock"]["counts"] == {"LATTICE": 200} and out["v2"]["validation"]["clock"]["n"] == 200
    assert [c for c in calls if c[0] == "clock" and c[2]] == [("clock", 0, True)]
    bins, Sb, lat = rd(gen("clock", 1, True))
    cal = {k: verdict.calibrate_d16(np.array([verdict.template_bins(D16_BINS)[k] * np.exp(
        np.random.default_rng(i).normal(0, 0.05, len(D16_BINS))) for i in range(200)]), D16_BINS, k)
        for k in ("Poisson", "GOE", "GUE")}
    lab = verdict.decide(verdict.distances_d16(bins, Sb, cal), {k: v["radius"] for k, v in cal.items()}, lat)[0]
    assert lat is False and lab != "LATTICE"                       # the perturbed replicate would not read LATTICE


@XFAIL
def test_C3_live(monkeypatch):
    """C3 live: g3_regression.py still multiplies one clock read by N_VAL (xfail until fixed)."""
    out, calls, _, _ = _c3_run(load_live("g3_regression"), monkeypatch)
    assert len([c for c in calls if c[0] == "clock" and c[2]]) == 200


# ================================================================================================================== C4
KINDS4 = ("script", "function", "unfolding", "statistic")


def _c4_block(src):
    """The two statements of build.main() that re-grade the trace sample (sp = ...SAMPLE.json; if sp.exists() ...)."""
    main = func_node(src, "main")
    body = main.body
    i = next(j for j, s in enumerate(body) if isinstance(s, ast.Assign) and "SAMPLE.json" in ast.get_source_segment(src, s))
    assert isinstance(body[i + 1], ast.If)
    return "\n".join(ast.get_source_segment(src, s) for s in body[i:i + 2])


def _c4_run(build_src, schema_src, tmp_path):
    root = tmp_path / "root"
    (root / "ledger/traces/reader").mkdir(parents=True)
    sample = json.loads((ROOT / "ledger/traces/reader/SAMPLE.json").read_text())["sample"]
    (root / "ledger/traces/reader/SAMPLE.json").write_text(json.dumps({"sample": sample}))
    (root / "ledger/TRACE_AGREEMENT.md").write_text("")             # EMPTY agreement: nothing was checked
    con = sqlite3.connect(":memory:")
    con.executescript(schema_src)
    cur = con.cursor()
    for cid in sample:
        cur.execute("INSERT INTO claim (id, text, source, legacy_status) VALUES (?,?,?,?)", (cid, "t", "s", "x"))
        for kind in KINDS4 + ("data",):
            cur.execute("INSERT INTO dep VALUES (?,?,?,?,?,?)", (cid, kind, f"{kind}.py", "pin", None, "READER"))
        cur.execute("INSERT INTO flag VALUES (?,?,?,?,?)", (cid, "joint_q_profile", "ev", "READER", None))
        cur.execute("INSERT INTO flag VALUES (?,?,?,?,?)", (cid, "added_later_via_CORRECTIONS", "ev2", "READER", None))
    exec(compile(_c4_block(build_src), "build.py:trace-sample-regrade", "exec"), {"ROOT": root, "cur": cur, "json": json})
    return cur, sample


def test_C4_ledger_regrade_keyed_on_file_existence(tmp_path):
    """C4 (semi-STATIC: ledger/build.py main() rebuilds the whole ledger from many repo sources and the legacy git
    tree, impractical to run in a temporary root; the test extracts the 93ec735 re-grade block from build.main() with
    ast and executes exactly that code on an in-memory ledger with the 93ec735 schema).

    With SAMPLE.json present and an EMPTY TRACE_AGREEMENT.md, every sampled claim's script / function / unfolding /
    statistic deps and ALL its flags (including one added after the check) are upgraded to SESSION; nothing is read
    from the agreement's content. Data deps stay READER (the block is scoped by kind)."""
    cur, sample = _c4_run(rev_text("ledger/build.py"), rev_text("ledger/schema.sql"), tmp_path)
    assert len(sample) == 24
    q = "SELECT DISTINCT grade FROM dep WHERE kind IN ('script','function','unfolding','statistic')"
    assert [r[0] for r in cur.execute(q)] == ["SESSION"]
    assert [r[0] for r in cur.execute("SELECT DISTINCT grade FROM dep WHERE kind = 'unfolding'")] == ["SESSION"]
    assert [r[0] for r in cur.execute("SELECT DISTINCT grade FROM flag")] == ["SESSION"]
    assert [r[0] for r in cur.execute("SELECT DISTINCT grade FROM dep WHERE kind = 'data'")] == ["READER"]


@XFAIL
def test_C4_live(tmp_path):
    """C4 live: ledger/build.py still upgrades on file existence alone (xfail until fixed)."""
    cur, _ = _c4_run(live_text("ledger/build.py"), live_text("ledger/schema.sql"), tmp_path)
    assert [r[0] for r in cur.execute("SELECT DISTINCT grade FROM flag")] == ["READER"]

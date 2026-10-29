"""H1 Amendment 1: the read-only leave-one-out-rate accessor (engine/unfold.psth_loo_rates) changes no existing engine
output. Every output on a synthetic case is compared BYTE FOR BYTE (.tobytes()) between the sealed engine/unfold.py
(loaded from the seal tag) and the live one, with and without the accessor having been called; and the accessor's rate
reproduces psth_unfold's coordinate byte for byte (the accessor repeats the sealed rate construction)."""
import subprocess
import sys
import types

import numpy as np
import pytest

import nmin
import synth
from engine import sf, unfold, verdict
from reread.h1 import config as CF, data

SEAL_TAG = "engine-v2-seal"


def _sealed_unfold():
    src = subprocess.run(["git", "-C", str(CF.ROOT), "show", f"{SEAL_TAG}:engine/unfold.py"], capture_output=True,
                         text=True, check=True).stdout
    m = types.ModuleType("engine._sealed_unfold")
    m.__package__ = "engine"
    m.__file__ = f"<{SEAL_TAG}:engine/unfold.py>"
    sys.modules[m.__name__] = m
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    assert "psth_loo_rates" not in src
    return m


@pytest.fixture(scope="module")
def case():
    p = synth.presentation_table(n_rep=4, n_blank=4)
    tr, lab, _ = data.presentation_trials(synth.poisson_unit(p, np.random.default_rng(8), base=25.0, modulated=True), p)
    return tr, lab


def _outputs(fn, tr, lab):
    segs, drops = fn(tr, lab)[:2]
    xs = [u.x for u in segs]
    f_lo = float(5.0 / np.median([x[-1] - x[0] for x in xs]))
    grid = np.arange(f_lo, 2.0, 0.01)
    S = [sf.structure_factor(x, grid, K=5) for x in xs]
    bins, Sb = nmin.seg_binned(xs, f_lo)
    g = np.random.default_rng([CF.A1_SCALE_SEED, 99])
    counts = [x.size for x in xs]
    cal = {k: verdict.calibrate_d16([nmin.seg_binned(nmin.seg_template(k, counts, g), f_lo)[1] for _ in range(5)],
                                    bins, k) for k in CF.CAL_TEMPLATES}
    dist = verdict.distances_d16(bins, Sb, cal)
    lab_out = verdict.decide_n(dist, {k: v["radius"] for k, v in cal.items()}, False, sum(counts), 1000)
    return dict(x=[x.tobytes() for x in xs], tags=[u.tag.key() for u in segs], drops=drops,
                S=[s.tobytes() for s in S], Sb=Sb.tobytes(), dist=np.array([dist[k] for k in sorted(dist)]).tobytes(),
                label=lab_out)


def test_every_engine_output_is_byte_identical_with_and_without_the_accessor(case):
    tr, lab = case
    sealed = _sealed_unfold()
    a = _outputs(lambda t, l: sealed.psth_unfold(t, l, k_p=20, n_seg_min=30), tr, lab)
    b = _outputs(lambda t, l: unfold.psth_unfold(t, l, k_p=20, n_seg_min=30), tr, lab)
    def with_accessor(t, l):
        unfold.psth_loo_rates(t, l, k_p=20, n_seg_min=30)
        return unfold.psth_unfold(t, l, k_p=20, n_seg_min=30)
    c = _outputs(with_accessor, tr, lab)
    assert len(a["x"]) > 10
    for k in a:
        assert a[k] == b[k] == c[k], k


def test_the_accessor_returns_the_rate_the_unfold_used(case):
    tr, lab = case
    segs, _ = unfold.psth_unfold(tr, lab, k_p=20, n_seg_min=30)
    rates = unfold.psth_loo_rates(tr, lab, k_p=20, n_seg_min=30)
    assert len(rates) == len(segs)
    for u, r in zip(segs, rates):
        ev = np.asarray(tr[r["trial"]][0], float)
        assert np.interp(ev, r["grid"], r["Lam"]).tobytes() == u.x.tobytes()
        assert np.all(r["lam"] >= 0) and r["grid"][0] == 0.0


def test_sealed_functions_are_source_identical_and_the_accessor_refuses_alike(case):
    import ast
    src = subprocess.run(["git", "-C", str(CF.ROOT), "show", f"{SEAL_TAG}:engine/unfold.py"], capture_output=True,
                         text=True, check=True).stdout
    live = (CF.ROOT / "engine" / "unfold.py").read_text()
    defs = lambda s: {n.name: ast.get_source_segment(s, n) for n in ast.parse(s).body  # noqa: E731
                      if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    o, l = defs(src), defs(live)
    assert all(o[k] == l[k] for k in o) and set(l) - set(o) == {"psth_loo_rates"}
    tr = [(np.arange(40) * 0.05, 2.0), (np.zeros(0), 2.0)]
    from engine.sf import EngineRefusal
    for fn in (unfold.psth_unfold, unfold.psth_loo_rates):
        with pytest.raises(EngineRefusal, match="empty leave-one-out pool"):
            fn(tr, ["a", "a"])

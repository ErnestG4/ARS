"""Orchestrator refusals (on a temporary git root, never the real tree), the double-read comparator, the per-arm
assembly on synthetic records, the A0 comparison on synthetic parquets, and the legacy AST / substitution helpers."""
import ast
import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from reread.h1 import a0_reproduce as A0, config as CF, legacy_h1 as LH, run_h1 as R


# ------------------------------------------------------------------------------------------------- preflight
def _git(root, *a):
    subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True)


def _head(root):
    return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


RULE = "# H1 rule\nN_min = **4,000**; B = 10,000; seed 20261023\n"


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine" / "sf.py").write_text("x = 1\n")
    (tmp_path / "gates").mkdir()
    (tmp_path / "reread").mkdir()
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "c0")
    return tmp_path


def _seal(root, engine=None):
    import hashlib
    eng = engine if engine is not None else {"engine/sf.py": hashlib.sha256(b"x = 1\n").hexdigest()}
    (root / "gates" / "SEAL.json").write_text(json.dumps(dict(sealed_at_commit=_head(root), engine=eng,
                                                              uncertified=[])))
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "seal")


def _rule(root, text=RULE):
    (root / "reread" / "H1_RULE.md").write_text(text)
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "rule")


def test_refuses_without_seal(repo):
    with pytest.raises(R.Refusal, match="SEAL.json does not exist"):
        R.preflight(repo, check_env=False)


def test_refuses_without_committed_rule(repo):
    _seal(repo)
    with pytest.raises(R.Refusal, match="does not exist"):
        R.preflight(repo, check_env=False)
    (repo / "reread" / "H1_RULE.md").write_text(RULE)            # present but untracked
    with pytest.raises(R.Refusal, match="not committed"):
        R.preflight(repo, check_env=False)
    (repo / "reread" / "H1_RULE.draft.md").write_text(RULE)      # a draft never counts
    _git(repo, "add", "reread/H1_RULE.draft.md")
    _git(repo, "commit", "-qm", "draft")
    with pytest.raises(R.Refusal, match="not committed"):
        R.preflight(repo, check_env=False)


def test_passes_then_refuses_a_modified_rule(repo):
    _seal(repo)
    _rule(repo)
    pre = R.preflight(repo, check_env=False)
    assert pre["rule_commit"] == _head(repo) and pre["d30_fallback"] is False
    (repo / "reread" / "H1_RULE.md").write_text(RULE + "edit\n")
    with pytest.raises(R.Refusal, match="uncommitted changes"):
        R.preflight(repo, check_env=False)


def test_refuses_a_rule_committed_before_the_seal(repo):
    _rule(repo)
    _seal(repo)
    with pytest.raises(R.Refusal, match="not after the seal"):
        R.preflight(repo, check_env=False)


def test_a_recorded_engine_amendment_is_accepted_only_when_committed(repo):
    import hashlib
    _seal(repo)
    _rule(repo)
    (repo / "engine" / "sf.py").write_text("x = 1  # accessor\n")
    _git(repo, "commit", "-qam", "engine amendment")
    with pytest.raises(R.Refusal, match="SEAL_AMENDMENTS"):
        R.preflight(repo, check_env=False)
    am = dict(amendments=[dict(file="engine/sf.py", sealed_sha256=hashlib.sha256(b"x = 1\n").hexdigest(),
                               amended_sha256=hashlib.sha256(b"x = 1  # accessor\n").hexdigest(), rule="test")])
    (repo / "gates" / "SEAL_AMENDMENTS.json").write_text(json.dumps(am))
    with pytest.raises(R.Refusal, match="SEAL_AMENDMENTS"):              # present but uncommitted: counts as none
        R.preflight(repo, check_env=False)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "amendment record")
    R.preflight(repo, check_env=False)
    (repo / "engine" / "sf.py").write_text("x = 3\n")
    _git(repo, "commit", "-qam", "unrecorded edit")
    with pytest.raises(R.Refusal, match="differs from the sealed engine"):
        R.preflight(repo, check_env=False)


def test_refuses_missing_sealed_values_engine_drift_dirty_code_and_wrong_env(repo, monkeypatch):
    _seal(repo)
    _rule(repo, "# rule without its numbers\n")
    with pytest.raises(R.Refusal, match="sealed value"):
        R.preflight(repo, check_env=False)
    _rule(repo)
    (repo / "engine" / "sf.py").write_text("x = 2\n")
    _git(repo, "commit", "-qam", "engine edit")
    with pytest.raises(R.Refusal, match="differs from the sealed engine"):
        R.preflight(repo, check_env=False)
    (repo / "engine" / "sf.py").write_text("x = 1\n")
    _git(repo, "commit", "-qam", "engine back")
    (repo / "reread" / "h1").mkdir()
    (repo / "reread" / "h1" / "x.py").write_text("1\n")
    with pytest.raises(R.Refusal, match="reread/h1/ has uncommitted"):
        R.preflight(repo, check_env=False)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "code")
    R.preflight(repo, check_env=False)
    monkeypatch.setattr(CF, "PINNED_ENV", dict(CF.PINNED_ENV, machine="not-this-machine"))
    with pytest.raises(R.Refusal, match="pinned environment"):
        R.preflight(repo, check_env=True)


# -------------------------------------------------------------------------------------------- double read
def test_comparator_flags_a_one_ulp_difference(tmp_path):
    a, b = tmp_path / "read1", tmp_path / "read2"
    x = 0.1
    for d, v in ((a, x), (b, np.nextafter(x, 1.0))):
        R.write_json(d / "A1" / "result.json", dict(rho=[0.5, float(v)], n=12))
        (d / "A0").mkdir(parents=True)
        (d / "A0" / "legacy.log").write_text(f"done in {v}s\n")          # logs are not outputs
    c = R.compare_reads(a, b)
    assert not c["identical"] and c["differ"][0]["file"] == "A1/result.json"
    assert c["differ"][0]["first_diff"] == dict(path="/rho[1]", a=x, b=float(np.nextafter(x, 1.0)), kind="float", ulps=1)
    R.write_json(b / "A1" / "result.json", dict(rho=[0.5, x], n=12))
    assert R.compare_reads(a, b)["identical"]
    R.write_json(b / "A2" / "result.json", {})
    assert R.compare_reads(a, b)["only_in_2"] == ["A2/result.json"]


def test_nan_is_bit_identical_to_nan(tmp_path):
    for d in ("r1", "r2"):
        R.write_json(tmp_path / d / "x.json", dict(v=float("nan")))
    assert R.compare_reads(tmp_path / "r1", tmp_path / "r2")["identical"]


# ------------------------------------------------------------------------------------------------- assembly
def _records(g, n_units, readable_fn, a1=lambda osi, g: g.normal(), a1r=lambda osi, g: g.normal()):
    units, records = [], []
    for k, sid in enumerate(CF.SESSIONS):
        for uid in range(n_units):
            osi, rate = g.uniform(), g.lognormal(1, 0.4)
            units.append(dict(session_id=sid, unit_id=uid, osi=osi, mean_rate=rate,
                              ks_gue_med=0.5 * osi + 0.1 * g.normal()))
            readable = readable_fn(k, uid)
            records.append(dict(session_id=sid, unit_id=uid,
                                A0b=dict(ks_gue=0.5 * osi + 0.1 * g.normal()),
                                A1=dict(ks_gue=a1(osi, g), unfold=dict(conditions_refused={})),
                                A1r=dict(ks_gue=a1r(osi, g), diagnostic=True),
                                A2=dict(readable=readable, valid=True if readable else None,
                                        d_GUE=0.5 * osi + 0.1 * g.normal() if readable else float("nan"),
                                        label="REJECT" if readable else "UNDERPOWERED", lattice="NOT_EVALUATED"),
                                secondary=dict(cv2=g.uniform(), rate_var=g.uniform())))
    return pd.DataFrame(units), records


def test_assemble_attributes_the_first_failing_arm():
    units, records = _records(np.random.default_rng(0), 30, lambda k, u: u < 22)
    out = R.assemble(units, records, n_min=4000, B=200)
    assert out["holds"]["A0"] and out["holds"]["A0b"] and not out["holds"]["A1"]
    assert out["attribution"]["first_failing_arm"] == "A1" and out["attribution"]["cause"] == "unfolding"
    assert "A1r" not in out["holds"] and out["arms"]["A1r"]["diagnostic"]
    assert out["a2_sessions_governing"] == list(CF.SESSIONS)
    assert out["arms"]["A0"]["on_A2_readable_subset"]["bootstrap"]["B"] == 200
    assert out["arms"]["A2"]["labels_descriptive"] == {"REJECT | lattice NOT_EVALUATED": 22 * 12,
                                                       "UNDERPOWERED | lattice NOT_EVALUATED": 8 * 12}
    assert out["arms"]["A2"]["per_session"][0]["n_units"] == 22
    assert set(out["arms"]["A0b"]["secondary"]) == {"| mean_rate", "| cv2", "| rate_var", "| mean_rate + cv2 + rate_var"}


def test_assemble_scale_normalisation_attribution():
    units, records = _records(np.random.default_rng(3), 30, lambda k, u: u < 25,
                              a1r=lambda osi, g: 0.5 * osi + 0.1 * g.normal())
    out = R.assemble(units, records, n_min=4000, B=200)
    assert out["arms"]["A1r"]["decision"]["holds"] and not out["holds"]["A1"]
    assert out["attribution"]["cause"] == "unfolding: scale normalisation"


def test_assemble_without_a2():
    units, records = _records(np.random.default_rng(4), 25, lambda k, u: False,
                              a1=lambda osi, g: 0.5 * osi + 0.1 * g.normal())
    for r in records:
        r["A2"] = dict(not_run=True)
    out = R.assemble(units, records, n_min=4000, B=100, a2_run=False)
    assert out["arms"]["A2"]["not_run"] and "A2" not in out["holds"] and out["mechanistic"] is None
    assert out["attribution"]["first_failing_arm"] is None and "A2 not read" in out["attribution"]["note"]


def test_assemble_governing_20_units_and_descriptive_5():
    # sessions 0-2: 4 readable units; 3-5: 12 readable; 6-11: all 25 readable
    units, records = _records(np.random.default_rng(1), 25, lambda k, u: u < (4 if k < 3 else 12 if k < 6 else 25))
    out = R.assemble(units, records, n_min=4000, B=100)
    a2 = out["arms"]["A2"]
    assert out["a2_sessions_governing"] == list(CF.SESSIONS[6:]) and a2["sessions_underpowered"] == list(CF.SESSIONS[:6])
    assert a2["decision"]["n_sessions_counted"] == 6 and not a2["decision"]["holds"]        # < 9 governing sessions
    assert out["a2_sessions_ge5"] == list(CF.SESSIONS[3:])
    sens = a2["sensitivity_ge5"]
    assert sens["descriptive"] and sens["unit_min"] == 5 and sens["meta"]["n_studies"] == 9
    assert [r["n_units"] for r in sens["per_session"][:3]] == [12, 12, 12]


def test_void_units_are_not_readable():
    units, records = _records(np.random.default_rng(2), 25, lambda k, u: True)
    records[0]["A2"].update(valid=False, label="VOID", d_GUE=float("nan"))
    out = R.assemble(units, records, n_min=4000, B=50)
    assert out["refusals"]["A2_void"] == 1 and out["arms"]["A2"]["readable_units_per_session"][CF.SESSIONS[0]] == 24


# ---------------------------------------------------------------------------------------------- A0 comparison
def _banked(d, ks, rho):
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(dict(session_id=[1, 1, 2], unit_id=[1, 2, 3], condition="drifting_pooled", ks_gue_med=ks)) \
        .to_parquet(d / CF.BANKED_ARS)
    pd.DataFrame(dict(session_id=[1, 1, 2], unit_id=[1, 2, 3], mean_rate=[1.0, 2.0, 3.0], osi=[.1, .2, .3])) \
        .to_parquet(d / CF.BANKED_FUNC)
    pd.DataFrame(dict(session_id=[1], descriptor="osi", ars_metric="ks_gue_med", spearman_partial=[0.3], n_units=[25])) \
        .to_parquet(d / CF.BANKED_CROSSVAL)
    pd.DataFrame(dict(descriptor=["osi"], ars_metric=["ks_gue_med"], n_sessions=[12], fixed_rho=[rho])) \
        .to_parquet(d / CF.BANKED_META)


def test_a0_comparison(tmp_path):
    ks = [0.11, 0.2, float("nan")]
    _banked(tmp_path / "b", ks, 0.3631)
    _banked(tmp_path / "a", ks, 0.36349)
    assert A0.compare(tmp_path / "a", tmp_path / "b")["passed"]
    _banked(tmp_path / "a", [0.11 + 5e-13, 0.2, float("nan")], 0.3631)
    assert A0.compare(tmp_path / "a", tmp_path / "b")["passed"]
    _banked(tmp_path / "a", [0.11 + 2e-12, 0.2, float("nan")], 0.3631)
    c = A0.compare(tmp_path / "a", tmp_path / "b")
    assert not c["passed"] and c["units"]["n_mismatch"] == 1
    _banked(tmp_path / "a", ks, 0.3636)
    c = A0.compare(tmp_path / "a", tmp_path / "b")
    assert c["units"]["pass"] and not c["meta"]["pass"]
    _banked(tmp_path / "a", [0.11, 0.2, 0.5], 0.3631)                  # nan vs number is a mismatch
    assert not A0.compare(tmp_path / "a", tmp_path / "b")["units"]["pass"]


def test_a0_attribution_names_the_first_broken_link():
    rec = dict(nwb={1: dict(ok=True)}, stage_per_session=dict(returncode=0, session_errors=[], log="x"),
               stage_meta=dict(returncode=0, session_errors=[], log="y"), dry_check=dict(chosen_rev="c" * 40),
               comparison=dict(units=dict(pass_=True, missing_in_a0=0, extra_in_a0=0, n_mismatch=3, max_abs_diff=1e-9,
                                          **{"pass": False}), meta=dict(**{"pass": True})))
    assert A0.attribute(rec).startswith("per-unit ks_gue_med: 3 units")
    rec["stage_per_session"]["session_errors"] = ["  session 7: error: boom"]
    assert A0.attribute(rec).startswith("legacy execution")


# ------------------------------------------------------------------------------------- legacy AST helpers
def test_path_normalisation_separates_path_edits_from_code_edits():
    a = ast.parse("def f(sid):\n    p = Path(f'/home/combust/fmexplorer/allen_cache/session_{sid}')\n    return g(p)\n").body[0]
    b = ast.parse("def f(sid):\n    'doc'\n    p = Path(os.path.expandvars(f'$HOME/fmexplorer/allen_cache/session_{sid}'))\n"
                  "    return g(p)\n").body[0]
    c = ast.parse("def f(sid):\n    p = Path(f'/home/combust/fmexplorer/allen_cache/session_{sid}')\n    return h(p)\n").body[0]
    assert LH.norm_dump(a) != LH.norm_dump(b)
    assert LH.norm_dump(a, paths=True) == LH.norm_dump(b, paths=True)
    assert LH.norm_dump(a, paths=True) != LH.norm_dump(c, paths=True)
    d = ast.parse("X = Path(os.path.expandvars('$HOME/fmexplorer/allen_cache')).expanduser()").body[0]
    e = ast.parse("X = Path('/home/combust/fmexplorer/allen_cache')").body[0]
    assert LH.norm_dump(d, paths=True) == LH.norm_dump(e, paths=True)


def test_preamble_comparison_sees_every_statement():
    a = ast.parse("import numpy as np\nX = 1\n")
    b = ast.parse("import numpy as np\nX = 1\nY = X\n")
    assert LH.norm_dump(a) != LH.norm_dump(b)


def test_substitution_is_recorded_and_guarded():
    src = "from pathlib import Path\nA = Path('/home/combust/fmexplorer/allen_cache/x.csv')\nB = 1\n"
    new, rec = LH.apply_substitution(src, LH.substitution_map("/data/allen", "/out"))
    assert "Path('/data/allen/x.csv')" in new and rec == [(2, src.splitlines()[1], new.splitlines()[1])]
    with pytest.raises(RuntimeError, match="outside string constants"):
        LH.apply_substitution("B = 1\nC = B\n", [("B", "D")])


def test_call_graph_follows_imports_constants_and_methods():
    files = {
        "a.py": "from b import helper, Rec\nK = 3\ndef entry(x):\n    r = Rec()\n    return helper(r.go(x)) + K\n"
                "def unused():\n    return 0\n",
        "b.py": "import numpy as np\nclass Rec:\n    def go(self, x):\n        return inner(x)\n    def other(self):\n"
                "        return 1\ndef inner(x):\n    return x\ndef helper(v):\n    return np.sum(v)\n",
    }
    g = LH.call_graph(files.__getitem__, {"a": "a.py", "b": "b.py"}, (("a.py", "entry"),))
    names = {f"{f}::{n}" for f, n in g}
    assert {"a.py::entry", "a.py::K", "b.py::helper", "b.py::Rec", "b.py::Rec.go", "b.py::inner"} <= names
    assert "a.py::unused" not in names and "b.py::Rec.other" not in names


def test_import_audit_red_path(monkeypatch, tmp_path):
    import sys
    import types
    m = types.ModuleType("planted_live")
    m.__file__ = "/home/combust/fmexplorer/criticality_tool/arithmetic_toolkit.py"
    monkeypatch.setitem(sys.modules, "planted_live", m)
    with pytest.raises(RuntimeError, match="planted_live"):
        LH.audit(tmp_path)


def test_a0_dry_check_runs_and_records_the_choice(tmp_path):
    import sys
    out = tmp_path / "dry.json"
    r = subprocess.run([sys.executable, str(CF.ROOT / "reread/h1/a0_reproduce.py"), "--dry-check", "--out", str(out)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    d = json.loads(out.read_text())
    ident = d["ast_identity"]
    assert ident["rev_a"] == CF.PIN and ident["rev_b"] == CF.PRE_DEID
    assert d["chosen_rev"] == (CF.PIN if ident["identical"] else CF.PRE_DEID)
    mods = d["import_audit"]["chosen"]["module_files"]
    assert {"run_per_session_h1", "run_meta_analysis", "run_h1", "loader", "ars_classify", "arithmetic_toolkit"} <= set(mods)
    assert mods["loader"] == "phase24/loader.py"                    # not phase22a/loader.py
    assert all(v["expanded"] for rows in d["path_literals_at_pin"].values() for v in rows)

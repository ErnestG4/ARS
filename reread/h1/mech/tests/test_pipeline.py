"""The §9.F path end to end on stand-ins (cheap: a 200-presentation table, 3 replicates per job, chunks of 2):
dryrun.prepare -> jobs.worker -> jobs.verify -> assemble -> doubleread (two read processes, cmp of every file).

Also: chunk determinism (the same seed words give byte-identical chunks), the merge/verify refusals (duplicates, a
changed seed word, gaps), the clock-free writers of the cmp'd outputs, and the real read's refusal without gates.
"""
import ast
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from reread.h1.mech import assemble as AS, config as CF, doubleread as DRD, dryrun as DR, jobs as J, read as RD

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def dry(tmp_path_factory):
    d = tmp_path_factory.mktemp("dry")
    info = DR.prepare(d, first_n=200, n=3, chunk=2)
    man = J.load_manifest(d / "MECH_JOBS.json")
    assert J.worker(man, "workstation", 4, d / "chunks") == 0
    AS.assemble(man, d / "chunks", d / "assembled")
    return d, man, info


def test_standin_structure_is_two_strata_two_groups(dry):
    _, man, info = dry
    assert [s["struct_id"] for s in man["f12"]] == ["s754312389_E0M0", "s754312389_E1M1"]
    assert [g["struct_id"] for g in man["f4"]] == ["s754312389_E0", "s754312389_E1"]
    assert len(man["members"]) == 2 and not man["omitted_pending_rates"]
    assert all(j["tag"].startswith(DR.DRY_PREFIX) for j in man["jobs"].values())


def test_chunks_byte_identical_for_same_seed_words(dry, tmp_path):
    d, man, _ = dry
    man = dict(man, code_sha256=J.code_sha())
    for jid in ("F12.conf.U1__s754312389_E1M1", "F4.power.1-2.e0.2__s754312389_E0", "F12.power.F1.e0.4__s754312389_E0M0"):
        job = man["jobs"][jid]
        p = J.chunk_path(d / "chunks", jid, 2, "workstation")
        arr = J.chunk_arrays(job, 2, 3, "workstation", man["code_sha256"], J.versions())
        J.save_npz(tmp_path / "a.npz", **arr)
        J.save_npz(tmp_path / "b.npz", **J.chunk_arrays(job, 2, 3, "workstation", man["code_sha256"], J.versions()))
        assert (tmp_path / "a.npz").read_bytes() == (tmp_path / "b.npz").read_bytes() == p.read_bytes()
        assert "wall_s" not in json.loads(str(np.load(p)["meta"]))


def test_verify_refuses_duplicates_changed_seeds_and_reports_gaps(dry, tmp_path):
    d, man, _ = dry
    man = dict(man, code_sha256=J.code_sha())
    c = tmp_path / "chunks"
    shutil.copytree(d / "chunks", c)
    assert J.missing(man, J.verify(man, c)) == []
    jid = "F12.cal__s754312389_E0M0"
    src = J.chunk_path(c, jid, 0, "workstation")
    shutil.copy(src, J.chunk_path(c, jid, 0, "char"))
    with pytest.raises(RuntimeError, match="duplicate"):
        J.verify(man, c)
    J.chunk_path(c, jid, 0, "char").unlink()
    meta, rows, aux = J.read_chunk(src)
    meta["seed_words"][0][-1] += 1
    J.save_npz(src, rows=rows, aux=aux, meta=np.array(json.dumps(meta)))
    with pytest.raises(RuntimeError, match="disagrees"):
        J.verify(man, c)
    src.unlink()
    assert J.missing(man, J.verify(man, c)) == [(jid, 0)]


def test_dry_run_double_read_is_bit_identical(dry):
    d, man, _ = dry
    out = d / "read"
    rc = DRD.main(["--out-root", str(out), "--mode", "standin", "--jobs", str(d / "MECH_JOBS.json"), "--assembled",
                   str(d / "assembled"), "--standin", str(d), "--workers", "2", "--relaxed-preflight"])
    assert rc == 0
    c = json.loads((out / "compare.json").read_text())
    assert c["identical"] and c["n_files"] == 5 and not c["differ"]
    for p in (out / "read1").rglob("*.json"):
        txt = p.read_text()
        assert "wall_s" not in txt and "cpu_s" not in txt
    u = json.loads((out / "read1" / "units" / "754312389" / "900000002.json").read_text())
    assert u["F5"]["label"] == CF.F5_LABEL and u["F4"]["lock_readout"]["fundamental_status"].startswith("UNVALIDATED")
    assert (out / "read1.timing.json").exists() and not list((out / "read1").rglob("*.timing.json"))


# ------------------------------------------------------------------------------------------------- clock-free writers
CMP_WRITERS = ("read.py", "assemble.py", "stats.py", "gen.py", "blocks.py", "tables.py", "structures.py", "config.py")
CLOCK = {"time", "datetime", "socket"}
CLOCK_ATTR = {"perf_counter", "process_time", "monotonic", "time_ns", "gethostname", "now", "utcnow", "today"}


@pytest.mark.parametrize("name", CMP_WRITERS)
def test_cmp_output_writers_use_no_clock(name):
    tree = ast.parse((HERE / name).read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert not {a.name.split(".")[0] for a in node.names} & CLOCK, f"{name}: imports {node.names[0].name}"
        if isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] not in CLOCK, f"{name}: from {node.module} import"
        if isinstance(node, ast.Attribute):
            assert node.attr not in CLOCK_ATTR, f"{name}: .{node.attr}"


# ------------------------------------------------------------------------------------------------------ refusal
def test_real_read_refuses_without_gate_files(dry, tmp_path, monkeypatch):
    d, man, _ = dry
    with pytest.raises(RD.Refusal, match="does not exist"):
        RD.gate_check(tmp_path / "nothing", man)
    called = []
    monkeypatch.setattr(RD, "preflight", lambda mode, relaxed=False: {})
    monkeypatch.setattr(RD, "spikes_for", lambda *a, **k: called.append(a) or (_ for _ in ()).throw(AssertionError))
    with pytest.raises(RD.Refusal):
        RD.run_read(1, "real", d / "MECH_JOBS.json", tmp_path / "nothing", tmp_path / "out")
    assert not called and not (tmp_path / "out").exists()
    # changed, incomplete, or another manifest's gate files: refused too
    a = tmp_path / "assembled"
    shutil.copytree(d / "assembled", a)
    RD.gate_check(a, man)
    g = json.loads((a / "gates_F4.json").read_text())
    g["groups"]["s754312389_E0"]["outcome"] = "PASS"
    (a / "gates_F4.json").write_text(json.dumps(g))
    with pytest.raises(RD.Refusal, match="changed"):
        RD.gate_check(a, man)
    shutil.copy(d / "assembled" / "gates_F4.json", a / "gates_F4.json")
    A = json.loads((a / "ASSEMBLED.json").read_text())
    (a / "ASSEMBLED.json").write_text(json.dumps(dict(A, complete=False)))
    with pytest.raises(RD.Refusal, match="incomplete"):
        RD.gate_check(a, man)
    (a / "ASSEMBLED.json").write_text(json.dumps(A))
    with pytest.raises(RD.Refusal, match="different manifest"):
        RD.gate_check(a, dict(man, n=dict(man["n"], cal=999)))


def test_real_read_needs_f5_decision():
    with pytest.raises(RD.Refusal, match="F5 decision"):
        RD.f5_setting("real", None, None)
    assert RD.f5_setting("standin", None, None)[0] == "run"

"""A2 shared calibration (Amendment 3): strata, subset, manifest, self-describing chunks and their merge verification,
the first-wave stop, the assembly rounds, both agreement modes, and the hand-off to arms.arm_a2. Synthetic only."""
import json
import shutil

import numpy as np
import pytest

import synth
from engine import verdict
from reread.h1 import a2_assemble as AS, a2_jobs as J, arms, config as CF, data, strata


@pytest.fixture(autouse=True)
def _no_rlimit_in_pytest(monkeypatch):
    """compute_chunk caps its process's address space (gates/common.cap_memory). Called in the pytest process itself,
    that cap would persist and starve every later test, so it is a no-op here (pool workers are separate processes)."""
    from gates import common as C
    monkeypatch.setattr(C, "cap_memory", lambda gb: None)


def _u(sid, uid, nq, rates, counts=None, f_lo=0.15):
    return dict(session_id=sid, unit_id=uid, n_qualifying=nq, counts=counts or [35] * 4, f_lo_unit=f_lo,
                cond_rates={f"c{i}": r for i, r in enumerate(rates)}, conditions_refused=[])


@pytest.fixture
def units():
    # session 1: 8 qualified units + 1 below N_min; modulation depth set by the spread of the condition rates
    out = [_u(1, 10 + i, nq, [10, 10 + d, 10 - d], f_lo=0.14 + 0.001 * i)
           for i, (nq, d) in enumerate([(4000, 1), (5000, 9), (6000, 2), (7000, 8), (8000, 3), (9000, 7),
                                        (10000, 4), (11000, 6)])]
    out.append(_u(1, 99, 3999, [10, 20, 0]))
    out += [_u(2, 200 + i, 4000 + 1000 * i, [5, 5 + i, 5 - i * 0.5]) for i in range(5)]
    return out


# --------------------------------------------------------------------------------------------------------- strata
def test_strata_assignment_and_medoids(units):
    st = strata.assign(units, 4000)
    s1 = st[1]
    assert set(s1) == {"E0M0", "E0M1", "E1M0", "E1M1"}
    assert all(99 not in d["members"] for d in s1.values())                 # below N_min: never stratified
    assert s1["E0M1"]["members"] == [11, 13] and s1["E0M0"]["members"] == [10, 12]
    assert s1["E1M0"]["members"] == [14, 16] and s1["E1M1"]["members"] == [15, 17]
    assert s1["E0M1"]["medoid"] == 11                                       # tie at the median -> lowest unit id
    assert s1["E1M1"]["f_lo"] == pytest.approx(0.147)                       # S6: max over the stratum's units
    assert sum(len(d["members"]) for d in st[2].values()) == 5


def test_modulation_depth_is_cv_of_condition_rates():
    assert strata.modulation_depth({"a": 10, "b": 20, "c": 30}) == pytest.approx(np.std([10, 20, 30]) / 20)


def test_subset_draw_is_deterministic_and_sized(units):
    a, b = strata.subsets(units, 4000), strata.subsets(units, 4000)
    assert a == b and len(a[1]) == 2 and len(a[2]) == 2 and set(a[1]) <= set(range(10, 18))
    assert strata.subset_size(52) == 6 and strata.subset_size(9) == 2 and strata.subset_size(1) == 1
    assert strata.draw_subset(list(range(100)), 7) == strata.draw_subset(list(range(100))[::-1], 7)
    assert strata.draw_subset(list(range(100)), 7) != strata.draw_subset(list(range(100)), 8)


def test_split_once_event_count_halves(units):
    by = {(u["session_id"], u["unit_id"]): u for u in units}
    h = strata.split_once({k[1]: v for k, v in by.items() if k[0] == 1}, [10, 11, 12, 13])
    assert h == {"lo": [10, 11], "hi": [12, 13]}


def test_unit_structure_from_trials_in_stimulus_order():
    p = synth.presentation_table(n_rep=3, n_blank=4)
    tr, lab, _ = data.presentation_trials(synth.gue_unit(p, np.random.default_rng(3), per_pres=40), p)
    s = strata.unit_structure(1, 2, tr, lab)
    assert s["counts"] == [len(ev) for ev, _ in tr if len(ev) >= 30]       # presentation order
    assert s["n_qualifying"] == sum(s["counts"]) and "blank" not in s["cond_rates"]
    a2 = arms.arm_a2(tr, lab, 1, 2, n_min=10 ** 9, d30_fallback=False)
    assert s["f_lo_unit"] == a2["f_lo"] and sorted(s["counts"]) == sorted(a2["counts"])


# ------------------------------------------------------------------------------------------------ manifest, chunks
def _tiny_manifest(units, n=4, chunk=2, model=None):
    man, _ = J.build(units, 4000, n_cal=n, n_val=n, chunk=chunk,
                  cost_model=dict(per_replicate_s=model or CF.COST_MODEL_S, machine_factor=CF.MACHINE_FACTOR,
                                  max_ratio=1.25))
    return man


def test_manifest_jobs_and_round_robin_tasks(units):
    man = _tiny_manifest(units)
    kinds = [j["kind"] for j in man["jobs"].values()]
    assert kinds.count("stratum") == 4 + len(strata.assign(units, 4000)[2]) and kinds.count("unit") == 4
    for j in man["jobs"].values():
        assert j["structure_sha256"] == J.structure_sha(j["counts"], j["f_lo"])
    t = J.tasks(man)
    assert len(t) == len(man["jobs"]) * 3 * 2 * 2 and len({x[0] for x in t[:len(man["jobs"])]}) == len(man["jobs"])


def _compute_all(man, chunks, machine="workstation", only=None):
    from gates import common as C
    env, csha = C.environment(), J.code_sha()
    for jid, t, s, r0, r1 in J.tasks(man):
        if only is None or jid in only:
            J.compute_chunk((man["jobs"][jid], t, s, r0, r1, machine, str(chunks), env, csha))


def test_chunks_are_self_describing_and_merge_verification(units, tmp_path):
    man = _tiny_manifest(units)
    a, b = tmp_path / "ws", tmp_path / "spot"
    tasks = J.tasks(man)
    from gates import common as C
    env, csha = C.environment(), J.code_sha()
    for k, (jid, t, s, r0, r1) in enumerate(tasks):              # two machines, half each
        d, m = (a, "workstation") if k % 2 == 0 else (b, "spot")
        J.compute_chunk((man["jobs"][jid], t, s, r0, r1, m, str(d), env, csha))
    merged = tmp_path / "merged"
    shutil.copytree(a, merged)
    shutil.copytree(b, merged, dirs_exist_ok=True)               # what an rsync merge produces
    idx = J.verify(man, merged)
    assert len(idx) == len(tasks) and {v["meta"]["machine"] for v in idx.values()} == {"workstation", "spot"}
    meta = next(iter(idx.values()))["meta"]
    assert {"job_id", "template", "set", "r0", "r1", "seed_words", "environment", "structure_sha256", "code_sha256",
            "wall_s"} <= set(meta)
    # a duplicate (the same chunk computed on two machines) is refused
    p = next(iter(idx.values()))["path"]
    shutil.copy(p, p.replace("__workstation", "__char").replace("__spot", "__char"))
    with pytest.raises(RuntimeError, match="duplicate chunk"):
        J.verify(man, merged)
    # a manifest whose job changed (seeds or structure) refuses the old chunks
    man2 = json.loads(json.dumps(man))
    jid = sorted(man2["jobs"])[0]
    man2["jobs"][jid]["session_id"] += 1                          # changes every seed word of that job
    shutil.rmtree(merged)
    shutil.copytree(a, merged)
    with pytest.raises(RuntimeError, match="seed_words"):
        J.verify(man2, merged)
    man3 = json.loads(json.dumps(man))
    man3["jobs"][jid]["structure_sha256"] = "0" * 64
    with pytest.raises(RuntimeError, match="structure_sha256"):
        J.verify(man3, merged)


def test_identical_chunks_on_any_machine(units, tmp_path):
    man = _tiny_manifest(units)
    jid, t, s, r0, r1 = J.tasks(man)[0]
    from gates import common as C
    m1 = J.compute_chunk((man["jobs"][jid], t, s, r0, r1, "workstation", str(tmp_path / "x"), C.environment(), "c"))
    m2 = J.compute_chunk((man["jobs"][jid], t, s, r0, r1, "char", str(tmp_path / "y"), C.environment(), "c"))
    r1_ = J.read_meta(J.chunk_path(tmp_path / "x", jid, t, s, r0, "workstation"))[1]
    r2_ = J.read_meta(J.chunk_path(tmp_path / "y", jid, t, s, r0, "char"))[1]
    assert r1_.tobytes() == r2_.tobytes() and m1["seed_words"] == m2["seed_words"]


def test_first_wave_stop_and_refusal(units, tmp_path):
    man = _tiny_manifest(units, model={"Poisson": 1e-6, "GOE": 1e-6, "GUE": 1e-6})
    rc = J.worker(man, "workstation", 2, tmp_path)
    stop = json.loads((tmp_path / "STOP_workstation.json").read_text())
    assert rc == 5 and stop["checkpoint"] == "first wave" and stop["ratio"] > 1.25
    assert len(J.verify(man, tmp_path)) < len(J.tasks(man))      # the queue was cancelled
    assert J.worker(man, "workstation", 2, tmp_path) == 6         # refuses while the stop record exists
    ok = tmp_path / "ok"
    man_ok = _tiny_manifest(units, model={"Poisson": 1e3, "GOE": 1e3, "GUE": 1e3})
    assert J.worker(man_ok, "workstation", 2, ok, share="0/2") == 0
    st = J.status(man_ok, ok)
    assert st["replicates_done"] * 2 == st["replicates_total"] and st["cost_ratio"]["workstation"]["ratio"] < 1
    assert J.worker(man_ok, "spot", 2, ok, share="1/2") == 0
    assert J.status(man_ok, ok)["complete_jobs"] == len(man_ok["jobs"])


# ------------------------------------------------------------------------------------------------- agreement modes
def _cal(g, n, bins, T):
    rows = T * g.lognormal(0, 0.03, (n, len(bins)))
    c = verdict.calibrate_d16(rows, bins, "GUE")
    return dict(templates={"GUE": dict(radius=c["radius"], se=AS.radius_boot_se(rows, bins, "GUE", B=200,
                                                                                seed=int(g.integers(1 << 30))))})


def test_agreement_modes_on_exactly_equivalent_calibrations():
    g = np.random.default_rng(20261051)
    bins = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(10)]
    T = verdict.template_bins(bins)["GUE"]
    fails = {m: 0 for m in CF.AGREE_MODES}
    sims = 150
    for _ in range(sims):
        a, b = _cal(g, 600, bins, T), _cal(g, 600, bins, T)
        for m in CF.AGREE_MODES:
            fails[m] += not AS.agrees(a, b, m)["passed"]
    assert 0.08 <= fails["will_2se_unit"] / sims <= 0.28        # ~17% per template (Amendment 3's D23 failure)
    assert fails["diff_3se"] / sims <= 0.03                      # ~0.75% per template
    with pytest.raises(ValueError):
        AS.agrees(a, b, "nope")


def test_radius_boot_se_matches_calibrate_d16():
    g = np.random.default_rng(1)
    bins = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(6)]
    rows = verdict.template_bins(bins)["GUE"] * g.lognormal(0, 0.03, (300, 6))
    idx = np.random.default_rng(5).integers(0, 300, (1, 300))
    want = verdict.calibrate_d16(rows[idx[0]], bins, "GUE")["radius"]
    L = np.log(rows) - np.log(verdict.template_bins(bins)["GUE"])
    Ls = L[idx]
    got = np.quantile(np.max(Ls ** 2 / Ls.var(axis=1, ddof=1)[:, None, :], axis=2), 0.99, axis=1)[0]
    assert got == pytest.approx(want, rel=1e-12)


# ------------------------------------------------------------------------------------------------------ assembly
def test_assembly_rounds_split_then_per_unit(units, tmp_path, monkeypatch):
    units = [u for u in units if u["session_id"] == 1]
    man = _tiny_manifest(units, n=8, chunk=4)
    ch = tmp_path / "chunks"
    _compute_all(man, ch)
    monkeypatch.setattr(AS, "agrees", lambda a, b, m: dict(templates={}, passed=False))      # every subset unit fails
    code, rec = AS.assemble(man, ch, units, "diff_3se", tmp_path / "out", B=50)
    assert code == 4 and rec["fraction_disagreeing"] == 1.0
    man2 = json.loads((tmp_path / "out" / "JOBS_round2.json").read_text())
    assert man2["rounds"] == [1, 2] and any(".lo" in j or ".hi" in j for j in man2["jobs"])
    code, rec = AS.assemble(man2, ch, units, "diff_3se", tmp_path / "out", B=50)
    assert code == 3                                                  # the round-2 chunks do not exist yet
    _compute_all(man2, ch, only=set(man2["jobs"]) - set(man["jobs"]))
    code, rec = AS.assemble(man2, ch, units, "diff_3se", tmp_path / "out", B=50)
    assert code == 4
    man3 = json.loads((tmp_path / "out" / "JOBS_round3.json").read_text())
    _compute_all(man3, ch, only=set(man3["jobs"]) - set(man2["jobs"]))
    code, rec = AS.assemble(man3, ch, units, "diff_3se", tmp_path / "out", B=50)
    assert code == 0 and rec["outcome"] == "ASSEMBLED"
    table = json.loads((tmp_path / "out" / "calibrations.json").read_text())
    q = [u["unit_id"] for u in strata.qualified(units, 4000)]
    assert sorted(int(k.split(":")[1]) for k in table) == sorted(q)
    pu = {(s_, l) for s_, l in man3["per_unit_strata"]}
    assert pu and all(("." in l) for _, l in pu)                       # only split halves go per-unit
    for k, v in table.items():
        per_unit = (1, v["stratum"]) in pu
        assert ("_u" in v["source_job"]) == per_unit or (not per_unit and "_u" in v["source_job"]
                                                          and int(k.split(":")[1]) in man["subsets"]["1" if "1" in
                                                                                                   man["subsets"] else 1])
    split = {x.split(":")[1] for x in man2["split"]}
    for k, v in table.items():                                         # a stratum is split iff it held a failing unit
        assert ("." in v["stratum"]) == (v["stratum"].split(".")[0] in split)
    assert all(v["valid"] is False for v in table.values())           # 8 validation replicates cannot pass Wilson


def test_assembly_without_split_uses_stratum_calibrations(units, tmp_path, monkeypatch):
    units = [u for u in units if u["session_id"] == 1]
    man = _tiny_manifest(units, n=8, chunk=4)
    ch = tmp_path / "chunks"
    _compute_all(man, ch)
    monkeypatch.setattr(AS, "agrees", lambda a, b, m: dict(templates={}, passed=True))
    code, rec = AS.assemble(man, ch, units, "will_2se_unit", tmp_path / "out", B=50)
    table = json.loads((tmp_path / "out" / "calibrations.json").read_text())
    sub = set(man["subsets"]["1"] if "1" in man["subsets"] else man["subsets"][1])
    for k, v in table.items():
        uid = int(k.split(":")[1])
        assert ("_u" in v["source_job"]) == (uid in sub)


def test_hand_off_to_arm_a2(tmp_path):
    p = synth.presentation_table(n_rep=3, n_blank=4)
    tr, lab, _ = data.presentation_trials(synth.gue_unit(p, np.random.default_rng(3), per_pres=60), p)
    own = arms.arm_a2(tr, lab, 1, 2, n_min=10 ** 9, d30_fallback=False)["f_lo"]
    for f_lo, expect_void in ((own * 1.5, False), (own * 0.5, True)):
        bins = verdict.band_bins_d16(max(f_lo, own))
        entry = dict(source_job="s1_E0M0", f_lo=f_lo, bins=[list(b) for b in bins],
                     templates={t: dict(v=[1.0] * len(bins), radius=1e9, n=10, validation=dict(passed=True))
                                for t in CF.CAL_TEMPLATES})
        a2 = arms.arm_a2(tr, lab, 1, 2, n_min=1000, d30_fallback=False,
                         calibrate_fn=AS.calibrate_fn_from({"1:2": entry}), f_lo_cal=f_lo)
        if expect_void:
            assert a2["label"] == "VOID" and "below the unit's floor" in a2["void_reason"]
        else:
            assert a2["f_lo"] == f_lo and a2["valid"] and np.isfinite(a2["d_GUE"])


def test_weighted_shares_partition_the_tasks():
    t = list(range(100))
    parts = [J.share_of(t, "0-11/37"), J.share_of(t, "12-33/37"), J.share_of(t, "34-36/37")]
    assert sorted(sum(parts, [])) == t and sum(map(len, parts)) == 100
    with pytest.raises(ValueError):
        J.share_of(t, "37/37")


# --------------------------------------------------------------------------------------------- Amendment 4
def _floor_units(step):
    """One session, 20 qualified units; every `step`-th unit (0 = none) has a floor far below the others, so most
    strata mix far and near floors."""
    out = []
    for i in range(20):
        far = bool(step) and i % step == 0
        out.append(_u(1, 100 + i, 4000 + 37 * i, [10, 10 + (i % 7), 10 - (i % 5)],
                      f_lo=(0.06 if far else 0.15) + 0.001 * i))
    return out


def test_band_loss_report_and_floor_split():
    for step, fired in ((5, False), (2, True)):
        units = _floor_units(step)
        man, loss = J.build(units, 4000)
        assert loss["split_fired"] is fired and man["band_loss_summary"]["split_fired"] is fired
        b = loss["before_split"]
        assert b["n_units"] == 20 and set(b["per_unit"]) == {f"1:{100 + i}" for i in range(20)}
        assert all(v["ratio"] >= 1 for v in b["per_unit"].values())
        if fired:
            assert b["fraction_ratio_gt2"] > 0.25
            assert any(".f0" in l or ".f1" in l for l in man["strata"][1])
            assert loss["after_split"]["fraction_ratio_gt2"] < b["fraction_ratio_gt2"]
            for lab, d in man["strata"][1].items():               # new medoids and f_lo per sub-stratum
                assert d["medoid"] in d["members"]
                assert d["f_lo"] == max(u["f_lo_unit"] for u in units if u["unit_id"] in d["members"])
        else:
            assert b["fraction_ratio_gt2"] <= 0.25 and not any("." in l for l in man["strata"][1])
        assert man["subsets"] == strata.subsets(units, 4000)      # the subset never changes
        for uid in man["subsets"][1]:                             # its unit jobs sit in the (sub)stratum's f_lo
            lab = next(l for l, d in man["strata"][1].items() if uid in d["members"])
            assert J.unit_job_id(1, uid, man["strata"][1][lab]["f_lo"]) in man["jobs"]


def test_projected_cost():
    man, _ = J.build(_floor_units(0), 4000)
    want = len(man["jobs"]) * (0.99 + 1.33 + 1.33) * 6000 / 3600
    assert J.projected_cpu_h(man) == pytest.approx(want)


def test_default_agreement_mode_is_the_ruled_one():
    import inspect
    assert inspect.signature(AS.assemble).parameters["mode"].default == "diff_3se"
    assert inspect.signature(AS.power_check).parameters["mode"].default == "diff_3se"


def test_power_check_detects_planted_shifts():
    g = np.random.default_rng(3)
    bins = [(0.15 + 0.05 * i, 0.2 + 0.05 * i) for i in range(10)]
    T = verdict.template_bins(bins)["GUE"]
    man = dict(templates=["GUE"], n_cal=2000, n_val=40, chunk=1000)
    idx, cals = {}, {}
    for jid in ("s1_E0M0", "s1_u5_fX"):
        rows = T * g.lognormal(0, 0.03, (2000, 10))
        for r0 in (0, 1000):
            idx[(jid, "GUE", "cal", r0)] = dict(rows=rows[r0:r0 + 1000])
        val = T * g.lognormal(0, 0.03, (40, 10))
        cals[jid] = dict(bins=[list(b) for b in bins], templates={"GUE": AS.calibration(rows, val, bins, "GUE", 1, B=200)})
    p = AS.power_check(man, idx, cals, {"1:5": ("s1_E0M0", "s1_u5_fX")}, draws=200,
                       grid=(0.005, 0.02, 0.05, 0.10, 0.25, 0.5))
    r = p["per_unit"]["1:5"]["GUE"]["detection_rate"]
    assert r["0.0"] <= 0.2 and r["0.5"] >= 0.9 and r["0.5"] >= r["0.02"]
    assert p["per_unit"]["1:5"]["GUE"]["smallest_delta_90"] is not None
    assert p["per_template"]["GUE"]["median_smallest_delta_90"] == p["per_unit"]["1:5"]["GUE"]["smallest_delta_90"]


def test_descriptive_spectrum_below_the_stratum_floor():
    p = synth.presentation_table(n_rep=3, n_blank=4)
    tr, lab, _ = data.presentation_trials(synth.gue_unit(p, np.random.default_rng(3), per_pres=60), p)
    own = arms.arm_a2(tr, lab, 1, 2, n_min=10 ** 9, d30_fallback=False)["f_lo"]
    f_lo = own * 2.5
    bins = verdict.band_bins_d16(f_lo)
    entry = dict(source_job="s1_E0M0", f_lo=f_lo, bins=[list(b) for b in bins],
                 templates={t: dict(v=[1.0] * len(bins), radius=1e9, n=10, validation=dict(passed=True))
                            for t in CF.CAL_TEMPLATES})
    a2 = arms.arm_a2(tr, lab, 1, 2, n_min=1000, d30_fallback=False, calibrate_fn=AS.calibrate_fn_from({"1:2": entry}),
                     f_lo_cal=f_lo)
    d = a2["descriptive_spectrum"]
    assert a2["bins"][0][0] >= f_lo - 1e-12                          # gated readouts: stratum f_lo bins only
    assert d["bins"][0][0] < f_lo and d["band_loss_ratio"] == pytest.approx(2.5)
    assert all((lab_ == "uncalibrated below the stratum f_lo") == (b[0] < f_lo) for b, lab_ in zip(d["bins"], d["band"]))
    assert "uncalibrated below the stratum f_lo" in d["band"] and d["band"][-1] == "calibrated"

# SPDX-License-Identifier: AGPL-3.0-or-later
"""Correction M10 (Will 2026-11-04): the 25/50/75% cost checkpoints count only the chunks completed in the current
launch, as fractions of what was left at launch. Before M10 they counted the share's earlier chunks too, so a resume
of a share already 74% done fired its 75% checkpoint almost at once and then never checked again."""
import json
import shutil

from reread.h1.mech import dryrun as DR, jobs as J


def test_checkpoints_are_fractions_of_this_launch(tmp_path, capsys):
    d = tmp_path / "dry"
    DR.prepare(d, first_n=200, n=3, chunk=2)
    man = J.load_manifest(d / "MECH_JOBS.json")
    man["cost_model"] = dict(man["cost_model"], max_ratio=1e9)       # this test is about when checks fire, not ratios
    assert J.worker(man, "workstation", 1, d / "chunks", blocks=["F12null"]) == 0
    files = sorted((d / "chunks").glob("*/*.npz"))
    n = len(files)
    assert n >= 8
    left = 4                                                          # resume with 4 chunks left: >= 50% already done
    for p in files[:left]:
        p.unlink()
        p.with_name(p.name[:-4] + ".timing.json").unlink()
    capsys.readouterr()
    assert J.worker(man, "workstation", 1, d / "chunks", blocks=["F12null"]) == 0
    cps = [json.loads(l) for l in capsys.readouterr().out.splitlines() if l.startswith("{")]
    hits = {c["checkpoint"]: c["done"] - (n - left) for c in cps if c["checkpoint"].endswith("% complete")}
    assert hits == {"25% complete": 1, "50% complete": 2, "75% complete": 3}, cps
    shutil.rmtree(d)

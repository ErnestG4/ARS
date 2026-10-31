"""§9.F dry run inputs (reread/H1_MECH_RULE.md §5 step 0): the 4 synthetic stand-in units on a real session table
(structures.build_standin), and their manifest at 20 replicates per block with the dry-run tag prefix
'H1.MECH.DRYRUN.' (so no dry-run seed word equals a production one).

  dryrun.py --out DIR [--first-n N] [--n 20] [--chunk 10]

Then the exact launcher runs on DIR: jobs.py --worker, jobs.py --verify, assemble.py, doubleread.py --mode standin
(runs/run_mech_local.sh dryrun does all of it).
"""
import argparse
import json
import sys
from pathlib import Path

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import jobs as J, structures as SS  # noqa: E402

DRY_PREFIX = "H1.MECH.DRYRUN."


def prepare(out, first_n=None, n=20, chunk=10):
    out = Path(out)
    info = SS.build_standin(out, first_n)
    a2 = SS.load_a2(out / "standin_structures.json", out / "standin_jobs.json")
    rates = json.loads((out / "standin_rates.json").read_text())["rates"]
    gap_rates = json.loads((out / "standin_gap_rates.json").read_text())["gap_rates"]     # Correction M4
    man = J.build_manifest(a2, rates, n={k: n for k in ("cal", "val", "conf", "power", "member")}, chunk=chunk,
                           tag_prefix=DRY_PREFIX, first_n=first_n, kind="dryrun", gap_rates=gap_rates)
    man["inputs"]["rates"], man["inputs"]["rates_sha256"] = str(out / "standin_rates.json"), \
        SS.sha_file(out / "standin_rates.json")
    # The dry run tests the pipeline and the cmp (TOOLKIT §9.F), not cost: its stand-ins (14-26 Hz on the full table)
    # are not production structures, so the first-wave stop is disabled here (the first 2026-10-31 dry run stopped on
    # it). Timings still go to the sidecars. Production manifests keep max_ratio = 1.25.
    man["cost_model"]["max_ratio"] = float("inf")
    man["cost_model"]["note"] = "dry run: first-wave stop disabled (not a cost measurement)"
    J.write_manifest(man, out / "MECH_JOBS.json")
    return dict(info, jobs=len(man["jobs"]), by_block=man["n_jobs_by_block"], omitted=man["omitted_pending_rates"],
                f12=[s["struct_id"] for s in man["f12"]], f4=[g["struct_id"] for g in man["f4"]],
                members=[f"s{m['session_id']}_u{m['unit_id']}" for m in man["members"]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--first-n", type=int)
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--chunk", type=int, default=10)
    a = ap.parse_args()
    print(json.dumps(prepare(a.out, a.first_n, a.n, a.chunk), indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())

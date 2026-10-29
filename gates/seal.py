"""The ENGINE_V2_SPEC seal (brief: seal before reading; Will 2026-10-28: §7 closed -> seal -> H1 rule -> H1).
Committed before it runs. Usage: seal.py [--write]

Checks every condition below and REFUSES (exit 1, nothing written) if any fails. With --write and all conditions met, it
writes gates/SEAL.json: the sha256 of ENGINE_V2_SPEC.md, DECISIONS.md, engine/*.py and every gate result file it
relies on, with each result's outcome and its §7 status. The caller then marks the spec header SEALED and commits; a
local tag `engine-v2-seal` is added (tags are not pushed: nothing is pushed without Will).

Conditions:
  R1  every required gate's committed result reads PASS (or the D18/D19 recorded reading, listed below);
  R2  every §7 pair in gates/results/Convergence/result.json is AGREE, except the recorded exceptions:
        G0.lock   -> superseded by G0.lock.D27 (family level, D27), which must AGREE;
        G0.Fibonacci -> G0.Fibonacci.D30 must PASS at 1x and 2x, OR the D30 fallback is recorded in
                       gates/RESULTS.md ("unresolved known limitation"), in which case it is listed as uncertified;
  R3  every power check (D22.power, D25.power) and known-answer check (D20.lines.check, D21.oracle.check,
      D28.lattice_seg.check) reads PASS;
  R4  the working tree has no uncommitted change under engine/, gates/*.py or ENGINE_V2_SPEC.md.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

ROOT = C.ROOT
REQUIRED = ["G0.CUE", "G0.COE", "G0.GUE-sc", "G0.GUE-local", "G0.GOE", "G0.Poisson", "G0.picket", "G0.jitter",
            "G0.circle", "G0.zeta-rigidity", "G0.Fibonacci-rigidity", "G0.lock.D27", "G1.units", "G1b.origin",
            "G2.class.fresh", "G2.rate.row", "G2.lock.D25", "G2.lock.D22", "G3.regression", "G4.family.D25",
            "G4.sched.D22"]
CHECKS = ["D22.power", "D25.power", "D20.lines.check", "D21.oracle.check", "D28.lattice_seg.check"]
EXCEPT = {"G0.lock": "superseded by G0.lock.D27 (D27)"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def result(g):
    p = C.RESULTS / g / "result.json"
    return (json.loads(p.read_text()), p) if p.exists() else (None, p)


def main():
    fails, files = [], {}
    for g in REQUIRED + CHECKS:
        r, p = result(g)
        if r is None or not str(r.get("outcome", "")).startswith("PASS"):
            fails.append(f"R1/R3 {g}: {None if r is None else r.get('outcome')}")
        else:
            files[str(p.relative_to(ROOT))] = dict(sha256=sha(p), outcome=r["outcome"])
    conv, _ = result("Convergence")
    uncertified = []
    for g, v in (conv or {}).get("pairs", {}).items():
        if v["status"] == "AGREE":
            continue
        if g in EXCEPT:
            continue
        if g == "G0.Fibonacci":
            a, _ = result("G0.Fibonacci.D30")
            b, _ = result("G0.Fibonacci.D30.x2")
            if a and b and a.get("outcome") == "PASS" and b.get("outcome") == "PASS":
                files["gates/results/G0.Fibonacci.D30/result.json"] = dict(sha256=sha(C.RESULTS / "G0.Fibonacci.D30/result.json"), outcome="PASS")
                files["gates/results/G0.Fibonacci.D30.x2/result.json"] = dict(sha256=sha(C.RESULTS / "G0.Fibonacci.D30.x2/result.json"), outcome="PASS")
                continue
            if "unresolved known limitation" in (ROOT / "gates/RESULTS.md").read_text():
                uncertified.append("G0.Fibonacci: quasicrystal pure-point readout uncertified (D30 fallback)")
                continue
        fails.append(f"R2 {g}: {v['status']}")
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "engine", "gates/*.py",
                            "ENGINE_V2_SPEC.md"], capture_output=True, text=True).stdout.strip()
    if dirty:
        fails.append(f"R4 uncommitted: {dirty.splitlines()[:5]}")
    if fails:
        print("REFUSED:", *fails, sep="\n  ")
        sys.exit(1)
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    seal = dict(sealed_at_commit=head, spec_sha256=sha(ROOT / "ENGINE_V2_SPEC.md"), decisions_sha256=sha(ROOT / "DECISIONS.md"),
                engine={str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT / "engine").glob("*.py"))},
                results=files, convergence=(conv or {}).get("pairs"), exceptions=EXCEPT, uncertified=uncertified,
                environment=C.environment())
    print("ALL CONDITIONS MET", json.dumps(dict(uncertified=uncertified, n_results=len(files))))
    if "--write" in sys.argv:
        (ROOT / "gates/SEAL.json").write_text(json.dumps(seal, indent=1) + "\n")
        print("wrote gates/SEAL.json")


if __name__ == "__main__":
    main()

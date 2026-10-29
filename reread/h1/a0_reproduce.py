"""Arm A0 of the H1 rule (reread/H1_RULE.md): the reproduction GATE.

  a0_reproduce.py --dry-check [--out F]   AST-identity check (pin vs last pre-de-identification tree) and the import-
                                          isolation audit of the legacy entry modules. Reads no data.
  a0_reproduce.py --run --out DIR [--data-root D] [--banked-dir B]
                                          the gate: choose the revision by the AST check, verify the NWB sha256 against
                                          inputs/stimulus/MANIFEST.json, run the legacy run_per_session_h1.py and then
                                          run_meta_analysis.py as scripts (two separate processes, as banked), live trees
                                          blocked, the data location substituted in the scratch archive (recorded);
                                          then compare to the banked parquets. Exit 0 = PASS; exit 3 = FAIL, with
                                          DIR/attribution.json written and nothing else run.

Gate (rule): per-unit ks_gue_med equals the banked parquet to 1e-12, and the meta-fixed rho (osi, ks_gue_med) equals
+0.363 at its printed precision (3 decimals).
"""
import argparse
import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__" or "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from reread.h1 import config as CF  # noqa: E402
from reread.h1 import legacy_h1 as LH  # noqa: E402

HERE = Path(__file__).resolve()
SCRIPTS = {"per_session": "phase24/run_per_session_h1.py", "meta": "phase24/run_meta_analysis.py"}
OUTPUTS = ("per_session_h1_ars.parquet", "per_session_h1_functional.parquet", "per_session_h1_crossval.parquet",
           "h1_meta_overall.parquet", "h1_meta_by_cre.parquet", "h1_meta_by_rate_quartile.parquet")


def sha256(p, chunk=1 << 24):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def _sub(args, env_extra=None, log=None, timeout=None):
    env = dict(os.environ, **CF.THREAD_ENV, **(env_extra or {}))
    r = subprocess.run([sys.executable, str(HERE), *args], env=env, capture_output=True, text=True, timeout=timeout)
    if log:
        Path(log).write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    return r


# ------------------------------------------------------------------------------------------------ stage: import audit
def stage_import(archive, script_rel, execute=False):
    """In a fresh process: block the live trees, put the archive and the script's dir on sys.path, then import (or,
    with execute, run as __main__) the legacy script; return the audit's local module map."""
    archive = Path(archive)
    script = archive / script_rel
    LH.install_blocker(archive, script.parent)
    if execute:
        from gates import common as C
        C.cap_memory(CF.A0_GB)
        runpy.run_path(str(script), run_name="__main__")
    else:
        sys.path.insert(0, str(script.parent))
        __import__(script.stem)
    return LH.audit(archive)


def import_audit(rev, data_root=CF.ALLEN_CACHE):
    archive, man = LH.ensure_archive(rev, data_root)
    maps = {}
    for stage, rel in SCRIPTS.items():
        r = _sub(["--stage", "import", "--archive", str(archive), "--script", rel])
        if r.returncode:
            raise RuntimeError(f"import audit of {rel} at {rev[:12]} failed:\n{r.stderr[-3000:]}")
        maps[stage] = json.loads(r.stdout.strip().splitlines()[-1])
    merged = {}
    for m in maps.values():
        for k, v in m.items():
            if merged.get(k, v) != v:
                raise RuntimeError(f"module {k} resolves to two files across stages: {merged[k]} / {v}")
            merged[k] = v
    return dict(rev=LH.full_rev(rev), archive=str(archive), per_stage=maps, module_files=merged,
                substitution=man["files"])


# --------------------------------------------------------------------------------------------------------- dry check
def dry_check():
    """AST identity + import isolation. Chooses the revision A0 runs: the pin if every H1 node is AST-identical
    modulo the path constants, else the last pre-de-identification tree (CF.PRE_DEID)."""
    pin_audit = import_audit(CF.PIN)
    ident = LH.ast_identity(pin_audit["module_files"], CF.PIN, CF.PRE_DEID)
    rev = CF.PIN if ident["identical"] else CF.PRE_DEID
    rev_audit = pin_audit if rev == CF.PIN else import_audit(rev)
    if rev != CF.PIN and rev_audit["module_files"] != pin_audit["module_files"]:
        ident["module_map_note"] = "module map differs between pin and pre-de-identification tree"
    files = sorted({n["file"] for n in ident["nodes"]})
    prod = LH.production_check(files)
    return dict(ast_identity=ident, chosen_rev=LH.full_rev(rev),
                chosen=("pin" if rev == CF.PIN else "pre-de-identification (DEID_COMMIT^)"),
                import_audit={"pin": pin_audit, "chosen": rev_audit}, production=prod,
                path_literals_at_pin=pin_literals())


def pin_literals():
    """The rule's stated obstacle: does the pin carry an UNEXPANDED '$HOME/...' path in the H1 scripts?"""
    out = {}
    for rel in LH.SUBST_FILES:
        src = LH.blob_text(CF.PIN, rel)
        rows = []
        for i, line in enumerate(src.splitlines(), 1):
            if "$HOME" in line:
                rows.append(dict(line=i, text=line.strip(), expanded=("expandvars" in line)))
        out[rel] = rows
    return out


# ---------------------------------------------------------------------------------------------------------- the gate
def verify_nwb(data_root):
    man = json.loads(CF.STIMULUS_MANIFEST.read_text())["allen"]
    rows = {}
    for sid in CF.SESSIONS:
        p = Path(data_root) / f"session_{sid}" / f"session_{sid}.nwb"
        want = man[f"session_{sid}"]["nwb_sha256"]
        got = sha256(p) if p.exists() else None
        rows[sid] = dict(path=str(p), sha256=got, pinned=want, ok=got == want)
    return rows


def compare(out_dir, banked_dir):
    import numpy as np
    import pandas as pd
    out_dir, banked_dir = Path(out_dir), Path(banked_dir)
    key = ["session_id", "unit_id", "condition"]
    got = pd.read_parquet(out_dir / CF.BANKED_ARS)
    ref = pd.read_parquet(banked_dir / CF.BANKED_ARS)
    m = ref[key + ["ks_gue_med"]].merge(got[key + ["ks_gue_med"]], on=key, how="outer", suffixes=("_banked", "_a0"),
                                        indicator=True)
    both = m[m["_merge"] == "both"]
    a, b = both["ks_gue_med_banked"].to_numpy(float), both["ks_gue_med_a0"].to_numpy(float)
    nan_eq = np.isnan(a) & np.isnan(b)
    diff = np.where(nan_eq, 0.0, np.abs(a - b))
    bad = ~(nan_eq | (diff <= CF.A0_TOL))
    unit = dict(n_banked=len(ref), n_a0=len(got), n_matched=len(both),
                missing_in_a0=int((m["_merge"] == "left_only").sum()), extra_in_a0=int((m["_merge"] == "right_only").sum()),
                n_mismatch=int(bad.sum()), max_abs_diff=float(np.nanmax(diff)) if diff.size else None,
                mismatch_by_session={int(k): int(v) for k, v in both[bad].groupby("session_id").size().items()},
                first_mismatches=both[bad].head(20).to_dict("records"))
    unit["pass"] = unit["missing_in_a0"] == 0 and unit["extra_in_a0"] == 0 and unit["n_mismatch"] == 0
    meta = pd.read_parquet(out_dir / CF.BANKED_META)
    row = meta[(meta["descriptor"] == CF.DESCRIPTOR) & (meta["ars_metric"] == "ks_gue_med")]
    rho = float(row["fixed_rho"].iloc[0]) if len(row) else None
    mres = dict(fixed_rho=rho, printed=None if rho is None else round(rho, CF.A0_RHO_DECIMALS),
                banked_printed=CF.A0_BANKED_RHO, n_sessions=int(row["n_sessions"].iloc[0]) if len(row) else 0)
    mres["pass"] = rho is not None and round(rho, CF.A0_RHO_DECIMALS) == CF.A0_BANKED_RHO
    diag = {}
    for name, cols in ((CF.BANKED_FUNC, ["mean_rate", "osi"]), (CF.BANKED_CROSSVAL, ["spearman_partial", "n_units"])):
        g, r = pd.read_parquet(out_dir / name), pd.read_parquet(banked_dir / name)
        k = ["session_id", "unit_id"] if name == CF.BANKED_FUNC else ["session_id", "descriptor", "ars_metric"]
        j = r[k + cols].merge(g[k + cols], on=k, how="outer", suffixes=("_b", "_a"), indicator=True)
        d = {c: float(np.nanmax(np.abs(j[c + "_b"].astype(float) - j[c + "_a"].astype(float)))) if len(j) else None
             for c in cols}
        diag[name] = dict(rows_banked=len(r), rows_a0=len(g), unmatched=int((j["_merge"] != "both").sum()), max_abs_diff=d)
    return dict(units=unit, meta=mres, diagnostics=diag, passed=bool(unit["pass"] and mres["pass"]))


def run_gate(out_dir, data_root=CF.ALLEN_CACHE, banked_dir=CF.BANKED_DIR):
    from gates import common as C
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = dict(arm="A0", environment=C.environment(), data_root=str(data_root), banked_dir=str(banked_dir))
    rec["dry_check"] = dc = dry_check()
    rev = dc["chosen_rev"]
    rec["nwb"] = nwb = verify_nwb(data_root)
    rec["inputs_sha256"] = {n: sha256(Path(banked_dir) / n) for n in
                            (CF.BANKED_ARS, CF.BANKED_FUNC, CF.BANKED_CROSSVAL, CF.BANKED_META)}
    rec["inputs_sha256"]["sessions_csv"] = sha256(Path(data_root) / CF.SESSIONS_CSV.name)
    if not all(v["ok"] for v in nwb.values()):
        return _fail(out_dir, rec, "NWB sha256 does not match inputs/stimulus/MANIFEST.json")
    archive, man = LH.ensure_archive(rev, data_root)
    res = archive / "data" / "phase24_results"
    shutil.rmtree(res, ignore_errors=True)
    res.mkdir(parents=True)
    rec["substitution"] = man
    for stage in ("per_session", "meta"):
        r = _sub(["--stage", "exec", "--archive", str(archive), "--script", SCRIPTS[stage]],
                 log=out_dir / f"legacy_{stage}.log")
        rec[f"stage_{stage}"] = dict(returncode=r.returncode, log=f"legacy_{stage}.log",
                                     module_files=(json.loads(r.stdout.strip().splitlines()[-1])
                                                   if r.returncode == 0 else None),
                                     session_errors=[ln for ln in r.stdout.splitlines() if ": error:" in ln
                                                     or "NWB not ready" in ln])
        if r.returncode:
            return _fail(out_dir, rec, f"legacy stage {stage} exited {r.returncode}")
    for n in OUTPUTS:
        if (res / n).exists():
            shutil.copy2(res / n, out_dir / n)
    missing = [n for n in OUTPUTS[:4] if not (out_dir / n).exists()]
    if missing:
        return _fail(out_dir, rec, f"legacy outputs missing: {missing}")
    rec["outputs_sha256"] = {n: sha256(out_dir / n) for n in OUTPUTS if (out_dir / n).exists()}
    rec["comparison"] = cmp = compare(out_dir, banked_dir)
    if not cmp["passed"]:
        return _fail(out_dir, rec, "A0 does not reproduce the banked numbers")
    rec["outcome"] = "PASS"
    (out_dir / "a0_gate.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
    return 0


def _fail(out_dir, rec, why):
    rec["outcome"] = "FAIL"
    rec["stop_reason"] = why
    rec["attribution"] = attribute(rec)
    (out_dir / "attribution.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
    return 3


def attribute(rec):
    """The first broken link, in pipeline order: inputs -> legacy execution -> per-unit statistic -> aggregation."""
    if "nwb" in rec and not all(v["ok"] for v in rec["nwb"].values()):
        return "inputs: NWB bytes differ from the pinned sha256"
    for s in ("per_session", "meta"):
        st = rec.get(f"stage_{s}")
        if st and st["returncode"]:
            return f"legacy execution: stage {s} failed (see {st['log']})"
        if st and st["session_errors"]:
            return f"legacy execution: sessions skipped or errored inside the legacy loop: {st['session_errors']}"
    c = rec.get("comparison")
    if c and not c["units"]["pass"]:
        return ("per-unit ks_gue_med: unit set differs" if c["units"]["missing_in_a0"] or c["units"]["extra_in_a0"]
                else f"per-unit ks_gue_med: {c['units']['n_mismatch']} units beyond 1e-12 "
                     f"(max {c['units']['max_abs_diff']:.3g}) at revision {rec['dry_check']['chosen_rev'][:12]}")
    if c and not c["meta"]["pass"]:
        return f"aggregation: meta-fixed rho {c['meta']['fixed_rho']} prints as {c['meta']['printed']}, banked +0.363"
    return rec.get("stop_reason")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-check", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--stage", choices=("import", "exec"))
    ap.add_argument("--archive")
    ap.add_argument("--script")
    ap.add_argument("--out")
    ap.add_argument("--data-root", default=str(CF.ALLEN_CACHE))
    ap.add_argument("--banked-dir", default=str(CF.BANKED_DIR))
    a = ap.parse_args()
    if a.stage:
        mp = stage_import(a.archive, a.script, execute=(a.stage == "exec"))
        sys.stdout.flush()
        print(json.dumps(mp, sort_keys=True))
        return 0
    if a.dry_check:
        r = dry_check()
        txt = json.dumps(r, indent=1, default=str) + "\n"
        if a.out:
            Path(a.out).write_text(txt)
        id_ = r["ast_identity"]
        print(json.dumps(dict(chosen=r["chosen"], chosen_rev=r["chosen_rev"], n_nodes=id_["n_nodes"],
                              identical_modulo_paths=id_["identical"], n_strict_identical=id_["n_strict_identical"],
                              n_identical_modulo_paths=id_["n_identical_modulo_paths"], differing=id_["differing"],
                              import_audit_modules=sorted(r["import_audit"]["chosen"]["module_files"]),
                              pin_home_literals=r["path_literals_at_pin"]), indent=1))
        return 0
    if a.run:
        if not a.out:
            ap.error("--run needs --out")
        from reread.h1 import run_h1 as R
        try:
            R.preflight()                       # the same refusals as the orchestrator: nothing runs before them
        except R.Refusal as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            return 2
        return run_gate(a.out, a.data_root, a.banked_dir)
    ap.error("one of --dry-check, --run")


if __name__ == "__main__":
    sys.exit(main())

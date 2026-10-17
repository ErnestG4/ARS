"""H6 tier-B F17 dispositions. Judgements are written per group below (by reading each blob with
git cat-file; see ctx.py, scanner_closure.py, compile_check.py). This script only assembles the
JSON lines, computes on_main and the enclosing function (ast.parse of the blob; nothing executed)."""
import ast, json, subprocess, sys

REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H6.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/sweep/tierB/H6.jsonl"

R63 = "63e42f91d985"   # $HOME rewrite + arspaths (83 files; names these paths)
R085 = "0857399a513a"  # phase24 f-string nwb_path silent skip
R7A = "7a6355fb1f46"   # 16 data roots incl. phase37/crcns_pillar2*.py
RA3 = "a3c7ff127a6e"   # names phase24/loader.py:49 as the earlier fix site
RA0 = "a0df41289f9c"   # hardcoded /home/combust paths (verify_*.py) -- construction
R497 = "497a61f84fd1"  # tree walkers descend .claude/worktrees -- names verify_all.py

def git(*a):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def enclosing(blob, path, lines):
    if not lines:
        return "<module>"
    if not path.endswith(".py"):
        return "<module>"
    tree = ast.parse(git("cat-file", "-p", blob))
    names = []
    for ln in lines:
        best = None
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.lineno <= ln <= n.end_lineno:
                if best is None or n.lineno > best.lineno:
                    best = n
        nm = best.name if best else "<module>"
        if nm not in names:
            names.append(nm)
    return "; ".join(names)

def fp(reason, mech, conf="high"):
    return dict(disposition="FP", reason=reason, shape_lines=[], record=None, record_ref=None,
                confidence=conf, detail={"severity": None, "mechanism": mech})

def shape(reason, lines, sev, mech, record, ref, conf="high"):
    return dict(disposition="SHAPE", reason=reason, shape_lines=lines, record=record, record_ref=ref,
                confidence=conf, detail={"severity": sev, "mechanism": mech})

EXP = "os.path.expandvars/expanduser is applied to the '$HOME' literal before use, so the path resolves."
D = {}
D[0] = fp("ALLEN_CACHE wraps the '$HOME' literal in os.path.expandvars(...).expanduser(); " + "the path resolves.", "unexpanded_home")
D[1] = shape("ALLEN_CACHE = Path('$HOME/...') is never expanded and is the default cache_dir of load_session / "
             "load_natural_movie_one_template; it reaches nwb_path.exists() (then raise), which callers such as "
             "phase31b/allen_full_12session_padic.py wrap in try/except-continue, so every session is skipped politely; "
             "a3c7ff1 names this line as an earlier fix site.", [49], "SILENT", "unexpanded_home", "REPORTED", RA3, "medium")
D[2] = shape("CV_PATH/FUNC_PATH/OUT_DIR are unexpanded Path('$HOME/...') literals read directly by pd.read_parquet "
             "and written by to_parquet: FileNotFoundError on any run (fixed in 63e42f).", [35, 36, 37], "LOUD",
             "unexpanded_home", "REPORTED", R63)
D[3] = fp("All three phase24 result paths are wrapped in expandvars(expanduser(...)); they resolve.", "unexpanded_home")
D[4] = shape("nwb_path = Path(f'$HOME/...') is never expanded and reaches `if not nwb_path.exists(): print('NWB not "
             "ready; skip')`, so the per-session H1 generator silently skips every session (the 0857399 site); "
             "CANDIDATE_PATH is read directly (LOUD).", [39, 45, 115], "SILENT", "unexpanded_home", "REPORTED", R085)
D[5] = fp("CANDIDATE_PATH and both nwb_path f-strings are wrapped in os.path.expandvars; they resolve.", "unexpanded_home")
D[6] = shape("Unexpanded '$HOME' paths: nwb_path reaches exists()->skip (every session skipped), RATE_MATCHED_PATH "
             "reaches `if .exists() else None` (rate matching silently off), OUT_DIR.mkdir creates a literal '$HOME' "
             "tree; feeds the per-session H2 population/surrogate/survival parquets (0857399).",
             [44, 45, 46, 162, 318], "SILENT", "unexpanded_home", "REPORTED", R085)
D[7] = fp("Every '$HOME' path in this blob is wrapped in expandvars (and expanduser); they resolve.", "unexpanded_home")
D[8] = shape("nwb_path = Path(f'$HOME/...') unexpanded reaches exists()->'NWB not ready; skip', so the sensitivity "
             "grid silently runs on no sessions (0857399 lists this file); CANDIDATE_PATH read_csv is LOUD.",
             [39, 105], "SILENT", "unexpanded_home", "REPORTED", R085)
D[9] = fp("CANDIDATE_PATH and nwb_path are wrapped in expandvars; they resolve.", "unexpanded_home")
D[10] = shape("CANDIDATE_CSV = Path('$HOME/...') is unexpanded and read directly by pd.read_csv: FileNotFoundError "
              "(fixed in 63e42f).", [43], "LOUD", "unexpanded_home", "REPORTED", R63)
D[11] = fp("CANDIDATE_CSV is wrapped in expandvars(expanduser(...)); it resolves.", "unexpanded_home")
D[12] = shape("OUT_DIR = Path('$HOME/...') unexpanded; open(OUT_DIR/'p7_content_vs_rate_check.json','w') fails "
              "with FileNotFoundError (no mkdir) (fixed in 63e42f).", [20], "LOUD", "unexpanded_home", "REPORTED", R63)
D[13] = fp("OUT_DIR is wrapped in expandvars(expanduser(...)); it resolves.", "unexpanded_home")
D[14] = fp("The '$HOME' path is in the module docstring (venv instruction), never used as a path.", "unexpanded_home")
D[15] = shape("ROOT = Path('$HOME/...') unexpanded: sys.path.insert(0, str(ROOT)) is inert so `from arithmetic_toolkit "
              "import` fails (script dir is phase33a/), and DATA/read_feather fails: LOUD (fixed in 63e42f).",
              [30], "LOUD", "unexpanded_home", "REPORTED", R63)
D[16] = shape("ROOT = expandvars('$HOME/fmexplorer/criticality_tool') is the absolute main checkout and line 34 puts it "
              "on sys.path[0], so arithmetic_toolkit (joint_q_profile, padic_amplitude_v4) comes from whatever the main "
              "checkout has checked out; NOTE this blob does not compile (63e42f prepended `import os` before "
              "`from __future__`), so the shape is latent here.", [31, 34], "LIVE_TREE", "sys_path_live", "MISSED", R63, "medium")
D[17] = shape("ROOT = Path('$HOME/...') unexpanded; DATA/'{pulsar}.feather' is read directly by pd.read_feather: "
              "FileNotFoundError (fixed in 63e42f).", [34], "LOUD", "unexpanded_home", "REPORTED", R63)
D[18] = fp("ROOT is wrapped in expandvars(expanduser(...)) and used only for data paths (no sys.path). Separately, "
           "this blob fails to compile: `import os` precedes `from __future__` (introduced by 63e42f).", "unexpanded_home")
D[19] = shape("ROOT = Path('$HOME/...') unexpanded; DATA/fn reaches `if not path.exists(): print('[skip]'); continue`, "
              "so every mass-spectrum CSV is skipped politely and the stats parquet is empty (fixed in 63e42f).",
              [39], "SILENT", "unexpanded_home", "REPORTED", R63)
D[20] = fp("ROOT is wrapped in expandvars(expanduser(...)); data paths only. Separately, this blob fails to compile "
           "(`import os` before `from __future__`, from 63e42f).", "unexpanded_home")
D[21] = shape("OUT_DIR = Path('$HOME/...') unexpanded; OUT_DIR.mkdir(parents=True) silently creates a literal "
              "'./$HOME/...' tree under cwd and rw_variance_direct.json is written there, so the canonical result file "
              "is not updated and no error is raised (fixed in 63e42f).", [61], "SILENT", "unexpanded_home",
              "REPORTED", R63, "medium")
D[22] = fp("OUT_DIR is wrapped in expandvars(expanduser(...)); it resolves.", "unexpanded_home")
D[23] = shape("PHASE34E_DATA = Path('$HOME/...') unexpanded is the default data_dir; data_dir.iterdir() raises "
              "FileNotFoundError (fixed in 63e42f).", [39], "LOUD", "unexpanded_home", "REPORTED", R63)
D[24] = fp("PHASE34E_DATA is wrapped in expandvars(expanduser(...)); it resolves.", "unexpanded_home")
D[25] = fp("ROOT = os.path.expandvars('$HOME/...'): expanded; used for data reads/writes only, not sys.path.", "unexpanded_home")
D[26] = shape("ROOT = '$HOME/...' unexpanded string; open(f'{ROOT}/cross_substrate/coordinates/...jsonl') and "
              "pd.read_parquet fail with FileNotFoundError (7a6355 lists this file).", [17], "LOUD", "unexpanded_home",
              "REPORTED", R7A)
D[27] = fp("ROOT = os.path.expandvars('$HOME/...'): expanded; data reads only.", "unexpanded_home")
D[28] = shape("ROOT = '$HOME/...' unexpanded; load_jsonl's open() fails with FileNotFoundError (7a6355 lists this file).",
              [17], "LOUD", "unexpanded_home", "REPORTED", R7A)
SH = "Shell: every $HOME is unquoted or in double quotes, so bash expands it."
D[29] = fp(SH + " (--glob \"$HOME/...\" is expanded by the shell before ibl_port sees it.)", "unexpanded_home")
D[30] = fp(SH, "unexpanded_home")
D[31] = fp(SH, "unexpanded_home")
D[32] = fp("The '$HOME' path is in the module docstring (Run: line), never used.", "unexpanded_home")
D[33] = fp("SESS = os.path.expandvars('$HOME/...'): expanded before os.listdir.", "unexpanded_home")
D[34] = fp("The '$HOME' path is in the module docstring (Run: line), never used.", "unexpanded_home")

# rf_lenses: riemann_explorer is an unversioned sibling directory (no .git), put at sys.path[0]
RE_LATENT = ("puts the unversioned sibling directory riemann_explorer at sys.path[0] (ahead of the repo); no module "
             "this file imports resolves there at the pin (static closure: only scanner does), so the live-tree "
             "dependency is latent -- any same-named module dropped there would shadow the repo's")
for i, lit in [(35, True), (36, False), (37, True), (38, False), (41, True), (42, False), (43, False), (44, True),
               (45, False), (46, True), (47, True), (48, False)]:
    how = "a hard-coded '/home/combust/fmexplorer/riemann_explorer'" if lit else "expandvars('$HOME/fmexplorer/riemann_explorer')"
    D[i] = shape(f"sys.path.insert(0, {how}) {RE_LATENT}.", None, "LIVE_TREE", "sys_path_live", "MISSED",
                 None if lit else R63, "medium")
for i, lit in [(39, False), (40, True)]:
    how = "a hard-coded '/home/combust/fmexplorer/riemann_explorer'" if lit else "expandvars('$HOME/fmexplorer/riemann_explorer')"
    D[i] = shape(f"sys.path.insert(0, {how}) puts the unversioned riemann_explorer directory at sys.path[0]; the lazy "
                 "`import field_generator` (line 58) pulls signal_gen -> `import scanner`, which resolves only there, so "
                 "the Wiener-Khinchin thread's signal code is whatever that live directory holds.", None, "LIVE_TREE",
                 "sys_path_live", "MISSED", None if lit else R63, "high")

# rigidgate: ROOT = main checkout absolute
for i, what in [(49, "sys.path.insert(0, ROOT) -> `from boundary_rate import classify, CONVENTION, ALPHA`"),
                (50, "{ROOT}/rigidgate and {ROOT}/lcap at sys.path[0] -> gate_probe, policy.goe_positions"),
                (51, "ROOT, ROOT/cross_substrate, ROOT/rigidgate at sys.path[0] -> longrange_discriminator, "
                     "instrument_confound, universality, surrogates"),
                (52, "{ROOT}/rigidgate at sys.path[0] -> gate_probe, proposed_rule.rigid_cell (feeds kag_measured.json)"),
                (56, "{ROOT}/rigidgate at sys.path[0] -> gate_probe, proposed_rule (feeds gate_measured.json)")]:
    D[i] = shape(f"ROOT is the hard-coded main checkout '/home/combust/fmexplorer/criticality_tool'; {what}, so the "
                 "gate code is whatever the main checkout has checked out, not this blob (and it reads/writes the "
                 "main checkout's JSON from any worktree).", None, "LIVE_TREE", "sys_path_live", "MISSED", RA0, "high")
for i in (53, 54, 55):
    D[i] = shape("ROOT hard-codes the main checkout; P = {ROOT}/rigidgate/prereg_sealed.json is opened directly and "
                 "rewritten: fails on another machine, and from a worktree it patches the main checkout's seal.",
                 None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[57] = shape("ROOT hard-codes the main checkout; code_freeze_blob_shas hashes {ROOT}/rigidgate/<code files>, so the "
              "seal pins whatever code the main checkout holds at run time, not the code in the running tree "
              "(also reads kag_measured.json there).", None, "LIVE_TREE", "abs_path", "MISSED", RA0, "medium")

# run_*.py / signal_gen.py riemann_explorer on sys.path
SCAN = {62: "direct `import scanner`", 65: "signal_gen and `import scanner`", 74: "signal_gen -> scanner",
        77: "signal_gen -> scanner", 89: "signal_gen and `import scanner`", 91: "signal_gen -> scanner",
        100: "`import scanner` (scanner.make_zeta_signal)", 103: "`import scanner`"}
for i in (58, 60, 62, 65, 67, 68, 71, 73, 74, 77, 78, 81, 83, 84, 86, 89, 91, 92, 94, 96, 98, 100, 103):
    if i in SCAN:
        D[i] = shape("sys.path.insert(0, expandvars('$HOME/fmexplorer/riemann_explorer')) puts the unversioned "
                     f"riemann_explorer directory at sys.path[0]; {SCAN[i]} resolves only there (no scanner.py in the "
                     "repo), so the signal/zeta code feeding this driver is whatever that live directory holds.",
                     None, "LIVE_TREE", "sys_path_live", "MISSED", R63, "high")
    else:
        D[i] = shape("sys.path.insert(0, expandvars('$HOME/fmexplorer/riemann_explorer')) " + RE_LATENT + ".",
                     None, "LIVE_TREE", "sys_path_live", "MISSED", R63, "medium")
SCAN_OLD = {63: "`import scanner` / signal_gen", 64: "signal_gen and `import scanner`", 75: "signal_gen -> scanner",
            76: "signal_gen -> scanner", 88: "signal_gen and `import scanner`", 90: "signal_gen -> scanner",
            101: "`import scanner`", 104: "`import scanner`"}
for i in (59, 61, 63, 64, 66, 69, 70, 72, 75, 76, 79, 80, 82, 85, 87, 88, 90, 93, 95, 97, 99, 101, 104):
    if i in SCAN_OLD:
        D[i] = shape("sys.path.insert(0, '$HOME/fmexplorer/riemann_explorer') is never expanded (a dead relative "
                     f"entry), and {SCAN_OLD[i]} needs riemann_explorer: ImportError unless PYTHONPATH supplies it "
                     "(fixed to expandvars in 63e42f).", None, "LOUD", "unexpanded_home", "REPORTED", R63, "medium")
    else:
        D[i] = fp("sys.path.insert(0, '$HOME/fmexplorer/riemann_explorer') is never expanded, so the entry is dead; no "
                  "module this file imports needs riemann_explorer (only scanner does), so the line has no effect.",
                  "unexpanded_home", "medium")

D[102] = shape("sealgen.sh runs the sealed generator with a hard-coded '/home/combust/fmexplorer/bin/python3': on "
               "another machine it fails (RC 127, printed as CHECKRUN FAIL).", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[105] = shape("DATADIR = '/home/combust/tmp/claude/pari_data/data' is set as PARI's datadir; on another machine "
               "data-dependent PARI calls error out.", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[106] = shape("sys.path.insert(0, '/home/combust/fmexplorer/criticality_tool/.claude/worktrees/ph6-xp/specarith/ph1') "
               "puts a nested worktree of another branch on sys.path[0]; `import rfwire` is then that worktree's "
               "checked-out rfwire, not this blob's sibling.", None, "LIVE_TREE", "sys_path_live", "MISSED", None, "high")
D[107] = shape("MAIN_DATA hard-codes the main checkout's data dir as the zeros6 default (PH2_ZEROS6 overrides); the "
               "file is sha256-checked against the seal, so a missing or wrong file fails loudly.", None, "LOUD",
               "abs_path", "MISSED", RA0, "medium")
for i in (108, 109, 110, 111, 112):
    D[i] = shape("PY=/home/combust/fmexplorer/bin/python3 hard-codes the interpreter; on another machine every launch "
                 "fails (exit status logged).", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
for i, z in ((113, "ZEROS1"), (114, "ZEROS1"), (116, "ZEROS6")):
    D[i] = shape(f"{z} hard-codes the main checkout's Odlyzko zeros file; it is sha256-checked then np.loadtxt'd, so "
                 "elsewhere it fails loudly (FileNotFoundError or sha refusal).", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[115] = shape("The read loop calls a hard-coded /home/combust/fmexplorer/bin/python3; elsewhere each candidate "
               "exits 127 (logged in exits.txt).", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[117] = shape("SV hard-codes the main checkout's survey dir; data files are size-checked there and curl -o writes "
               "into it (check=True), so elsewhere it fails loudly; from a worktree it writes the main checkout's "
               "MANIFEST.json.", None, "LOUD", "abs_path", "MISSED", RA0, "medium")
for i, what in [(118, "survey_io, tiling, estimators"), (119, "survey_io, tiling, estimators, mask_kag (feeds d2_gates_measured.json)"),
                (120, "survey_io, tiling, estimators, verdict_lattice (feeds d3_measured.json)"),
                (121, "survey_io, tiling, mask_kag (feeds mask_kag_measured.json)")]:
    D[i] = shape("SV = '/home/combust/fmexplorer/criticality_tool/survey' is put on sys.path[0]; " + what +
                 " are imported from the main checkout's survey/, so the measured code is whatever is checked out "
                 "there, not this blob's siblings.", None, "LIVE_TREE", "sys_path_live", "MISSED", RA0, "high")
D[122] = shape("SV hard-codes the main checkout; the seal's frozen-code shas are `git hash-object {SV}/<f>` for f in "
               "FROZEN if it exists there, so the seal pins the main checkout's code at run time (and silently drops "
               "absent files).", None, "LIVE_TREE", "abs_path", "MISSED", RA0, "medium")
D[123] = shape("SV hard-codes the main checkout's survey dir; fits.open(f'{SV}/{filename}') fails directly elsewhere.",
               None, "LOUD", "abs_path", "MISSED", RA0, "medium")
D[124] = shape("files() does ROOT.rglob('*') with SKIP = {.git, __pycache__, .venv, node_modules} and no .claude prune, "
               "so the publish-safety LEAK/DEAD report (and --strict exit) includes every nested worktree's files.",
               None, "SILENT", "tree_walk", "MISSED", R497, "medium")
D[125] = fp("PYTHONPATH and interpreter paths are in the module docstring (Run: line), not executed.", "abs_path")
D[126] = fp("PYTHONPATH and interpreter paths are in the module docstring (Run: line), not executed.", "unexpanded_home")
D[127] = shape("Line 30 puts the hard-coded sibling checkout '/home/combust/fmexplorer/brocot' at sys.path[0]; "
               "`from phase3.partial_prediction import predict_partials` (site_brocot partials) resolves only there, "
               "so the tier-2 brocot rows run that live checkout's code. Docstring lines 13-14 are FP.",
               [30], "LIVE_TREE", "sys_path_live", "MISSED", None, "high")
D[128] = shape("Line 30 puts expandvars('$HOME/fmexplorer/brocot') (a live git checkout) at sys.path[0]; "
               "phase3.partial_prediction.predict_partials resolves only there, so the tier-2 brocot rows run that "
               "checkout's code at run time. Docstring lines 13-14 are FP.", [30], "LIVE_TREE", "sys_path_live",
               "MISSED", R63, "high")
D[129] = fp("Lines 19-20 are the docstring Run: line and 345-346 write that same Run: line as prose into the results "
            "markdown; nothing is executed or put on sys.path.", "abs_path")
D[130] = fp("Docstring Run: line and its prose copy written to the results markdown; not executed.", "unexpanded_home")
D[131] = shape("discover() os.walk(HERE) prunes .git/__pycache__/node_modules/archive_v1grid but not .claude, so "
               "verify_all's board discovers and runs every nested worktree's verify_*.py (497a61f fixed this on a "
               "branch; the pinned main blob is unfixed).", [51], "SILENT", "tree_walk", "REPORTED", R497, "high")
D[132] = fp("os.walk prunes .claude (nested worktrees) along with .git etc.", "tree_walk")
D[133] = fp("os.walk prunes .claude (nested worktrees) along with .git etc.", "tree_walk")
D[134] = shape("os.walk(HERE) prunes .git/__pycache__/build/external/signals_cache but not .claude, so the "
               "central-tendency SURVEY count includes nested worktree copies; it is reported, not enforced, so "
               "PASS/FAIL is unaffected.", [76], "SILENT", "tree_walk", "MISSED", R497, "medium")
D[135] = fp("os.walk prunes .claude (nested worktrees).", "tree_walk")
D[136] = fp("Both os.walk calls prune SKIP, which includes .claude.", "tree_walk")
D[137] = fp("Both os.walk calls prune SKIP, which includes .claude.", "tree_walk")
D[138] = shape("SKIP lacks .claude, so both os.walk(HERE) passes descend nested worktrees: guard consumer/dependency "
               "sets count worktree copies, which can move the guard-usage verdict without an error.", [37, 140],
               "SILENT", "tree_walk", "MISSED", R497, "high")
D[139] = fp("The pgrep -f text is in a comment describing the replaced version; the script waits on a PID.", "pgrep")

groups = [json.loads(l) for l in open(INP)]
assert len(groups) == 140 and set(D) == set(range(140)), sorted(set(range(140)) - set(D))
out = []
for i, g in enumerate(groups):
    d = D[i]
    if d["disposition"] == "SHAPE" and d["shape_lines"] is None:
        d["shape_lines"] = [h["line"] for h in g["hits"]]
    h = git("rev-parse", f"{PIN}:{g['path']}")
    row = {"family": g["family"], "path": g["path"], "blob": g["blob"],
           "disposition": d["disposition"], "reason": d["reason"], "shape_lines": d["shape_lines"],
           "enclosing": enclosing(g["blob"], g["path"], d["shape_lines"]),
           "record": d["record"] if d["disposition"] == "SHAPE" else None,
           "record_ref": d["record_ref"] if d["disposition"] == "SHAPE" else None,
           "known_unfixed": False,
           "on_main": bool(h) and h.strip().startswith(g["blob"]),
           "confidence": d["confidence"], "detail": d["detail"]}
    out.append(row)
with open(OUT, "w") as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("wrote", len(out))

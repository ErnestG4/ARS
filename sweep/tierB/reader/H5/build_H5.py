"""H5 tier-B reader: write sweep/tierB/H5.jsonl from per-group judgements made by reading each blob.

Judgements are keyed by input index and checked against (path, blob) so a misaligned table fails loudly.
on_main is computed with `git rev-parse fe9176617e13:<path>`; enclosing functions come from ast.parse of
the blob text (parsed, never executed). Read-only on the legacy repo.
"""
import ast, json, subprocess, sys

REPO = "/home/combust/fmexplorer/criticality_tool"
PIN = "fe9176617e13"
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H5.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/sweep/tierB/H5.jsonl"

R_497 = "497a61f84fd1153ee31f15677d9b7f6b02c67486"   # tree walkers / hardcoded main-checkout root
R_A0D = "a0df41289f9c18144965262f320491231e6fd605"   # hardcoded /home/combust absolute paths (portability)
R_63E = "63e42f91d9854e2d0f0954c8a1e426a353b01fe0"   # literal $HOME, arspaths fix (fix_gue_generator, h2_surrogates)
R_7A6 = "7a6355fb1f46e6f14d2671f192241e1f4a24727d"   # 16 more literal $HOME data roots
R_4A3 = "4a3c15993b840c4cea6aa7be050f6c826ccdfb07"   # buzsaki_port / ibl_port literal $HOME
R_A3C = "a3c7ff127a6e713c471563a578f4a90de9cb6af9"   # hc3_port / ret1_port literal $HOME
R_E3D = "e3dae3e24b37d60a8a2a0cee4e42d0d0905877d4"   # phase22a/loader.py PVC11_ROOT retraction
R_2D4 = "2d47a14fab1127a6a0e882cf770f4881ea175918"   # unpinned cross-repo (brocot graph) input

def blob(b):
    return subprocess.run(["git", "-C", REPO, "cat-file", "-p", b], capture_output=True, text=True,
                          check=True).stdout

def on_main(path, b):
    r = subprocess.run(["git", "-C", REPO, "rev-parse", f"{PIN}:{path}"], capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip().startswith(b)

def enclosing(path, src, lines):
    if not lines or not path.endswith(".py"):
        return "<module>"
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "<module>"
    fns = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    out = []
    for ln in lines:
        best = None
        for f in fns:
            if f.lineno <= ln <= f.end_lineno and (best is None or f.lineno > best.lineno):
                best = f
        name = best.name if best else "<module>"
        if name not in out:
            out.append(name)
    return "; ".join(out)

# ---------------------------------------------------------------- reason templates
def brocot(fn, extra=""):
    return ("The absolute path of the live brocot sibling checkout ($HOME expanded) is put at sys.path[0] and "
            f"{fn} (phase3/ exists only in brocot, not in this repo) is imported from it, so this generator's "
            "output is computed by whatever brocot code is checked out at run time, not a pinned blob" + extra + ".")

def root_sys(what):
    return ("ROOT is the hard-coded main checkout /home/combust/fmexplorer/criticality_tool and "
            f"{what} is put on sys.path from it, so imports resolve to the main checkout's working tree rather than "
            "this blob's tree (a worktree or branch run silently uses main's code).")

def root_code(what):
    return ("ROOT is the hard-coded main checkout and " + what + " is read from it as code, so the result describes "
            "the main checkout's working tree at run time, not this blob's tree.")

def root_harvest(out):
    return ("Recursive glob for every *.json/*.jsonl under the hard-coded main checkout root harvests whatever is in "
            f"that working tree (untracked and gitignored files included) into {out}; from a worktree it reads main's "
            "files and on another machine it returns an empty census without error.")

def root_loud(what):
    return ("ROOT is a hard-coded absolute path to the main checkout used for direct open() of " + what +
            "; nothing goes on sys.path, so it fails with an error on a clean clone elsewhere (LOUD).")

def venv_loud(what):
    return ("Hard-coded absolute venv interpreter path /home/combust/fmexplorer/bin/python3 " + what +
            "; on another machine the exec fails with an error (LOUD); no result can change silently.")

FP_EXPAND = "The '$HOME' literal is wrapped in os.path.expandvars before any use, so the path is expanded (FP)."
FP_DOC = "The hit is inside a docstring/usage text, not on any code path."

S, F = "SHAPE", "FP"
# idx: (path, blob, disp, sev, mech, lines, record, ref, conf, reason)
D = {}
def d(i, path, b, disp, sev, mech, lines, record, ref, conf, reason):
    D[i] = (path, b, disp, sev, mech, lines, record, ref, conf, reason)

# --- brocot generators: live sibling checkout on sys.path (LIVE_TREE)
d(0, "cross_substrate/brocot_parent_theorem.py", "7e4eaf86eb75", S, "LIVE_TREE", "sys_path_live", [136], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(1, "cross_substrate/brocot_path_truncation.py", "981e94833e04", S, "LIVE_TREE", "sys_path_live", [97], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(2, "cross_substrate/brocot_perAlpha.py", "2175f6cc62c0", S, "LIVE_TREE", "sys_path_live", [36, 37, 38], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials", " (ROOT is inserted after it and so precedes it, but phase3 resolves only to brocot)"))
d(3, "cross_substrate/brocot_perAlpha_confounds.py", "628e9f3e664e", S, "LIVE_TREE", "sys_path_live", [28, 29, 30], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials"))
d(4, "cross_substrate/brocot_ranking_overlap_amendment.py", "24edfc78c5c3", S, "LIVE_TREE", "sys_path_live", [54, 56], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound", "; the landscape graph is also read from the live brocot tree (line 59)"))
d(5, "cross_substrate/brocot_ratio_sensitivity.py", "b5af1c817b18", S, "LIVE_TREE", "sys_path_live", [72], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials"))
d(6, "cross_substrate/brocot_resynthesis_fidelity.py", "94be3aef7153", S, "LIVE_TREE", "sys_path_live", [158], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(7, "cross_substrate/brocot_slope_by_class.py", "402f71a394ef", S, "LIVE_TREE", "sys_path_live", [56], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials"))
d(8, "cross_substrate/brocot_stageb_protocol.py", "57c509bb3ac9", S, "LIVE_TREE", "sys_path_live", [150], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(9, "cross_substrate/brocot_suggest_census.py", "abdcc8cd97a8", S, "LIVE_TREE", "sys_path_live", [67], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(10, "cross_substrate/brocot_suggest_score_census.py", "0bdef421e0b9", S, "LIVE_TREE", "sys_path_live", [118, 120], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound", "; the landscape graph is also read from the live brocot tree (lines 128, 215)"))
d(11, "cross_substrate/brocot_theorem_scope.py", "bce51f17b6d1", S, "LIVE_TREE", "sys_path_live", [77], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(12, "cross_substrate/brocot_tie_lemma.py", "d8246fa6eac7", S, "LIVE_TREE", "sys_path_live", [78], "MISSED", None, "low",
  "The live brocot checkout is put at sys.path[0], ahead of ROOT, but no import in this file resolves there today (redpath/existence come from ROOT; brocot has no top-level copies), so the shape is present but appears dead: unsure whether it can move this result, only if brocot gains a same-named module.")
d(13, "cross_substrate/brocot_truncated_butterfly.py", "8b5bc500ee55", S, "LIVE_TREE", "sys_path_live", [161, 163], "MISSED", R_2D4, "medium", brocot("phase3.partial_prediction.order_bound and phase3.brocot_lattice.prominence/simplicity", "; 2d47a14 pinned the graph input by hash but not the imported code"))
d(14, "cross_substrate/brocot_two_layer_field.py", "2a69381706d8", S, "LIVE_TREE", "sys_path_live", [47], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(15, "cross_substrate/brocot_useful_depth.py", "858152cc29d4", S, "LIVE_TREE", "sys_path_live", [73], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials/order_bound"))
d(16, "cross_substrate/brocot_waveform_parity.py", "ff30f2a1da94", S, "LIVE_TREE", "sys_path_live", [59], "MISSED", None, "medium", brocot("phase3.partial_prediction.order_bound"))
d(17, "cross_substrate/brocot_waypoint_scorer.py", "e08cfe65614e", S, "LIVE_TREE", "sys_path_live", [69], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials/order_bound"))
d(18, "cross_substrate/brocot_within_between.py", "e45fd6bf20d2", S, "LIVE_TREE", "sys_path_live", [73], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials"))
d(19, "cross_substrate/brocot_within_class.py", "62556d3e63d3", S, "LIVE_TREE", "sys_path_live", [40, 41, 42], "MISSED", None, "medium", brocot("phase3.partial_prediction.predict_partials"))
d(20, "cross_substrate/brody_cut_diagnostic.py", "6b960eb86f56", S, "LIVE_TREE", "sys_path_live", [16, 17], "REPORTED", R_497, "high",
  "Hard-coded main checkout and its cross_substrate/ are inserted on sys.path, so cross_substrate.axes (brody_pdf, canonical_spacings) and ibl_port._decode come from main's working tree, not this blob's; the line-40 glob is expandvars'd (FP part).")

# --- buzsaki/crcns/hc3/ibl/ret1 data roots: unexpanded (old blobs) vs expanded
UNEXP_GLOB = "The data root is a literal '$HOME/...' string never expanded, and it reaches glob.glob (line {u}), which returns [] without error, so {what}."
d(21, "cross_substrate/buzsaki_placefields.py", "594318e04dbf", S, "SILENT", "unexpanded_home", [39, 103], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=103, what="the run sees zero Buzsaki sessions and writes an empty result"))
d(22, "cross_substrate/buzsaki_placefields.py", "9c780251e372", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(23, "cross_substrate/buzsaki_port.py", "ada57346d0b2", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(24, "cross_substrate/buzsaki_port.py", "d9bd9f897d2b", S, "SILENT", "unexpanded_home", [44, 164], "REPORTED", R_4A3, "high", UNEXP_GLOB.format(u=164, what="the port runs on zero NWB files"))
d(25, "cross_substrate/buzsaki_selectivity.py", "9a5593cc0197", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(26, "cross_substrate/buzsaki_selectivity.py", "ecf8cad2b2e6", S, "SILENT", "unexpanded_home", [33, 145], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=145, what="the selectivity run sees zero sessions"))
d(27, "cross_substrate/buzsaki_swr.py", "65ef6d6f65c0", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(28, "cross_substrate/buzsaki_swr.py", "a0ff82234c8d", S, "SILENT", "unexpanded_home", [41, 159], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=159, what="the SWR run sees zero sessions"))
d(29, "cross_substrate/buzsaki_thetagamma.py", "d723b94591e6", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(30, "cross_substrate/buzsaki_thetagamma.py", "e287b4b55835", S, "SILENT", "unexpanded_home", [43, 166], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=166, what="the theta-gamma run sees zero sessions"))
d(31, "cross_substrate/crcns_fetch.py", "5b9ed4d3f659", S, "SILENT", "unexpanded_home", [13, 14, 31, 32], "REPORTED", R_7A6, "medium",
  "RAW/SESS are literal '$HOME/...' strings; os.makedirs creates a literal ./$HOME/fmexplorer/... tree under the cwd and the hc-3 tarballs are downloaded and extracted there, so the fetch 'succeeds' into a directory the expanded loaders never read (no error).")
d(32, "cross_substrate/crcns_fetch.py", "8118b8a801d6", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(33, "cross_substrate/graph_staleness_census.py", "611e69d696b3", S, "LIVE_TREE", "sys_path_live", [50, 93], "MISSED", R_2D4, "medium",
  "PYTHONPATH={ROOT}:{BROCOT} with BROCOT the expanded live sibling checkout: every generator re-run by the census imports phase3.* from whatever brocot code is checked out, so the drift/verdict-flip table mixes graph staleness with code changes; 2d47a14 pinned the graph, not the code.")
d(34, "cross_substrate/hc3_port.py", "00faf2c176e5", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(35, "cross_substrate/hc3_port.py", "423fae7d81df", S, "SILENT", "unexpanded_home", [49, 276], "REPORTED", R_A3C, "high",
  "SESS_ROOT is a literal '$HOME/...' string; find_sessions' glob (line 276) returns [] so run() opens and truncates the three hc3 coordinate JSONLs and writes 0 records without error (the META/SESS_META read_csv would be LOUD but is only reached per session).")
d(36, "cross_substrate/ibl_port.py", "4c0a76332659", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(37, "cross_substrate/ibl_port.py", "6e19c7322bde", S, "SILENT", "unexpanded_home", [43, 149], "REPORTED", R_4A3, "high", UNEXP_GLOB.format(u=149, what="the IBL port runs on zero NWB files"))
d(38, "cross_substrate/recompute_coordinates_allen_np.py", "45e6401b3fd4", F, None, "unexpanded_home", [], None, None, "high", FP_DOC)
d(39, "cross_substrate/recompute_coordinates_kuramoto.py", "523366beac09", F, None, "unexpanded_home", [], None, None, "high", FP_DOC)
d(40, "cross_substrate/recompute_coordinates_pvc11.py", "1dd500b17920", F, None, "unexpanded_home", [], None, None, "high", FP_DOC)
d(41, "cross_substrate/ret1_port.py", "46cf6acc1d6f", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(42, "cross_substrate/ret1_port.py", "badfca5b4a04", S, "SILENT", "unexpanded_home", [41, 97], "REPORTED", R_A3C, "high", UNEXP_GLOB.format(u=97, what="the ret-1 port processes zero recordings"))
d(43, "cross_substrate/ret1_rf.py", "59a71bc7b62f", S, "SILENT", "unexpanded_home", [30, 108], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=108, what="run() writes an empty ret1-rf.jsonl (validate() at line 95 would instead fail LOUD on loadmat)"))
d(44, "cross_substrate/ret1_rf.py", "aa0b6fa025ae", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)
d(45, "cross_substrate/ret1_surrogate.py", "c8287c92d42b", S, "SILENT", "unexpanded_home", [40, 56], "REPORTED", R_7A6, "high", UNEXP_GLOB.format(u=56, what="the surrogate loop runs over zero recordings"))
d(46, "cross_substrate/ret1_surrogate.py", "d6a19d3c4beb", F, None, "unexpanded_home", [], None, None, "high", FP_EXPAND)

# --- tier C shell runners
d(47, "cross_substrate/tierC_chain2.sh", "5e1054326485", S, "LIVE_TREE", "sys_path_live", [10, 17, 22, 38, 48], "REPORTED", R_497, "medium",
  "cd to the hard-coded main checkout then `$PY -m cross_substrate.<producer>` puts main's tree on sys.path, so the re-banked coordinate JSONLs are produced by main's working-tree code, not this blob's; the pgrep -f wait (line 22) can also self-match a wrapper's argv or miss a `-m` launch (SILENT); BASE=$HOME is shell-expanded (FP part).")
d(48, "cross_substrate/tierC_runner.sh", "48526bc0dacc", S, "LIVE_TREE", "sys_path_live", [13, 19, 47], "REPORTED", R_497, "medium",
  "cd to the hard-coded main checkout then `$PY -m cross_substrate.<producer>` runs main's working-tree code for every re-banked coordinate file, not this blob's tree; BASE=$HOME is shell-expanded (FP part) and PY is an absolute venv path (LOUD).")
d(49, "cross_substrate/validate_fitters.py", "953c1af94ba7", F, None, "unexpanded_home", [], None, None, "high", FP_DOC)
d(50, "cross_substrate/validate_fitters.py", "a31ff9f4d06a", F, None, "unexpanded_home", [], None, None, "high", FP_DOC)
d(51, "cross_substrate/verify_brody_repair.py", "0a054ae648dc", F, None, "unexpanded_home", [], None, None, "high",
  "Line 69 is argparse help text and line 76 wraps the glob in os.path.expandvars, so the path expands; the newest-by-mtime baseline choice is a different defect (b0f92ea, unpinned glob), not this F17 shape.")
d(52, "cross_substrate/verify_coherence_ranking_census.py", "5b9ba21c4247", F, None, "unexpanded_home", [], None, None, "high",
  "BROCOT is expandvars'd and only used to hash the graph file for a pin check; no code is imported from it (the skip-when-absent note is a fail-open question for F16, not an unexpanded path).")
d(53, "cross_substrate/verify_criterion_scope.py", "3a80540de8b3", F, None, "unexpanded_home", [], None, None, "high",
  "Line 98 is the continuation of an os.path.expandvars(...) argument used for an advisory graph-hash print; expanded, no code read.")
d(54, "cross_substrate/verify_graph_staleness.py", "27a753ab1bd0", F, None, "unexpanded_home", [], None, None, "medium",
  "BROCOT is expandvars'd and used only to hash the graph data file; no code is imported from it. The absent-graph branch prints PASS and exits 0, a fail-open for F16, not this F17 shape.")

# --- derivflow/verify_declared_params tree walkers
d(55, "derivflow/verify_declared_params.py", "0a5373da3829", F, None, "tree_walk", [], None, None, "high", "os.walk over the repo-relative ROOT prunes .git, __pycache__, archive_v1grid and .claude (nested worktrees) in place, so it cannot descend worktrees.")
d(56, "derivflow/verify_declared_params.py", "4189390e45e2", F, None, "tree_walk", [], None, None, "high", "os.walk over the repo-relative ROOT prunes .claude (nested worktrees) in place along with .git/__pycache__/archive_v1grid.")
d(57, "derivflow/verify_declared_params.py", "d02ae6477c1d", S, "SILENT", "tree_walk", [78, 79], "REPORTED", R_497, "high",
  "os.walk prunes .git/__pycache__/archive_v1grid but not .claude, so the undeclared-parameter census descends nested worktrees and counts their copies as phantom rows against BASELINE (the 17-phantom-row defect 497a61f fixed in later blobs).")

# --- fix_gue_generator
d(58, "fix_gue_generator.py", "22670983f21d", S, "LIVE_TREE", "sys_path_live", [29], "MISSED", R_63E, "medium",
  "The expanded absolute path of ~/fmexplorer/riemann_explorer (an unversioned sibling directory) is put at sys.path[0], ahead of THIS_DIR, and `scanner` (absent from this repo) is imported from it, so the GUE-generator fix runs whatever scanner code is on disk; 63e42f fixed only the expansion.")
d(59, "fix_gue_generator.py", "a86d76c9ed19", S, "LOUD", "unexpanded_home", [29], "REPORTED", R_63E, "medium",
  "sys.path.insert of the literal '$HOME/fmexplorer/riemann_explorer' adds a nonexistent entry; `import scanner` (only in riemann_explorer) then raises ImportError unless an unrelated scanner module is elsewhere on the path, so it fails loudly.")

# --- fullseq
d(60, "fullseq/regime_law.py", "d173e300de3d", S, "LIVE_TREE", "sys_path_live", [31, 32], "REPORTED", R_497, "high", root_sys("ROOT/fullseq"))
d(61, "fullseq/run_fullseq.py", "d1aef03ce092", S, "LIVE_TREE", "sys_path_live", [21, 22, 26], "REPORTED", R_497, "high", root_sys("ROOT/fullseq (and the freeze-hash check reads main's files)"))
d(62, "fullseq/seal_prereg.py", "60188a685a42", S, "LIVE_TREE", "sys_path_live", [14, 109], "REPORTED", R_497, "medium", root_code("each frozen file (code_freeze_blob_shas)") + " The seal can certify main's files instead of the committed generator.")
d(63, "fullseq/subadditivity_test.py", "a387111e7ccd", S, "LIVE_TREE", "sys_path_live", [35, 36, 40], "REPORTED", R_497, "high", root_sys("ROOT/fullseq"))
d(64, "fullseq/survey_side_cell.py", "70868064d103", S, "LOUD", "abs_path", [35, 40, 41, 42, 43], "REPORTED", R_A0D, "medium", root_loud("the holonomy/survey measured and sealed JSONs (a worktree run would read main's copies)"))

# --- gate_census
d(65, "gate_census/c3_divergence_inventory.py", "bbaf426632a0", S, "LIVE_TREE", "sys_path_live", [26, 32], "REPORTED", R_497, "medium", root_code("the source of every deduplicated estimator copy"))
d(66, "gate_census/c3_inline_inventory.py", "554a225c5303", S, "LIVE_TREE", "sys_path_live", [60, 277], "REPORTED", R_497, "medium", root_code("the source of every listed site (sys.path itself is repo-relative at line 57)"))
d(67, "gate_census/calibrate_fitpoor.py", "8ab2b75cfb90", S, "LIVE_TREE", "sys_path_live", [19, 20], "REPORTED", R_497, "high", root_sys("ROOT itself"))
d(68, "gate_census/gate1_specificity.py", "4c9f6854cb1f", S, "LIVE_TREE", "sys_path_live", [14], "REPORTED", R_497, "high", root_sys("the main checkout (arithmetic_toolkit._classify)"))
d(69, "gate_census/measure_copy_dedup.py", "04bcd43f5317", S, "LIVE_TREE", "sys_path_live", [11, 34], "REPORTED", R_497, "medium", root_code("every estimator copy's source"))
d(70, "gate_census/rail_census.py", "839ad3f855ea", S, "SILENT", "tree_walk", [28, 53], "REPORTED", R_497, "medium", root_harvest("rail_census.json"))
d(71, "gate_census/rail_concentration.py", "ddfec56b66df", S, "SILENT", "tree_walk", [12, 30], "REPORTED", R_497, "medium", root_harvest("rail_concentration.json"))
d(72, "gate_census/run_sweep.py", "7c12b4511f39", S, "LIVE_TREE", "sys_path_live", [29, 42, 71], "REPORTED", R_497, "medium", root_code("each swept site's source"))
d(73, "gate_census/sweep_rejected_fits.py", "e0869406e7a5", S, "SILENT", "tree_walk", [33, 65], "REPORTED", R_497, "medium", root_harvest("rejected_fits.json"))

# --- guard_usage_census
d(74, "guard_usage_census.py", "0171fdb4215e", S, "SILENT", "tree_walk", [74, 81, 82], "REPORTED", R_497, "high",
  "os.walk(HERE) prunes SKIP_DIRS = {.git, __pycache__, archive_v1grid, node_modules, proposals}, which lacks .claude, so guard consumer counts include every nested worktree's copies; this is the pinned-main blob, so 497a61f's fix is not on main.")
d(75, "guard_usage_census.py", "5c1f4e098296", F, None, "tree_walk", [], None, None, "high", "SKIP_DIRS includes .claude and is applied in place to dn, so the walk cannot descend nested worktrees.")
d(76, "guard_usage_census.py", "76aba2483924", F, None, "tree_walk", [], None, None, "high", "SKIP_DIRS includes .claude (nested worktrees) and is applied in place to dn.")

# --- holonomy
for i, p, b, ln, what in [
    (77, "holonomy/invariance_demo.py", "a7de237c636b", [26, 27, 28], "ROOT and ROOT/holonomy"),
    (78, "holonomy/kag_holonomy.py", "7b6a16592ee8", [26, 27, 73], "ROOT/holonomy and ROOT/survey"),
    (79, "holonomy/op1_correctness.py", "55934fe4fc34", [29, 30, 31, 32], "ROOT, ROOT/cross_substrate and ROOT/holonomy"),
    (80, "holonomy/op1_materiality.py", "bd0e03466646", [42, 43, 44, 45], "ROOT, ROOT/cross_substrate and ROOT/holonomy"),
    (82, "holonomy/p1_degree_diagnostic.py", "0aeef54d53d1", [46, 47], "ROOT/holonomy"),
    (83, "holonomy/p1_finite_n_arm.py", "9dcd9a187672", [42, 43], "ROOT/holonomy"),
    (84, "holonomy/p1_residual_scaling.py", "d0fee2d926f2", [42, 43], "ROOT/holonomy"),
    (85, "holonomy/p1_straddle_centroid.py", "69ad236ba8cb", [27, 28], "ROOT/holonomy"),
    (86, "holonomy/p1_straddle_law.py", "0b9d2504b849", [41, 42], "ROOT/holonomy"),
    (87, "holonomy/p3_common.py", "bbd46391c34e", [17, 19, 20, 21], "ROOT, ROOT/holonomy and ROOT/survey"),
    (90, "holonomy/predict_c4.py", "61a5079a7b7b", [35, 36], "ROOT/survey"),
    (92, "holonomy/predict_p1_absorption.py", "fd0822aed50d", [56, 57], "ROOT/holonomy"),
    (94, "holonomy/resolve_arc.py", "49e7bec08855", [11, 12], "ROOT/holonomy"),
    (95, "holonomy/ridge_stageA.py", "6be347365568", [37, 38], "ROOT/holonomy"),
    (96, "holonomy/ridge_stageB.py", "017f90813008", [27, 28], "ROOT/holonomy"),
    (97, "holonomy/run_c4.py", "85f95f4d7eba", [52, 53, 54, 55], "ROOT/holonomy and ROOT/survey"),
    (98, "holonomy/run_opt.py", "7d12c152e469", [24, 25], "ROOT/holonomy"),
    (99, "holonomy/run_p1.py", "3f5d65ca974f", [22, 23], "ROOT/holonomy"),
    (100, "holonomy/run_p1_absorption_test.py", "56945dac1078", [23, 24], "ROOT/holonomy"),
    (101, "holonomy/run_p2.py", "8c28d5aa0bff", [13, 14], "ROOT/holonomy"),
    (102, "holonomy/run_p3.py", "69a3e38e56bc", [14, 15], "ROOT/holonomy"),
    (103, "holonomy/seal_prereg.py", "9f018d6c3afd", [20, 21, 157], "ROOT/holonomy (and the code-freeze SHAs are read from main's files)"),
    (104, "holonomy/transitions.py", "e3afd3c256ce", [19, 20, 21, 22], "ROOT, ROOT/bridge and ROOT/survey"),
]:
    d(i, p, b, S, "LIVE_TREE", "sys_path_live", ln, "REPORTED", R_497, "high", root_sys(what))
d(81, "holonomy/ownership_map.py", "049b7ec009fb", S, "LIVE_TREE", "sys_path_live", [36, 193], "REPORTED", R_497, "medium", root_code("each enumerated file (verify_enum checks symbols at cited lines)"))
d(88, "holonomy/patch_addenda.py", "797605909893", S, "LOUD", "abs_path", [8, 9, 11, 95], "REPORTED", R_A0D, "medium", root_loud("holonomy/prereg_sealed.json, read and rewritten in place (a worktree run would patch main's seal)"))
d(89, "holonomy/patch_addenda2.py", "dccedf21bcf8", S, "LIVE_TREE", "sys_path_live", [8, 72], "REPORTED", R_497, "medium", root_code("each holonomy file whose blob SHA is written into the sealed addendum"))
d(91, "holonomy/predict_p1.py", "6737f4fb922d", S, "LOUD", "abs_path", [32, 89], "REPORTED", R_A0D, "medium", root_loud("the output p1_prediction.json (write only; imports come from the script directory)"))
d(93, "holonomy/predict_p2.py", "e4f79d1760ca", S, "LOUD", "abs_path", [21, 81], "REPORTED", R_A0D, "medium", root_loud("the output p2_prediction.json (write only)"))

# --- lcap
for i, p, b, ln in [
    (105, "lcap/cap_rederive.py", "5ee6708c234b", [33, 34, 35, 36]),
    (106, "lcap/census_n_column.py", "aa1d5b64ccd9", [23, 24, 25, 26]),
    (107, "lcap/misclass_rate.py", "bfecfbd10eda", [28, 29, 30, 31]),
    (108, "lcap/policy.py", "7f6ad8ac2caa", [32, 33, 34, 35]),
    (109, "lcap/policy_n_dependence.py", "fa767f9553e6", [29, 30, 31, 32]),
    (110, "lcap/policy_rederive.py", "d34133b760f5", [31, 32, 33, 34]),
    (111, "lcap/policy_rederive60.py", "ce1609528bdd", [31, 32, 33, 34]),
    (112, "lcap/run_lcap.py", "57d0047cc524", [11, 12, 13, 14]),
    (114, "lcap/validity.py", "4df9f41bb37e", [32, 33, 34, 35]),
    (116, "lcap/zoo_validate.py", "c6c872831996", [19, 20, 21, 22]),
]:
    what = "ROOT/rigidgate, ROOT/lcap" + (" and ROOT/cross_substrate" if i == 106 else "") + (" and ROOT/sessionK" if i == 116 else "")
    d(i, p, b, S, "LIVE_TREE", "sys_path_live", ln, "REPORTED", R_497, "high", root_sys(what))
d(113, "lcap/seal_prereg.py", "e06ece91d808", S, "LIVE_TREE", "sys_path_live", [12, 102], "REPORTED", R_497, "medium", root_code("each frozen lcap file (code_freeze_blob_shas)") + " The seal can certify main's files instead of the committed code.")
d(115, "lcap/verify_lcap.py", "5f9fdc669516", S, "LIVE_TREE", "sys_path_live", [109], "REPORTED", R_A0D, "high",
  "After a0df41289 made the rest of this checker repo-relative, line 109 still inserts the hard-coded main checkout on sys.path and imports boundary_rate from it, so the boundary-rate convention checks pass or fail on main's working-tree module, not this blob's.")

# --- llmspec shell / python
d(117, "llmspec/armb/b4_run.sh", "583c4b7de02e", S, "LOUD", "abs_path", [5], "REPORTED", R_A0D, "medium", venv_loud("runs every B4 stage (step exits on the failure)"))
d(118, "llmspec/armb/chain_after.sh", "1cb766f440f2", S, "LOUD", "abs_path", [7], "REPORTED", R_A0D, "medium", venv_loud("is exec'd to start queue_runner"))
d(119, "llmspec/armb/ext_queue.sh", "0056a631aac6", S, "LOUD", "abs_path", [4], "REPORTED", R_A0D, "medium", venv_loud("runs train.py (rc != 0 halts the queue)"))
d(120, "llmspec/armb/m4_ab.sh", "e6401503911c", S, "LOUD", "abs_path", [5], "REPORTED", R_A0D, "medium", venv_loud("runs the A/B trainer and compare steps"))
d(121, "llmspec/armb/q4ext_run.sh", "11b5f57ff50a", S, "SILENT", "other", [7, 9], "MISSED", None, "low",
  "The no-trainer guard is `ps -eo args | grep -q '^/home/combust/fmexplorer/bin/python3 train.py'`, matching only a trainer launched by that exact absolute argv; one started any other way (relative/venv python, env prefix) is missed and extraction proceeds on a busy GPU without error. Unsure it can move a number; PY itself is LOUD.")
d(122, "llmspec/armb/queue_runner.py", "aab2b417eaf6", S, "LOUD", "abs_path", [10, 80], "REPORTED", R_A0D, "medium", venv_loud("is passed to subprocess.run for train.py (FileNotFoundError elsewhere)"))
d(123, "llmspec/divisor/chain_extract.sh", "99ddad459b70", S, "SILENT", "abs_path", [11, 19], "MISSED", None, "low",
  "Line 19 globs a hard-coded /home/combust/llmspec_div/A0/step*.pt: where it does not match, bash passes the literal pattern, the extract fails, only 'EXTRACT FAILED' is echoed and EXTRACT_ALL_DONE is still printed (which q4ext_run.sh waits on); line 11 has the same absolute-argv trainer guard that a differently launched trainer evades.")
d(124, "llmspec/divisor/divisor_freq_control.py", "6bebf9474fbf", S, "SILENT", "abs_path", [121, 49], "MISSED", None, "medium",
  "--batch-dir defaults to the absolute /home/combust/llmspec_armb/data/seed1_batches and cmd_count globs it (line 49): where it is absent (e.g. spot, which the docstring names) the glob is empty and an all-zero counts JSON with n_batches 0 is written and COUNT_DONE printed, feeding the frequency control without error.")
d(125, "llmspec/divisor/tokenisation_audit.py", "6cddfc55b307", S, "LOUD", "abs_path", [7], "MISSED", None, "medium",
  "Absolute HuggingFace-cache glob indexed [0]: absent elsewhere it raises IndexError (LOUD); with several snapshots the unsorted [0] picks one arbitrarily (noted, not graded).")
d(126, "llmspec/jobs.sh", "f73b7c1f4c95", S, "LOUD", "abs_path", [14], "REPORTED", R_A0D, "low",
  "The pgrep hit (line 3) is a comment saying never use pgrep -f (FP part); PY is an absolute venv path used by any-trainer via readlink -f, LOUD at worst elsewhere where nothing launched with it runs either.")
d(127, "llmspec/queue.sh", "769672803ca8", S, "LOUD", "abs_path", [4], "REPORTED", R_A0D, "low", venv_loud("is set but queue lines are run via bash -c, so it is LOUD at most"))
d(128, "llmspec/verify_mf_explore.py", "49d25283e630", F, None, "tree_walk", [], None, None, "high", "rglob runs over the checker's own freshly built scratch fake cache, not the repo, so no worktree or foreign tree can enter.")

# --- negative_space_audit/sweep.py
d(129, "negative_space_audit/sweep.py", "3d9c4a83c8ea", S, "SILENT", "tree_walk", [37, 38, 39], "REPORTED", R_497, "medium",
  "The worktree exclusion tests '/.claude/' in the ABSOLUTE path, so when the sweep runs inside a worktree (whose own path contains /.claude/) it excludes every .py/.md/.txt and reports empty categories without error, the failure the e7b8505 blob's _in_worktree docstring names; the '$HOME' hits are a canary string and docs (FP parts).")
d(130, "negative_space_audit/sweep.py", "b5779bba5482", S, "SILENT", "tree_walk", [37, 38], "REPORTED", R_497, "high",
  "ROOT.rglob for *.py/*.md/*.txt has no .claude filter, so the silent-exclusion sweep descends nested worktrees and counts their copies; the '$HOME' hits are a canary string and docs (FP parts).")
d(131, "negative_space_audit/sweep.py", "e7b8505ed3f2", F, None, "tree_walk", [], None, None, "high",
  "_in_worktree tests the path RELATIVE to ROOT for a .claude/ prefix, so nested worktrees are excluded correctly from any checkout; the size rglob is over named data targets and the '$HOME' hits are a canary string and docs.")
d(132, "overnight_2026_07_12/loaders.py", "0a6f1c71a4f2", F, None, "unexpanded_home", [], None, None, "high", "The hit is a docstring describing the earlier PVC11_ROOT bug.")

# --- overnight 08-22 / 08-23
d(133, "overnight_2026_08_22/run_b1_b2_brocot.py", "cdad3b6ce826", S, "LIVE_TREE", "sys_path_live", [8, 9], "MISSED", None, "medium",
  "Both the hard-coded main checkout (cross_substrate.axes) and the live brocot sibling (phase3.partial_prediction) are put on sys.path, so the committed B1/B2 generator computes with whatever code both trees hold at run time.")
d(134, "overnight_2026_08_22/run_b3_keys.py", "aaeeed068d8b", S, "SILENT", "tree_walk", [7, 12], "REPORTED", R_497, "medium", root_harvest("b3_keys.json"))
d(135, "overnight_2026_08_22/run_b4_extraction.py", "05034eb3cb46", S, "LIVE_TREE", "sys_path_live", [16, 26, 95], "REPORTED", R_497, "medium",
  "R is the hard-coded main checkout: each site's source is read from it (line 26) and redpath is imported from it (line 95), so the B4 extraction table describes main's working tree, not this blob's.")
d(136, "overnight_2026_08_23/capture_module_baselines.py", "e26f0c5f93e4", S, "LOUD", "abs_path", [62, 135], "REPORTED", R_A0D, "medium", venv_loud("is passed to subprocess.run for each script (ROOT is repo-relative)"))
d(137, "overnight_2026_08_23/mutate_module_baselines.py", "b9a0153bae76", S, "LOUD", "abs_path", [47, 147], "REPORTED", R_A0D, "medium", venv_loud("is passed to subprocess.run for each mutated script (ROOT is repo-relative)"))

# --- phase22a
d(138, "phase22a/h2_surrogates.py", "25cb77a56a37", S, "SILENT", "unexpanded_home", [143, 146, 149], "REPORTED", R_63E, "medium",
  "Movie paths are Path('$HOME/...') literals never expanded; loadmat raises inside the LN-surrogate generator, and the caller's except-print-continue (lines 354-357) drops every LN surrogate seed, so H2 survival is computed without that arm and no error stops the run.")
d(139, "phase22a/h2_surrogates.py", "f15ace17d25a", F, None, "unexpanded_home", [], None, None, "high", "Each movie path is wrapped in os.path.expandvars(os.path.expanduser(...)), so it expands.")
d(140, "phase22a/loader.py", "2f3a14ff3b3e", S, "SILENT", "unexpanded_home", [32, 162, 163], "REPORTED", R_E3D, "high",
  "PVC11_ROOT = Path('$HOME/...') is never expanded; every loadmat under it raises and callers that skip on exception (e.g. overnight loaders' except: continue) silently drop pvc-11, the bug e3dae3e retracted a claim over (416 MB of data hidden).")
d(141, "phase22a/loader.py", "b562d22737b7", F, None, "unexpanded_home", [], None, None, "high", "PVC11_ROOT wraps the literal in os.path.expandvars, so it expands.")


def main():
    L = [json.loads(l) for l in open(INP)]
    assert len(L) == 142 and sorted(D) == list(range(142)), (len(L), sorted(set(range(142)) - set(D)))
    out = []
    for i, g in enumerate(L):
        path, b, disp, sev, mech, lines, record, ref, conf, reason = D[i]
        assert (g["path"], g["blob"]) == (path, b), (i, g["path"], g["blob"], path, b)
        assert not any("prior" in h for h in g["hits"])
        src = blob(g["blob"])
        n = len(src.splitlines())
        assert all(1 <= x <= n for x in lines), (i, lines, n)
        for h in g["hits"]:   # each hit line must still be inside the blob
            assert 1 <= h["line"] <= n, (i, h["line"], n)
        shape = disp == "SHAPE"
        out.append(dict(
            family=g["family"], path=g["path"], blob=g["blob"], disposition=disp, reason=reason,
            shape_lines=sorted(lines) if shape else [],
            enclosing=enclosing(path, src, sorted(lines)) if shape else enclosing(path, src, [h["line"] for h in g["hits"]]),
            record=record if shape else None, record_ref=ref, known_unfixed=False,
            on_main=on_main(path, b), confidence=conf,
            detail={"severity": sev if shape else None, "mechanism": mech}))
    with open(OUT, "w") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", len(out))

if __name__ == "__main__":
    main()

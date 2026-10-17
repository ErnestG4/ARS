"""H4: write sweep/tierB/H4.jsonl from the reader's per-group judgements (read from blobs dumped by dump.py).

Each group is assigned to a judgement class after reading its own blob; the class carries the reason
template, severity and mechanism. Group-specific facts (shape lines, record refs, on_main) are per group.
No legacy code is executed; ast is used only to locate enclosing functions.
"""
import ast, json, os, re, sys
S = sys.argv[1]
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H4.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/sweep/tierB/H4.jsonl"
meta = {m["i"]: m for m in json.load(open(os.path.join(S, "meta.json")))}
groups = [json.loads(l) for l in open(INP)]

R_7A = "7a6355fb1f46"; R_A3 = "a3c7ff127a6e"; R_63 = "63e42f91d985"; R_49 = "497a61f84fd1"; R_A0 = "a0df41289f9c"

RIEMANN_INERT = ("riemann_explorer is put on sys.path but is inert here: it is an unversioned directory unchanged "
                 "since 2026-05-06 whose only modules are scanner/server/sweeper/diag_wrong_fc/test_*, and nothing "
                 "this script imports (numpy/scipy/mpmath and repo-local task1_pi_depth5 / arithmetic_toolkit / "
                 "panel_D_records, none of which imports signal_gen or scanner) resolves there, so no banked code "
                 "comes from the live tree")
DOC_PP = ("the hit is a docstring run recipe; the PYTHONPATH it names is riemann_explorer, from which this script "
          "imports nothing (its imports are repo-local cross_substrate/task1_pi_depth5 modules), and any $HOME in "
          "the recipe is expanded by the shell")
DOC_HOME = "path appears only in the docstring run recipe (shell-expanded $HOME / interpreter path); not code"

cls = {}
def put(ids, c):
    for i in ids: cls[i] = c
put([1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 32, 33, 34, 43], "FP_RIEMANN")
put([12, 13, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 30, 31, 37, 38], "FP_DOC_PP")
put(list(range(45, 64)), "FP_DOC_HOME")
put([44], "FP_ARSPATHS")
put([64, 65], "FP_PHASE5")
put([90, 91, 94, 96, 97], "FP_ALLEN_EXP")
put([7, 14, 15, 35, 36, 39, 40, 41, 42], "LT_MATHTEST")
put([28, 29], "LT_CT")
put([68, 69, 70, 71, 73, 74, 75, 76, 77, 78, 80, 81, 82, 84, 85, 86, 88], "LT_CT")
put([99, 100, 101] + list(range(103, 131)) + list(range(132, 142)), "LT_BROCOT")
put([102, 131], "LOUD_BROCOT_UNEXP")
put([89, 92, 93, 95, 98], "LOUD_ALLEN_UNEXP")
put([66, 67], "SILENT_BOUNDED")
put([0], "SILENT_WALK")
put([72, 79, 87, 83], "LOUD_ABS")
assert sorted(cls) == list(range(len(groups))), set(range(len(groups))) - set(cls)

# Shape lines read by hand (others computed below for brocot)
SL = {0: [65, 98, 99], 7: [22], 14: [10], 15: [10], 35: [2], 36: [3], 39: [19], 40: [19], 41: [14, 15], 42: [14, 15],
      28: [18, 19, 20], 29: [18, 19, 20], 66: [21, 46, 118], 67: [13, 47, 134],
      68: [27, 28, 81], 69: [12, 13, 14], 70: [22, 23, 55], 71: [22, 23, 24], 72: [9, 12, 58], 73: [24, 25, 73],
      74: [14, 15, 32], 75: [13, 14, 67], 76: [16, 17, 88], 77: [18, 19, 20, 21, 67], 78: [15, 16, 17],
      79: [15, 16, 17], 80: [14, 15, 16, 17], 81: [17, 18, 19], 82: [229, 230, 255, 256], 83: [20], 84: [26, 27],
      85: [8, 9, 12, 15], 86: [15, 16, 17], 87: [10, 11, 12], 88: [35, 36, 179],
      89: [39, 40, 109], 92: [53, 70], 93: [31, 39], 95: [47, 59], 98: [43, 70],
      102: [41, 42, 43, 44, 46], 131: [27, 28, 29, 30, 32, 80]}

MATHTEST_IMPORT = {7: "d3_farey (Hall-law farey_gaps_global, triangle_cdf, MIN_TAU)",
                   14: "refsuite.schema / partI.run / d2_cf / d1_fibonacci", 15: "refsuite.schema / partI.run / d2_cf / d1_fibonacci",
                   35: "refsuite.d1_fibonacci (fibonacci_word, discriminant, _bands_from_grid)",
                   36: "refsuite.d1_fibonacci (fibonacci_word, discriminant, _bands_from_grid)",
                   39: "refsuite.d3_farey (enumerate_window, window_gap_stats)", 40: "refsuite.d3_farey (enumerate_window, window_gap_stats)",
                   41: "refsuite.d3_farey (enumerate_window, window_gap_stats)", 42: "refsuite.d3_farey (enumerate_window, window_gap_stats)"}
CT_DETAIL = {28: "cross_substrate/trace_map_dimension (band_widths, dim_pressure)", 29: "cross_substrate/trace_map_dimension (band_widths, dim_pressure)",
             68: "bridge/observer_b.pcf_1d; also writes the anchor JSON at an absolute path",
             69: "bridge/observer_b (WedgeWindow, k_2d, k_inhom) and gaussian_prime_annulus; rewrites bridge_b_measured.json at an absolute path",
             70: "phase34d.gaussian_primes (sieve, two-squares split); np.save to an absolute path",
             71: "bridge/observer_b (pcf_2d, k_2d, k_inhom) and gaussian_prime_annulus; patches bridge_b_measured.json at an absolute path",
             73: "bridge/observer_b (pcf/sigma2 estimators) and bank_gue_pcf_anchor; writes pilot2 JSON at an absolute path",
             74: "bridge/observer_b + ginibre_sampler; writes pilot3 JSON at an absolute path",
             75: "bridge/observer_b (pcf_2d, sigma2_from_g_2d); writes pilot4 JSON at an absolute path",
             76: "bridge/observer_b + ginibre_sampler; writes pilot_tolerances JSON at an absolute path",
             77: "bridge/observer_b, ginibre_sampler, universality, arsrh.phase1_zeta_crossover (both bridge/ and the repo root of the main checkout); also loads odlyzko zeros by absolute path",
             78: "bridge/observer_b, dpp_python, gaussian_prime_annulus for Bridge B",
             80: "bridge/observer_b.sigma2_direct_1d and universality.number_variance (the equality under test)",
             81: "phase22a.loader, phase22a.ars_classify.unfold_unit_mean, cross_substrate.axes.I8_brody_q_unbounded for the C2 pvc-11 acceptance",
             82: "bridge/ginibre_sampler and comb/exact_offsets.build_points inside calibrator_panel generators (a shared module)",
             84: "phase34d.gaussian_primes for the comb exact offsets", 85: "comb/exact_offsets.kag; reads/writes comb JSONs at absolute paths",
             86: "comb/exact_offsets (build_points, measure) for the comb measurement; seal blob-sha check also reads main-checkout files",
             88: "phase34d.gaussian_primes for the banked singular series; writes singular_series_banked.json at an absolute path"}

def enclosing(src, lines):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return "<module>"
    spans = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(tree)
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    names = []
    for ln in lines:
        best = None
        for a, b, nm in spans:
            if a <= ln <= b and (best is None or a > best[0]):
                best = (a, b, nm)
        nm = best[2] if best else "<module>"
        if nm not in names: names.append(nm)
    return "; ".join(names) if names else "<module>"

rows = []
for i, g in enumerate(groups):
    src = open(os.path.join(S, "blobs", f"{i:03d}_{g['blob']}.txt"), errors="replace").read()
    L = src.split("\n")
    c = cls[i]; on_main = meta[i]["on_main"]
    hl = [h["line"] for h in g["hits"]]
    r = dict(family=g["family"], path=g["path"], blob=g["blob"])
    disp, reason, sl, rec, ref, unf, conf, sev, mech = "FP", "", [], None, None, False, "high", None, "other"
    if c == "FP_RIEMANN":
        reason = RIEMANN_INERT + "." + (" The literal /home/combust form fails nowhere that matters for the same reason." if "/home/combust" in g["hits"][0]["text"] else "")
        conf, mech = "medium", "sys_path_live"
    elif c == "FP_DOC_PP":
        reason = DOC_PP + "."
        conf, mech = "medium", "sys_path_live"
    elif c == "FP_DOC_HOME":
        reason = DOC_HOME + "."
        mech = "abs_path" if "/home/combust" in g["hits"][0]["text"] else "unexpanded_home"
    elif c == "FP_ARSPATHS":
        reason = "arspaths.py is the expansion helper itself: lines 11/36 are docstring text and line 73 applies os.path.expandvars (then expanduser at 75)."
        mech = "unexpanded_home"
    elif c == "FP_PHASE5":
        reason = ("docstring run recipe: the riemann_explorer PYTHONPATH only lets signal_gen.py (its own site, line 16) "
                  "import scanner; the generator this script uses, make_beta_ensemble_eigenvalues, calls no scanner code, "
                  "so no banked number here comes from that tree.")
        conf, mech = "medium", "sys_path_live"
    elif c == "FP_ALLEN_EXP":
        reason = "os.path.expandvars is applied to the $HOME data root before it reaches glob/read_csv; data path, not code."
        mech = "unexpanded_home"
    else:
        disp = "SHAPE"
        if c == "LT_MATHTEST":
            sl = SL[i]; sev, mech = "LIVE_TREE", "sys_path_live"
            reason = (f"puts the external, unversioned mathtest tree (/home/combust/fmexplorer/mathtest[/refsuite]) on sys.path "
                      f"and imports {MATHTEST_IMPORT[i]} from it, so the code behind this script's banked numbers is whatever "
                      f"was on disk there at run time, not a pinned blob" + (" (the riemann_explorer insert beside it is inert)" if i in (35, 36) else "")
                      + (" (the docstring PYTHONPATH line is FP)" if i in (39, 40) else "") + ".")
            rec, ref, unf = "MISSED", R_63, True
            reason += f" {R_63} named this file but fixed only the $HOME expansion."
        elif c == "LT_CT":
            sl = SL[i]; sev, mech = "LIVE_TREE", "sys_path_live"
            reason = (f"hard-codes the MAIN criticality_tool checkout onto sys.path (ahead of the script's own tree) and imports "
                      f"{CT_DETAIL[i]} from it, so a run from any branch/worktree executes the main checkout's code, not this blob.")
            rec, unf = "MISSED", True
            if i in (28, 29):
                ref = R_63; reason += f" {R_63} named this file but fixed only the $HOME expansion."
            else:
                ref = R_A0; reason += f" {R_A0} named the hard-coded criticality_tool root construction as a portability defect only (verify_*.py)."
        elif c == "LT_BROCOT":
            sev, mech = "LIVE_TREE", "sys_path_live"
            sl = list(hl)
            for k, s in enumerate(L, 1):
                if re.search(r"sys\.path\.insert\(0,\s*_?p?\)|sys\.path\.insert\(0, BROCOT\)", s) or re.search(r"GRAPH = f\"\{BROCOT\}", s):
                    if k not in sl: sl.append(k)
            fp3 = next(k for k, s in enumerate(L, 1) if re.match(r"\s*from phase3", s))
            if fp3 not in sl: sl.append(fp3)
            sl = sorted(sl)
            imp = re.sub(r"\s+#.*$", "", L[fp3 - 1]).strip()
            extra = " and reads its landscape_graph resource" if any("GRAPH = f\"{BROCOT}" in s for s in L) else ""
            extra += " and reads resources/pull_index.json from it" if "pull_index.json" in src else ""
            reason = (f"puts the live brocot git checkout ($HOME/fmexplorer/brocot, expanded) on sys.path and executes `{imp}` "
                      f"(line {fp3}) from it{extra}; no brocot commit is pinned, so the banked numbers depend on brocot HEAD at run time.")
            rec, unf = "MISSED", True
            if g["path"] in ("cross_substrate/brocot_approximability.py", "cross_substrate/brocot_audio_harness.py", "cross_substrate/brocot_landscape.py"):
                ref = R_7A; reason += f" {R_7A} named this file but fixed only the $HOME expansion."
        elif c == "LOUD_BROCOT_UNEXP":
            sl = SL[i]; sev, mech = "LOUD", "unexpanded_home"
            reason = ("unexpanded '$HOME/fmexplorer/brocot' is put on sys.path; phase3 exists only in brocot, so the "
                      "`from phase3...` import raises ModuleNotFoundError" + (" (and the direct open of resources/pull_index.json would fail)" if i == 131 else "")
                      + f"; fixed with expandvars in {R_7A}, which turned it into the LIVE_TREE import on main.")
            rec, ref, unf, conf = "REPORTED", R_7A, False, "medium"
        elif c == "LOUD_ALLEN_UNEXP":
            sl = SL[i]; sev, mech = "LOUD", "unexpanded_home"
            ref = R_A3 if i == 95 else R_7A
            why = {89: "its own use reaches only glob(NWB_GLOB) (the SILENT form), but run() first calls allen_depth.build_targets, whose read_csv on the same unexpanded root (same revisions) raises",
                   92: "build_targets() reads f'{CACHE}/probes.csv' with pd.read_csv directly, which raises FileNotFoundError before the glob result is used",
                   93: "pd.read_csv(f'{CACHE}/units.csv') is opened directly and raises",
                   95: "build_hpf_targets() reads f'{CACHE}/probes.csv' with pd.read_csv directly and raises",
                   98: "the glob returns [] silently, but collect() then returns an empty DataFrame and main()'s dropna(subset=['i5',...]) raises KeyError, so no result is written"}[i]
            reason = f"unexpanded '$HOME/fmexplorer/allen_cache' data root (no expandvars): {why}; fixed in {ref}."
            rec, unf, conf = "REPORTED", False, ("medium" if i in (89, 98) else "high")
        elif c == "SILENT_BOUNDED":
            sl = SL[i]; sev, mech = "SILENT", "abs_path"
            reason = ("R hard-codes the main checkout as the census root: glob('**/*.json') harvests the main tree's JSONs and the "
                      "output JSON is written into the main checkout, so a board run from a worktree regenerates main's tracked "
                      f"file while the verifier compares the worktree's, with no error; fixed repo-relative in {R_49}, which is not an ancestor of the pinned main.")
            rec, ref, unf = "REPORTED", R_49, True
        elif c == "SILENT_WALK":
            sl = SL[i]; sev, mech = "SILENT", "tree_walk"
            reason = ("os.walk(ROOT) prunes only .git/__pycache__/node_modules/archive_v1grid/data, so it descends .claude/worktrees "
                      "(4 nested worktrees exist) and counts their JSON copies; it feeds only the printed triage of a self-declared "
                      f"failed detector, no banked number. The construction is the one {R_49} fixed elsewhere; this walker was not pruned.")
            rec, ref, unf = "REPORTED", R_49, True
        elif c == "LOUD_ABS":
            sl = SL[i]; sev, mech = "LOUD", "abs_path"
            if i == 83:
                reason = ("executes the checker with the absolute interpreter /home/combust/fmexplorer/bin/python3; on a clean clone "
                          "or another machine it fails (exit 127, recorded FAIL); no pipe-status defect (RC captured before any pipe).")
                conf = "medium"
            else:
                reason = ("absolute /home/combust/fmexplorer/criticality_tool data paths only (exists-guard, JSON reads/writes), no "
                          "code import: fails with an error on a clean clone or another machine; from a worktree it would act on "
                          "main's files.")
                conf = "medium"
            rec, ref, unf = "REPORTED", R_A0, True
            reason += f" Construction reported by {R_A0} (fixed only in verify_*.py)."
    enc = enclosing(src, sl if sl else hl)
    r.update(disposition=disp, reason=reason, shape_lines=sl, enclosing=enc, record=rec if disp == "SHAPE" else None,
             record_ref=ref if disp == "SHAPE" else None, known_unfixed=unf if disp == "SHAPE" else False,
             on_main=on_main, confidence=conf, detail={"severity": sev if disp == "SHAPE" else None, "mechanism": mech})
    rows.append(r)
with open(OUT, "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("wrote", len(rows))

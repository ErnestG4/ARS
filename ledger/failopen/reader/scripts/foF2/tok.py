import ast, io, tokenize, subprocess
PIN="fe9176617e13"; T="/home/combust/fmexplorer/ARS_legacy_main"
SITES = ["run_lmfdb_family.py", "run_controls.py", "run_fungal_nns.py","run_mertens_liouville.py", "run_eeg_full.py", "run_lmfdb_postprocess.py","run_dirichlet_family.py", "run_zeta_height_convergence.py", "run_phase5.py","run_eeg_depth.py", "run_phase4.py", "run_analytical_nns.py","run_earthquake_nns.py", "run_lmfdb_extend.py", "run_per_pll_nns.py","universality.py", "run_lmfdb_edge.py", "verify/tier1_lfunction_guard.py","arithmetic_toolkit.py"]
for p in SITES:
    src=subprocess.run(["git","-C",T,"show",f"{PIN}:{p}"],capture_output=True,text=True,errors="replace").stdout
    try: tree=ast.parse(src)
    except SyntaxError as e: print(p,"SYNTAX",e); continue
    seg=None
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name in ("classify","_classify"):
            seg=ast.get_source_segment(src,n)
            if seg: break
    if not seg: print(p,"no body"); continue
    try:
        list(tokenize.generate_tokens(io.StringIO(seg).readline)); print(p,"tok ok")
    except Exception as e: print(p,"TOKFAIL",type(e).__name__,e)

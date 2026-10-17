"""Session aid for the trace check: for a claim's script/function deps, list flag-trigger tokens in the pinned
source (function body, or whole file for a bare script ref). A listing, not a verdict; the session reads."""
import ast, json, glob, re, subprocess, sys
TREE = "/home/combust/fmexplorer/ARS_legacy_main"; PIN = "fe9176617e13f422d28e849532be0a61dc8a918b"
TOK = re.compile(r"joint_q_profile|ars_classify|\bclassify\(|ramanujan_fourier|padic_amplitude_v4|padic_per_band|"
                 r"unfold_unit_mean|/\s*sp\.mean\(\)|/\s*np\.mean\(|make_beta_ensemble|signal_gen|run_phase9|phase9|"
                 r"joint_quadrant_diagnostic|quadrant|_classify\(|brody|ks_gue|rep_int|sigma2|Sigma2|delta3|number_variance")
T = {}
for p in sorted(glob.glob("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B*.json")):
    for c in json.load(open(p))["claims"]:
        T[c["id"]] = c
def src_of(ref):
    path, _, fn = ref.partition(":")
    s = subprocess.run(["git", "-C", TREE, "show", f"{PIN}:{path}"], capture_output=True, text=True).stdout
    if not s or not fn:
        return path, s, 1
    try:
        tree = ast.parse(s)
    except SyntaxError:
        return path, s, 1
    nodes = tree.body; node = None
    for part in fn.split("."):
        node = next((n for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part), None)
        if node is None: return path, s, 1
        nodes = node.body
    lines = s.splitlines()
    return path, "\n".join(lines[node.lineno - 1:node.end_lineno]), node.lineno
for cid in sys.argv[1:]:
    c = T[cid]; print("#####", cid)
    for d in c["deps"]:
        if d[0] not in ("script", "function", "unfolding", "calibrator", "threshold"): continue
        path, body, off = src_of(d[1])
        hits = [f"{path}:{off+i}: {l.strip()[:120]}" for i, l in enumerate(body.splitlines()) if TOK.search(l)]
        print(" ", d[0], d[1], f"({len(hits)} hits)")
        for h in hits[:12]: print("     ", h)

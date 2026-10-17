import json, sys, subprocess, ast
PIN="fe9176617e13f422d28e849532be0a61dc8a918b"; TREE="/home/combust/fmexplorer/ARS_legacy_main"
L=[json.loads(l) for l in open('/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/input_F2.jsonl')]
def find_def(tree, name):
    nodes=tree.body; found=None
    for part in name.split("."):
        found=next((n for n in nodes if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==part),None)
        if found is None: return None
        nodes=found.body
    return found
for i in map(int, sys.argv[1:]):
    d=L[i]; path,func=d['ref'].split(':',1)
    src=subprocess.run(["git","-C",TREE,"show",f"{PIN}:{path}"],capture_output=True,text=True).stdout
    fn=find_def(ast.parse(src),func); lines=src.splitlines()
    hl={h['line']:h['pattern'] for h in d['hits']}
    print(f"##### [{i}] {d['ref']}  ({fn.lineno}-{fn.end_lineno})")
    for c in d['claims']: print("  CLAIM", c['id'], ":", c['statistic'][:400])
    for ln in range(fn.lineno, fn.end_lineno+1):
        m = (">>"+hl[ln]) if ln in hl else ""
        print(f"{m:>8} {ln:5d} {lines[ln-1]}")

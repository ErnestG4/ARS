import json, sys, ast, subprocess
PIN="fe9176617e13f422d28e849532be0a61dc8a918b"; TREE="/home/combust/fmexplorer/ARS_legacy_main"
L=[json.loads(l) for l in open('/home/combust/fmexplorer/ARSv2/ledger/failopen/reader/input_F1.jsonl')]
def find_def(tree, name):
    nodes=tree.body; found=None
    for part in name.split("."):
        found=next((n for n in nodes if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==part),None)
        if found is None: return None
        nodes=found.body
    return found
for i in map(int, sys.argv[1:]):
    d=L[i]; path,func=d['ref'].split(':',1)
    print('#'*10, i, d['ref'])
    for c in d['claims']: print('CLAIM', c['id'], ':', c['statistic'][:1500])
    src=subprocess.run(["git","-C",TREE,"show",f"{PIN}:{path}"],capture_output=True,text=True).stdout
    fn=find_def(ast.parse(src),func); lines=src.splitlines()
    hl={h['line'] if isinstance(h,dict) else h[0] for h in d['hits']}
    print('HITS', d['hits'])
    for ln in range(fn.lineno, fn.end_lineno+1):
        print(('>>' if ln in hl else '  ')+f'{ln:5d} '+lines[ln-1])

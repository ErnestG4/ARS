import ast,sys,subprocess
TREE="/home/combust/fmexplorer/ARS_legacy_main"; PIN="fe9176617e13f422d28e849532be0a61dc8a918b"
for ref in sys.argv[1:]:
    path,func=ref.split(":",1)
    src=subprocess.run(["git","-C",TREE,"show",f"{PIN}:{path}"],capture_output=True,text=True).stdout
    t=ast.parse(src); nodes=t.body; f=None
    for p in func.split("."):
        f=next(n for n in nodes if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==p); nodes=f.body
    L=src.splitlines()
    print("=====",ref)
    for i in range(f.lineno,f.end_lineno+1): print(f"{i:5d} {L[i-1]}")

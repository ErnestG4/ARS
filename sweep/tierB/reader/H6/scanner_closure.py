"""Static closure: which top-level modules in the pinned tree (transitively) import `scanner`.
Reads blobs via git grep only; heuristic (any import statement anywhere in the file)."""
import re, subprocess
REPO="/home/combust/fmexplorer/criticality_tool"; PIN="fe9176617e13"
out=subprocess.run(["git","-C",REPO,"grep","-n","-E",r"^\s*(import|from)\s+[A-Za-z_]",PIN,"--","*.py"],capture_output=True,text=True).stdout
deps={}
for l in out.splitlines():
    _,path,_,stmt=l.split(":",3)
    if "/" in path: continue   # top-level modules only (the sys.path=THIS_DIR namespace)
    mod=path[:-3]
    m=re.match(r"\s*(?:from\s+([\w\.]+)\s+import|import\s+([\w\., ]+))",stmt)
    if not m: continue
    names=[m.group(1)] if m.group(1) else [x.strip().split(" ")[0] for x in m.group(2).split(",")]
    for n in names: deps.setdefault(mod,set()).add(n.split(".")[0])
bad={"scanner"}
changed=True
while changed:
    changed=False
    for mod,d in deps.items():
        if mod not in bad and d & bad: bad.add(mod); changed=True
print(sorted(bad))

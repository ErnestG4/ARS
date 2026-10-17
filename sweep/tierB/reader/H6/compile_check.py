"""compile() (parse + future check only; nothing executed) each Python blob in input_H6."""
import json, subprocess, sys
INP="/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H6.jsonl"
res={}
for i,l in enumerate(open(INP)):
    g=json.loads(l)
    if not g["path"].endswith(".py"): continue
    t=subprocess.run(["git","-C","/home/combust/fmexplorer/criticality_tool","cat-file","-p",g["blob"]],capture_output=True,text=True).stdout
    try: compile(t,g["path"],"exec",dont_inherit=True); res[i]=None
    except SyntaxError as e: res[i]=f"{e.msg} (line {e.lineno})"
json.dump(res,open(sys.argv[1],"w"))
for i,v in res.items():
    if v: print(i,v)

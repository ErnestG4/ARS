import glob, os, json, sys
ROOT=sys.argv[1]; keys=sys.argv[2].split(",")
files=[f for pat in ("**/*.json","**/*.jsonl") for f in glob.glob(os.path.join(ROOT,pat),recursive=True) if "/.git/" not in f]
bad_files=0; bad_lines=0; scanned=0; dirs=0
for f in files:
    try: txt=open(f,"r",errors="replace").read()
    except OSError: dirs+=1; continue
    if not any(k in txt for k in keys): continue
    scanned+=1
    if f.endswith(".jsonl"):
        for line in txt.splitlines():
            if line.strip():
                try: json.loads(line)
                except json.JSONDecodeError: bad_lines+=1; print("BADLINE",os.path.relpath(f,ROOT))
    else:
        try: json.loads(txt)
        except json.JSONDecodeError as e: bad_files+=1; print("BADFILE",os.path.relpath(f,ROOT),e)
print("files",len(files),"oserr",dirs,"scanned",scanned,"bad_files",bad_files,"bad_lines",bad_lines)

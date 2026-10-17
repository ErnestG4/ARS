import os, ast, sys
HERE=sys.argv[1]; SKIP={".git","__pycache__","archive_v1grid","node_modules","proposals"}
bad=[]; n=0
for dp,dn,fn in os.walk(HERE):
    dn[:]=[d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith(".py"): continue
        n+=1
        try: ast.parse(open(os.path.join(dp,f)).read())
        except Exception as e: bad.append((os.path.relpath(os.path.join(dp,f),HERE),type(e).__name__))
print(n,"py files; failures:",len(bad)); print(bad[:20])

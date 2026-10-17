# usage: python3 put.py < file containing a JSON list of claim objects
import json, sys, os
D='/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/scratchpad/traceB4/e'
for c in json.load(sys.stdin):
    c['deps']=[d+['READER'] if len(d)==3 else d for d in c['deps']]
    c['flags']=[[f[0],f[1],'READER',f[2]] if len(f)==3 else f for f in c['flags']]
    json.dump(c, open(os.path.join(D,c['id']+'.json'),'w'), indent=1, ensure_ascii=False)
    print('put',c['id'])

import json, os, sys
D='/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool/39344442-c36a-4258-938f-783a6294c9c4/scratchpad/traceB4/e'
IN='/home/combust/fmexplorer/ARSv2/ledger/traces/reader/input_B4.jsonl'
OUT='/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B4.json'
ids=[json.loads(l)['id'] for l in open(IN)]
claims=[]; missing=[]
for i in ids:
    p=os.path.join(D,i+'.json')
    if os.path.exists(p):
        c=json.load(open(p)); assert c['id']==i
        for d in c['deps']: assert len(d)==4 and d[3]=='READER', (i,d)
        for f in c['flags']:
            assert len(f)==4 and f[2]=='READER' and f[0] in ('joint_q_profile','rf_physical_time','global_mean_nonstationary','spacing_only','calibrator'), (i,f)
        assert c['trace_status'] in ('TRACED','PARTIAL','NO_CODE','NOT_APPLICABLE')
        claims.append({k:c[k] for k in ('id','trace_status','verdict_statistic','deps','flags','note')})
    else: missing.append(i)
json.dump({"claims":claims}, open(OUT,'w'), indent=1, ensure_ascii=False)
print(len(claims),'written; missing',len(missing), missing if len(missing)<15 else '')

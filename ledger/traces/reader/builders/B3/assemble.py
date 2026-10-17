import json, glob, importlib.util, os
here = os.path.dirname(os.path.abspath(__file__))
allc = {}
for f in sorted(glob.glob(f"{here}/b[0-9]*.py")):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for c in m.C:
        assert c["id"] not in allc, c["id"]
        allc[c["id"]] = c
ids = [json.loads(l)["id"] for l in open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/input_B3.jsonl")]
out = []
keys = ["id","trace_status","verdict_statistic","deps","flags","note"]
for i in ids:
    if i in allc:
        c = allc[i]
        assert set(c) == set(keys), (i, set(c) ^ set(keys))
        assert c["trace_status"] in ("TRACED","PARTIAL","NO_CODE","NOT_APPLICABLE")
        for d in c["deps"]: assert len(d) == 4 and d[3] == "READER", (i, d)
        for fl in c["flags"]:
            assert len(fl) == 4 and fl[2] == "READER" and fl[0] in ("joint_q_profile","rf_physical_time","global_mean_nonstationary","spacing_only","calibrator"), (i, fl)
        out.append({k: c[k] for k in keys})
extra = set(allc) - set(ids)
assert not extra, extra
json.dump({"claims": out}, open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B3.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "of", len(ids), "written; missing:", [i for i in ids if i not in allc][:60])

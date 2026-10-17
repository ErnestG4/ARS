import json, glob, os, importlib.util
D = os.path.dirname(os.path.abspath(__file__))
ids = [json.loads(l)["id"] for l in open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/input_B1.jsonl")]
got = {}
for p in sorted(glob.glob(os.path.join(D, "b1_part*.py"))):
    spec = importlib.util.spec_from_file_location(os.path.basename(p)[:-3], p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    for c in m.CLAIMS:
        assert c["id"] in ids, c["id"]
        assert c["id"] not in got, c["id"]
        assert c["trace_status"] in ("TRACED", "PARTIAL", "NO_CODE", "NOT_APPLICABLE")
        for f in c["flags"]:
            assert f[0] in ("joint_q_profile", "rf_physical_time", "global_mean_nonstationary", "spacing_only", "calibrator"), f
        got[c["id"]] = c
out = [got[i] for i in ids if i in got]
json.dump({"claims": out}, open("/home/combust/fmexplorer/ARSv2/ledger/traces/reader/B1.json", "w"), indent=1, ensure_ascii=False)
print(len(out), "of", len(ids), "written; missing:", [i for i in ids if i not in got])

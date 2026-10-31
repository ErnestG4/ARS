"""The double read (reread/H1_MECH_RULE.md §5 step 5; TOOLKIT §9.F): read.py twice, as two separate processes run
one after the other, then `cmp` of every output file. Nothing is printed about the content before the cmp passes.

  doubleread.py --mode {real,standin} --jobs MANIFEST --assembled DIR --out-root DIR [read.py options]

Outputs: OUT/read1/, OUT/read2/ (the compared trees: per-unit JSON and summary.json, no clock values), OUT/compare.json
(the cmp line per file), OUT/result.json. Timings go to OUT/read{1,2}.timing.json, outside the compared trees.
Exit 0 identical; 4 not identical (the read is VOID); 2 refused (the read's own refusal, e.g. no gate files).
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

if "reread.h1" not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from reread.h1.mech import config as CF  # noqa: E402

HERE = Path(__file__).resolve().parent


def cmp_trees(d1, d2):
    d1, d2 = Path(d1), Path(d2)
    f1 = {str(p.relative_to(d1)) for p in d1.rglob("*") if p.is_file()}
    f2 = {str(p.relative_to(d2)) for p in d2.rglob("*") if p.is_file()}
    lines, ok = [], f1 == f2
    for rel in sorted(f1 & f2):
        r = subprocess.run(["cmp", str(d1 / rel), str(d2 / rel)], capture_output=True, text=True)
        lines.append(dict(file=rel, cmp_exit=r.returncode, out=r.stdout.strip()))
        ok &= r.returncode == 0
    return dict(identical=bool(ok), n_files=len(f1 | f2), only_in_1=sorted(f1 - f2), only_in_2=sorted(f2 - f1),
                differ=[x for x in lines if x["cmp_exit"]], cmp_line=f"cmp: {len(lines)} files, "
                f"{sum(x['cmp_exit'] == 0 for x in lines)} identical, {sum(x['cmp_exit'] != 0 for x in lines)} differ, "
                f"{len(f1 ^ f2)} unpaired")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-root", required=True)
    a, rest = ap.parse_known_args(argv)
    out = Path(a.out_root)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, **CF.THREAD_ENV)
    for n in (1, 2):
        t0 = time.perf_counter()
        r = subprocess.run([sys.executable, str(HERE / "read.py"), "--read", str(n), "--out-root", str(out), *rest],
                           env=env)
        (out / f"read{n}.timing.json").write_text(json.dumps(dict(read=n, wall_s=time.perf_counter() - t0,
                                                                  returncode=r.returncode)) + "\n")
        if r.returncode:
            (out / "result.json").write_text(json.dumps(dict(outcome="REFUSED" if r.returncode == 2 else "ERROR",
                                                             read=n, returncode=r.returncode), indent=1) + "\n")
            return 2 if r.returncode == 2 else 3
    c = cmp_trees(out / "read1", out / "read2")
    (out / "compare.json").write_text(json.dumps(c, indent=1) + "\n")
    if not c["identical"]:
        (out / "result.json").write_text(json.dumps(dict(outcome="VOID", reason="the two reads are not bit-identical",
                                                         cmp_line=c["cmp_line"]), indent=1) + "\n")
        print(c["cmp_line"])
        return 4
    (out / "result.json").write_text(json.dumps(dict(outcome="READ", cmp_line=c["cmp_line"]), indent=1) + "\n")
    print(c["cmp_line"])
    summ = json.loads((out / "read1" / "summary.json").read_text())
    print(json.dumps({f: v["label_counts"] for f, v in summ["features"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())

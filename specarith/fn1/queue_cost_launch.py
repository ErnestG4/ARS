# SPDX-License-Identifier: AGPL-3.0-or-later
"""Queue cost check PER LAUNCH (Will, 2026-11-04, process fix): "compute the cost ratio per launch, not cumulatively
across relaunches, so a relaunch's own overrun isn't diluted. Apply the diff guard if hashed."

Rule: every launch's own ratio = (CPU of the segments that launch completed) / (price × their count) must stay
≤ 1.25. That holds at each in-flight check (the running launch's completed segments only) and at the end. The
cumulative figure is printed beside it for the record, but it is never the stop criterion.

Launch membership comes from the order of logs/done.txt (one line per completed segment, appended at completion) and
the declared launch sizes, in launch order (the last launch may be in flight). Per-segment CPU = user + sys from
logs/cpu_D*.log, exactly as fn1h2_costs.measured reads it.

Record guard (fn1h2_costs.py is hashed in the FN1-h2 seal stamp manifest, so it is NOT edited; this module replaces
its cumulative rule for future launches). Will's diff guard proper is specarith/diff_guard.py:
  1. fn1h2_costs.py's sha256 equals its entry in timestamps/FN1H2_SEAL_STAMP_2026-11-04.txt;
  2. this module's per-segment CPU equals fn1h2_costs.measured() exactly (same parse);
  3. the sealed rule (fn1h2_costs.main, price mode) run on these logs prints exactly the committed
     results/h2/manifests/cost_final.txt, so the logs are the ones the sealed record was made from and the recorded
     FN1-h2 cost figures are untouched.

    python queue_cost_launch.py check ROOT PRICE_S_PER_SEG NAME:COUNT[,NAME:COUNT...]
    python queue_cost_launch.py guard ROOT          (FN1-h2 archive logs; prints the per-launch view of that build)
Exit 0 iff every launch's own ratio ≤ 1.25 (check) / every guard holds (guard).
"""
import glob, hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STOP_X = 1.25


def cpu_by_seg(root):
    m = {}
    for f in glob.glob(os.path.join(root, "logs", "cpu_D*.log")):
        D = -int(os.path.basename(f)[5:-4])
        for l in open(f):
            w = l.split()
            if len(w) == 4:
                m[(D, int(w[0]))] = float(w[1]) + float(w[2])
    return m


def done_order(root):
    out = []
    for l in open(os.path.join(root, "logs", "done.txt")):
        w = l.split()
        if len(w) == 2:
            out.append((int(w[0]), int(w[1])))
    return out


def per_launch(root, price, launches):
    m, order = cpu_by_seg(root), done_order(root)
    assert len(set(order)) == len(order), "done.txt has repeats"
    assert set(order) == set(m), "done.txt and the CPU logs list different segments"
    rows, i, ok = [], 0, True
    for name, count in launches:
        segs = order[i:i + count]
        i += len(segs)
        if not segs:
            rows.append(dict(launch=name, declared=count, completed=0))
            continue
        cpu = sum(m[s] for s in segs)
        r = cpu / (price * len(segs))
        ok &= r <= STOP_X
        rows.append(dict(launch=name, declared=count, completed=len(segs), cpu_s=cpu, ratio=r,
                         in_flight=len(segs) < count))
    assert i == len(order), f"done.txt has {len(order)} segments but the launches declare {i}"
    tot = sum(m.values())
    return rows, dict(completed=len(order), cpu_s=tot, ratio=tot / (price * len(order))), ok


def show(rows, cum, price):
    for r in rows:
        if r["completed"] == 0:
            print(f"  {r['launch']}: 0 of {r['declared']} completed")
            continue
        print(f"  {r['launch']}: {r['completed']} of {r['declared']} segments, CPU {r['cpu_s'] / 3600:.2f} core-h = "
              f"{r['cpu_s'] / r['completed']:.1f} s/segment, {r['ratio']:.3f}x the price"
              + (" (in flight)" if r["in_flight"] else "") + (" EXCEEDS" if r["ratio"] > STOP_X else ""))
    print(f"  cumulative (record only, not the rule): {cum['completed']} segments, {cum['cpu_s'] / 3600:.2f} core-h, "
          f"{cum['ratio']:.3f}x")


def guard(root):
    ok = True
    man = open(os.path.join(HERE, "timestamps", "FN1H2_SEAL_STAMP_2026-11-04.txt")).read()
    mm = re.search(r"specarith/fn1/fn1h2_costs\.py\s+sha256 ([0-9a-f]{64})", man)
    h = hashlib.sha256(open(os.path.join(HERE, "fn1h2_costs.py"), "rb").read()).hexdigest()
    g1 = bool(mm) and mm.group(1) == h
    print(("ok   " if g1 else "FAIL ") + f"fn1h2_costs.py unchanged against the seal stamp manifest ({h[:8]})")
    sys.path.insert(0, HERE)
    import fn1h2_costs as C
    sealed = C.measured(root)
    mine = cpu_by_seg(root)
    g2 = sealed == mine and sum(sealed.values()) == sum(mine.values())
    print(("ok   " if g2 else "FAIL ") + f"per-segment CPU and cumulative total equal the sealed rule's "
          f"({len(mine)} segments, {sum(mine.values()) / 3600:.2f} core-h)")
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C.main(root, "price")
    rec = open(os.path.join(HERE, "results", "h2", "manifests", "cost_final.txt")).read()
    g3 = buf.getvalue() == rec
    print(("ok   " if g3 else "FAIL ") + "the sealed rule's price output on these logs equals the committed "
          "results/h2/manifests/cost_final.txt")
    ok = g1 and g2 and g3
    # The FN1-h2 build, per launch (sizes as recorded in FN1H2_SEAL.md §8: 18-segment first wave, 1,791 bulk segments
    # to the midpoint stop, 1,791 on relaunch).
    rows, cum, lok = per_launch(root, C.PRICE, [("wave1", 18), ("bulk", 1791), ("relaunch", 1791)])
    print("FN1-h2 archive build, per launch (price 61.2 s/segment):")
    show(rows, cum, C.PRICE)
    print("per-launch rule:", "OK" if lok else "EXCEEDS")
    return ok


def main(argv):
    if argv[0] == "guard":
        ok = guard(argv[1])
        print("GUARD", "OK" if ok else "BAD")
        return 0 if ok else 1
    root, price = argv[1], float(argv[2])
    launches = [(a, int(b)) for a, b in (x.split(":") for x in argv[3].split(","))]
    rows, cum, ok = per_launch(root, price, launches)
    show(rows, cum, price)
    print("OK" if ok else "EXCEEDS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

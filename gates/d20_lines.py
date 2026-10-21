"""D20: the named protocol lines of the gate schedule instances, from their timing tables only. Committed before it runs.

Sessions 754312389 (the D18/D20 gate instance) and 732592105 (the D15/D17 instance, reported for comparison). Columns
read: start_time, stop_time, orientation, temporal_frequency (never spikes). f_max = 2 Hz, K = 5, alpha = 0.01.
Reported per session: the named list (timing lines united with D17's k f_base, m TF), every signal's lines, and whether
a named line lies within W of 9/2 f_base and of 11/2 f_base (the D19 excess). Reported only; no pass rule.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import negatives as Ng  # noqa: E402

GATE = "D20.lines"


def main():
    out = {"gate": GATE, "sessions": {}}
    for s in ("session_754312389", "session_732592105"):
        sc = Ng.schedule(s if s != "session_732592105" else None)
        r = Ng.named_lines_d20(sc, 2.0, full=True)
        fb, L, W = sc["f_base"], r["lines"], r["W"]
        harm = np.arange(1, int(2.0 / fb) + 1) * fb
        new = [x for x in r["timing_lines"] if np.min(np.abs(np.asarray(r["declared"]) - x)) > W]
        out["sessions"][s] = dict(
            f_base=fb, W=W, threshold=r["threshold"], M=r["M"], J=r["J"], skipped=r["skipped"],
            n_named=int(L.size), n_declared=len(r["declared"]), n_timing=len(r["timing_lines"]),
            new_vs_D17=[dict(f=x, in_f_base_units=x / fb) for x in new],
            off_f_base_harmonics=sum(np.min(np.abs(harm - x)) > W for x in r["timing_lines"]),
            covers_9_2=bool(np.min(np.abs(L - 4.5 * fb)) <= W), covers_11_2=bool(np.min(np.abs(L - 5.5 * fb)) <= W),
            per_signal={k: v for k, v in r["per_signal"].items()})
        o = out["sessions"][s]
        print(s, "named", o["n_named"], "new vs D17", len(new), [round(d["in_f_base_units"], 3) for d in o["new_vs_D17"]][:40],
              "9/2", o["covers_9_2"], "11/2", o["covers_11_2"], flush=True)
    print(C.write_result(GATE, out))


if __name__ == "__main__":
    main()

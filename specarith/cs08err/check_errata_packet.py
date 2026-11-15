#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check the CS08 errata packet (ERRATA_CS08.md, AUTHOR_NOTE.md) against the records in results/.

  check_errata_packet.py         exit 0 iff every check passes
  check_errata_packet.py --red   exit 0 iff every planted defect is caught (the red path)

Statuses are recomputed from the records, never read from the page:
- a support holds only if its record says so;
- S2-E1 is degenerate by design, so it is not counted;
- S2-E2 and S3-E2 hold only if results/s2_e2.json or results/s3_e2.json exist with holds true;
- the halted stage-1 files in results/stage1_halted/ never count.
ESTABLISHED needs ≥ 2 of 3 supports with S1 among them; anything less is NOT ESTABLISHED (brief B, Step 2).
"""
import copy
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
R = HERE / "results"
ELLS = ("8.0", "12.0", "16.0", "20.0", "30.0")
QUESTION = "Is this a known correction or a convention we have misread?"
E2_WORDS = ("(5.36)", "(202)", "J*", "prime sum", "prime-sum", "b₃", "log⁴")


def _opt(path):
    return json.load(open(path)) if path.exists() else None


def load():
    return dict(
        s1e1=json.load(open(R / "s1_e1_compare.json")),
        s3e1=json.load(open(R / "s3_e1.json")),
        s1e2=json.load(open(R / "s1_e2_compare.json")),
        s2e2=_opt(R / "s2_e2.json"),
        s3e2=_opt(R / "s3_e2.json"),
        st1={e: json.load(open(R / "stage1_halted" / ("s3_e2_%s.json" % e))) for e in ELLS},
        nanloc=json.load(open(R / "stage1_halted" / "nan_locations.json")),
        e1check=json.load(open(R / "e1_check.json")),
        iso=json.load(open(R / "blind_isolation_audit.json")),
        page=(HERE / "ERRATA_CS08.md").read_text(),
        note=(HERE / "AUTHOR_NOTE.md").read_text(),
    )


def supports(d):
    e1 = dict(S1=bool(d["s1e1"]["holds"]), S2=False, S3=bool(d["s3e1"]["summary"]["holds_all"]))
    e2 = dict(S1=bool(d["s1e2"]["holds"]),
              S2=bool(d["s2e2"] and d["s2e2"].get("holds") is True),
              S3=bool(d["s3e2"] and d["s3e2"].get("holds") is True))
    return e1, e2


def label(s):
    k = sum(s.values())
    return ("ESTABLISHED (%d/3)" % k) if (k >= 2 and s["S1"]) else ("NOT ESTABLISHED (Supported %d/3)" % k)


def heading(page, tag):
    for line in page.splitlines():
        if line.startswith("## %s." % tag):
            return line
    return ""


def note_body(note):
    parts = note.split("\n---\n")
    return parts[1] if len(parts) >= 3 else ""


def check(d):
    bad = []

    def need(ok, msg):
        if not ok:
            bad.append(msg)

    e1, e2 = supports(d)
    l1, l2 = label(e1), label(e2)
    h1, h2 = heading(d["page"], "E1"), heading(d["page"], "E2")
    need(l1 in h1 and ("NOT" in l1) == ("NOT" in h1), "E1 heading %r does not carry %r" % (h1, l1))
    need(l2 in h2 and ("NOT" in l2) == ("NOT" in h2), "E2 heading %r does not carry %r" % (h2, l2))
    need("Nothing has been sent" in d["page"], "page does not say nothing has been sent")

    # Numbers quoted on the page must be true of the records, as written (no rounding up).
    s1e1, s3 = d["s1e1"], d["s3e1"]["summary"]
    need("3.8e-15" in d["page"] and s1e1["max_rel_corrected"] <= 3.85e-15, "E1 S1 3.8e-15 not supported")
    need("≥ 36%" in d["page"] and s1e1["min_rel_printed"] >= 0.36, "E1 S1 ≥ 36% not supported")
    need("all 18" in d["page"] and s1e1["n"] == 18, "E1 S1 n = 18 not supported")
    need("≥ 0.83" in d["page"] and s3["printed_median_dev_min_1e9"] >= 0.83, "E1 S3 ≥ 0.83 not supported")
    need("6.5e-14" in d["page"] and s3["corrected_max_dev_max_1e9"] <= 6.55e-14, "E1 S3 6.5e-14 not supported")
    need("n = 96" in d["page"] and s3["n"] == 96, "E1 S3 n = 96 not supported")
    rc = [r["rel_corrected"] for r in d["s1e2"]["rows"]]
    rp = [r["rel_printed"] for r in d["s1e2"]["rows"]]
    need("1.3e-12" in d["page"] and max(rc) <= 1.35e-12, "E2 S1 1.3e-12 not supported")
    need("1.8–5.2%" in d["page"] and round(min(rp), 3) == 0.018 and round(max(rp), 3) == 0.052,
         "E2 S1 1.8–5.2% not supported")

    # The halted stage-1 record: the defect and the after-the-fact ℓ = 30 statement.
    st1 = d["st1"]
    need(all(math.isnan(st1[e]["printed_min"]) for e in ELLS), "stage-1 NaN defect not present in the record")
    need(st1["30.0"]["printed_neg_frac"] == 0.0, "ℓ = 30 statement (no finite point meets the clause) not supported")
    nl = d["nanloc"]
    need("%d coincident grid points gave NaN" % nl["nonfinite"] in d["page"] and nl["all_y_eq_a"]
         and nl["nonfinite"] == nl["n_y_eq_a"], "NaN-location statement not supported by nan_locations.json")

    # S2-E2 from the rerun's gate (pueue 6248).
    g = d["s2e2"]
    if g and g.get("verdict") == "FAILED (underpowered)":
        need("S2, zero data: FAILED (underpowered)" in d["page"], "page does not report S2-E2 as FAILED (underpowered)")
        need(g["best_separation"] < 3.0 and not g["zeros_read"] and not g["witness_run"],
             "S2-E2 record inconsistent with an underpowered gate")
        need("1.42 SE" in d["page"] and abs(g["best_separation"] - 1.42) < 0.005, "page's 1.42 SE not supported")
        others = sorted(v for k, v in g["separations"].items() if k != g["best"])
        need("0.32–1.02 SE" in d["page"] and round(others[0], 2) == 0.32 and round(others[-1], 2) == 1.02,
             "page's 0.32–1.02 SE range not supported")

    # S3-E2 as ruled (Will 2026-11-14): FAILED, with the ell = 30 numbers taken from the record.
    r = d["s3e2"]
    if r and r.get("verdict") == "FAILED":
        e = r["ell30"]
        need("S3, positivity: FAILED" in d["page"], "page does not report S3-E2 as FAILED")
        need(not e["clause_met_on_finite_points"] and e["printed_frac_below_threshold"] == 0.0
             and d["st1"]["30.0"]["printed_neg_frac"] == 0.0, "S3-E2 FAILED record disagrees with stage 1 at ℓ = 30")
        need("1.85e-6" in d["page"], "page omits the ℓ = 30 floor")
        need(abs(e["floor"] - 1.85e-6) < 5e-9 and "−1.85e-5" in d["page"], "ℓ = 30 threshold on the page not supported")

    # The E1 check script and the blind agents' isolation.
    ec, iso = d["e1check"], d["iso"]
    need(ec["holds"] and ec["max_rel_corrected"] <= 4.55e-15 and ec["min_rel_printed"] >= 0.055,
         "e1_check.json does not support the page (4.5e-15, ≥ 5.5%)")
    need("4.5e-15" in d["page"] and "≥ 5.5%" in d["page"], "page omits the E1 check numbers")
    need(iso["isolated"] and iso["e1"]["web_calls"] == 0 and not iso["e1"]["paths_outside_own_dir"]
         and iso["e1"]["preprint_or_url_mentions"] == 0, "E1 blind agent isolation not supported by the audit")
    need("no mention of the preprint" in d["page"], "page omits the isolation statement")
    need("not evidence against the plus sign" in d["page"] and d["st1"]["30.0"]["corrected_neg_frac"] == 0.0,
         "ℓ = 30 discrimination statement not supported (corrected form below −floor somewhere)")

    # The note.
    body = note_body(d["note"])
    words = len(body.split())
    need(0 < words <= 150, "note body has %d words (limit 150)" % words)
    lines = [x for x in body.splitlines() if x.strip()]
    need(bool(lines) and lines[-1].strip() == QUESTION, "note does not end with the direct question")
    if "NOT" in l2:
        hits = [w for w in E2_WORDS if w in body]
        need(not hits, "note mentions E2 (%s) while E2 is %s" % (", ".join(hits), l2))
    if "Monteiro" in body:
        need("Primary opened" in d["page"], "note names the preprint but the page does not record its primary as opened")
        need("confirm" in body, "note names the preprint but is not framed as confirming it")
    if "5·10⁻¹⁵" in body:
        need(d["e1check"]["max_rel_corrected"] <= 5e-15, "note's 5·10⁻¹⁵ not supported by e1_check.json")
    if "without the preprint" in body:
        need(d["iso"]["isolated"], "note says the re-derivation was made without the preprint; the audit does not show it")
    need("cs08_e1_check.py" in d["note"] and "script" in body, "note does not carry the E1 check script")
    if "NOT" in l1:
        need("(5.40)" not in body, "note mentions E1 while E1 is %s" % l1)
    else:
        need("(5.40)" in body and "(5.45)" in body, "note omits E1's equation numbers")
    return bad, (l1, l2, words)


def red(d0):
    """Plant one defect per case; every case must make check() fail."""
    cases = []

    def case(name, fn):
        d = copy.deepcopy(d0)
        fn(d)
        if d == d0:   # an inert mutation (its anchor text is gone) would pass silently: count it as missed
            cases.append((name, []))
            print("red %-34s INERT (the planted defect changed nothing)" % name)
            return
        cases.append((name, check(d)[0]))

    case("S3-E1 does not hold", lambda d: d["s3e1"]["summary"].__setitem__("holds_all", False))
    case("S1-E2 does not hold", lambda d: d["s1e2"].__setitem__("holds", False))
    case("S3-E2 record holds (E2 -> 2/3)", lambda d: d.__setitem__("s3e2", {"holds": True}))
    case("E1 S1 printed gap 0.30", lambda d: d["s1e1"].__setitem__("min_rel_printed", 0.30))
    case("E1 S3 median 0.82", lambda d: d["s3e1"]["summary"].__setitem__("printed_median_dev_min_1e9", 0.82))
    case("E2 S1 rel 2e-12", lambda d: d["s1e2"]["rows"][0].__setitem__("rel_corrected", 2e-12))
    case("ℓ = 30 clause met somewhere", lambda d: d["st1"]["30.0"].__setitem__("printed_neg_frac", 0.01))
    case("stage-1 min finite", lambda d: d["st1"]["8.0"].__setitem__("printed_min", -1.0))
    case("NaN count differs", lambda d: d["nanloc"].__setitem__("nonfinite", 29))
    case("E2 heading upgraded", lambda d: d.__setitem__(
        "page", d["page"].replace("NOT ESTABLISHED (Supported 1/3)", "ESTABLISHED (2/3)")))
    case("note mentions E2", lambda d: d.__setitem__(
        "note", d["note"].replace("The attached script", "The sign of the prime sum in (5.36) is also reversed. "
                                  "The attached script")))
    case("note over 150 words", lambda d: d.__setitem__(
        "note", d["note"].replace("The attached script", "word " * 40 + "The attached script")))
    case("note without the question", lambda d: d.__setitem__("note", d["note"].replace(QUESTION, "Thank you.")))
    case("S3-E2 reported not evaluated", lambda d: d.__setitem__(
        "page", d["page"].replace("S3, positivity: FAILED", "S3, positivity: not evaluated")))
    case("S3-E2 record vs stage 1", lambda d: d["s3e2"]["ell30"].__setitem__("printed_frac_below_threshold", 0.02))
    case("preprint named, primary unopened", lambda d: d.__setitem__(
        "page", d["page"].replace("Primary opened", "Primary not opened")))
    case("E1 check fails", lambda d: d["e1check"].__setitem__("holds", False))
    case("E1 blind agent made a web call", lambda d: d["iso"]["e1"].__setitem__("web_calls", 1))
    case("corrected negative at ℓ = 30", lambda d: d["st1"]["30.0"].__setitem__("corrected_neg_frac", 0.01))
    case("note not framed as confirming", lambda d: d.__setitem__("note", d["note"].replace("We confirm", "We note")))
    case("S2-E2 gate reached 3", lambda d: d["s2e2"].__setitem__("best_separation", 3.2))
    case("S2-E2 zeros read", lambda d: d["s2e2"].__setitem__("zeros_read", True))
    case("S2-E2 reported as not evaluated", lambda d: d.__setitem__(
        "page", d["page"].replace("S2, zero data: FAILED (underpowered)", "S2, zero data: not evaluated")))
    case("page claims sent", lambda d: d.__setitem__("page", d["page"].replace("Nothing has been sent", "Sent")))
    missed = [n for n, b in cases if not b]
    for n, b in cases:
        print("red %-34s %s" % (n, "caught: " + b[0] if b else "MISSED"))
    print("red path: %d planted defects, %d missed" % (len(cases), len(missed)))
    return missed


def main():
    d = load()
    bad, (l1, l2, words) = check(d)
    if "--red" in sys.argv[1:]:
        if bad:
            print("red path needs a green baseline; baseline failures:")
            for b in bad:
                print("  " + b)
            return 1
        missed = red(d)
        return 1 if missed else 0
    print("E1: %s | E2: %s | note body %d words" % (l1, l2, words))
    for b in bad:
        print("FAILED CHECK: " + b)
    print("%d failed checks" % len(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

"""Round 59 lattice-sensitive tag (PATTERNS.md A9.5, step 2) over all 111 F22 SHAPE groups.

Structural rule (A9.5). A SHAPE group is tagged "lattice-sensitive: locks on rigid input" iff
  (i)   its cells are positional: the disposition anchor is 'first' or 'zero' (not 'index');
  (ii)  its output, as the function returns it, is computed from those cells -- every F22 SHAPE group satisfies this
        by A9's shape definition (a statistic, rate, matrix or event list built on the anchored grid); the reason
        text and shape lines of the disposition are carried as the evidence;
  (iii) the enclosing function (and what it inherits its grid from) has no average over grid offsets spanning a full
        cell -- A9 disposes such a grid as FP, so SHAPE implies (iii); as a check, the enclosing function's source at
        its blob is scanned for offset-average vocabulary (offset / phase / shift / uniform / random / rng / roll)
        and every hit is listed for the session to read (`scan_hits`); a hit that is a full-cell average would fail
        the build (`REVIEWED_FULL_CELL_AVERAGE`, none).
A fixed sub-spacing stride or a linspace stride is not a phase average; it is written in `note`.
Output: sweep/anchoring/r59/tags.json, read by ledger/build.py (table site_tag).
"""
import ast
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY = "/home/combust/fmexplorer/ARS_legacy_main"
TAG = "lattice-sensitive: locks on rigid input"
SCAN = re.compile(r"\b(offset|offsets|phase|phases|shift|shifts|uniform|random|rng|roll)\b", re.I)
# session reading of every scan hit (A9.5 (iii)), keyed by path#enclosing: why the hit is not an average of the grid
# origin over a full cell. An unreviewed hit fails the run (fail closed); a reviewed full-cell average would go in
# REVIEWED_FULL_CELL_AVERAGE and untag the group (none found).
REVIEWED_FULL_CELL_AVERAGE = {}
_SURR = "rng.uniform draws within-window surrogate events (a null for the per-window statistic), not a grid origin"
SCAN_REVIEW = {
    "approximability/panel_B_farey.py#window_gate": "'uniform' is docstring / comment text (uniform local density)",
    "approximability/panel_B_spectral.py#spectral_sigma2": "averages over the Hamiltonian's phason phi (three "
        "different spectra), not over the grid origin; each spectrum's windows start at its first level (axes)",
    "arsrh/scout4_peak_estimator.py#<module>": "comment text about sub-bin phase attenuation of a periodogram peak; "
        "the count histogram is anchored at 0 on u",
    "arsrh/taskB_falpha.py#sigma2": "'Phase-3' in the docstring (the project phase)",
    "lcap/policy_rederive.py#sigma2_curves": "rng seeds the input sampler (realizations), not the grid origin",
    "lcap/policy_rederive60.py#sigma2_curves": "rng seeds the input sampler (realizations), not the grid origin",
    "phase28/analysis1_spatial_scale_neuropixels.py#per_unit_binned_spikes": "'offset' is a column offset when "
        "stacking per-trial bin blocks into one matrix, not a grid shift",
    "phase28/pilot_bins.py#main": "column offset when stacking bin blocks; 'Phase' in print text",
    "phase31b/allen_per_window_padic.py#analyze": _SURR,
    "phase31b/allen_per_window_remaining6.py#analyze": _SURR,
    "phase31b/allen_per_window_sst_replication.py#analyze": _SURR,
    "phase31b/kuramoto_per_window_padic.py#main": _SURR,
    "phase31b/monkey1_spont_10window_p7.py#main": _SURR,
    "phase31b/p7_per_window_stationarity.py#main": "'Phase 31b' in print text",
    "phase31b/pvc11_per_window_padic_all.py#main": _SURR,
    "phase32b/per_cell_decomposition.py#per_cell_per_window_p7": _SURR,
    "phase38/reliability_ledger.py#_cell": _SURR,
    "universality.py#number_variance": "'Random Matrices' in a literature citation",
}


def fn_source(blob, name):
    src = subprocess.run(["git", "-C", LEGACY, "cat-file", "-p", blob], capture_output=True, text=True,
                         check=True).stdout
    if name in ("<module>", ""):
        return src
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    segs = [ast.get_source_segment(src, n) for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name]
    return "\n".join(s for s in segs if s) or src


def stride_note(reason):
    r = reason
    if re.search(r"arange\([^)]*,\s*0\.25\)", r):
        return "sliding windows at a fixed stride of 0.25 spacing from the first event (4 phases, not a full-cell average)"
    if re.search(r"arange\([^)]*,\s*0\.5\)", r):
        return "sliding windows at a fixed stride of 0.5 spacing from the first event (2 phases, not a full-cell average)"
    if "max(0.1 L, 1)" in r:
        return "sliding windows at stride max(0.1 L, 1): unit stride from the first event for L <= 10 (one phase)"
    if "linspace" in r and ("window" in r or "origins" in r):
        return "window starts on a linspace between data ends: a data-dependent stride (phase set depends on the span)"
    if "8 per spacing" in r or "per_spacing grid" in r or "as phase6 measure" in r:
        return "S(x) sampled on a fixed grid from the first unfolded zero at 8 points per spacing (8 phases of one origin)"
    return ""


def main():
    rows = [json.loads(l) for l in open(HERE / "dispositions_F22.jsonl")]
    shape = [r for r in rows if r["disposition"] == "SHAPE"]
    assert len(shape) == 111, len(shape)
    out = {}
    for r in shape:
        sid = f"F22:{r['path']}:{r['blob']}#{r['enclosing']}"
        src = fn_source(r["blob"], r["enclosing"])
        hits = sorted({m.group(0).lower() for m in SCAN.finditer(src)})
        hit_lines = [l.strip()[:140] for l in src.splitlines() if SCAN.search(l)][:12]
        c1 = r["anchor"] in ("first", "zero")
        c2 = True
        key = f"{r['path']}#{r['enclosing']}"
        if hits and key not in SCAN_REVIEW:
            raise SystemExit(f"REFUSED: unreviewed offset-average vocabulary in {sid}: {hits}")
        c3 = key not in REVIEWED_FULL_CELL_AVERAGE
        tagged = c1 and c2 and c3
        note = stride_note(r["reason"])
        if not c1:
            note = ("index anchor: block k holds events k*m ... (k+1)*m - 1; the cells are event-index blocks with no "
                    "positional phase, so there is no lattice phase to lock to (not tagged; a reading for Will)")
        out[sid] = dict(tagged=tagged, tag=TAG if tagged else None, anchor=r["anchor"], on_main=r["on_main"],
                        test=r["test"], clauses=dict(i_positional=c1, ii_output_from_cells=c2,
                                                     iii_no_full_cell_average=c3),
                        evidence=f"dispositions_F22.jsonl shape_lines {r['shape_lines']}: {r['reason']}",
                        note=note, scan_hits=hits, scan_lines=hit_lines,
                        scan_review=SCAN_REVIEW.get(key) if hits else None)
    (HERE / "r59").mkdir(exist_ok=True)
    (HERE / "r59/tags.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    n_t = sum(v["tagged"] for v in out.values())
    print(f"SHAPE groups {len(out)}: tagged {n_t}, not tagged {len(out) - n_t}; with scan hits "
          f"{sum(bool(v['scan_hits']) for v in out.values())}")
    for sid, v in sorted(out.items()):
        if v["scan_hits"]:
            print(sid, v["scan_hits"], "|", " || ".join(v["scan_lines"][:6]))


if __name__ == "__main__":
    main()

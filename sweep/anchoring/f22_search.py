"""F22 (anchoring / origin) site search -- round 56 sibling sweep. Committed BEFORE its first run.

Same universe, files, exclusions and keying as sweep/site_signatures.py (Task 0b step 2c), with one change: the
universe is the FROZEN set of branch tips recorded in sweep/sites.meta.json when the 0b search ran, not the
current refs, so F22 is searched over exactly the code the other families were. Hits are keyed by (blob, line).

The signatures are recall-oriented PCREs for gridded or windowed statistics whose grid origin may be tied to the
data (PATTERNS.md A9). They decide nothing: each hit is disposed by reading.

RECALL WITNESS (A9). Independent censuses that the search must satisfy, or it refuses:
  (a) the one legacy-recorded window-origin defect (classified.jsonl f7e58d6c18, absolute_vs_relative_time_origin,
      code signature 'window edges np.linspace(0, T, n_win+1) applied to spike times offset by T_transient'):
      every .py file it fixed must be among the hit paths at some tip;
  (b) the ledger's traced function deps (ledger/ledger.db, written before F22 existed) whose function name is a
      windowed-count estimator (name matches sigma2 | number_variance | fano | variance_in | longrange_stats):
      every such path must be among the hit paths.
  Witness (b) partly overlaps signature S22h (def names); the paths whose def name S22h does not match
  (longrange_stats, variance_in_arcs) are the informative part, and the output records which signature caught
  each witness path.

Output: sweep/anchoring/sites_F22.tsv, sweep/anchoring/sites_F22.meta.json.
Usage: /home/combust/fmexplorer/bin/python3 sweep/anchoring/f22_search.py
"""
import collections
import json
import re
import sqlite3
import subprocess
from pathlib import Path

LEGACY = Path("/home/combust/fmexplorer/criticality_tool")
HERE = Path(__file__).resolve().parent
SWEEP = HERE.parent
ROOT = SWEEP.parent
EXCLUDE = (":(exclude)*archive_v1grid/*", ":(exclude).claude/*")

POS = (r"(t|ts|tt|times?|t_\w+|\w*_times?|spikes?\w*|spk\w*|events?\w*|ev|evs|x|xs|x_\w+|pos\w*|levels?\w*|"
       r"eig\w*|zeros?\w*|gammas?\w*|heights?\w*|u|unf\w*|onsets?\w*|peaks?\w*|angles?\w*|phases?\w*)")
SIGS_F22 = {
    "S22a_floor_div": r"\bfloor\([^\n]*/",
    "S22b_floordiv_offset": r"\(\s*[^()\n]*-[^()\n]*\)\s*//",
    "S22c_int_cast_offset_div": r"(\(\s*[^()\n]*-[^()\n]*\)\s*/[^\n]*\.astype\(\s*(int|np\.int)|\bint\(\s*\(\s*[^()\n]*-[^()\n]*\)\s*/)",
    "S22d_bincount": r"np\.bincount\(",
    "S22e_hist_positions": r"np\.histogram\(\s*" + POS + r"\s*[,\)]",
    "S22f_grid_from_data_start": r"np\.(arange|linspace)\(\s*[^,()\n]*(\[0\]|\.min\(\)|\bmin\(|_min\b|\bt0\b|\bx0\b|"
                                 r"\bt_start\w*|\bt_first\w*|\bstart\b)",
    "S22g_grid_from_zero_to_span": r"np\.(arange|linspace)\(\s*0(\.0)?\s*,\s*(T\b|T_\w+|t_?max\w*|t_?end\w*|dur\w*|"
                                   r"duration\w*|span\w*|[\w\.]+\[-1\]|[\w\.]+\.max\(\)|max\()",
    "S22h_window_stat_defs": r"(?i)def \w*(number_variance|sigma_?2|fano|count_?var\w*|counts?_in\w*|window_?counts?|"
                             r"block_?sums?|pair_?sums?|binned_?counts?|spike_?counts?|count_?stat\w*|rate_in_window|"
                             r"n_in_window|count_?cumulant\w*|windowed_\w*)\w*\s*\(",
    "S22i_block_reshape": r"\.reshape\(\s*(-1\s*,\s*\w+|\w+\s*,\s*-1)\s*\)\s*\.(sum|mean|var)\(",
    "S22j_stride_window_loop": r"for\s+\w+\s+in\s+range\(\s*(0\s*,\s*)?[^)\n]*,\s*(L|W|w|win\w*|step\w*|stride\w*|"
                               r"block\w*|width\w*|hop\w*)\s*\)",
    "S22k_searchsorted_window": r"searchsorted\([^)\n]*\+\s*(L|W|w|win\w*|width\w*|ell|length\w*|Lw|L_\w+)\b",
    # A9.1 (2026-10-18, after the first search, before any disposition): S22a-k missed recall witness (a),
    # phase31b/kuramoto_per_window_padic.py, whose windows are `t_w0 = w * win_dur` plus a boolean mask. Signatures
    # are only ADDED; the witness must now be met.
    "S22l_window_start_multiple": r"=\s*\(?\s*(w|k|i|j|b|idx|iw|win\w*|seg\w*|blk|block\w*)\s*\)?\s*\*\s*"
                                  r"(\w*win\w*|\w*dur\w*|\w*width\w*|L|W|step\w*|block\w*|seg\w*|hop\w*)\b",
    "S22m_window_mask": r"\(\s*[\w\.]+\s*>=\s*[\w\.\[\]]*(w0|_lo|lo\b|start|left|edge|\ba\b|t0)[\w\.\[\]]*\s*\)\s*&\s*"
                        r"\(\s*[\w\.]+\s*<\s*[^)\n]*(w1|_hi|hi\b|end|right|edge|\+)",
}
WITNESS_NAME = re.compile(r"sigma2|number_variance|fano|variance_in|longrange_stats", re.I)


def git(*args):
    return subprocess.run(["git", "-C", str(LEGACY), *args], capture_output=True, text=True)


def recall_witness():
    rec = [json.loads(l) for l in open(SWEEP / "classified.jsonl")]
    a = sorted({p for r in rec if r["hash"].startswith("f7e58d6c18") for p in r.get("files_fixed", [])
                if p.endswith(".py")})
    con = sqlite3.connect(ROOT / "ledger/ledger.db")
    b = sorted({ref.split(":")[0] for (ref,) in con.execute("SELECT DISTINCT ref FROM dep WHERE kind = 'function'")
                if WITNESS_NAME.search(ref.partition(":")[2])})
    return {"a_record_f7e58d6c18": a, "b_ledger_windowed_estimators": b}


def main():
    tips = json.load(open(SWEEP / "sites.meta.json"))["tips"]
    revs = sorted(set(tips.values()))
    hits, blob_of = {}, {}
    for sig, rx in SIGS_F22.items():
        for rev in revs:
            r = git("grep", "-n", "-I", "-P", "-e", rx, rev, "--", "*.py", *EXCLUDE)
            if r.returncode not in (0, 1):
                raise SystemExit(f"git grep failed for {sig} at {rev[:10]}: {r.stderr.strip()}")
            for line in r.stdout.splitlines():
                _, path, lineno, text = line.split(":", 3)
                key = (rev, path)
                if key not in blob_of:
                    blob_of[key] = git("rev-parse", f"{rev}:{path}").stdout.strip()
                k = ("F22", sig, blob_of[key], int(lineno))
                h = hits.setdefault(k, dict(path=path, text=text.strip()[:200], revs=set()))
                h["revs"].add(rev[:10])
    pin = tips["refs/remotes/origin/main"]
    pin_blobs = {}
    rows = sorted(hits.items(), key=lambda kv: (kv[0][1], kv[1]["path"], kv[0][3]))
    with open(HERE / "sites_F22.tsv", "w") as f:
        f.write("family\tsig\tpath\tline\tblob\tn_revs\ton_pin\ttext\n")
        for (fam, sig, blob, lineno), h in rows:
            on_pin = int(pin[:10] in h["revs"])
            f.write(f"{fam}\t{sig}\t{h['path']}\t{lineno}\t{blob[:12]}\t{len(h['revs'])}\t{on_pin}\t"
                    f"{h['text'].replace(chr(9), ' ')}\n")
    paths = {h["path"] for h in hits.values()}
    wit = recall_witness()
    missed = {k: sorted(set(v) - paths) for k, v in wit.items()}
    caught_by = {p: sorted({k[1] for k, h in hits.items() if h["path"] == p}) for v in wit.values() for p in v}
    meta = dict(universe="sweep/sites.meta.json tips (frozen 0b universe)", n_revs=len(revs), n_hits=len(hits),
                n_paths=len(paths), n_paths_specarith=len({p for p in paths if p.startswith("specarith/")}),
                n_hits_on_pin=sum(1 for h in hits.values() if pin[:10] in h["revs"]),
                per_signature=dict(sorted(collections.Counter(k[1] for k in hits).items())),
                recall_witness=wit, recall_witness_caught_by=caught_by, recall_witness_missed=missed)
    (HERE / "sites_F22.meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: meta[k] for k in ("n_revs", "n_hits", "n_paths", "n_paths_specarith", "n_hits_on_pin",
                                            "per_signature", "recall_witness_missed")}, indent=1))
    if any(missed.values()):
        raise SystemExit("REFUSED: recall witness not met -- " + json.dumps(missed))


if __name__ == "__main__":
    main()

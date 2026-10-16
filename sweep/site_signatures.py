"""Task 0b step 2c — site signatures per family, and the site search. Committed BEFORE its first run.

UNIVERSE: the tip of every legacy branch, local (refs/heads/*) and public (refs/remotes/origin/*), read with
`git grep` (no checkout). A hit is keyed by (blob sha, line number), so a file identical on several branches
counts once; every rev that carries the blob is recorded with it.

FILES: *.py for every signature; F17 signatures also search *.sh. Paths under archive_v1grid/ and
.claude/ are excluded (archived copies and nested worktrees, which the legacy tree walkers were found to
double-count).

A signature is a recall-oriented PCRE: it finds candidate sites. Whether a hit instantiates the family's
defect is decided per hit under the disposition rule in PATTERNS.md, not here.

Output: sweep/sites.tsv (family, sig, path, line, blob, revs, text) and sweep/sites.meta.json.
Usage: /home/combust/fmexplorer/bin/python3 sweep/site_signatures.py
"""
import collections
import json
import subprocess
from pathlib import Path

LEGACY = Path("/home/combust/fmexplorer/criticality_tool")
HERE = Path(__file__).resolve().parent
EXCLUDE = (":(exclude)*archive_v1grid/*", ":(exclude).claude/*")

SIGS = {
    # --- tier A ---------------------------------------------------------------------------------------
    "F01": {
        "S01a_clip_at_zero": r"np\.maximum\(\s*0(\.0)?\s*,",
        "S01b_bounds_0_1": r"bounds\s*=\s*[\(\[]\s*\(?\s*0(\.0)?\s*,\s*1(\.0)?\s*\)",
        "S01c_clip_0_1": r"np\.clip\(\s*[^,]+,\s*0(\.0)?\s*,\s*1(\.0)?\s*\)",
        "S01d_tail_cut_10": r"<\s*10(\.0)?\s*\)\s*\]",
    },
    "F02": {
        "S02a_div_mean_diff": r"/\s*np\.mean\(\s*np\.diff\(",
        "S02b_spacing_div_own_mean": r"\b(sp|s|d|isi|isis|spacings|gaps|iei|ieis|intervals|diffs|ds)\s*/\s*"
                                     r"(np\.mean\(\s*\1\s*\)|\1\.mean\(\))",
        "S02c_unfold_unit_mean": r"\bunfold_unit_mean\b",
        "S02d_global_cv": r"np\.std\(\s*(isi|iei|isis|intervals)\s*\)\s*/\s*np\.mean\(",
    },
    "F03": {
        "S03a_passage_mul": r"\*\s*f_pll\s*-\s*1(\.0)?\b",
        "S03b_passage_div": r"/\s*f_pll\s*-\s*1(\.0)?\b",
        "S03c_band_engine_calls": r"\b(_analytical_passage|joint_q_profile|padic_per_band|padic_amplitude_v4)\s*\(",
    },
    "F04": {
        "S04a_unit_bins": r"floor\(\s*\(?\s*t\w*\s*-\s*t\w*(\.min\(\)|_min\b)",
        "S04b_rf_indicator": r"ramanujan_fourier\([^)]*normalize\s*=\s*False",
        "S04c_fc_ref_one": r"\bfc_ref\s*(:\s*float\s*)?=\s*1(\.0)?\b",
        "S04d_abs_seconds_threshold": r"\b(isi|iei|isis|intervals)\w*\s*<\s*0\.\d+",
        "S04e_fixed_window_const": r"\b(AUDIT_L|L_AUDIT|L_FIXED|WINDOW_S|WIN_S)\s*=\s*\d",
    },
    "F05": {
        "S05a_polyfit": r"np\.polyfit\(",
        "S05b_conductor_count": r"np\.log\(\s*conductor",
        "S05c_unfold_defs": r"def \w*unfold\w*\s*\(",
    },
    "F06": {
        "S06a_min_over_class_list": r"min\(\s*\[\s*\(\s*['\"](Poisson|GOE|GUE)",
        "S06b_argmin_ks_list": r"argmin\(\s*\[\s*ks",
        "S06c_classifier_defs": r"def (_classify|classify_nns|best_fit\w*)\s*\(",
        # AMENDMENT 1 (2026-10-16, after the first search, before any disposition): S06a-c found 7 paths
        # against the 18 files the legacy GATE_CENSUS.md "Duplicate hunt" lists. Signatures are only ADDED,
        # and RECALL_WITNESS below must be satisfied or the search refuses.
        "S06d_poiss_literal": r"['\"]Poiss['\"]",
        "S06e_nns_cdf_triple": r"\bnns_cdf_(poisson|goe|gue)\b",
        "S06f_argmin_over_ks": r"argmin\([^)\n]*\bks",
    },
    "F10": {
        "S10a_diff_sort_concat": r"np\.diff\(\s*np\.sort\(\s*np\.concatenate",
        "S10b_sort_concat": r"=\s*np\.sort\(\s*np\.concatenate\(",
    },
    "F11": {
        "S11a_find_peaks": r"find_peaks\(",
        "S11b_zero_crossings": r"np\.diff\(\s*np\.sign\(",
        "S11c_min_separation": r"\b(MIN_ISI\w*|min_isi\w*|MIN_SEP\w*|min_sep\w*)\s*=",
    },
    "F12": {
        "S12a_stride": r"\[::\s*(len\(|max\(|\w+\s*//)",
        "S12b_jpf_cap": r"\bJPF_CAP\b",
        "S12c_positional_trim": r"\[\s*int\(\s*0\.\d+\s*\*\s*len\(",
        "S12d_parity_split": r"\[(0|1)::2\]",
    },
    "F14": {  # tier A sub-pattern: large-phase float64 exponentials (engine v2's S(f) inherits this)
        "S14a_exp_1j": r"np\.exp\(\s*-?\s*(2(\.0)?\s*\*\s*)?(np\.pi\s*\*\s*)?1j\s*\*",
        "S14b_exp_2j_pi": r"np\.exp\(\s*-?\s*2j\s*\*\s*np\.pi",
        "S14c_exp_1j_2pi": r"np\.exp\(\s*-?\s*1j\s*\*\s*2(\.0)?\s*\*\s*np\.pi",
    },
    "F19": {
        "S19a_eigvalsh": r"eigvalsh\(",
        "S19b_generator_defs": r"(?i)def (gen|make|sample|draw)_?\w*(gue|goe|cue|coe|gse|wigner|hermite)\w*\s*\(",
        "S19c_euler_gamma": r"np\.euler_gamma",
        "S19d_erfc": r"\berfc\(",
        "S19e_gue_surmise_const": r"32(\.0)?\s*/\s*\(?\s*np\.pi\s*\*\*\s*2",
    },
    "F20": {
        "S20a_load_zeros": r"(?i)np\.load\([^)]*zero",
        "S20b_zeta_zeros_const": r"\bZETA_ZEROS\b",
        "S20c_lfunzeros": r"lfunzeros",
    },
    # --- tier B ---------------------------------------------------------------------------------------
    "F08": {
        "S08a_few_draws": r"\b(N_SEEDS|N_SURR\w*|N_NULL\w*|n_seeds|n_surr\w*|n_null\w*|N_DRAWS|n_draws)\s*=\s*\d{1,2}\b",
        "S08b_ks_pvalue_gate": r"kstest\([^)]*\)\.pvalue\s*[<>]",
        "S08c_offset_reseed": r"default_rng\(\s*\w+\s*\+\s*\d{3,}",
    },
    "F09": {
        "S09a_canonical_estimator_defs": r"def (analytical_nns|unfold_unit_mean|_classify|repulsion_integral|"
                                         r"pair_correlation_full|pair_correlation|number_variance|"
                                         r"spectral_form_factor|compute_nns|fano_curve|brody\w*|wigner\w*|"
                                         r"r_?tilde\w*)\s*\(",
        "S09b_rtilde_constants": r"0\.6026\d|0\.5359\d|0\.5307|0\.5996|0\.6744|0\.38629",
    },
    "F13": {
        "S13a_absolute_sigma": r"absolute_sigma\s*=\s*True",
        "S13b_chi2_dof_rescale": r"max\(\s*1(\.0)?\s*,\s*\w*chi2",
        "S13c_mvn_from_pcov": r"multivariate_normal\(\s*popt",
    },
    "F16": {
        "S16a_status_default": r"\.get\(\s*['\"]status['\"]\s*,\s*['\"]",
        "S16b_bare_verdict_get": r"\.get\(\s*['\"]verdict['\"]\s*\)",
        "S16c_bare_except": r"except\s*(Exception\s*)?:\s*(pass)?\s*$",
    },
    "F17": {
        "S17a_literal_home_var": r"\$HOME/",
        "S17b_literal_home_path": r"/home/combust/",
        "S17c_pipe_then_status": r"\|\s*tail\b[^;\n]*;\s*echo\s+[\"']?\$\?",
        "S17d_pgrep_f": r"pgrep\s+-f",
        "S17e_tree_walk": r"os\.walk\(|\.rglob\(",
    },
}
SHELL_FAMILIES = {"F17"}

# Recall witnesses: an independent legacy census of a family's sites. Every listed path must appear among
# the family's hits, or the search refuses -- a signature set that misses a known site cannot be trusted
# to have found the unknown ones. Source: legacy fe91766 gate_census/GATE_CENSUS.md, "Duplicate hunt".
RECALL_WITNESS = {
    "F06": ["run_lmfdb_family.py", "run_controls.py", "run_fungal_nns.py", "run_mertens_liouville.py",
            "run_eeg_full.py", "run_lmfdb_postprocess.py", "run_dirichlet_family.py",
            "run_zeta_height_convergence.py", "run_phase5.py", "run_eeg_depth.py", "run_phase4.py",
            "run_analytical_nns.py", "run_earthquake_nns.py", "run_lmfdb_extend.py", "run_per_pll_nns.py",
            "universality.py", "run_lmfdb_edge.py", "verify/tier1_lfunction_guard.py",
            "arithmetic_toolkit.py"],
}


def git(*args):
    return subprocess.run(["git", "-C", str(LEGACY), *args], capture_output=True, text=True)


def main():
    tips = {}
    for ref in git("for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin").stdout.split():
        if ref.endswith("/HEAD"):
            continue
        tips[ref] = git("rev-parse", ref).stdout.strip()
    revs = sorted(set(tips.values()))
    hits = {}  # (fam, sig, blob, line) -> dict
    blob_of = {}
    for fam, sigs in SIGS.items():
        globs = ["*.py", "*.sh"] if fam in SHELL_FAMILIES else ["*.py"]
        for sig, rx in sigs.items():
            for rev in revs:
                r = git("grep", "-n", "-I", "-P", "-e", rx, rev, "--", *globs, *EXCLUDE)
                if r.returncode not in (0, 1):
                    raise SystemExit(f"git grep failed for {sig} at {rev[:10]}: {r.stderr.strip()}")
                for line in r.stdout.splitlines():
                    _, path, lineno, text = line.split(":", 3)
                    key = (rev, path)
                    if key not in blob_of:
                        blob_of[key] = git("rev-parse", f"{rev}:{path}").stdout.strip()
                    k = (fam, sig, blob_of[key], int(lineno))
                    h = hits.setdefault(k, dict(path=path, text=text.strip()[:200], revs=set()))
                    h["revs"].add(rev[:10])
    rows = sorted(hits.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[1]["path"], kv[0][3]))
    with open(HERE / "sites.tsv", "w") as f:
        f.write("family\tsig\tpath\tline\tblob\tn_revs\ttext\n")
        for (fam, sig, blob, lineno), h in rows:
            f.write(f"{fam}\t{sig}\t{h['path']}\t{lineno}\t{blob[:12]}\t{len(h['revs'])}\t"
                    f"{h['text'].replace(chr(9), ' ')}\n")
    per_sig = collections.Counter((k[0], k[1]) for k in hits)
    per_path = collections.Counter((k[0], h["path"]) for k, h in hits.items())
    meta = dict(tips=tips, n_revs=len(revs), n_hits=len(hits),
                per_signature={f"{a}/{b}": n for (a, b), n in sorted(per_sig.items())},
                distinct_paths_per_family=dict(sorted(collections.Counter(a for a, _ in per_path).items())))
    missed = {fam: sorted(set(paths) - {h["path"] for k, h in hits.items() if k[0] == fam})
              for fam, paths in RECALL_WITNESS.items()}
    meta["recall_witness_missed"] = missed
    (HERE / "sites.meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: meta[k] for k in ("n_revs", "n_hits", "distinct_paths_per_family",
                                            "recall_witness_missed")}, indent=1))
    if any(missed.values()):
        raise SystemExit("REFUSED: recall witness not met -- " + json.dumps(missed))


if __name__ == "__main__":
    main()

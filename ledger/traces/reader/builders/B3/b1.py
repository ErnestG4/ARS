R = "READER"
EXT_OB = ["function", "$HOME/fmexplorer/brocot/phase3/partial_prediction.py:order_bound",
          "EXTERNAL: imported from the brocot repo via sys.path, not present at the pin", R]
GRAPH = ["data", "$HOME/fmexplorer/brocot/resources/landscape_graph_16mix.json.gz",
         "EXTERNAL input (shipped landscape graph, n_ops=16), outside the pin", R]
BAR = ["threshold", "reachable.py:Bar.score", "bar scoring (range-checked threshold)", R]
CMP = ["function", "verdictlattice.py:compose", "verdict head from EXISTENCE arms", R]

C = []
C.append(dict(
    id="FUSION_DENSITY_EARNS_DIMENSION", trace_status="TRACED",
    verdict_statistic=("Two results. (1) EARNS_A_DIMENSION = compose() over bars on the per-node pairwise "
                       "'fuse' fraction (nf/nt over enabled-operator pairs): B1a distinct values >= 50, B1b top-share "
                       "<= 0.60, B2 max |Spearman| vs bright/dense/odd/tonal/crit <= 0.60, B3 median within-family "
                       "IQR / global IQR >= 0.30, B4 share of nodes beating < 20 Hz (MECH). (2) asymmetric corollary "
                       "4784/4784 = n_agree/n_checks of predicate p<=2B(I1) & q<=2B(I2) vs exact enumeration over "
                       "299 ratios (p,q<=22) x 4x4 index grid."),
    deps=[["script", "cross_substrate/brocot_map_dimension.py", "writes cross_substrate/brocot_map_dimension.json (verdict EARNS_A_DIMENSION)", R],
          ["function", "cross_substrate/brocot_map_dimension.py:walk", "Stern-Brocot path -> ratio", R],
          ["function", "cross_substrate/brocot_map_dimension.py:pair_gap", "per-pair horizon status and gap", R],
          ["function", "cross_substrate/brocot_map_dimension.py:iqr", "B3 statistic", R],
          EXT_OB, GRAPH, BAR, CMP,
          ["data", "cross_substrate/brocot_map_dimension.json", "banked verdict", R],
          ["script", "cross_substrate/brocot_asymmetric_horizon.py", "writes brocot_asymmetric_horizon.json: n_checks 4784, n_agree 4784, ASYMMETRIC_COROLLARY_VERIFIED", R],
          ["function", "cross_substrate/brocot_asymmetric_horizon.py:truth", "exact enumeration of a*r1+b*r2=0 in the box", R],
          ["function", "cross_substrate/brocot_asymmetric_horizon.py:predicted", "the asymmetric predicate", R],
          ["function", "cross_substrate/brocot_asymmetric_horizon.py:witness", "sufficiency witness (1250/1250)", R],
          ["data", "cross_substrate/brocot_asymmetric_horizon.json", "4784/4784", R]],
    flags=[],
    note=("FM-synthesis arithmetic on the shipped landscape graph; no spike-spacing engine on the path, so none of the "
          "five flags applies. order_bound and the landscape graph are external (brocot repo), not at the pin. The "
          "4784/4784 comes from brocot_asymmetric_horizon.py, which the claim's cites do not name.")))

C.append(dict(
    id="COHERENCESUGGEST_WRONG_IN_PRACTICE", trace_status="TRACED",
    verdict_statistic=("CRITERION_WRONG_IN_PRACTICE (code label; prose drops 'CRITERION_'): fraction of enumerated "
                       "shared-prefix extension candidates (bases = all L/R paths of length 1-5, tails 1..maxExtra) that "
                       "fail the asymmetric reachability predicate at I_base=I_ext=I. Headline 97.5% = rate at I=0.9, "
                       "maxExtra=3 (S1 bar 0.10); '100%' end = near-unity stratum [0.7,1.4] (99.7-100%), reported not scored."),
    deps=[["script", "cross_substrate/brocot_suggest_census.py", "writes cross_substrate/brocot_suggest_census.json", R],
          ["function", "cross_substrate/brocot_suggest_census.py:walk", "", R],
          ["function", "cross_substrate/brocot_suggest_census.py:paths", "the engine's candidate construction re-implemented in Python", R],
          ["function", "cross_substrate/brocot_suggest_census.py:reachable", "p<=2B(I_base) and q<=2B(I_ext)", R],
          EXT_OB, BAR, CMP,
          ["data", "cross_substrate/brocot_suggest_census.json", "rate_at_I09_mx3 = 0.9753", R],
          ["data", "threadledger.py", "LANDED row note: 97.5% pool, near-unity 99.7-100%", R]],
    flags=[],
    note=("Census of the candidate POOL (re-implemented enumeration), not CoherenceSuggest.h itself (C++ source is "
          "outside the pin) and not the topN shown; the script says a pool rate is an upper bound. Rates range "
          "94.1-97.5% over the 12 (I, maxExtra) cells; '97.5-100%' quotes the I=0.9 cell plus the near-unity stratum.")))

C.append(dict(
    id="COHERENCE_RANKING_ORDER_DEPENDENT", trace_status="TRACED",
    verdict_statistic=("(a) ORDER_DEPENDENT_NO_CONVENTION_DETECTED = amendment-1(ii) relabel of the sealed head "
                       "COLUMN_IS_CONDITIONED_ON_ROUTING: W1 swap-sensitive share n_sens/n_pairs = 69097/1140006 = 0.0606 "
                       "(bar 0.05) and W3 median |fusion-density change| met, W2 |alignment-0.5| not met. "
                       "(b) RANKING_PARTLY_DEPENDS_ON_EXACT_COINCIDENCE = verdict_amended (amendment 2, jurisdiction arm "
                       "re-roled as EXISTENCE) where C2 exact_share_of_shared = 0.649 of topN shared energy from a Python "
                       "re-implementation of Coherence.h::score; the sealed-role head is RANKING_DOES_NOT_DEPEND_ON_EXACT_COINCIDENCE."),
    deps=[["script", "cross_substrate/brocot_index_routing.py", "writes brocot_index_routing.json (verdict + verdict_amended)", R],
          ["function", "cross_substrate/brocot_index_routing.py:walk", "", R],
          ["script", "cross_substrate/brocot_suggest_score_census.py", "writes brocot_suggest_score_census.json (n_cases 300, seed 20260825)", R],
          ["function", "cross_substrate/brocot_suggest_score_census.py:score", "re-implementation of Coherence.h::score with exactness split, 12-cent bins", R],
          ["function", "cross_substrate/brocot_suggest_score_census.py:reachable_any", "", R],
          ["function", "cross_substrate/brocot_suggest_score_census.py:tails", "", R],
          EXT_OB, GRAPH, BAR, CMP,
          ["data", "cross_substrate/brocot_index_routing.json", "swap_sensitive_share 0.0606", R],
          ["data", "cross_substrate/brocot_suggest_score_census.json", "exact_share_of_shared 0.649", R]],
    flags=[],
    note=("Prose says '6.1% of unequal-index pairs'; code denominator is ALL scored enabled pairs (n_pairs = 1,140,006, "
          "brocot_index_routing.py:179 w1 = n_sens / n_pairs), equal-index pairs included; over unequal-index pairs "
          "(n_unequal_index 1,121,650) the share would be 6.16%. Both quoted labels are amended heads, not the sealed "
          "lattice heads, which the scripts also print.")))

C.append(dict(
    id="TRUNCATED_BUTTERFLY_NOT_SHIPPABLE", trace_status="PARTIAL",
    verdict_statistic=("Code verdict is MAP_TRACKS_THE_TRUNCATION (compose over H1 matched-minus-mismatched |rho| gap, "
                       "H4 matched |rho| floor 0.05, H2 shuffled-field null, H3) on 4000 sampled nodes, primary field crit. "
                       "'weak/one-field, not shippable' is a judgement in threadledger.py (note 'WEAK AND ONE-FIELD. "
                       "matched-mismatched +0.0434 on crit'), not a code verdict."),
    deps=[["script", "cross_substrate/brocot_truncated_butterfly.py", "writes brocot_truncated_butterfly.json (verdict MAP_TRACKS_THE_TRUNCATION)", R],
          ["function", "cross_substrate/brocot_truncated_butterfly.py:prom", "prominence (q<=60 cap)", R],
          ["function", "cross_substrate/brocot_truncated_butterfly.py:parent", "", R],
          ["function", "cross_substrate/brocot_truncated_butterfly.py:rho", "Spearman", R],
          GRAPH, BAR, CMP,
          ["data", "threadledger.py", "row note at threadledger.py:237 'WEAK AND ONE-FIELD'", R]],
    flags=[],
    note=("Prose-vs-code: the banked head is the positive MAP_TRACKS_THE_TRUNCATION; 'not shippable' is the ledger's "
          "reading of a +0.0434 effect on one field. No code computes shippability.")))

C.append(dict(
    id="REACHABILITY_FILTER_INAUDIBLE", trace_status="TRACED",
    verdict_statistic=("FILTER_OPTIMISES_AN_INAUDIBLE_PROPERTY = fails-head of compose over F1 mean Jaccard(shipped vs "
                       "filtered topN), F2 audible coincidences per suggestion filtered minus shipped (bar 0.10), F3 "
                       "brute-force agreement. +2.1% = audible_gain at margin 0 dB, sigma_scale 1.0 (ERB); +19.9% = the "
                       "sweep cell margin 0 dB, sigma_scale 0.4 (ERB/2.5): 0.334 - 0.135."),
    deps=[["script", "cross_substrate/brocot_filter_worth_it.py", "writes brocot_filter_worth_it.json (n_cases 220, seed 20260826)", R],
          ["function", "cross_substrate/brocot_filter_worth_it.py:score", "Coherence.h score re-implementation", R],
          ["function", "cross_substrate/brocot_filter_worth_it.py:reach", "", R],
          ["function", "cross_substrate/brocot_filter_worth_it.py:reach_brute", "", R],
          ["function", "cross_substrate/brocot_filter_worth_it.py:erb_w", "Glasberg-Moore ERB", R],
          ["function", "cross_substrate/brocot_filter_worth_it.py:pair_audible", "relative masking per pair (pair's own 2-op lattice only)", R],
          ["function", "modelparams.py:Model.seal", "instrument params TESTED/DECLARED", R],
          GRAPH, BAR, CMP,
          ["data", "cross_substrate/brocot_filter_worth_it.json", "audible_gain 0.0208; sweep margin=0,sigma=0.4 gain 0.199", R],
          ["data", "cross_substrate/brocot_filter_worth_it_regraph.json", "later regraph: audible_gain 0.0155 (pinned graph)", R]],
    flags=[],
    note=("The regraph artifact (written by the criterion_scope scripts) gives audible_gain 0.0155, not 0.021; the "
          "prose quotes the original artifact. 'the C++ change did not ship' is not a code fact at the pin.")))

C.append(dict(
    id="EPS_HORIZON_OVERSTATES_AUDIBILITY", trace_status="TRACED",
    verdict_statistic=("EPS_HORIZON_OVERSTATES_AUDIBILITY: of n_below_horizon = 13 ratios in [7/10, 7/5] at I=0.9, "
                       "regions_surviving_at_40db = 3 whose strongest witness coincidence clears a -40 dB floor relative to the reference."),
    deps=[["script", "cross_substrate/brocot_audible_horizon.py", "writes brocot_audible_horizon.json", R],
          ["function", "cross_substrate/brocot_audible_horizon.py:strongest", "", R],
          ["function", "cross_substrate/brocot_audible_horizon.py:witness_level", "witness coincidence level in dB", R],
          EXT_OB, BAR, CMP,
          ["data", "cross_substrate/brocot_audible_horizon.json", "13 -> 3", R]],
    flags=[], note="Chosen dB floor (40) is a declared parameter; superseded by the masking criterion (MASKING_DERIVED_HORIZON)."))

C.append(dict(
    id="MASKING_DERIVED_HORIZON", trace_status="TRACED",
    verdict_statistic=("MASKING_GIVES_A_DERIVED_HORIZON: count of the 13 below-horizon ratios at I=0.9 whose witness "
                       "coincidence clears Glasberg-Moore relative masking at 0 dB margin (bar <= 12), plus margin-swing "
                       "stability and width_sensitivity table. Code count at I=0.9 is 1 of 13 (the survivor is alpha=1); "
                       "'zero of the 12 non-degenerate' is Amendment 2 in the docstring excluding alpha=1."),
    deps=[["script", "cross_substrate/brocot_masked_horizon.py", "writes brocot_masked_horizon.json", R],
          ["function", "cross_substrate/brocot_masked_horizon.py:erb_w", "", R],
          ["function", "cross_substrate/brocot_masked_horizon.py:lattice", "2-op sideband lattice", R],
          ["function", "cross_substrate/brocot_masked_horizon.py:audible", "Gaussian sigma=ERB*width_scale masking test", R],
          ["function", "cross_substrate/brocot_masked_horizon.py:witness_audible", "", R],
          ["function", "reachable.py:edge_probe", "", R],
          EXT_OB, BAR, CMP,
          ["data", "cross_substrate/brocot_masked_horizon.json", "bars: 'audible ratios at 0 dB margin' value 1 of 13", R]],
    flags=[],
    note=("The corrected headline (0/12) is a re-reading of the banked count (1/13, the one survivor alpha=1) stated in "
          "the docstring at brocot_masked_horizon.py:100-118; the code does not exclude alpha=1, so the banked number "
          "is 1/13. Consistent, but the 0/12 itself is not a code output.")))

C.append(dict(
    id="CUE_IS_PRESENT_THROUGHOUT", trace_status="TRACED",
    verdict_statistic=("CUE_IS_PRESENT_THROUGHOUT = fails-head of compose (holds ABSENCE_IS_A_DELIVERY_FLOOR): per "
                       "non-degenerate ratio, beat-band SNR (dB) of the rendered FM tone at the witness beat frequency, at "
                       "render floors 1e-4/1e-6/1e-9 x float64/int16; presence = SNR above 6 dB. Range 21-101 dB across rows."),
    deps=[["script", "cross_substrate/brocot_cue_presence.py", "writes brocot_cue_presence.json", R],
          ["function", "cross_substrate/brocot_cue_presence.py:partials", "", R],
          ["function", "cross_substrate/brocot_cue_presence.py:render", "", R],
          ["function", "cross_substrate/brocot_cue_presence.py:cue_snr", "beat-band SNR", R],
          ["function", "cross_substrate/brocot_cue_presence.py:witness_beat", "", R],
          ["function", "cross_substrate/brocot_cue_presence.py:present", "", R],
          BAR, CMP, ["data", "cross_substrate/brocot_cue_presence.json", "rows[*] SNR per floor", R]],
    flags=[], note="The 97-vs-34 correlation demoted 'to unexplained' is a reading; no code computes that demotion."))

C.append(dict(
    id="SKIP_STRUCTURE_REAL_MECHANISM_UNRESOLVED", trace_status="TRACED",
    verdict_statistic=("SKIP_STRUCTURE_IS_REAL_MECHANISM_UNRESOLVED = verdict_amended (amendments 1-2); sealed head is "
                       "SKIPS_TRACK_SALIENCE. Statistic: |Spearman rho| of modulation-spectrum concentration (9 configs: "
                       "participation_ratio/gini/top_band_share x 0.5/1/2 Hz) vs listener answer rate; S1 >= 0.60, S2 "
                       "concentration minus total-energy |rho| >= 0.20 (rival), S3 bootstrap CI. Pre-registrable "
                       "participation_ratio|1.0 rho = 0.418 misses 0.60; selected max 0.749 clears; energy rival 0.621 also clears S1."),
    deps=[["script", "cross_substrate/brocot_cue_salience.py", "writes brocot_cue_salience.json", R],
          ["function", "cross_substrate/brocot_cue_salience.py:render", "", R],
          ["function", "cross_substrate/brocot_cue_salience.py:diffspec", "", R],
          ["function", "cross_substrate/brocot_cue_salience.py:concentration", "", R],
          ["function", "cross_substrate/brocot_cue_salience.py:rho", "Spearman vs answer rate", R],
          ["data", "listener answer rates (Stage B trials)", "input; produced by cross_substrate/brocot_stageb_* scripts", R],
          BAR, CMP, ["data", "cross_substrate/brocot_cue_salience.json", "preregistrable_rho 0.418, energy_best 0.621", R]],
    flags=[], note="Quoted label is the amended head; the sealed lattice head (SKIPS_TRACK_SALIENCE) is also banked."))

C.append(dict(
    id="BROCOT_ADVERSARIAL_REVIEW", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (review of the arc's guards); the one number, '468 flips' -> 234 distinct across 78 ratios, is asymmetric_flips / asymmetric_flip_distinct_ratios",
    deps=[["script", "cross_substrate/brocot_asymmetric_horizon.py", "asymmetric_flips 234 over 78 distinct ratios after the unordered-index-pair dedupe (key on min/max I)", R],
          ["data", "cross_substrate/brocot_asymmetric_horizon.json", "asymmetric_flips 234, asymmetric_flip_distinct_ratios 78", R],
          CMP],
    flags=[], note="Method/discipline statement; the 6x double-count correction is visible in brocot_asymmetric_horizon.py's dedupe comment."))

C.append(dict(
    id="INFRA_RULINGS_AS_CODE", trace_status="NOT_APPLICABLE",
    verdict_statistic="none (guard-module inventory); 'board 25/25' is a count of passing verify scripts at that date",
    deps=[["script", "verify_all.py", "the board runner", R],
          ["script", "threadledger.py", "QUEUED/LANDED/DROPPED rows", R],
          CMP, BAR, ["function", "modelparams.py:swept", "", R]],
    flags=[], note="The board count is date-dependent (later 41/41, 47->54); not recomputed at the pin."))

C.append(dict(
    id="MODELPARAMS_SELECTION_PENALTY", trace_status="TRACED",
    verdict_statistic=("selection_penalty = |max config value| - |prereg config value| returned by modelparams.swept: "
                       "0.749 (participation_ratio|0.5) - 0.418 (participation_ratio|1.0) = +0.331, on the cue_salience rho table."),
    deps=[["function", "modelparams.py:swept", "returns selection_penalty", R],
          ["script", "modelparams.py", "self-test block (modelparams.py:253) calls swept() on the 'real table'", R],
          ["data", "cross_substrate/brocot_cue_salience.json", "rho_candidates (source of the table)", R],
          ["script", "cross_substrate/brocot_cue_salience.py", "computes the nine rhos", R]],
    flags=[],
    note=("The 'real table' in modelparams.py:253-258 is TYPED as 3-decimal literals copied from brocot_cue_salience.json, "
          "not read from the artifact (agrees to rounding: 0.7487 / 0.4176).")))

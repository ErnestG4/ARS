"""H1 reader: write sweep/tierB/H1.jsonl from the dispositions below (one per input group, input order).

Dispositions were made by reading each legacy blob (git cat-file, read-only); on_main comes from
`git rev-parse fe9176617e13:<path>` (dump.py -> meta.json in the reader's scratch dir).
"""
import json, sys

SCR = sys.argv[1]
INP = "/home/combust/fmexplorer/ARSv2/sweep/tierB/input_H1.jsonl"
OUT = "/home/combust/fmexplorer/ARSv2/sweep/tierB/H1.jsonl"
meta = {m["i"]: m for m in json.load(open(f"{SCR}/meta.json"))}


def f08(form=None, n=None, ddof=None, c=None, sided=None, rl=None):
    return {"form": form, "n_draws": n, "ddof": ddof, "threshold": c, "sided": sided, "reading_line": rl}


def fp(reason, conf="high", detail=None, lines=None, encl=None):
    return dict(disposition="FP", reason=reason, shape_lines=lines or [], enclosing=encl,
                record=None, record_ref=None, known_unfixed=False, confidence=conf, detail=detail)


def sh(reason, lines, encl, detail, conf="medium", record="MISSED", ref=None, ku=False):
    return dict(disposition="SHAPE", reason=reason, shape_lines=lines, enclosing=encl,
                record=record, record_ref=ref, known_unfixed=ku, confidence=conf, detail=detail)


F08_NULL = f08()
LRV = ("longrange_verdict reads RIGID_GUE / not-RIGID from z_g=(o-gm)/gs against n_seeds GUE reference draws "
       "(np.std, ddof 0, at |z|<=2.5; cross_substrate/longrange_discriminator.py _ensemble/_judge)")
LRV_NOTE = (" The draw-count defect is not named by any record (9a5e7de20861/be1088ce9e56 changed this band's "
            "sidedness, not its N).")
P31 = ("z=(real-sur.mean())/sur.std() (ddof 0) against {n} rate-matched-uniform surrogates read at z>2; the "
       "surrogate RNG is re-created as default_rng(seed+12345) inside the per-{unit} loop, so every {unit} reuses the "
       "same {n} uniform streams (A7 (d), the 0f1b4e29c288 construction) as well as (a).")
P95 = ("real rep_int_q > np.percentile(surrogates, 95) over {n} surrogate replicates is read as surviving the null at "
       "5% per q-band, but with {n} draws the smallest attainable empirical p is 1/{n1} (A7 (b)); feeds {feeds}.")

R = {}
R[0] = sh(LRV + "; this audit sets n_seeds=8 and prints the GUE/Poisson verdicts as the runtime check (Block B/C). "
          "Older blob; the callee's sidedness at this revision is not shown here." + LRV_NOTE,
          [85, 94, 87], "<module>", f08("z", 8, 0, 2.5, None, 87))
R[1] = sh(LRV + "; this audit sets n_seeds=8 and prints the GUE/Poisson verdicts as the runtime check (Block B/C)."
          + LRV_NOTE, [85, 94, 87], "<module>", f08("z", 8, 0, 2.5, "two", 87))
R[2] = fp("n_seeds=6 is a field in the banked output dict (replicate count of a pooled g(r) deviation); no null "
          "draws, z or p.", "high", F08_NULL)
R[3] = fp("N_SEEDS=40 is the replicate count of a detection-rate (power) sweep at known jitter; not a null, no z or "
          "empirical p (the floor's one-sidedness is F07, b9a2ce15fb5a).", "high", F08_NULL)
R[4] = fp("N_SEEDS=6 replicates of each canonical calibrator are averaged into anchor coordinates (mean/std banked); "
          "no null comparison or significance reading.", "high", F08_NULL)
R[5] = fp("irreversibility() forms z vs 20 shuffled-ISI surrogates (median/np.std ddof 0) but the z is only stored "
          "and printed (L346); no threshold reading exists in the code, so A7 (a) is not instantiated here.",
          "medium", f08("z", 20, 0, None, None, None))
R[6] = sh("apparatus_bracket/apparatus_subtracted_comparison with N_SEEDS=24 per null: zone comes from |z| vs the "
          "bare and injected nulls (np.std ddof 0) read at 2.5; the INDETERMINATE subset count (L101) is read off "
          "that zone.", [42, 62, 64, 75, 76], "_diag", f08("z", 24, 0, 2.5, "two", 76))
R[7] = sh("apparatus_bracket with N_SEEDS=16: each unit's SUBSTRATE_ROBUST/INDETERMINATE/APPARATUS zone is a "
          "two-sided |z|<2.5 reading against 16 null draws (np.std ddof 0); the headline zone distribution and "
          "frac z>2.5 are read from it.", [41, 116, 117, 197, 209], "_unit_record; main",
          f08("z", 16, 0, 2.5, "two", 197))
R[8] = sh(R[7]["reason"], [41, 116, 117, 197, 209], "_unit_record; main", f08("z", 16, 0, 2.5, "two", 197))
R[9] = sh("apparatus_subtracted_comparison reads NULL / APPARATUS_EXPLAINS / RESIDUAL_STRUCTURE from two-sided "
          "|z| vs n_seeds null draws (np.std ddof 0 in _ensemble_axes) at 2.5; apparatus_bracket composes zones "
          "from it (default 24; validate() uses 24 and 20). method_perturbation's n_seeds=6 is a replicate average, "
          "not a null. 18d6291c311e repaired the tau draw in this null, not its draw count.",
          [270, 317, 318, 319, 321, 388, 390], "_ensemble_axes; apparatus_subtracted_comparison; apparatus_bracket",
          f08("z", 24, 0, 2.5, "two", 319))
R[10] = sh(LRV + " with N_SEEDS=12; the GUE-pole concordance (fraction RIGID_GUE in the lowest-ks_gue quartile) is "
           "read from it. Older blob; callee sidedness at this revision not shown." + LRV_NOTE,
           [48, 73, 100, 119], "collect; main", f08("z", 12, 0, 2.5, None, 100))
R[11] = sh(LRV + " with N_SEEDS=12; the GUE-pole concordance (fraction RIGID_GUE in the lowest-ks_gue quartile) is "
           "read from it." + LRV_NOTE, [48, 73, 100, 119], "collect; main", f08("z", 12, 0, 2.5, "two", 100))
R[12] = sh(LRV + " with N_SEEDS=12 after PSTH unfolding; 'GENUINE GUE pole emerged?' counts RIGID_GUE cells. Older "
           "blob; callee sidedness at this revision not shown." + LRV_NOTE, [37, 78, 105], "main",
           f08("z", 12, 0, 2.5, None, 105))
R[13] = sh(LRV + " with N_SEEDS=12 after PSTH unfolding; 'GENUINE GUE pole emerged?' counts RIGID_GUE cells."
           + LRV_NOTE, [37, 78, 105], "main", f08("z", 12, 0, 2.5, "two", 105))
R[14] = sh(LRV + " with N_SEEDS=12; each audited claim's class (GUE class vs MARGINAL_ONLY) is read from the verdict."
           + LRV_NOTE, [28, 36, 40, 47], "_row", f08("z", 12, 0, 2.5, "two", 47))
R[15] = sh("Definition site (older blob): _ensemble banks sd=np.std (ddof 0) of n_seeds reference draws and _judge "
           "reads RIGID_GUE iff o <= gm + 2.5*gs (one-sided at this revision); default n_seeds 16, the in-file pole_sep "
           "validation calls 10." + LRV_NOTE, [156, 217, 225, 294, 295, 298], "_ensemble; _judge; validate_rate_unfold",
           f08("z", 10, 0, 2.5, "one", 225))
R[16] = sh("Definition site: _ensemble banks sd=np.std (ddof 0) of n_seeds reference draws; _judge reads HYPER_RIGID "
           "(z<-2.5) / RIGID_GUE (|z|<=2.5) / above against it; default n_seeds 16, the in-file pole_sep validation "
           "calls 10 and reads decoy_false_rigid from it." + LRV_NOTE,
           [156, 319, 338, 340, 409, 410, 413], "_ensemble; _judge; validate_rate_unfold",
           f08("z", 10, 0, 2.5, "two", 340))
R[17] = sh(LRV + " with N_SEEDS=12 (also via unfolding_sensitivity); _certify counts cells CONFIRMED at the GUE pole "
           "from the verdict." + LRV_NOTE, [48, 93, 94, 110], "main", f08("z", 12, 0, 2.5, "two", 110))
R[18] = sh(LRV + " with N_SEEDS=12 (also via unfolding_sensitivity); _certify counts cells CONFIRMED at the GUE pole "
           "from the verdict. Older blob; callee sidedness at this revision not shown." + LRV_NOTE,
           [48, 93, 94, 110], "main", f08("z", 12, 0, 2.5, None, 110))
R[19] = fp("n_seeds=8 sets calibrator replicates; the a_q floor is the 95th percentile of ~40 pooled no-period peaks "
           "and verdicts compare medians to it. Not a z, and the 5% reading does not need p<1/(N+1). The floor's "
           "calibration defects are F07/F13 (b9a2ce15fb5a, 8273ec5e2447).", "medium", F08_NULL)
R[20] = fp(R[19]["reason"], "medium", F08_NULL)
R[21] = sh(LRV + "; decoy_battery(n_seeds=10) gates 'no false-RIGID' (Poisson and renewal not RIGID) before the unfold "
           "is trusted on real cells. Older blob; callee sidedness at this revision not shown." + LRV_NOTE,
           [116, 124, 126, 127, 129], "decoy_battery", f08("z", 10, 0, 2.5, None, 129))
R[22] = sh(LRV + "; decoy_battery(n_seeds=10) gates 'no false-RIGID' (Poisson and renewal not RIGID) before the unfold "
           "is trusted on real cells." + LRV_NOTE, [116, 124, 126, 127, 129], "decoy_battery",
           f08("z", 10, 0, 2.5, "two", 129))
R[23] = fp("Seeds of a known-answer bias measurement, not a null. The lattice stream (rep, si) is reused across n_seed "
           "cells by design (common random numbers) and is disjoint from the reference stream (7919*si+ns); the SEs "
           "are within-cell.", "medium", F08_NULL)
R[24] = fp("N_SEEDS=24 substrate replicates; partner seeds seed+500 (500..523) are disjoint from 0..23; the z values "
           "are paired delta/SEM, not an observation against null draws.", "high", F08_NULL)
R[25] = fp(R[24]["reason"], "high", F08_NULL)
R[26] = fp("Seal-config dict entry (p3 n_draws=32, extension rule); no computation or null reading in this file.",
           "high", F08_NULL)
R[27] = fp("z(L)=(mean GOE - mean GUE)/sd GUE over 32 draws is a separation-of-means design metric for the L-cap scan, "
           "not one observation read against null draws (its estimand defect is 712cb8391976, F15).", "medium",
           f08(None, 32, 1, 3.0, "one", None))
R[28] = sh("Builds the RIGID band gm +/- 2.5*gs from 40 GUE draws (std ddof 1) and reads each GOE realization in/out "
           "of it (misclassification rate). That is a z vs 40 null draws read at 2.5; the GUE side's own exceedance at "
           "this N is not measured here.", [36, 56, 57, 59], "main", f08("z", 40, 1, 2.5, "two", 59), "low")
R[29] = sh(LRV + "; the verifier calls it with n_seeds=8 and requires a clock to read HYPER_RIGID." + LRV_NOTE,
           [100, 102], "<module>", f08("z", 8, 0, 2.5, "two", 102), "medium")
R[30] = fp("Generates N_SEEDS=3 surrogate replicates per cell and writes their classifications; the p95 survival "
           "reading is made downstream (phase22a/h2_survival.py), not in this file.", "medium", f08(None, 3))
R[31] = fp(R[30]["reason"], "medium", f08(None, 3))
R[32] = fp("N_SEEDS=3 calibrator replicates, modal verdict across seeds; not a null.", "high", F08_NULL)
R[33] = sh(P95.format(n=5, n1=6, feeds="the Pass D PASS / SOFT PASS / FAIL verdict on monkey1_natural_movie "
                      "(n_both>=1 over 30 q-bands)"), [70, 472, 487, 488, 509], "main",
           f08("empirical_p", 5, None, 0.05, "one", 487), "high")
R[34] = sh(P95.format(n=7, n1=8, feeds="the Pass E CONFIRMED/WEAKENED verdict (n_q_both>=1)"),
           [52, 121, 135, 136, 162], "main", f08("empirical_p", 7, None, 0.05, "one", 135), "high")
R[35] = fp("Report writer: the hit is a markdown string; the p95-of-7 survival is computed in "
           "phase22b/pass_e_tighten_seeds.py and only tabulated here.", "medium", F08_NULL)
R[36] = fp("The randomized-label loop is an explicit no-op (pass); nothing is drawn or read.", "high", F08_NULL)
R[37] = fp("Surrogate replicates per smoothing config reported as mean +/- std TR fraction; seeds seed+100 are a "
           "distinct stream; no z or empirical-p reading.", "high", F08_NULL)
R[38] = fp("5 lightcurve-modulated surrogates feed median rep_int deltas compared at a fixed 0.05 effect size; no z "
           "or empirical p against the draws.", "medium", F08_NULL)
R[39] = sh(P95.format(n=5, n1=6, feeds="survives_at_any_q and the per-condition PASS/PARTIAL/NULL H2 verdict"),
           [52, 245, 257, 258, 259, 288], "main", f08("empirical_p", 5, None, 0.05, "one", 257), "high")
R[40] = sh(P95.format(n=5, n1=6, feeds="survives_at_any_q and the per-session 'pass all surrogates' counts"),
           [48, 258, 269, 270, 271, 358], "process_session; main", f08("empirical_p", 5, None, 0.05, "one", 269),
           "high")
R[41] = sh(R[40]["reason"], [48, 258, 269, 270, 271, 358], "process_session; main",
           f08("empirical_p", 5, None, 0.05, "one", 269), "high")
R[42] = sh(P95.format(n=5, n1=6, feeds="survives_rep/survives_both per q-band and the H_PassD aggregate"),
           [69, 269, 284, 285], "compute_survival", f08("empirical_p", 5, None, 0.05, "one", 284), "high")
R[43] = sh("Builds per-cell surr_tr_p05/p95 from 5 surrogate seeds; the docstring states the cell test is 'p < 0.05 "
           "from the 5-seed surrogate distribution', which 5 draws cannot reach (min p 1/6). The comparison with the "
           "real cell is made outside this file.", [15, 48, 119, 120], "per_cell_surrogate",
           f08("empirical_p", 5, None, 0.05, "one", None), "low")
R[44] = fp("5 surrogate seeds per cluster summarised by modal primary and median rep; the verdict uses fixed effect "
           "sizes, not a z or empirical p.", "medium", F08_NULL)
R[45] = fp("3 surrogate seeds summarised by per-bin medians; the verdict uses fixed 0.10 deltas, not a z or empirical "
           "p.", "medium", F08_NULL)
R[46] = fp("Simulation and surrogate RNG offsets (seed, seed+999, seed+12345) give distinct per-role streams at the "
           "small seeds used; no null reading in this module.", "medium", F08_NULL)
R[47] = sh(P31.format(n=5, unit="(session, condition) analyze call") + " Older blob.",
           [36, 65, 66, 73, 74, 127], "analyze; main", f08("z", 5, 0, 2.0, "one", 127), "high")
R[48] = sh(P31.format(n=5, unit="(session, condition) analyze call"), [36, 65, 66, 73, 74, 127], "analyze; main",
           f08("z", 5, 0, 2.0, "one", 127), "high")
R[49] = sh(P31.format(n=5, unit="window") + " Feeds PER_WINDOW_STATIONARY/MIXTURE verdicts.",
           [44, 79, 80, 94, 128, 130], "analyze; main", f08("z", 5, 0, 2.0, "one", 128), "high")
R[50] = sh(P31.format(n=5, unit="window"), [53, 90, 91, 103, 126, 127, 147], "analyze; main",
           f08("z", 5, 0, 2.0, "one", 126), "high")
R[51] = sh(P31.format(n=5, unit="window") + " Feeds PER_WINDOW_STATIONARY/MIXTURE for the SST replication.",
           [39, 73, 74, 86, 115, 118], "analyze; main", f08("z", 5, 0, 2.0, "one", 115), "high")
R[52] = sh(P31.format(n=5, unit="(session, condition) analyze call") + " n_z_gt_2 feeds the drift/spont verdict.",
           [55, 102, 103, 111, 112, 164, 176], "analyze; main", f08("z", 5, 0, 2.0, "one", 164), "high")
R[53] = sh(P95.format(n=5, n1=6, feeds="per-window pass counts (rep_pass and quad_pass)"),
           [67, 137, 148], "survival_per_qband", f08("empirical_p", 5, None, 0.05, "one", 148), "high")
R[54] = sh(P31.format(n=5, unit="window") + " Feeds the Kuramoto STATIONARY/MIXTURE null-control verdict.",
           [38, 83, 84, 97, 107, 109], "main", f08("z", 5, 0, 2.0, "one", 107), "high")
R[55] = sh(P31.format(n=3, unit="recording") + " p2/p7 'above-sur (z>2)' counts are read from it.",
           [34, 62, 63, 72, 126, 127], "analyze; main", f08("z", 3, 0, 2.0, "one", 127), "high")
R[56] = sh(P31.format(n=5, unit="window") + " The 10-window stationarity verdict (>=8/10 z>2) is read from it.",
           [34, 63, 64, 70, 74], "main", f08("z", 5, 0, 2.0, "one", 74), "high")
R[57] = sh("Single recording: z vs 3 surrogates (np.std ddof 0) is banked, and the verdict "
           "PRIME7_PERSISTS_AT_VALIDATED_THRESHOLD requires real_p7 > max of 3 surrogates, i.e. an empirical p of "
           "at best 1/4 read as surviving the null (A7 (b)). The in-loop reseed does not repeat across units here.",
           [56, 104, 105, 132, 138, 141], "main", f08("empirical_p", 3, None, None, "one", 138), "medium")
R[58] = sh(P31.format(n=5, unit="analyze_window call") + " Feeds the >=4/5 windows z>2 stationarity verdict.",
           [45, 66, 67, 73, 118, 123], "analyze_window; main", f08("z", 5, 0, 2.0, "one", 118), "high")
R[59] = sh(P31.format(n=5, unit="recording") + " p7-CLASS and the movie/spont n_z_gt_2 verdict are read from it.",
           [43, 97, 98, 106, 108, 149, 171], "main", f08("z", 5, 0, 2.0, "one", 149), "high")
R[60] = sh(P31.format(n=5, unit="window") + " PER_WINDOW_STATIONARY/MIXTURE/RARE/NULL is read from it.",
           [52, 110, 111, 125, 139, 146], "main", f08("z", 5, 0, 2.0, "one", 139), "high")
R[61] = sh("Reads the banked phase31b per-window z (5 rate-matched surrogates per its own docstring) at z>2.0 into "
           "PER_WINDOW_STATIONARY/MIXTURE and frac z>2; the pvc-11 vs Allen comparison verdict is built on it. The "
           "ddof is set upstream.", [13, 45, 49, 51, 92, 137, 139], "stationarity_verdict; main",
           f08("z", 5, None, 2.0, "one", 45), "medium")
R[62] = sh("z(p=7) per window = (real - mean)/std (ddof 0) of 3 uniform surrogates read as frac z>2, with the RNG "
           "re-created as default_rng(seed+98765) inside the window loop (A7 (d)): equal-n cells get identical "
           "surrogates. This is the site 0f1b4e29c288 names; its repair went to phase38, and this blob at the pin "
           "still carries it.", [105, 173, 174, 179, 188], "per_cell_per_window_p7",
           f08("z", 3, 0, 2.0, "one", 188), "high", "REPORTED", "0f1b4e29c288", True)
R[63] = fp("z vs N_SEEDS=2 surrogate draws (np.std ddof 0 of two values) is banked as the declared 'discriminant', "
           "but the code applies no threshold, so A7 (a) has no reading line here. Weak: a 2-draw z is meaningless "
           "if read anywhere.", "low", f08("z", 2, 0, None, None, None))
R[64] = fp(R[63]["reason"], "low", f08("z", 2, 0, None, None, None))
R[65] = fp("z vs 10 uniform-in-mass surrogates (np.std ddof 0) is printed and banked only; no threshold reading in "
           "code.", "medium", f08("z", 10, 0, None, None, None))
R[66] = fp(R[65]["reason"], "medium", f08("z", 10, 0, None, None, None))
R[67] = fp("N_SEEDS=3 right-null surrogates are self-classified for a modal-verdict adequacy check; no z or p.",
           "high", F08_NULL)
R[68] = fp("n_seeds=20 subsample replicates (not a null); the Welch-style separation compares two replicate "
           "distributions.", "medium", F08_NULL)
R[69] = fp("seed+999 initial-phase stream for a deterministic Kuramoto integration; no surrogate or null.", "high",
           F08_NULL)
R[70] = fp("Calibrator gate that deliberately reconstructs the reported shared-seed defect as arm A (docstring L16, "
           "shared_surrogate_p7) to measure its leakage, beside independent arms B/C; it is the 0f1b4e29c288 test, "
           "not a production null.", "high", F08_NULL)
R[71] = fp("Docstring describes the phase32b reseed repair; this ledger draws 100 independent surrogates per "
           "(cell, window) from a per-cell stream and uses z_w as a continuous reliability input, not at a "
           "threshold.", "high", F08_NULL)
R[72] = fp("40 GUE draws set a 0.35*mean fraction threshold and FN/FP rates are counted; no z or empirical p "
           "(rate denominators are F13, e5c30e64f1e2).", "medium", F08_NULL)
RING = ("Seed offsets (+500 perm, +700/+900 sims, +1000 landmark subsample) give distinct per-role streams for "
        "seeds {seeds}; the landmark-subsample RNG shared across base/jitter/scramble arms of a seed is a paired "
        "common-random-number design, and no SE or z treats the arms as independent.")
R[73] = fp(RING.format(seeds="21-23"), "medium", F08_NULL)
R[74] = fp(RING.format(seeds="11-13"), "medium", F08_NULL)
R[75] = fp(RING.format(seeds="31-33"), "medium", F08_NULL)
R[76] = fp(RING.format(seeds="41-43"), "medium", F08_NULL)
R[77] = fp(RING.format(seeds="41-43"), "medium", F08_NULL)
R[78] = fp(RING.format(seeds="41-43"), "medium", F08_NULL)
REP = "N_SEEDS={n} replicate seeds of {what}; no null z or empirical-p reading."
R[79] = fp(REP.format(n=5, what="the calibrator zoo (median/IQR coordinates)"), "high", F08_NULL)
R[80] = fp(REP.format(n=5, what="the calibrator zoo (median/IQR coordinates)"), "high", F08_NULL)
R[81] = fp(REP.format(n=5, what="the Phase 15 calibrator classes"), "high", F08_NULL)
R[82] = fp(REP.format(n=3, what="an n_events sweep (IQR of estimates)"), "high", F08_NULL)
R[83] = fp(REP.format(n=3, what="mixed-class recovery runs"), "high", F08_NULL)
R[84] = fp(REP.format(n=5, what="pure-class recovery (median relative error)"), "high", F08_NULL)
R[85] = fp(REP.format(n=5, what="threshold-induction runs"), "high", F08_NULL)
R[86] = fp(REP.format(n=3, what="surrogate catch fractions on synthetic controls"), "high", F08_NULL)
R[87] = fp(REP.format(n=3, what="surrogate quadrant-match runs per finding"), "high", F08_NULL)
R[88] = fp(REP.format(n=3, what="surrogate catch-matrix runs"), "high", F08_NULL)
R[89] = fp(REP.format(n=5, what="distinctness runs (seed-vote threshold)"), "high", F08_NULL)
R[90] = fp(REP.format(n=5, what="distinctness revalidation runs"), "high", F08_NULL)
R[91] = sh(LRV + " with N_SEEDS=8; z_vs_gue/z_vs_poisson are banked per row and the Poisson sanity check reads "
           "guarded_verdict == POISSON_INDEP. Older blob; callee sidedness at this revision not shown." + LRV_NOTE,
           [41, 78, 85, 119, 338], "run_site; write_md", f08("z", 8, 0, 2.5, None, 338))
R[92] = sh(LRV + " with N_SEEDS=8; z_vs_gue/z_vs_poisson are banked per row and the Poisson sanity check reads "
           "guarded_verdict == POISSON_INDEP." + LRV_NOTE, [41, 78, 85, 119, 338], "run_site; write_md",
           f08("z", 8, 0, 2.5, "two", 338))


def f09(v, lab, use):
    return {"value": v, "label_in_code": lab, "used_as": use}


R[93] = fp("GUE_RTILDE imports the shared large-N table (rtilde_refs.LARGE_N); its comment records the earlier "
           "surmise mislabel.", "high", f09("0.5996 (rtilde_refs.LARGE_N['GUE'])", "Atas et al. 2013 Table I, large N",
                                          "large_N"))
R[94] = sh("GUE_RTILDE = 0.60266 is the surmise value labelled 'Atas-Bohigas-Roux-Vivo (beta=2)' and used as the GUE "
           "reference for zeta-zero <r~> in the Phase 1 crossover (POISSON 0.38629 on L37 is fine). Pre-fix blob of the "
           "site 02329af9068e names.", [36], "<module>",
           f09("0.60266", "Atas-Bohigas-Roux-Vivo (beta=2)", "large_N"), "high", "REPORTED", "02329af9068e", False)
R[95] = sh("Hard-coded 'GUE ref 0.60266' (the surmise) is the reference for flowed Riemann zeros: dev = rt - 0.60266 "
           "is banked per t and printed in units of the ~0.0055 jitter floor, where the ~0.003 surmise/large-N gap is "
           "about half a floor. Not among the tables 02329af9068e replaced; still at the pin.", [72, 85, 86], "main",
           f09("0.60266", "GUE ref", "large_N"), "medium")
R[96] = sh("REF mixes GOE large-N 0.53070 with GUE 0.60266 / GSE 0.67617 surmise values, and the Maass endpoint's "
           "nearest class is argmin |rt - REF[k]|. Pre-fix blob of the site 02329af9068e names.", [22, 46], "<module>",
           f09("Poisson 0.38629; GOE 0.53070; GUE 0.60266; GSE 0.67617", "REF (unlabelled mix)", "large_N"), "high",
           "REPORTED", "02329af9068e", False)
R[97] = fp("REF imports rtilde_refs.LARGE_N; the comment records the fixed mix.", "high",
           f09("rtilde_refs.LARGE_N", "LARGE_N", "large_N"))
R[98] = fp("Descriptive output fields r_tilde_poisson = 2ln2-1 and r_tilde_goe = 0.5307 (the large-N value, "
           "unlabelled); the reading uses its own 500-draw uniform null, not these constants.", "medium",
           f09("2*ln2-1; 0.5307", "r_tilde_poisson / r_tilde_goe", "large_N"))
R[99] = fp("Verifier compares beta=1 sample <r~> to 0.5307 (large-N GOE) with tolerance 0.006, coarser than the GOE "
           "surmise/large-N gap, so the label choice cannot flip it; value matches its use.", "medium",
           f09("0.5307", "(none; GOE beta=1 check)", "large_N"))
R[100] = fp("The shared reference table: SURMISE in exact closed forms and LARGE_N values labelled by row with the "
            "source; LARGE_N is designated for real spectra. Labels and use are consistent; digits are scored by the "
            "session.", "medium",
            f09("Poisson 2ln2-1; SURMISE GUE 2*sqrt(3)/pi-1/2; LARGE_N GOE 0.5307, GUE 0.5996, GSE 0.6744",
                "SURMISE (3x3 Wigner-like) / LARGE_N (Atas 2013 Table I)", "other"))
R[101] = fp("Comment only: describes the earlier surmise table and its 2026-10-08 replacement.", "high",
            f09("(comment) 0.53590 / 0.60266 / 0.67617", "surmise values, formerly mislabelled Atas", "other"))
R[102] = sh("R_REF holds surmise values (GOE 0.53590, GUE 0.60266, GSE 0.67617) under the comment 'Atas et al 2013' "
            "and is the reference for Maass-sector <r~> scoring. Pre-fix blob of the site 02329af9068e names.", [103, 105],
            "<module>", f09("Poisson 0.38629; GOE 0.53590; GUE 0.60266; GSE 0.67617", "Atas et al 2013", "large_N"),
            "high", "REPORTED", "02329af9068e", False)
R[103] = fp("Docstring: references are empirical matched-n ensembles; the surmise/asymptotic GOE difference is "
            "named and sidestepped.", "high", f09("0.5359 / 0.5307 (docstring)", "Surmise vs asymptotic", "other"))
R[104] = sh("GOE = 0.53590 (the surmise, unlabelled) is banked as the GOE reference of the sliding-window <r~> run "
            "beside POISSON. Pre-fix blob of the site 02329af9068e names.", [16, 52], "<module>",
            f09("Poisson 0.38629; GOE 0.53590", "(none)", "large_N"), "medium", "REPORTED", "02329af9068e", False)
R[105] = fp("POISSON, GOE now come from rtilde_refs.LARGE_N; the comment records the fix.", "high",
            f09("rtilde_refs.LARGE_N", "Atas et al. 2013 large N", "large_N"))
R[106] = fp("Docstring mention of the large-N GUE value as a sanity reference; no constant is used in code.", "high",
            f09("0.5996 (docstring)", "large-N GUE", "large_N"))
R[107] = fp("Seal sanity bound |rtilde - 0.5996| < 0.005 on known-GUE stand-in sequences: correct large-N value; the "
            "tolerance is coarser than the ~0.003 gap so it is a generator sanity check, not a reading on data.",
            "medium", f09("0.5996", "(none; gue_sanity)", "large_N"))
R[108] = fp("Local copy of LARGE_N, commented '= rtilde_refs.LARGE_N'; labels match; digits are scored by the session "
            "(a copy is F09 drift risk, not a mislabel).", "medium",
            f09("Poisson 2ln2-1; GOE 0.5307; GUE 0.5996; GSE 0.6744", "LARGE_N", "large_N"))


def f13(src):
    return {"sigma_source": src}


R[109] = sh("Recomputes the paper's F3 fits with absolute_sigma=True on sigma = SEM of 16 replicates shared across k; "
            "the covariance's corr(tau,beta) is gated against the 0.95 fork threshold (the paper's 'not separately "
            "identified' claim) and sigma_tau(cov) feeds the quoted 6.5x. 9d2bfd29f5d4 added disclosure here; the "
            "covariance still carries the claims.", [107, 114, 115, 136, 137, 145, 174, 175, 183, 187], "<module>",
            f13("estimated"), "low", "REPORTED", "9d2bfd29f5d4", False)
R[110] = fp("absolute_sigma=True with estimated SEM sigma, but every decision bar uses the bootstrap SE over the 16 "
            "replicates; the covariance enters only as the labelled se_stretch_indep comparator.", "medium",
            f13("estimated"))
R[111] = sh("The sealed adjudication fits F1-F3 with absolute_sigma=True on sigma_mean (SEM of 16 replicates, shared "
            "across k, treated as independent); shape_z = |dp|/sqrt(cov_iid+cov_gue) decides RATE-UNIVERSAL / "
            "RATE-SEED-DEPENDENT (z>=5), and k* errors are 1000 MVN draws on the same covariance. That is the sealed "
            "shape-z 65949b492865 records as not fixed.", [93, 94, 127, 204, 206, 209, 210], "fit_ladder; kstar; run",
            f13("estimated"), "high", "REPORTED", "65949b492865", True)
R[112] = fp("The covariance shape-z is recomputed only to reproduce the banked sealed shape_z (P2 reproduction "
            "count); the science readout here is the bootstrap z(k*).", "medium", f13("estimated"))
R[113] = sh("z(tau), z(beta) on the window surface come from sqrt(diag cov) of absolute_sigma fits on per-k SEMs of "
            "replicate-shared curves; the C2 swing and C3 sealed-window percentile bars are read from z(beta). This is "
            "the Stage 3b covariance 71ad1c78695d records as not fixed.", [150, 236, 237, 238, 270, 272, 274],
            "fit_f3; <module>", f13("estimated"), "high", "REPORTED", "71ad1c78695d", True)
R[114] = sh("Stage 3c's per-n z(beta) surfaces (swing, sealed-window percentile) come from diagonal absolute_sigma "
            "covariances on replicate-shared curves; the k* side was moved to bootstrap (548d00d07e19), the z(beta) "
            "side was not (71ad1c78695d, not fixed).", [137, 252, 253, 254, 288, 316, 317], "fit_f3; <module>",
            f13("estimated"), "high", "REPORTED", "71ad1c78695d", True)
R[115] = fp("The covariance z is one of two declared ERROR_MODELS, computed in order to measure its distortion "
            "against the bootstrap (the 3d repair pre-registered in eb8f68ebbfcf); it is the labelled object under "
            "test, not an unexamined error.", "medium", f13("estimated"))
R[116] = sh("The native F3 fit (absolute_sigma, diagonal SEMs of replicate-shared curves) supplies the covariance "
            "for the eigen z, the Mahalanobis z (the paper's 54.7) and the marginal z(tau), z(beta). The GLS arm in the "
            "same file models the correlation, but the banked identifiability z's still use the diagonal covariance. "
            "L273 is a synthetic known-noise fit (not the shape).", [121, 139, 207, 208, 215, 216, 217],
            "fit_native; fit_kstar; <module>", f13("estimated"), "low", "REPORTED", "b7256d3c1c2b", False)
R[117] = fp("The repair generator: the docstring describes the defect (max(1, chi2/dof) inert on GUE), and the "
            "absolute_sigma fit reproduces the sealed independent-sigma baseline, compared against bootstrap and "
            "GLS-shrinkage arms.", "medium", f13("estimated"))
R[118] = fp("Verifier: refits to check that errormodel.shape_z reproduces Stage 3d's banked z_covariance and that the "
            "degeneracy fork selects correctly; it carries no claim of its own.", "medium", f13("estimated"))

lines = open(INP).read().splitlines()
assert len(lines) == len(R) == 119
with open(OUT, "w") as fh:
    for i, l in enumerate(lines):
        g = json.loads(l)
        r = R[i]
        rec = {"family": g["family"], "path": g["path"], "blob": g["blob"],
               "disposition": r["disposition"], "reason": r["reason"], "shape_lines": r["shape_lines"],
               "enclosing": r["enclosing"] if r["disposition"] == "SHAPE" else (r["enclosing"] or None),
               "record": r["record"] if r["disposition"] == "SHAPE" else None,
               "record_ref": r["record_ref"] if r["disposition"] == "SHAPE" else None,
               "known_unfixed": r["known_unfixed"], "on_main": meta[i]["on_main"],
               "confidence": r["confidence"], "detail": r["detail"]}
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
print("wrote", OUT)

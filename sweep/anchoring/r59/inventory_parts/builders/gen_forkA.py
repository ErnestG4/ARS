import json
OUT = "/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/B4_forkA.jsonl"
rows = []
E_II1 = "cross_substrate.axes:II1_sigma2_at_L"
E_II2 = "cross_substrate.axes:II2_delta3_at_L"
E_RAU = "cross_substrate.longrange_discriminator:rate_aware_unfold"
E_GPS = "rigidgate.gate_probe:sigma2"
E_SC = "lcap.policy_rederive60:sigma2_curves"
LENS = ("longrange_stats(unfold_deg=6, unfold_bw=None) -> _apply_unfold -> unfold_empirical(deg 6): degree-6 polyfit of the "
        "rank staircase on positions rescaled to [0,1], so the site receives unit-mean-density positions in rank units; "
        "site sorts, MIN_N_LONGRANGE=200")
WIN_II1 = ("Sigma^2 at fixed L (input units = mean spacings after the deg-6 lens): n_win = clip(span/L, 5, 400) window starts "
           "linspace(e[0], e[-1]-L), var(counts, ddof=1)")
WIN_II2 = ("Delta_3 at fixed L: same capped window starts (clip(span/L,5,400)), 64 staircase eval points per window, LSQ line, "
           "mean squared residual")
EV_SITE = ["cross_substrate/axes.py:355", "cross_substrate/axes.py:365", "cross_substrate/axes.py:369", "cross_substrate/axes.py:377",
           "cross_substrate/axes.py:393", "cross_substrate/longrange_discriminator.py:73", "cross_substrate/longrange_discriminator.py:122",
           "cross_substrate/longrange_discriminator.py:131"]
GUE_SRC = "cross_substrate/instrument_confound.py:gue_positions(n, default_rng(seed)) (Dumitriu-Edelman beta=2 tridiagonal, Wigner-semicircle CDF unfold x n)"
GOE_SRC = "lcap/policy.py:goe_positions(n, default_rng(seed)) (dense real-symmetric GOE (A+A^T)/sqrt(2n), semicircle CDF x n)"
POI_SRC = "cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(seed)) (cumsum Exp(1))"
LIVE_NOTE = (" Generators insert ROOT=/home/combust/fmexplorer/criticality_tool paths (live tree) for gate_probe/policy/longrange_discriminator "
             "imports, so the code executed was the live checkout at run time, not necessarily the pin.")

def row(claim, entry, call_path, inp, source, kind, prep, n=None, n_values=None, n_range=None, nvo=None, nev=None,
        windows="", wms=None, rig="UNCLEAR", rev=None, ovp="unclear", ev=None, notes=""):
    rows.append(dict(claim=claim, entry=entry, call_path=call_path, input=inp, source=source, source_kind=kind,
                     preprocessing=prep, n=n, n_values=n_values, n_range=n_range, n_varies_over=nvo,
                     n_evidence=nev or [], windows=windows, windows_mean_spacings=wms, rigidity=rig,
                     rigidity_evidence=rev or [], on_verdict_path=ovp, evidence=ev or [], notes=notes, grade="READER"))

# ───────────────────────── BROCOT_SETTLED_N343_MORE_DATA ─────────────────────────
C = "BROCOT_SETTLED_N343_MORE_DATA"
NG = [343, 1200, 2000]
L60 = [3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0]
LND = [3.0, 5.0, 6.86, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0]
NEV60 = ["lcap/policy_rederive60.py:38", "lcap/policy_rederive60.py:40", "lcap/policy_rederive60.json:1-12"]
NEVND = ["lcap/policy_n_dependence.py:36", "lcap/policy.py:42-43", "lcap/policy_n.json:11", "lcap/policy_n.json:79", "lcap/policy_n.json:147"]
EV60 = ["lcap/policy_rederive60.py:46-52", "lcap/policy_rederive60.py:90-95", "rigidgate/gate_probe.py:101-102",
        "lcap/RESULTS_LCAP.md:402-422", "EPISTEMIC_STATE.md:2220-2226"]
EVND = ["lcap/policy_n_dependence.py:40-56", "lcap/policy_n_dependence.py:72-75", "rigidgate/gate_probe.py:109-112",
        "cross_substrate/longrange_discriminator.py:142-157", "cross_substrate/longrange_discriminator.py:258-272", "lcap/RESULTS_LCAP.md:135-150"]
BROCOT_NOTE = (" The brocot n=343 substrate data never reach any site in this claim's path: policy_n_dependence only compares its "
               "GOE-derived cap (5.0 at n=343) with the banked L=6.86 constant (policy_n_dependence.py:78-95, 'Re-judging requires the "
               "substrate data, which this arc does not hold').")
b60 = [
 ("GUE reference draws (policy_rederive60, 60 per n)", GUE_SRC.replace("seed", "90_000+k") + ", k=0..59", "RMT",
  "Band mean/sd per (n, L); FP/FN rates at mult 2.5 -> admissible table. Seeds 90_000+k coincide with _reference_ensembles' GUE seeds."),
 ("GUE test draws (policy_rederive60, disjoint, 60 per n)", GUE_SRC.replace("seed", "91_000+k") + ", k=0..59", "RMT",
  "FN arm (GUE draws outside the band)."),
 ("GOE test draws (policy_rederive60, 60 per n)", GOE_SRC.replace("seed", "92_000+k") + ", k=0..59", "RMT",
  "FP arm (GOE draws inside the GUE band); FP is the binding arm everywhere (RESULTS_LCAP.md:420-422)."),
]
nd_gue = ("GUE reference band (policy_n_dependence via G.bands, 24 seeds)", GUE_SRC.replace("seed", "90_000+k") + ", k=0..23 (SEEDS=24) via _reference_ensembles/_ensemble", "RMT",
          "GUE band mean/sd per (n, L) for z_goe; reaches II1/II2 via _ensemble -> longrange_stats, not via gate_probe.sigma2.")
nd_poi = ("Poisson reference band (policy_n_dependence via G.bands, computed and discarded)", POI_SRC.replace("seed", "92_000+k") + ", k=0..23 via _reference_ensembles/_ensemble",
          "NONRIGID:homogeneous Poisson generator (cross_substrate/instrument_confound.py:211-213)",
          "_reference_ensembles always builds the Poisson pole; policy_n_dependence discards it (gue, _ = G.bands(...)).")
nd_goe = ("GOE draws (policy_n_dependence, 6 per (n,L))", GOE_SRC.replace("seed", "79_000+k") + ", k=0..5 (DRAWS=6)", "RMT",
          "mean GOE Sigma^2 vs GUE band -> z_goe >= Z_SEP=3.0 -> discrimination_L (343 -> 5.0, 1200 -> 8.0, 2000 -> 40.0).")
for entry in (E_II1, E_II2):
    stat = "II1" if entry == E_II1 else "II2"
    win = WIN_II1 if entry == E_II1 else WIN_II2
    ovp = "yes" if entry == E_II1 else "no"
    extra = "" if entry == E_II1 else " Delta_3 is computed by longrange_stats on every call and discarded (gate_probe.sigma2 returns ['sigma2']; _ensemble's delta3 summary unused); verdict rests on Sigma^2 only."
    for inp, src, rig, nt in b60:
        row(C, entry, f"lcap/policy_rederive60.py:main -> sigma2_curves -> rigidgate/gate_probe.py:sigma2(pts, L, 6) -> longrange_discriminator.longrange_stats -> axes.{stat}",
            inp, src, "generator", LENS, n=None, n_values=NG, nvo="per n in N_GRID (each draw has exactly n events)", nev=NEV60,
            windows=win + f"; L_SCAN = {L60}", wms=L60, rig=rig, rev=["cross_substrate/instrument_confound.py:216-234" if "GUE" in inp else "lcap/policy.py:47-52"],
            ovp=ovp, ev=EV_SITE + EV60, notes=nt + extra + BROCOT_NOTE + LIVE_NOTE)
    for inp, src, rig, nt in (nd_gue, nd_poi, nd_goe):
        cp = ("lcap/policy_n_dependence.py:main -> discrimination_L_at -> gate_probe.bands -> longrange_discriminator._reference_ensembles -> _ensemble -> longrange_stats -> axes." + stat
              if "band" in inp else
              "lcap/policy_n_dependence.py:main -> discrimination_L_at -> rigidgate/gate_probe.py:sigma2(goe, L, 6) -> longrange_stats -> axes." + stat)
        o = ovp if "Poisson" not in inp else "no"
        row(C, entry, cp, inp, src, "generator", LENS, n_values=NG, nvo="per n in N_GRID", nev=NEVND,
            windows=win + f"; L_SCAN = {LND}", wms=LND, rig=rig,
            rev=["cross_substrate/instrument_confound.py:216-234"] if "GUE" in inp else (["cross_substrate/instrument_confound.py:211-213"] if "Poisson" in inp else ["lcap/policy.py:47-52"]),
            ovp=o, ev=EV_SITE + EVND, notes=nt + extra + BROCOT_NOTE + LIVE_NOTE)
row(C, E_RAU, "not reached: every path (policy_rederive60.sigma2_curves -> gate_probe.sigma2; policy_n_dependence -> gate_probe.bands/sigma2) calls longrange_stats/_reference_ensembles with unfold_bw=None, so _apply_unfold takes the unfold_deg branch",
    "not run on the claim's path", "none", "none", "n/a", windows="n/a", rig="UNCLEAR", ovp="no",
    ev=["rigidgate/gate_probe.py:101-102", "rigidgate/gate_probe.py:109-112", "cross_substrate/longrange_discriminator.py:122-128",
        "lcap/policy_rederive60.py:51", "lcap/policy_n_dependence.py:43-46"],
    notes="rate_aware_unfold is only called when unfold_bw is not None; no caller in lcap/policy_rederive60.py or lcap/policy_n_dependence.py passes unfold_bw.")
for inp, src, rig, nt in b60:
    row(C, E_SC, "lcap/policy_rederive60.py:main -> sigma2_curves(sampler, n, 60, seed0)", inp, src, "generator",
        "sigma2_curves draws sampler(n, default_rng(seed0+k)) itself and evaluates G.sigma2(pts, L, DEG=6) for each L in L_SCAN (deg-6 unfold_empirical lens inside)",
        n_values=NG, nvo="per n in N_GRID", nev=NEV60, windows=f"L_SCAN = {L60} (mean spacings after the deg-6 lens); Sigma^2 windows as axes.II1",
        wms=L60, rig=rig, rev=["cross_substrate/instrument_confound.py:216-234" if "GUE" in inp else "lcap/policy.py:47-52"], ovp="yes",
        ev=EV60 + ["lcap/policy_rederive60.py:55-61", "lcap/policy_rederive60.py:112-114"], notes=nt + BROCOT_NOTE + LIVE_NOTE)
for inp, src, rig, nt in b60 + [nd_goe]:
    cp = ("lcap/policy_rederive60.py:main -> sigma2_curves -> rigidgate/gate_probe.py:sigma2" if "policy_rederive60" in inp
          else "lcap/policy_n_dependence.py:main -> discrimination_L_at -> rigidgate/gate_probe.py:sigma2")
    row(C, E_GPS, cp, inp, src, "generator", "gate_probe.sigma2 = longrange_stats(positions, L, unfold_deg=6)['sigma2'] (deg-6 unfold_empirical lens)",
        n_values=NG, nvo="per n in N_GRID", nev=NEV60 if "policy_rederive60" in inp else NEVND,
        windows=("L_SCAN = " + str(L60 if "policy_rederive60" in inp else LND)), wms=(L60 if "policy_rederive60" in inp else LND), rig=rig,
        rev=["cross_substrate/instrument_confound.py:216-234" if "GUE" in inp else "lcap/policy.py:47-52"], ovp="yes",
        ev=["rigidgate/gate_probe.py:101-102"] + (EV60 if "policy_rederive60" in inp else EVND), notes=nt + BROCOT_NOTE + LIVE_NOTE)

# ───────────────────────── DELTA3_GROWTH_FIX_NOT_CANDIDATE ─────────────────────────
C = "DELTA3_GROWTH_FIX_NOT_CANDIDATE"
LEV = [2.0, 5.0, 6.0, 40.0]
NEVD = ["rigidgate/delta3_short_lever.py:42", "rigidgate/delta3_short_lever.py:45", "rigidgate/delta3_short_lever.py:97", "rigidgate/delta3_short_lever.json:1-60"]
EVD = ["rigidgate/delta3_short_lever.py:49-62", "rigidgate/delta3_short_lever.py:76-99", "rigidgate/gate_probe.py:105-106",
       "EPISTEMIC_STATE.md:2167-2170", "cross_substrate/PROGRESS_REPORT.md:628-650"]
WIND = "long lever L in (5.0, 40.0), short lever L in (2.0, 6.0); each draw evaluated at both L of each lever (delta3(L_hi) - delta3(L_lo))"
dins = [
 ("GUE increment band (40 draws per n per lever)", GUE_SRC.replace("seed", "95_000+i") + ", i=0..39", "RMT", ["cross_substrate/instrument_confound.py:216-234"],
  "GUE increment mean m; arm threshold 0.35*m."),
 ("GUE test draws (40 per n per lever)", GUE_SRC.replace("seed", "96_000+i") + ", i=0..39", "RMT", ["cross_substrate/instrument_confound.py:216-234"],
  "FN_gue = frac(increment < threshold)."),
 ("clock (arange(n))", "rigidgate/delta3_short_lever.py:clock(n, rng) = np.arange(n) (deterministic; 20 identical draws)", "LATTICE", ["rigidgate/delta3_short_lever.py:65-66"],
  "FP spoof arm (hyper-rigid)."),
 ("antithetic Wigner renewal f=0 (20 draws per n per lever)", "rigidgate/gate_probe.py:antithetic_renewal(n, 0.0, default_rng(97_000+i)), i=0..19 (iid GUE-Wigner spacings reordered large-small, cumsum)",
  "SUBPOISSON:Wigner-surmise spacings in maximally anticorrelated (large-small alternating) order; constructed hyper-rigid spoof (rigidgate/gate_probe.py:15-23, 66-86)",
  ["rigidgate/gate_probe.py:15-23", "rigidgate/gate_probe.py:66-86"], "FP spoof arm. n = number of positive Wigner spacings (s[s>0] drop; essentially n)."),
 ("GOE draws (20 per n per lever)", GOE_SRC.replace("seed", "97_000+i") + ", i=0..19", "RMT", ["lcap/policy.py:47-52"],
  "FP(GOE) = frac(increment >= threshold) = 1.00 at every n, both levers: the claim's statistic. Note: the generator draws max(12, 40//2) = 20 GOE per (n, lever), not 14; the '14/14' figure is from the n=2000 targeted run (delta3_n2000_confirm.json)."),
]
for entry in (E_II1, E_II2):
    stat = "II1" if entry == E_II1 else "II2"
    for inp, src, rig, rev, nt in dins:
        extra = (" II1 (Sigma^2) is computed by longrange_stats on every gate_probe.delta3 call at the same L and discarded; the claim reads Delta_3 increments only."
                 if entry == E_II1 else "")
        nev = NEVD if "GUE" not in inp else ["rigidgate/delta3_short_lever.py:42", "rigidgate/delta3_short_lever.py:45", "rigidgate/delta3_short_lever.py:80", "rigidgate/delta3_short_lever.py:91"]
        row(C, entry, f"rigidgate/delta3_short_lever.py:main -> sample(sampler, n, k, seed0, lever) -> d3_pair -> rigidgate/gate_probe.py:delta3(pos, L, 6) -> longrange_discriminator.longrange_stats -> axes.{stat}",
            inp, src, "generator", LENS, n_values=NG, nvo="per n in N_GRID (343, 1200, 2000)", nev=nev,
            windows=(WIN_II1 if entry == E_II1 else WIN_II2) + "; " + WIND, wms=LEV, rig=rig, rev=rev,
            ovp=("no" if entry == E_II1 else "yes"), ev=EV_SITE + EVD, notes=nt + extra + LIVE_NOTE)
    row(C, entry, "no committed generator at the pin (rigidgate/delta3_n2000_confirm.json, written by commit 967fd6d4 with no script); by its keys it repeated the d3_pair lever measurement at n=2000 -> gate_probe.delta3 -> longrange_stats -> axes." + stat,
        "n=2000 targeted confirm run (GUE band + 14 GOE draws)", "unrecorded generator; JSON keys gue_mean/gue_sd/threshold/FP_goe k=14 n=14 per lever imply GUE (gue_positions) and GOE (policy.goe_positions) draws at n=2000",
        "generator", "presumably the deg-6 lens of gate_probe.delta3 (not verifiable: no generator at the pin)", n=2000,
        nev=["rigidgate/delta3_n2000_confirm.json:1-20", "cross_substrate/PROGRESS_REPORT.md:638-640"],
        windows="long (5,40) / short (2,6) levers presumed from the JSON's long/short keys and threshold values matching 0.35*gue_mean", wms=LEV,
        rig="RMT", rev=["lcap/policy.py:47-52", "cross_substrate/instrument_confound.py:216-234"], ovp=("no" if entry == E_II1 else "yes"),
        ev=["rigidgate/delta3_n2000_confirm.json:1-20", "EPISTEMIC_STATE.md:2166-2170", "cross_substrate/PROGRESS_REPORT.md:636-646"],
        notes="Source of the claim's '14/14' FP(GOE). GUE draw count not recorded. PROGRESS_REPORT.md:638-646 says the full 40-draw run (delta3_short_lever.json, n=2000 row present) later completed and supersedes it; both give FP(GOE) 1.00.")
row(C, E_RAU, "not reached: gate_probe.delta3 calls longrange_stats(positions, L, unfold_deg=deg) with unfold_bw=None, so _apply_unfold never calls rate_aware_unfold",
    "not run on the claim's path", "none", "none", "n/a", windows="n/a", rig="UNCLEAR", ovp="no",
    ev=["rigidgate/gate_probe.py:105-106", "cross_substrate/longrange_discriminator.py:122-128", "rigidgate/delta3_short_lever.py:49-54"],
    notes="No call in rigidgate/delta3_short_lever.py passes unfold_bw.")

# ───────────────────────── FM_ONESIDED_THRESHOLD_FAR_SIDE ─────────────────────────
C = "FM_ONESIDED_THRESHOLD_FAR_SIDE"
CONF = "configs C-brocot (n=343, L=6.86), C-add5 (n=1200, L=20.0), C-zeta (n=2000, L=40.0)"
NEVC = ["rigidgate/prereg_sealed.json:15", "rigidgate/kag_gate.py:39-40", "rigidgate/run_gate.py:24"]
EVF = ["rigidgate/run_gate.py:22-24", "rigidgate/kag_gate.py:39-42", "rigidgate/proposed_rule.py:51-70", "rigidgate/RESULTS_RIGIDGATE.md:23", "rigidgate/RESULTS_RIGIDGATE.md:56-58",
       "rigidgate/gate_measured.json:120-122", "README.md:739"]
LC = [6.86, 20.0, 40.0]
fin = [
 # tag, input, src, n, n_values, nvo, wms, windows, rig, rev, ovp, via_gps, call_path_tail, nt
 ("gue_band", "GUE reference band (24 seeds per config)", GUE_SRC.replace("seed", "90_000+k") + ", k=0..23 (band_seeds=24) via _reference_ensembles/_ensemble",
  None, NG, "per config (343, 1200, 2000)", LC, "L per config: " + CONF, "RMT", ["cross_substrate/instrument_confound.py:216-234"], "yes", False,
  "rigidgate/run_gate.py (R1-R5) and rigidgate/kag_gate.py:main -> gate_probe.bands(n, L, 24, 6) -> longrange_discriminator._reference_ensembles -> _ensemble -> longrange_stats",
  "Defines gue_mean/sd, hence the deployed boundary and the clock's z = -5.09 at C-zeta."),
 ("poi_band", "Poisson reference band (24 seeds per config, computed with the GUE band)", POI_SRC.replace("seed", "92_000+k") + ", k=0..23 via _reference_ensembles/_ensemble",
  None, NG, "per config", LC, "L per config: " + CONF, "NONRIGID:homogeneous Poisson generator (cross_substrate/instrument_confound.py:211-213)", ["cross_substrate/instrument_confound.py:211-213"], "no", False,
  "gate_probe.bands -> _reference_ensembles -> _ensemble(poisson_positions) -> longrange_stats",
  "Built by _reference_ensembles on every bands() call; both run_gate and kag_gate discard it (gue_b, _ = G.bands(...))."),
 ("gue_test", "GUE test draws (run_gate R2 48/config, kag A+C 16/config, R5 one draw)",
  GUE_SRC.replace("seed", "52_000+k (R2, k<48) / 41_000+k (kag, k<16) / 71_000 (R5, n=2000)"),
  None, NG, "per config", LC, "L per config: " + CONF, "RMT", ["cross_substrate/instrument_confound.py:216-234"], "unclear", True,
  "run_gate R2/R5 and kag_gate A/C -> gate_probe.gue_sample or direct gue_positions -> gate_probe.sigma2 -> longrange_stats",
  "gue_rigid_rate (R2, kag A) and gue_false_hyper_rate 0/16 (kag C) witness the fix, not the clock z itself."),
 ("poi_test", "Poisson draws (run_gate R2 48/config, kag B 16/config, R5 one draw)",
  POI_SRC.replace("seed", "53_000+k (R2) / 42_000+k (kag) / 72_000 (R5, n=2000)"),
  None, NG, "per config", LC, "L per config: " + CONF, "NONRIGID:homogeneous Poisson generator (cross_substrate/instrument_confound.py:211-213)", ["cross_substrate/instrument_confound.py:211-213"], "no", True,
  "run_gate R2/R5 and kag_gate B -> gate_probe.sigma2 -> longrange_stats", "poisson_rigid_rate witness."),
 ("renewal", "Wigner-renewal decoy (R1 40/config, R2 200/config, R5 one draw)",
  "cross_substrate/longrange_discriminator.py:wigner_renewal(n, default_rng(5_000+k (R1) / 51_000+k (R2) / 73_000 (R5)))",
  None, NG, "per config (R5 at n=2000 only); n = count of positive Wigner draws (~n)", LC, "L per config: " + CONF,
  "SUBPOISSON:renewal process with iid GUE-Wigner-surmise spacings (Sigma^2 ~ 0.178 L, sub-Poisson, no long-range lock; longrange_discriminator.py:55-68, gate_probe.py:158-161)",
  ["cross_substrate/longrange_discriminator.py:55-68", "rigidgate/gate_probe.py:158-161"], "no", True,
  "run_gate R1/R2/R5 -> gate_probe.decoy_sample('renewal') -> gate_probe.sigma2 -> longrange_stats", "R1 band validity, R2 false-RIGID rate."),
 ("anti", "antithetic Wigner-renewal family (R3 f-grid, bisection, R5 f*)",
  "rigidgate/gate_probe.py:antithetic_renewal(2000, f, default_rng(61_000+k)) for f in [0,0.02,0.05,0.08,0.12,0.2,0.5,1.0], 12 draws each; bisection 12 steps x 8 draws seeds 62_000+k; R5 f*=0.0557 seed 74_000",
  2000, None, None, [40.0], "C-zeta only: n=2000, L=40.0",
  "SUBPOISSON:Wigner-surmise spacings partially reordered into anticorrelated large-small order (marginal-exact hyper-rigid spoof; rigidgate/gate_probe.py:15-23, 66-86)",
  ["rigidgate/gate_probe.py:15-23", "rigidgate/gate_probe.py:66-86"], "unclear", True,
  "run_gate R3/R5 -> gate_probe.decoy_sample('antithetic', ...) / antithetic_renewal -> gate_probe.sigma2 -> longrange_stats",
  "f-grid rigid rates feed run_gate's 'hole' flag; antithetic_fstar is in R5 reject_ok (fix validation). n = count of positive Wigner spacings (~2000)."),
 ("clock", "clock (np.arange(n))", "np.arange(n, dtype=float) inline in run_gate.py:114,172 and kag_gate.py:67",
  None, NG, "run_gate R3/R5: n=2000 (C-zeta); kag_gate C: all three configs", LC, "run_gate: L=40.0 (C-zeta); kag_gate C: L per config: " + CONF,
  "LATTICE", ["rigidgate/run_gate.py:114", "rigidgate/kag_gate.py:67"], "yes", True,
  "run_gate R3 extras / R5 battery and kag_gate C -> gate_probe.sigma2(clock, L, 6) -> longrange_stats",
  "THE claim's input: R3 extras clock at n=2000, L=40 -> Sigma^2 = 0.0, z = -5.0917, deployed RIGID_GUE, proposed HYPER_RIGID (gate_measured.json:120-122)."),
 ("jitter", "jittered clock sigma=0.1", "np.sort(np.arange(2000) + default_rng(7).normal(0, 0.1, 2000)) inline in run_gate.py:115-117,173-174",
  2000, None, None, [40.0], "C-zeta: L=40.0", "LATTICE", ["rigidgate/run_gate.py:115-117"], "unclear", True,
  "run_gate R3 extras / R5 battery -> gate_probe.sigma2 -> longrange_stats",
  "z = -4.22 deployed RIGID_GUE (RESULTS_RIGIDGATE.md:23); in R5 reject_ok."),
 ("cumulant", "cumulant-matched surrogate of one GUE spectrum", "rigidgate/gate_probe.py:cumulant_decoy(2000, default_rng(64_000)) = surrogates.py:cumulant_matched_events(gue_positions(2000, rng), rng)",
  2000, None, None, [40.0], "C-zeta: L=40.0", "RMT", ["rigidgate/gate_probe.py:89-92", "surrogates.py:424-462"], "no", True,
  "run_gate R3 extras -> gate_probe.sigma2 -> longrange_stats",
  "Surrogate of a GUE spectrum (iid IEIs matched to its first three cumulants, span-rescaled; i.e. a renewal process with GUE-like marginal). Classed RMT as a random-matrix surrogate per the instructions; it has no long-range lock (z = +69.8)."),
 ("zeta", "zeta zeros, first 2000 (RvM-unfolded)", "/home/combust/fmexplorer/criticality_tool/zeros_2000.npy (16128 bytes = 2000 float64 + 128-byte npy header); run_gate.zeta_unfolded()",
  2000, None, None, [40.0], "R4: L=40.0 at lens deg 3, 6, 10, 15 (band at deg 6); R5: L=40.0 (C-zeta config)", "ZETA", ["rigidgate/run_gate.py:28-31"], "no", True,
  "run_gate R4 / R5 -> gate_probe.sigma2(zn, 40.0, deg) -> longrange_stats",
  "Preprocessing before the lens: t -> (t/2pi) log(max(t/(2pi e),1)) + 7/8 (smooth Riemann-von Mangoldt count). R4 lens sweep deg 3/10/15 also feeds the site. Reported, not part of the clock-z verdict."),
]
for entry in (E_II1, E_II2, E_GPS):
    for tag, inp, src, n, nv, nvo, wms, win, rig, rev, ovp, via_gps, cpt, nt in fin:
        if entry == E_GPS and not via_gps:
            continue
        if entry == E_GPS:
            cp = cpt.replace(" -> longrange_stats", "")
            prep = "gate_probe.sigma2 = longrange_stats(positions, L, unfold_deg=6)['sigma2'] (deg-6 unfold_empirical lens; zeta R4 also deg 3/10/15)"
            wtxt = win
            o = ovp
            extra = ""
        else:
            stat = "II1" if entry == E_II1 else "II2"
            cp = cpt + " -> axes." + stat
            prep = LENS + ("; zeta R4 lens sweep also deg 3/10/15" if tag == "zeta" else "")
            wtxt = (WIN_II1 if entry == E_II1 else WIN_II2) + "; " + win
            o = ovp if entry == E_II1 else "no"
            extra = "" if entry == E_II1 else " Delta_3 computed by longrange_stats on every call and discarded; the gate reads Sigma^2 only."
        nev = NEVC if n is None else (["rigidgate/run_gate.py:86"] + (["rigidgate/run_gate.py:29"] if tag == "zeta" else []))
        row(C, entry, cp, inp, src, "data" if tag == "zeta" else "generator", prep, n=n, n_values=nv, nvo=nvo, nev=nev,
            windows=wtxt, wms=wms, rig=rig, rev=rev, ovp=o, ev=(EV_SITE if entry != E_GPS else ["rigidgate/gate_probe.py:101-102"]) + EVF,
            notes=nt + extra + LIVE_NOTE)
row(C, E_RAU, "not reached: gate_probe.sigma2 and gate_probe.bands call longrange_stats / _reference_ensembles with unfold_bw=None; run_gate.py and kag_gate.py never pass unfold_bw",
    "not run on the claim's path", "none", "none", "n/a", windows="n/a", rig="UNCLEAR", ovp="no",
    ev=["rigidgate/gate_probe.py:101-102", "rigidgate/gate_probe.py:109-112", "cross_substrate/longrange_discriminator.py:122-128"],
    notes="rate_aware_unfold runs only when unfold_bw is not None.")

with open(OUT, "w") as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
from collections import Counter
print(len(rows), Counter((r["claim"], r["entry"]) for r in rows))
print(Counter(r["rigidity"].split(":")[0] for r in rows))

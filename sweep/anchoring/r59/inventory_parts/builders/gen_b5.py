"""Generate B5.jsonl rows (round-59 inventory reader). Pure bookkeeping: no legacy code
imported, no data read. XSUB rows are merged from the helper's scratch file."""
import json
import sys

OUT = "/home/combust/fmexplorer/ARSv2/sweep/anchoring/r59/inventory_parts/B5.jsonl"
XSUB = sys.argv[1] if len(sys.argv) > 1 else None

E_II1 = "cross_substrate.axes:II1_sigma2_at_L"
E_II2 = "cross_substrate.axes:II2_delta3_at_L"
E_RAU = "cross_substrate.longrange_discriminator:rate_aware_unfold"
E_GPS = "rigidgate.gate_probe:sigma2"
E_S2C = "lcap.policy_rederive60:sigma2_curves"
E_FANO = "arithmetic_toolkit:fano_curve"

SITE_EV = {
    E_II1: ["cross_substrate/axes.py:377-390", "cross_substrate/axes.py:355-361",
            "cross_substrate/axes.py:369-374"],
    E_II2: ["cross_substrate/axes.py:393-412", "cross_substrate/axes.py:355-361",
            "cross_substrate/axes.py:369-374"],
    E_GPS: ["rigidgate/gate_probe.py:101-102",
            "cross_substrate/longrange_discriminator.py:131-139",
            "cross_substrate/longrange_discriminator.py:73-84"],
    E_S2C: ["lcap/policy_rederive60.py:46-52"],
    E_FANO: ["arithmetic_toolkit.py:458-517", "arithmetic_toolkit.py:752-797"],
}
LS = "cross_substrate/longrange_discriminator.py:131-139"
UE = "cross_substrate/longrange_discriminator.py:73-84"
REFENS = "cross_substrate/longrange_discriminator.py:142-157"
REF_SEEDS = "cross_substrate/longrange_discriminator.py:258-272"
GUEPOS = "cross_substrate/instrument_confound.py:216-234"
POISPOS = "cross_substrate/instrument_confound.py:211-213"
WREN = "cross_substrate/longrange_discriminator.py:55-63"

R_RMT_GUE = ("RMT", ["cross_substrate/instrument_confound.py:216-234"])
R_RMT_GOE = ("RMT", ["lcap/policy.py:47-52"])
R_POIS = ("NONRIGID:homogeneous Poisson generator (cumsum of Exp(1))",
          ["cross_substrate/instrument_confound.py:211-213"])
R_REN = ("SUBPOISSON:iid Wigner-surmise renewal; Sigma2 ~ Var(s)*L = 0.178*L (sub-Poisson, no lattice); "
         "measured renewal 7.04 vs analytic 7.12 at L=40",
         ["cross_substrate/longrange_discriminator.py:55-63", "rigidgate/gate_probe.py:153-161",
          "rigidgate/gate_measured.json (R1.rows.C-zeta)"])
R_CLOCK = ("LATTICE", ["rigidgate/run_gate.py:114"])
R_JIT = ("LATTICE", ["rigidgate/run_gate.py:115-117"])
R_ZETA = ("ZETA", [])

WIN_NOTE = ("site windows: starts = linspace(e[0], e[-1]-L, clip(span/L, 5, 400)) (axes.py:369-374); "
            "II2 adds 64 staircase eval points per window (axes.py:366)")

rows = []


def row(claim, entry, call_path, inp, source, source_kind, preprocessing, n=None, n_values=None,
        n_range=None, n_varies_over=None, n_evidence=(), windows="", windows_ms=None,
        rigidity="UNCLEAR", rigidity_evidence=(), on_verdict_path="unclear", evidence=(), notes=""):
    ev = list(evidence) + [e for e in SITE_EV.get(entry, []) if e not in evidence]
    rows.append({
        "claim": claim, "entry": entry, "call_path": call_path, "input": inp, "source": source,
        "source_kind": source_kind, "preprocessing": preprocessing, "n": n, "n_values": n_values,
        "n_range": n_range, "n_varies_over": n_varies_over, "n_evidence": list(n_evidence),
        "windows": windows, "windows_mean_spacings": windows_ms, "rigidity": rigidity,
        "rigidity_evidence": list(rigidity_evidence), "on_verdict_path": on_verdict_path,
        "evidence": ev, "notes": notes, "grade": "READER"})


def lr_rows(claim, entries, t, ovp):
    """Rows for a long-range input template t across entries (II1/II2/gate_probe.sigma2/sigma2_curves)."""
    for e in entries:
        if e == E_GPS and not t.get("via_gps", False):
            continue
        if e == E_S2C and not t.get("via_s2c", False):
            continue
        if e in (E_II1, E_II2):
            site = "II1_sigma2_at_L" if e == E_II1 else "II2_delta3_at_L"
            cp = t["cp"] + f" -> axes.{site}"
            pre = t["pre"] + "; then " + t["lens"]
        elif e == E_GPS:
            cp = t["cp_gps"]
            pre = t["pre"] + " (raw positions; the lens is applied INSIDE gate_probe.sigma2 -> longrange_stats)"
        else:
            cp = t["cp_s2c"]
            pre = t["pre"] + " (sampler output; sigma2_curves loops L_SCAN and calls gate_probe.sigma2(pts, L, 6))"
        notes = t.get("notes", "")
        if e == E_II2:
            notes = (notes + " " if notes else "") + t.get("ii2note", "II2_delta3_at_L receives the same unfolded array: longrange_stats "
                                                      "always computes sigma2 and delta3 together (longrange_discriminator.py:138-139).")
        row(claim, e, cp, t["input"], t["source"], t.get("kind", "generator"), pre,
            n=t.get("n"), n_values=t.get("n_values"), n_range=t.get("n_range"),
            n_varies_over=t.get("nvo"), n_evidence=t.get("nev", []),
            windows=t["win"] + "; " + WIN_NOTE, windows_ms=t.get("wms"),
            rigidity=t["rig"][0], rigidity_evidence=t["rig"][1],
            on_verdict_path=(ovp.get(t["key"], "no") if e != E_II2 else ovp.get(t["key"] + "#II2", "no")),
            evidence=t.get("ev", []), notes=notes)


def rau_row(claim, why, ev):
    row(claim, E_RAU, "not run on the claim's path", "not run on the claim's path", "none", "none",
        "n/a", windows="n/a", rigidity="UNCLEAR", rigidity_evidence=[], on_verdict_path="no",
        evidence=ev + ["cross_substrate/longrange_discriminator.py:87-127"],
        notes=why)


# ════════════════════ rigidgate/run_gate.py templates ════════════════════
RG_CP = "rigidgate/run_gate.py (module level, no main())"
CFG_N = [343, 1200, 2000]
CFG_W = "per config: C-brocot (n=343, L=6.86), C-add5 (n=1200, L=20.0), C-zeta (n=2000, L=40.0)"
CFG_WMS = [6.86, 20.0, 40.0]
SEAL_EV = ["rigidgate/prereg_sealed.json (configs, lens_deg 6, band_seeds 24, r2_draws)"]
LENS6 = "longrange_stats: np.sort -> unfold_empirical(deg=6) (deg-6 polyfit of rank vs x=(e-e0)/span, mapped through) -> np.sort; positions now in rank (mean-spacing) units"


def rg_templates():
    T = []
    T.append(dict(key="band_gue", input="GUE reference band (gate's own, memoized)",
                  source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(90000+k)), k=0..23",
                  pre="Dumitriu-Edelman beta=2 tridiagonal eigenvalues, semicircle-CDF unfold to unit mean, shifted to start at 0",
                  lens=LENS6, n_values=CFG_N, nvo="per config (R1/R2 at all three; R3/R5 at C-zeta; R4 at (2000, 40) = same key)",
                  nev=["rigidgate/run_gate.py:37-38", "rigidgate/run_gate.py:59-60", "rigidgate/run_gate.py:87",
                       "rigidgate/run_gate.py:144"] + SEAL_EV,
                  win=CFG_W, wms=CFG_WMS, rig=R_RMT_GUE,
                  cp=RG_CP + " -> gate_probe.bands(n, L, 24, 6) -> longrange_discriminator._reference_ensembles -> _ensemble -> longrange_stats",
                  ev=["rigidgate/gate_probe.py:109-112", REF_SEEDS, REFENS, LS, GUEPOS], via_gps=False,
                  notes="24 draws per (n, L); the same memo key (n, L, 24, 6, None) is reused by kag_gate.py and lcap/zoo_validate.py at (2000, 40)."))
    T.append(dict(key="band_pois", input="Poisson reference band (computed alongside the GUE band)",
                  source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(92000+k)), k=0..23",
                  pre="cumsum of Exp(1) draws", lens=LENS6, n_values=CFG_N, nvo="per config",
                  nev=["rigidgate/run_gate.py:38", "rigidgate/run_gate.py:60"] + SEAL_EV,
                  win=CFG_W, wms=CFG_WMS, rig=R_POIS,
                  cp=RG_CP + " -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats",
                  ev=["rigidgate/gate_probe.py:109-112", REF_SEEDS, POISPOS], via_gps=False,
                  notes="run_gate discards the Poisson band (gue_b, _ = G.bands(...)); it is still computed by _reference_ensembles."))
    T.append(dict(key="r1_ren", input="R1 Wigner-renewal decoy draws (40 per config)",
                  source="cross_substrate/longrange_discriminator.py:wigner_renewal(n, default_rng(5000+k)), k=0..39",
                  pre="iid spacings by inverse-CDF of the GUE Wigner surmise (s>0 kept), cumsum", lens=LENS6,
                  n_values=CFG_N, nvo="per config", nev=["rigidgate/run_gate.py:41", WREN],
                  win=CFG_W, wms=CFG_WMS, rig=R_REN,
                  cp=RG_CP + " R1 -> gate_probe.decoy_sample('renewal', n, L, 40, 5000, 6) -> gate_probe.sigma2 -> longrange_stats",
                  cp_gps=RG_CP + " R1 -> gate_probe.decoy_sample('renewal', n, L, 40, 5000, 6) -> gate_probe.sigma2",
                  ev=["rigidgate/gate_probe.py:120-130", WREN], via_gps=True,
                  notes="n = number of positive spacings drawn (s>0 filter); equals n except for exact zeros."))
    T.append(dict(key="r2_ren", input="R2 Wigner-renewal decoy draws (200 per config)",
                  source="cross_substrate/longrange_discriminator.py:wigner_renewal(n, default_rng(51000+k)), k=0..199",
                  pre="iid Wigner-surmise spacings, cumsum", lens=LENS6, n_values=CFG_N, nvo="per config",
                  nev=["rigidgate/run_gate.py:62-63", "rigidgate/gate_measured.json (R2.rows.*.renewal_n = 200)"] + SEAL_EV,
                  win=CFG_W, wms=CFG_WMS, rig=R_REN,
                  cp=RG_CP + " R2 -> gate_probe.decoy_sample('renewal', n, L, 200, 51000, 6) -> gate_probe.sigma2 -> longrange_stats",
                  cp_gps=RG_CP + " R2 -> gate_probe.decoy_sample('renewal', n, L, 200, 51000, 6) -> gate_probe.sigma2",
                  ev=["rigidgate/gate_probe.py:120-130", WREN], via_gps=True))
    T.append(dict(key="r2_gue", input="R2 GUE test draws (48 per config)",
                  source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(52000+k)), k=0..47",
                  pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=CFG_N, nvo="per config",
                  nev=["rigidgate/run_gate.py:64", "rigidgate/gate_probe.py:133-140"] + SEAL_EV,
                  win=CFG_W, wms=CFG_WMS, rig=R_RMT_GUE,
                  cp=RG_CP + " R2 -> gate_probe.gue_sample(n, L, 48, 52000, 6) -> gate_probe.sigma2 -> longrange_stats",
                  cp_gps=RG_CP + " R2 -> gate_probe.gue_sample(n, L, 48, 52000, 6) -> gate_probe.sigma2",
                  ev=["rigidgate/gate_probe.py:133-140", GUEPOS], via_gps=True))
    T.append(dict(key="r2_pois", input="R2 Poisson test draws (48 per config)",
                  source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(53000+k)), k=0..47",
                  pre="cumsum Exp(1)", lens=LENS6, n_values=CFG_N, nvo="per config",
                  nev=["rigidgate/run_gate.py:65-67"] + SEAL_EV, win=CFG_W, wms=CFG_WMS, rig=R_POIS,
                  cp=RG_CP + " R2 -> gate_probe.sigma2(poisson_positions(...), L, 6) -> longrange_stats",
                  cp_gps=RG_CP + " R2 -> gate_probe.sigma2(poisson_positions(n, rng(53000+k)), L, 6)",
                  ev=[POISPOS], via_gps=True))
    T.append(dict(key="r3_anti", input="R3 antithetic marginal-exact decoy, f grid (12 draws per f)",
                  source="rigidgate/gate_probe.py:antithetic_renewal(2000, f, default_rng(61000+k)), k=0..11, f in [0.0, 0.02, 0.05, 0.08, 0.12, 0.2, 0.5, 1.0]",
                  pre="iid Wigner-surmise spacings -> antithetic_order (descending/ascending alternation) -> shuffle a fraction f of positions -> cumsum",
                  lens=LENS6, n=2000, nev=["rigidgate/run_gate.py:86", "rigidgate/run_gate.py:91-93", "rigidgate/gate_probe.py:77-86"],
                  win="L=40.0 (config C-zeta)", wms=[40.0],
                  rig=("SUBPOISSON:permuted Wigner spacings with induced negative serial correlation; at f=0 the sorted-extremes pairing makes near-constant pair sums (quasi period-2 lattice): Sigma2(40)=0.155 at f=0, RIGID-rate 1.0 for f<=0.02",
                       ["rigidgate/gate_probe.py:66-86", "rigidgate/gate_measured.json (R3.f_grid)"]),
                  cp=RG_CP + " R3 -> gate_probe.decoy_sample('antithetic', 2000, 40.0, 12, 61000, 6, f) -> gate_probe.sigma2 -> longrange_stats",
                  cp_gps=RG_CP + " R3 -> gate_probe.decoy_sample('antithetic', 2000, 40.0, 12, 61000, 6, f) -> gate_probe.sigma2",
                  ev=["rigidgate/gate_probe.py:59-86", "rigidgate/gate_probe.py:120-130"], via_gps=True))
    T.append(dict(key="r3_bis", input="R3 antithetic decoy, bisection for f* (8 draws per step, 12 steps)",
                  source="rigidgate/gate_probe.py:antithetic_renewal(2000, f=mid, default_rng(62000+k)), k=0..7, mid from a 12-step bisection on [0,1] (outcome-dependent; final f*=0.0556640625)",
                  pre="as the f grid", lens=LENS6, n=2000, nev=["rigidgate/run_gate.py:99-107"],
                  win="L=40.0", wms=[40.0],
                  rig=("SUBPOISSON:permuted Wigner spacings, anticorrelated at small f (quasi period-2 lattice near f=0)",
                       ["rigidgate/gate_probe.py:66-86", "rigidgate/gate_measured.json (R3.f_star)"]),
                  cp=RG_CP + " R3 bisection -> gate_probe.decoy_sample('antithetic', 2000, 40.0, 8, 62000, 6, f=mid) -> gate_probe.sigma2 -> longrange_stats",
                  cp_gps=RG_CP + " R3 bisection -> gate_probe.decoy_sample('antithetic', 2000, 40.0, 8, 62000, 6, f=mid) -> gate_probe.sigma2",
                  ev=["rigidgate/run_gate.py:98-107"], via_gps=True,
                  notes="f path of the bisection: the mids are determined by the outcomes; reproduce by rerunning the bisection, f* = 0.0556640625 at the pin."))
    T.append(dict(key="r3_clock", input="R3 extra: perfect clock",
                  source="rigidgate/run_gate.py:114 np.arange(2000, dtype=float)",
                  pre="none (integer lattice 0..1999)", lens=LENS6, n=2000, nev=["rigidgate/run_gate.py:114"],
                  win="L=40.0", wms=[40.0], rig=R_CLOCK,
                  cp=RG_CP + " R3 extras -> gate_probe.sigma2(clock, 40.0, 6) -> longrange_stats",
                  cp_gps=RG_CP + " R3 extras -> gate_probe.sigma2(clock, 40.0, 6)",
                  ev=["rigidgate/run_gate.py:113-126", "rigidgate/gate_measured.json (R3.extras.clock: sigma2 0.0, z -5.09)"],
                  via_gps=True,
                  notes="Integer L on an integer lattice: every window holds exactly 40 points (recorded Sigma2 = 0.0)."))
    T.append(dict(key="r3_jit", input="R3 extra: jittered clock (sd 0.1)",
                  source="rigidgate/run_gate.py:115-117 np.sort(np.arange(2000) + default_rng(7).normal(0, 0.1, 2000))",
                  pre="Gaussian position jitter sd 0.1 on the unit lattice, sorted", lens=LENS6, n=2000,
                  nev=["rigidgate/run_gate.py:115-117"], win="L=40.0", wms=[40.0], rig=R_JIT,
                  cp=RG_CP + " R3 extras -> gate_probe.sigma2(jitter_clock, 40.0, 6) -> longrange_stats",
                  cp_gps=RG_CP + " R3 extras -> gate_probe.sigma2(jitter_clock, 40.0, 6)",
                  ev=["rigidgate/gate_measured.json (R3.extras.jitter_clock_0.1)"], via_gps=True))
    T.append(dict(key="r3_cum", input="R3 extra: cumulant-matched surrogate of one GUE spectrum",
                  source="rigidgate/gate_probe.py:cumulant_decoy(2000, default_rng(64000)) = surrogates.cumulant_matched_events(gue_positions(2000, rng), rng) (same rng)",
                  pre="GUE spectrum -> IEIs -> third-cumulant-matched iid IEIs (clamped >0), rescaled to the input span, cumsum", lens=LENS6, n=2000,
                  nev=["rigidgate/run_gate.py:118-119", "surrogates.py:424-462"], win="L=40.0", wms=[40.0],
                  rig=("SUBPOISSON:iid-IEI renewal with GUE-matched first three cumulants; Sigma2(40)=10.57 < Poisson 40",
                       ["surrogates.py:433-436", "rigidgate/gate_measured.json (R3.extras.cumulant)"]),
                  cp=RG_CP + " R3 extras -> gate_probe.sigma2(cumulant, 40.0, 6) -> longrange_stats",
                  cp_gps=RG_CP + " R3 extras -> gate_probe.sigma2(cumulant, 40.0, 6)",
                  ev=["rigidgate/gate_probe.py:89-92", "surrogates.py:424-462"], via_gps=True))
    T.append(dict(key="r4_zeta", input="R4 zeta first 2000 zeros (RvM unfold), lens sweep",
                  source="/home/combust/fmexplorer/criticality_tool/zeros_2000.npy (2000 float64, 16128 bytes)",
                  kind="data",
                  pre="t~ = (g/2pi)*log(max(g/(2pi e), 1)) + 7/8 (run_gate.zeta_unfolded)",
                  lens="longrange_stats: np.sort -> unfold_empirical(deg) for deg in {6 (v_zeta), 3, 6, 10, 15 (lens sweep)} -> np.sort",
                  n=2000, nev=["rigidgate/run_gate.py:28-31", "lcap/validity_scales.json (zeta_first_2000.n = 2000)"],
                  win="L=40.0 (R4 band (2000, 40, 24, 6))", wms=[40.0], rig=("ZETA", ["rigidgate/run_gate.py:28-31"]),
                  cp=RG_CP + " R4 -> gate_probe.sigma2(zn, 40.0, deg) -> longrange_stats",
                  cp_gps=RG_CP + " R4 -> gate_probe.sigma2(zn, 40.0, deg), deg in {6, 3, 6, 10, 15}",
                  ev=["rigidgate/run_gate.py:143-157"], via_gps=True))
    r5 = [("r5_gue", "R5 battery: GUE", "cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(71000))", R_RMT_GUE, "rigidgate/run_gate.py:167"),
          ("r5_pois", "R5 battery: Poisson", "cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(72000))", R_POIS, "rigidgate/run_gate.py:168"),
          ("r5_ren", "R5 battery: Wigner renewal", "cross_substrate/longrange_discriminator.py:wigner_renewal(2000, default_rng(73000))", R_REN, "rigidgate/run_gate.py:169"),
          ("r5_anti", "R5 battery: antithetic decoy at f*", "rigidgate/gate_probe.py:antithetic_renewal(2000, 0.0556640625, default_rng(74000))",
           ("SUBPOISSON:permuted Wigner spacings at f*=0.0557 (sits inside the GUE band: z=+0.67)", ["rigidgate/gate_measured.json (R5.battery.antithetic_fstar)"]), "rigidgate/run_gate.py:170-171"),
          ("r5_clock", "R5 battery: clock", "np.arange(2000, dtype=float)", R_CLOCK, "rigidgate/run_gate.py:172"),
          ("r5_jit", "R5 battery: jittered clock", "np.sort(np.arange(2000) + default_rng(7).normal(0, 0.1, 2000)) (bit-identical to the R3 extra)", R_JIT, "rigidgate/run_gate.py:173-174"),
          ("r5_zeta", "R5 battery: zeta first 2000 (RvM unfold)", "/home/combust/fmexplorer/criticality_tool/zeros_2000.npy", ("ZETA", []), "rigidgate/run_gate.py:175")]
    for key, inp, src, rig, ln in r5:
        T.append(dict(key=key, input=inp, source=src, kind=("data" if "zeros_2000" in src else "generator"),
                      pre=("RvM unfold (run_gate.zeta_unfolded)" if "zeros" in src else "as generated"),
                      lens=LENS6, n=2000, nev=[ln, "rigidgate/run_gate.py:86"], win="L=40.0 (config C-zeta, band (2000, 40, 24, 6))",
                      wms=[40.0], rig=rig,
                      cp=RG_CP + f" R5 -> gate_probe.sigma2(pos, 40.0, 6) -> longrange_stats",
                      cp_gps=RG_CP + " R5 -> gate_probe.sigma2(pos, 40.0, 6)",
                      ev=["rigidgate/run_gate.py:165-182", ln], via_gps=True))
    return T


RG_T = rg_templates()

# ════════════════════ rigidgate/kag_gate.py templates ════════════════════
KG_CP = "rigidgate/kag_gate.py:main"
KG_T = [
    dict(key="kg_band_gue", input="KAG GUE reference band (same memo key as run_gate's)",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(90000+k)), k=0..23",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=CFG_N, nvo="per config (C-brocot/C-add5/C-zeta)",
         nev=["rigidgate/kag_gate.py:39-42", "rigidgate/kag_gate.py:49", "rigidgate/kag_gate.py:65"], win=CFG_W, wms=CFG_WMS,
         rig=R_RMT_GUE, cp=KG_CP + " -> gate_probe.bands(n, L, 24, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=["rigidgate/gate_probe.py:109-112", REF_SEEDS], via_gps=False),
    dict(key="kg_band_pois", input="KAG Poisson reference band",
         source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(92000+k)), k=0..23",
         pre="cumsum Exp(1)", lens=LENS6, n_values=CFG_N, nvo="per config", nev=["rigidgate/kag_gate.py:39-42"],
         win=CFG_W, wms=CFG_WMS, rig=R_POIS,
         cp=KG_CP + " -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats", ev=[REF_SEEDS], via_gps=False),
    dict(key="kg_gue", input="KAG GUE draws (16 per config; reused in witnesses A and C)",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(41000+k)), k=0..15",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=CFG_N, nvo="per config",
         nev=["rigidgate/kag_gate.py:51", "rigidgate/kag_gate.py:69"], win=CFG_W, wms=CFG_WMS, rig=R_RMT_GUE,
         cp=KG_CP + " -> gate_probe.gue_sample(n, L, 16, 41000, 6) -> gate_probe.sigma2 -> longrange_stats",
         cp_gps=KG_CP + " -> gate_probe.gue_sample(n, L, 16, 41000, 6) -> gate_probe.sigma2", ev=["rigidgate/gate_probe.py:133-140"], via_gps=True),
    dict(key="kg_pois", input="KAG Poisson draws (16 per config)",
         source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(42000+k)), k=0..15",
         pre="cumsum Exp(1)", lens=LENS6, n_values=CFG_N, nvo="per config", nev=["rigidgate/kag_gate.py:52-53"],
         win=CFG_W, wms=CFG_WMS, rig=R_POIS,
         cp=KG_CP + " -> gate_probe.sigma2(poisson_positions(...), L, 6) -> longrange_stats",
         cp_gps=KG_CP + " -> gate_probe.sigma2(poisson_positions(n, rng(42000+k)), L, 6)", ev=[POISPOS], via_gps=True),
    dict(key="kg_clock", input="KAG witness C: perfect clock per config",
         source="rigidgate/kag_gate.py:67 np.arange(n, dtype=float)", pre="none (integer lattice)", lens=LENS6,
         n_values=CFG_N, nvo="per config", nev=["rigidgate/kag_gate.py:64-68"], win=CFG_W, wms=CFG_WMS,
         rig=("LATTICE", ["rigidgate/kag_gate.py:67"]),
         cp=KG_CP + " witness C -> gate_probe.sigma2(clock, L, 6) -> longrange_stats",
         cp_gps=KG_CP + " witness C -> gate_probe.sigma2(clock, L, 6)",
         ev=["rigidgate/kag_measured.json (hyper_arm.*.clock_z)"], via_gps=True,
         notes="At C-brocot L=6.86 is non-integer on the integer lattice; at C-add5/C-zeta L=20/40 are integers (every window holds exactly L points)."),
]

# ════════════════════ lcap/policy_rederive60.py templates ════════════════════
LR_CP = "lcap/policy_rederive60.py:main -> sigma2_curves(sampler, n, 60, seed0)"
LR_W = "L_SCAN = [3, 5, 8, 12, 20, 30, 40, 50] at every n"
LR_WMS = [3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0]
LR_NEV = ["lcap/policy_rederive60.py:38-40", "lcap/policy_rederive60.py:90-95", "lcap/policy_rederive60.json (n_ref 60, n_test 60, L_scan)"]
LR_T = [
    dict(key="lr_ref", input="GUE reference draws (band), 60 per n",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(90000+k)), k=0..59 (via gate_probe re-export)",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=CFG_N, nvo="per n in N_GRID", nev=LR_NEV,
         win=LR_W, wms=LR_WMS, rig=R_RMT_GUE,
         cp=LR_CP.replace("sampler", "G.gue_positions").replace("seed0", "90000") + " -> gate_probe.sigma2(pts, L, 6) -> longrange_stats",
         cp_gps=LR_CP.replace("sampler", "G.gue_positions").replace("seed0", "90000") + " -> gate_probe.sigma2(pts, L, 6)",
         cp_s2c="lcap/policy_rederive60.py:main -> sigma2_curves(G.gue_positions, n, 60, 90000)",
         ev=["lcap/policy_rederive60.py:93", GUEPOS], via_gps=True, via_s2c=True,
         notes="Draws k=0..23 coincide with the memoized _reference_ensembles GUE band seeds (90000+k)."),
    dict(key="lr_gue", input="GUE test draws (disjoint), 60 per n",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(91000+k)), k=0..59",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=CFG_N, nvo="per n in N_GRID", nev=LR_NEV,
         win=LR_W, wms=LR_WMS, rig=R_RMT_GUE,
         cp="lcap/policy_rederive60.py:main -> sigma2_curves(G.gue_positions, n, 60, 91000) -> gate_probe.sigma2 -> longrange_stats",
         cp_gps="lcap/policy_rederive60.py:main -> sigma2_curves(G.gue_positions, n, 60, 91000) -> gate_probe.sigma2",
         cp_s2c="lcap/policy_rederive60.py:main -> sigma2_curves(G.gue_positions, n, 60, 91000)",
         ev=["lcap/policy_rederive60.py:94", GUEPOS], via_gps=True, via_s2c=True),
    dict(key="lr_goe", input="GOE test draws, 60 per n",
         source="lcap/policy.py:goe_positions(n, default_rng(92000+k)), k=0..59",
         pre="dense real-symmetric (A+A.T)/sqrt(2n), eigvalsh, semicircle-CDF unfold times n", lens=LENS6, n_values=CFG_N,
         nvo="per n in N_GRID", nev=LR_NEV, win=LR_W, wms=LR_WMS, rig=R_RMT_GOE,
         cp="lcap/policy_rederive60.py:main -> sigma2_curves(goe_positions, n, 60, 92000) -> gate_probe.sigma2 -> longrange_stats",
         cp_gps="lcap/policy_rederive60.py:main -> sigma2_curves(goe_positions, n, 60, 92000) -> gate_probe.sigma2",
         cp_s2c="lcap/policy_rederive60.py:main -> sigma2_curves(goe_positions, n, 60, 92000)",
         ev=["lcap/policy_rederive60.py:95", "lcap/policy.py:47-52"], via_gps=True, via_s2c=True,
         notes="Not shifted to start at 0 (unlike gue_positions); the deg-6 lens rescales anyway."),
]

# ════════════════════ lcap (policy / validity / zoo / run_lcap) for RECON_ZETA ════════════════════
L_ZETA = 5.992264919348891
LC_T = [
    dict(key="lp_band_gue", input="policy.py discrimination scan: GUE band at n=2000",
         source="cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(90000+k)), k=0..23",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n=2000, nev=["lcap/policy.py:38-43", "lcap/policy.py:60-61"],
         win="L_SCAN = [3, 5, 8, 12, 20, 30, 40, 50]", wms=[3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0], rig=R_RMT_GUE,
         cp="lcap/policy.py:main -> discrimination_L -> gate_probe.bands(2000, L, 24, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=["lcap/policy.py:55-77", REF_SEEDS], via_gps=False),
    dict(key="lp_band_pois", input="policy.py discrimination scan: Poisson band at n=2000",
         source="cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(92000+k)), k=0..23",
         pre="cumsum Exp(1)", lens=LENS6, n=2000, nev=["lcap/policy.py:40-42"],
         win="L_SCAN = [3, 5, 8, 12, 20, 30, 40, 50]", wms=[3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0], rig=R_POIS,
         cp="lcap/policy.py:main -> discrimination_L -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS], via_gps=False),
    dict(key="lp_goe", input="policy.py discrimination scan: GOE draws (6 per L)",
         source="lcap/policy.py:goe_positions(2000, default_rng(78000+k)), k=0..5",
         pre="dense GOE eigvalsh + semicircle unfold", lens=LENS6, n=2000, nev=["lcap/policy.py:40-43", "lcap/policy.py:63-64"],
         win="L_SCAN = [3, 5, 8, 12, 20, 30, 40, 50]", wms=[3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0], rig=R_RMT_GOE,
         cp="lcap/policy.py:main -> discrimination_L -> gate_probe.sigma2(goe_positions(2000, rng(78000+k)), L, 6) -> longrange_stats",
         cp_gps="lcap/policy.py:main -> discrimination_L -> gate_probe.sigma2(goe_positions(2000, rng(78000+k)), L, 6)",
         ev=["lcap/policy.py:47-52", "lcap/policy.py:63-65"], via_gps=True),
    dict(key="lv_band_gue", input="validity.py finite-n scale: GUE bands",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(90000+k)), k=0..15",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=[2000, 1200, 343], nvo="per n (gue_n2000 / gue_n1200 / gue_n343); L scan stops at the first L outside 10% of Mehta",
         nev=["lcap/validity.py:47-62", "lcap/validity.py:80-82", "lcap/validity_scales.json (scan keys)"],
         win="L scanned: n=2000 -> [2, 3, 5, 8, 12, 20, 30, 40, 50, 70]; n=1200 -> [2, 3, 5, 8, 12, 20, 30, 40]; n=343 -> [2, 3, 5, 8, 12]",
         wms=[2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0, 70.0], rig=R_RMT_GUE,
         cp="lcap/validity.py:main -> finite_n_scale(n, seeds=16, deg=6) -> gate_probe.bands(n, L, 16, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=["lcap/validity.py:39", REF_SEEDS], via_gps=False,
         notes="16 seeds here (not 24): different memo key from the gate bands."),
    dict(key="lv_band_pois", input="validity.py finite-n scale: Poisson bands",
         source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(92000+k)), k=0..15",
         pre="cumsum Exp(1)", lens=LENS6, n_values=[2000, 1200, 343], nvo="per n", nev=["lcap/validity.py:47-62"],
         win="as the GUE bands", wms=[2.0, 3.0, 5.0, 8.0, 12.0, 20.0, 30.0, 40.0, 50.0, 70.0], rig=R_POIS,
         cp="lcap/validity.py:main -> finite_n_scale -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS], via_gps=False),
]
ZOO_CP = "lcap/zoo_validate.py:main -> gate_probe.sigma2(gen(default_rng(77000+k)), L=40.0, 6), k=0..7"
for key, inp, src, rig, ln in [
        ("lz_gue", "zoo member gue_n2000 (8 draws)", "cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(77000+k))", R_RMT_GUE, "lcap/zoo_validate.py:67"),
        ("lz_goe", "zoo member goe (8 draws)", "lcap/zoo_validate.py:goe_positions(2000, default_rng(77000+k)) (same formula as lcap/policy.py:47-52)", ("RMT", ["lcap/zoo_validate.py:34-41"]), "lcap/zoo_validate.py:68"),
        ("lz_pois", "zoo member poisson (8 draws)", "cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(77000+k))", R_POIS, "lcap/zoo_validate.py:69"),
        ("lz_clock", "zoo member clock", "np.arange(2000, dtype=float) (identical for all 8 draws)", ("LATTICE", ["lcap/zoo_validate.py:70"]), "lcap/zoo_validate.py:70"),
        ("lz_jit", "zoo member jitter_clock (8 draws)", "np.sort(np.arange(2000) + default_rng(77000+k).normal(0, 0.1, 2000))", ("LATTICE", ["lcap/zoo_validate.py:71-72"]), "lcap/zoo_validate.py:71-72"),
        ("lz_ren", "zoo member wigner_renewal (8 draws)", "cross_substrate/longrange_discriminator.py:wigner_renewal(2000, default_rng(77000+k))", R_REN, "lcap/zoo_validate.py:73-74"),
        ("lz_farey", "zoo reported-only row: Farey F_100 gaps", "sessionK/farey_stride_calibrator.py:farey_spacings(Q) with Q stepped 80 -> 100 until >= 2000 gaps; first 2000 gaps / mean, cumsum",
         ("SUBPOISSON:Farey fractions (consecutive gaps 1/(q q'))", ["sessionK/farey_stride_calibrator.py:27-37", "lcap/zoo_validate.py:78-87"]), "lcap/zoo_validate.py:78-87")]:
    LC_T.append(dict(key=key, input=inp, source=src, pre="as generated" if key != "lz_farey" else "F_80 has 1966 gaps < 2000 so Q -> 100 (3044 gaps); sp[:2000]/mean; cumsum",
                     lens=LENS6, n=2000, nev=["lcap/zoo_validate.py:28", ln, "lcap/zoo_measured.json (members.*.L = 40.0)"],
                     win="L=40.0 (cap_for -> policy.json L_judge 40.0 for every member; goe uses gue_n2000; farey uses discrimination_L 40.0); band (2000, 40, 24, 6)",
                     wms=[40.0], rig=rig,
                     cp=(ZOO_CP if key != "lz_farey" else "lcap/zoo_validate.py:main -> gate_probe.sigma2(farey_points(), 40.0, 6)") + " -> longrange_stats",
                     cp_gps=(ZOO_CP if key != "lz_farey" else "lcap/zoo_validate.py:main -> gate_probe.sigma2(farey_points(), 40.0, 6)"),
                     ev=["lcap/zoo_validate.py:90-120", ln], via_gps=True,
                     notes=("REPORTED ONLY, no pass/fail weight (zoo_validate.py:122-136). Farey gaps n computed from the Farey count |F_Q|-1 = sum phi(k<=Q) (1966 at Q=80, 3044 at Q=100)." if key == "lz_farey" else "")))
LC_T += [
    dict(key="lz_band_gue", input="zoo GUE band (2000, 40, 24, 6) (same memo key as run_gate C-zeta)",
         source="cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(90000+k)), k=0..23",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n=2000, nev=["lcap/zoo_validate.py:28-30", "lcap/zoo_validate.py:95"],
         win="L=40.0", wms=[40.0], rig=R_RMT_GUE,
         cp="lcap/zoo_validate.py:main -> gate_probe.bands(2000, 40.0, 24, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS], via_gps=False),
    dict(key="lz_band_pois", input="zoo Poisson band (2000, 40, 24, 6)",
         source="cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(92000+k)), k=0..23",
         pre="cumsum Exp(1)", lens=LENS6, n=2000, nev=["lcap/zoo_validate.py:95"], win="L=40.0", wms=[40.0], rig=R_POIS,
         cp="lcap/zoo_validate.py:main -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS], via_gps=False,
         notes="Used: full_verdict reads pois_b['sigma2']['mean'] for the Poisson-side cells (zoo_validate.py:101-102)."),
    dict(key="ll_band_gue_z", input="run_lcap GUE band at zeta's L_judge (n=2000, L=5.99) (also the L3 power band)",
         source="cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(90000+k)), k=0..23",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n=2000,
         nev=["lcap/run_lcap.py:31", "lcap/run_lcap.py:39-42", "lcap/run_lcap.py:74", "lcap/lcap_measured.json (L3_power.zeta_first_2000)"],
         win=f"L = {L_ZETA} = ln(T/2pi) at T = 2515.29 (policy.json zeta_first_2000.L_judge, validity binds)", wms=[L_ZETA],
         rig=R_RMT_GUE,
         cp="lcap/run_lcap.py (module level) -> gate_probe.bands(2000, 5.9923, 24, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS, "lcap/policy.json (policy.zeta_first_2000)"], via_gps=False),
    dict(key="ll_band_pois_z", input="run_lcap Poisson band at (2000, 5.99)",
         source="cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(92000+k)), k=0..23",
         pre="cumsum Exp(1)", lens=LENS6, n=2000, nev=["lcap/run_lcap.py:74"], win=f"L = {L_ZETA}", wms=[L_ZETA], rig=R_POIS,
         cp="lcap/run_lcap.py -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats", ev=[REF_SEEDS], via_gps=False),
    dict(key="ll_band_other", input="run_lcap L3 power bands for gue_n343 and gue_n2000: GUE pole",
         source="cross_substrate/instrument_confound.py:gue_positions(n, default_rng(90000+k)), k=0..23",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LENS6, n_values=[343, 2000], nvo="per tag: gue_n343 (n=343, L=8.0), gue_n2000 (n=2000, L=40.0)",
         nev=["lcap/run_lcap.py:39-42"], win="gue_n343: L=8.0; gue_n2000: L=40.0", wms=[8.0, 40.0], rig=R_RMT_GUE,
         cp="lcap/run_lcap.py L3 -> gate_probe.bands(n, L, 24, 6) -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS, "lcap/lcap_measured.json (L3_power)"], via_gps=False),
    dict(key="ll_band_other_pois", input="run_lcap L3 power bands for gue_n343 and gue_n2000: Poisson pole (computed alongside)",
         source="cross_substrate/instrument_confound.py:poisson_positions(n, default_rng(92000+k)), k=0..23",
         pre="cumsum Exp(1)", lens=LENS6, n_values=[343, 2000], nvo="per tag: (343, 8.0), (2000, 40.0)",
         nev=["lcap/run_lcap.py:39-42"], win="gue_n343: L=8.0; gue_n2000: L=40.0", wms=[8.0, 40.0], rig=R_POIS,
         cp="lcap/run_lcap.py L3 -> gate_probe.bands -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS], via_gps=False),
    dict(key="ll_zeta", input="zeta first 2000 zeros (RvM unfold) at L_judge, lens sweep",
         source="/home/combust/fmexplorer/criticality_tool/zeros_2000.npy (2000 float64, 16128 bytes)", kind="data",
         pre="t~ = (g/2pi)*log(max(g/(2pi e), 1)) + 7/8", lens="longrange_stats: np.sort -> unfold_empirical(deg) for deg 6 (verdict) and 3, 6, 10, 15 (lens sweep) -> np.sort",
         n=2000, nev=["lcap/run_lcap.py:70-72", "lcap/validity_scales.json (zeta_first_2000.n = 2000)"],
         win=f"L = {L_ZETA}", wms=[L_ZETA], rig=("ZETA", []),
         cp="lcap/run_lcap.py (module level, zeta LAST) -> gate_probe.sigma2(zn, Lj, deg) -> longrange_stats",
         cp_gps="lcap/run_lcap.py (module level, zeta LAST) -> gate_probe.sigma2(zn, Lj, deg), deg in {6, 3, 6, 10, 15}",
         ev=["lcap/run_lcap.py:68-94", "lcap/lcap_measured.json (L1_rows.zeta_first_2000: z -9.10)"], via_gps=True),
]

# ════════════════════ longrange_audit.py (AUDIT_L=50) ════════════════════
LA_CP = "cross_substrate/longrange_audit.py:main -> _row -> longrange_discriminator.longrange_verdict(e, L=50, n_seeds=12, n_ref=2000) [unfold_deg default 6, unfold_bw None]"
LA_LENS = "longrange_verdict -> longrange_stats: np.sort -> unfold_empirical(deg=6) -> np.sort"
LA_WIN = "L = AUDIT_L = 50.0"
LA_NEV0 = ["cross_substrate/longrange_audit.py:28-30", "cross_substrate/longrange_audit.py:36"]
LA_T = [
    dict(key="la_gue", input="audit control: real GUE n=4000", source="cross_substrate/instrument_confound.py:gue_positions(4000, default_rng(0))",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LA_LENS, n=4000, nev=["cross_substrate/longrange_audit.py:66-69"] + LA_NEV0,
         win=LA_WIN, wms=[50.0], rig=R_RMT_GUE, cp=LA_CP + " -> longrange_stats", ev=["cross_substrate/longrange_audit.py:33-59"]),
    dict(key="la_pois", input="audit control: Poisson n=4000", source="cross_substrate/instrument_confound.py:poisson_positions(4000, default_rng(1))",
         pre="cumsum Exp(1)", lens=LA_LENS, n=4000, nev=["cross_substrate/longrange_audit.py:70"] + LA_NEV0,
         win=LA_WIN, wms=[50.0], rig=R_POIS, cp=LA_CP + " -> longrange_stats", ev=[]),
    dict(key="la_ren", input="audit control: Wigner-renewal decoy n=4000", source="cross_substrate/longrange_discriminator.py:wigner_renewal(4000, default_rng(2))",
         pre="iid Wigner-surmise spacings, cumsum", lens=LA_LENS, n=4000, nev=["cross_substrate/longrange_audit.py:71"] + LA_NEV0,
         win=LA_WIN, wms=[50.0], rig=R_REN, cp=LA_CP + " -> longrange_stats", ev=[WREN]),
    dict(key="la_z1", input="zeta_first_2000 (Odlyzko zeros1, RvM unfold)",
         source="/home/combust/fmexplorer/criticality_tool/data/odlyzko_zeros1.txt (np.loadtxt max_rows=2000)", kind="data",
         pre="run_phase18_finding_validation.load_zeta_first(n=2000): t~ = (g/2pi)log(max(g/(2pi e),1)) + 7/8", lens=LA_LENS, n=2000,
         nev=["cross_substrate/longrange_audit.py:75", "run_phase18_finding_validation.py:98-100"] + LA_NEV0,
         win=LA_WIN, wms=[50.0], rig=("ZETA", []), cp=LA_CP + " -> longrange_stats", ev=["run_phase18_finding_validation.py:92-100"]),
    dict(key="la_zh", input="zeta_high_height (Odlyzko zeros6, first 4000, spacing/mean unfold)",
         source="/home/combust/fmexplorer/criticality_tool/data/odlyzko_zeros6.txt (np.loadtxt max_rows=4000)", kind="data",
         pre="load_zeta_high(n=4000): sp = diff(z), sp>0, sp/sp.mean(), cumsum with leading 0 (4000 points if all diffs > 0)",
         lens=LA_LENS, n=4000, nev=["cross_substrate/longrange_audit.py:76", "run_phase18_finding_validation.py:103-118"] + LA_NEV0,
         win=LA_WIN, wms=[50.0], rig=("ZETA", []), cp=LA_CP + " -> longrange_stats", ev=["run_phase18_finding_validation.py:103-118"],
         notes="n = 4000 assuming no zero/negative consecutive differences in the first 4000 rows (sp>0 filter)."),
    dict(key="la_ec", input="lmfdb_ec_pooled (EC L-function zeros, per-curve unit-mean spacings pooled + shuffled)",
         source="/home/combust/fmexplorer/criticality_tool/data/lmfdb_zeros.json (3,234,057 bytes)", kind="data",
         pre="load_lmfdb_pooled: per curve (>=5 zeros) diff(sort(z)), >0, / per-curve mean; concatenate; default_rng(0).shuffle; truncate to N_EVENTS_CAP=8000; cumsum with leading 0",
         lens=LA_LENS, n=8001, nev=["run_phase18_finding_validation.py:74", "run_phase18_finding_validation.py:121-143", "cross_substrate/longrange_audit.py:77"],
         win=LA_WIN, wms=[50.0], rig=("ZETA", ["run_phase18_finding_validation.py:121-143"]), cp=LA_CP + " -> longrange_stats",
         ev=["run_phase18_finding_validation.py:121-143"],
         notes="n = 8000 capped spacings + leading 0 = 8001, on the reading that the file (3.2 MB of zero lists) holds far more than 8000 pooled spacings; not counted from data. The spacing ORDER is shuffled (rng 0), so the sequence is an iid-order pool of L-function spacings: class column follows the source rule (L-function zeros), but the order is not a spectrum's."),
    dict(key="la_dir", input="dirichlet_pooled (Dirichlet L-function zeros, per-character unit-mean spacings pooled + shuffled)",
         source="/home/combust/fmexplorer/criticality_tool/data/dirichlet_zeros.json (2,731,083 bytes)", kind="data",
         pre="load_dirichlet_pooled: per character diff(sort(z)) >0 / mean; concatenate; default_rng(0).shuffle; truncate to 8000; cumsum with leading 0",
         lens=LA_LENS, n=8001, nev=["run_phase18_finding_validation.py:74", "run_phase18_finding_validation.py:146-166", "cross_substrate/longrange_audit.py:78"],
         win=LA_WIN, wms=[50.0], rig=("ZETA", ["run_phase18_finding_validation.py:146-166"]), cp=LA_CP + " -> longrange_stats",
         ev=["run_phase18_finding_validation.py:146-166"],
         notes="n = 8001 on the same reading as lmfdb_ec_pooled (cap binds; not counted from data). Shuffled order."),
    dict(key="la_band_gue", input="audit GUE reference ensemble (n_e = min(n, 2000) = 2000 for every row)",
         source="cross_substrate/instrument_confound.py:gue_positions(2000, default_rng(90000+k)), k=0..11",
         pre="beta=2 tridiagonal + semicircle unfold", lens=LA_LENS, n=2000,
         nev=["cross_substrate/longrange_discriminator.py:310", "cross_substrate/longrange_audit.py:28-30"],
         win=LA_WIN, wms=[50.0], rig=R_RMT_GUE,
         cp="cross_substrate/longrange_audit.py:main -> _row -> longrange_verdict -> _reference_ensembles(2000, 50, 12, 6, None) -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS, REFENS], notes="One memoized ensemble shared by every audit row (all rows have n >= 2000)."),
    dict(key="la_band_pois", input="audit Poisson reference ensemble (n_e = 2000)",
         source="cross_substrate/instrument_confound.py:poisson_positions(2000, default_rng(92000+k)), k=0..11",
         pre="cumsum Exp(1)", lens=LA_LENS, n=2000, nev=["cross_substrate/longrange_discriminator.py:310"],
         win=LA_WIN, wms=[50.0], rig=R_POIS,
         cp="cross_substrate/longrange_audit.py:main -> _row -> longrange_verdict -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
]

# ════════════════════ longrange_discriminator.validate (script __main__) ════════════════════
VD_CP = "cross_substrate/longrange_discriminator.py:__main__ -> validate() -> longrange_verdict(pos, L=None -> matched_L(2500)=50, n_seeds=12) [unfold_deg 6, n_ref 3000 -> n_e 2500]"
VD_LENS = "longrange_stats: np.sort -> unfold_empirical(deg=6) -> np.sort"
VD_NEV = ["cross_substrate/longrange_discriminator.py:475-479", "cross_substrate/longrange_discriminator.py:300-301"]
VD_T = [
    dict(key="vd_gue", input="validate: real GUE n=2500", source="cross_substrate/instrument_confound.py:gue_positions(2500, default_rng(0))",
         pre="beta=2 tridiagonal + semicircle unfold", lens=VD_LENS, n=2500, nev=VD_NEV, win="L = matched_L(2500) = clip(50, 5, 50) = 50.0",
         wms=[50.0], rig=R_RMT_GUE, cp=VD_CP + " -> longrange_stats", ev=["cross_substrate/longrange_discriminator.py:466-497"]),
    dict(key="vd_ren", input="validate: Wigner-renewal decoy n=2500", source="cross_substrate/longrange_discriminator.py:wigner_renewal(2500, default_rng(1))",
         pre="iid Wigner-surmise spacings, cumsum", lens=VD_LENS, n=2500, nev=VD_NEV, win="L = 50.0", wms=[50.0], rig=R_REN,
         cp=VD_CP + " -> longrange_stats", ev=["cross_substrate/longrange_discriminator.py:479", "cross_substrate/longrange_discriminator.py:489"]),
    dict(key="vd_cum", input="validate: cumulant-matched surrogate of the real GUE draw", source="surrogates.py:cumulant_matched_events(real, rng=default_rng(2))",
         pre="iid third-cumulant-matched IEIs, span-rescaled, cumsum (n preserved)", lens=VD_LENS, n=2500, nev=VD_NEV + ["surrogates.py:449-462"],
         win="L = 50.0", wms=[50.0],
         rig=("SUBPOISSON:iid-IEI renewal with GUE-matched first three cumulants (no serial structure)", ["surrogates.py:433-436"]),
         cp=VD_CP + " -> longrange_stats", ev=["cross_substrate/longrange_discriminator.py:499-501"]),
    dict(key="vd_band_gue", input="validate: GUE reference ensemble (n_e = 2500)", source="cross_substrate/instrument_confound.py:gue_positions(2500, default_rng(90000+k)), k=0..11",
         pre="beta=2 tridiagonal + semicircle unfold", lens=VD_LENS, n=2500, nev=["cross_substrate/longrange_discriminator.py:310", "cross_substrate/longrange_discriminator.py:476"],
         win="L = 50.0", wms=[50.0], rig=R_RMT_GUE,
         cp="cross_substrate/longrange_discriminator.py:validate -> longrange_verdict -> _reference_ensembles(2500, 50, 12, 6, None) -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
    dict(key="vd_band_pois", input="validate: Poisson reference ensemble (n_e = 2500)", source="cross_substrate/instrument_confound.py:poisson_positions(2500, default_rng(92000+k)), k=0..11",
         pre="cumsum Exp(1)", lens=VD_LENS, n=2500, nev=["cross_substrate/longrange_discriminator.py:310"], win="L = 50.0", wms=[50.0], rig=R_POIS,
         cp="cross_substrate/longrange_discriminator.py:validate -> longrange_verdict -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
]

# ════════════════════ trial_psth_unfold.py (__main__ decoy battery) ════════════════════
TP_CP = "cross_substrate/trial_psth_unfold.py:__main__ -> decoy_battery(starts, stops, conds) -> _impose_stimulus(sampler, ..., default_rng(7)) -> psth_unfold -> longrange_verdict(u, L=50, n_seeds=10, unfold_deg=None, ref_n=1500)"
TP_LENS = "no lens: unfold_deg=None and unfold_bw=None, so longrange_stats only sorts (psth_unfold output is already unit-mean)"
TP_SRC_TAIL = " with N = int(Lambda_total), Lambda built from base 8/s x orientation tuning x (1 + 0.6 cos(2 pi tf tau)) over the drifting-gratings presentations of the FIRST Allen NWB (sorted glob ~/fmexplorer/allen_cache/session_*/session_*.nwb)"
TP_NOTE = ("n not established: N = int(Lambda_total) depends on the first Allen session's presentation durations and orientation/TF mix (trial_psth_unfold.py:89-102); "
           "after psth_unfold (leave-one-out condition PSTH, K=10 bins) the count is N minus zero-diff duplicates. No recorded output gives it.")
TP_T = [
    dict(key="tp_gue", input="trial-PSTH decoy battery: GUE intrinsic + imposed stimulus, PSTH-unfolded",
         source="cross_substrate/instrument_confound.py:gue_positions(N, default_rng(7))" + TP_SRC_TAIL, kind="derived",
         pre="intrinsic GUE scaled to [0, Lambda_total], inverse time-rescaled to concatenated presentation time, split per presentation, psth_unfold (LOO condition PSTH, unit-mean)",
         lens=TP_LENS, n=None, nev=["cross_substrate/trial_psth_unfold.py:98-104", "cross_substrate/trial_psth_unfold.py:122-124"],
         win="L = 50.0", wms=[50.0], rig=("RMT", ["cross_substrate/trial_psth_unfold.py:117"]), cp=TP_CP + " -> longrange_stats",
         ev=["cross_substrate/trial_psth_unfold.py:36-75", "cross_substrate/trial_psth_unfold.py:79-113"], notes=TP_NOTE),
    dict(key="tp_pois", input="trial-PSTH decoy battery: Poisson intrinsic + imposed stimulus, PSTH-unfolded",
         source="cross_substrate/instrument_confound.py:poisson_positions(N, default_rng(7))" + TP_SRC_TAIL, kind="derived",
         pre="as the GUE row", lens=TP_LENS, n=None, nev=["cross_substrate/trial_psth_unfold.py:98-104"], win="L = 50.0", wms=[50.0],
         rig=("NONRIGID:Poisson generator under an imposed-then-removed stimulus rate", ["cross_substrate/instrument_confound.py:211-213", "cross_substrate/trial_psth_unfold.py:117"]),
         cp=TP_CP + " -> longrange_stats", ev=["cross_substrate/trial_psth_unfold.py:116-125"], notes=TP_NOTE),
    dict(key="tp_ren", input="trial-PSTH decoy battery: Wigner-renewal intrinsic + imposed stimulus, PSTH-unfolded",
         source="cross_substrate/longrange_discriminator.py:wigner_renewal(N, default_rng(7))" + TP_SRC_TAIL, kind="derived",
         pre="as the GUE row", lens=TP_LENS, n=None, nev=["cross_substrate/trial_psth_unfold.py:98-104"], win="L = 50.0", wms=[50.0],
         rig=R_REN, cp=TP_CP + " -> longrange_stats", ev=["cross_substrate/trial_psth_unfold.py:116-125"], notes=TP_NOTE),
    dict(key="tp_band_gue", input="trial-PSTH battery GUE reference ensemble (ref_n = 1500, no lens)",
         source="cross_substrate/instrument_confound.py:gue_positions(1500, default_rng(90000+k)), k=0..9",
         pre="beta=2 tridiagonal + semicircle unfold", lens=TP_LENS, n=1500, nev=["cross_substrate/trial_psth_unfold.py:116", "cross_substrate/longrange_discriminator.py:310"],
         win="L = 50.0", wms=[50.0], rig=R_RMT_GUE,
         cp="cross_substrate/trial_psth_unfold.py:decoy_battery -> longrange_verdict -> _reference_ensembles(1500, 50, 10, None, None) -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
    dict(key="tp_band_pois", input="trial-PSTH battery Poisson reference ensemble (ref_n = 1500, no lens)",
         source="cross_substrate/instrument_confound.py:poisson_positions(1500, default_rng(92000+k)), k=0..9",
         pre="cumsum Exp(1)", lens=TP_LENS, n=1500, nev=["cross_substrate/trial_psth_unfold.py:116"], win="L = 50.0", wms=[50.0], rig=R_POIS,
         cp="cross_substrate/trial_psth_unfold.py:decoy_battery -> longrange_verdict -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
]

# ════════════════════ neural audits (RECON_NEURAL) ════════════════════
AL_CP = "cross_substrate/longrange_allen_audit.py:main -> collect -> longrange_discriminator.longrange_verdict(tr, L=50, n_seeds=12, unfold_deg=6, ref_n=1500) and unfolding_sensitivity(tr, degs=(3,6,10), n_seeds=12, L=50, ref_n=1500) -> longrange_verdict"
AL_LENS = "longrange_stats: np.sort -> unfold_empirical(deg) with deg 6 (verdict) and 3, 6, 10 (sensitivity) -> np.sort"
AL_SRC = ("~/fmexplorer/allen_cache/session_*/session_*.nwb (outside the criticality_tool tree); units in the 111-unit OSI parquet data/phase24_results/h1_allen_comparison.parquet; "
          "cross_substrate/allen_osi_gap.py:gratings_train (gap-removed concatenation of drifting-gratings presentations, seconds)")
AL_SUPER_RIG = ("NONRIGID:longrange_verdict SUPER_POISSON (Sigma2(50) > 1.5x Poisson mean) for these 93 cells, recorded per cell",
                ["cross_substrate/longrange_allen_cells.parquet (longrange == SUPER_POISSON, 93 rows)", "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:363-364"])
NEU_T = [
    dict(key="al_super", input="Allen V1 gratings trains, the 93 cells read SUPER_POISSON", source=AL_SRC, kind="data",
         pre="tr = gratings_train[:4000] (contiguous first 4000 if longer); kept if enough_for_longrange (n >= 200)", lens=AL_LENS,
         n_range=[381, 4000], nvo="per cell (93 cells, all session_732592105; 46 of the 100 cells hit the 4000 cap)",
         nev=["cross_substrate/longrange_allen_audit.py:49", "cross_substrate/longrange_allen_audit.py:66-69", "cross_substrate/longrange_allen_cells.parquet (column n)"],
         win="L = 50.0 (fixed)", wms=[50.0], rig=AL_SUPER_RIG, cp=AL_CP + " -> longrange_stats",
         ev=["cross_substrate/longrange_allen_audit.py:52-82", "cross_substrate/allen_osi_gap.py:48-63"]),
    dict(key="al_other", input="Allen V1 gratings trains, the 7 cells NOT read SUPER_POISSON (5 POISSON_INDEP, 2 INTERMEDIATE)", source=AL_SRC, kind="data",
         pre="tr = gratings_train[:4000]; kept if n >= 200", lens=AL_LENS, n_values=[233, 271, 294, 339, 373, 374, 473],
         nvo="per cell (unit_ids 915960825, 915960693, 915961104, 915960848, 915961088, 915960768, 915961098; session_732592105)",
         nev=["cross_substrate/longrange_allen_cells.parquet (column n)"], win="L = 50.0", wms=[50.0],
         rig=("UNCLEAR", ["cross_substrate/longrange_allen_cells.parquet (longrange in {POISSON_INDEP, INTERMEDIATE})"]),
         cp=AL_CP + " -> longrange_stats", ev=["cross_substrate/longrange_allen_audit.py:52-82"],
         notes="Neural trains with no recorded super-Poisson measurement: UNCLEAR by rule."),
    dict(key="al_band_gue", input="Allen audit GUE reference ensemble (ref_n = 1500)", source="cross_substrate/instrument_confound.py:gue_positions(1500, default_rng(90000+k)), k=0..11",
         pre="beta=2 tridiagonal + semicircle unfold", lens=AL_LENS, n=1500, nev=["cross_substrate/longrange_allen_audit.py:47-48"],
         win="L = 50.0", wms=[50.0], rig=R_RMT_GUE,
         cp="cross_substrate/longrange_allen_audit.py:collect -> longrange_verdict / unfolding_sensitivity -> _reference_ensembles(1500, 50, 12, deg in {6, 3, 10}, None) -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
    dict(key="al_band_pois", input="Allen audit Poisson reference ensemble (ref_n = 1500)", source="cross_substrate/instrument_confound.py:poisson_positions(1500, default_rng(92000+k)), k=0..11",
         pre="cumsum Exp(1)", lens=AL_LENS, n=1500, nev=["cross_substrate/longrange_allen_audit.py:47-48"], win="L = 50.0", wms=[50.0], rig=R_POIS,
         cp="cross_substrate/longrange_allen_audit.py:collect -> longrange_verdict / unfolding_sensitivity -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
]
HC_CP = "cross_substrate/longrange_neural_audit.py:main -> longrange_verdict(spk, L=50, n_seeds=12, unfold_deg=6, ref_n=1200) and unfolding_sensitivity(spk, degs=(3,6,10), n_seeds=12, L=50, ref_n=1200) -> longrange_verdict"
HC_SRC = ("~/fmexplorer/crcns_cache/sessions/<topdir>/<session>/*.res.* (23 cached hc-3 sessions; outside the criticality_tool tree), parsed by "
          "cross_substrate/hc3_instrument_pass.py:parse_units; units in EC/CA1/CA3/DG with >= 200 spikes")
NEU_T += [
    dict(key="hc_super", input="hc-3 cells read SUPER_POISSON (702 of 783)", source=HC_SRC, kind="data",
         pre="spk = sort(unit spikes)[:3000] (contiguous first 3000), kept if >= 200 events", lens=AL_LENS.replace("deg 6 (verdict) and 3, 6, 10", "deg 6 (verdict) and 3, 6, 10"),
         n_range=[200, 3000], nvo="per cell (783 cells over 23 sessions; per-cell n not recorded in a committed file)",
         nev=["cross_substrate/longrange_neural_audit.py:45", "cross_substrate/longrange_neural_audit.py:79", "cross_substrate/longrange_neural_audit.py:87-91",
              "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:303"],
         win="L = 50.0 (fixed)", wms=[50.0],
         rig=("NONRIGID:longrange_verdict SUPER_POISSON on these cells (702/783), 664 of them lens-invariant",
              ["cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:316", "cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:303"]),
         cp=HC_CP + " -> longrange_stats", ev=["cross_substrate/longrange_neural_audit.py:66-100"],
         notes="The run left no per-cell artifact (rows printed only), so which cells are the 702 is not recoverable from the record; the 57 NNS Poisson-pole cells the verdict (c) reads (41 SUPER, 9 INTERMEDIATE, 7 POISSON_INDEP) straddle this row and the next."),
    dict(key="hc_other", input="hc-3 cells NOT read SUPER_POISSON (81 of 783)", source=HC_SRC, kind="data",
         pre="spk = sort(unit spikes)[:3000], >= 200 events", lens=AL_LENS, n_range=[200, 3000], nvo="per cell",
         nev=["cross_substrate/longrange_neural_audit.py:45", "cross_substrate/longrange_neural_audit.py:79"],
         win="L = 50.0", wms=[50.0], rig=("UNCLEAR", ["cross_substrate/INSTRUMENT_CONFOUND_FINDINGS.md:309-311"]),
         cp=HC_CP + " -> longrange_stats", ev=["cross_substrate/longrange_neural_audit.py:66-100"],
         notes="Neural trains without a recorded super-Poisson measurement: UNCLEAR by rule. Includes the 9 INTERMEDIATE + 7 POISSON_INDEP Poisson-pole cells of verdict (c)."),
    dict(key="hc_band_gue", input="hc-3 audit GUE reference ensemble (REF_N = 1200)", source="cross_substrate/instrument_confound.py:gue_positions(1200, default_rng(90000+k)), k=0..11",
         pre="beta=2 tridiagonal + semicircle unfold", lens=AL_LENS, n=1200, nev=["cross_substrate/longrange_neural_audit.py:46-48"], win="L = 50.0", wms=[50.0], rig=R_RMT_GUE,
         cp="cross_substrate/longrange_neural_audit.py:main -> longrange_verdict / unfolding_sensitivity -> _reference_ensembles(1200, 50, 12, deg in {6, 3, 10}, None) -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
    dict(key="hc_band_pois", input="hc-3 audit Poisson reference ensemble (REF_N = 1200)", source="cross_substrate/instrument_confound.py:poisson_positions(1200, default_rng(92000+k)), k=0..11",
         pre="cumsum Exp(1)", lens=AL_LENS, n=1200, nev=["cross_substrate/longrange_neural_audit.py:46-48"], win="L = 50.0", wms=[50.0], rig=R_POIS,
         cp="cross_substrate/longrange_neural_audit.py:main -> longrange_verdict / unfolding_sensitivity -> _reference_ensembles -> _ensemble -> longrange_stats",
         ev=[REF_SEEDS]),
]

# ════════════════════ pvc-11 (phase2b_recompute) ════════════════════
PB_CP = "cross_substrate/phase2b_recompute.py:main -> recompute_pvc11 -> _matched_axes(pos) -> axes.compute_family_II(pos) [L=None -> matched_L(n)]"
PB_SRC = ("/home/combust/fmexplorer/criticality_tool/data/pvc-11/data_and_scripts (phase22a/loader.py:32 PVC11_ROOT) via phase22a/loader.load(rec).concatenated_spikes(u) "
          "(trials stitched end-to-end, gap 0)")
PB_PRE = ("phase22a/ars_classify.py:unfold_unit_mean: diff, >0, stride-decimate sp[::sp.size//1500] when sp.size > 1500, divide by the GLOBAL mean spacing, cumsum with leading 0 (positions unit-mean)")
PB_T = [
    dict(key="pb_clust", input="pvc-11 per-unit concatenated trains, 1,152 cells measured clustered (Brody q < 0)", source=PB_SRC, kind="data",
         pre=PB_PRE, lens="compute_family_II passes the unit-mean positions straight to the site",
         n_range=[1030, 2979], nvo="per cell (1,152 records; n = extraction_audit.n_events_used)",
         nev=["cross_substrate/coordinates/pvc-11.jsonl (extraction_audit.n_events_used, min 1030 max 2979)", "phase22a/ars_classify.py:37-48",
              "cross_substrate/phase2b_recompute.py:114-115"],
         win="L = matched_L(n) = clip(0.02 n, 5, 50) -> 20.6 .. 50 (n >= 2500 -> 50)", wms=[20.6, 50.0],
         rig=("NONRIGID:pvc-11 99.4% clustered (I.8_brody_q_unbounded < 0 on these 1,152 records); tier-2 long-range reads pvc-11 SUPER_POISSON, lens-invariant",
              ["EPISTEMIC_STATE.md:2336-2338", "cross_substrate/coordinates/pvc-11.jsonl (I.8_brody_q_unbounded)", "verify/00-summary.md:32-33"]),
         cp=PB_CP, ii2note="II2_delta3_at_L receives the same positions: compute_family_II calls II1 and II2 with the same array and L=None (axes.py:427-433).", ev=["cross_substrate/phase2b_recompute.py:59-66", "cross_substrate/phase2b_recompute.py:105-118", "cross_substrate/axes.py:427-433"],
         notes="The stride cap leaves 1501..3000 spacings undecimated (sp.size//1500 = 1), hence n up to 2979."),
    dict(key="pb_other", input="pvc-11 per-unit concatenated trains, the 7 cells NOT measured clustered (Brody q >= 0)", source=PB_SRC, kind="data",
         pre=PB_PRE, lens="compute_family_II passes the unit-mean positions straight to the site", n_values=[1512, 1519, 1536, 1541, 1550, 1606, 1655],
         nvo=("per cell: monkey5_spontaneous/M5_ch032_u2 (1536), monkey5_spontaneous/M5_ch086_u2 (1655), monkey1_gratings/M1_ch057_u1 (1512), monkey2_gratings/M2_ch017_u1 (1550), "
              "monkey2_gratings/M2_ch060_u1 (1606), monkey3_gratings/M3_ch090_u1 (1541), monkey2_gratings_movie/M2_ch032_u2 (1519)"),
         nev=["cross_substrate/coordinates/pvc-11.jsonl (extraction_audit.n_events_used)"],
         win="L = matched_L(n) = 0.02 n -> 30.24 .. 33.10", wms=[30.24, 30.38, 30.72, 30.82, 31.0, 32.12, 33.1],
         rig=("UNCLEAR", ["cross_substrate/coordinates/pvc-11.jsonl (I.8_brody_q_unbounded >= 0 on these 7)"]),
         cp=PB_CP, ii2note="II2_delta3_at_L receives the same positions: compute_family_II calls II1 and II2 with the same array and L=None (axes.py:427-433).", ev=["cross_substrate/phase2b_recompute.py:105-118"],
         notes="Neural trains without a recorded clustered/super-Poisson measurement: UNCLEAR by rule."),
]

# ════════════════════ fano_curve inputs ════════════════════
FANO_PRE = ("joint_q_profile(t, q_max=30): for each q=1..30, for each a in A(q) = {1<=a<=30, gcd(a,q)=1} (|A(q)| from 8 at q=30 to 30 at q=1): "
            "passage = sort(t*a/q - 1)[>0]; sp = diff(passage)/mean; pool over a; t_synth = cumsum(pooled_sp) when >= 50 spacings -> fano_curve(t_synth)")
FANO_WIN = ("non-overlapping bins; T on geomspace(2*mean_sp, 0.5*duration, 30) plus F at T = 1, 5, 20 mean spacings (mean_sp = 1 exactly: every pooled chunk is unit-mean)")
FANO_NOTE = ("n per call: n(q) = sum over a in A(q) of (#{t_i > q/a} - 1). Every pooled chunk is the SAME normalised spacing sequence (diff(t*a/q) = (a/q) diff(t)) "
             "minus the events with t <= q/a, so t_synth is |A(q)| near-identical blocks of length ~n concatenated: a long-period (~n mean spacings) repetition that "
             "windows up to 0.5*duration can span.")


def fano_rows(claim, items, ovp="no"):
    for it in items:
        row(claim, E_FANO, it["cp"], it["input"], it["source"], it.get("kind", "derived"),
            it["pre"] + "; then " + FANO_PRE, n=it.get("n"), n_values=it.get("n_values"), n_range=it.get("n_range"),
            n_varies_over=it.get("nvo", "per q band (q=1..30)"), n_evidence=it["nev"] + ["arithmetic_toolkit.py:752-787", "pll_bank.py:374-396"],
            windows=FANO_WIN, windows_ms=it.get("wms"), rigidity=it["rig"][0], rigidity_evidence=it["rig"][1],
            on_verdict_path=it.get("ovp", ovp), evidence=it.get("ev", []), notes=(it.get("notes", "") + " " + FANO_NOTE).strip())


PVC_FANO = dict(
    cp="phase22a/h1_per_unit_ars.py:main -> _classify_one (pooled) -> phase22a/ars_classify.classify(ev) -> arithmetic_toolkit.joint_q_profile(ev_unit, q_max=30) -> fano_curve(t_synth)",
    input="t_synth per q band of pvc-11 per-unit pooled concatenated trains (1,159 units)", source=PB_SRC,
    pre="classify: unfold_unit_mean(ev) (global mean, stride cap 1500); n_used per unit 1030..2979",
    n_range=[8180, 89310], nvo="per q band and per unit (|A(q)| x ~n_used); approximate bounds 8*(1030-1)-~50 .. 30*(2979-2)",
    nev=["cross_substrate/coordinates/pvc-11.jsonl (extraction_audit.n_events_used 1030..2979)", "phase22a/ars_classify.py:32-34", "phase22a/ars_classify.py:99-105"],
    wms=[1.0, 5.0, 20.0],
    rig=("UNCLEAR", ["EPISTEMIC_STATE.md:2336-2338"]),
    ev=["phase22a/h1_per_unit_ars.py:47-63", "phase22a/h1_per_unit_ars.py:82-118", "phase22a/ars_classify.py:78-129", "cross_substrate/harvest.py:134-150"],
    notes="Source cells are recorded clustered (EPISTEMIC_STATE.md:2337, 99.4%), but the site's input is the block-repeated t_synth, not the train; class left UNCLEAR. fano output (F_T1_q/F_T5_q) is not read by the quadrant rule or by ks_gue_med.")

# ════════════════════ quadrant_marginal_test.py fano inputs ════════════════════
QM_CP = "cross_substrate/quadrant_marginal_test.py:main -> assess / metric_sanity -> quadrants_of(t) -> arithmetic_toolkit.joint_q_profile(t, q_max=30) -> fano_curve(t_synth)"
QM_REC = "cross_substrate/quadrant_marginal_test.parquet (n per row)"


def qm_items():
    I = []
    def add(inp, src, kind, pre, n, rig, lns, notes="", nr=None, nvals=None, nvo=None, ovp="no"):
        if n is not None:
            lo, hi = 8 * (n - 1), 30 * (n - 1)
            nr2 = [lo, hi]
        else:
            nr2 = nr
        I.append(dict(cp=QM_CP, input=inp, source=src, kind=kind, pre=pre, n=None, n_range=nr2,
                      nvo=nvo or f"per q band: |A(q)| x (n-1) with n = {n} (minus events with t <= q/a)",
                      nev=lns + [QM_REC], wms=[1.0, 5.0, 20.0], rig=rig, ev=lns, notes=notes, ovp=ovp))
    add("metric_sanity: Poisson n=2000", "np.cumsum(default_rng(20260604).exponential(1.0, 2000)) (first draw of the shared rng)", "generator",
        "none", 2000, ("UNCLEAR", ["cross_substrate/quadrant_marginal_test.py:187"]), ["cross_substrate/quadrant_marginal_test.py:182-189"],
        notes="Base is a Poisson generator, but the site sees the block-repeated t_synth (see the note), so not NONRIGID by rule.")
    add("anchor periodic_q7 (and metric/assess) n=2000", "cross_substrate/quadrant_marginal_test.py:gen_periodic_q7(0): sort(arange(1,2001)*7 + 0.05*N(0,1))", "generator",
        "none", 2000, ("LATTICE", ["cross_substrate/quadrant_marginal_test.py:98-100"]), ["cross_substrate/quadrant_marginal_test.py:204-208"])
    add("anchor rigid_grid_jittered n=2000", "cross_substrate/quadrant_marginal_test.py:gen_rigid_grid_jittered(0): sort(arange(1,2001)*7 + U(-1,1))", "generator",
        "none", 2000, ("LATTICE", ["cross_substrate/quadrant_marginal_test.py:103-105"]), ["cross_substrate/quadrant_marginal_test.py:204-208"])
    add("anchor block_regime n=2000", "cross_substrate/quadrant_marginal_test.py:gen_block_regime(0): cumsum(Exp(0.3) x1000 then Exp(5.0) x1000)", "generator",
        "none", 2000, ("UNCLEAR", ["cross_substrate/quadrant_marginal_test.py:108-119"]), ["cross_substrate/quadrant_marginal_test.py:204-208"],
        notes="Two-rate Poisson blocks (super-Poisson by construction) but block-repeated t_synth at the site; fast block t<=30 drops ~100 events for small a/q.")
    add("zeta_zeros n=2000 (RvM unfold) [assess + metric_sanity]", "/home/combust/fmexplorer/criticality_tool/data/odlyzko_zeros1.txt (max_rows=2000)", "data",
        "t~ = (g/2pi)log(max(g/(2pi e),1)) + 7/8", 2000, ("ZETA", []), ["cross_substrate/quadrant_marginal_test.py:54-57", "cross_substrate/quadrant_marginal_test.py:188", "cross_substrate/quadrant_marginal_test.py:211-215"],
        notes="Run twice (metric_sanity and assess), same input.")
    add("prime_gaps: first 3000 primes (raw, no unfold)", "sympy.prime(i), i=1..3000 (cross_substrate/quadrant_marginal_test.py:60-62)", "generator",
        "none (raw primes)", 3000, ("UNCLEAR", ["cross_substrate/quadrant_marginal_test.py:60-62"]), ["cross_substrate/quadrant_marginal_test.py:60-62", "cross_substrate/quadrant_marginal_test.py:211-215"])
    add("solar_flares: first 3000 GOES tpeak (seconds) [assess + metric_sanity]", "/home/combust/fmexplorer/criticality_tool/data/solar_flares_plutino_1986_2023.csv (358,886 lines incl. header)", "data",
        "pd.to_datetime(tpeak) -> s, sort, first 3000", 3000,
        ("UNCLEAR", ["phase32b/RAIL_AS_DETECTOR.md:33-37", "RESULTS.md:2056"]),
        ["cross_substrate/quadrant_marginal_test.py:65-69", "cross_substrate/quadrant_marginal_test.py:189", "cross_substrate/quadrant_marginal_test.py:211-215"],
        notes="Solar flares are recorded clustered (phase32b/RAIL_AS_DETECTOR.md:37; RESULTS.md:2056 super-Poisson F(T)), but the site sees block-repeated t_synth; raw seconds so n(q) = |A(q)|*(n-1) exactly.")
    I.append(dict(cp=QM_CP, input="allen_V1: 20 units of the first Allen NWB with >= 1500 spikes in the gratings interval (first 3000 each)",
                  source="~/fmexplorer/allen_cache/session_*/session_*.nwb (sorted glob [0]); units/spike_times within [first gratings start, last gratings stop]",
                  kind="data", pre="raw spike times (s), first 3000 (CAP); all units of the session, not only V1", n=None, n_range=[8 * 1540, 30 * 2999],
                  nvo="per unit (n in [1541, 3000]; 17 of 20 at 3000) and per q band (|A(q)| x (n-1))",
                  nev=["cross_substrate/quadrant_marginal_test.py:72-93", "cross_substrate/quadrant_marginal_allen_cells.parquet (n: 1541, 1732, 2264, 3000 x17)"],
                  wms=[1.0, 5.0, 20.0], rig=("UNCLEAR", ["cross_substrate/quadrant_marginal_test.py:72-93"]),
                  ev=["cross_substrate/quadrant_marginal_test.py:219-233"], notes="Neural trains, no recorded super-Poisson citation for these 20 units (they are not the longrange_allen_audit cells).", ovp="no"))
    I.append(dict(cp=QM_CP + " (assess: 4 order_scramble twins per substrate from the shared rng 20260604)",
                  input="order-scramble twins of every assessed substrate above (anchors, zeta, primes, solar, 20 Allen units), 4 each",
                  source="cross_substrate/quadrant_marginal_test.py:order_scramble(t, rng): permute the positive ISIs, re-cumsum from t[0]",
                  kind="derived", pre="ISI multiset preserved, serial order destroyed (n preserved minus zero ISIs)", n=None,
                  n_range=[8 * 1540, 30 * 2999], nvo="per substrate (n of its base) and per q band",
                  nev=["cross_substrate/quadrant_marginal_test.py:131-135", "cross_substrate/quadrant_marginal_test.py:159-162"],
                  wms=[1.0, 5.0, 20.0], rig=("UNCLEAR", ["cross_substrate/quadrant_marginal_test.py:131-135"]),
                  ev=["cross_substrate/quadrant_marginal_test.py:147-169"],
                  notes="Renewal twins of mixed bases (lattice-marginal anchors stay near-lattice; zeta twin is a GUE-marginal renewal; solar/Allen twins are overdispersed renewals); one row for all, class UNCLEAR. Scramble agreement (verdict (b)) is computed from quadrant labels, not from fano.",
                  ovp="no"))
    return I


# ════════════════════ rf_decoy_battery.py fano inputs ════════════════════
RF_CP = "cross_substrate/rf_decoy_battery.py:__main__ -> run_ground_truth_and_decoy / calibrate_floor / run_apparatus_gate -> aq_profile(t) -> arithmetic_toolkit.joint_q_profile(t, q_max=30) -> fano_curve(t_synth)"


def rf_items():
    I = []
    cal = [("poisson", "extractor_distinctness.py:_gen_poisson(s, n=400)", ("UNCLEAR", ["extractor_distinctness.py:60-62"]), "Poisson generator base; block-repeated t_synth at the site"),
           ("beta=1_GOE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 1, s)", ("RMT", ["signal_gen.py:118-143"]), ""),
           ("beta=2_GUE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 2, s)", ("RMT", ["signal_gen.py:118-143"]), ""),
           ("beta=4_GSE", "signal_gen.py:make_beta_ensemble_eigenvalues(400, 4, s)", ("RMT", ["signal_gen.py:118-143"]), ""),
           ("zeta_first_400", "extractor_distinctness.py:_load_zeta(s, n=400) from data/odlyzko_zeros1.txt (seed unused)", ("ZETA", []), ""),
           ("uniform_jitter", "signal_gen.py:make_uniform_jitter(400, 0.10, s)", ("LATTICE", ["signal_gen.py:195-209"]), ""),
           ("periodic_q7", "extractor_distinctness.py:_gen_periodic(s, period=7.0, jitter=0.05, n=400)", ("LATTICE", ["extractor_distinctness.py:65-69"]), ""),
           ("mixed_q7_q12", "extractor_distinctness.py:_gen_mixed(s, n=400): jittered 7- and 12-lattices (160 each) + Exp(7) background (120), sorted, first 400", ("LATTICE", ["extractor_distinctness.py:72-84"]), "superposed lattices plus a Poisson background"),
           ("rigid_grid_jittered", "cross_substrate/rf_decoy_battery.py:_gen_rigid_grid_jittered(s): sort(arange(1,401)*7 + U(-1,1))", ("LATTICE", ["cross_substrate/rf_decoy_battery.py:69-80"]), "")]
    for name, src, rig, nt in cal:
        I.append(dict(cp=RF_CP, input=f"calibrator {name} (n=400, seeds 0..7)", source=src, kind=("data" if "zeta" in name else "generator"),
                      pre="sorted", n=None, n_range=[8 * 399, 30 * 399], nvo="per q band (|A(q)| x 399, minus events with t <= q/a) and per seed 0..7",
                      nev=["calibrator_panel.py:52", "calibrator_panel.py:59-69", "cross_substrate/rf_decoy_battery.py:66"],
                      wms=[1.0, 5.0, 20.0], rig=rig, ev=["cross_substrate/rf_decoy_battery.py:159-216"], notes=nt, ovp="no"))
    I.append(dict(cp=RF_CP + " (ground truth: ts = order_scramble(t, rng), ti = iid_marginal(t, rng), rng 20260604)",
                  input="order-scramble and iid-marginal twins of all 9 calibrators (n=400, seeds 0..7)",
                  source="cross_substrate/rf_decoy_battery.py:order_scramble / iid_marginal", kind="derived",
                  pre="ISI permutation / iid resample of the ISI multiset, re-cumsum", n=None, n_range=[8 * 399, 30 * 399],
                  nvo="per calibrator, seed, twin kind and q band", nev=["cross_substrate/rf_decoy_battery.py:135-156", "cross_substrate/rf_decoy_battery.py:205-208"],
                  wms=[1.0, 5.0, 20.0], rig=("UNCLEAR", ["cross_substrate/rf_decoy_battery.py:135-156"]), ev=["cross_substrate/rf_decoy_battery.py:180-216"],
                  notes="Renewal twins of mixed bases; one row, UNCLEAR.", ovp="no"))
    I.append(dict(cp=RF_CP.replace("run_ground_truth_and_decoy / calibrate_floor / ", ""),
                  input="dead-time variants: poisson and beta=2_GUE (n=400, seeds 0..7) before and after apply_deadtime(t, tau), tau = 0.3, 0.6 x mean ISI",
                  source="cross_substrate/instrument_confound.py:apply_deadtime on the calibrator draws", kind="derived",
                  pre="non-paralyzable dead time deletes events within tau of a kept event (post n < 400, kept if >= 50)", n=None, n_range=[8 * 49, 30 * 399],
                  nvo="per class, tau, seed and q band (post-dead-time n not recorded)",
                  nev=["cross_substrate/rf_decoy_battery.py:267-279"], wms=[1.0, 5.0, 20.0],
                  rig=("UNCLEAR", ["cross_substrate/rf_decoy_battery.py:267-279"]), ev=["cross_substrate/rf_decoy_battery.py:254-288"],
                  notes="GUE pre-dead-time draws are RMT; the row mixes Poisson and GUE bases and their dead-timed versions.", ovp="no"))
    I.append(dict(cp=RF_CP.replace("run_ground_truth_and_decoy / calibrate_floor / ", ""),
                  input="thinning variants of periodic_q7 (n=400, seeds 0..7), p_keep 1.0 / 0.7 / 0.4",
                  source="cross_substrate/instrument_confound.py:random_thin(t, p_keep, default_rng(7654321))", kind="derived",
                  pre="Bernoulli thinning of the jittered 7-lattice (expected n 400 / 280 / 160)", n=None, n_range=[8 * 49, 30 * 399],
                  nvo="per p_keep, seed and q band (thinned n random, not recorded)", nev=["cross_substrate/rf_decoy_battery.py:293-300"],
                  wms=[1.0, 5.0, 20.0], rig=("LATTICE", ["extractor_distinctness.py:65-69"]), ev=["cross_substrate/rf_decoy_battery.py:289-320"],
                  notes="Thinned lattice: points still sit on the 7-grid.", ovp="no"))
    return I


# ════════════════════ assemble per claim ════════════════════
ALL3 = [E_II1, E_II2, E_GPS]

# 1. KSGUEMED_UNBIASED_PROXY
C = "KSGUEMED_UNBIASED_PROXY"
fano_rows(C, [dict(PVC_FANO, ovp="no")])
fano_rows(C, [dict(cp="cross_substrate/harvest.py:harvest_arithmetic -> banked ks_gue_med from data/phase34{a,b,c,d,e}_results/*.json (producing pipelines not in this claim's traced closure)",
                   input="non-pvc-11 MATCHED cells with both legs (24 cells: L-zeros 8, maass-gamma0 6, mertens 3, liouville 4, gaussian-primes 2, eisenstein-primes 1)",
                   source="data/phase34a..e_results/*.json (banked, harvested; I.5q only)", kind="derived", pre="not traced", n=None, n_range=None,
                   nvo="per cell; the fano call (if any) happened inside the phase-34 pipelines",
                   nev=["cross_substrate/agreement_check.py:42-44", "cross_substrate/agreement_check.json (per_cell_diff n: 41..1934)", "cross_substrate/harvest.py:257-330"],
                   wms=None, rig=("UNCLEAR", ["cross_substrate/agreement_check.json (per_cell_diff substrates)"]),
                   ev=["cross_substrate/harvest.py:232-330"],
                   notes="n null: the banked ks_gue_med for these cells was produced by phase-34 scripts outside this claim's dependency rows; whether and on what they called joint_q_profile/fano was not traced. Mixed classes: the 8 L-zeros cells are ZETA, the rest (Mertens, Liouville, Maass, Gaussian/Eisenstein primes) unclassified.",
                   ovp="no")])
ovp = {"pb_clust": "no", "pb_other": "no"}
for t in PB_T:
    lr_rows(C, [E_II1, E_II2], t, ovp)

# 2. LCAP_CAPS_FP_BINDING
C = "LCAP_CAPS_FP_BINDING"
ovp = {"lr_ref": "yes", "lr_gue": "yes", "lr_goe": "yes"}
for t in LR_T:
    lr_rows(C, [E_S2C, E_GPS, E_II1, E_II2], t, ovp)
rau_row(C, "policy_rederive60 -> gate_probe.sigma2 -> longrange_stats(..., unfold_deg=6) with unfold_bw=None, so _apply_unfold never calls rate_aware_unfold.",
        ["rigidgate/gate_probe.py:101-102", "lcap/policy_rederive60.py:51"])

# 3. NET_DURABLE_METHOD_GAIN
C = "NET_DURABLE_METHOD_GAIN"
ovp = {k: "unclear" for k in ["vd_gue", "vd_ren", "vd_cum", "vd_band_gue", "vd_band_pois", "tp_gue", "tp_pois", "tp_ren", "tp_band_gue", "tp_band_pois"]}
ovp.update({k + "#II2": "unclear" for k in list(ovp)})
for t in VD_T + TP_T:
    lr_rows(C, [E_II1, E_II2], t, ovp)
rau_row(C, ("Neither script's __main__ reaches it: longrange_discriminator.py runs validate() only (longrange_discriminator.py:526-527) with unfold_bw=None; "
            "trial_psth_unfold.py passes unfold_deg=None, unfold_bw=None. The callers that would run it, validate_rate_unfold (gue_positions(2500, rng 0), wigner_renewal(2500, rng 1), bw 10/30/100, ref_n 1500, 10 seeds, L=matched_L(2500)=50) and rate_sensitivity, are not invoked by either script."),
        ["cross_substrate/longrange_discriminator.py:399-437", "cross_substrate/longrange_discriminator.py:526-527", "cross_substrate/trial_psth_unfold.py:124"])

# 4. NET_POOLED_LONGRANGE_CAVEAT
C = "NET_POOLED_LONGRANGE_CAVEAT"
ovp = {"la_ec": "yes", "la_dir": "yes", "la_band_gue": "yes", "la_band_pois": "yes"}
for t in LA_T:
    lr_rows(C, [E_II1, E_II2], t, ovp)
rau_row(C, "longrange_audit -> longrange_verdict(e, L=50, n_seeds=12, n_ref=2000): unfold_bw defaults to None, so rate_aware_unfold is never called.",
        ["cross_substrate/longrange_audit.py:36", "cross_substrate/longrange_discriminator.py:275-279"])

# 5. RECON_NEURAL_PERUNIT_MARGINAL
C = "RECON_NEURAL_PERUNIT_MARGINAL"
fano_rows(C, [dict(PVC_FANO, ovp="no")])
fano_rows(C, [dict(cp="phase22a/h1_per_unit_ars.py:main -> _classify_one (per-direction, gratings units) -> classify(rec.concatenated_spikes(u, condition=d)) -> joint_q_profile -> fano_curve(t_synth)",
                   input="t_synth per q band of pvc-11 gratings units, one direction d=0..11 at a time", source=PB_SRC + " (condition=d)",
                   pre="classify: unfold_unit_mean of the single-direction train", n=None, n_range=None,
                   nvo="per unit x direction x q band",
                   nev=["phase22a/h1_per_unit_ars.py:95-99", "phase22a/h1_per_unit_ars.py:55-63"],
                   wms=[1.0, 5.0, 20.0], rig=("UNCLEAR", ["phase22a/h1_per_unit_ars.py:97-99"]),
                   ev=["phase22a/h1_per_unit_ars.py:123-138"],
                   notes="n null: per-direction event counts live only in data/phase22a_results/h1_classifications_grating_dirs.parquet (gitignored, not a committed record); classify returns underpowered below 30 events. Not read by verdict (a), which uses the pooled parquet.",
                   ovp="no")])
ovp = {"al_super": "yes", "al_other": "yes", "al_band_gue": "yes", "al_band_pois": "yes",
       "hc_super": "yes", "hc_other": "yes", "hc_band_gue": "yes", "hc_band_pois": "yes"}
for t in NEU_T:
    lr_rows(C, [E_II1, E_II2], t, ovp)
rau_row(C, "Both audits call longrange_verdict / unfolding_sensitivity with unfold_deg set and unfold_bw None; rate_sensitivity (the bw sweep) is not called by either script.",
        ["cross_substrate/longrange_allen_audit.py:73-75", "cross_substrate/longrange_neural_audit.py:93-95", "cross_substrate/longrange_discriminator.py:358-377"])

# 6. RECON_PRINCIPLE_MARGINAL_NOT_CLASS
C = "RECON_PRINCIPLE_MARGINAL_NOT_CLASS"
fano_rows(C, qm_items())
fano_rows(C, rf_items())
ovp = {"la_gue": "yes", "la_ren": "yes", "la_band_gue": "yes", "la_band_pois": "yes",
       "vd_gue": "yes", "vd_ren": "yes", "vd_band_gue": "yes", "vd_band_pois": "yes"}
ovp.update({k + "#II2": "unclear" for k in ["la_gue", "la_ren", "la_band_gue", "la_band_pois", "vd_gue", "vd_ren", "vd_band_gue", "vd_band_pois"]})
for t in LA_T + VD_T:
    lr_rows(C, [E_II1, E_II2], t, ovp)
rau_row(C, "longrange_audit and validate both run longrange_verdict with unfold_bw None (deg-6 lens); validate_rate_unfold is not called by either.",
        ["cross_substrate/longrange_audit.py:36", "cross_substrate/longrange_discriminator.py:488-501"])

# 7. RECON_ZETA_HYPER_RIGID
C = "RECON_ZETA_HYPER_RIGID"
ovp = {"ll_zeta": "yes", "ll_band_gue_z": "yes", "lp_band_gue": "unclear", "lp_goe": "unclear"}
for t in LC_T:
    lr_rows(C, [E_II1, E_II2, E_GPS], t, ovp)
rau_row(C, "Every lcap path goes gate_probe.sigma2 / gate_probe.bands -> longrange_stats or _reference_ensembles with unfold_bw None.",
        ["rigidgate/gate_probe.py:101-112"])

# 8. RIGIDGATE_CHARACTERIZED
C = "RIGIDGATE_CHARACTERIZED"
ovp = {"band_gue": "yes", "r1_ren": "yes", "r2_ren": "yes"}
for t in RG_T:
    lr_rows(C, ALL3, t, ovp)
rau_row(C, "run_gate -> gate_probe.bands / sigma2 -> longrange_stats with unfold_bw None.", ["rigidgate/gate_probe.py:101-112"])

# 9. RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE
C = "RIGIDGATE_ONE_SIDED_CLOCK_EARNS_RIGID_GUE"
ovp = {"band_gue": "yes", "r3_clock": "yes", "r5_clock": "yes", "kg_clock": "unclear", "kg_band_gue": "unclear"}
for t in RG_T + KG_T:
    lr_rows(C, ALL3, t, ovp)
rau_row(C, "run_gate and kag_gate -> gate_probe.bands / sigma2 -> longrange_stats with unfold_bw None; longrange_verdict (the deployed _judge) is replicated by proposed_rule.deployed_cell, not called.",
        ["rigidgate/gate_probe.py:101-112", "rigidgate/kag_gate.py:36-37"])

# 10. RIGIDGATE_RATE_ANNOTATIONS
row("RIGIDGATE_RATE_ANNOTATIONS", None, "rigidgate/annotate_rates.py:main -> collect -> boundary_rate.interval / classify",
    "none (no T22 entry)", "banked rates in committed result JSONs + generator draw counts", "none",
    "none: Clopper-Pearson 95% intervals on banked k/n; no event sequence", windows="n/a", rigidity="UNCLEAR",
    on_verdict_path="no", evidence=["rigidgate/annotate_rates.py:32-37", "rigidgate/annotate_rates.py:55-74"],
    notes="Claim in scope by rule only: annotate_rates.py imports only json/sys/boundary_rate; it never calls sigma2, longrange_stats, axes or fano. No site input.")

# 11. SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF
C = "SINGLE_L_SIGMA2_NOT_ADVERSARY_PROOF"
ovp = {"band_gue": "yes", "r3_anti": "yes", "r3_bis": "yes", "r5_anti": "yes"}
for t in RG_T:
    lr_rows(C, ALL3, t, ovp)
rau_row(C, "run_gate R3 -> gate_probe.decoy_sample -> gate_probe.sigma2 -> longrange_stats with unfold_bw None.", ["rigidgate/gate_probe.py:101-130"])

# 12. XSUB_FINGERPRINTS (helper rows)
n_x = 0
if XSUB:
    for l in open(XSUB):
        l = l.strip()
        if not l:
            continue
        r = json.loads(l)
        assert r["claim"] == "XSUB_FINGERPRINTS"
        rows.append(r)
        n_x += 1

KEYS = ["claim", "entry", "call_path", "input", "source", "source_kind", "preprocessing", "n", "n_values", "n_range",
        "n_varies_over", "n_evidence", "windows", "windows_mean_spacings", "rigidity", "rigidity_evidence",
        "on_verdict_path", "evidence", "notes", "grade"]
for r in rows:
    assert set(r) == set(KEYS), (set(r) ^ set(KEYS), r.get("claim"))
with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps({k: r[k] for k in KEYS}, ensure_ascii=False) + "\n")
print("rows", len(rows), "xsub", n_x)

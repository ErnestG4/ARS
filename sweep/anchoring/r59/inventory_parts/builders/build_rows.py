"""Builds xsub_rows.jsonl from READING the committed coordinate records at the pin (n fields, line numbers).
No statistics are computed from data; arithmetic is only on recorded n / span fields."""
import json, collections

PIN = '/home/combust/fmexplorer/ARS_legacy_main/'
CO = PIN + 'cross_substrate/coordinates/'
OUT = '/tmp/claude-1000/-home-combust-fmexplorer-criticality-tool--claude-worktrees-ph6-xp/a91f0f2e-c26b-4e53-81dc-2feedac9a4b5/scratchpad/xsub_rows.jsonl'
LIVE = '/home/combust/fmexplorer/criticality_tool/'
YEAR = 365.25 * 86400.0


def mL(n):
    return round(min(max(0.02 * n, 5.0), 50.0), 4)


def recs(fn):
    out = []
    for i, l in enumerate(open(CO + fn), 1):
        if l.strip():
            out.append((i, json.loads(l)))
    return out


def nonnull(fn):
    return [(i, r) for i, r in recs(fn) if r.get('axes_computed', {}).get('II.1_sigma2_L') is not None]


def ref(fn, lines):
    lines = sorted(lines)
    if not lines:
        return []
    if len(lines) == 1:
        return [f'cross_substrate/coordinates/{fn}:{lines[0]}']
    return [f'cross_substrate/coordinates/{fn}:{lines[0]}-{lines[-1]} ({len(lines)} records)']


SITE = {
    'cross_substrate.axes:II1_sigma2_at_L': 'cross_substrate/axes.py:II1_sigma2_at_L(positions, L=None) (axes.py:377-390)',
    'cross_substrate.axes:II2_delta3_at_L': 'cross_substrate/axes.py:II2_delta3_at_L(positions, L=None) (axes.py:393-412)',
}
WIN_TAIL = ('; window starts = linspace(e[0], e[-1]-L, n_win) with n_win = clip(span/L, 5, 400) (axes.py:365-374), '
            'II.1 = var(counts, ddof=1) over those windows (axes.py:384-390), II.2 = mean over windows of the mean-square '
            'residual of the counting staircase from its LSQ line at DELTA3_EVAL=64 points (axes.py:366,403-412); '
            'returns None if n < MIN_N_LONGRANGE=200 (axes.py:59) or L >= span')
AX_EV = ['cross_substrate/axes.py:59', 'cross_substrate/axes.py:355-361', 'cross_substrate/axes.py:365-374',
         'cross_substrate/axes.py:377-412', 'cross_substrate/axes.py:427-433']

INPUTS = []


def add(**kw):
    INPUTS.append(kw)


def win(Ltxt, units):
    return f'L = matched_L(n) = clip(0.02*n, 5, 50) = {Ltxt} {units} (axes.py:355-361)' + WIN_TAIL


# ───────────────────────── A. arithmetic + Maass (phase2b_arith.py) ─────────────────────────
ARITH_CP = ('cross_substrate/phase2b_arith.py:main -> _merge (phase2b_arith.py:151-175) -> _matched_axes '
            '(phase2b_arith.py:51-57) -> cross_substrate/axes.py:compute_family_II (axes.py:427) -> ')
ARITH_NOTE = ('Values in the record come from the 2026-05-23 Family-II consistency re-run (commit 8127941e: "Re-ran '
              'phase2b_recompute ... + phase2b_arith (24) with the capped-window Family II"); L-zeros-* split files '
              'committed 91508629. extraction_audit.n_events_used / n_events_banked in the record is the q-banded '
              'classify count after JPF_CAP=1500 decimation, NOT the Family-II n; the site receives the full regenerated '
              'array whose size is object_a_recompute.n_events_regen.')


def lz_row(fn, cid, inp, source, kind, prep, ev_lines, rig, rig_ev, ms, ms_note, extra_note=''):
    rows = [(i, r) for i, r in nonnull(fn) if r['cell_id'] in cid]
    ns = sorted(set(r['extraction_audit']['object_a_recompute']['n_events_regen'] for _, r in rows))
    assert len(ns) == 1, (fn, cid, ns)
    n = ns[0]
    add(call_path=ARITH_CP, input=inp, source=source, source_kind=kind, preprocessing=prep, n=n, n_values=None,
        n_range=None, n_varies_over=None,
        n_evidence=ref(fn, [i for i, _ in rows]) + ['extraction_audit.object_a_recompute.n_events_regen'] + ev_lines,
        windows=win(f'{mL(n):g}', 'unfolded units') + ms_note, windows_mean_spacings=ms, rigidity=rig,
        rigidity_evidence=rig_ev, evidence=['cross_substrate/phase2b_arith.py:51-57', 'cross_substrate/phase2b_arith.py:151-175'] + ev_lines,
        notes=(extra_note + ' ' + ARITH_NOTE).strip(), cells=cid, file=fn)


ZSRC = LIVE + 'data/odlyzko_zeros6.txt (2,001,052 lines) via phase34c/zeros_loaders.py:32-36 load_zeta_zeros("odlyzko_zeros6.txt")'
lz_row('L-zeros-zeta.jsonl', ['zeta-low-height-bulk'], 'zeta zeros #1-10,000, Riemann-Siegel unfolded (cell zeta-low-height-bulk)',
       ZSRC + ', slice z[:10_000] (phase2b_arith.py:117)', 'data',
       'zeta_unfold: n~ = theta(gamma)/pi + 1 (phase34c/unfolding.py:65-70) -> unit mean spacing; passed unsorted-safe (axes sorts); no trim before the site',
       ['cross_substrate/phase2b_arith.py:101', 'cross_substrate/phase2b_arith.py:117'], 'ZETA', ['cross_substrate/phase2b_arith.py:117'],
       [50.0], '; unit-mean unfolded, so L = 50 mean spacings')
lz_row('L-zeros-zeta.jsonl', ['zeta-mid-height-1e5-to-2e5'], 'zeta zeros #100,001-200,000, Riemann-Siegel unfolded (cell zeta-mid-height-1e5-to-2e5)',
       ZSRC + ', slice z[100_000:200_000] (phase2b_arith.py:118)', 'data',
       'zeta_unfold: n~ = theta(gamma)/pi + 1 (phase34c/unfolding.py:65-70) -> unit mean spacing; no trim before the site',
       ['cross_substrate/phase2b_arith.py:101', 'cross_substrate/phase2b_arith.py:118'], 'ZETA', ['cross_substrate/phase2b_arith.py:118'],
       [50.0], '; unit-mean unfolded, so L = 50 mean spacings')
POOL_PREP = ('each object (character / curve) unfolded with its own conductor by unfold_substrate_zeros (gamma > 1e-6 kept; '
             'phase34c/unfolding.py:121-162), then ALL objects concatenated and sorted (pool_unfolded, phase34c/unfolding.py:138-162): '
             'a SUPERPOSITION of many unit-density sequences that all start near n~=0, not one unit-density sequence')
POOL_MS = ('; L is in per-object unfolded units, but the pooled set has local density ~ number of overlapping objects, so L '
           'spans many pooled mean spacings; the pooled mean spacing is not in the record -> windows_mean_spacings null')
POOL_NOTE = ('Record class_caveat: superposed independent spectra -> Poisson regardless of symmetry class; '
             'phase32b/RAIL_AS_DETECTOR.md:238 calls the Poisson-leaning Dirichlet/EC reading "a property of the CONSTRUCTION, not of L-functions". '
             'Class kept ZETA per the rule (zeros of L-functions), but the site sees a pooled superposition.')
DSRC = LIVE + 'data/dirichlet_zeros.json via phase34c/zeros_loaders.py:47-52 load_dirichlet()'
lz_row('L-zeros-dirichlet.jsonl', ['dirichlet-real-Sp'], 'pooled unfolded zeros of all REAL primitive Dirichlet characters (cell dirichlet-real-Sp)',
       DSRC + ' -> dirichlet_by_character_type(d, is_real=True) (phase2b_arith.py:110)', 'data', POOL_PREP,
       ['cross_substrate/phase2b_arith.py:105-110', 'cross_substrate/phase2b_arith.py:119'], 'ZETA',
       ['cross_substrate/phase2b_arith.py:119', 'phase32b/RAIL_AS_DETECTOR.md:238'], None, POOL_MS, POOL_NOTE)
lz_row('L-zeros-dirichlet.jsonl', ['dirichlet-complex-U'], 'pooled unfolded zeros of all COMPLEX primitive Dirichlet characters (cell dirichlet-complex-U)',
       DSRC + ' -> dirichlet_by_character_type(d, is_real=False) (phase2b_arith.py:111)', 'data', POOL_PREP,
       ['cross_substrate/phase2b_arith.py:105-111', 'cross_substrate/phase2b_arith.py:120'], 'ZETA',
       ['cross_substrate/phase2b_arith.py:120', 'phase32b/RAIL_AS_DETECTOR.md:238'], None, POOL_MS, POOL_NOTE)
ESRC = LIVE + 'data/lmfdb_zeros.json via phase34c/zeros_loaders.py:79-83 load_ec_curves()'
lz_row('L-zeros-ec.jsonl', ['ec-root-plus-SO-even', 'ec-root-plus-SO-even_qmax20'], 'pooled unfolded zeros of all root-number +1 elliptic-curve L-functions (cells ec-root-plus-SO-even and its _qmax20 twin)',
       ESRC + ' -> ec_by_root_number(e, +1) (phase2b_arith.py:112)', 'data', POOL_PREP,
       ['cross_substrate/phase2b_arith.py:112-114', 'cross_substrate/phase2b_arith.py:121-124'], 'ZETA',
       ['cross_substrate/phase2b_arith.py:121', 'phase32b/RAIL_AS_DETECTOR.md:238'], None, POOL_MS,
       POOL_NOTE + ' The _qmax20 cell receives the identical array (phase2b_arith.py:123-124: "object-(a) identical"), so its II values duplicate the parent cell.')
lz_row('L-zeros-ec.jsonl', ['ec-root-minus-SO-odd', 'ec-root-minus-SO-odd_qmax20'], 'pooled unfolded zeros of all root-number -1 elliptic-curve L-functions (cells ec-root-minus-SO-odd and its _qmax20 twin)',
       ESRC + ' -> ec_by_root_number(e, -1) (phase2b_arith.py:113)', 'data', POOL_PREP,
       ['cross_substrate/phase2b_arith.py:112-115', 'cross_substrate/phase2b_arith.py:122-125'], 'ZETA',
       ['cross_substrate/phase2b_arith.py:122', 'phase32b/RAIL_AS_DETECTOR.md:238'], None, POOL_MS,
       POOL_NOTE + ' The _qmax20 cell receives the identical array (phase2b_arith.py:123-125), so its II values duplicate the parent cell.')

PRIMES_CP = ('cross_substrate/phase2b_arith.py:main (primes loop, phase2b_arith.py:223-239) -> _matched_axes (phase2b_arith.py:51-57) '
             '-> cross_substrate/axes.py:compute_family_II (axes.py:427) -> ')
PR_NOTE = ('Hecke-equidistributed prime-ideal angles, exactly unit-mean after the linear map; not zeros of an L-function and not an '
           'RMT ensemble; no legacy measurement of this input as super-Poisson/clustered or as rigid was found -> UNCLEAR.')
for fn, cid, X, gen, unf, unfl in [
        ('gaussian-primes.jsonl', 'gaussian_X1e5', 100000, 'phase34d/gaussian_primes.py:127 gaussian_prime_angles(100000)', 'hecke_unfold_gaussian: x = (2N/pi)*theta', 'phase34d/gaussian_primes.py:178-190'),
        ('gaussian-primes.jsonl', 'gaussian_X1e6', 1000000, 'phase34d/gaussian_primes.py:127 gaussian_prime_angles(1000000)', 'hecke_unfold_gaussian: x = (2N/pi)*theta', 'phase34d/gaussian_primes.py:178-190'),
        ('eisenstein-primes.jsonl', 'eisenstein_X1e6', 1000000, 'phase34d/eisenstein_primes.py:177 eisenstein_prime_angles(1000000)', 'hecke_unfold_eisenstein: x = (3N/pi)*theta', 'phase34d/eisenstein_primes.py:229-240')]:
    rows = [(i, r) for i, r in nonnull(fn) if r['cell_id'] == cid]
    n = rows[0][1]['extraction_audit']['object_a_recompute']['n_events_regen']
    add(call_path=PRIMES_CP, input=f'Hecke-unfolded prime-ideal angles, norm <= {X:g} (cell {cid})', source=gen + ' (default args: include_ramified=True, both_ideals=True)',
        source_kind='generator', preprocessing=f'{unf} ({unfl}); exact unit mean spacing; X parsed from cell_id (phase2b_arith.py:231-232)',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref(fn, [rows[0][0]]) + ['extraction_audit.object_a_recompute.n_events_regen', 'cross_substrate/phase2b_arith.py:236-238'],
        windows=win('50', 'unfolded units') + '; exact unit mean, so L = 50 mean spacings', windows_mean_spacings=[50.0],
        rigidity='UNCLEAR', rigidity_evidence=[unfl], evidence=['cross_substrate/phase2b_arith.py:129-136', 'cross_substrate/phase2b_arith.py:223-249'],
        notes=PR_NOTE + ' ' + ARITH_NOTE, cells=[cid], file=fn)

rows = nonnull('maass-gamma0.jsonl')
lv = [(r['meta']['level'], r['extraction_audit']['object_a_recompute']['n_events_regen']) for _, r in rows]
add(call_path=ARITH_CP, input='Gamma0(N) Maass spectral parameters, Weyl-unfolded, one call per level N in {91,95,85,77,93,87}',
    source=LIVE + 'phase34e/data/maassdata/*.txt (Seymour-Howell squarefree-level set; phase34e/maass_loader.py:39) via phase34e/maass_loader.py:113 load_eigenvalues_at_level(level)',
    source_kind='data', preprocessing='unfold_gamma0: x_j = ([SL2Z:Gamma0(N)]/12) * r_j^2 (phase34e/maass_loader.py:171-179), asymptotically unit mean; phase2b_arith.py:61-67',
    n=None, n_values=[n for _, n in lv], n_range=[min(n for _, n in lv), max(n for _, n in lv)], n_varies_over='per level N: ' + ', '.join(f'{l}->{n}' for l, n in lv),
    n_evidence=ref('maass-gamma0.jsonl', [i for i, _ in rows]) + ['extraction_audit.object_a_recompute.n_events_regen (= n_events_used here, <1500)'],
    windows=win('/'.join(f'{mL(n):g}' for _, n in lv), 'unfolded units (per level, same order)') + '; asymptotically unit mean, so L ~ that many mean spacings',
    windows_mean_spacings=[mL(n) for _, n in lv], rigidity='UNCLEAR',
    rigidity_evidence=['PHASE34F_FINDINGS.md:113-115', 'RESULTS_MATRIX.md:87'],
    evidence=['cross_substrate/phase2b_arith.py:61-67', 'cross_substrate/phase2b_arith.py:184-205'],
    notes='Legacy reads Gamma0(N) Maass NNS as "essentially pure Poisson" (arithmetic-Poisson / Sarnak anomaly; PHASE34F_FINDINGS.md:113-115). '
          'That is Poisson-consistent, not a recorded super-Poisson/clustered measurement, so not NONRIGID under the rule -> UNCLEAR. ' + ARITH_NOTE,
    cells=None, file='maass-gamma0.jsonl')

MCACHE = LIVE + 'data/phase34a_results/mertens_signchanges_N10000000.npz (cache of phase34a/mertens_events.py:72 load_or_compute(10**7))'
for cid, sl, seg, ln in [('full', 'sc (all sign changes <= 1e7)', 1e7, 75), ('dense_1_to_4e6', 'sc[sc < 4e6]', 4e6, 76), ('tail_5e6_to_1e7', 'sc[(sc >= 5e6) & (sc < 1e7)]', 5e6, 77)]:
    rows = [(i, r) for i, r in nonnull('mertens.jsonl') if r['cell_id'] == cid]
    n = rows[0][1]['extraction_audit']['object_a_recompute']['n_events_regen']
    msa = round(mL(n) * n / seg, 4)
    add(call_path=ARITH_CP, input=f'Mertens M(x) sign-change integer positions, {sl} (cell {cid})',
        source=MCACHE, source_kind='generator',
        preprocessing=f'none: RAW integer positions (phase2b_arith.py:70-78, "no pre-unfold"); slice {sl} (phase2b_arith.py:{ln})',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('mertens.jsonl', [rows[0][0]]) + ['extraction_audit.object_a_recompute.n_events_regen', f'cross_substrate/phase2b_arith.py:{ln}'],
        windows=win(f'{mL(n):g}', 'integers (x units, NOT unfolded)') + f'; mean spacing not recorded: assuming the events fill the {seg:.0e}-wide segment, L ~ {msa:g} mean spacings (approximate)',
        windows_mean_spacings=[msa], rigidity='UNCLEAR',
        rigidity_evidence=['RESULTS.md:9912-9913', 'phase32b/RAIL_AS_DETECTOR.md:229-232', 'RESULTS.md:959-960'],
        evidence=['cross_substrate/phase2b_arith.py:70-78'],
        notes='RESULTS.md:9912-9913 says the matched leg recovers "Mertens/Liouville -> clustered", but phase32b/RAIL_AS_DETECTOR.md:229-232 '
              'says that Poisson-corner reading was both censored onto the Brody rail ("both unmeasured"); RESULTS.md:959-960 (mass<0.3=0.93) '
              'is a different 24-event object. No clean clustered measurement of THIS input -> UNCLEAR. Raw-integer input: L is in x units, a '
              'small fraction of a mean spacing (approx value in windows_mean_spacings, assumes uniform fill of the segment). ' + ARITH_NOTE,
        cells=[cid], file='mertens.jsonl')

# ───────────────────────── B. pvc-11 (phase2b_recompute.py) ─────────────────────────
rows = nonnull('pvc-11.jsonl')
nu = [r['extraction_audit']['n_events_used'] for _, r in rows]
nin = [r['extraction_audit']['n_events_in'] for _, r in rows]
add(call_path='cross_substrate/phase2b_recompute.py:main -> recompute_pvc11 (phase2b_recompute.py:77-127) -> _matched_axes (phase2b_recompute.py:59-66) -> cross_substrate/axes.py:compute_family_II (axes.py:427) -> ',
    input='pvc-11 macaque V1 single-unit spike train per (recording, unit, pooled conditions), unit-mean unfolded with JPF_CAP=1500 decimation (1159 cells, 15 recordings)',
    source=LIVE + 'data/pvc-11/data_and_scripts (phase22a/loader.py:32 PVC11_ROOT) via phase22a/loader.py:load(rec_name).concatenated_spikes(u) (phase22a/loader.py:76-...): spontaneous = raw spike_times; gratings/movies = trials concatenated end-to-end',
    source_kind='data',
    preprocessing='unfold_unit_mean (phase22a/ars_classify.py:37-48): positive ISIs; if > 1500 spacings keep every (size//1500)-th ISI (decimation, not summation); positions = cumsum([0, sp/mean(sp)]) -> unit mean (phase2b_recompute.py:114)',
    n=None, n_values=None, n_range=[min(nu), max(nu)], n_varies_over=f'per cell (1159 cells; {len(set(nu))} distinct n); raw spike counts n_events_in span [{min(nin)}, {max(nin)}]',
    n_evidence=ref('pvc-11.jsonl', [i for i, _ in rows]) + ['extraction_audit.n_events_used', 'phase22a/ars_classify.py:99-100', 'phase22a/h1_per_unit_ars.py:58,63', 'cross_substrate/harvest.py:144-145'],
    windows=win(f'{mL(min(nu)):g}..{mL(max(nu)):g}', 'unit-mean (decimated) units') + '; L = mean spacings; n_win = clip((n-1)/L, 5, 400) ~ 49-59 windows',
    windows_mean_spacings=[mL(min(nu)), mL(max(nu))], rigidity='NONRIGID:pvc-11 cells measured clustered (repaired Brody q < 0 in 99.4% of cells, median -0.373; 1152/1159 at the rail in the census)',
    rigidity_evidence=['README.md:745-747', 'CAPABILITY_REPORT.md:186-188', 'phase32b/RAIL_AS_DETECTOR.md:90'],
    evidence=['cross_substrate/phase2b_recompute.py:59-66', 'cross_substrate/phase2b_recompute.py:105-125', 'phase22a/ars_classify.py:34-48'],
    notes='n per call = unfold_unit_mean(concatenated_spikes(u)).size, which is what classify banked as n_events_used (ars_classify.py:99-100) '
          'from the same call on the same loader output in Phase 22a (h1_per_unit_ars.py:58,63) -> the record n_events_used IS the site n '
          '(n_events_in is the raw spike count, larger for decimated cells). windows_mean_spacings gives [min,max] over cells. Values from '
          'the 2026-05-23 Family-II re-run (commit 8127941e); the 2026-08-19 C2 repair (521a4eac) added I.8_brody_q_unbounded only.',
    cells=None, file='pvc-11.jsonl')

# ───────────────────────── C. neural population aggregates ─────────────────────────
PF = 'cross_substrate/population_fingerprint.py'
AGG = {
    'avl-onset': ('avalanche onset times', f'{PF}:109-120 _avalanche_onsets(pooled, dt_av): pooled spike times of the group histogrammed at dt_av = mean positive pooled ISI; onset = left bin edge of every active bin that follows an empty bin; None if pooled < 200 spikes or <= 50 onsets. Times are quantized to that bin-edge grid (a thinned lattice of pitch dt_av)', 'seconds'),
    'sync-event': ('population sync-event times', f'{PF}:123-128 _sync_events(M, edges): summed 25 ms population count; times = bin left edges at upcrossings of mean + 2 sd; None if <= 50. Times lie on the 25 ms bin grid', 'seconds'),
    'corr-eig': ('correlation-matrix bulk eigenvalues', f'{PF}:91-106 _corr_eig(M): units with nonzero count variance (>= 20 needed), Pearson correlation of 25 ms counts, eigenvalues below 1.1 x Marchenko-Pastur edge and above 1e-6 (>= 30 needed), then _poly_unfold deg 10 to rank ({PF}:72-75) -> ~unit mean', 'unfolded rank units'),
    'rate-peak': ('population-rate peak times', f'{PF}:131-137 _rate_peaks(M, edges): find_peaks on summed 25 ms population count with prominence 0.5 sd; times = bin left edges; None if <= 50', 'seconds'),
}
FP_CP = f' -> {PF}:_fp(obj, is_positions=True) ({PF}:78-88; pos = obj, no further unfolding for time aggregates) -> cross_substrate/axes.py:compute_family_II (axes.py:427, {PF}:87) -> '
NEURAL_UNCLEAR = ('Neural population point process: no legacy measurement of THIS aggregate as super-Poisson/clustered. The rail census pools '
                  'all aggregations per file and reads allen-hpf-pop/buzsaki-pop CLUSTERED at P0=0.40 (phase32b/RAIL_AS_DETECTOR.md:95) but '
                  'Poisson-consistent at the conservative P0=0.60 (phase32b/RAIL_AS_DETECTOR.md:162-164); population_strat.py:4-5 reads '
                  'sync-event as Poisson. Neither is a clustered measurement of this aggregate -> UNCLEAR.')
RIG_CE = 'SUBPOISSON:empirical spike-count correlation-matrix bulk eigenvalue spectrum (Wishart-type real-symmetric spectrum; legacy reads corr-eig as GUE-like)'
RIG_CE_EV = [f'{PF}:11-13', 'cross_substrate/population_strat.py:4-5', 'cross_substrate/ibl_port.py:6']

POP = {
    'allen-hpf-pop.jsonl': dict(
        cp='cross_substrate/allen_hpf.py:run -> _process (allen_hpf.py:119-160) -> _pop_observables (allen_hpf.py:110-116)',
        src='Allen Visual Coding Neuropixels NWBs /home/combust/fmexplorer/allen_cache/session_*/session_*.nwb (allen_hpf.py:47-48; 9 sessions in the record), good HPF units (CA1/CA3/DG/ProS/SUB in the record) per (session, region, cell_type all/excitatory/inhibitory) (allen_hpf.py:56-72,133-139)',
        prep='spikes restricted to the spontaneous_presentations intervals longer than 1 s (allen_hpf.py:89-95), matrix + pooled spikes built per interval and concatenated (allen_hpf.py:98-107); groups need >= 20 units (8 for inhibitory) and >= 50 bins',
        span='spont_span_s', ev=['cross_substrate/allen_hpf.py:110-116', 'cross_substrate/allen_hpf.py:131-151'],
        aggs={'avl-onset': 'pooled spikes are REAL session times from the disjoint spontaneous intervals (gaps between intervals kept)',
              'sync-event': 'edges are a PSEUDO-time axis arange(T+1)*0.025 s over the concatenated intervals (gaps removed; allen_hpf.py:113)',
              'corr-eig': ''}),
    'buzsaki-port-pop.jsonl': dict(
        cp='cross_substrate/buzsaki_port.py:run -> _process (buzsaki_port.py:111-142) -> _pop_observables (buzsaki_port.py:102-108)',
        src='/home/combust/fmexplorer/buzsaki_cache/*.nwb (DANDI 000044 Grosmark & Buzsaki CA1; buzsaki_port.py:44; 8 sessions in the record), per (session, natural cell = behavioural state within epoch, cell_type) (buzsaki_port.py:55-86)',
        prep='spikes restricted to the natural-cell state intervals (> 1 s) and concatenated (buzsaki_port.py:89-99); groups need >= 30 units (8 inhibitory) and >= 50 bins',
        span=None, ev=['cross_substrate/buzsaki_port.py:102-108', 'cross_substrate/buzsaki_port.py:125-142'],
        aggs={'avl-onset': 'pooled spikes are REAL session times from disjoint state intervals (gaps kept)',
              'sync-event': 'edges are a PSEUDO-time axis arange(T+1)*0.025 s (gaps removed; buzsaki_port.py:105)'},
        nullagg='corr-eig: all 78 records have n < 200 -> II null, no row'),
    'dr-port-pop.jsonl': dict(
        cp='cross_substrate/dual_region_port.py:run -> _process (dual_region_port.py:80-150) -> _pop_observables (dual_region_port.py:72-77)',
        src='DANDI 000638 NWB assets streamed over HTTP range (units only) via cross_substrate/nwb_remote.open_dandi_asset (dual_region_port.py:44,82); asset ids/sizes in cross_substrate/coordinates/dr000638_assets.json, session selection by dr000638_composition.json (MEC>=20, CA1>=20, DG>=15; dual_region_port.py:154-168); 10 sessions in the record, regions MEC/CA1/DG',
        prep='full session [0, t1 = last spike] (dual_region_port.py:100-101); groups need >= 20 units (8 inhibitory)',
        span='session_s', ev=['cross_substrate/dual_region_port.py:72-77', 'cross_substrate/dual_region_port.py:108-131'],
        aggs={'avl-onset': 'pooled real spike times over [0, t1]',
              'sync-event': 'edges arange(T+1)*0.025 s from 0 (= real time since t0 = 0)'},
        nullagg='corr-eig: all 11 records n < 200 -> II null, no row'),
    'hc3-port-pop.jsonl': dict(
        cp='cross_substrate/hc3_port.py:run -> _process (hc3_port.py:212-252)',
        src='/home/combust/fmexplorer/crcns_cache/sessions/<topdir>/<session>/*.res.N + *.clu.N (CRCNS hc-3; hc3_port.py:49,109-146), region/cell type from crcns_cache/docs/hc3-metadata-tables/hc3-cell.csv; 22 sessions in the record (topdirs ec013.52-ec016.59), regions EC/CA3/CA1/DG',
        prep='spike sample index / samplingRate (20 kHz) -> seconds, clusters 0/1 dropped (hc3_port.py:115-146); full session [0, tmax]; groups need >= 20 units (8 inhibitory)',
        span='session_s', ev=['cross_substrate/hc3_port.py:204-252'],
        aggs={'avl-onset': 'pooled real spike times over [0, tmax] (hc3_port.py:231-234)',
              'sync-event': 'edges arange(T+1)*0.025 s from 0 (hc3_port.py:235)'},
        nullagg='corr-eig: both records n < 200 -> II null, no row'),
    'ibl-port-pop.jsonl': dict(
        cp='cross_substrate/ibl_port.py:run -> _task (ibl_port.py:70-145), population block ibl_port.py:129-145',
        src='/home/combust/fmexplorer/ibl_cache/*.nwb (DANDI 000409 IBL Brain-Wide-Map; ibl_port.py:43); the record holds the 5 non-visual sessions NR-0029, SWC-066, UCLA037, ibl-witten-17, ibl-witten-19 (ibl-port-pop-visual has no population rows)',
        prep='all units with >= MIN_SPIKES spikes (ibl_port.py:131), spikes restricted to the task window [first gabor onset, last onset + 2 s] (ibl_port.py:129-134); real-time edges linspace(t0, t1)',
        span=None, ev=['cross_substrate/ibl_port.py:125-145'],
        aggs={'avl-onset': 'pooled real spike times in the task window', 'sync-event': 'REAL-time edges linspace(t0, t1, nb+1) (ibl_port.py:130,137)', 'corr-eig': ''}),
    'population-fingerprint.jsonl': dict(
        cp=f'{PF}:run (single-session default, files[:1] = session 732592105; {PF}:140-207)',
        src='/home/combust/fmexplorer/allen_cache/session_732592105/session_732592105.nwb (Allen Visual Coding Neuropixels; NWB_GLOB cross_substrate/allen_depth.py:53-54), units from allen_depth.build_targets (947 units)',
        prep=f'per block in (spontaneous, drifting_gratings): window [min start, max stop] of the block presentations, 25 ms count matrix + pooled spikes ({PF}:56-69,170-177); real-time edges',
        span=None, ev=[f'{PF}:170-200'],
        aggs={'avl-onset': 'pooled real spike times in the block window', 'sync-event': 'real-time edges', 'corr-eig': '', 'rate-peak': 'real-time edges; flagged in the source as the ARTIFACT contrast'}),
    'population-fingerprint-all.jsonl': dict(
        cp=f'{PF}:run(all_sessions=True) (--run --all; {PF}:140-207, 217-221)',
        src='/home/combust/fmexplorer/allen_cache/session_*/session_*.nwb, all 12 cached sessions (allen_depth.py:53-54), units from allen_depth.build_targets (416-947 per session)',
        prep=f'per session x block (spontaneous, drifting_gratings): block window [min start, max stop], 25 ms count matrix + pooled spikes ({PF}:56-69,170-177); real-time edges',
        span=None, ev=[f'{PF}:140-200'],
        aggs={'avl-onset': 'pooled real spike times in the block window', 'sync-event': 'real-time edges', 'corr-eig': '', 'rate-peak': 'real-time edges; flagged in the source as the ARTIFACT contrast'}),
    'population-strat.jsonl': dict(
        cp='cross_substrate/population_strat.py:run (--run --all, tierC_chain2.sh:49) -> _task (population_strat.py:85-107) -> _observables (population_strat.py:73-82)',
        src='/home/combust/fmexplorer/allen_cache/session_*/session_*.nwb, 12 sessions, units of one visual area (VISp/VISl/VISrl/VISal/VISpm/VISam/LGd) with >= 30 units per (session, area) (population_strat.py:110-131)',
        prep='per (session, area, block) over the 8 stimulus blocks: block window [min start, max stop], 25 ms count matrix + per-unit spikes (population_strat.py:55-70); real-time edges',
        span=None, ev=['cross_substrate/population_strat.py:73-107'],
        aggs={'avl-onset': 'pooled real spike times in the block window', 'sync-event': 'real-time edges linspace(tb0, tb1)', 'corr-eig': ''}),
}
for fn, P in POP.items():
    g = collections.defaultdict(list)
    for i, r in nonnull(fn):
        g[r['aggregation']].append((i, r))
    for agg, rs in g.items():
        name, how, units = AGG[agg]
        ns = [r['n'] for _, r in rs]
        nunits = [r.get('n_units') or r.get('extraction_audit', {}).get('n_units') for _, r in rs]
        Lmin, Lmax = mL(min(ns)), mL(max(ns))
        ms = None
        msnote = ''
        if agg == 'corr-eig':
            ms = [Lmin, Lmax] if Lmin != Lmax else [Lmin]
            msnote = '; corr-eig positions are rank-unfolded (~unit mean), so L ~ that many mean spacings'
        elif P['span'] and agg == 'sync-event' or (P['span'] and fn != 'allen-hpf-pop.jsonl'):
            v = [mL(r['n']) * r['n'] / r[P['span']] for _, r in rs if r.get(P['span'])]
            ms = [round(min(v), 3), round(max(v), 3)]
            msnote = f'; mean spacing ~ {P["span"]}/n (recorded span), so L ~ {ms[0]:g}..{ms[1]:g} mean spacings (approximate, range over records)'
        elif P['span']:
            v = [mL(r['n']) * r['n'] / r[P['span']] for _, r in rs if r.get(P['span'])]
            msnote = (f'; mean spacing not derivable: positions keep the gaps between spontaneous intervals, so span > {P["span"]}; '
                      f'L*n/{P["span"]} = {min(v):.3g}..{max(v):.3g} is only an UPPER bound on L in mean spacings')
        else:
            msnote = '; block/task span not in the record -> mean spacings not derivable (L is in seconds)'
        lines = [i for i, _ in rs]
        note = f'{len(rs)} records with non-null II ({fn}); n = len(obj) recorded per record; n_units range [{min(nunits)}, {max(nunits)}].' + ((' ' + P['aggs'][agg] + '.') if P['aggs'].get(agg) else '')
        if P.get('nullagg'):
            note += ' ' + P['nullagg'] + '.'
        n_null = [r['n'] for _, r in recs(fn) if r.get('aggregation') == agg and r['axes_computed'].get('II.1_sigma2_L') is None]
        if n_null:
            note += f' {len(n_null)} further {agg} records have II null (n {min(n_null)}-{max(n_null)} < 200).'
        if agg == 'corr-eig':
            rig, rev = RIG_CE, RIG_CE_EV
        else:
            rig, rev = 'UNCLEAR', ['phase32b/RAIL_AS_DETECTOR.md:95', 'phase32b/RAIL_AS_DETECTOR.md:162-164', 'cross_substrate/population_strat.py:4-5']
            note += ' ' + NEURAL_UNCLEAR
            if agg in ('avl-onset', 'sync-event', 'rate-peak'):
                note += ' Positions sit on a histogram bin-edge grid (see preprocessing), i.e. a thinned lattice; treat as rigid-capable.'
        vary = 'per record: ' + {'allen-hpf-pop.jsonl': '(session, region, cell_type)', 'buzsaki-port-pop.jsonl': '(session, natural_cell, cell_type)',
                                 'dr-port-pop.jsonl': '(session, region, cell_type)', 'hc3-port-pop.jsonl': '(session, region, cell_type)',
                                 'ibl-port-pop.jsonl': 'session', 'population-fingerprint.jsonl': 'block (session 732592105)',
                                 'population-fingerprint-all.jsonl': '(session, block)', 'population-strat.jsonl': '(session, area, block)'}[fn]
        n_values = sorted(ns) if len(ns) <= 30 else None
        add(call_path=P['cp'] + FP_CP, input=f'{fn.replace(".jsonl", "")} {agg}: {name}', source=P['src'], source_kind='data',
            preprocessing=P['prep'] + '; aggregate: ' + how + ('; ' + P['aggs'][agg] if P['aggs'].get(agg) else ''),
            n=None if len(set(ns)) > 1 else ns[0], n_values=n_values, n_range=[min(ns), max(ns)], n_varies_over=vary if len(set(ns)) > 1 else None,
            n_evidence=ref(fn, lines) + ['record field "n" = int(len(obj)) (the array passed to _fp)'],
            windows=win(f'{Lmin:g}..{Lmax:g}' if Lmin != Lmax else f'{Lmin:g}', units) + msnote,
            windows_mean_spacings=ms, rigidity=rig, rigidity_evidence=rev, evidence=P['ev'] + [f'{PF}:78-88', f'{PF}:109-137'],
            notes=note, cells=None, file=fn)

# ───────────────────────── D. earthquakes / flares ─────────────────────────
g = json.loads(open(CO + 'goes-fingerprint.jsonl').readline())
gn, gyr = g['n'], g['span_years']
gms = round(50.0 / (gyr * YEAR / (gn - 1)), 6)
add(call_path='cross_substrate/goes_flares.py:main --analyze -> analyze (goes_flares.py:154-165) -> cross_substrate/axes.py:compute_family_II(t) (goes_flares.py:165; axes.py:427) -> ',
    input='GOES SWPC solar-flare peak times 1996-2025, full catalog (record key full.family_II)',
    source=LIVE + 'cross_substrate/coordinates/goes-flares.jsonl (gitignored; 50,999 lines; HEK SWPC single-FRM pull, goes_flares.py:39,81-127)',
    source_kind='data', preprocessing='load(): t (unix seconds) sorted (goes_flares.py:129-136); NO unfolding, raw seconds passed to the site; event times are minute-resolution (head of file shows multiples of 60 s; 60 s dead-time wall, cross_substrate/COMCAT_SOC_FINDINGS.md:114-115)',
    n=gn, n_values=None, n_range=None, n_varies_over=None,
    n_evidence=['cross_substrate/coordinates/goes-fingerprint.jsonl:1 (n=50999)', 'COMCAT_SOC_FINDINGS.md:93', 'wc -l of the live data file = 50999'],
    windows=win('50', 'SECONDS (raw)') + f'; mean spacing = span_years*365.25 d/(n-1) = {gyr*YEAR/(gn-1):.0f} s, so L = {gms:g} mean spacings (L shorter than the 60 s time quantum: counts are 0/1)',
    windows_mean_spacings=[gms], rigidity='NONRIGID:legacy measured the clean SWPC catalog super-Poisson / clustered (CV = 5.76, homogeneous mass<0.3 = 0.376 vs Poisson 0.259; real multi-day clustering)',
    rigidity_evidence=['cross_substrate/COMCAT_SOC_FINDINGS.md:93-94', 'cross_substrate/COMCAT_SOC_FINDINGS.md:107-109', 'cross_substrate/coordinates/goes-fingerprint.jsonl:1 (full.clustering.cv)'],
    evidence=['cross_substrate/goes_flares.py:129-136', 'cross_substrate/goes_flares.py:154-166'],
    notes='Only the full catalog reaches the site; cycle_split (max/min years) computes Family I only (goes_flares.py:189-193). The site sees raw unix seconds, so matched_L clips to 50 s, far below the ~5 h mean spacing.',
    cells=None, file='goes-fingerprint.jsonl')
cc = json.loads(open(CO + 'comcat-fingerprint.jsonl').readline())
CSV = LIVE + 'cross_substrate/coordinates/comcat/global_m45.csv (173,123 lines incl. header; USGS ComCat global M>=4.5 2000-2025)'
c1 = cc['n_events']
add(call_path='cross_substrate/comcat_port.py:main --csv coordinates/comcat/global_m45.csv -> fingerprint(cat["t"]) (comcat_port.py:296-298, 128-135) -> cross_substrate/axes.py:compute_family_II(times) (comcat_port.py:134; axes.py:427) -> ',
    input='ComCat global M>=4.5 earthquake origin times, full clustered catalog (record key G1_clustered.family_II)',
    source=CSV, source_kind='data', preprocessing='load_catalog: ISO time -> unix seconds, rows that fail to parse skipped, sorted (comcat_port.py:48-69); NO unfolding, raw seconds',
    n=c1, n_values=None, n_range=None, n_varies_over=None,
    n_evidence=['cross_substrate/coordinates/comcat-fingerprint.jsonl:1 (n_events=173122)', 'cross_substrate/COMCAT_SOC_FINDINGS.md:7', 'wc -l live csv = 173123 incl. header'],
    windows=win('50', 'SECONDS (raw)') + f'; mean spacing ~ 25.0 yr/n (COMCAT_SOC_FINDINGS.md:7) = {25.0*YEAR/c1:.0f} s, so L ~ {50/(25.0*YEAR/c1):.4f} mean spacings (approximate)',
    windows_mean_spacings=[round(50 / (25.0 * YEAR / c1), 5)],
    rigidity='NONRIGID:legacy measured the catalog super-Poisson / clustered (CV = 1.20, mass<0.3 0.338 vs rate-matched Poisson 0.259)',
    rigidity_evidence=['cross_substrate/COMCAT_SOC_FINDINGS.md:13-15', 'cross_substrate/coordinates/comcat-fingerprint.jsonl:1 (G1_clustered.clustering.cv)'],
    evidence=['cross_substrate/comcat_port.py:48-69', 'cross_substrate/comcat_port.py:128-135', 'cross_substrate/comcat_port.py:296-298'],
    notes='G3 single-fault (saf_central_m25.csv) and G2 scales 0.5/2.0 run Family I only (with_longrange only at scale 1.0, comcat_port.py:316). Raw seconds: matched_L clips to 50 s.',
    cells=None, file='comcat-fingerprint.jsonl')
c2 = cc['G2_decluster']['scale_1.0']['n_kept']
add(call_path='cross_substrate/comcat_port.py:main -> gardner_knopoff(cat, time_scale=1.0) (comcat_port.py:176-202) -> fingerprint(td, with_longrange=True) (comcat_port.py:311-318, 128-135) -> cross_substrate/axes.py:compute_family_II(times) (comcat_port.py:134; axes.py:427) -> ',
    input='ComCat global M>=4.5 origin times after Gardner-Knopoff declustering at window scale x1.0 (record key G2_decluster.scale_1.0.family_II)',
    source=CSV, source_kind='derived', preprocessing='load_catalog (comcat_port.py:48-69) then keep = gardner_knopoff mask (magnitude-descending nucleus sweep, GK space-time windows x1.0, comcat_port.py:159-202); td = t[keep]; raw seconds',
    n=c2, n_values=None, n_range=None, n_varies_over=None,
    n_evidence=['cross_substrate/coordinates/comcat-fingerprint.jsonl:1 (G2_decluster.scale_1.0.n_kept=55741)', 'cross_substrate/COMCAT_SOC_FINDINGS.md:31'],
    windows=win('50', 'SECONDS (raw)') + f'; mean spacing ~ 25.0 yr/n = {25.0*YEAR/c2:.0f} s, so L ~ {50/(25.0*YEAR/c2):.4f} mean spacings (approximate)',
    windows_mean_spacings=[round(50 / (25.0 * YEAR / c2), 5)],
    rigidity='NONRIGID:declustered catalog measured Poisson-like to mildly super-Poisson (CV 1.04, mass<0.3 0.271 vs Poisson floor 0.259) - no lattice',
    rigidity_evidence=['cross_substrate/COMCAT_SOC_FINDINGS.md:28-34'],
    evidence=['cross_substrate/comcat_port.py:176-202', 'cross_substrate/comcat_port.py:311-318'],
    notes='Recorded CV 1.04 (>1) after declustering: the legacy reads it as collapsed TOWARD Poisson (COMCAT_SOC_FINDINGS.md:33-34), still on the super-Poisson side; NONRIGID is the weakest-supported NONRIGID row here (borderline Poisson). Raw seconds: matched_L clips to 50 s.',
    cells=None, file='comcat-fingerprint.jsonl')

# ───────────────────────── E. dynamical systems ─────────────────────────
TCD = 'transition_calibrators_dynamical.py'
mg = {r['cell_id']: (i, r) for i, r in nonnull('mackey-glass.jsonl')}
for cid, cls, cls_ev, note in [
        ('tau10_periodic', 'LATTICE', [f'{TCD}:189', 'record I.1_w1_clock = 0.0006'], 'periodic limit cycle (MACKEY_GLASS_REGIMES label); recorded W1 to clock 0.0006 -> a clock'),
        ('tau17_period_doubled', 'LATTICE', [f'{TCD}:190', 'record I.1_w1_clock = 0.070'], 'period-doubled limit cycle at the chaos boundary (label "period-doubled (boundary)"), recorded W1-to-clock 0.07; Benettin lambda1 = +0.0053 (marginal) -> treated as a 2-spacing periodic train'),
        ('tau23_chaotic', 'UNCLEAR', [f'{TCD}:191'], 'chaotic regime; no legacy measurement of the event train as clustered or rigid'),
        ('tau30_deeper_chaos', 'UNCLEAR', [f'{TCD}:192'], 'deeper-chaos regime; no legacy measurement of the event train as clustered or rigid')]:
    i, r = mg[cid]
    n = r['extraction_audit']['n_events']
    tau = r['extraction_audit']['tau']
    ms = round(mL(n) * n / 30000.0, 3)
    add(call_path='cross_substrate/mackey_glass_run.py:run (mackey_glass_run.py:65-118) -> cross_substrate/axes.py:compute_family_II(times) (mackey_glass_run.py:74; axes.py:427) -> ',
        input=f'Mackey-Glass local-maxima event times, tau={tau:g} (cell {cid})',
        source=f'{TCD}:156-185 mackey_glass(tau={tau:g}, n_steps=300000, dt=0.1, beta=0.2, gamma=0.1, n_pow=10, x0=1.2, discard=5000) -> {TCD}:215-226 local maxima (prominence 0.5*sd of first 500 samples) via mackey_glass_to_events(x, "local_maxima_prominence")',
        source_kind='generator', preprocessing='times = sorted peak indices * DT (0.1) (mackey_glass_run.py:70-71); NO unfolding despite the record text "unit-mean unfold" - raw time units passed',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('mackey-glass.jsonl', [i]) + ['extraction_audit.n_events = int(times.size) (mackey_glass_run.py:96)'],
        windows=win(f'{mL(n):g}', 'DDE time units (raw)') + f'; mean spacing not recorded: assuming events span ~ N_STEPS*DT = 30000, L ~ {ms:g} mean spacings (approximate)',
        windows_mean_spacings=[ms], rigidity=cls, rigidity_evidence=cls_ev + ref('mackey-glass.jsonl', [i]),
        evidence=['cross_substrate/mackey_glass_run.py:36-37', 'cross_substrate/mackey_glass_run.py:65-74'],
        notes=note + '. Deterministic generator (no seed). tau=4 cell has n=5 -> II null.', cells=[cid], file='mackey-glass.jsonl')
for i, r in nonnull('lorenz.jsonl'):
    n = r['extraction_audit']['n_events']; rho = r['extraction_audit']['rho']
    add(call_path='cross_substrate/lorenz_logistic_run.py:run_lorenz (lorenz_logistic_run.py:86-108) -> cross_substrate/axes.py:compute_family_II(ev) (lorenz_logistic_run.py:95; axes.py:427) -> ',
        input=f'Lorenz lobe-transition event train, rho={rho:g} (cell {r["cell_id"]})',
        source=f'{TCD}:284-311 lorenz_integrate(rho={rho:g}, n_steps=100000, dt=0.01, sigma=10, beta=8/3, x0=(1,1,1), discard=5000) -> {TCD}:314-330 lorenz_lobe_transition_events',
        source_kind='generator', preprocessing='events = sign changes of x; inter-crossing step counts (>0) normalised by their mean and cumsummed -> unit-mean positions (transition_calibrators_dynamical.py:323-330)',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('lorenz.jsonl', [i]) + ['extraction_audit.n_events = int(ev.size) (lorenz_logistic_run.py:102)'],
        windows=win(f'{mL(n):g}', 'unit-mean units') + '; L = mean spacings', windows_mean_spacings=[mL(n)],
        rigidity='UNCLEAR', rigidity_evidence=ref('lorenz.jsonl', [i]),
        evidence=['cross_substrate/lorenz_logistic_run.py:88-95'],
        notes='Chaotic regime (Benettin lambda1 > 0 in the record); no legacy measurement of the lobe-transition train as clustered or rigid. rho=20 (stable) has n=0 -> no II.',
        cells=[r['cell_id']], file='lorenz.jsonl')
lg = {r['cell_id']: (i, r) for i, r in nonnull('logistic.jsonl')}
for cid, cls, lab, note in [('r3.2_period_2', 'LATTICE', f'{TCD}:146', 'period-2 orbit: |x_{n+1}-x_n| constant -> every IEI equal -> a perfect clock (record I.1_w1_clock = 0, Sigma2 = 0)'),
                            ('r3.5_period_4', 'LATTICE', f'{TCD}:147', 'period-4 orbit: periodic IEI motif -> periodic train (record lambda < 0)'),
                            ('r3.7_chaos', 'UNCLEAR', f'{TCD}:148', 'chaotic regime; no legacy measurement of the IEI train as clustered or rigid'),
                            ('r3.83_period_3', 'LATTICE', f'{TCD}:149', 'period-3 window: periodic IEI motif -> periodic train (record lambda < 0)')]:
    i, r = lg[cid]
    n = r['extraction_audit']['n_events']; rr = r['extraction_audit']['r']
    add(call_path='cross_substrate/lorenz_logistic_run.py:run_logistic (lorenz_logistic_run.py:112-138) -> cross_substrate/axes.py:compute_family_II(ev) (lorenz_logistic_run.py:119; axes.py:427) -> ',
        input=f'logistic-map IEI event train, r={rr:g} (cell {cid})',
        source=f'{TCD}:46-58 logistic_iterate(r={rr:g}, x0=0.5, n_iter=200000, discard=200) -> {TCD}:98-121 logistic_to_events(x, "iei")',
        source_kind='generator', preprocessing='IEIs = |x_{n+1}-x_n| (> 1e-12 kept), divided by their mean, cumsum with a leading 0 -> unit-mean positions (transition_calibrators_dynamical.py:114-121)',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('logistic.jsonl', [i]) + ['extraction_audit.n_events = int(ev.size) (lorenz_logistic_run.py:131)'],
        windows=win(f'{mL(n):g}', 'unit-mean units') + '; L = 50 mean spacings', windows_mean_spacings=[mL(n)],
        rigidity=cls, rigidity_evidence=[lab] + ref('logistic.jsonl', [i]), evidence=['cross_substrate/lorenz_logistic_run.py:114-119'],
        notes=note + '. r=2.5 (fixed point) has n=1 -> no II.', cells=[cid], file='logistic.jsonl')
db = {r['cell_id']: (i, r) for i, r in nonnull('dynamical-breadth.jsonl')}
for cid, cls, note in [('chua_alpha8.5', 'LATTICE', 'record Benettin lambda1 = -0.11 and I.1_w1_clock = 0.002: periodic orbit -> near-clock train'),
                       ('chua_alpha10', 'LATTICE', 'record lambda1 = -0.006 and I.1_w1_clock = 0.003: periodic orbit -> near-clock train'),
                       ('chua_alpha13', 'LATTICE', 'record lambda1 = -0.0005 and I.1_w1_clock = 0.0013: periodic orbit -> near-clock train'),
                       ('henon_a0.9', 'LATTICE', 'record lambda1 < 0, I.1_w1_clock = 0 and Sigma2 = 0: periodic orbit -> exact clock (every 2nd iterate)'),
                       ('henon_a1.06', 'LATTICE', 'record I.1_w1_clock = 0 and Sigma2 = 0 (median upcrossings exactly periodic) although lambda1 = +0.047'),
                       ('henon_a1.2', 'UNCLEAR', 'chaotic (lambda1 = +0.30); no legacy measurement of the event train as clustered or rigid'),
                       ('henon_a1.4', 'UNCLEAR', 'chaotic (lambda1 = +0.42); no legacy measurement of the event train as clustered or rigid')]:
    i, r = db[cid]
    n = r['extraction_audit']['n_events']
    if cid.startswith('chua'):
        a = r['extraction_audit']['alpha']
        src = f'cross_substrate/dynamical_breadth.py:82-89 chua(alpha={a:g}, beta=28, m0=-1.143, m1=-0.714), s0=(0.1,0,0) -> traj_flow(f, s0, n=80000, dt=0.01, discard=20000) (dynamical_breadth.py:42-49,144) -> x = traj[:,0]'
        prep = 'events = median-upcrossing step index * dt (0.01) (dynamical_breadth.py:68-72,147); raw time units, NO unfolding'
        ms = round(mL(n) * n / 800.0, 3); unit = 'flow time units (raw)'; msn = f'; assuming events span ~ 80000*0.01 = 800 time units, L ~ {ms:g} mean spacings (approximate)'
        ev = ['cross_substrate/dynamical_breadth.py:141-150']
    else:
        a = r['extraction_audit']['a']
        src = f'cross_substrate/dynamical_breadth.py:106-113 henon_traj(a={a:g}, b=0.3, n=80000, discard=2000), x0=y0=0.1 -> x = traj[:,0]'
        prep = 'events = iterate indices of upcrossings of median(x) (dynamical_breadth.py:136-139); raw integer iterate index, NO unfolding'
        ms = round(mL(n) * n / 80000.0, 3); unit = 'iterate-index units (raw)'; msn = f'; events span ~ 80000 iterates, so L ~ {ms:g} mean spacings (approximate)'
        ev = ['cross_substrate/dynamical_breadth.py:133-150']
    add(call_path='cross_substrate/dynamical_breadth.py:sweep (dynamical_breadth.py:156-180) -> _task (dynamical_breadth.py:132-153) -> cross_substrate/axes.py:compute_family_II(ev) (dynamical_breadth.py:150; axes.py:427) -> ',
        input=f'{cid.split("_")[0].capitalize()} median-upcrossing event train ({cid})', source=src, source_kind='generator', preprocessing=prep,
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('dynamical-breadth.jsonl', [i]) + ['extraction_audit.n_events = int(ev.size) (dynamical_breadth.py:153,171)'],
        windows=win(f'{mL(n):g}', unit) + msn, windows_mean_spacings=[ms], rigidity=cls, rigidity_evidence=ref('dynamical-breadth.jsonl', [i]),
        evidence=ev, notes=note + '. Rossler (5), Duffing (4) and chua_alpha15.6 cells have n < 200 -> II null, no rows.',
        cells=[cid], file='dynamical-breadth.jsonl')

# ───────────────────────── F. chains and quasi-periodic operators ─────────────────────────
st = {r['cell_id']: (i, r) for i, r in nonnull('sturmian.jsonl')}
for cid, (i, r) in st.items():
    ea = r['extraction_audit']; n = ea['n_events']; al = ea['alpha']
    ms = round(50.0 * n / ea['N_word'], 3)
    rational = ea['lagrange_class'] == 'rational'
    add(call_path='cross_substrate/sturmian_run.py:run (sturmian_run.py:71-116) -> cross_substrate/axes.py:compute_family_II(ev) (sturmian_run.py:85; axes.py:427) -> ',
        input=f'Sturmian-word 1-positions (Beatty sequence), alpha={al:.10g} [{ea["lagrange_class"]}] (cell {cid})',
        source=f'cross_substrate/sturmian_run.py:56-61 sturmian_events(alpha={al:.16g}, n=400000, phi=sqrt(2)/2) (N=400000, PHI at sturmian_run.py:37-38; alpha list sturmian_run.py:42-53)',
        source_kind='generator', preprocessing='positions = integer indices k where floor((k+1)alpha+phi) - floor(k alpha+phi) = 1; RAW integer positions, NO unfolding (mean spacing 1/alpha)',
        n=n, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('sturmian.jsonl', [i]) + ['extraction_audit.n_events = int(ev.size) (sturmian_run.py:104)'],
        windows=win('50', 'integer index units (raw)') + f'; mean spacing = N_word/n = {ea["N_word"]/n:.4g}, so L = {ms:g} mean spacings',
        windows_mean_spacings=[ms], rigidity='LATTICE' if rational else 'CHAIN',
        rigidity_evidence=['cross_substrate/sturmian_run.py:52' if rational else 'cross_substrate/sturmian_run.py:4-6', 'cross_substrate/sturmian_hamiltonian_run.py:5'],
        evidence=['cross_substrate/sturmian_run.py:37-38', 'cross_substrate/sturmian_run.py:56-61', 'cross_substrate/sturmian_run.py:77-85'],
        notes=('alpha = 3/5: the word is periodic with period 5 (rational control, sturmian_run.py:52) -> periodic train, LATTICE.' if rational else
               'Sturmian/Beatty chain (3-distance rigid word, sturmian_hamiltonian_run.py:5).'),
        cells=[cid], file='sturmian.jsonl')

POLY = 'cross_substrate/sturmian_hamiltonian_run.py:61-67 poly_unfold(eigs, deg=12): sorted eigenvalues -> polyval of a degree-12 fit of rank vs E (smooth IDS) -> ~unit mean in rank units (global; the Cantor spectrum makes local density very non-uniform)'
QP = 'SUBPOISSON:quasi-periodic operator spectrum'
sh = nonnull('sturmian-hamiltonian.jsonl')
irr = [(i, r) for i, r in sh if r['extraction_audit']['lagrange_class'] != 'rational']
rat = [(i, r) for i, r in sh if r['extraction_audit']['lagrange_class'] == 'rational']
SH_CP = 'cross_substrate/sturmian_hamiltonian_run.py:run (sturmian_hamiltonian_run.py:121-158) -> cross_substrate/axes.py:compute_family_II(poly_unfold(sturmian_eigs(alpha, phi))) per phi (sturmian_hamiltonian_run.py:135; axes.py:427) -> '
for grp, lab, rig, rnote in [(irr, 'irrational alpha (golden, silver, bronze, sqrt3-1, e-2, Liouville)', QP + ' (Sturmian/Fibonacci Hamiltonian, Cantor spectrum for all lambda > 0)',
                              'Sturmian Hamiltonian = quasi-periodic operator (Fibonacci Hamiltonian at golden; sturmian_hamiltonian_run.py:8-10).'),
                             (rat, 'rational alpha = 3/5 control (periodic potential)', 'SUBPOISSON:periodic (period-5) Schrodinger operator band spectrum (rational control)',
                              'alpha = 3/5 gives a period-5 potential (control, sturmian_hamiltonian_run.py:50): band spectrum, not quasi-periodic.')]:
    add(call_path=SH_CP, input=f'Sturmian-Hamiltonian eigenvalues, lambda=2, N=8000, one call per phi in (k+0.5)/8, {lab}',
        source='cross_substrate/sturmian_hamiltonian_run.py:54-58 sturmian_eigs(alpha, phi, lam=2.0, n=8000): eigvalsh_tridiagonal(V = 2*chi_[1-alpha,1)({n alpha + phi}), off-diag 1); alphas sturmian_hamiltonian_run.py:42-51',
        source_kind='generator', preprocessing=POLY, n=8000, n_values=None, n_range=None, n_varies_over=None,
        n_evidence=ref('sturmian-hamiltonian.jsonl', [i for i, _ in grp]) + ['extraction_audit.N = 8000 (sturmian_hamiltonian_run.py:36): N eigenvalues per phi'],
        windows=win('50', 'rank-unfolded units') + '; ~unit mean globally, L ~ 50 mean spacings; the record value is the MEAN over the 8 per-phi calls (sturmian_hamiltonian_run.py:136-138)',
        windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=['cross_substrate/sturmian_hamiltonian_run.py:8-10', 'cross_substrate/sturmian_hamiltonian_run.py:42-51'],
        evidence=['cross_substrate/sturmian_hamiltonian_run.py:36-38', 'cross_substrate/sturmian_hamiltonian_run.py:54-67', 'cross_substrate/sturmian_hamiltonian_run.py:135-138'],
        notes=rnote + f' {len(grp)} cells. 8 site calls per cell (phis), each on its own N=8000 spectrum; per-phi positions are NOT concatenated.',
        cells=None, file='sturmian-hamiltonian.jsonl')

def op_row(fn, script_cp, inp, src, kinds, n_ev_extra, ev, rig, rig_ev, note, sel=None, prep=POLY):
    rows = [(i, r) for i, r in nonnull(fn) if sel is None or sel(r)]
    ns = sorted(set(r['extraction_audit']['N'] for _, r in rows))
    add(call_path=script_cp, input=inp, source=src, source_kind=kinds, preprocessing=prep,
        n=ns[0] if len(ns) == 1 else None, n_values=ns if len(ns) > 1 else None, n_range=[ns[0], ns[-1]] if len(ns) > 1 else None,
        n_varies_over=('per cell N (system size = eigenvalues per phi call)' if len(ns) > 1 else None),
        n_evidence=ref(fn, [i for i, _ in rows]) + ['extraction_audit.N (eigenvalues per phi call)'] + n_ev_extra,
        windows=win('50', 'rank-unfolded units') + '; ~unit mean globally, so L ~ 50 mean spacings; the record value is the MEAN of the per-phi calls',
        windows_mean_spacings=[50.0], rigidity=rig, rigidity_evidence=rig_ev, evidence=ev, notes=note + f' {len(rows)} cells.', cells=None, file=fn)

AMG = 'phase35a/unfold_rotnum.py:32-35 am_eigs(lam, N, phi, theta): eigvalsh_tridiagonal(2*lam*cos(2*pi*(theta*n + phi)), off-diag 1)'
SEG = 'cross_substrate/sturmian_hamiltonian_run.py:54-58 sturmian_eigs(alpha, phi, lam, n)'
AMRIG = QP + ' (almost-Mathieu operator)'
AMRIG_EV = ['cross_substrate/am_confluence.py:8-11']
FIBRIG = QP + ' (Sturmian/Fibonacci Hamiltonian)'
FIBRIG_EV = ['cross_substrate/sturmian_hamiltonian_run.py:8-10', 'cross_substrate/fibonacci_lambda_run.py:14-15']

op_row('fibonacci-lambda.jsonl', 'cross_substrate/fibonacci_lambda_run.py:sweep (fibonacci_lambda_run.py:89-130) -> _task -> _fingerprint (fibonacci_lambda_run.py:63-80) -> cross_substrate/axes.py:compute_family_II(u) per phi (fibonacci_lambda_run.py:74; axes.py:427) -> ',
       'Fibonacci-Hamiltonian eigenvalues (alpha = golden), lambda in {0.25..8}, 8 phis per cell', SEG + ' with alpha=(sqrt5-1)/2, lam in LAMBDAS (fibonacci_lambda_run.py:57), n=N_BASE 50000 plus N_CONV {2.0: 8000, 100000} (fibonacci_lambda_run.py:55,58), phi=(k+0.5)/8',
       'generator', ['cross_substrate/fibonacci_lambda_run.py:55-58', 'cross_substrate/fibonacci_lambda_run.py:90-91'],
       ['cross_substrate/fibonacci_lambda_run.py:63-80'], FIBRIG, FIBRIG_EV, 'N = 50000 for 11 lambdas; lambda=2 also at N=8000 and 100000.')
op_row('fibonacci-lambda-theta.jsonl', 'cross_substrate/theta_class_correspondence.py:run (theta_class_correspondence.py:92-134) -> _task (fib) -> _fingerprint (theta_class_correspondence.py:64-80) -> cross_substrate/axes.py:compute_family_II(u) per phi (theta_class_correspondence.py:76; axes.py:427) -> ',
       'Sturmian/Fibonacci-Hamiltonian eigenvalues for alpha in {golden, silver, bronze, Liouville}, lambda in {0.5..8}, 8 phis per cell', SEG + ' with alpha from CLASSES (theta_class_correspondence.py:54-59), lam in FIB_LAMBDAS (theta_class_correspondence.py:60), n=50000, phi=(k+0.5)/8',
       'generator', ['cross_substrate/theta_class_correspondence.py:51', 'cross_substrate/theta_class_correspondence.py:94'],
       ['cross_substrate/theta_class_correspondence.py:64-89'], FIBRIG, FIBRIG_EV, '4 classes x 11 lambdas.')
op_row('am-confluence-theta.jsonl', 'cross_substrate/theta_class_correspondence.py:run (theta_class_correspondence.py:92-134) -> _task (am) -> _fingerprint (theta_class_correspondence.py:64-80) -> cross_substrate/axes.py:compute_family_II(u) per phi (theta_class_correspondence.py:76; axes.py:427) -> ',
       'almost-Mathieu eigenvalues at the self-dual lambda=1, theta in {golden, silver, bronze, Liouville}, 8 phis per cell', AMG + ' with lam=1.0, N=50000, theta from CLASSES (theta_class_correspondence.py:54-61), phi=(k+0.5)/8',
       'generator', ['cross_substrate/theta_class_correspondence.py:51', 'cross_substrate/theta_class_correspondence.py:93'],
       ['cross_substrate/theta_class_correspondence.py:64-89'], AMRIG, AMRIG_EV, 'AM-critical per Lagrange class.')
op_row('am-confluence.jsonl', 'cross_substrate/am_confluence.py:sweep (am_confluence.py:143-189) -> _sweep_task -> _fingerprint (am_confluence.py:78-98) -> cross_substrate/axes.py:compute_family_II(u) per phi (am_confluence.py:92; axes.py:427) -> ',
       'almost-Mathieu eigenvalues at golden theta, lambda in {0.5..1.5} through criticality, 8 phis per cell', AMG + ' with theta=golden, lam in LAMBDAS (am_confluence.py:68), N=N_BASE 50000 plus N_CONV {1.0: 100000, 200000; 0.99: 100000; 1.01: 100000} (am_confluence.py:66,70), phi=(k+0.5)/8',
       'generator', ['cross_substrate/am_confluence.py:66-70', 'cross_substrate/am_confluence.py:144-145'],
       ['cross_substrate/am_confluence.py:78-98'], AMRIG, AMRIG_EV, 'lambda<1 sub-critical (AC bands), 1 critical (Cantor), >1 localized (pure point) - all quasi-periodic operator spectra.')
op_row('lambda-star-classes.jsonl', 'cross_substrate/lambda_star_classes.py:run (lambda_star_classes.py:107-150) -> _task (am) -> _fingerprint (lambda_star_classes.py:72-87) -> cross_substrate/axes.py:compute_family_II(u) per phi (lambda_star_classes.py:83; axes.py:427) -> ',
       'almost-Mathieu eigenvalues at lambda=1 for 9 theta classes (golden, silver, bronze, metallic4, metallic5, e-2, ln2, pi-3, Liouville), 8 phis per cell', AMG + ' with lam=1.0, N=50000, theta from CLASSES (lambda_star_classes.py:58-69), phi=(k+0.5)/8',
       'generator', ['cross_substrate/lambda_star_classes.py:53', 'cross_substrate/lambda_star_classes.py:108'],
       ['cross_substrate/lambda_star_classes.py:72-94'], AMRIG, AMRIG_EV, 'AM-critical cells.', sel=lambda r: r['extraction_audit'].get('operator') == 'am')
op_row('lambda-star-classes.jsonl', 'cross_substrate/lambda_star_classes.py:run (lambda_star_classes.py:107-150) -> _task (fib) -> _fingerprint (lambda_star_classes.py:72-87) -> cross_substrate/axes.py:compute_family_II(u) per phi (lambda_star_classes.py:83; axes.py:427) -> ',
       'Sturmian-Hamiltonian eigenvalues for 9 alpha classes x 11 lambdas (LAM_GRID 1..16), 8 phis per cell', SEG + ' with alpha from CLASSES (lambda_star_classes.py:58-69), lam in LAM_GRID (lambda_star_classes.py:54), n=50000, phi=(k+0.5)/8',
       'generator', ['cross_substrate/lambda_star_classes.py:53-54', 'cross_substrate/lambda_star_classes.py:109'],
       ['cross_substrate/lambda_star_classes.py:72-94'], FIBRIG, FIBRIG_EV, 'Fibonacci-side cells (non-metallic alphas e-2, ln2, pi-3, Liouville are Sturmian Hamiltonians of non-quadratic slope).', sel=lambda r: r['extraction_audit'].get('operator') == 'fib')
op_row('lambda-star-nconv.jsonl', 'cross_substrate/lambda_star_nconv.py:run (lambda_star_nconv.py:94-) -> _task (am) -> _fingerprint (lambda_star_nconv.py:56-71) -> cross_substrate/axes.py:compute_family_II(u) per phi (lambda_star_nconv.py:67; axes.py:427) -> ',
       'almost-Mathieu eigenvalues at lambda=1, theta in {e-2, pi-3}, N=100000, 8 phis per cell', AMG + ' with lam=1.0, N=100000 (lambda_star_nconv.py:45), theta = e-2 or pi-3 (lambda_star_nconv.py:48-53), phi=(k+0.5)/8',
       'generator', ['cross_substrate/lambda_star_nconv.py:45', 'cross_substrate/lambda_star_nconv.py:96-97'],
       ['cross_substrate/lambda_star_nconv.py:56-80'], AMRIG, AMRIG_EV, 'N-confirmation AM cells.', sel=lambda r: r['extraction_audit'].get('operator') == 'am')
op_row('lambda-star-nconv.jsonl', 'cross_substrate/lambda_star_nconv.py:run (lambda_star_nconv.py:94-) -> _task (fib) -> _fingerprint (lambda_star_nconv.py:56-71) -> cross_substrate/axes.py:compute_family_II(u) per phi (lambda_star_nconv.py:67; axes.py:427) -> ',
       'Sturmian-Hamiltonian eigenvalues, alpha in {e-2 (lam 3,3.5,4,5), pi-3 (lam 6,8,10)}, N=100000, 8 phis per cell', SEG + ' with n=100000, alpha/lams from CELLS (lambda_star_nconv.py:48-53), phi=(k+0.5)/8',
       'generator', ['cross_substrate/lambda_star_nconv.py:45', 'cross_substrate/lambda_star_nconv.py:98'],
       ['cross_substrate/lambda_star_nconv.py:56-80'], FIBRIG, FIBRIG_EV, 'N-confirmation Fibonacci-side cells.', sel=lambda r: r['extraction_audit'].get('operator') == 'fib')
op_row('liouville-nconv.jsonl', 'cross_substrate/liouville_nconv.py:run (liouville_nconv.py:88-) -> _task (am) -> _fingerprint (liouville_nconv.py:60-76) -> cross_substrate/axes.py:compute_family_II(u) per phi (liouville_nconv.py:71; axes.py:427) -> ',
       'almost-Mathieu eigenvalues at lambda=1, theta = Liouville sum 10^-k!, N in {100000, 200000}, 8 phis per cell', AMG + ' with lam=1.0, theta=LIOUVILLE (liouville_nconv.py:49), N from AM_TASKS (liouville_nconv.py:55), phi=(k+0.5)/8',
       'generator', ['cross_substrate/liouville_nconv.py:55'], ['cross_substrate/liouville_nconv.py:60-86'], AMRIG, AMRIG_EV, 'AM-critical Liouville N-convergence.',
       sel=lambda r: r['extraction_audit'].get('operator') == 'am')
op_row('liouville-nconv.jsonl', 'cross_substrate/liouville_nconv.py:run (liouville_nconv.py:88-) -> _task (fib) -> _fingerprint (liouville_nconv.py:60-76) -> cross_substrate/axes.py:compute_family_II(u) per phi (liouville_nconv.py:71; axes.py:427) -> ',
       'Sturmian-Hamiltonian eigenvalues, alpha = Liouville, lambda 8 at N 100000/200000 and lambda 6,10,12,16 at N 100000, 8 phis per cell', SEG + ' with alpha=LIOUVILLE, FIB_TASKS (liouville_nconv.py:56-57), phi=(k+0.5)/8',
       'generator', ['cross_substrate/liouville_nconv.py:56-57'], ['cross_substrate/liouville_nconv.py:60-86'], FIBRIG, FIBRIG_EV, 'Fibonacci-Liouville N-convergence.',
       sel=lambda r: r['extraction_audit'].get('operator') == 'fib')

# am.jsonl (rotnum leg)
rows = nonnull('am.jsonl')
Ns = sorted(set(r['extraction_audit']['N'] for _, r in rows))
add(call_path='cross_substrate/am_reextract.py:main --agg --cells all (tierC_runner.sh:26) -> aggregate (am_reextract.py:142-215) -> cross_substrate/axes.py:compute_family_II(p) per phi (am_reextract.py:164; axes.py:427) -> ',
    input='almost-Mathieu eigenvalues (16 phis per cell), rotation-number IDS unfolded; 11 cells: sup lambda=1.5 / sub lambda=0.5 at golden, silver, bronze, Liouville theta',
    source=LIVE + 'cross_substrate/coordinates/am_work/unf_<cell>_phi<i>_L<L>.npy (16 per cell, all 11 present) = checkpoints of ' + AMG + ' (stage A, am_reextract.py:89-98) unfolded by phase35a/unfold_rotnum.py:56-60 unfold_rotnum(e, lam, theta, L, phis=(phi,)) (stage B, am_reextract.py:101-112); cell params am_reextract.py:54-74; phi = i/32 (am_reextract.py:48-49)',
    source_kind='derived', preprocessing='unfold_rotnum: positions = Sturm-count rotation-number IDS(E) at L sites (L_target 1.6e6..2.56e7 per cell) x N -> unit mean; per-phi positions passed separately, NOT concatenated (am_reextract.py:155-165)',
    n=None, n_values=Ns, n_range=[Ns[0], Ns[-1]], n_varies_over='per cell N (N eigenvalues per phi call): ' + ', '.join(f"{r['cell_id'].split('/')[0]}->{r['extraction_audit']['N']}" for _, r in rows),
    n_evidence=ref('am.jsonl', [i for i, _ in rows]) + ['extraction_audit.N; n_pooled_spacings = 16 x 0.96 x (N-1) confirms N positions per phi'],
    windows=win('50', 'rotnum-unfolded units') + '; unit mean, so L = 50 mean spacings; record value = mean over 16 per-phi calls (am_reextract.py:165-168)',
    windows_mean_spacings=[50.0], rigidity=AMRIG, rigidity_evidence=AMRIG_EV + ['cross_substrate/am_reextract.py:54-74'],
    evidence=['cross_substrate/am_reextract.py:142-170', 'phase35a/unfold_rotnum.py:38-60'],
    notes='Rotnum leg (distinct from the poly_unfold leg of am-confluence). sub_N70k* and sub_N125k cells are flagged L_converged=False in the record.', cells=None, file='am.jsonl')

BRO_SRC = '$HOME/fmexplorer/brocot/phase3/partial_prediction.py:74 predict_partials([1.0, alpha], [depth, depth], f_carrier=220.0) (defaults threshold -50 dB, 20-20000 Hz, 0.5 Hz bin merge) - EXTERNAL repo /home/combust/fmexplorer/brocot, not in the pinned tree'
rows = nonnull('brocot-approximability.jsonl')
ns = sorted(r['n_partials'] for _, r in rows)
add(call_path='cross_substrate/brocot_approximability.py:run (brocot_approximability.py:95-) -> _fingerprint(sp.freqs) (brocot_approximability.py:72-90) -> cross_substrate/axes.py:compute_family_II(f) (brocot_approximability.py:83; axes.py:427) -> ',
    input='brocot.fm FM partial frequencies {(m + k alpha) x 220 Hz} for the 9 Lagrange-class alphas at depth 6 and 8',
    source=BRO_SRC + '; alphas brocot_approximability.py:55-65, depths brocot_approximability.py:53',
    source_kind='generator', preprocessing='f = sorted partial frequencies in Hz, passed RAW (no unfolding; verify/tier2_longrange_unfold.py:163 notes the same)',
    n=None, n_values=sorted(set(ns)), n_range=[ns[0], ns[-1]], n_varies_over='per (class, depth): depth 6 -> 233-234 partials, depth 8 -> 343-345; depths 1-5 have n < 200 -> II null (45 records)',
    n_evidence=ref('brocot-approximability.jsonl', [i for i, _ in rows]) + ['record field n_partials = sp.freqs.size (brocot_approximability.py:107)'],
    windows=win('5 (n=233,234; 0.02n<5) / 6.86-6.9 (n=343-345)', 'HERTZ (raw)') + '; partial-set span not recorded -> mean spacings not derivable',
    windows_mean_spacings=None, rigidity='SUBPOISSON:quasi-periodic FM partial set {(m + k alpha) f_c} (brocot.fm / Farey-Brocot family; two-frequency comb)',
    rigidity_evidence=['cross_substrate/brocot_approximability.py:9-12'], evidence=['cross_substrate/brocot_approximability.py:72-90', 'cross_substrate/brocot_approximability.py:95-110', 'verify/tier2_longrange_unfold.py:163'],
    notes='Generator lives outside the pin (brocot repo); a rerun must pin that repo. Positions in Hz: matched_L gives 5-6.9 Hz, a fraction of a typical partial spacing.', cells=None, file='brocot-approximability.jsonl')
rows = nonnull('cf-discriminator.jsonl')
ns = sorted(r['n_partials'] for _, r in rows)
add(call_path='cross_substrate/cf_discriminator.py:run (cf_discriminator.py:126-) -> brocot_q(alpha) (cf_discriminator.py:119-123) -> cross_substrate/brocot_approximability.py:_fingerprint(sp.freqs) (brocot_approximability.py:72-90) -> cross_substrate/axes.py:compute_family_II(f) (brocot_approximability.py:83; axes.py:427) -> ',
    input='brocot.fm FM partial frequencies at depth 8 for 7 CF targets (golden, silver, periodic_12, thue_morse_12, fib_word_12, e-2, Liouville)',
    source=BRO_SRC.replace('[depth, depth]', '[8.0, 8.0]') + '; alphas cf_discriminator.py:85-93 (CF-constructed via alpha_from_cf, cf_discriminator.py:60-80)',
    source_kind='generator', preprocessing='f = sorted partial frequencies in Hz, passed RAW (no unfolding)',
    n=None, n_values=sorted(set(ns)), n_range=[ns[0], ns[-1]], n_varies_over='per target alpha',
    n_evidence=ref('cf-discriminator.jsonl', [i for i, _ in rows]) + ['record field n_partials = sp.freqs.size (cf_discriminator.py:121-123,138)'],
    windows=win('6.86-6.9', 'HERTZ (raw)') + '; partial-set span not recorded -> mean spacings not derivable', windows_mean_spacings=None,
    rigidity='SUBPOISSON:quasi-periodic FM partial set {(m + k alpha) f_c} (brocot.fm / Farey-Brocot family; two-frequency comb)',
    rigidity_evidence=['cross_substrate/brocot_approximability.py:9-12', 'cross_substrate/cf_discriminator.py:1-22'],
    evidence=['cross_substrate/cf_discriminator.py:119-140'], notes='Same input kind as brocot-approximability depth 8. Generator outside the pin.', cells=None, file='cf-discriminator.jsonl')

# ───────────────────────── write ─────────────────────────
KEYS = ["claim", "entry", "call_path", "input", "source", "source_kind", "preprocessing", "n", "n_values", "n_range", "n_varies_over",
        "n_evidence", "windows", "windows_mean_spacings", "rigidity", "rigidity_evidence", "on_verdict_path", "evidence", "notes", "grade"]
out = []
for inp in INPUTS:
    for entry, site in SITE.items():
        row = {"claim": "XSUB_FINGERPRINTS", "entry": entry, "call_path": inp['call_path'] + site, "input": inp['input'],
               "source": inp['source'], "source_kind": inp['source_kind'], "preprocessing": inp['preprocessing'],
               "n": inp['n'], "n_values": inp['n_values'], "n_range": inp['n_range'], "n_varies_over": inp['n_varies_over'],
               "n_evidence": inp['n_evidence'], "windows": inp['windows'], "windows_mean_spacings": inp['windows_mean_spacings'],
               "rigidity": inp['rigidity'], "rigidity_evidence": inp['rigidity_evidence'], "on_verdict_path": "yes",
               "evidence": inp['evidence'] + AX_EV, "notes": f"[record: cross_substrate/coordinates/{inp['file']}] " + inp['notes'], "grade": "READER"}
        assert list(row) == KEYS
        out.append(row)
with open(OUT, 'w') as fh:
    for r in out:
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(INPUTS), 'inputs', len(out), 'rows')
c = collections.Counter(r['rigidity'].split(':')[0] for r in out)
print(c)
for inp in INPUTS:
    print(f"{inp['file']:34s} n={inp['n']} range={inp['n_range']} rig={inp['rigidity'][:40]} | {inp['input'][:70]}")

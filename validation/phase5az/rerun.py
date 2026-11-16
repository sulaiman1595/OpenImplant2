"""Phase 5az, step 4 (METRIC.md, addendum): (1) the levels found EXPOSED by screen.py re-run with 16 times the ions,
settings exactly as then; (2) the states of Phase 5ay re-judged with honest errors; (3) a check of the honest-error
estimator on the 24 seed runs of seeds.py and a count of how erratic the single-run jackknife is.
Honest error everywhere = standard deviation of 8 disjoint subsets / sqrt(8).   usage: python validation/phase5az/rerun.py
"""
import csv, json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); V = os.path.join(here, '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(V, 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); NSUB = 8; NG = 20
logf = open(os.path.join(here, 'rerun.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(name, fn):
    f = os.path.join(RUNS, name + '.npz')
    if not os.path.exists(f):
        t = time.time(); r = fn(); ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0]); print('   run %s: %.0f s' % (name, time.time() - t), flush=True)
    return np.load(f)['x']


def crossings(x, n, dose, binw, levels, xmax=9000.0):
    edges = np.arange(0.0, xmax + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * binw * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels])


def honest(fn, x):
    full = fn(x, 1.0); sub = np.array([fn(x[k::NSUB], 1.0 / NSUB) for k in range(NSUB)])
    return full, np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan)


def state(v, h, m, tol):
    out = border = False
    for a, b, c, d in zip(v, h, m, tol):
        if not np.isfinite(a):
            out = True; continue
        margin = d - abs(a - c); bd = (not np.isfinite(b)) or abs(margin) < 2 * b; border = border or bd; out = out or (margin < 0 and not bd)
    return 'MISSED' if out else 'UNDECIDED' if border else 'FITTED'


def show(name, labels, old, v, h, m, tol, then):
    s = state(v, h, m, tol)
    log('   %-30s then: %s (%s)' % (name, ' | '.join('%s %+5.1f %%' % (l, 100 * (a / c - 1)) for l, a, c in zip(labels, old, m)), then))
    log('   %-30s now:  %s   %s' % ('', ' | '.join('%s %+5.1f +- %.1f %%' % (l, 100 * (a / c - 1), 100 * b / c) for l, a, b, c in zip(labels, v, h, m)), s))
    return s


res = {}
log('Phase 5az step 4, part 1: exposed levels re-run with 16 times the ions; deviation from SIMS +- honest error (% of the depth)')
# ---- Phase 5k: Cai fig3 (7 / 30), 15 and 35 keV, preset set K1_imsil; then 51,200 ions, now 819,200
log(''); log('=== Phase 5k (basis of the boron preset): Cai, 7 / 30, set K1_imsil, 16 A oxide, no damage; 819,200 ions')
DEPTH = {15: 12000, 35: 20000}; old = json.load(open(os.path.join(V, 'phase5k', 'compare_hobler.json')))
for kev in (15, 35):
    d = np.loadtxt(os.path.join(root, 'data', 'cai1999', 'fig3_sims_%dkeV.csv' % kev), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; dl = {}
    for k in range(1, 9):
        L = d[:, 1].max() - 0.5 * k
        if L < 16.0:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is not None:
            dl[k] = r[0] * 1e4
    o = old['fig3|%d|K1_imsil' % kev]; ks = sorted(dl)[:len(o['rel'])]; m = np.array([dl[k] for k in ks])
    x = cached('5k_fig3_%d' % kev, lambda: C.implant_si('B', kev, 1e13, tilt=7.0, twist=30.0, n_ions=819200, depth=DEPTH[kev], oxide=16.0, damage=False, n_batches=50, stopping='hobler', hobler_table='imsil'))
    def fn(s, fr, ks=ks, kev=kev):
        q = M.sim_levels(s, DEPTH[kev], ks); return np.array([q[k] for k in ks])
    v, h = honest(fn, x); res['5k|%d' % kev] = show('7 / 30, %d keV' % kev, ['-%.1f' % (0.5 * k) for k in ks], np.array(o['depth']), v, h, m, 0.10 * m, 'FITS')

# ---- Phase 5ar: Tian BF2 65 keV 5e14, model A + preset, bare; then 102,400 ions, now 1,638,400
log(''); log('=== Phase 5ar: Tian, BF2 65 keV, 5e14, 1 / 0, model A + preset, bare; 1,638,400 ions')
d = np.loadtxt(os.path.join(root, 'data', 'tian1998', 'fig7a_sims_5e14.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
lv = (3e19, 2e19); m = np.array([M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))[0] for L in lv])
o = json.load(open(os.path.join(V, 'phase5ar', 'compare_bf2.json')))['Tian BF2 65 keV 5e14|ox0|boron_imsil|model A']
x = cached('5ar_tian_5e14_modelA', lambda: C.implant_si('BF2', 65, 5e14, tilt=1.0, twist=0.0, n_ions=1638400, depth=4000, oxide=0.0, bf2_damage='bohmayr', preset='boron_imsil'))
v, h = honest(lambda s, fr: crossings(s, 1638400 * fr, 5e14, 25.0, [np.log10(L) for L in lv], 4500.0), x)
res['5ar'] = show('5e14, model A', ['3e19', '2e19'], np.array(o['value']), v, h, m, 0.10 * m, 'FITS')

# ---- Phase 5aw: Klein, preset, bare; then 102,400 ions, now 1,638,400
log(''); log('=== Phase 5aw: Klein, boron 1e13, preset, bare surface; 1,638,400 ions')
K = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    K.setdefault((int(r['kev']), int(r['rotation_deg']), int(r['tilt_deg'])), {})[float(r['log10_conc'])] = (10 * float(r['depth_nm']), 10 * float(r['half_width_nm']))
LV = (17.0, 16.5, 16.0); o = json.load(open(os.path.join(V, 'phase5aw', 'compare_klein.json')))
for kev, rot, tilt in ((15, 0, 9), (35, 0, 9), (35, 30, 4)):
    x = cached('5aw_B%d_t%d_r%d' % (kev, tilt, rot), lambda: C.implant_si('B', kev, 1e13, tilt=float(tilt), twist=float(rot), n_ions=1638400, depth=5000 if kev == 15 else 8000, preset='boron_imsil'))
    binw = 25.0 if kev == 15 else 50.0; v, h = honest(lambda s, fr: crossings(s, 1638400 * fr, 1e13, binw, LV), x)
    m = np.array([K[(kev, rot, tilt)][L][0] for L in LV]); tol = np.array([max(0.10 * K[(kev, rot, tilt)][L][0], K[(kev, rot, tilt)][L][1]) for L in LV]); q = o['%d|%d|%d|boron_imsil' % (kev, rot, tilt)]
    res['5aw|%d|%d|%d' % (kev, rot, tilt)] = show('%d keV, rotation %d / tilt %d' % (kev, rot, tilt), ['1e17', '10^16.5', '1e16'], 10 * np.array(q['depth']), v, h, m, tol, 'FITTED' if q['fitted'] else 'missed')

# ---- part 2: Phase 5ay re-judged with honest errors (1,638,400-ion runs; honest error = sd of the 16 subsets / 4)
log(''); log('Part 2: Phase 5ay, the 1,638,400-ion runs re-judged with honest errors (sd of the 16 subsets of subsets.py / 4;')
log('        a level that not every subset reaches has no honest error and counts as borderline)')
G = {}
for l in open(os.path.join(root, 'data', 'gupta1992', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'dose':
        G.setdefault((q[0], q[1], q[2]), {})[float(q[3])] = (float(q[4]), float(q[5]))
S = {}
for r in json.load(open(os.path.join(here, 'subsets.json'))):
    S[(r['key'], r['L'])] = (r['full'], r['sd'] / 4.0)
names = ('V model A', 'B boron alone', 'W model A, weak rule')
for (dose, tilt, rot), lv in G.items():
    cells = []
    for sname in names:
        key = '%s|%s|%s|%s' % (dose, tilt, rot, sname); L_ = sorted(lv, reverse=True)
        v = np.array([S.get((key, L), (np.nan, np.nan))[0] for L in L_]); h = np.array([S.get((key, L), (np.nan, np.nan))[1] for L in L_])
        if dose == '8e15':                                   # the level 1e18 is not reached by the subsets: take the full-run depth from addition.log by recomputing
            x = np.load(os.path.join(V, 'phase5ay', 'runs', 'BF2_35_%s_t%s_r%s_%s_16x.npz' % (dose, tilt, rot, sname.split()[0])))['x']
            v = crossings(x, 1638400, 8e15, 25.0, L_, 4500.0)
        m = np.array([lv[L][0] for L in L_]); tol = np.array([max(0.10 * lv[L][0], lv[L][1]) for L in L_]); s = state(v, h, m, tol); res['5ay|%s' % key] = s
        cells.append('%s: %s' % (sname.split()[0], s))
    log('   %s, %s / %-2s  %s' % (dose, tilt, rot, ' ; '.join(cells)))

# ---- part 3: the estimator and the jackknife on the 24 seed runs
log(''); log('Part 3: on the 24 seed runs of seeds.py (102,400 ions): honest-error estimate of each single run against the true scatter of the eight seeds')
SE = json.load(open(os.path.join(here, 'seeds.json'))); n_low = n_all = 0; ratios = []
for tag, dose, lv in (('A', 1e13, (17.5,)), ('B', 1e14, (18.5, 18.0, 17.5, 17.0)), ('C', 1e13, (17.0, 16.5, 16.0))):
    est = []; jk = []
    for k in range(8):
        x = np.load(os.path.join(RUNS, '%s_seed%d.npz' % (tag, k)))['x']; fn = lambda s, fr: crossings(s, 102400 * fr, dose, 25.0, lv, 6000.0)
        est.append(honest(fn, x)[1]); grp = np.arange(len(x)) % NG; q = np.array([fn(x[grp != g], (NG - 1) / NG) for g in range(NG)]); jk.append(np.sqrt((NG - 1) / NG * np.nansum((q - np.nanmean(q, 0)) ** 2, 0)))
    est = np.array(est); jk = np.array(jk)
    for i, L in enumerate(lv):
        sd = SE[tag][i]['sd']; e = est[:, i]; e = e[np.isfinite(e)]; n_low += int((jk[:, i] < 0.5 * sd).sum()); n_all += 8; ratios.append(np.sqrt(np.mean(e ** 2)) / sd)
        log('   %s 10^%.1f: true scatter %5.1f A | honest estimate, single runs: %4.1f ... %4.1f (rms %4.1f, %d of 8 available) | jackknife: %4.1f ... %5.1f; under half the true scatter in %d of 8 runs'
            % (tag, L, sd, e.min(), e.max(), np.sqrt(np.mean(e ** 2)), len(e), jk[:, i].min(), jk[:, i].max(), (jk[:, i] < 0.5 * sd).sum()))
log('   honest estimate (rms) / true scatter: %.2f ... %.2f over the eight levels (1 = right; it assumes 1 / sqrt(ions))' % (min(ratios), max(ratios)))
log('   single-run jackknife under half the true scatter: %d of %d' % (n_low, n_all))
res['estimator_ratio'] = ratios; res['jackknife_under_half'] = [n_low, n_all]
json.dump(res, open(os.path.join(here, 'rerun.json'), 'w', newline='\n'), indent=1, default=float)

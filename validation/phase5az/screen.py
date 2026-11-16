"""Phase 5az, step 3 (first part): screening of earlier verdicts WITHOUT new simulations, from the cached runs of
Phases 5k (boron, Cai; preset set K1_imsil), 5aw and 5ax (boron, Klein) and 5ar (BF2, model A + preset).
For every judged level: the depth of the full cached run, the jackknife error as logged then (recomputed the same way),
and an HONEST error = standard deviation of the depths of 8 disjoint subsets (every 8th stopped ion) / sqrt(8)
(assumes the scatter falls as 1 / sqrt(ions); where a subset does not reach the level the honest error is not available).
A level is EXPOSED if it lies within two honest errors of its tolerance line (METRIC.md, step 3).
usage: python validation/phase5az/screen.py
"""
import csv, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); V = os.path.join(here, '..')
sys.path.insert(0, os.path.join(V, 'phase5a'))
import compare as M
NSUB = 8; NG = 20
logf = open(os.path.join(here, 'screen.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def crossings(x, n, dose, binw, levels, xmax=9000.0):
    edges = np.arange(0.0, xmax + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * binw * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return np.array([(np.nan if M.deepest_crossing(c, y, L) is None else M.deepest_crossing(c, y, L)[0]) for L in levels])


def honest(fn, x):
    """fn(sample, fraction of the run) -> depths.  full value, jackknife error (20 interleaved groups), honest error"""
    full = fn(x, 1.0); grp = np.arange(len(x)) % NG; jk = np.array([fn(x[grp != g], (NG - 1) / NG) for g in range(NG)])
    j = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    sub = np.array([fn(x[k::NSUB], 1.0 / NSUB) for k in range(NSUB)])
    h = np.where(np.isfinite(sub).all(0), sub.std(0, ddof=1) / np.sqrt(NSUB), np.nan)
    return full, j, h


TOT = {}
def report(phase, name, labels, v, j, h, m, tol):
    cells = []; t = TOT.setdefault(phase, dict(levels=0, exposed=0, na=0, curves=0, curves_exposed=0, under=0)); cexp = False
    for lab, a, b, c, d, e in zip(labels, v, j, h, m, tol):
        t['levels'] += 1
        if not np.isfinite(a):
            cells.append('%s: no tail' % lab); continue
        margin = e - abs(a - d)
        if not np.isfinite(c):
            t['na'] += 1; cells.append('%s: %+5.1f %% (honest error not available)' % (lab, 100 * (a / d - 1))); cexp = True; continue
        ex = abs(margin) < 2 * c; t['exposed'] += ex; cexp = cexp or ex; t['under'] += (c > 2 * b)
        cells.append('%s: %+5.1f %% +- %.1f (logged kind %.1f)%s' % (lab, 100 * (a / d - 1), 100 * c / d, 100 * b / d, ' EXPOSED' if ex else ''))
    t['curves'] += 1; t['curves_exposed'] += cexp
    log('   %-34s %s' % (name, ' | '.join(cells)))


# ---- Phases 5aw, 5ax: Klein (nm in the data; levels 1e17, 10^16.5, 1e16)
K = {}
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    K.setdefault((int(r['kev']), int(r['rotation_deg']), int(r['tilt_deg'])), {})[float(r['log10_conc'])] = (10 * float(r['depth_nm']), 10 * float(r['half_width_nm']))
LV = (17.0, 16.5, 16.0)
for phase, pat, n, title in (('5aw', 'B%d_t%d_r%d_boron_imsil.npz', 102400, 'Phase 5aw: Klein, preset, bare, 102,400 ions (verdict then: 4 of 8 off axis)'),
                             ('5ax', 'B%d_t%d_r%d_ox10_div0.250.npz', 409600, 'Phase 5ax: Klein, 10 A oxide, divergence 0.25, 409,600 ions (verdict then: 7 fitted, 1 undecided)'),
                             ('5ax b', 'B%d_t%d_r%d_ox10_div0.167.npz', 409600, 'Phase 5ax sensitivity: divergence 0.167 (then: 6 / 1 / 1)')):
    log(''); log('=== ' + title); log('    deviation from SIMS +- honest error, both in % of the depth; (logged kind) = jackknife error of the same run')
    for kev in (15, 35):
        for rot in (0, 30):
            for tilt in (0, 4, 9):
                f = os.path.join(V, 'phase' + phase[:3], 'runs', pat % (kev, tilt, rot))
                if not os.path.exists(f) or (tilt == 0 and rot == 30):
                    continue
                x = np.load(f)['x']; binw = 25.0 if kev == 15 else 50.0
                v, j, h = honest(lambda s, fr: crossings(s, n * fr, 1e13, binw, LV), x)
                m = np.array([K[(kev, rot, tilt)][L][0] for L in LV]); tol = np.array([max(0.10 * K[(kev, rot, tilt)][L][0], K[(kev, rot, tilt)][L][1]) for L in LV])
                report(phase, '%d keV, rotation %d / tilt %d' % (kev, rot, tilt), ['1e17', '10^16.5', '1e16'], v, j, h, m, tol)

# ---- Phase 5ar: BF2, model A + preset and boron alone + preset, depth curves, nominal oxide
log(''); log('=== Phase 5ar: BF2 (Bohmayr 40 keV 5e13; Tian 65 keV 5e14, 2e15), 102,400 ions (verdict then: model A fits 2 of 4, needed on 2, harm on 1)')
AR = {'Bohmayr BF2 40 keV 5e13': (('bohmayr1995', 'BF2_40_sims'), 5e13, 100, 3000, (3e18, 1e18, 3e17, 1e17, 3e16)),
      'Tian BF2 65 keV 5e14': (('tian1998', 'fig7a_sims_5e14'), 5e14, 0, 4000, (3e19, 2e19)),
      'Tian BF2 65 keV 2e15': (('tian1998', 'fig7a_sims_2e15'), 2e15, 0, 4000, (1e20, 5e19))}
for name, ((ds, fn), dose, ox, depth, lv) in AR.items():
    d = np.loadtxt(os.path.join(root, 'data', ds, fn + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    m = np.array([M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))[0] for L in lv])
    for dmg in ('model_A', 'boron_alone'):
        x = np.load(os.path.join(V, 'phase5ar', 'runs', '%s__%s__boron_imsil__ox%g.npz' % (name.replace(' ', '_'), dmg, ox)))['x']
        v, j, h = honest(lambda s, fr: crossings(s, 102400 * fr, dose, 25.0, [np.log10(L) for L in lv], depth + 500.0), x)
        report('5ar', '%s, %s' % (name[:-5] + name[-4:], dmg), ['%.0e' % L for L in lv], v, j, h, m, 0.10 * m)

# ---- Phase 5k: Cai boron curves, preset set (K1_imsil), 51,200 ions, levels half decades below the own maximum
log(''); log('=== Phase 5k: Cai, boron 15 / 35 / 80 keV on axis (fig1) and at 7 / 30 (fig3), preset set K1_imsil, 51,200 ions (verdict then: all six curves fit)')
DEPTH = {15: 12000, 35: 20000, 80: 34000}; old = json.load(open(os.path.join(V, 'phase5k', 'compare_hobler.json')))
for fig in ('fig1', 'fig3'):
    for kev in (15, 35, 80):
        d = np.loadtxt(os.path.join(root, 'data', 'cai1999', '%s_sims_%dkeV.csv' % (fig, kev)), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
        dl = {}
        for k in range(1, 9):
            L = d[:, 1].max() - 0.5 * k
            if L < 16.0:
                break
            r = M.deepest_crossing(d[:, 0], d[:, 1], L)
            if r is not None:
                dl[k] = r[0] * 1e4
        nused = len(old['%s|%d|K1_imsil' % (fig, kev)]['rel']); ks = sorted(dl)[:nused]          # the levels used then (the first ones)
        x = np.load(os.path.join(V, 'phase5k', 'runs', '%s_%d_K1_imsil.npz' % (fig, kev)))['x']
        def fn(s, fr, ks=ks, kev=kev):
            q = M.sim_levels(s, DEPTH[kev], ks); return np.array([q[k] for k in ks])
        v, j, h = honest(fn, x); m = np.array([dl[k] for k in ks])
        chk = np.max(np.abs(v / m - 1 - np.array(old['%s|%d|K1_imsil' % (fig, kev)]['rel'])))
        report('5k', '%s %d keV%s' % (fig, kev, '' if chk < 1e-6 else ' (levels differ from the log by %.3f)' % chk), ['-%.1f' % (0.5 * k) for k in ks], v, j, h, m, 0.10 * m)

log(''); log('SUMMARY: phase | levels | exposed (within two honest errors of the tolerance line) | honest error not available | honest error more than twice the logged kind | curves with an exposed or unassessable level')
for p, t in TOT.items():
    log('   %-6s %3d | %3d | %3d | %3d | %d of %d' % (p, t['levels'], t['exposed'], t['na'], t['under'], t['curves_exposed'], t['curves']))
json.dump(TOT, open(os.path.join(here, 'screen.json'), 'w', newline='\n'), indent=1, default=float)

"""Phase 5bg: the damage profile of the statistical dose model against RBS amorphisation profiles of Tian et al. 1998, as fixed
in validation/phase5bg/METRIC.md.  Writes data/tian1998/rbs_edges_by_eye.csv (the readings) and compare_rbs.log.
usage: python validation/phase5bg/compare_rbs.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
N = 8.0 / C.A_SI ** 3 * 1e24; IONS = 102400; NORMS = (0.20, 0.10, 0.05)
PRESET = {'As': 'arsenic_weak', 'P': 'phosphorus_imsil', 'B': 'boron_imsil'}
# name: ion, keV, dose, tilt, twist, depth A, measured maximum (%; None = plateau), edge at 75 % (A), uncertainty (A)
def edge_from_points(fn):
    d = np.loadtxt(os.path.join(root, 'data', 'tian1998', fn), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0])]
    i = np.flatnonzero(d[:, 1] >= 75.0)[-1]; return float(d[i, 0] + (d[i, 1] - 75.0) / (d[i, 1] - d[i + 1, 1]) * (d[i + 1, 0] - d[i, 0])), float(max(d[i, 2], 0.5 * (d[i + 1, 0] - d[i, 0])))
e1, u1 = edge_from_points('fig2b_rbs_1e14.csv'); e5, u5 = edge_from_points('fig2b_rbs_5e14.csv')
CASES = {'As 50 keV 1e14, 7/30': ('As', 50, 1e14, 7, 30, 2000, None, e1, u1), 'As 50 keV 5e14, 7/30': ('As', 50, 5e14, 7, 30, 2000, None, e5, u5),
         'P 80 keV 5e14, 7/30': ('P', 80, 5e14, 7, 30, 6000, None, 1440.0, 60.0), 'P 80 keV 5e14, 1/0': ('P', 80, 5e14, 1, 0, 6000, None, 1590.0, 60.0),
         'B 15 keV 8e15, 1/0': ('B', 15, 8e15, 1, 0, 5000, 85.0, 480.0, 60.0), 'B 35 keV 8e15, 1/0': ('B', 35, 8e15, 1, 0, 8000, 90.0, 1380.0, 80.0),
         'B 80 keV 8e15, 1/0': ('B', 80, 8e15, 1, 0, 14000, 90.0, 2600.0, 100.0)}
with open(os.path.join(root, 'data', 'tian1998', 'rbs_edges_by_eye.csv'), 'w', newline='\n') as f:
    f.write('# Tian et al. 1998, RBS amorphisation percentage: depth (A) where the falling edge passes 75 % and, for boron, the height of the maximum. Figs. 4(b), 9(b): read by eye on gridded crops (uncertainty as given); Fig. 2(b): interpolated from fig2b_rbs_*.csv. validation/phase5bg/compare_rbs.py\n')
    f.write('curve,maximum_percent,edge75_A,uncertainty_A\n')
    for k, v in CASES.items():
        f.write('%s,%s,%.0f,%.0f\n' % (k.replace(',', ''), '' if v[6] is None else '%.0f' % v[6], v[7], v[8]))
logf = open(os.path.join(here, 'compare_rbs.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(name, setting, seed):
    ion, kev, dose, tilt, twist, depth = CASES[name][:6]
    f = os.path.join(RUNS, '%s__%s__s%d.npz' % (name.replace(' ', '_').replace('/', '-').replace(',', ''), setting, seed))
    if not os.path.exists(f):
        t = time.time(); kw = dict(preset=PRESET[ion]) if setting == 'preset' else {}
        r = C.implant_si(ion, kev, dose, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=depth, seed=(seed, 0), **kw)
        np.savez_compressed(f, grid=r.depth_grid, frenkel=r.frenkel); print('   run %s: %.0f s' % (os.path.basename(f), time.time() - t), flush=True)
    z = np.load(f); return z['grid'], z['frenkel']


def measures(x, y):
    """maximum (%), depth (A) where the percentage profile y (capped at 100) last falls through 75 %"""
    y = np.minimum(y, 100.0); i = np.flatnonzero(y >= 75.0)
    if len(i) == 0 or i[-1] == len(y) - 1:
        return float(y.max()), np.nan
    k = i[-1]; return float(y.max()), float(x[k] + (y[k] - 75.0) / (y[k] - y[k + 1]) * (x[k + 1] - x[k]))


res = {}; fitted = {(s, a): 0 for s in ('preset', 'default') for a in NORMS}
log('Phase 5bg: amorphisation percentage = 100 x Frenkel pairs / (A N), capped at 100; edge = depth where it last falls through 75 %')
log('   per normalisation A = 0.20 (the code\'s criterion; VERDICT), 0.10, 0.05: maximum %, edge in A (deviation from RBS), +- half the difference of two seeds')
for name, (ion, kev, dose, tilt, twist, depth, mmax, medge, unc) in CASES.items():
    log(''); log('=== %s | RBS: maximum %s, edge at 75 %%: %.0f +- %.0f A' % (name, 'plateau' if mmax is None else 'about %.0f %%' % mmax, medge, unc))
    for setting in ('preset', 'default'):
        cells = []
        for a in NORMS:
            m = [measures(g, 100.0 * fr / (a * N)) for g, fr in (run(name, setting, 0), run(name, setting, 1))]
            mx = 0.5 * (m[0][0] + m[1][0]); ed = 0.5 * (m[0][1] + m[1][1]); de = 0.5 * abs(m[0][1] - m[1][1])
            if np.isfinite(ed):
                ok = abs(ed - medge) <= max(0.10 * medge, unc); fitted[(setting, a)] += ok
                cells.append('A=%.2f: max %3.0f %%, edge %5.0f +- %.0f A (%+5.1f %%)%s' % (a, mx, ed, de, 100 * (ed / medge - 1), ' FITTED' if ok else ''))
            else:
                cells.append('A=%.2f: max %3.0f %%, NO LAYER (never 75 %%)' % (a, mx))
            res['%s|%s|%.2f' % (name, setting, a)] = dict(maximum=mx, edge=ed, edge_err=de)
        log('   %-7s %s' % (setting, ' | '.join(cells)))
log(''); log('edges fitted of 7:  ' + ' ; '.join('%s A=%.2f: %d' % (s, a, fitted[(s, a)]) for s in ('preset', 'default') for a in NORMS))
log('THE VERDICT (presets, A = 0.20): %d of 7 edges fitted' % fitted[('preset', 0.20)])
log(''); log('Kinetic model (implant_kadm, 8 windows, tilt 1, bare), boron 8e15: fraction of amorphous cells: maximum %, edge at 75 % (A)')
for name in ('B 15 keV 8e15, 1/0', 'B 35 keV 8e15, 1/0', 'B 80 keV 8e15, 1/0'):
    ion, kev, dose, tilt, twist, depth, mmax, medge, unc = CASES[name]; f = os.path.join(RUNS, 'kadm_B%d.npz' % kev); dk = {15: 3000.0, 35: 5000.0, 80: 9000.0}[kev]
    if not os.path.exists(f):
        t = time.time(); r = C.implant_kadm('B', kev, dose, tilt=1.0, twist=0.0, n_windows=8, depth=dk)
        np.savez_compressed(f, frac=np.asarray(r.amorphous_fraction(), dtype=float), binw=dk / 100.0); print('   run kadm B %d keV: %.0f s' % (kev, time.time() - t), flush=True)
    z = np.load(f); fr = 100.0 * z['frac']; x = float(z['binw']) * (np.arange(len(fr)) + 0.5); mx, ed = measures(x, fr)
    res['kadm|%s' % name] = dict(maximum=mx, edge=ed)
    log('   %s: maximum %.0f %% (RBS about %.0f), edge %s (RBS %.0f +- %.0f)' % (name, mx, mmax, 'none' if not np.isfinite(ed) else '%.0f A (%+.0f %%)' % (ed, 100 * (ed / medge - 1)), medge, unc))
json.dump(res, open(os.path.join(here, 'compare_rbs.json'), 'w', newline='\n'), indent=1, default=float)

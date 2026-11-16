"""Phase 5au: amorphous-layer thickness by the energy (CED) criterion and by the default defect criterion on the same
runs, against Tian's arsenic points and Posselt's phosphorus value, as fixed in validation/phase5au/METRIC.md.
usage: python validation/phase5au/thickness_ced.py
"""
import csv, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian1998', 'fig3_thickness_points.csv')) if not l.startswith('#'))]
N_SI = C.N_SI_CM3; SEEDS = 3; IONS = 25600
logf = open(os.path.join(here, 'thickness_ced.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def edge(z, q):
    """deeper edge (A) of the region with q >= 1 that contains the maximum of q; nan if the maximum is below 1 or the
    region reaches the last bin"""
    i = int(np.argmax(q))
    if q[i] < 1.0:
        return np.nan
    j = i
    while j < len(q) and q[j] >= 1.0:
        j += 1
    return np.nan if j == len(q) else z[j - 1] + (q[j - 1] - 1.0) / (q[j - 1] - q[j]) * (z[j] - z[j - 1])


def both(r, temps=(300.0,)):
    out = {'defects': edge(r.depth_grid, r.frenkel / (0.2 * N_SI)) / 10.0}
    for T in temps:
        dep, ec = r.ced(T); out['energy %g K' % T] = edge(r.depth_grid, dep / ec) / 10.0
    dep, ec = r.ced(300.0); out['peak'] = float(dep.max()); out['ecmin'] = float(ec[np.isfinite(ec)].min()) if np.isfinite(ec).any() else np.inf
    return out


def mean(vs):
    return (float(np.mean(vs)), float(np.std(vs, ddof=1))) if np.all(np.isfinite(vs)) else (np.nan, np.nan)


res = {}
log('=== Arsenic, 7/30, default stopping and dose model, %d seeds of %d ions, 300 K; thickness in nm; F = fitted (10 %% or the reading uncertainty)' % (SEEDS, IONS))
log('%-5s %-5s %-4s %8s | %-24s | %-24s | energy at 280 K, 320 K | deposited at the maximum, lowest e_c (eV/atom)' % ('keV', 'dose', 'tech', 'measured', 'default (C >= 0.2 N_Si)', 'energy criterion, 300 K'))
tmax = {}
for p in PTS:
    tmax[p['energy_keV']] = max(tmax.get(p['energy_keV'], 0.0), float(p['thickness_nm']))
runs = {}; count = {(c, t): [0, 0] for c in ('defects', 'energy 300 K') for t in ('RBS', 'DR')}; worst = {'defects': 0.0, 'energy 300 K': 0.0}
for p in PTS:
    key = (p['energy_keV'], p['dose_cm2'])
    if key not in runs:
        acc = {}
        for sd in range(SEEDS):
            r = C.implant_si('As', float(key[0]), float(key[1]), tilt=7, twist=30, n_ions=IONS, depth=50.0 * tmax[key[0]], seed=(sd, sd))
            for k, v in both(r, (300.0, 280.0, 320.0)).items():
                acc.setdefault(k, []).append(v)
        runs[key] = {k: mean(v) for k, v in acc.items()}
    m = float(p['thickness_nm']); tol = max(0.10 * m, float(p['reading_err_nm'])); cells = []
    for c in ('defects', 'energy 300 K'):
        t, e = runs[key][c]; ok = bool(np.isfinite(t) and abs(t - m) <= tol); count[(c, p['technique'])][0] += ok; count[(c, p['technique'])][1] += 1
        worst[c] = max(worst[c], abs(t / m - 1) if np.isfinite(t) else np.inf)
        cells.append('%-24s' % ('no layer' if not np.isfinite(t) else '%5.1f +- %.1f (%+4.0f %%)%s' % (t, e, 100 * (t / m - 1), ' F' if ok else '')))
    a, b = runs[key]['energy 280 K'][0], runs[key]['energy 320 K'][0]
    res['As|%s|%s|%s' % (key[0], key[1], p['technique'])] = dict(measured=m, **{k: v for k, v in runs[key].items()})
    log('%-5s %-5s %-4s %5.0f nm | %s | %s | %s, %s | %.0f, %.0f' % (key[0], key[1], p['technique'], m, cells[0], cells[1],
        'none' if not np.isfinite(a) else '%.1f' % a, 'none' if not np.isfinite(b) else '%.1f' % b, runs[key]['peak'][0], runs[key]['ecmin'][0]))
log('')
tot = {}
for c in ('defects', 'energy 300 K'):
    tot[c] = count[(c, 'RBS')][0] + count[(c, 'DR')][0]
    log('%-13s fitted %d of %d RBS points, %d of %d reflectometry points; largest deviation %s' % (c + ':', *count[(c, 'RBS')], *count[(c, 'DR')], 'no layer' if not np.isfinite(worst[c]) else '%.0f %%' % (100 * worst[c])))
log('ARSENIC VERDICT: the energy criterion does %s (%d against %d of 13 points)' % ('better' if tot['energy 300 K'] > tot['defects'] else 'worse' if tot['energy 300 K'] < tot['defects'] else 'the same', tot['energy 300 K'], tot['defects']))

log(''); log('=== Phosphorus 140 keV, oxide 15 A (Posselt et al. 2003: about 280 nm by RBS/C); thickness in nm')
for label, tilt, twist, dose in (('[001], 4.8e15', 0.0, 0.0, 4.8e15), ('7 / 22.5, 6.71e15', 7.0, 22.5, 6.71e15)):
    for sname, kw in (('default', {}), ('phosphorus_imsil', dict(preset='phosphorus_imsil'))):
        acc = {}
        for sd in range(SEEDS):
            r = C.implant_si('P', 140, dose, tilt=tilt, twist=twist, n_ions=IONS, depth=6000, oxide=15.0, seed=(sd, sd), **kw)
            for k, v in both(r).items():
                acc.setdefault(k, []).append(v)
        a = mean(acc['defects']); b = mean(acc['energy 300 K']); res['P|%s|%s' % (label, sname)] = dict(defects=a, energy=b)
        log('   %-18s %-17s default criterion %s | energy criterion %s | deposited at the maximum %.0f, lowest e_c %.0f eV/atom'
            % (label, sname, 'no layer' if not np.isfinite(a[0]) else '%5.1f +- %.1f (%+.0f %%)%s' % (a[0], a[1], 100 * (a[0] / 280 - 1), ' FITS' if abs(a[0] / 280 - 1) <= 0.1 else ''),
               'no layer' if not np.isfinite(b[0]) else '%5.1f +- %.1f (%+.0f %%)%s' % (b[0], b[1], 100 * (b[0] / 280 - 1), ' FITS' if abs(b[0] / 280 - 1) <= 0.1 else ''), np.mean(acc['peak']), np.mean(acc['ecmin'])))
json.dump(res, open(os.path.join(here, 'thickness_ced.json'), 'w', newline='\n'), indent=1, default=float)

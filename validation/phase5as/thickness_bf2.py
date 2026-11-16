"""Phase 5as: BF2 amorphous-layer thickness of the dose model (model A of Phase 5ar) against the measured points of Tian
et al. 1998, Fig. 8 (data/tian1998/fig8_bf2_thickness_points.csv), as fixed in validation/phase5as/METRIC.md.
usage: python validation/phase5as/thickness_bf2.py [check]     ('check': re-find the symbols on the page image)
"""
import csv, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian1998', 'fig8_bf2_thickness_points.csv')) if not l.startswith('#'))]
check = len(sys.argv) > 1 and sys.argv[1] == 'check'
logf = open(os.path.join(here, 'check_points.log' if check else 'thickness_bf2.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

if check:
    from PIL import Image
    A = np.asarray(Image.open(os.path.join(root, 'validation', 'phase5a', 'pages', 'page10.png')).convert('L')) < 128
    fy = lambda y: (1433 - y) / 3.207; fx = lambda x: 10 ** (14 + (x - 1537) / 315.6)
    log('symbol centres: listed px -> centroid of the dark pixels within +-12 px (lines and overlapping symbols pull it)')
    for p in PTS:
        x, y = int(p['px_x']), int(p['px_y']); w = A[y - 12:y + 13, x - 12:x + 13]; yy, xx = np.nonzero(w); cx, cy = x - 12 + xx.mean(), y - 12 + yy.mean()
        log('%2s keV %5s %-3s listed (%d, %d) = %.1e, %.1f nm (file: %s nm) | centroid (%.1f, %.1f), %d dark px, offset %.1f px = %.1f nm'
            % (p['energy_keV'], p['dose_cm2'], p['technique'], x, y, fx(x), fy(y), p['thickness_nm'], cx, cy, len(xx), np.hypot(cx - x, cy - y), abs(fy(cy) - fy(y))))
    sys.exit()

from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24; FR = (0.2, 0.3, 0.4); SEEDS = 3; IONS = 25600
DEPTH = {'65': 6000.0, '35': 3500.0, '15': 2250.0}             # A: 5 x the largest measured thickness of that energy


def edge(z, c, thr):
    """deeper edge of the first region (from the surface) where c >= thr; nan if none or if it reaches the end"""
    i = 0
    while i < len(c) and c[i] < thr:
        i += 1
    if i == len(c):
        return np.nan
    j = i
    while j < len(c) and c[j] >= thr:
        j += 1
    return np.nan if j == len(c) else z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])


def thick(kev, dose, tilt, twist, model):
    th = {f: [] for f in FR}
    for sd in range(SEEDS):
        if model == 'A':
            r = C.implant_si('BF2', float(kev), float(dose), tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH[kev], seed=(sd, sd), preset='boron_imsil', bf2_damage='bohmayr')
        else:
            from openimplant import tcad
            r = C.implant_si('B', tcad.molecule_energies('BF2', float(kev))['B'][1], float(dose), tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH[kev], seed=(sd, sd), preset='boron_imsil')
        for f in FR:
            th[f].append(edge(r.depth_grid, r.frenkel, f * N_SI) / 10.0)
    return {f: (float(np.mean(v)), float(np.std(v, ddof=1))) if np.all(np.isfinite(v)) else (np.nan, np.nan) for f, v in th.items()}


runs = {}; res = []; count = {(f, t): [0, 0] for f in FR for t in ('RBS', 'DR')}
log('BF2, model A (bf2_damage bohmayr), preset boron_imsil, 7/30, no oxide; thickness (nm) at C >= f N_Si, %d seeds of %d ions; FITTED = within 10 %% or the reading uncertainty' % (SEEDS, IONS))
log('%-6s %-6s %-4s %9s | ' % ('E keV', 'dose', 'tech', 'measured') + ' | '.join('%22s' % ('f = %.1f' % f) for f in FR) + ' | boron alone, f = 0.2')
for p in PTS:
    key = (p['energy_keV'], p['dose_cm2'])
    if key not in runs:
        runs[key] = (thick(key[0], key[1], 7.0, 30.0, 'A'), thick(key[0], key[1], 7.0, 30.0, 'boron'))
    a, b = runs[key]; m = float(p['thickness_nm']); tol = max(0.10 * m, float(p['reading_err_nm'])); cells = []
    for f in FR:
        v, e = a[f]; ok = bool(np.isfinite(v) and abs(v - m) <= tol); count[(f, p['technique'])][0] += ok; count[(f, p['technique'])][1] += 1
        cells.append('%22s' % ('no layer' if not np.isfinite(v) else '%5.1f +- %.1f (%+4.0f %%)%s' % (v, e, 100 * (v / m - 1), ' *' if ok else '  ')))
    res.append(dict(p, model_A={str(f): a[f] for f in FR}, boron_alone=b[0.2]))
    log('%-6s %-6s %-4s %6.0f nm | ' % (p['energy_keV'], p['dose_cm2'], p['technique'], m) + ' | '.join(cells) + ' | ' + ('no layer' if not np.isfinite(b[0.2][0]) else '%.1f nm' % b[0.2][0]))
log('')
for f in FR:
    log('f = %.1f: fitted %d of %d RBS points, %d of %d reflectometry points' % (f, count[(f, 'RBS')][0], count[(f, 'RBS')][1], count[(f, 'DR')][0], count[(f, 'DR')][1]))
log(''); log('SENSITIVITY: 5e14 at tilt / rotation 1 / 0 (panel (a) gives both geometries for 5e14), f = 0.2')
for kev in ('65', '35', '15'):
    a = thick(kev, '5e14', 1.0, 0.0, 'A'); log('   %s keV 5e14 at 1/0: %.1f +- %.1f nm (7/30: %.1f)' % (kev, a[0.2][0], a[0.2][1], runs[(kev, '5e14')][0][0.2][0]))
json.dump(res, open(os.path.join(here, 'thickness_bf2.json'), 'w', newline='\n'), indent=1, default=float)

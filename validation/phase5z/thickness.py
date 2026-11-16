"""Phase 5z: arsenic amorphous-layer thickness of the dose model against the measured points of Tian et al. 1998,
Fig. 3 (data/tian1998/fig3_thickness_points.csv), as fixed in validation/phase5z/METRIC.md.
usage: python validation/phase5z/thickness.py [check]     ('check': only re-find the symbols on the page image)
"""
import csv, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian1998', 'fig3_thickness_points.csv')) if not l.startswith('#'))]
check = len(sys.argv) > 1 and sys.argv[1] == 'check'
logf = open(os.path.join(here, 'check_points.log' if check else 'thickness.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

if check:
    from PIL import Image
    A = np.asarray(Image.open(os.path.join(root, 'validation', 'phase5a', 'pages', 'page08.png')).convert('L')) < 128
    AX = {'a': (250, 230, lambda x: (x - 175) / (852 - 175) * 200.0, lambda y: (518 - y) / (518 - 37) * 300.0),
          'b': (250, 950, lambda x: 10 ** (14 + (x - 177) / 336.0), lambda y: (521 - y) / (521 - 45) * 250.0)}
    log('symbol centres: listed px -> centroid of the dark pixels within +-9 px (lines and overlapping symbols pull it); values from the listed px')
    for p in PTS:
        ox, oy, fx, fy = AX[p['panel']]; x, y = int(p['px_x']), int(p['px_y'])
        w = A[oy + y - 9:oy + y + 10, ox + x - 9:ox + x + 10]; yy, xx = np.nonzero(w)
        cx, cy = x - 9 + xx.mean(), y - 9 + yy.mean()
        log('panel %s %3s keV %5s %-3s listed (%d, %d) = %s, %.0f nm (file: %s nm) | centroid (%.1f, %.1f), %d dark px, offset %.1f px = %.1f nm'
            % (p['panel'], p['energy_keV'], p['dose_cm2'], p['technique'], x, y, ('%.0f keV' % fx(x)) if p['panel'] == 'a' else ('%.1e' % fx(x)), fy(y), p['thickness_nm'],
               cx, cy, len(xx), np.hypot(cx - x, cy - y), abs(fy(cy) - fy(y))))
    sys.exit()

from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24; FR = (0.2, 0.3, 0.4); SEEDS = 3


def edge(z, c, thr):
    i = 0
    while i < len(c) and c[i] < thr:
        i += 1
    if i == len(c):
        return np.nan
    j = i
    while j < len(c) and c[j] >= thr:
        j += 1
    return np.nan if j == len(c) else z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])


tmax = {}
for p in PTS:
    tmax[p['energy_keV']] = max(tmax.get(p['energy_keV'], 0.0), float(p['thickness_nm']))
runs = {}
log('As, 7/30, srim, default dose model; thickness (nm) at C >= f N_Si, 3 seeds; FITTED = within 10 %% or the reading uncertainty')
log('%-6s %-6s %-4s %9s | ' % ('E keV', 'dose', 'tech', 'measured') + ' | '.join('%20s' % ('f = %.1f' % f) for f in FR))
count = {(f, t): [0, 0] for f in FR for t in ('RBS', 'DR')}
res = []
for p in PTS:
    key = (p['energy_keV'], p['dose_cm2'])
    if key not in runs:
        depth = 50.0 * tmax[p['energy_keV']]                      # A: 5 x the largest measured thickness (nm -> A x 10)
        th = {f: [] for f in FR}
        for sd in range(SEEDS):
            r = C.implant_si('As', float(p['energy_keV']), float(p['dose_cm2']), tilt=7, twist=30, n_ions=25600, depth=depth, seed=(sd, sd))
            for f in FR:
                th[f].append(edge(r.depth_grid, r.frenkel, f * N_SI) / 10.0)
        runs[key] = {f: (float(np.mean(v)), float(np.std(v, ddof=1))) if np.all(np.isfinite(v)) else (np.nan, np.nan) for f, v in th.items()}
    m = float(p['thickness_nm']); tol = max(0.10 * m, float(p['reading_err_nm'])); cells = []
    for f in FR:
        t, e = runs[key][f]; ok = np.isfinite(t) and abs(t - m) <= tol
        count[(f, p['technique'])][0] += int(ok); count[(f, p['technique'])][1] += 1
        cells.append('%20s' % (('%5.1f +- %-3.1f (%+4.0f %%)%s' % (t, e, 100 * (t / m - 1), ' F' if ok else '  ')) if np.isfinite(t) else 'no layer'))
        res.append(dict(energy=p['energy_keV'], dose=p['dose_cm2'], technique=p['technique'], measured=m, f=f, model=t, err=e, fitted=bool(ok)))
    log('%-6s %-6s %-4s %6.0f +-%-2s | ' % (p['energy_keV'], p['dose_cm2'], p['technique'], m, p['reading_err_nm']) + ' | '.join(cells))
log('')
for f in FR:
    log('f = %.1f: RBS points fitted %d of %d; reflectometry points fitted %d of %d' % (f, *count[(f, 'RBS')], *count[(f, 'DR')]))
json.dump(res, open(os.path.join(here, 'thickness.json'), 'w', newline='\n'), indent=1, default=float)

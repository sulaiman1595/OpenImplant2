"""Phase 5bn: BF2 amorphous-layer thickness at 5, 10, 20 keV (and the two known points) against Tian 2004, Table 2, as
fixed in validation/phase5bn/METRIC.md.        usage: python validation/phase5bn/thickness_low.py
"""
import csv, json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian2004', 'table2_bf2_thickness.csv')) if not l.startswith('#'))]
N_SI = C.N_SI_CM3; SEEDS = 3; IONS = 25600; FR = (0.2, 0.1)
logf = open(os.path.join(here, 'thickness_low.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def edge(z, c, thr):
    """deeper edge of the first region (from the surface) where c >= thr; nan if none or if it reaches the end (as Phase 5as)"""
    i = 0
    while i < len(c) and c[i] < thr: i += 1
    if i == len(c): return np.nan
    j = i
    while j < len(c) and c[j] >= thr: j += 1
    return np.nan if j == len(c) else z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])


def thick(p, oxide=0.0):
    th = {f: [] for f in FR}
    for sd in range(SEEDS):
        r = C.implant_si('BF2', float(p['energy_keV']), float(p['dose_cm2']), tilt=float(p['tilt']), twist=float(p['rotation']), n_ions=IONS,
                         depth=50.0 * float(p['thickness_nm']), seed=(sd, sd), preset='boron_imsil', bf2_damage='bohmayr', oxide=oxide)
        for f in FR:
            th[f].append((edge(r.depth_grid, r.frenkel, f * N_SI) - oxide) / 10.0)
    return {f: (float(np.mean(v)), float(np.std(v, ddof=1))) if np.all(np.isfinite(v)) else (np.nan, np.nan) for f, v in th.items()}


res = []; cnt = {f: 0 for f in FR}
log('BF2, model A (bf2_damage bohmayr), preset boron_imsil, no oxide; thickness (nm) where the defect density >= f N_Si; %d seeds of %d ions; * = within 10 %% or 1 nm' % (SEEDS, IONS))
for p in PTS:
    m = float(p['thickness_nm']); tol = max(0.10 * m, 1.0); a = thick(p); cells = []
    for f in FR:
        v, e = a[f]; ok = bool(np.isfinite(v) and abs(v - m) <= tol); cnt[f] += ok and p['is_new'] == '1'
        cells.append('f = %.1f: %s' % (f, 'no layer' if not np.isfinite(v) else '%5.1f +- %.1f nm (%+4.0f %%)%s' % (v, e, 100 * (v / m - 1), ' *' if ok else '  ')))
    res.append(dict(p, ours={str(f): a[f] for f in FR}))
    log('%2s keV %s (%s, %s) %s%s: measured %5.1f nm | %s | Tian 2004 model %s nm' % (p['energy_keV'], p['dose_cm2'], p['tilt'], p['rotation'], p['technique'], ' NEW' if p['is_new'] == '1' else '    ', m, ' | '.join(cells), p['model_tian2004_nm']))
log(''); log('the three new points: fitted %d of 3 with f = 0.2 (the code\'s criterion), %d of 3 with f = 0.1' % (cnt[0.2], cnt[0.1]))
log(''); log('SENSITIVITY, no verdict: 10 A oxide, the three new points')
for p in PTS:
    if p['is_new'] == '1':
        a = thick(p, 10.0); log('   %2s keV: %s' % (p['energy_keV'], ' | '.join('f = %.1f: %s' % (f, 'no layer' if not np.isfinite(a[f][0]) else '%.1f +- %.1f nm' % a[f]) for f in FR)))
json.dump(res, open(os.path.join(here, 'thickness_low.json'), 'w', newline='\n'), indent=1, default=float)

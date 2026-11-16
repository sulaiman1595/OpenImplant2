"""Phase 5as, ADDITION after the result was seen: how MUCH damage model A makes (maximum of C / N_Si per condition) and
the layer thickness with the criterion 0.1 N_Si (the amorphisation level of Tian's own Table I), to tell "too little
damage" from "damage in the wrong place".  Same runs as thickness_bf2.py (3 seeds of 25,600 ions, 7/30, no oxide).
usage: python validation/phase5as/addition.py
"""
import csv, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
PTS = [r for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'tian1998', 'fig8_bf2_thickness_points.csv')) if not l.startswith('#'))]
N_SI = 8.0 / C.A_SI ** 3 * 1e24; DEPTH = {'65': 6000.0, '35': 3500.0, '15': 2250.0}; FR = (0.1, 0.15, 0.2)
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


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


log('BF2, model A, boron_imsil, 7/30: maximum of C / N_Si and thickness (nm) at C >= f N_Si; measured RBS / reflectometry')
done = {}
for p in PTS:
    key = (p['energy_keV'], p['dose_cm2']); done.setdefault(key, {})[p['technique']] = p['thickness_nm']
fit = {f: [0, 0] for f in FR}
for (kev, dose), meas in done.items():
    pk = []; th = {f: [] for f in FR}
    for sd in range(3):
        r = C.implant_si('BF2', float(kev), float(dose), tilt=7.0, twist=30.0, n_ions=25600, depth=DEPTH[kev], seed=(sd, sd), preset='boron_imsil', bf2_damage='bohmayr')
        pk.append(r.frenkel.max() / N_SI)
        for f in FR:
            th[f].append(edge(r.depth_grid, r.frenkel, f * N_SI) / 10.0)
    cells = []
    for f in FR:
        v = float(np.mean(th[f]))
        for tech, m in meas.items():
            m = float(m); ok = np.isfinite(v) and abs(v - m) <= max(0.10 * m, 2.0); fit[f][0] += bool(ok); fit[f][1] += 1
        cells.append('f = %.2f: %s' % (f, 'no layer' if not np.isfinite(v) else '%.1f nm' % v))
    log('%2s keV %5s | measured %s / %s nm | maximum C / N_Si %.2f | %s' % (kev, dose, meas.get('RBS', '-'), meas.get('DR', '-'), np.mean(pk), ' | '.join(cells)))
log(''); log('points within 10 %% (or 2 nm): ' + '; '.join('f = %.2f: %d of %d' % (f, a, b) for f, (a, b) in fit.items()))

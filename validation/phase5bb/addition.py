"""Phase 5bb, ADDITION after the result was seen (no new runs; from the cached grid): the trend T (METRIC.md) split by
rotation, its range over the reading uncertainty of the tilts, and T at 0.9 and 1.1 times the depth (the paper's depth
scale is good to 10 %).  Setting V (model A).              usage: python validation/phase5bb/addition.py
"""
import os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
IONS = 409600; DOSE = 1e13; HALF = 50.0; TILTS = np.arange(0.0, 10.01, 0.5)
DATA = {}
for l in open(os.path.join(root, 'data', 'gupta1992', 'fig4_contours.csv')):
    q = l.strip().split(',')
    if not l.startswith('#') and q[0] != 'bf2_kev':
        DATA.setdefault((int(q[0]), int(q[1])), []).append((int(q[2]), int(q[3]), float(q[4]), float(q[5])))
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
def grid(kev, rot, d):
    out = []
    for t in TILTS:
        x = np.load(os.path.join(here, 'runs', 'BF2_%d_t%.1f_r%d_V.npz' % (kev, t, 0 if t == 0 else rot)))['x']
        out.append(np.log10(max(np.count_nonzero(np.abs(x - d) <= HALF) * DOSE / (IONS * 2 * HALF * 1e-8), 1.0)))
    return np.array(out)
log('Phase 5bb ADDITION (after the result): T = mean log10 R at tilt <= 2.5 deg minus log10 R at the lowest judged contour, model A')
for (kev, depth), pts in DATA.items():
    val0 = [q[1] for q in pts if q[2] == 0.0][0]; low_c = 20 if kev == 35 else 25
    for f in (1.0, 0.9, 1.1):
        d = f * depth; cells = []
        for rot in (0, 45):
            g = grid(kev, rot, d); R = lambda tilt, val: float(np.interp(tilt, TILTS, g)) - np.log10(val * 1e15)
            t100, u100 = [(q[2], q[3]) for q in pts if q[0] == rot and q[1] == 100][0]; tl, ul = [(q[2], q[3]) for q in pts if q[0] == rot and q[1] == low_c][0]
            T = 0.5 * (R(0.0, val0) + R(t100, 100)) - R(tl, low_c)
            lo = 0.5 * (R(0.0, val0) + R(t100 + u100, 100)) - R(tl - ul, low_c); hi = 0.5 * (R(0.0, val0) + R(t100 - u100, 100)) - R(tl + ul, low_c)
            cells.append('rotation %2d: T = %+.2f (%+.2f ... %+.2f over the reading uncertainty; factor %.2f)' % (rot, T, min(lo, hi), max(lo, hi), 10 ** T))
        log('   BF2 %d keV at %.0f A (%.1f x depth): %s' % (kev, d, f, ' | '.join(cells)))

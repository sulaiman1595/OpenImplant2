"""Phase 5ad, additions beyond METRIC.md (made after the result was seen), preset K1 only:
 1. R with both windows scaled by 0.97 (the simulated <111> edge at 150 keV is 2-4 % short of the SIMS edge,
    Phase 5ac), from the cached runs: is the miss at 1.2 deg a depth-scale effect?
 2. a generic azimuth of the tilt: rows A and B tilt within a {110} and a {112} plane, the two strongest planes
    through <111>; row C tilts at 15 deg from the {110} plane (midway to the next {112} plane);
 3. oxide 10 A instead of 20 A (row A, 0 and 1.2 deg).
usage: python validation/phase5ad/additions.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); T0 = float(np.degrees(np.arccos(1.0 / np.sqrt(3.0)))); P0 = 90.0; IONS = 102400; NG = 20
SIMS = {float(l.split(',')[0]): float(l.split(',')[2]) - float(l.split(',')[1])
        for l in open(os.path.join(root, 'data', 'hobler1990', 'fig4_tilt_points.csv')) if l[0].isdigit()}
logf = open(os.path.join(here, 'additions.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def ratio(depth, grp, scale=1.0):
    def rr(x):
        a = np.count_nonzero((x >= 4750 * scale) & (x < 5250 * scale)); b = np.count_nonzero((x >= 8250 * scale) & (x < 8750 * scale))
        return np.log10(b / a)
    jk = np.array([rr(depth[grp != g]) for g in range(NG)])
    return rr(depth), float(np.sqrt((NG - 1) / NG * np.sum((jk - jk.mean()) ** 2)))


def run(name, tilt, twist, oxide):
    f = os.path.join(RUNS, name + '.npz')
    if os.path.exists(f):
        z = np.load(f); return z['depth'], z['grp']
    r = C.implant_si('B', 150, 1e13, tilt=tilt, twist=twist, n_ions=IONS, depth=45000, oxide=oxide * np.cos(np.radians(tilt)), damage=False, preset='boron_imsil')
    ok = r.FIN[:, 4] == 0; F = r.FIN[ok]; t0, p0 = np.radians(T0), np.radians(P0)
    depth = F[:, 0] * np.cos(t0) + (F[:, 1] * np.cos(p0) + F[:, 2] * np.sin(p0)) * np.sin(t0); grp = (np.arange(len(r.FIN)) % NG)[ok]
    np.savez_compressed(f, depth=depth, grp=grp)
    return depth, grp


log('1. K1, windows scaled by 0.97 (0.485 and 0.825 um): R and difference from the SIMS (unscaled in brackets)')
for row in ('A', 'B'):
    cells = []
    for d in sorted(SIMS):
        z = np.load(os.path.join(RUNS, 'K1_%s_%.1f_div0.0.npz' % (row, d))); q, e = ratio(z['depth'], z['grp'], 0.97); q0, _ = ratio(z['depth'], z['grp'])
        cells.append('%.1f deg: %+.3f +- %.3f, diff %+.2f (%+.2f)' % (d, q, e, q - SIMS[d], q0 - SIMS[d]))
    log('   row %s: ' % row + ' | '.join(cells))
log('')
log('2. K1, row C (tilt azimuth 15 deg from the {110} plane), oxide 20 A')
al = np.radians(15.0); cells = []
for d in (0.4, 0.8, 1.2):
    q, e = ratio(*run('K1_C_%.1f' % d, T0 + d * np.cos(al), P0 + d * np.sin(al) / np.sin(np.radians(T0)), 20.0))
    cells.append('%.1f deg: %+.3f +- %.3f, diff %+.2f' % (d, q, e, q - SIMS[d]))
log('   ' + ' | '.join(cells))
log('')
log('3. K1, row A, oxide 10 A')
cells = []
for d in (0.0, 1.2):
    q, e = ratio(*run('K1_A_%.1f_ox10' % d, T0 + d, P0, 10.0)); cells.append('%.1f deg: %+.3f +- %.3f, diff %+.2f' % (d, q, e, q - SIMS[d]))
log('   ' + ' | '.join(cells))

"""Phase 5aa, additions beyond METRIC.md (made after the result was seen):
 1. Fig. 8 at ABSOLUTE concentrations (both SIMS curves integrate to 1.00e12 cm^-2): depth of the deepest crossing
    of 1e17, 3e16, 1e16 cm^-3 and the simulated maximum beside the SIMS maximum (the metric's levels are relative
    to each profile's own maximum, which a sharper simulated maximum shifts); srim, damage off, 10 A bins;
 2. Fig. 7: the SIMS moments recomputed on a fine grid with log-linear interpolation of the 28 points.
usage: python validation/phase5aa/additions.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'cai1999'); NG = 20; IONS = 102400; BINW = 10.0; LEVELS = (1e17, 3e16, 1e16)
logf = open(os.path.join(here, 'additions.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
def load(name):
    d = np.loadtxt(os.path.join(DATA, name + '.csv'), delimiter=',', skiprows=2); return d[np.argsort(d[:, 0], kind='stable')]


def prof(x, n, depth):
    edges = np.arange(0.0, depth + BINW, BINW); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * 1e12 / (n * BINW * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return c, y


log('1. As 5 keV, 1e12 cm^-2 (Cai Fig. 8), srim, damage off: absolute levels %s cm^-3' % ', '.join('%.0e' % L for L in LEVELS))
for curve, name, tilt, twist in (('0/0', 'fig8_sims_0_0', 0, 0), ('10/22', 'fig8_sims_10_22', 10, 22)):
    d = load(name); sd = []
    for L in LEVELS:
        r = M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L)); sd.append(np.nan if r is None else r[0])
    log('%s | SIMS maximum 10^%.2f | SIMS depth (A): %s' % (curve, d[:, 1].max(), ' '.join('%.0f' % q for q in sd)))
    for ox in (3.0, 16.0):
        r = C.implant_si('As', 5, 1e12, tilt=tilt, twist=twist, n_ions=IONS, depth=2000, oxide=ox, damage=False)
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
        c, y = prof(x, IONS, 2000 + ox); cells = []
        for L, s in zip(LEVELS, sd):
            q = M.deepest_crossing(c, y, np.log10(L))
            if q is None or np.count_nonzero(x >= q[0]) < 20:
                cells.append('no tail'); continue
            jk = []
            for g in range(NG):
                cg, yg = prof(x[grp != g], IONS * (NG - 1) / NG, 2000 + ox); qq = M.deepest_crossing(cg, yg, np.log10(L)); jk.append(np.nan if qq is None else qq[0])
            jk = np.array(jk); e = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk)) ** 2))
            cells.append('%.0f +- %.0f (%+.1f %%)' % (q[0], e, 100 * (q[0] / s - 1)))
        log('   oxide %2g A: simulated maximum 10^%.2f (%d of %d ions stopped in the crystal) | ' % (ox, y.max(), len(x), IONS) + ' | '.join(cells))

log('')
d = load('fig7_sims_180keV_amorphous'); z = d[:, 0] * 1e4; y = d[:, 1]
def mom(zz, ww):
    n = np.trapezoid(ww, zz); rp = np.trapezoid(ww * zz, zz) / n
    return rp, np.sqrt(np.trapezoid(ww * (zz - rp) ** 2, zz) / n)
zf = np.linspace(0.0, 3000.0, 30001); yf = np.interp(zf, z, y)
log('2. Fig. 7 SIMS moments: linear trapezoid on the %d points: Rp %.1f, dRp %.1f A; log-linear interpolation on a 0.1 A grid: Rp %.1f, dRp %.1f A'
    % ((len(z),) + mom(z[z <= 3000], 10 ** y[z <= 3000]) + mom(zf, 10 ** yf)))

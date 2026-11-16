"""Phase 5s, part C: spot checks of the low-dose callers, 50 against 400 dose steps (METRIC.md).
 1. Park-type case of Phase 5i: B 80 keV, 1e14, bare, 0/0, default stopping: depth at 1e17 and 3e16 cm^-3;
 2. Cai-type case: B 15 keV, 1e13, 0/0, preset 'boron_imsil': depth at C_max x 10^(-k/2), k = 2, 4, 6.
usage: python validation/phase5s/spot.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
IONS = 64000; NG = 20
logf = open(os.path.join(here, 'spot.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def abs_levels(x, n, dose, depth, levels, binw=100.0):
    edges = np.arange(0.0, depth + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * binw * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return [M.deepest_crossing(c, y, np.log10(L))[0] for L in levels]


def jack(fun, x, grp):
    full = np.array(fun(x, 1.0)); v = np.array([fun(x[grp != g], (NG - 1.0) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1.0) / NG * ((v - v.mean(0)) ** 2).sum(0))


for name, kw, fun_of in (
        ('B 80 keV, 1e14, bare, 0/0, srim: depth (A) at 1e17, 3e16', dict(ion='B', energy_kev=80, dose=1e14, tilt=0, twist=0, depth=20000),
         lambda: (lambda x, f: abs_levels(x, IONS * f, 1e14, 20000, (1e17, 3e16)))),
        ('B 15 keV, 1e13, 0/0, preset: depth (A) at C_max 10^(-k/2), k = 2, 4, 6', dict(ion='B', energy_kev=15, dose=1e13, tilt=0, twist=0, depth=8000, preset='boron_imsil'),
         lambda: (lambda x, f: [M.sim_levels(x, 8000, (2, 4, 6))[k] for k in (2, 4, 6)]))):
    log(name); out = {}
    for nb, chunk in ((50, 64), (400, 32)):
        r = C.implant_si(n_ions=IONS, n_batches=nb, chunk=chunk, **kw)
        ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]
        out[nb] = jack(fun_of(), x, grp)
        log('   %3d steps: ' % nb + '  '.join('%.0f +- %.0f' % (d, e) for d, e in zip(*out[nb])))
    log('   400 against 50: ' + '  '.join('%+.1f %% (%.1f sigma)' % (100 * (b / a - 1), abs(b - a) / np.hypot(ea, eb))
                                         for a, ea, b, eb in zip(out[50][0], out[50][1], out[400][0], out[400][1])))

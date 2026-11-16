"""Phase 5be, ADDITION after the result (labelled; two new runs): the case most exposed to the shape of the angular
spread in Phases 5ax-5bd, arsenic 180 keV at tilt 0 and at tilt 2 / rotation 0 (Phase 5ba, at the critical angle), with the
cone of half angle 0.5 deg against the cached Gaussian runs (sd 0.25 deg).   usage: python validation/phase5be/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
IONS = 819200; LV = (18.0, 17.5, 17.0, 16.5, 16.0); edges = np.arange(0.0, 18000.0, 200.0); c = 0.5 * (edges[:-1] + edges[1:])
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
def depths(x):
    def one(xx, n):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * 1e14 / (n * 200e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([M.deepest_crossing(c, y, L)[0] for L in LV])
    sub = np.array([one(x[k::8], IONS / 8) for k in range(8)]); return one(x, IONS), sub.std(0, ddof=1) / np.sqrt(8)
log('Phase 5be ADDITION: arsenic 180 keV, 1e14, preset arsenic_weak, oxide 10 A, %d ions: cone 0.5 deg minus Gaussian 0.25 deg, %% of the depth at 1e18 ... 1e16' % IONS)
for tilt in (0.0, 2.0):
    f = os.path.join(here, 'runs', 'As180_t%g_cone.npz' % tilt)
    if not os.path.exists(f):
        r = C.implant_si('As', 180, 1e14, tilt=tilt, twist=0.0, n_ions=IONS, depth=16000, oxide=10.0, divergence=0.5, divergence_model='cone', preset='arsenic_weak')
        np.savez_compressed(f, x=r.FIN[r.FIN[:, 4] == 0, 0])
    a, ea = depths(np.load(f)['x']); b, eb = depths(np.load(os.path.join(here, '..', 'phase5ba', 'runs', 'As180_t%g_r0_P_div0.25.npz' % tilt))['x'])
    log('   tilt %g: %s' % (tilt, '  '.join('%+.2f +- %.2f' % (100 * (p / q - 1), 100 * np.hypot(s, t) / q) for p, q, s, t in zip(a, b, ea, eb))))

"""Phase 5bj, ADDITION after the result (labelled): the reading "(100) wafers tilted by 45 deg towards <110>" run as its own
geometry (the default wafer, tilt 45 / twist 45, oxide 16 A, depth normal to the (100) surface), preset, against Cai Fig. 2.
usage: python validation/phase5bj/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DEPTH = {15: 12000, 35: 20000, 80: 34000}
with open(os.path.join(here, 'addition.log'), 'w', newline='\n') as f:
    def log(s):
        print(s, flush=True); f.write(s + '\n')
    log('Phase 5bj ADDITION: (100) wafer, tilt 45 / twist 45 (beam along [110]), oxide 16 A, no damage, preset, 102,400 ions; depth normal to the surface')
    for kev in (15, 35, 80):
        d = np.loadtxt(os.path.join(root, 'data', 'cai1999', 'fig2_sims_%dkeV.csv' % kev), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; dl = {}
        for k in range(1, 9):
            L = d[:, 1].max() - 0.5 * k
            if L < 16.0:
                break
            r = M.deepest_crossing(d[:, 0], d[:, 1], L)
            if r is not None:
                dl[k] = r[0] * 1e4
        r = C.implant_si('B', kev, 1e13, tilt=45.0, twist=45.0, n_ions=102400, depth=DEPTH[kev], oxide=16.0, damage=False, preset='boron_imsil')
        x = r.FIN[r.FIN[:, 4] == 0, 0]; ks = sorted(dl); full = M.sim_levels(x, DEPTH[kev] + 2000.0, ks); sub = [M.sim_levels(x[i::8], DEPTH[kev] + 2000.0, ks) for i in range(8)]
        cells = []
        for k in ks:
            s = np.array([q[k] for q in sub]); nb = np.count_nonzero(x >= full[k]) if np.isfinite(full[k]) else 0
            cells.append('level %d: no tail' % k if nb < 20 else 'level %d: %.0f A, %+.1f +- %.1f %%' % (k, full[k], 100 * (full[k] / dl[k] - 1), 100 * s.std(ddof=1) / np.sqrt(8) / dl[k]))
        log('   B %2d keV: %s' % (kev, ' ; '.join(cells)))

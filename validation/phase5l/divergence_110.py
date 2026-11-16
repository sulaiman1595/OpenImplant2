"""Phase 5l, step (b): does beam divergence remove the deep <110> plateau of K1?  B 15 keV, emulated <110>
(tilt 45 / twist 45, oxide 16 A along the beam), preset 'boron_imsil', divergence 0 / 0.5 / 1.0 deg, and
one run with the vibration amplitude doubled (a diagnostic of dechanneling, not a model).
Printed: log10 concentration (dose 1e13) at fixed depths along the beam; SIMS and Cai's simulation.
usage: python validation/phase5l/divergence_110.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
import functools
implant_si = functools.partial(C.implant_si, n_batches=50)   # as run: the default was 50 dose steps until 2026-11-15 (Phase 5s)
DATA = os.path.join(root, 'data', 'cai1999')
out = open(os.path.join(here, 'divergence_110.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
C45 = np.cos(np.pi / 4); IONS = 25600; DOSE = 1e13; BIN = 100.0; grid = range(250, 6001, 500)
def curve(name):
    d = np.loadtxt(os.path.join(DATA, name), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    return d[:, 0] * 1e4, d[:, 1]
xs, ys = curve('fig2_sims_15keV.csv'); xc, yc = curve('fig2_sim_15keV.csv')
log('B 15 keV <110> (emulated), preset boron_imsil; log10 concentration at depth (A) along the beam')
log('   %-34s ' % 'depth' + ' '.join('%6d' % g for g in grid))
log('   %-34s ' % 'SIMS (Cai Fig. 2)' + ' '.join('%6.2f' % np.interp(g, xs, ys) if xs.min() <= g <= xs.max() else '     -' for g in grid))
log('   %-34s ' % 'Cai simulation' + ' '.join('%6.2f' % np.interp(g, xc, yc) if xc.min() <= g <= xc.max() else '     -' for g in grid))
s0 = C.Setup('B', 15, 1000).info['sigma_vib_A']
for name, kw in (('divergence 0', {}), ('divergence 0.5 deg', dict(divergence=0.5)), ('divergence 1.0 deg', dict(divergence=1.0)),
                 ('divergence 2.0 deg', dict(divergence=2.0)), ('sigma_vib x 2 (diagnostic)', dict(sigma_vib=2 * s0)),
                 ('oxide 32 A (diagnostic)', dict(oxide=32.0 * C45))):
    k = dict(tilt=45.0, twist=45.0, n_ions=IONS, depth=12000, oxide=16.0 * C45, damage=False, preset='boron_imsil'); k.update(kw)
    r = implant_si('B', 15, DOSE, **k)
    x = r.FIN[r.FIN[:, 4] == 0, 0] / C45
    edges = np.arange(0, 12000 / C45 + BIN, BIN); h = np.histogram(x, edges)[0] * DOSE / (IONS * BIN * 1e-8); c = 0.5 * (edges[:-1] + edges[1:])
    log('   %-34s ' % name + ' '.join(('%6.2f' % np.log10(np.interp(g, c, h))) if np.interp(g, c, h) > 0 else '     -' for g in grid)
        + '   99 %%: %.0f A' % np.percentile(x, 99))

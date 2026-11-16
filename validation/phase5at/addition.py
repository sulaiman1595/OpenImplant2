"""Phase 5at, ADDITION after the result was seen: B 10 keV at tilt 15 and 30 deg (where the crystal engine is 16-31 %
too shallow in junction depth) WITHOUT the dose model, to see how much of the shortfall the damage accounts for.
Same functions as junction.py; preset boron_imsil, bare surface.   usage: python validation/phase5at/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); IONS = 102400; BIN = 25.0; DOSE = 5e14
out = open(os.path.join(here, 'addition.log'), 'w', newline=chr(10))
def log(s):
    print(s, flush=True); out.write(s + chr(10))
log('B 10 keV, 5e14, boron_imsil, bare, damage OFF: junction depth (nm at 1e18) and maximum; measured X_j 177 (15 deg), 157 (30 deg), maxima 5.4e19, 6.8e19')
for tilt, meas in ((15, 177.0), (30, 157.0)):
    for tw in (0.0, 22.5, 45.0):
        f = os.path.join(RUNS, 'nodmg_t%d_tw%g.npz' % (tilt, tw))
        if not os.path.exists(f):
            r = C.implant_si('B', 10, DOSE, tilt=float(tilt), twist=tw, n_ions=IONS, depth=6000, damage=False, preset='boron_imsil')
            np.savez_compressed(f, x=r.FIN[r.FIN[:, 4] == 0, 0])
        x = np.load(f)['x']; edges = np.arange(0.0, 6500.0 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
        h = np.histogram(x, edges)[0] * DOSE / (IONS * BIN * 1e-8); i = np.where(h >= 1e18)[0][-1]
        xj = (c[i] + (np.log10(h[i]) - 18) / (np.log10(h[i]) - np.log10(max(h[i + 1], 1.0))) * BIN) / 10
        log('   tilt %d twist %4.1f: X_j %.1f nm (%+.1f %%), maximum %.1e' % (tilt, tw, xj, 100 * (xj / meas - 1), np.convolve(h, np.ones(3) / 3, mode='same').max()))

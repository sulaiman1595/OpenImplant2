"""Phase 5y, addition beyond METRIC.md (made after the result was seen): how much does the thickness test constrain
the amorphisation criterion?  Thickness at thresholds 0.1 / 0.2 / 0.3 / 0.4 of the atom density and the top edge
of the layer, for the default model (one seed, 25,600 ions); the weak rule W on the phosphorus [001] case;
arsenic 50 keV 7/30 at lower doses (Tian's text: amorphisation threshold about 1e14 cm^-2); boron 15 keV 8e15.
usage: python validation/phase5y/sensitivity.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24; IONS = 25600; FR = (0.1, 0.2, 0.3, 0.4)
logf = open(os.path.join(here, 'sensitivity.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def edges(z, c, thr):
    """(top, bottom) of the first layer with c >= thr, linear interpolation; None if there is none"""
    i = 0
    while i < len(c) and c[i] < thr:
        i += 1
    if i == len(c):
        return None
    top = 0.0 if i == 0 else z[i - 1] + (thr - c[i - 1]) / (c[i] - c[i - 1]) * (z[i] - z[i - 1])
    j = i
    while j < len(c) and c[j] >= thr:
        j += 1
    bot = np.nan if j == len(c) else z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])
    return top, bot


CASES = [('P 140 keV [001] 4.8e15, IMSIL, REF', 'P', 140, 4.8e15, 0, 0, 6000, 15.0, dict(stopping='hobler', hobler_table='imsil')),
         ('P 140 keV [001] 4.8e15, IMSIL, W', 'P', 140, 4.8e15, 0, 0, 6000, 15.0, dict(stopping='hobler', hobler_table='imsil', rho_dechannel=2 * N_SI)),
         ('P 140 keV 7/22.5 6.71e15, IMSIL, REF', 'P', 140, 6.71e15, 7, 22.5, 6000, 15.0, dict(stopping='hobler', hobler_table='imsil')),
         ('As 50 keV 7/30 2e13, REF', 'As', 50, 2e13, 7, 30, 2000, 0.0, {}), ('As 50 keV 7/30 5e13, REF', 'As', 50, 5e13, 7, 30, 2000, 0.0, {}),
         ('As 50 keV 7/30 1e14, REF', 'As', 50, 1e14, 7, 30, 2000, 0.0, {}), ('As 50 keV 7/30 5e14, REF', 'As', 50, 5e14, 7, 30, 2000, 0.0, {}),
         ('B 15 keV 1/0 8e15, preset, REF', 'B', 15, 8e15, 1, 0, 3000, 0.0, dict(preset='boron_imsil'))]
log('first layer (top - bottom, A) where C >= fraction x N_Si; default criterion = 0.20; "-" = no layer')
log('%-38s ' % 'case' + ' '.join('%16s' % ('%.1f N_Si' % f) for f in FR) + '   max C / N_Si')
for name, ion, kev, dose, tilt, twist, depth, ox, kw in CASES:
    r = C.implant_si(ion, kev, dose, tilt=tilt, twist=twist, n_ions=IONS, depth=depth, oxide=ox, **kw)
    cells = []
    for f in FR:
        e = edges(r.depth_grid, r.frenkel, f * N_SI)
        cells.append('%16s' % ('-' if e is None else '%.0f - %.0f' % e))
    log('%-38s ' % name + ' '.join(cells) + '   %.2f' % (r.frenkel.max() / N_SI))

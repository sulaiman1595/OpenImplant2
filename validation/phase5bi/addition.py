"""Phase 5bi, ADDITION after the result (one run, labelled): why the [111] edges moved shallow by more than Phase 5bh's
estimate.  Phase 5ac took the depth of the emulation as x / cos(54.74 deg) (the distance along the beam of the point's
(100) plane), not as the projection of the ion's position on [111]; the two differ by the sideways displacement.
The 17 keV emulated run (preset, 20 A oxide as scaled then) again, positions kept, the edges read both ways.
usage: python validation/phase5bi/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
TILT = float(np.degrees(np.arccos(1.0 / np.sqrt(3.0)))); FAC = 1.0 / np.sqrt(3.0); IONS = 102400; A = C.A_SI
r = C.implant_si('B', 17, 1e13, tilt=TILT, twist=90.0, n_ions=IONS, depth=12000, oxide=20.0 * FAC, damage=False, preset='boron_imsil')
F = r.FIN[r.FIN[:, 4] == 0]; b = np.array([FAC, np.sin(np.radians(TILT)) * 0.0, np.sin(np.radians(TILT))])     # beam in the simulation frame (twist 90: towards z)
proj = F[:, 0] * b[0] + F[:, 1] * b[1] + F[:, 2] * b[2]                 # projection on the beam = [111] (FIN y, z are relative to the start; x from the surface)
def edges(x):
    e = np.arange(0.0, 14000.0 / FAC, 100.0); c = 0.5 * (e[:-1] + e[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, e)[0] / (IONS * 100e-8))
    y[~np.isfinite(y)] = -30.0
    return [M.deepest_crossing(c, y, np.log10(L))[0] for L in (1e4, 1e3)]
a = edges(F[:, 0] / FAC); p = edges(proj)
with open(os.path.join(here, 'addition.log'), 'w', newline='\n') as f:
    for s in ('Phase 5bi ADDITION: boron 17 keV, emulated (111), preset, oxide 20 A (scaled as then), %d ions' % IONS,
              '   edges at 1e4 / 1e3 cm^-1 with the depth of Phase 5ac (x / cos 54.74): %.0f / %.0f A' % tuple(a),
              '   edges with the projection of the position on [111]:              %.0f / %.0f A (%+.1f %% / %+.1f %%)' % (p[0], p[1], 100 * (p[0] / a[0] - 1), 100 * (p[1] / a[1] - 1)),
              '   real (111) wafer (rerun_wafers.json): %s A' % ' / '.join('%.0f' % q for q in __import__('json').load(open(os.path.join(here, 'rerun_wafers.json')))['5ac|oxide 20 A (nominal)|17|K1']['depth'])):
        print(s); f.write(s + '\n')

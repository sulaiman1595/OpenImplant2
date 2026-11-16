"""Phase 5au, ADDITION after the result was seen: is the POSITION dependence coded as the dissertation uses it?
e_c(z) for 300 keV silicon ions at 296 and 274 K from this code, against values read by eye off Fig. 5.4 of
Bohmayr's dissertation (Maszara's data): 296 K: about 84, 62, 50, 45, 50 eV per atom at 0.02, 0.10, 0.20, 0.31, 0.43 um;
274 K: about 43, 36, 33, 33, 36.     usage: python validation/phase5au/check_fig54.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
out = open(os.path.join(here, 'check_fig54.log'), 'w', newline=chr(10))
def log(s):
    print(s, flush=True); out.write(s + chr(10))
r = C.implant_si('Si', 300, 1e15, tilt=7.0, twist=30.0, depth=10000.0, n_ions=25600, damage=False, sigma_vib=1.0, pmax=C.A_SI)      # randomised lattice
dep = r.deposited_energy(); z = r.depth_grid / 1e4
log('300 keV Si, 7/30, randomised lattice: maximum of the damage energy %.1f eV per A and ion at %.2f um (Fig. 5.3: 21.8 at 0.335 um), at the surface %.1f (Fig. 5.3: about 10 simulated, 7 measured)' % (dep.max() / r.dose * C.N_SI_CM3 * 1e-8, z[int(np.argmax(dep))], dep[0] / r.dose * C.N_SI_CM3 * 1e-8))
FIG = {296.0: (84, 62, 50, 45, 50), 274.0: (43, 36, 33, 33, 36)}
for T, want in FIG.items():
    d, ec = r.ced(T)
    log('T = %g K:' % T + ''.join('  z %.2f um: e_d / max %.2f, e_c %.0f (figure about %d)' % (zz, np.interp(zz, z, dep) / dep.max(), np.interp(zz, z, ec), w) for zz, w in zip((0.02, 0.10, 0.20, 0.31, 0.43), want)))

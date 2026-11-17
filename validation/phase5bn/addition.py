"""Phase 5bn, ADDITION AFTER THE RESULT: at 10 keV the fixed reading (first region from the surface) gave 0.6 nm without
oxide and 8.2 nm with 10 A oxide.  This prints the defect profile of the 10 keV and 5 keV runs (seed 0, no oxide) in units
of N_Si, and the deeper edge of the LAST region above 0.2 N_Si.       usage: python validation/phase5bn/addition.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
for kev, nm in ((5, 7.8), (10, 9.2)):
    r = C.implant_si('BF2', float(kev), 5e14, tilt=4.0, twist=30.0, n_ions=25600, depth=50.0 * nm, seed=(0, 0), preset='boron_imsil', bf2_damage='bohmayr')
    q = r.frenkel / C.N_SI_CM3; z = r.depth_grid / 10.0; above = np.where(q >= 0.2)[0]
    log('BF2 %d keV 5e14 (4, 30), no oxide: defect density / N_Si by depth (nm):' % kev)
    log('   ' + ' '.join('%.1f:%.3f' % (a, b) for a, b in zip(z[:40], q[:40])))
    log('   maximum %.3f N_Si at %.1f nm; bins above 0.2 N_Si: %s; last bin above: %s nm' % (q.max(), z[np.argmax(q)], '%d' % len(above), '%.1f' % z[above[-1]] if len(above) else '-'))

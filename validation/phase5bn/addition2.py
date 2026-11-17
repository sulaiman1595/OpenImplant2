"""Phase 5bn, second ADDITION AFTER THE RESULT: is the simulated defect density of the 5e14 implants near the threshold
0.2 N_Si at 35 and 65 keV too?  (No cap is involved: the accumulation law of the dose model saturates at N_sat = 5e22 =
N_Si for BF2, see crystal.py; the density is the free result of the law.)  Seed 0, no oxide, geometry of the table.
usage: python validation/phase5bn/addition2.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
logf = open(os.path.join(here, 'addition2.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
for kev, dose, tilt, rot, nm in ((5, 5e14, 4, 30, 7.8), (10, 5e14, 4, 30, 9.2), (35, 5e14, 0, 0, 40.0), (65, 5e14, 1, 0, 75.0), (20, 1e15, 0, 0, 30.0)):
    r = C.implant_si('BF2', float(kev), dose, tilt=float(tilt), twist=float(rot), n_ions=25600, depth=50.0 * nm, seed=(0, 0), preset='boron_imsil', bf2_damage='bohmayr')
    q = r.frenkel / C.N_SI_CM3; z = r.depth_grid / 10.0; ab = np.where(q >= 0.2)[0]; m = z <= nm
    log('BF2 %2d keV %.0e: defect density within the measured thickness (%.1f nm): median %.3f, minimum %.3f, maximum %.3f N_Si; at the measured edge %.3f; last bin above 0.2 N_Si at %s nm; depth where it falls through 0.15 / 0.10 N_Si: %.1f / %.1f nm'
        % (kev, dose, nm, np.median(q[m]), q[m].min(), q[m].max(), float(np.interp(nm, z, q)), '%.1f' % z[ab[-1]] if len(ab) else '-', z[np.where(q >= 0.15)[0][-1]], z[np.where(q >= 0.10)[0][-1]]))

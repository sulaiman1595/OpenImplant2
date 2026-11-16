"""Phase 5au: e_d,max (maximum nuclear energy transfer per A and ion) at the reference energies of Bohmayr's Table 5.1,
computed with this code: 7 / 30, bare surface, RANDOMISED lattice (sigma_vib = 1 A, pmax = lattice constant, no damage: the
code's own stand-in for amorphous silicon), default stopping, 25,600 ions, 3 seeds; e_d = damage energy (see crystal.CED_TABLE).  The values go into
crystal.CED_EDMAX_REF (needed by eq. 5.5; the dissertation does not print its own).
usage: python validation/phase5au/reference.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
out = open(os.path.join(here, 'reference.log'), 'w', newline=chr(10))
def log(s):
    print(s, flush=True); out.write(s + chr(10))
log('e_d,max (damage energy) at the reference energies (eV per A and ion); 7/30, bare, randomised lattice, 25,600 ions, 3 seeds')
for ion, z, kev, depth in (('B', 5, 40.0, 4000.0), ('Si', 14, 300.0, 10000.0), ('P', 15, 40.0, 2000.0), ('As', 33, 120.0, 3000.0)):
    v = []
    for sd in range(3):
        r = C.implant_si(ion, kev, 1e12, tilt=7.0, twist=30.0, depth=depth, n_ions=25600, damage=False, seed=(sd, sd), sigma_vib=1.0, pmax=C.A_SI)
        v.append(r.deposited_energy().max() / r.dose * C.N_SI_CM3 * 1e-8)
    log('   %-2s (Z1 = %2d) %5.0f keV, crystal %5.0f A (bins of %3.0f A): %.4f +- %.4f' % (ion, z, kev, depth, depth / 100, np.mean(v), np.std(v, ddof=1)))

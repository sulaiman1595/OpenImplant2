"""Phase 5q: fraction of the generated point defects that implant_kadm retains (not recombined, not lost at
the surface), per species and dose, default srim stopping, amorphous_is_si=True, tilt 7 / twist 30.
For comparison: the fitted survival factors f_rec of UT-MARLOWE's statistical damage model (Tian et al.,
SISPAD 1997): B 0.08, P 0.4, As 0.6 (CALIBRATION of that model, applied to the Kinchin-Pease number).
usage: python validation/phase5q/retention.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK, kadm as KD
out = open(os.path.join(here, 'retention.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n'); out.flush()
log('ion  keV   dose     ions/window   pairs generated / ion   retained I / ion   retained fraction   recombined fraction   lost at surface')
for ion, kev, depth, doses, nw in (('B', 15, 3000, (1e13, 1e14, 1e15), 16), ('P', 80, 6000, (1e13, 1e14), 16), ('As', 50, 3000, (1e13, 1e14), 16)):
    for dose in doses:
        r = C.implant_kadm(ion, kev, dose, tilt=7, twist=30, n_windows=nw, depth=depth, amorphous_is_si=True)
        s = r.S.sum(0); k = s[CK.C_KADM:CK.C_KADM + KD.NK]
        gen = k[KD.K_NADD] / 2.0
        log('%-3s %4d  %.0e  %6d        %10.1f              %8.1f           %6.3f              %6.3f               %6.4f'
            % (ion, kev, dose, r.ions_per_window, gen / r.n_ions, s[CK.C_KFIN_I] / r.n_ions, s[CK.C_KFIN_I] / gen, k[KD.K_REC] / gen, k[KD.K_SURF] / (2 * gen)))

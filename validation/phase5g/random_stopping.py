"""Phase 5g: electronic stopping of the local electron-density model averaged over the silicon unit
cell (what an ion moving in a random direction sees), against SRIM-2013's stopping, for boron and for
each combination of the three choices the sources leave open.  Also the stopping on the <100> and
<110> channel axes (the lines of lowest density).  usage: python validation/phase5g/random_stopping.py
"""
import os, sys, itertools
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK
out = open(os.path.join(here, 'random_stopping.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
VAR = list(itertools.product(('cai_G', 'klein_F'), ('mean', 'local'), ('squared', 'linear')))
E0 = C.density_setup(5, 11.009, 'cai_G', 'mean', 'squared', 1.109)
n = int(E0[0]); dr = E0[1]; bg = E0[2]; R = n * dr; omega = C.A_SI ** 3 / 8; vint = omega - 4 * np.pi * R ** 3 / 3
# volume average by radial quadrature inside the muffin-tin sphere (linear interpolation of the table,
# as the kernel does) plus the uniform background outside; random sampling is useless here because
# the atomic cores are tiny and extremely dense
rf = np.linspace(0, R, 20001)[1:]; rho = np.interp(rf, np.r_[0, dr * np.arange(1, n + 1)], np.r_[E0[CK.ED_HDR], E0[CK.ED_HDR:]])
wr = 4 * np.pi * rf ** 2 * (rf[1] - rf[0])
log('silicon cell: electrons per atom from the table %.3f (14); muffin-tin radius %.4f A; background %.4f e/A^3 in %.1f %% of the volume'
    % ((wr * rho).sum() + bg * vint, R, bg, 100 * vint / omega))
log('boron: cell-averaged stopping of the model / SRIM-2013 stopping, and (after the slash) stopping at the background density / SRIM')
log('%-28s ' % 'correction, charge, bracket' + ' '.join('%14s' % ('%g keV' % k) for k in (5, 15, 35, 80, 300)))
srim = {kev: C.Setup('B', kev, 1000).info['srim_Se_eV_per_A_at_E0'] for kev in (5, 15, 35, 80, 300)}
log('%-28s ' % 'SRIM-2013 (eV/A)' + ' '.join('%14.2f' % srim[k] for k in srim))
for corr, chg, br in VAR:
    E = C.density_setup(5, 11.009, corr, chg, br, 1.109)
    row = '%-28s ' % ('%s, %s, %s' % (corr, chg, br))
    for kev in srim:
        sin = np.array([CK.ed_stopping(kev * 1000.0, d, E) for d in rho])
        sbg = CK.ed_stopping(kev * 1000.0, bg, E)
        row += ' %6.2f / %5.2f' % (((wr * sin).sum() + sbg * vint) / omega / srim[kev], sbg / srim[kev])
    log(row)

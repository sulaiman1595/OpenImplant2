"""Phase 5q, diagnostic before any SIMS comparison: amorphisation of boron in implant_kadm against the beam
current (flux).  Tian et al. 1998 state (p. 1235): medium beam current 5-20 uA/cm^2 in their study; reported
amorphisation doses 5e15 (50 uA/cm^2) to 8e16 cm^-2 (0.2 uA/cm^2); their simulation: about 7e15 cm^-2.
implant_kadm's default flux is 1e-3 A/cm^2 (the 0.5 ms example of the paper's footnote 1).
Printed: amorphous fraction of the cells (maximum over depth) and the amorphous layer thickness at the
50 % level, B 15 keV, tilt 1 / twist 0, amorphous_is_si=True, default srim stopping, 8 windows.
usage: python validation/phase5q/onset_flux.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
out = open(os.path.join(here, 'onset_flux.log'), 'a', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n'); out.flush()
fluxes = [float(a) for a in sys.argv[1:]] or [1e-3, 2e-5, 5e-6]
log('B 15 keV, 1/0, implant_kadm(amorphous_is_si=True), 8 windows; time between cascades in a window dt = 5.43e-7 / flux s')
for flux in fluxes:
    for dose in (1e15, 3e15, 7e15):
        t = time.time()
        r = C.implant_kadm('B', 15, dose, tilt=1, twist=0, n_windows=8, depth=3000, flux=flux, amorphous_is_si=True)
        f = r.amorphous_fraction(); z = (np.arange(len(f)) + 0.5) * r.binw
        thick = z[f >= 0.5].max() + 0.5 * r.binw if (f >= 0.5).any() else 0.0
        x = r.FIN[r.FIN[:, 4] == 0, 0]
        log('   flux %.0e A/cm^2 (dt %.3g ms)  dose %.0e: max amorphous fraction %.2f, layer (50 %%) %4.0f A, mean depth %4.0f A, 90 %% depth %4.0f A   [%.0f s]'
            % (flux, r.dt * 1e3, dose, f.max(), thick, x.mean(), np.percentile(x, 90), time.time() - t))

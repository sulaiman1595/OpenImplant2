"""Phase 5m, before any SIMS comparison: stopping numbers of the IMSIL phosphorus set (Herzog et al. 1995).
usage: python validation/phase5m/predisclosure.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
import lunasrim
from openimplant import crystal as C
out = open(os.path.join(here, 'predisclosure.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
Z1, Z2 = 15, 14; M1 = lunasrim.resolve_ion('P')[1]; N = 8 / C.A_SI ** 3
kL = C.lindhard_k(Z1, M1, Z2); k, a, y, q, _ = C.hobler_setup(Z1, M1, Z2, None, None, 'imsil')
log('phosphorus in silicon: k_L = %.4f eV^(1/2) A^2; IMSIL set: k/k_L = %.2f, a = %.4f A, x_nl = %.2f E^%.2f (E in eV)' % (kL, k / kL, a, y, q))
def axis(x):
    loc = (4 / C.A_SI) / (2 * np.pi * a * a) * np.exp(-(C.A_SI / 4) / a) / N
    return x + (1 - x) * (loc + (1 + 2.35 / a) * np.exp(-2.35 / a))
log('%7s | %9s %16s %16s | %6s %10s | %s' % ('E keV', 'S_L/SRIM', 'S_e/S_L c=0.8', 'S_e/S_L c=1.35', 'x_nl', '(k/kL)x_nl', '<100> axis / random'))
for kev in (15, 50, 100, 200):
    e = kev * 1000.0; srim = C.Setup('P', kev, 1000).info['srim_Se_eV_per_A_at_E0'] / N; x = y * e ** q
    log('%7g | %9.3f %16.4f %16.4f | %6.3f %10.3f | %.3f' % (kev, k * np.sqrt(e) / srim, C.hobler_se_ratio(Z1, M1, Z2, e, k, 0.8),
                                                            C.hobler_se_ratio(Z1, M1, Z2, e, k, 1.35), x, k / kL * x, axis(x)))

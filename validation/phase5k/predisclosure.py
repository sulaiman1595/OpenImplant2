"""Phase 5k, before any SIMS comparison: what the two new candidates do to the stopping, without Monte
Carlo profiles against data.
  K1  stopping='hobler', hobler_table='imsil'       (Hobler and Murthy 2000, boron defaults, S_e = S_L)
  K2  stopping='hobler_srim', hobler_table='imsil'  (the same partition applied to the SRIM stopping)
Printed: random stopping against SRIM-2013; Bethe-Bloch correction of eq. 1; non-local fraction;
(k/k_L) x_nl against the theses' table read as "f, eV"; stopping on the <100> channel axis relative to
random (analytic: four atom strings at a/4 from the axis, one atom per lattice constant each, plus
the p > pmax average); and a kernel check that the partition conserves the random stopping
(lattice positions randomised: K2 must reproduce the default SRIM run).
usage: python validation/phase5k/predisclosure.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
out = open(os.path.join(here, 'predisclosure.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
Z1, M1, Z2 = 5, 11.009, 14
kL = C.lindhard_k(Z1, M1, Z2); N = 8 / C.A_SI ** 3; PMAX = 2.35
k_i, a_i, y_i, q_i, _ = C.hobler_setup(Z1, M1, Z2, None, None, 'imsil')
k_w, a_w, y_w, q_w, _ = C.hobler_setup(Z1, M1, Z2, 'f', 'eV', 'wittmann')
log('boron in silicon: k_L = %.4f eV^(1/2) A^2; IMSIL set: k/k_L = %.2f, a = %.4f A, x_nl = %.2f E^%.2f (E in eV), c = %.1f'
    % (kL, k_i / kL, a_i, y_i, q_i, C.HOBLER_IMSIL_C[Z1]))
log('theses table read as "f, eV" (Phase 5f candidate): k/k_L = %.2f, a = %.4f A, x_nl = %.2f E^%.2f' % (k_w / kL, a_w, y_w, q_w))
def axis_over_random(x_nl, a):
    loc = (4 / C.A_SI) / (2 * np.pi * a * a) * np.exp(-(C.A_SI / 4) / a) / N       # four strings at a/4
    tail = (1 + PMAX / a) * np.exp(-PMAX / a)                                       # partners beyond pmax
    return x_nl + (1 - x_nl) * (loc + tail)
log('')
log('%7s | %9s %9s %8s | %6s %10s %10s | %12s %12s' % ('E keV', 'S_L/SRIM', 'S_e/S_L', 'S_e/SRIM', 'x_nl', '(k/kL)x_nl', 'theses f,eV', 'axis/random', 'theses f,eV'))
for kev in (15, 35, 80):
    e = kev * 1000.0; st = C.Setup('B', kev, 1000)
    srim = st.info['srim_Se_eV_per_A_at_E0'] / N
    sl = k_i * np.sqrt(e); r = C.hobler_se_ratio(Z1, M1, Z2, e, k_i, C.HOBLER_IMSIL_C[Z1])
    x = y_i * e ** q_i; xw = y_w * e ** q_w
    log('%7g | %9.3f %9.4f %8.3f | %6.3f %10.3f %10.3f | %12.3f %12.3f' % (kev, sl / srim, r, sl * r / srim, x, k_i / kL * x, k_w / kL * xw,
                                                                          axis_over_random(x, a_i), axis_over_random(xw, a_w)))
log('(axis/random of the SRIM-normalised density variants of Phase 5g: 0.88 cai_G, 0.94 klein_F)')
log('')
log('kernel check, random stopping conserved by the partition (B 35 keV, tilt 23 / twist 17, lattice positions')
log('randomised with sigma_vib = 1 A, pmax = a, 6400 ions): mean depth')
kw = dict(tilt=23, twist=17, n_ions=6400, thickness=30000, sigma_vib=1.0, pmax=C.A_SI)
ref = C.simulate_si('B', 35, **kw)
k2 = C.simulate_si('B', 35, stopping='hobler_srim', hobler_table='imsil', **kw)
for name, r in (('srim (default)', ref), ('K2 hobler_srim', k2)):
    x = r.stopped()[:, 0]
    log('   %-16s mean depth %7.1f +- %4.1f A' % (name, x.mean(), x.std() / np.sqrt(len(x))))
xa, xb = ref.stopped()[:, 0], k2.stopped()[:, 0]
log('   ratio K2 / srim: %.4f +- %.4f' % (xb.mean() / xa.mean(), np.hypot(xa.std() / xa.mean(), xb.std() / xb.mean()) / np.sqrt(len(xa))))
log('   (this tests the sum of the non-local share, the local terms of the partners met and the average over p > pmax)')

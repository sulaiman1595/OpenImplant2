"""Phase 5z, addition after the result was seen: in implant_si the stable-pair density of a bin is a fixed function of
the pairs generated there, C = N_sat (1 - exp(-f_rec G / N_sat)); a criterion on C is therefore a criterion on G,
and "criterion 0.4 instead of 0.2" should equal "f_rec 0.92 instead of 2.1 read at 0.2" for arsenic
(N_sat = 5e22: -ln(0.8) / -ln(0.6) x 2.1 = 0.92).  One check: As 50 keV, 5e14, 7/30.
usage: python validation/phase5z/degeneracy.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24
def edge(z, c, thr):
    i = 0
    while c[i] < thr:
        i += 1
    j = i
    while c[j] >= thr:
        j += 1
    return z[j - 1] + (c[j - 1] - thr) / (c[j - 1] - c[j]) * (z[j] - z[j - 1])
out = open(os.path.join(here, 'degeneracy.log'), 'w', newline='\n')
for name, kw, f in (('default f_rec 2.1, criterion 0.4 N_Si', {}, 0.4), ('f_rec 0.92, criterion 0.2 N_Si', dict(f_rec=0.92, n_sat=5e22), 0.2)):
    t = [edge(r.depth_grid, r.frenkel, f * N_SI) / 10 for r in (C.implant_si('As', 50, 5e14, tilt=7, twist=30, n_ions=25600, depth=3100, seed=(s, s), **kw) for s in range(3))]
    line = 'As 50 keV 5e14 7/30, %s: %.1f +- %.1f nm' % (name, np.mean(t), np.std(t, ddof=1)); print(line); out.write(line + '\n')

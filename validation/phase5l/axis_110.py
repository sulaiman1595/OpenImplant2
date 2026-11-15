"""Phase 5l: stopping of the IMSIL boron set (K1) on the <100> and <110> channel axes relative to random
(eq. 3 of Hobler and Murthy summed over the real atom positions, all atoms, no pmax cut), at 15 keV.
The channel centre is the point of the projected lattice farthest from every atom string.
usage: python validation/phase5l/axis_110.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from openimplant import crystal as C
out = open(os.path.join(here, 'axis_110.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
a = C.A_SI; N = 8 / a ** 3
k, asc, y, q, _ = C.hobler_setup(5, 11.009, 14, None, None, 'imsil')
B = C.BASIS_DIAMOND * a
sites = np.array([b + a * np.array([i, j, l]) for b in B for i in range(-3, 4) for j in range(-3, 4) for l in range(-3, 4)])
for name, ax in (('<100>', np.array([1.0, 0, 0])), ('<110>', np.array([1.0, 1, 0]) / np.sqrt(2))):
    u = np.cross(ax, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(ax, u)
    P = np.c_[sites @ u, sites @ v]; along = sites @ ax
    core = np.abs(along) < 1.5 * a                      # a slab 3a thick: atoms per unit length = count / 3a
    best = (0, None)
    for gx in np.linspace(-a / 2, a / 2, 81):
        for gy in np.linspace(-a / 2, a / 2, 81):
            d = np.hypot(P[:, 0] - gx, P[:, 1] - gy); m = d.min()
            if m > best[0]:
                best = (m, (gx, gy))
    gx, gy = best[1]; d = np.hypot(P[core, 0] - gx, P[core, 1] - gy)
    loc = np.sum(np.exp(-d / asc)) / (2 * np.pi * asc ** 2) / (3 * a) / N      # local sum per unit length / N
    for kev in (15, 35, 80):
        x = y * (kev * 1000.0) ** q
        log('%s axis, %2d keV: nearest string %.3f A; local sum / random local = %.3f; x_nl = %.3f; axis / random = %.3f'
            % (name, kev, best[0], loc, x, x + (1 - x) * loc))
